import logging
import os
import uuid
from pathlib import Path

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import settings
from app.ml.clip_matcher import CLIPMatcher
from app.ml.detector import DrugDetector
from app.ml.ocr_ensemble import OCREnsemble
from app.ml.quality_checker import QualityChecker
from app.ml.recommender import AIRecommender
from app.models import Drug, ScanHistory
from app.schemas import AIRecommendationSchema, CandidateSchema, DrugSchema, IdentifyResponse

logger = logging.getLogger(__name__)


class IdentifyPipeline:
    def __init__(self):
        self.quality = QualityChecker()
        self.detector = DrugDetector()
        self.ocr = OCREnsemble(settings.ocr_languages_list)
        self.clip = CLIPMatcher(settings.clip_model, settings.ml_device)
        self.recommender = AIRecommender()

    async def run(self, db: AsyncSession, image_path: str, user_id: uuid.UUID | None = None) -> IdentifyResponse:
        is_good, tips, quality_score = self.quality.check(image_path)
        if not is_good and quality_score < 0.5:
            return IdentifyResponse(
                status="retake",
                quality_tips=tips,
                confidence=quality_score,
            )

        crop, obj_type = self.detector.detect(image_path)
        crop_path = image_path
        if crop is not None:
            crop_path = str(Path(image_path).with_stem(Path(image_path).stem + "_crop"))
            self.detector.save_crop(crop, crop_path)

        ocr_result = self.ocr.extract(crop_path)
        name_candidates = self.ocr.extract_drug_names(ocr_result)
        embedding = self.clip.get_embedding(crop_path)

        candidates = await self._find_candidates(db, name_candidates, ocr_result.get("text", ""), embedding)

        if not candidates:
            return IdentifyResponse(
                status="not_found",
                quality_tips=tips if tips else ["Не удалось определить препарат. Попробуйте другое фото."],
                confidence=0.0,
            )

        top = candidates[0]
        drug = await self._get_drug(db, top.drug_id)
        if not drug:
            return IdentifyResponse(status="not_found", confidence=0.0)

        ai_rec = self.recommender.generate(
            {"trade_name": drug.trade_name, "inn": drug.inn, "instructions": drug.instructions},
            ocr_result.get("text", ""),
        )

        scan = ScanHistory(
            user_id=user_id,
            drug_id=drug.id,
            image_path=image_path,
            confidence=top.confidence,
            result_json={"ocr": ocr_result, "object_type": obj_type, "candidates_count": len(candidates)},
        )
        db.add(scan)
        await db.flush()

        status = "identified" if top.confidence >= settings.confidence_threshold else "multiple_candidates"
        return IdentifyResponse(
            status=status,
            confidence=top.confidence,
            quality_tips=tips,
            candidates=candidates[:5],
            drug=DrugSchema.model_validate(drug),
            ai_recommendation=AIRecommendationSchema(**ai_rec),
            scan_id=scan.id,
        )

    async def _find_candidates(
        self,
        db: AsyncSession,
        name_candidates: list[str],
        ocr_text: str,
        embedding,
    ) -> list[CandidateSchema]:
        results: dict[uuid.UUID, CandidateSchema] = {}

        for name in name_candidates:
            stmt = (
                select(Drug)
                .where(or_(Drug.trade_name.ilike(f"%{name}%"), Drug.inn.ilike(f"%{name}%")))
                .limit(5)
            )
            res = await db.execute(stmt)
            for drug in res.scalars():
                conf = 0.65 + (0.1 if name.lower() in drug.trade_name.lower() else 0)
                if drug.id not in results or results[drug.id].confidence < conf:
                    results[drug.id] = CandidateSchema(
                        drug_id=drug.id,
                        trade_name=drug.trade_name,
                        inn=drug.inn,
                        confidence=min(conf, 0.95),
                        packaging_image_url=drug.packaging_image_url,
                    )

        if ocr_text and len(results) < 3:
            words = [w for w in ocr_text.split() if len(w) > 4][:5]
            for word in words:
                stmt = select(Drug).where(Drug.trade_name.ilike(f"%{word}%")).limit(3)
                res = await db.execute(stmt)
                for drug in res.scalars():
                    if drug.id not in results:
                        results[drug.id] = CandidateSchema(
                            drug_id=drug.id,
                            trade_name=drug.trade_name,
                            inn=drug.inn,
                            confidence=0.55,
                            packaging_image_url=drug.packaging_image_url,
                        )

        candidates = sorted(results.values(), key=lambda c: c.confidence, reverse=True)
        return candidates

    async def _get_drug(self, db: AsyncSession, drug_id: uuid.UUID) -> Drug | None:
        result = await db.execute(
            select(Drug)
            .options(
                selectinload(Drug.identifiers),
                selectinload(Drug.ingredients),
                selectinload(Drug.instructions),
            )
            .where(Drug.id == drug_id)
        )
        return result.scalar_one_or_none()
