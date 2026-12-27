from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np
import torch
from ultralytics import YOLO

from .config import MODELS_DIR
from .trackers import BBox, iou_xyxy


VEHICLE_CLASSES = {"car", "truck", "bus", "motorcycle", "bicycle"}


def pretty_sign_label(lab: str) -> str:
    s = str(lab).lower()
    if ("speed" in s) or ("limit" in s) or ("kmh" in s):
        digits = "".join([c for c in s if c.isdigit()])
        return f"SPEED {digits} km/h" if digits else "SPEED LIMIT"
    if "school" in s:
        return "SCHOOL AHEAD"
    if "stop" in s:
        return "STOP"
    if "yield" in s or "give_way" in s or "giveway" in s:
        return "YIELD"
    if "no_entry" in s or "noentry" in s or "no entry" in s:
        return "NO ENTRY"
    if "cross" in s and "ped" in s:
        return "PEDESTRIAN CROSSING"
    if "direction" in s or "one_way" in s or "mandatory" in s:
        return "DIRECTIONAL SIGN"
    return str(lab).upper()


def traffic_light_state_from_bbox(
    frame_bgr: np.ndarray, bbox_xyxy: BBox
) -> Tuple[str, Dict[str, float]]:
    """
    HSV vertical 3-zone traffic light classifier matching adas_perception_pipeline.py,
    extended to return per-color scores for live telemetry.
    """
    H, W = frame_bgr.shape[:2]
    x1, y1, x2, y2 = bbox_xyxy
    x1i = max(0, min(W - 1, int(round(x1))))
    x2i = max(0, min(W - 1, int(round(x2))))
    y1i = max(0, min(H - 1, int(round(y1))))
    y2i = max(0, min(H - 1, int(round(y2))))
    empty = {"RED": 0.0, "YELLOW": 0.0, "GREEN": 0.0}
    if x2i <= x1i or y2i <= y1i:
        return "UNKNOWN", empty

    crop = frame_bgr[y1i : y2i + 1, x1i : x2i + 1]
    if crop.shape[0] < 12 or crop.shape[1] < 6:
        return "UNKNOWN", empty

    ch, cw = crop.shape[:2]
    cx1 = int(0.15 * cw)
    cx2 = max(cx1 + 2, int(0.85 * cw))
    cy1 = int(0.05 * ch)
    cy2 = max(cy1 + 6, int(0.95 * ch))
    crop = crop[cy1:cy2, cx1:cx2]
    ch, cw = crop.shape[:2]
    if ch < 9 or cw < 4:
        return "UNKNOWN", empty

    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    red1 = cv2.inRange(hsv, (0, 80, 130), (10, 255, 255))
    red2 = cv2.inRange(hsv, (160, 80, 130), (179, 255, 255))
    red = cv2.bitwise_or(red1, red2)
    yellow = cv2.inRange(hsv, (15, 70, 140), (35, 255, 255))
    green = cv2.inRange(hsv, (40, 70, 120), (95, 255, 255))

    h3 = ch // 3
    if h3 < 3:
        return "UNKNOWN", empty

    sections = [
        ("RED", red[0:h3, :]),
        ("YELLOW", yellow[h3 : 2 * h3, :]),
        ("GREEN", green[2 * h3 : 3 * h3, :]),
    ]
    scores = {name: round(float(np.mean(m > 0)), 4) for name, m in sections}
    best = max(scores, key=scores.get)
    if scores[best] < 0.02:
        return "UNKNOWN", scores
    return best, scores


def detect_classical_road_signs(
    frame_bgr: np.ndarray,
    exclude_boxes: Sequence[BBox],
) -> Tuple[List[BBox], List[str], List[float]]:
    """
    Lightweight classical HSV-color + geometric-shape traffic sign detector used
    when no custom traffic_sign_yolov8.pt weights are installed.
    Detects red regulatory signs (NO ENTRY / STOP / SPEED LIMIT) and
    blue informational signs (PEDESTRIAN CROSSING / DIRECTIONAL) in upper roadside zones.
    """
    H, W = frame_bgr.shape[:2]
    # Road signs typically reside in the upper 62% of the frame (above hood/road surface)
    roi_y2 = int(0.64 * H)
    roi = frame_bgr[int(0.06 * H) : roi_y2, :]
    y_off = int(0.06 * H)
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

    boxes: List[BBox] = []
    labels: List[str] = []
    confs: List[float] = []

    # Red regulatory signs (high saturation, bright red)
    r1 = cv2.inRange(hsv, (0, 135, 100), (8, 255, 255))
    r2 = cv2.inRange(hsv, (168, 135, 100), (179, 255, 255))
    red_mask = cv2.bitwise_or(r1, r2)

    # Blue European/pedestrian/directional signs
    blue_mask = cv2.inRange(hsv, (100, 130, 85), (126, 255, 255))

    kernel = np.ones((3, 3), np.uint8)
    for color_name, mask in (("red", red_mask), ("blue", blue_mask)):
        clean = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
        clean = cv2.morphologyEx(clean, cv2.MORPH_OPEN, kernel, iterations=1)
        contours, _ = cv2.findContours(clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < 180 or area > (W * H * 0.03):
                continue
            x, y, w, h = cv2.boundingRect(cnt)
            if w < 14 or h < 14 or w > 120 or h > 120:
                continue
            aspect = w / float(h)
            if aspect < 0.65 or aspect > 1.45:
                continue

            extent = area / float(w * h)
            peri = cv2.arcLength(cnt, True)
            if peri < 1e-3:
                continue
            circularity = float(4.0 * np.pi * area / (peri * peri))

            if color_name == "red" and (circularity < 0.58 or extent < 0.45):
                continue
            if color_name == "blue" and (extent < 0.55):
                continue

            bx1, by1, bx2, by2 = float(x), float(y + y_off), float(x + w), float(y + y_off + h)
            cand: BBox = (bx1, by1, bx2, by2)

            # Skip if overlapping heavily with a vehicle/person/traffic-light bbox
            if any(iou_xyxy(cand, eb) > 0.25 for eb in exclude_boxes):
                continue

            if color_name == "red":
                crop_gray = cv2.cvtColor(
                    frame_bgr[int(by1) : int(by2), int(bx1) : int(bx2)], cv2.COLOR_BGR2GRAY
                )
                bright_center = float(np.mean(crop_gray > 180)) if crop_gray.size else 0.0
                if bright_center > 0.22:
                    lab = "no_entry" if aspect >= 0.85 else "speed_limit"
                else:
                    lab = "stop"
                score = min(0.85, 0.45 + 0.40 * circularity)
            else:
                # Blue sign: check for white triangle/pedestrian inside
                crop_hsv = cv2.cvtColor(
                    frame_bgr[int(by1) : int(by2), int(bx1) : int(bx2)], cv2.COLOR_BGR2HSV
                )
                white_mask = cv2.inRange(crop_hsv, (0, 0, 175), (179, 60, 255))
                white_frac = float(np.mean(white_mask > 0)) if white_mask.size else 0.0
                if white_frac < 0.08:
                    continue
                lab = "ped_crossing" if white_frac > 0.16 else "directional"
                score = min(0.82, 0.45 + 0.35 * extent)

            boxes.append(cand)
            labels.append(lab)
            confs.append(round(score, 3))

    return boxes, labels, confs


class ObjectAndSignDetector:
    def __init__(
        self,
        device: Optional[str] = None,
        coco_model_path: Optional[str] = None,
        sign_model_path: Optional[str] = None,
    ):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.coco_model: Optional[YOLO] = None
        self.sign_model: Optional[YOLO] = None
        self.coco_label = "Not Loaded"
        self.sign_label = "Classical HSV/Shape + COCO Stop Sign"
        self.has_custom_sign_model = False
        self.load_coco(coco_model_path)
        self.load_sign(sign_model_path)

    def load_coco(self, model_path: Optional[str] = None) -> None:
        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        if model_path and Path(model_path).exists():
            target = str(Path(model_path))
            name = Path(model_path).name
        else:
            local_default = MODELS_DIR / "yolov8n.pt"
            if local_default.exists():
                target = str(local_default)
            else:
                target = str(local_default)
            name = "yolov8n.pt"

        self.coco_model = YOLO(target)
        try:
            self.coco_model.to(self.device)
        except Exception:
            pass
        self.coco_label = f"YOLOv8 ({name}, {self.device.upper()})"

    def load_sign(self, model_path: Optional[str] = None) -> None:
        candidate = Path(model_path) if model_path else (MODELS_DIR / "traffic_sign_yolov8.pt")
        if candidate.exists():
            self.sign_model = YOLO(str(candidate))
            try:
                self.sign_model.to(self.device)
            except Exception:
                pass
            self.has_custom_sign_model = True
            self.sign_label = f"Custom Sign YOLO ({candidate.name}, {self.device.upper()})"
        else:
            self.sign_model = None
            self.has_custom_sign_model = False
            self.sign_label = "Hybrid COCO Stop + HSV/Shape Sign Detector"

    def detect_coco(
        self,
        frame_bgr: np.ndarray,
        conf: float = 0.38,
        iou: float = 0.50,
    ) -> Tuple[List[BBox], List[str], List[float]]:
        if self.coco_model is None:
            return [], [], []
        H, W = frame_bgr.shape[:2]
        r = self.coco_model.predict(
            source=frame_bgr,
            conf=conf,
            iou=iou,
            imgsz=(H, W),
            device=self.device,
            verbose=False,
        )[0]
        boxes: List[BBox] = []
        labels: List[str] = []
        confs: List[float] = []
        if r.boxes is not None and len(r.boxes) > 0:
            xyxy = r.boxes.xyxy.cpu().numpy()
            cls = r.boxes.cls.cpu().numpy().astype(int)
            scores = r.boxes.conf.cpu().numpy()
            names = r.names
            for i in range(len(xyxy)):
                x1, y1, x2, y2 = map(float, xyxy[i])
                boxes.append((x1, y1, x2, y2))
                labels.append(str(names[cls[i]]))
                confs.append(float(scores[i]))
        return boxes, labels, confs

    def detect_signs(
        self,
        frame_bgr: np.ndarray,
        coco_boxes: Sequence[BBox],
        coco_labels: Sequence[str],
        coco_confs: Sequence[float],
        conf: float = 0.35,
        iou: float = 0.50,
        enable_classical_fallback: bool = True,
    ) -> Tuple[List[BBox], List[str], List[float]]:
        if self.sign_model is not None:
            H, W = frame_bgr.shape[:2]
            s = self.sign_model.predict(
                source=frame_bgr,
                conf=conf,
                iou=iou,
                imgsz=(H, W),
                device=self.device,
                verbose=False,
            )[0]
            boxes: List[BBox] = []
            labels: List[str] = []
            confs: List[float] = []
            if s.boxes is not None and len(s.boxes) > 0:
                xyxy = s.boxes.xyxy.cpu().numpy()
                cls = s.boxes.cls.cpu().numpy().astype(int)
                scores = s.boxes.conf.cpu().numpy()
                names = s.names
                for i in range(len(xyxy)):
                    x1, y1, x2, y2 = map(float, xyxy[i])
                    boxes.append((x1, y1, x2, y2))
                    labels.append(str(names[cls[i]]))
                    confs.append(float(scores[i]))
            return boxes, labels, confs

        # Hybrid fallback: COCO stop sign + classical roadside sign detector
        boxes = []
        labels = []
        confs = []
        exclude: List[BBox] = []
        for b, lab, cf in zip(coco_boxes, coco_labels, coco_confs):
            if lab == "stop sign":
                boxes.append(b)
                labels.append("stop")
                confs.append(cf)
            else:
                exclude.append(b)

        if enable_classical_fallback:
            cb, cl, cc = detect_classical_road_signs(frame_bgr, exclude)
            boxes.extend(cb)
            labels.extend(cl)
            confs.extend(cc)

        return boxes, labels, confs
