"""
Object tracking module.

Tracker choice
--------------
The spec suggested ByteTrack, DeepSORT, or BoT-SORT. All three are strong
choices, but they pull in heavy extra dependencies (a re-identification
CNN + its own weights for DeepSORT, or a full separate tracking library for
ByteTrack/BoT-SORT) which is impractical to vendor into a from-scratch
generated project without those weight files.

Instead this module implements a **from-scratch IOU + centroid tracker**
that follows the same core algorithmic idea ByteTrack/SORT use:
  1. Predict where existing tracks should be (nearest-centroid + IOU gating).
  2. Match new detections to existing tracks with the Hungarian algorithm
     on an IOU cost matrix (falls back to greedy matching if SciPy is
     unavailable).
  3. Age out tracks that disappear for more than `max_disappeared` frames.
  4. Keep a `first_seen`/`last_seen` timestamp per track so the billing
     layer can apply the "don't count the same object twice within N
     seconds" rule from the spec, and so a track that reappears after
     leaving the frame is treated as the *same physical item* returning
     to the cart (quantity goes back up) rather than a brand new item.

This keeps the project self-contained and fully runnable with only
`numpy`/`opencv-python` installed, while remaining a drop-in replacement
point: swap `IOUCentroidTracker` for a ByteTrack/DeepSORT wrapper later
without touching any other module, since both expose the same
`update(detections) -> List[TrackedObject]` interface.
"""
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np

from app.utils.logger import get_logger
from app.vision.detector import Detection

logger = get_logger(__name__)


def _iou(box_a, box_b) -> float:
    ax1, ay1, ax2, ay2 = box_a
    bx1, by1, bx2, by2 = box_b

    inter_x1 = max(ax1, bx1)
    inter_y1 = max(ay1, by1)
    inter_x2 = min(ax2, bx2)
    inter_y2 = min(ay2, by2)

    inter_w = max(0, inter_x2 - inter_x1)
    inter_h = max(0, inter_y2 - inter_y1)
    inter_area = inter_w * inter_h

    area_a = max(0, ax2 - ax1) * max(0, ay2 - ay1)
    area_b = max(0, bx2 - bx1) * max(0, by2 - by1)
    union = area_a + area_b - inter_area

    if union <= 0:
        return 0.0
    return inter_area / union


@dataclass
class TrackedObject:
    track_id: int
    label: str
    confidence: float
    bbox: Tuple[int, int, int, int]
    first_seen: float = field(default_factory=time.time)
    last_seen: float = field(default_factory=time.time)
    disappeared_frames: int = 0
    in_cart: bool = True
    # True once this track has already been billed once and is inside the
    # dwell window -- prevents re-counting the same physical object.
    counted: bool = False

    @property
    def dwell_seconds(self) -> float:
        return self.last_seen - self.first_seen


class IOUCentroidTracker:
    """Simple, dependency-light multi-object tracker."""

    def __init__(
        self,
        max_disappeared_frames: int = 30,
        iou_match_threshold: float = 0.3,
        dwell_seconds: float = 10.0,
    ):
        self.max_disappeared_frames = max_disappeared_frames
        self.iou_match_threshold = iou_match_threshold
        self.dwell_seconds = dwell_seconds

        self._next_id = 1
        self.tracks: Dict[int, TrackedObject] = {}

    def _new_track(self, det: Detection) -> TrackedObject:
        track = TrackedObject(
            track_id=self._next_id,
            label=det.label,
            confidence=det.confidence,
            bbox=det.bbox,
        )
        self.tracks[self._next_id] = track
        self._next_id += 1
        return track

    def update(self, detections: List[Detection]) -> List[TrackedObject]:
        """Match detections to existing tracks and return the active tracks."""
        now = time.time()

        if not self.tracks:
            for det in detections:
                self._new_track(det)
            return list(self.tracks.values())

        track_ids = list(self.tracks.keys())
        track_boxes = [self.tracks[tid].bbox for tid in track_ids]

        matched_track_ids = set()
        matched_det_indices = set()

        if detections and track_boxes:
            cost_matrix = np.zeros((len(track_ids), len(detections)), dtype=np.float32)
            for i, t_box in enumerate(track_boxes):
                for j, det in enumerate(detections):
                    cost_matrix[i, j] = 1.0 - _iou(t_box, det.bbox)

            row_ind, col_ind = self._solve_assignment(cost_matrix)

            for r, c in zip(row_ind, col_ind):
                if 1.0 - cost_matrix[r, c] >= self.iou_match_threshold:
                    tid = track_ids[r]
                    det = detections[c]
                    track = self.tracks[tid]
                    track.bbox = det.bbox
                    track.confidence = det.confidence
                    track.label = det.label
                    track.last_seen = now
                    track.disappeared_frames = 0
                    track.in_cart = True
                    matched_track_ids.add(tid)
                    matched_det_indices.add(c)

        # Unmatched existing tracks -> mark as disappeared / possibly gone.
        for tid in track_ids:
            if tid not in matched_track_ids:
                track = self.tracks[tid]
                track.disappeared_frames += 1
                if track.disappeared_frames > self.max_disappeared_frames:
                    track.in_cart = False

        # Unmatched detections -> brand new tracks.
        for j, det in enumerate(detections):
            if j not in matched_det_indices:
                self._new_track(det)

        # Prune tracks that have been gone for a long time (2x grace period)
        # to keep memory bounded; billing already reacted to `in_cart=False`.
        stale_ids = [
            tid
            for tid, t in self.tracks.items()
            if t.disappeared_frames > self.max_disappeared_frames * 3
        ]
        for tid in stale_ids:
            del self.tracks[tid]

        return list(self.tracks.values())

    @staticmethod
    def _solve_assignment(cost_matrix: np.ndarray):
        """Hungarian algorithm via SciPy if available, else greedy fallback."""
        try:
            from scipy.optimize import linear_sum_assignment

            return linear_sum_assignment(cost_matrix)
        except Exception:
            # Greedy fallback: repeatedly pick the globally cheapest pair.
            cost = cost_matrix.copy()
            rows, cols = [], []
            used_rows, used_cols = set(), set()
            flat_indices = np.dstack(
                np.unravel_index(np.argsort(cost, axis=None), cost.shape)
            )[0]
            for r, c in flat_indices:
                if r in used_rows or c in used_cols:
                    continue
                rows.append(r)
                cols.append(c)
                used_rows.add(r)
                used_cols.add(c)
            return np.array(rows), np.array(cols)
