from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np

from .config import PipelineConfig
from .detectors import pretty_sign_label
from .lane_engine import LaneResult, overlay_nonzero, warp_bev_overlay_to_proc
from .trackers import BBox, GenericTrack, PersonTrack, majority


def draw_transparent_rect(
    img: np.ndarray,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    color: Tuple[int, int, int] = (10, 14, 22),
    alpha: float = 0.55,
) -> np.ndarray:
    H, W = img.shape[:2]
    x1 = max(0, min(W - 1, x1))
    x2 = max(0, min(W - 1, x2))
    y1 = max(0, min(H - 1, y1))
    y2 = max(0, min(H - 1, y2))
    if x2 <= x1 or y2 <= y1:
        return img
    roi = img[y1:y2, x1:x2]
    rect = np.full_like(roi, color, dtype=np.uint8)
    img[y1:y2, x1:x2] = cv2.addWeighted(rect, alpha, roi, 1.0 - alpha, 0)
    return img


def draw_tactical_box(
    img: np.ndarray,
    bbox: BBox,
    color: Tuple[int, int, int],
    label_top: str,
    label_bottom: Optional[str] = None,
    highlight: bool = False,
    feet_band: bool = False,
) -> None:
    H, W = img.shape[:2]
    x1 = max(0, min(W - 1, int(round(bbox[0]))))
    y1 = max(0, min(H - 1, int(round(bbox[1]))))
    x2 = max(0, min(W - 1, int(round(bbox[2]))))
    y2 = max(0, min(H - 1, int(round(bbox[3]))))
    if x2 <= x1 + 2 or y2 <= y1 + 2:
        return

    # Subtle translucent fill on highlighted or high-risk boxes
    if highlight:
        draw_transparent_rect(img, x1, y1, x2, y2, color=color, alpha=0.18)

    # Feet-band visualization (bottom 35% depth sampling region, Explanation.pdf Sec 5.5)
    if feet_band:
        h = y2 - y1 + 1
        by1 = max(y1, y2 - int(0.35 * h))
        draw_transparent_rect(img, x1, by1, x2, y2, color=(0, 210, 255), alpha=0.28)
        cv2.line(img, (x1, by1), (x2, by1), (0, 220, 255), 1, cv2.LINE_AA)

    # Thin outer rectangle + bold automotive corner brackets
    cv2.rectangle(img, (x1, y1), (x2, y2), color, 1, cv2.LINE_AA)
    c_len = max(8, min(22, int(0.22 * min(x2 - x1, y2 - y1))))
    t = 3 if highlight else 2

    # Top-left
    cv2.line(img, (x1, y1), (x1 + c_len, y1), color, t, cv2.LINE_AA)
    cv2.line(img, (x1, y1), (x1, y1 + c_len), color, t, cv2.LINE_AA)
    # Top-right
    cv2.line(img, (x2, y1), (x2 - c_len, y1), color, t, cv2.LINE_AA)
    cv2.line(img, (x2, y1), (x2, y1 + c_len), color, t, cv2.LINE_AA)
    # Bottom-left
    cv2.line(img, (x1, y2), (x1 + c_len, y2), color, t, cv2.LINE_AA)
    cv2.line(img, (x1, y2), (x1, y2 - c_len), color, t, cv2.LINE_AA)
    # Bottom-right
    cv2.line(img, (x2, y2), (x2 - c_len, y2), color, t, cv2.LINE_AA)
    cv2.line(img, (x2, y2), (x2, y2 - c_len), color, t, cv2.LINE_AA)

    # Top pill tag
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.46
    (tw, th), _ = cv2.getTextSize(label_top, font, scale, 1)
    ty2 = max(th + 8, y1 - 2)
    ty1 = max(0, ty2 - th - 8)
    tx2 = min(W - 1, x1 + tw + 12)
    draw_transparent_rect(img, x1, ty1, tx2, ty2, color=(12, 16, 26), alpha=0.78)
    cv2.rectangle(img, (x1, ty1), (x1 + 3, ty2), color, -1)
    cv2.putText(img, label_top, (x1 + 6, ty2 - 4), font, scale, (245, 248, 255), 1, cv2.LINE_AA)

    if label_bottom:
        (bw, bh), _ = cv2.getTextSize(label_bottom, font, 0.44, 1)
        by1 = min(H - bh - 8, y2 + 2)
        by2 = min(H - 1, by1 + bh + 8)
        bx2 = min(W - 1, x1 + bw + 10)
        draw_transparent_rect(img, x1, by1, bx2, by2, color=(12, 16, 26), alpha=0.75)
        cv2.putText(img, label_bottom, (x1 + 5, by2 - 4), font, 0.44, color, 1, cv2.LINE_AA)


def draw_perspective_grid(
    img: np.ndarray,
    y_split: int,
    van_x: int,
    base_left_x: int,
    base_right_x: int,
) -> None:
    H, W = img.shape[:2]
    d1 = int(0.50 * H)
    d2 = int(0.80 * H)
    # Distance zone horizontal lines
    for y, name, col in ((d1, "FAR / MID", (100, 220, 255)), (d2, "MID / CLOSE", (80, 110, 255))):
        cv2.line(img, (0, y), (W - 1, y), col, 1, cv2.LINE_AA)
        cv2.putText(img, name, (W - 108, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.42, col, 1, cv2.LINE_AA)
    # Side fan corridors
    cv2.line(img, (int(0.40 * W), 0), (int(0.40 * W), y_split), (160, 200, 255), 1, cv2.LINE_AA)
    cv2.line(img, (int(0.60 * W), 0), (int(0.60 * W), y_split), (160, 200, 255), 1, cv2.LINE_AA)
    cv2.line(img, (van_x, y_split), (base_left_x, H - 1), (80, 240, 200), 1, cv2.LINE_AA)
    cv2.line(img, (van_x, y_split), (base_right_x, H - 1), (80, 240, 200), 1, cv2.LINE_AA)


def draw_classic_hud(
    out: np.ndarray,
    ped_tracks: Sequence[PersonTrack],
    sign_tracks: Sequence[GenericTrack],
    veh_tracks: Sequence[GenericTrack],
    false_counts: Dict[str, Dict[str, int]],
    total_compared: int,
    dbg_depth_valid: int,
    dbg_person_dets: int,
    inv_flag: bool,
    lane_ok: bool,
) -> np.ndarray:
    """Optional classic transparent HUD faithful to original adas_perception_pipeline.py."""
    H, W = out.shape[:2]
    hud_h = min(250, H - 16)
    draw_transparent_rect(out, 8, 8, min(W - 8, 560), 8 + hud_h, color=(0, 0, 0), alpha=0.50)

    fc = sum(false_counts["false_close"].values())
    fm = sum(false_counts["false_mid"].values())
    ff = sum(false_counts["false_far"].values())

    cv2.putText(
        out,
        f"Compared={total_compared} | False CLOSE={fc} MID={fm} FAR={ff}",
        (16, 32),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        1,
        cv2.LINE_AA,
    )
    cv2.putText(
        out,
        f"DBG: person_dets={dbg_person_dets} | depth_valid={dbg_depth_valid} | inv={int(inv_flag)} | lane_ok={int(lane_ok)}",
        (16, 54),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.48,
        (200, 225, 255),
        1,
        cv2.LINE_AA,
    )

    y = 78
    for tr in ped_tracks[:4]:
        side = majority(list(tr.side_hist)[-10:])
        cv2.putText(
            out,
            f"P{tr.display_id}: intent={tr.last_intent} side={side} depth={tr.last_dist_depth} miss={tr.missed}",
            (16, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.46,
            (255, 220, 120),
            1,
            cv2.LINE_AA,
        )
        y += 18

    for tr in veh_tracks[:3]:
        cv2.putText(
            out,
            f"{tr.label.upper()} {tr.display_id}: {tr.intent} depth={tr.last_dist_depth}",
            (16, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.46,
            (120, 255, 160),
            1,
            cv2.LINE_AA,
        )
        y += 18

    for tr in sign_tracks[:3]:
        cv2.putText(
            out,
            f"SIGN {tr.display_id}: {pretty_sign_label(tr.label)}",
            (16, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.46,
            (100, 190, 255),
            1,
            cv2.LINE_AA,
        )
        y += 18

    return out


_TINT_CACHE: Dict[Tuple[int, int], np.ndarray] = {}


def _get_tint_canvas(H: int, W: int) -> np.ndarray:
    key = (H, W)
    arr = _TINT_CACHE.get(key)
    if arr is None:
        arr = np.full((H, W, 3), (122, 20, 88), dtype=np.uint8)
        _TINT_CACHE[key] = arr
    return arr


def render_annotated_frame(
    frame_bgr: np.ndarray,
    config: PipelineConfig,
    road_mask: Optional[np.ndarray],
    coco_boxes: Sequence[BBox],
    lane_result: Optional[LaneResult],
    H_bev2img: np.ndarray,
    ped_tracks: Sequence[PersonTrack],
    veh_tracks: Sequence[GenericTrack],
    sign_tracks: Sequence[GenericTrack],
    traffic_lights: Sequence[Dict[str, Any]],
    selected_entity_id: Optional[str],
    false_counts: Dict[str, Dict[str, int]],
    total_compared: int,
    dbg_depth_valid: int,
    dbg_person_dets: int,
    inv_flag: bool,
    y_split: int,
    van_x: int,
    base_left_x: int,
    base_right_x: int,
) -> np.ndarray:
    H, W = frame_bgr.shape[:2]
    out = frame_bgr.copy()

    # 1. Road segmentation non-road tint (fast uint8 masked blend, ~10x faster than float32)
    if config.enable_road_seg and config.enable_road_tint and road_mask is not None and config.road_tint_alpha > 0.01:
        obj_mask = np.zeros((H, W), dtype=np.uint8)
        for (x1, y1, x2, y2) in coco_boxes:
            x1i = max(0, min(W - 1, int(round(x1))))
            y1i = max(0, min(H - 1, int(round(y1))))
            x2i = max(0, min(W - 1, int(round(x2))))
            y2i = max(0, min(H - 1, int(round(y2))))
            obj_mask[y1i : y2i + 1, x1i : x2i + 1] = 1
        tint_mask = (~road_mask) & (obj_mask == 0)
        a = float(config.road_tint_alpha)
        tinted = cv2.addWeighted(
            out,
            1.0 - a,
            _get_tint_canvas(H, W),
            a,
            0,
        )
        out[tint_mask] = tinted[tint_mask]

    # 2. Inverse-warped BEV lane polygon overlay
    if config.enable_lanes and lane_result is not None and lane_result.ok:
        lane_on_proc = warp_bev_overlay_to_proc(lane_result.poly_overlay_bev, H_bev2img, (W, H))
        out = overlay_nonzero(out, lane_on_proc, alpha=float(config.lane_alpha))

    # 3. Optional perspective grid overlay
    if config.show_perspective_grid:
        draw_perspective_grid(out, y_split, van_x, base_left_x, base_right_x)

    # 4. Traffic lights
    if config.show_boxes and config.show_traffic_lights:
        tl_colors = {
            "RED": (60, 70, 255),
            "YELLOW": (40, 215, 255),
            "GREEN": (90, 245, 110),
            "UNKNOWN": (180, 190, 200),
        }
        for idx, tl in enumerate(traffic_lights):
            st = tl["state"]
            col = tl_colors.get(st, (0, 255, 255))
            sel = selected_entity_id == f"TL{idx + 1}"
            draw_tactical_box(out, tuple(tl["bbox"]), col, f"TL | {st}", highlight=sel)

    # 5. Traffic signs
    if config.show_boxes and config.show_signs:
        for tr in sign_tracks:
            sel = selected_entity_id == f"S{tr.display_id}"
            nice = pretty_sign_label(tr.label)
            draw_tactical_box(
                out,
                tr.bbox,
                (30, 170, 255),
                f"S{tr.display_id} | {nice}",
                highlight=sel,
            )

    # 6. Vehicles + Kalman motion trails
    if config.show_boxes:
        for tr in veh_tracks:
            sel = selected_entity_id == f"V{tr.display_id}"
            col = (70, 90, 255) if tr.risk_score >= 68 else ((40, 210, 255) if tr.intent == "APPROACHING" else (95, 245, 145))
            if config.show_trails and len(tr.trail) >= 2:
                pts = np.array(list(tr.trail), dtype=np.int32)
                cv2.polylines(out, [pts], False, col, 2, cv2.LINE_AA)
                fut = np.array(tr.predicted_future_points(8), dtype=np.int32)
                if len(fut) >= 2:
                    cv2.polylines(out, [fut], False, (255, 255, 255), 1, cv2.LINE_AA)

            draw_tactical_box(
                out,
                tr.bbox,
                col,
                f"V{tr.display_id} {tr.label.upper()} | {tr.intent}",
                label_bottom=f"DEPTH:{tr.last_dist_depth} | RISK:{int(tr.risk_score)}%",
                highlight=sel or tr.risk_score >= 70,
                feet_band=config.show_feet_band,
            )

    # 7. Pedestrians + Kalman trails & predicted vectors
    if config.show_boxes:
        for tr in ped_tracks:
            sel = selected_entity_id == f"P{tr.display_id}"
            if tr.risk_score >= 75:
                col = (60, 60, 255)  # Critical Red
            elif tr.risk_score >= 50:
                col = (35, 185, 255)  # Warning Amber
            else:
                col = (255, 210, 65)  # Cyan-Blue

            if config.show_trails and len(tr.trail) >= 2:
                pts = np.array(list(tr.trail), dtype=np.int32)
                cv2.polylines(out, [pts], False, col, 2, cv2.LINE_AA)
                fut = np.array(tr.predicted_future_points(10), dtype=np.int32)
                if len(fut) >= 2:
                    for i in range(0, len(fut) - 1, 2):
                        cv2.line(out, tuple(fut[i]), tuple(fut[i + 1]), (255, 255, 255), 2, cv2.LINE_AA)

            draw_tactical_box(
                out,
                tr.bbox,
                col,
                f"P{tr.display_id} | {tr.last_side} | {tr.last_intent}",
                label_bottom=f"DEPTH:{tr.last_dist_depth} | GRID:{tr.last_dist_grid}",
                highlight=sel or tr.risk_score >= 72,
                feet_band=config.show_feet_band,
            )

    # 8. Optional classic HUD
    if config.show_classic_hud:
        out = draw_classic_hud(
            out,
            ped_tracks,
            sign_tracks,
            veh_tracks,
            false_counts,
            total_compared,
            dbg_depth_valid,
            dbg_person_dets,
            inv_flag,
            bool(lane_result.ok) if lane_result else False,
        )

    return out


class MultiVideoExporter:
    """
    Windows-safe multi-stream exporter faithfully preserving AVI (MJPG) + optional MP4
    for Annotated Scene, RGB|Depth side-by-side, and BEV Lane streams.
    """

    def __init__(self, out_dir: Path, fps: float, proc_size: Tuple[int, int], bev_size: Tuple[int, int]):
        self.out_dir = out_dir
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.run_ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.fps = max(5.0, min(60.0, float(fps)))
        self.proc_size = proc_size
        self.bev_size = bev_size
        self.files: Dict[str, str] = {}
        self._writers: List[cv2.VideoWriter] = []

        w, h = proc_size
        bw, bh = bev_size
        self.w_ann_avi, self.w_ann_mp4 = self._open_pair(f"aether_annotated_{self.run_ts}", (w, h), "annotated")
        self.w_rgb_avi, self.w_rgb_mp4 = self._open_pair(f"aether_rgb_depth_{self.run_ts}", (w * 2, h), "rgb_depth")
        self.w_bev_avi, self.w_bev_mp4 = self._open_pair(f"aether_bev_{self.run_ts}", (bw, bh), "bev")
        self.frames_written = 0

    def _open_pair(
        self, stem: str, size_wh: Tuple[int, int], key: str
    ) -> Tuple[Optional[cv2.VideoWriter], Optional[cv2.VideoWriter]]:
        base = self.out_dir / stem
        avi_path = base.with_suffix(".avi")
        avi_w = cv2.VideoWriter(str(avi_path), cv2.VideoWriter_fourcc(*"MJPG"), self.fps, size_wh)
        if avi_w.isOpened():
            self._writers.append(avi_w)
            self.files[f"{key}_avi"] = str(avi_path)
        else:
            avi_w = None

        mp4_path = base.with_suffix(".mp4")
        mp4_w = None
        for code in ("mp4v", "avc1"):
            w = cv2.VideoWriter(str(mp4_path), cv2.VideoWriter_fourcc(*code), self.fps, size_wh)
            if w.isOpened():
                mp4_w = w
                self._writers.append(w)
                self.files[f"{key}_mp4"] = str(mp4_path)
                break
        return avi_w, mp4_w

    def write(self, annotated_bgr: np.ndarray, rgb_depth_bgr: np.ndarray, bev_bgr: np.ndarray) -> None:
        w, h = self.proc_size
        bw, bh = self.bev_size
        ann = cv2.resize(annotated_bgr, (w, h)) if annotated_bgr.shape[:2] != (h, w) else annotated_bgr
        rd = cv2.resize(rgb_depth_bgr, (w * 2, h)) if rgb_depth_bgr.shape[:2] != (h, w * 2) else rgb_depth_bgr
        bev = cv2.resize(bev_bgr, (bw, bh)) if bev_bgr.shape[:2] != (bh, bw) else bev_bgr

        for writer, img in (
            (self.w_ann_avi, ann),
            (self.w_ann_mp4, ann),
            (self.w_rgb_avi, rd),
            (self.w_rgb_mp4, rd),
            (self.w_bev_avi, bev),
            (self.w_bev_mp4, bev),
        ):
            if writer is not None:
                writer.write(img)
        self.frames_written += 1

    def close(self) -> Dict[str, Any]:
        for w in self._writers:
            try:
                w.release()
            except Exception:
                pass
        self._writers.clear()
        return {
            "run_ts": self.run_ts,
            "frames_written": self.frames_written,
            "files": dict(self.files),
        }
