"""
YOLO-based product detector.

Model choice: YOLOv8 (Ultralytics)
-----------------------------------
YOLOv8 was chosen over YOLOv11 for this project because, at the time of
writing:
  * Ultralytics' YOLOv8 has the most mature documentation and the largest
    body of community deployment guides (Flask/FastAPI/Docker/edge).
  * The `ultralytics` package exposes both architectures behind the exact
    same Python API (`YOLO("yolov8n.pt")` vs `YOLO("yolo11n.pt")`), so
    upgrading later is a one-line change to YOLO_MODEL_PATH in `.env` --
    nothing in this file needs to change.
  * YOLOv8n is small enough to run in real time on a laptop CPU, which
    matters because this project targets a live webcam demo without a GPU.

No custom-trained grocery weights are shipped with this project (training
a custom dataset is outside the scope of generated code). By default this
module loads the general-purpose COCO-pretrained `yolov8n.pt` checkpoint,
which Ultralytics downloads automatically on first run. This is enough to
demonstrate the full detection -> tracking -> billing pipeline end-to-end.
For a real grocery deployment, retrain YOLOv8 on photos of your own SKUs
(see README.md -> "Training a custom model") and point YOLO_MODEL_PATH at
the resulting best.pt.
"""
from dataclasses import dataclass
from typing import List

import numpy as np

from app.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class Detection:
    """A single detected object in one frame."""

    label: str
    confidence: float
    x1: int
    y1: int
    x2: int
    y2: int

    @property
    def bbox(self):
        return (self.x1, self.y1, self.x2, self.y2)

    @property
    def centroid(self):
        return ((self.x1 + self.x2) // 2, (self.y1 + self.y2) // 2)


class ProductDetector:
    """Thin wrapper around an Ultralytics YOLO model."""

    def __init__(self, model_path: str, confidence: float = 0.45, iou: float = 0.45):
        self.model_path = model_path
        self.confidence = confidence
        self.iou = iou
        self._model = None
        self._load_error = None
        self._load_model()

    def _load_model(self):
        try:
            from ultralytics import YOLO  # imported lazily: heavy + optional at import time

            self._model = YOLO(self.model_path)
            logger.info("Loaded YOLO model from %s", self.model_path)
        except Exception as exc:  # pragma: no cover - depends on environment
            self._load_error = str(exc)
            logger.warning(
                "Could not load YOLO model (%s). Detection will return an "
                "empty list until a valid model/weights file is available.",
                exc,
            )

    @property
    def is_ready(self) -> bool:
        return self._model is not None

    def detect(self, frame: np.ndarray) -> List[Detection]:
        """Run inference on a single BGR frame and return Detection objects."""
        if self._model is None:
            return []

        results = self._model.predict(
            source=frame,
            conf=self.confidence,
            iou=self.iou,
            verbose=False,
        )

        detections: List[Detection] = []
        if not results:
            return detections

        result = results[0]
        names = result.names
        for box in result.boxes:
            x1, y1, x2, y2 = [int(v) for v in box.xyxy[0].tolist()]
            conf = float(box.conf[0])
            cls_id = int(box.cls[0])
            label = names.get(cls_id, str(cls_id)) if isinstance(names, dict) else str(cls_id)
            detections.append(Detection(label, conf, x1, y1, x2, y2))

        return detections
