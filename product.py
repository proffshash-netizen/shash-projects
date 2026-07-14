"""
Session manager -- keeps the (single, physical) smart cart's camera +
vision pipeline wired to whichever ShoppingSession is currently active.

A real multi-cart deployment would key this dictionary by cart hardware
ID; this reference implementation assumes one physical cart/camera, which
matches the "single webcam" scope of the spec.
"""
from typing import Optional

from flask import current_app

from app.camera.camera_stream import CameraStream
from app.services.vision_pipeline import VisionPipeline
from app.vision.detector import ProductDetector
from app.utils.logger import get_logger

logger = get_logger(__name__)


class CartRuntime:
    """Process-wide singleton holding the live camera + pipeline state."""

    _camera: Optional[CameraStream] = None
    _pipeline: Optional[VisionPipeline] = None
    _detector: Optional[ProductDetector] = None
    _active_session_id: Optional[int] = None

    @classmethod
    def _get_detector(cls) -> ProductDetector:
        if cls._detector is None:
            cfg = current_app.config
            cls._detector = ProductDetector(
                model_path=cfg["YOLO_MODEL_PATH"],
                confidence=cfg["YOLO_CONFIDENCE_THRESHOLD"],
                iou=cfg["YOLO_IOU_THRESHOLD"],
            )
        return cls._detector

    @classmethod
    def start_session(cls, session_id: int) -> bool:
        cfg = current_app.config
        if cls._camera is None:
            cls._camera = CameraStream(camera_index=cfg["CAMERA_INDEX"])

        started = cls._camera.start()
        if not started:
            return False

        cls._pipeline = VisionPipeline(session_id, cls._get_detector(), cfg)
        cls._active_session_id = session_id
        logger.info("Cart runtime started for session %s", session_id)
        return True

    @classmethod
    def stop_session(cls):
        if cls._camera is not None:
            cls._camera.stop()
        cls._pipeline = None
        cls._active_session_id = None
        logger.info("Cart runtime stopped")

    @classmethod
    def is_active(cls) -> bool:
        return cls._camera is not None and cls._camera.is_running

    @classmethod
    def active_session_id(cls) -> Optional[int]:
        return cls._active_session_id

    @classmethod
    def mjpeg_generator(cls):
        if cls._camera is None:
            return iter(())

        def annotate(frame):
            if cls._pipeline is not None:
                return cls._pipeline.process_frame(frame)
            return frame

        return cls._camera.generate_mjpeg(annotate_fn=annotate)
