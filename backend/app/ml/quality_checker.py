import cv2
import numpy as np


class QualityChecker:
    MIN_WIDTH = 400
    MIN_HEIGHT = 400
    BLUR_THRESHOLD = 80.0
    BRIGHTNESS_MIN = 40
    BRIGHTNESS_MAX = 220

    def check(self, image_path: str) -> tuple[bool, list[str], float]:
        img = cv2.imread(image_path)
        if img is None:
            return False, ["Не удалось прочитать изображение. Попробуйте другой файл."], 0.0

        tips: list[str] = []
        h, w = img.shape[:2]
        score = 1.0

        if w < self.MIN_WIDTH or h < self.MIN_HEIGHT:
            tips.append("Сделайте фото ближе — разрешение слишком низкое.")
            score -= 0.3

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blur_val = cv2.Laplacian(gray, cv2.CV_64F).var()
        if blur_val < self.BLUR_THRESHOLD:
            tips.append("Фото размыто. Держите камеру неподвижно и обеспечьте хорошее освещение.")
            score -= 0.35

        brightness = float(np.mean(gray))
        if brightness < self.BRIGHTNESS_MIN:
            tips.append("Слишком тёмное фото. Увеличьте освещение.")
            score -= 0.2
        elif brightness > self.BRIGHTNESS_MAX:
            tips.append("Слишком яркое фото. Уменьшите засветку или отойдите от источника света.")
            score -= 0.15

        score = max(0.0, min(1.0, score))
        is_good = len(tips) == 0
        return is_good, tips, score
