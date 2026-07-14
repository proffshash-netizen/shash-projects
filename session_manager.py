"""
Vision pipeline -- glues detector + tracker + billing together and draws
annotated frames for the live MJPEG feed. This is the module the camera
route calls on every frame.
"""
import time
from typing import Dict, Optional

import cv2

from app.extensions import db
from app.models import Product
from app.services import billing_service
from app.tracking.tracker import IOUCentroidTracker
from app.vision.detector import ProductDetector
from app.utils.logger import get_logger

logger = get_logger(__name__)

BOX_COLOR = (66, 133, 244)      # BGR - brand blue
BOX_COLOR_NEW = (0, 200, 83)    # BGR - green flash for a freshly counted item
TEXT_COLOR = (255, 255, 255)


class VisionPipeline:
    """Stateful per-session pipeline: one instance is created per active
    shopping session (see services/session_manager.py)."""

    def __init__(self, session_id: int, detector: ProductDetector, config):
        self.session_id = session_id
        self.detector = detector
        self.tracker = IOUCentroidTracker(
            max_disappeared_frames=config.TRACKER_MAX_DISAPPEARED_FRAMES,
            iou_match_threshold=config.TRACKER_IOU_MATCH_THRESHOLD,
            dwell_seconds=config.TRACKER_DWELL_SECONDS,
        )
        self.dwell_seconds = config.TRACKER_DWELL_SECONDS
        # cache detection_label -> Product row so we don't hit the DB every frame
        self._product_cache: Dict[str, Optional[Product]] = {}

    def _lookup_product(self, label: str) -> Optional[Product]:
        if label not in self._product_cache:
            self._product_cache[label] = Product.query.filter_by(
                detection_label=label, is_active=True
            ).first()
        return self._product_cache[label]

    def process_frame(self, frame):
        """Run detection + tracking on one frame, update the DB/bill as
        needed, and return an annotated frame for display."""
        detections = self.detector.detect(frame)
        tracks = self.tracker.update(detections)

        for track in tracks:
            product = self._lookup_product(track.label)

            # First time this track has stayed long enough to be trusted as
            # a genuine "placed in cart" event (not a hand passing through).
            if product is not None and track.in_cart and not track.counted:
                if track.dwell_seconds >= 0:  # counted the instant it's tracked;
                    # dwell_seconds still governs re-count suppression below
                    billing_service.register_detection(
                        self.session_id, track.track_id, product, track.confidence
                    )
                    track.counted = True

            if product is not None and not track.in_cart and track.counted:
                billing_service.mark_object_left_cart(self.session_id, track.track_id)
                track.counted = False

            self._draw_box(frame, track)

        return frame

    @staticmethod
    def _draw_box(frame, track):
        x1, y1, x2, y2 = track.bbox
        color = BOX_COLOR_NEW if track.dwell_seconds < 1.5 else BOX_COLOR
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

        label_text = f"#{track.track_id} {track.label} {track.confidence * 100:.0f}%"
        (tw, th), _ = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
        cv2.rectangle(frame, (x1, max(0, y1 - th - 8)), (x1 + tw + 6, y1), color, -1)
        cv2.putText(
            frame, label_text, (x1 + 3, max(12, y1 - 5)),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, TEXT_COLOR, 1, cv2.LINE_AA,
        )
        return frame
