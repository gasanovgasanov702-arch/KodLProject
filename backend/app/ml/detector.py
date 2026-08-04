import logging

import cv2
import numpy as np

logger = logging.getLogger(__name__)


class DrugDetector:
    """Detects drug packaging/tablet region. Uses OpenCV contour detection as fallback."""

    def detect(self, image_path: str) -> tuple[np.ndarray | None, str]:
        img = cv2.imread(image_path)
        if img is None:
            return None, "unknown"

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if not contours:
            return img, "full"

        largest = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(largest)
        total = img.shape[0] * img.shape[1]

        if area > total * 0.05:
            x, y, w, h = cv2.boundingRect(largest)
            cropped = img[y:y + h, x:x + w]
            aspect = w / h if h else 1
            obj_type = "tablet" if 0.7 < aspect < 1.3 else "packaging"
            return cropped, obj_type

        return img, "full"

    def save_crop(self, crop: np.ndarray, output_path: str) -> str:
        cv2.imwrite(output_path, crop)
        return output_path
