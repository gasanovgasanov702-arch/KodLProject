import logging
import re

import cv2
import numpy as np

logger = logging.getLogger(__name__)


class OCREnsemble:
    """Multi-engine OCR with voting."""

    def __init__(self, languages: list[str] | None = None):
        self.languages = languages or ["en", "ru"]
        self._easyocr = None
        self._tesseract_available = self._check_tesseract()

    def _check_tesseract(self) -> bool:
        try:
            import pytesseract
            pytesseract.get_tesseract_version()
            return True
        except Exception:
            logger.warning("Tesseract not available")
            return False

    def _get_easyocr(self):
        if self._easyocr is None:
            try:
                import easyocr
                self._easyocr = easyocr.Reader(self.languages, gpu=False, verbose=False)
            except Exception as e:
                logger.warning("EasyOCR init failed: %s", e)
        return self._easyocr

    def extract(self, image_path: str) -> dict:
        img = cv2.imread(image_path)
        if img is None:
            return {"text": "", "lines": [], "confidence": 0.0, "engines": []}

        results: list[tuple[str, float, str]] = []

        reader = self._get_easyocr()
        if reader:
            try:
                detections = reader.readtext(img)
                for _, text, conf in detections:
                    if text.strip():
                        results.append((text.strip(), float(conf), "easyocr"))
            except Exception as e:
                logger.warning("EasyOCR failed: %s", e)

        if self._tesseract_available:
            try:
                import pytesseract
                text = pytesseract.image_to_string(img, lang="+".join(self.languages))
                for line in text.split("\n"):
                    line = line.strip()
                    if line:
                        results.append((line, 0.6, "tesseract"))
            except Exception as e:
                logger.warning("Tesseract failed: %s", e)

        if not results:
            return {"text": "", "lines": [], "confidence": 0.0, "engines": []}

        merged = self._merge_results(results)
        lines = [r[0] for r in merged]
        avg_conf = sum(r[1] for r in merged) / len(merged)
        engines = list({r[2] for r in results})

        return {
            "text": " ".join(lines),
            "lines": lines,
            "confidence": round(avg_conf, 3),
            "engines": engines,
        }

    def _merge_results(self, results: list[tuple[str, float, str]]) -> list[tuple[str, float]]:
        seen: dict[str, float] = {}
        for text, conf, _ in results:
            normalized = re.sub(r"\s+", " ", text.lower().strip())
            if normalized and (normalized not in seen or conf > seen[normalized]):
                seen[normalized] = conf
        return [(text, conf) for text, conf in sorted(seen.items(), key=lambda x: -x[1])]

    def extract_drug_names(self, ocr_result: dict) -> list[str]:
        candidates = []
        drug_pattern = re.compile(r"[A-Za-zА-Яа-я][A-Za-zА-Яа-я0-9\-]{2,}")
        for line in ocr_result.get("lines", []):
            words = drug_pattern.findall(line)
            for w in words:
                if len(w) >= 4 and w.lower() not in ("tablet", "capsule", "tablets", "таблетки"):
                    candidates.append(w)
        return candidates[:10]
