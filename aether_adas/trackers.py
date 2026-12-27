from __future__ import annotations

from collections import deque
from typing import Any, Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np


BBox = Tuple[float, float, float, float]


def iou_xyxy(a: BBox, b: BBox) -> float:
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    inter_x1 = max(ax1, bx1)
    inter_y1 = max(ay1, by1)
    inter_x2 = min(ax2, bx2)
    inter_y2 = min(ay2, by2)
    iw = max(0.0, inter_x2 - inter_x1)
    ih = max(0.0, inter_y2 - inter_y1)
    inter = iw * ih
    area_a = max(0.0, ax2 - ax1) * max(0.0, ay2 - ay1)
    area_b = max(0.0, bx2 - bx1) * max(0.0, by2 - by1)
    union = area_a + area_b - inter + 1e-9
    return float(inter / union)


def majority(seq: Sequence[str]) -> str:
    if not seq:
        return "UNK"
    counts: Dict[str, int] = {}
    for item in seq:
        counts[item] = counts.get(item, 0) + 1
    return max(counts, key=counts.get)


def dedup_detections_xyxy(dets_xyxy: Sequence[BBox], iou_thr: float = 0.70) -> List[BBox]:
    """IoU-based deduplication matching Explanation.pdf Section 3.4."""
    if not dets_xyxy:
        return []
    dets = sorted(
        dets_xyxy,
        key=lambda b: max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1]),
        reverse=True,
    )
    kept: List[BBox] = []
    for box in dets:
        if all(iou_xyxy(box, k) < iou_thr for k in kept):
            kept.append(box)
    return kept


def dedup_labeled_detections(
    dets_xyxy: Sequence[BBox],
    labels: Sequence[str],
    confs: Optional[Sequence[float]] = None,
    iou_thr: float = 0.70,
) -> Tuple[List[BBox], List[str], List[float]]:
    """IoU deduplication keeping boxes, labels, and confidences strictly aligned."""
    if not dets_xyxy:
        return [], [], []
    if confs is None:
        confs = [1.0] * len(dets_xyxy)
    items = list(zip(dets_xyxy, labels, confs))
    items.sort(
        key=lambda it: (
            max(0.0, it[0][2] - it[0][0]) * max(0.0, it[0][3] - it[0][1]),
            it[2],
        ),
        reverse=True,
    )
    kept_b: List[BBox] = []
    kept_l: List[str] = []
    kept_c: List[float] = []
    for box, lab, cf in items:
        if all(iou_xyxy(box, k) < iou_thr for k in kept_b):
            kept_b.append(box)
            kept_l.append(lab)
            kept_c.append(float(cf))
    return kept_b, kept_l, kept_c


def dedup_tracks_by_iou(tracks: List[Any], iou_thr: float = 0.65) -> List[Any]:
    if not tracks:
        return tracks
    tracks_sorted = sorted(tracks, key=lambda t: (t.missed, -t.age))
    kept: List[Any] = []
    for tr in tracks_sorted:
        if all(iou_xyxy(tr.bbox, k.bbox) < iou_thr for k in kept):
            kept.append(tr)
    return kept


class _BaseKalmanTrack:
    """Constant-velocity 2D Kalman tracker matching Explanation.pdf Section 4."""

    def __init__(self, display_id: int, init_bbox: BBox, dt: float = 1.0, conf: float = 1.0):
        self.display_id = display_id
        self.missed = 0
        self.age = 1
        self.hits = 1
        self.conf = float(conf)
        self.last_iou = 1.0
        self.last_innovation = (0.0, 0.0)
        self.last_kalman_gain = (0.0, 0.0)
        self.trail: deque[Tuple[float, float]] = deque(maxlen=40)

        x1, y1, x2, y2 = init_bbox
        cx = 0.5 * (x1 + x2)
        cy = 0.5 * (y1 + y2)
        self.w = max(1.0, x2 - x1)
        self.h = max(1.0, y2 - y1)
        self.bbox: BBox = init_bbox
        self.trail.append((cx, y2))

        self.kf = cv2.KalmanFilter(4, 2)
        self.kf.transitionMatrix = np.array(
            [[1, 0, dt, 0], [0, 1, 0, dt], [0, 0, 1, 0], [0, 0, 0, 1]],
            dtype=np.float32,
        )
        self.kf.measurementMatrix = np.array(
            [[1, 0, 0, 0], [0, 1, 0, 0]],
            dtype=np.float32,
        )
        self.kf.processNoiseCov = np.eye(4, dtype=np.float32) * 1e-2
        self.kf.measurementNoiseCov = np.eye(2, dtype=np.float32) * 1e-1
        self.kf.errorCovPost = np.eye(4, dtype=np.float32)
        self.kf.statePost = np.array([[cx], [cy], [0.0], [0.0]], dtype=np.float32)

    @property
    def state_vector(self) -> List[float]:
        s = self.kf.statePost.reshape(-1)
        return [float(s[0]), float(s[1]), float(s[2]), float(s[3])]

    @property
    def cov_diag(self) -> List[float]:
        p = np.diag(self.kf.errorCovPost)
        return [float(v) for v in p]

    def predict(self) -> None:
        pred = self.kf.predict()
        cx, cy = float(pred[0, 0]), float(pred[1, 0])
        x1 = cx - 0.5 * self.w
        y1 = cy - 0.5 * self.h
        x2 = cx + 0.5 * self.w
        y2 = cy + 0.5 * self.h
        self.bbox = (x1, y1, x2, y2)
        self.age += 1

    def _correct_box(self, det_bbox: BBox, iou_val: float = 1.0, conf: float = 1.0) -> None:
        x1, y1, x2, y2 = det_bbox
        cx = 0.5 * (x1 + x2)
        cy = 0.5 * (y1 + y2)

        pred_x = float(self.kf.statePre[0, 0])
        pred_y = float(self.kf.statePre[1, 0])
        self.last_innovation = (cx - pred_x, cy - pred_y)

        self.kf.correct(np.array([[cx], [cy]], dtype=np.float32))
        if self.kf.gain is not None and self.kf.gain.shape == (4, 2):
            self.last_kalman_gain = (float(self.kf.gain[0, 0]), float(self.kf.gain[1, 1]))

        w = max(1.0, x2 - x1)
        h = max(1.0, y2 - y1)
        self.w = 0.8 * self.w + 0.2 * w
        self.h = 0.8 * self.h + 0.2 * h
        self.bbox = det_bbox
        self.missed = 0
        self.hits += 1
        self.conf = float(conf)
        self.last_iou = float(iou_val)
        self.trail.append((cx, y2))

    def predicted_future_points(self, steps: int = 12) -> List[Tuple[float, float]]:
        cx, cy, vx, vy = self.state_vector
        pts: List[Tuple[float, float]] = []
        for s in range(1, steps + 1):
            pts.append((cx + vx * s, cy + 0.5 * self.h + vy * s))
        return pts


class PersonTrack(_BaseKalmanTrack):
    def __init__(self, display_id: int, init_bbox: BBox, dt: float = 1.0, conf: float = 1.0):
        super().__init__(display_id, init_bbox, dt=dt, conf=conf)
        self.side_hist: deque[str] = deque(maxlen=30)
        self.x_hist: deque[float] = deque(maxlen=30)
        self.y_hist: deque[float] = deque(maxlen=30)
        self.depth_hist: deque[Optional[float]] = deque(maxlen=30)
        self.last_intent: str = "UNKNOWN"
        self.last_side: str = "FRONT"
        self.last_dist_grid: str = "FAR"
        self.last_dist_depth: str = "UNK"
        self.last_depth_val: Optional[float] = None
        self.risk_score: float = 0.0

    def update(self, det_bbox: BBox, iou_val: float = 1.0, conf: float = 1.0) -> None:
        self._correct_box(det_bbox, iou_val=iou_val, conf=conf)


class PersonTracker:
    def __init__(self, max_tracks: int = 10, iou_thr: float = 0.25, max_missed: int = 15):
        self.max_tracks = max_tracks
        self.iou_thr = iou_thr
        self.max_missed = max_missed
        self.tracks: List[PersonTrack] = []
        self._next_display_id = 1

    def reset(self) -> None:
        self.tracks = []
        self._next_display_id = 1

    def update(
        self,
        detections_xyxy: Sequence[BBox],
        det_confs: Optional[Sequence[float]] = None,
    ) -> List[PersonTrack]:
        if det_confs is None:
            det_confs = [1.0] * len(detections_xyxy)

        for tr in self.tracks:
            tr.predict()

        unmatched_dets = set(range(len(detections_xyxy)))
        unmatched_trs = set(range(len(self.tracks)))

        pairs = []
        for ti, tr in enumerate(self.tracks):
            for di, det in enumerate(detections_xyxy):
                pairs.append((iou_xyxy(tr.bbox, det), ti, di))
        pairs.sort(reverse=True, key=lambda t: t[0])

        for iou_val, ti, di in pairs:
            if iou_val < self.iou_thr:
                break
            if ti in unmatched_trs and di in unmatched_dets:
                unmatched_trs.remove(ti)
                unmatched_dets.remove(di)
                self.tracks[ti].update(detections_xyxy[di], iou_val=iou_val, conf=det_confs[di])

        for ti in list(unmatched_trs):
            self.tracks[ti].missed += 1

        self.tracks = [t for t in self.tracks if t.missed <= self.max_missed]

        for di in list(unmatched_dets):
            if len(self.tracks) >= self.max_tracks:
                break
            self.tracks.append(
                PersonTrack(self._next_display_id, detections_xyxy[di], conf=det_confs[di])
            )
            self._next_display_id += 1

        return self.tracks


class GenericTrack(_BaseKalmanTrack):
    def __init__(
        self,
        display_id: int,
        init_bbox: BBox,
        init_label: str = "UNK",
        dt: float = 1.0,
        conf: float = 1.0,
    ):
        super().__init__(display_id, init_bbox, dt=dt, conf=conf)
        self.label_hist: deque[str] = deque(maxlen=20)
        self.label_hist.append(init_label)
        self.label: str = init_label
        self.depth_hist: deque[Optional[float]] = deque(maxlen=25)
        self.intent: str = "UNKNOWN"
        self.last_slope: float = 0.0
        self.last_dist_depth: str = "UNK"
        self.last_depth_val: Optional[float] = None
        self.last_side: str = "FRONT"
        self.risk_score: float = 0.0

    def update(
        self,
        det_bbox: BBox,
        det_label: Optional[str] = None,
        iou_val: float = 1.0,
        conf: float = 1.0,
    ) -> None:
        self._correct_box(det_bbox, iou_val=iou_val, conf=conf)
        if det_label is not None:
            self.label_hist.append(det_label)
            self.label = majority(list(self.label_hist))


class GenericTracker:
    def __init__(self, max_tracks: int = 12, iou_thr: float = 0.25, max_missed: int = 25):
        self.max_tracks = max_tracks
        self.iou_thr = iou_thr
        self.max_missed = max_missed
        self.tracks: List[GenericTrack] = []
        self._next_display_id = 1

    def reset(self) -> None:
        self.tracks = []
        self._next_display_id = 1

    def update(
        self,
        detections_xyxy: Sequence[BBox],
        det_labels: Optional[Sequence[str]] = None,
        det_confs: Optional[Sequence[float]] = None,
    ) -> List[GenericTrack]:
        if det_labels is None:
            det_labels = ["UNK"] * len(detections_xyxy)
        if det_confs is None:
            det_confs = [1.0] * len(detections_xyxy)

        for tr in self.tracks:
            tr.predict()

        unmatched_dets = set(range(len(detections_xyxy)))
        unmatched_trs = set(range(len(self.tracks)))

        pairs = []
        for ti, tr in enumerate(self.tracks):
            for di, det in enumerate(detections_xyxy):
                pairs.append((iou_xyxy(tr.bbox, det), ti, di))
        pairs.sort(reverse=True, key=lambda t: t[0])

        for iou_val, ti, di in pairs:
            if iou_val < self.iou_thr:
                break
            if ti in unmatched_trs and di in unmatched_dets:
                unmatched_trs.remove(ti)
                unmatched_dets.remove(di)
                self.tracks[ti].update(
                    detections_xyxy[di],
                    det_label=det_labels[di],
                    iou_val=iou_val,
                    conf=det_confs[di],
                )

        for ti in list(unmatched_trs):
            self.tracks[ti].missed += 1

        self.tracks = [t for t in self.tracks if t.missed <= self.max_missed]

        for di in list(unmatched_dets):
            if len(self.tracks) >= self.max_tracks:
                break
            self.tracks.append(
                GenericTrack(
                    self._next_display_id,
                    detections_xyxy[di],
                    init_label=det_labels[di],
                    conf=det_confs[di],
                )
            )
            self._next_display_id += 1

        return self.tracks
