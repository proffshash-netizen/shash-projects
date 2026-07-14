"""
Camera capture + MJPEG streaming module.

Supports any OpenCV-compatible video source (laptop webcam, external USB
webcam) selected by index via CAMERA_INDEX. Frames are pulled in a
background thread so the Flask request thread serving the MJPEG stream is
never blocked waiting on the camera hardware.
"""
import threading
import time
from typing import Optional

import cv2
import numpy as np

from app.utils.logger import get_logger

logger = get_logger(__name__)


class CameraStream:
    """Thread-safe wrapper around cv2.VideoCapture with a shared latest frame."""

    def __init__(self, camera_index: int = 0, width: int = 1280, height: int = 720):
        self.camera_index = camera_index
        self.width = width
        self.height = height

        self._capture: Optional[cv2.VideoCapture] = None
        self._frame = None
        self._lock = threading.Lock()
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self.last_error: Optional[str] = None

    def start(self) -> bool:
        if self._running:
            return True

        self._capture = cv2.VideoCapture(self.camera_index)
        self._capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self._capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)

        if not self._capture.isOpened():
            self.last_error = f"Could not open camera at index {self.camera_index}"
            logger.error(self.last_error)
            return False

        self._running = True
        self._thread = threading.Thread(target=self._update_loop, daemon=True)
        self._thread.start()
        logger.info("Camera %s started", self.camera_index)
        return True

    def _update_loop(self):
        while self._running:
            ok, frame = self._capture.read()
            if not ok:
                self.last_error = "Failed to read frame from camera"
                time.sleep(0.05)
                continue
            with self._lock:
                self._frame = frame
            time.sleep(0.01)  # ~ up to 100 FPS cap; real limit is the camera itself

    def get_frame(self) -> Optional[np.ndarray]:
        with self._lock:
            return None if self._frame is None else self._frame.copy()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=1)
        if self._capture:
            self._capture.release()
        logger.info("Camera %s stopped", self.camera_index)

    @property
    def is_running(self) -> bool:
        return self._running

    def generate_mjpeg(self, annotate_fn=None):
        """
        Yields multipart/x-mixed-replace JPEG chunks suitable for use directly
        as a Flask streaming response (the classic OpenCV MJPEG pattern).

        `annotate_fn`, if given, is called as annotate_fn(frame) -> frame and
        lets the caller draw bounding boxes/labels before encoding.
        """
        while self._running:
            frame = self.get_frame()
            if frame is None:
                time.sleep(0.05)
                continue

            if annotate_fn is not None:
                try:
                    frame = annotate_fn(frame)
                except Exception as exc:  # pragma: no cover
                    logger.exception("annotate_fn failed: %s", exc)

            ok, buffer = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
            if not ok:
                continue

            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n"
            )
