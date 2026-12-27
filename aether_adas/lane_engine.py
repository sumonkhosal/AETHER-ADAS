from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Sequence, Tuple

import cv2
import numpy as np


@dataclass
class LaneResult:
    bev_raw: np.ndarray
    edges_vis: np.ndarray
    hough_vis: np.ndarray
    windows_vis: np.ndarray
    poly_overlay_bev: np.ndarray
    bev_composite: np.ndarray
    lane_binary: np.ndarray
    ok: bool = False
    left_fit: Optional[List[float]] = None
    right_fit: Optional[List[float]] = None
    left_curve_norm: List[List[float]] = field(default_factory=list)
    right_curve_norm: List[List[float]] = field(default_factory=list)
    center_curve_norm: List[List[float]] = field(default_factory=list)
    lateral_offset_m: float = 0.0
    curvature_radius_m: float = 9999.0
    hough_line_count: int = 0
    left_px_count: int = 0
    right_px_count: int = 0
    histogram_bins: List[float] = field(default_factory=list)


def overlay_nonzero(base_bgr: np.ndarray, overlay_bgr: Optional[np.ndarray], alpha: float = 0.6) -> np.ndarray:
    if overlay_bgr is None:
        return base_bgr
    mask = (overlay_bgr[..., 0] > 0) | (overlay_bgr[..., 1] > 0) | (overlay_bgr[..., 2] > 0)
    if not mask.any():
        return base_bgr
    out = base_bgr.copy()
    out[mask] = (alpha * overlay_bgr[mask] + (1.0 - alpha) * base_bgr[mask]).astype(np.uint8)
    return out


def get_bev_matrices(
    W: int,
    H: int,
    src_norm: Optional[Sequence[Sequence[float]]] = None,
    bevW: int = 640,
    bevH: int = 720,
) -> Tuple[np.ndarray, np.ndarray, Tuple[int, int], np.ndarray]:
    if src_norm is not None and len(src_norm) == 4:
        SRC = np.float32([[pt[0] * W, pt[1] * H] for pt in src_norm])
    else:
        SRC = np.float32([
            [0.43 * W, 0.62 * H],
            [0.57 * W, 0.62 * H],
            [0.93 * W, 0.98 * H],
            [0.07 * W, 0.98 * H],
        ])
    DST = np.float32([
        [0.20 * bevW, 0.00 * bevH],
        [0.80 * bevW, 0.00 * bevH],
        [0.80 * bevW, 1.00 * bevH],
        [0.20 * bevW, 1.00 * bevH],
    ])
    H_img2bev = cv2.getPerspectiveTransform(SRC, DST)
    H_bev2img = cv2.getPerspectiveTransform(DST, SRC)
    return H_img2bev, H_bev2img, (bevW, bevH), SRC


def warp_to_bev(frame_bgr: np.ndarray, H_img2bev: np.ndarray, bev_size: Tuple[int, int]) -> np.ndarray:
    bevW, bevH = bev_size
    return cv2.warpPerspective(frame_bgr, H_img2bev, (bevW, bevH), flags=cv2.INTER_LINEAR)


def warp_bev_overlay_to_proc(
    overlay_bev_bgr: np.ndarray, H_bev2img: np.ndarray, proc_size_wh: Tuple[int, int]
) -> np.ndarray:
    procW, procH = proc_size_wh
    return cv2.warpPerspective(overlay_bev_bgr, H_bev2img, (procW, procH), flags=cv2.INTER_LINEAR)


class LaneEngine:
    """
    BEV Homography + Canny Edges + Hough Proposals + Sliding Windows +
    Least-Squares Quadratic Polynomial Fitting (Explanation.pdf Sections 6-8),
    with temporal polynomial smoothing and multi-stage X-Ray visualizations.
    """

    def __init__(self, bev_w: int = 640, bev_h: int = 720):
        self.bev_w = bev_w
        self.bev_h = bev_h
        self._smooth_left: Optional[np.ndarray] = None
        self._smooth_right: Optional[np.ndarray] = None
        self._stale_frames = 0

    def reset(self) -> None:
        self._smooth_left = None
        self._smooth_right = None
        self._stale_frames = 0

    @staticmethod
    def _lane_edges_bev(bev_bgr: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(bev_bgr, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        blur = cv2.equalizeHist(blur)
        edges = cv2.Canny(blur, 60, 160)

        H, W = edges.shape
        roi = np.zeros_like(edges)
        poly = np.array(
            [[
                (int(0.10 * W), H - 1),
                (int(0.90 * W), H - 1),
                (int(0.70 * W), int(0.08 * H)),
                (int(0.30 * W), int(0.08 * H)),
            ]],
            dtype=np.int32,
        )
        cv2.fillPoly(roi, poly, 255)
        return cv2.bitwise_and(edges, roi)

    def process(self, bev_bgr: np.ndarray, draw_windows: bool = True, lane_alpha: float = 0.55) -> LaneResult:
        H, W = bev_bgr.shape[:2]
        edges = self._lane_edges_bev(bev_bgr)

        edges_vis = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        edges_vis[edges > 0] = (255, 220, 40)

        lines = cv2.HoughLinesP(
            edges,
            rho=1,
            theta=np.pi / 180.0,
            threshold=55,
            minLineLength=35,
            maxLineGap=140,
        )

        lane_mask = np.zeros((H, W), dtype=np.uint8)
        hough_vis = (bev_bgr * 0.45).astype(np.uint8)
        hough_count = 0
        if lines is not None:
            for l in lines[:, 0]:
                x1, y1, x2, y2 = map(int, l)
                dy = y2 - y1
                if abs(dy) < 20:
                    continue
                hough_count += 1
                cv2.line(lane_mask, (x1, y1), (x2, y2), 255, 8)
                cv2.line(hough_vis, (x1, y1), (x2, y2), (0, 255, 190), 3)

        kernel = np.ones((5, 5), np.uint8)
        lane_mask = cv2.morphologyEx(lane_mask, cv2.MORPH_CLOSE, kernel, iterations=2)
        lane_mask = cv2.morphologyEx(lane_mask, cv2.MORPH_DILATE, kernel, iterations=1)

        binary = (lane_mask > 0).astype(np.uint8)
        histogram = np.sum(binary[H // 2 :, :], axis=0)
        midpoint = W // 2

        leftx_base = int(np.argmax(histogram[:midpoint])) if histogram[:midpoint].max() > 0 else None
        rightx_base = (
            int(np.argmax(histogram[midpoint:]) + midpoint)
            if histogram[midpoint:].max() > 0
            else None
        )

        # Compact 32-bin histogram for HUD visualization
        hist_chunks = np.array_split(histogram.astype(np.float32), 32)
        hist_vals = [float(c.mean()) for c in hist_chunks]
        hmax = max(hist_vals) if hist_vals and max(hist_vals) > 0 else 1.0
        hist_bins = [round(v / hmax, 3) for v in hist_vals]

        nonzero = binary.nonzero()
        nonzeroy = np.array(nonzero[0], dtype=np.int32)
        nonzerox = np.array(nonzero[1], dtype=np.int32)

        nwindows = 9
        window_height = H // nwindows
        margin = 70
        minpix = 45

        leftx_current = leftx_base
        rightx_current = rightx_base

        left_lane_inds: List[np.ndarray] = []
        right_lane_inds: List[np.ndarray] = []

        windows_vis = cv2.cvtColor((binary * 180).astype(np.uint8), cv2.COLOR_GRAY2BGR)
        windows_vis = cv2.addWeighted(bev_bgr, 0.45, windows_vis, 0.55, 0)

        for window in range(nwindows):
            win_y_low = H - (window + 1) * window_height
            win_y_high = H - window * window_height

            if leftx_current is not None:
                win_xleft_low = leftx_current - margin
                win_xleft_high = leftx_current + margin
                good_left = (
                    (nonzeroy >= win_y_low)
                    & (nonzeroy < win_y_high)
                    & (nonzerox >= win_xleft_low)
                    & (nonzerox < win_xleft_high)
                ).nonzero()[0]
                left_lane_inds.append(good_left)
                cv2.rectangle(
                    windows_vis,
                    (max(0, win_xleft_low), max(0, win_y_low)),
                    (min(W - 1, win_xleft_high), min(H - 1, win_y_high)),
                    (255, 190, 0),
                    2,
                )
                if len(good_left) > minpix:
                    leftx_current = int(np.mean(nonzerox[good_left]))

            if rightx_current is not None:
                win_xright_low = rightx_current - margin
                win_xright_high = rightx_current + margin
                good_right = (
                    (nonzeroy >= win_y_low)
                    & (nonzeroy < win_y_high)
                    & (nonzerox >= win_xright_low)
                    & (nonzerox < win_xright_high)
                ).nonzero()[0]
                right_lane_inds.append(good_right)
                cv2.rectangle(
                    windows_vis,
                    (max(0, win_xright_low), max(0, win_y_low)),
                    (min(W - 1, win_xright_high), min(H - 1, win_y_high)),
                    (90, 90, 255),
                    2,
                )
                if len(good_right) > minpix:
                    rightx_current = int(np.mean(nonzerox[good_right]))

        left_inds = np.concatenate(left_lane_inds) if left_lane_inds else np.array([], dtype=np.int64)
        right_inds = np.concatenate(right_lane_inds) if right_lane_inds else np.array([], dtype=np.int64)

        leftx = nonzerox[left_inds] if left_inds.size else np.array([])
        lefty = nonzeroy[left_inds] if left_inds.size else np.array([])
        rightx = nonzerox[right_inds] if right_inds.size else np.array([])
        righty = nonzeroy[right_inds] if right_inds.size else np.array([])

        if left_inds.size:
            windows_vis[lefty, leftx] = (255, 220, 40)
        if right_inds.size:
            windows_vis[righty, rightx] = (80, 120, 255)

        raw_ok = (leftx.size > 200) and (rightx.size > 200)

        left_fit_cur: Optional[np.ndarray] = None
        right_fit_cur: Optional[np.ndarray] = None

        if raw_ok:
            lf = np.polyfit(lefty.astype(np.float32), leftx.astype(np.float32), 2)
            rf = np.polyfit(righty.astype(np.float32), rightx.astype(np.float32), 2)

            # Sanity-check lane width in BEV (avoid collapsed/crossed polynomials)
            bottom_gap = (rf[0] * (H - 1) ** 2 + rf[1] * (H - 1) + rf[2]) - (
                lf[0] * (H - 1) ** 2 + lf[1] * (H - 1) + lf[2]
            )
            mid_y = H * 0.5
            mid_gap = (rf[0] * mid_y**2 + rf[1] * mid_y + rf[2]) - (
                lf[0] * mid_y**2 + lf[1] * mid_y + lf[2]
            )
            if 80 < bottom_gap < W * 0.95 and 60 < mid_gap < W * 0.95:
                if self._smooth_left is None:
                    self._smooth_left = lf
                    self._smooth_right = rf
                else:
                    self._smooth_left = 0.72 * self._smooth_left + 0.28 * lf
                    self._smooth_right = 0.72 * self._smooth_right + 0.28 * rf
                self._stale_frames = 0
                left_fit_cur = self._smooth_left
                right_fit_cur = self._smooth_right
            else:
                raw_ok = False

        if not raw_ok and self._smooth_left is not None and self._stale_frames < 12:
            self._stale_frames += 1
            left_fit_cur = self._smooth_left
            right_fit_cur = self._smooth_right

        ok = left_fit_cur is not None and right_fit_cur is not None
        poly_overlay = np.zeros_like(bev_bgr)
        left_curve_norm: List[List[float]] = []
        right_curve_norm: List[List[float]] = []
        center_curve_norm: List[List[float]] = []
        lateral_offset_m = 0.0
        curvature_radius_m = 9999.0

        if ok and left_fit_cur is not None and right_fit_cur is not None:
            ploty = np.linspace(0, H - 1, H).astype(np.float32)
            left_fitx = left_fit_cur[0] * ploty**2 + left_fit_cur[1] * ploty + left_fit_cur[2]
            right_fitx = right_fit_cur[0] * ploty**2 + right_fit_cur[1] * ploty + right_fit_cur[2]
            centerx = 0.5 * (left_fitx + right_fitx)

            left_pts = np.stack([np.clip(left_fitx, 0, W - 1), ploty], axis=1).astype(np.int32)
            right_pts = np.stack([np.clip(right_fitx, 0, W - 1), ploty], axis=1).astype(np.int32)
            center_pts = np.stack([np.clip(centerx, 0, W - 1), ploty], axis=1).astype(np.int32)

            poly_pts = np.vstack([left_pts, right_pts[::-1]])
            cv2.fillPoly(poly_overlay, [poly_pts], (180, 210, 0))  # Cyan-amber corridor
            cv2.polylines(poly_overlay, [left_pts], False, (255, 220, 40), 5)
            cv2.polylines(poly_overlay, [right_pts], False, (80, 120, 255), 5)
            cv2.polylines(poly_overlay, [center_pts], False, (80, 255, 160), 3)

            # Sample 18 smooth normalized curve points for 3D Three.js world
            sample_idx = np.linspace(0, H - 1, 18).astype(int)
            for idx in sample_idx:
                yn = round(float(idx) / float(H - 1), 4)
                left_curve_norm.append([round(float(np.clip(left_fitx[idx] / W, 0.0, 1.0)), 4), yn])
                right_curve_norm.append([round(float(np.clip(right_fitx[idx] / W, 0.0, 1.0)), 4), yn])
                center_curve_norm.append([round(float(np.clip(centerx[idx] / W, 0.0, 1.0)), 4), yn])

            # Approximate metric offset & curvature (standard 3.7m lane width)
            lane_w_px = max(40.0, float(right_fitx[-1] - left_fitx[-1]))
            xm_per_pix = 3.7 / lane_w_px
            ym_per_pix = 30.0 / float(H)
            ego_center_px = W * 0.5
            lane_center_px = float(centerx[-1])
            lateral_offset_m = (ego_center_px - lane_center_px) * xm_per_pix

            # Radius of curvature at bottom of BEV
            y_eval = float(H - 1) * ym_per_pix
            cf = 0.5 * (left_fit_cur + right_fit_cur)
            # Fit x_m = A*y_m^2 + B*y_m + C
            a_m = float(cf[0]) * xm_per_pix / (ym_per_pix**2)
            b_m = float(cf[1]) * xm_per_pix / ym_per_pix
            if abs(a_m) > 1e-5:
                curvature_radius_m = float(
                    ((1.0 + (2.0 * a_m * y_eval + b_m) ** 2) ** 1.5) / abs(2.0 * a_m)
                )
                curvature_radius_m = min(curvature_radius_m, 9999.0)

        base_bev = windows_vis if draw_windows else bev_bgr
        bev_composite = overlay_nonzero(base_bev, poly_overlay, alpha=lane_alpha)

        return LaneResult(
            bev_raw=bev_bgr,
            edges_vis=edges_vis,
            hough_vis=hough_vis,
            windows_vis=windows_vis,
            poly_overlay_bev=poly_overlay,
            bev_composite=bev_composite,
            lane_binary=(binary * 255).astype(np.uint8),
            ok=ok,
            left_fit=[float(x) for x in left_fit_cur] if left_fit_cur is not None else None,
            right_fit=[float(x) for x in right_fit_cur] if right_fit_cur is not None else None,
            left_curve_norm=left_curve_norm,
            right_curve_norm=right_curve_norm,
            center_curve_norm=center_curve_norm,
            lateral_offset_m=round(lateral_offset_m, 3),
            curvature_radius_m=round(curvature_radius_m, 1),
            hough_line_count=hough_count,
            left_px_count=int(leftx.size),
            right_px_count=int(rightx.size),
            histogram_bins=hist_bins,
        )
