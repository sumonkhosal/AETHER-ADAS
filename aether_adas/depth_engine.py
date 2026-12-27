from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np
import torch

from .config import DEPTH_REPO_DIR, MODELS_DIR


COLORMAP_MAP = {
    "turbo": cv2.COLORMAP_TURBO,
    "inferno": cv2.COLORMAP_INFERNO,
    "plasma": cv2.COLORMAP_PLASMA,
    "viridis": cv2.COLORMAP_VIRIDIS,
    "magma": cv2.COLORMAP_MAGMA,
}


def segment_road_region(frame_bgr: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """
    Fast vectorized road segmentation mathematically equivalent to the BFS
    region-growing road mask in adas_perception_pipeline.py (~200x faster).
    """
    H, W = frame_bgr.shape[:2]
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV).astype(np.float32) / 255.0
    Ss = hsv[..., 1]
    Vv = hsv[..., 2]

    roi_start_y = int(0.45 * H)
    center_x = W // 2
    center_y = H - int(0.03 * H)
    patch_half_w = int(0.10 * W)
    patch_half_h = int(0.05 * H)

    x1 = max(0, center_x - patch_half_w)
    x2 = min(W - 1, center_x + patch_half_w)
    y1 = max(roi_start_y, center_y - patch_half_h)
    y2 = min(H - 1, center_y + patch_half_h)

    patchS = Ss[y1 : y2 + 1, x1 : x2 + 1]
    patchV = Vv[y1 : y2 + 1, x1 : x2 + 1]
    total_score = patchS + np.abs(patchV - 0.5)

    py, px = np.unravel_index(int(np.argmin(total_score)), total_score.shape)
    seed_x = int(x1 + px)
    seed_y = int(y1 + py)
    seedS = float(Ss[seed_y, seed_x])
    seedV = float(Vv[seed_y, seed_x])

    # Vectorized color distance in ROI + 4-connected component containing seed
    roi_S = Ss[roi_start_y:, :]
    roi_V = Vv[roi_start_y:, :]
    dist2 = (roi_S - seedS) ** 2 + (roi_V - seedV) ** 2
    candidates = (dist2 < (0.18 ** 2)).astype(np.uint8)
    seed_ry = seed_y - roi_start_y
    candidates[seed_ry, seed_x] = 1

    _, labels = cv2.connectedComponents(candidates, connectivity=4)
    seed_label = labels[seed_ry, seed_x]

    mask = np.zeros((H, W), dtype=np.uint8)
    mask[roi_start_y:, :] = (labels == seed_label).astype(np.uint8)

    kernel = np.ones((3, 3), np.uint8)
    conv = cv2.filter2D(mask.astype(np.float32), -1, kernel)
    mask_smooth = (conv >= 5).astype(np.uint8)
    mask_smooth[:roi_start_y, :] = 0

    return (mask_smooth * 255).astype(np.uint8), mask_smooth.astype(bool)


def robust_bbox_depth(
    depth_raw: Optional[np.ndarray],
    bbox_xyxy: Tuple[float, float, float, float],
    H: int,
    W: int,
) -> Optional[float]:
    """Sample median depth from the lower 35% feet band (Explanation.pdf Eqs. 44-47)."""
    if depth_raw is None:
        return None
    x1, y1, x2, y2 = bbox_xyxy
    x1i = max(0, min(W - 1, int(round(x1))))
    x2i = max(0, min(W - 1, int(round(x2))))
    y1i = max(0, min(H - 1, int(round(y1))))
    y2i = max(0, min(H - 1, int(round(y2))))
    if x2i <= x1i or y2i <= y1i:
        return None

    h = y2i - y1i + 1
    band_y1 = max(y1i, y2i - int(0.35 * h))
    patch = depth_raw[band_y1 : y2i + 1, x1i : x2i + 1].astype(np.float32)
    if patch.size < 25:
        return None
    return float(np.median(patch))


def update_depth_thresholds(
    depth_raw: np.ndarray,
    road_mask_bool: Optional[np.ndarray],
    state: Dict[str, Optional[float]],
    ema: float = 0.92,
) -> Tuple[float, float]:
    """Road-region-only p30 and p60 depth percentiles (Explanation.pdf Eqs. 41-43)."""
    d = depth_raw.astype(np.float32)
    if road_mask_bool is not None and road_mask_bool.any():
        vals = d[road_mask_bool]
    else:
        vals = d.reshape(-1)

    p30 = float(np.percentile(vals, 30))
    p60 = float(np.percentile(vals, 60))

    if state["p30"] is None:
        state["p30"], state["p60"] = p30, p60
    else:
        state["p30"] = ema * float(state["p30"]) + (1.0 - ema) * p30
        state["p60"] = ema * float(state["p60"]) + (1.0 - ema) * p60

    return float(state["p30"]), float(state["p60"])


def depth_label_from_value(
    dval: Optional[float],
    p30: Optional[float],
    p60: Optional[float],
    invert: bool = False,
) -> str:
    """Classify relative depth into CLOSE/MID/FAR (Explanation.pdf Eqs. 48-49)."""
    if dval is None or p30 is None or p60 is None:
        return "UNK"
    if not invert:
        if dval <= p30:
            return "CLOSE"
        if dval <= p60:
            return "MID"
        return "FAR"
    else:
        if dval >= p60:
            return "CLOSE"
        if dval >= p30:
            return "MID"
        return "FAR"


def auto_invert_depth_for_people(
    ped_depth_pairs: Sequence[Tuple[float, Optional[float]]],
    default_invert: bool = True,
) -> Tuple[bool, float, int]:
    """
    Auto-detect whether larger depth values mean closer or farther via
    Pearson correlation between bbox bottom y_b and feet-band depth d_i (Eqs. 50-52).
    """
    pts = [(yb, d) for (yb, d) in ped_depth_pairs if d is not None]
    n = len(pts)
    if n < 4:
        return default_invert, 0.0, n

    y = np.array([p[0] for p in pts], dtype=np.float32)
    d = np.array([p[1] for p in pts], dtype=np.float32)

    if float(y.std()) < 1e-4 or float(d.std()) < 1e-4:
        return default_invert, 0.0, n

    yn = (y - y.mean()) / (y.std() + 1e-6)
    dn = (d - d.mean()) / (d.std() + 1e-6)
    corr = float((yn * dn).mean())

    # Require enough points for confident flip, still report live correlation
    if n < 8:
        return (corr > 0.15) if abs(corr) > 0.15 else default_invert, corr, n
    return (corr > 0.0), corr, n


def depth_to_colormap_stable(
    depth_raw: np.ndarray,
    state: Dict[str, Optional[float]],
    ema: float = 0.92,
    colormap_name: str = "turbo",
) -> Tuple[np.ndarray, np.ndarray]:
    """Returns (color_bgr, normalized_float_0_1)."""
    d = depth_raw.astype(np.float32)
    lo = float(np.percentile(d, 5))
    hi = float(np.percentile(d, 95))
    if hi <= lo + 1e-6:
        hi = lo + 1e-6
    if state["lo"] is None:
        state["lo"], state["hi"] = lo, hi
    else:
        state["lo"] = ema * float(state["lo"]) + (1.0 - ema) * lo
        state["hi"] = ema * float(state["hi"]) + (1.0 - ema) * hi
    lo_s, hi_s = float(state["lo"]), float(state["hi"])
    dn = np.clip((d - lo_s) / (hi_s - lo_s + 1e-6), 0.0, 1.0)
    img8 = (dn * 255.0).astype(np.uint8)
    cmap = COLORMAP_MAP.get(colormap_name, cv2.COLORMAP_TURBO)
    return cv2.applyColorMap(img8, cmap), dn


def compute_road_depth_histogram(
    depth_raw: np.ndarray,
    road_mask_bool: Optional[np.ndarray],
    p30: float,
    p60: float,
    bins: int = 24,
) -> Dict[str, object]:
    d = depth_raw.astype(np.float32)
    vals = d[road_mask_bool] if (road_mask_bool is not None and road_mask_bool.any()) else d.reshape(-1)
    if vals.size < 10:
        return {"bins": [0.0] * bins, "p30_pos": 0.3, "p60_pos": 0.6, "min": 0.0, "max": 1.0}
    lo = float(np.percentile(vals, 2))
    hi = float(np.percentile(vals, 98))
    if hi <= lo + 1e-6:
        hi = lo + 1.0
    hist, _ = np.histogram(vals, bins=bins, range=(lo, hi))
    hmax = float(hist.max()) if hist.max() > 0 else 1.0
    p30_pos = float(np.clip((p30 - lo) / (hi - lo), 0.0, 1.0))
    p60_pos = float(np.clip((p60 - lo) / (hi - lo), 0.0, 1.0))
    return {
        "bins": [round(float(x) / hmax, 3) for x in hist],
        "p30_pos": round(p30_pos, 4),
        "p60_pos": round(p60_pos, 4),
        "min": round(lo, 3),
        "max": round(hi, 3),
    }


def extract_depth_relief_grid(
    depth_norm: np.ndarray,
    invert: bool,
    cols: int = 28,
    rows: int = 16,
) -> List[List[float]]:
    """
    Downsample normalized depth map into a lightweight 3D terrain mesh grid
    for live WebGL Three.js visualization (higher value = closer).
    """
    small = cv2.resize(depth_norm.astype(np.float32), (cols, rows), interpolation=cv2.INTER_AREA)
    if not invert:
        # When not inverted, smaller depth = closer; flip so higher = closer relief
        small = 1.0 - small
    return [[round(float(v), 3) for v in row] for row in small]


class DepthEngine:
    """
    Loads real Depth Anything V2 Small on CUDA (FP16) with automatic backend selection:
      1. Local Depth-Anything-V2 repo + .pth checkpoint (if present or user-supplied)
      2. Official HuggingFace depth-anything/Depth-Anything-V2-Small-hf via transformers
      3. Graceful geometric perspective fallback if offline and no local weights exist
    """

    def __init__(self, device: Optional[str] = None, ckpt_path: Optional[str] = None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.backend = "uninitialized"
        self.model_label = "Initializing..."
        self.default_invert = True  # Depth Anything V2 outputs inverse depth (bigger = closer)
        self._local_model = None
        self._hf_model = None
        self._hf_processor = None
        self.last_error: Optional[str] = None
        self.load(ckpt_path=ckpt_path)

    def load(self, ckpt_path: Optional[str] = None) -> None:
        self._local_model = None
        self._hf_model = None
        self._hf_processor = None
        self.last_error = None

        # 1. Try local Depth-Anything-V2 repo + checkpoint
        candidate_ckpt = Path(ckpt_path) if ckpt_path else (MODELS_DIR / "depth_anything_v2_vits.pth")
        if DEPTH_REPO_DIR.exists() and candidate_ckpt.exists():
            try:
                if str(DEPTH_REPO_DIR) not in sys.path:
                    sys.path.insert(0, str(DEPTH_REPO_DIR))
                from depth_anything_v2.dpt import DepthAnythingV2  # type: ignore

                model = DepthAnythingV2(
                    encoder="vits", features=64, out_channels=[48, 96, 192, 384]
                ).to(self.device).eval()

                try:
                    ckpt = torch.load(candidate_ckpt, map_location=self.device, weights_only=True)
                except Exception:
                    ckpt = torch.load(candidate_ckpt, map_location=self.device)
                if isinstance(ckpt, dict) and "state_dict" in ckpt:
                    sd = ckpt["state_dict"]
                elif isinstance(ckpt, dict) and "model" in ckpt:
                    sd = ckpt["model"]
                else:
                    sd = ckpt
                if isinstance(sd, dict):
                    sd = {
                        (k[len("module.") :] if k.startswith("module.") else k): v
                        for k, v in sd.items()
                    }
                model.load_state_dict(sd, strict=False)
                self._local_model = model
                self.backend = "local_v2_vits"
                self.model_label = f"Depth Anything V2 Small (Local .pth, {self.device.upper()})"
                self.default_invert = True
                return
            except Exception as exc:
                self.last_error = f"Local Depth-Anything-V2 load failed: {exc}"

        # 2. Try HuggingFace Depth-Anything-V2-Small-hf via transformers
        try:
            from transformers import AutoImageProcessor, AutoModelForDepthEstimation

            model_id = "depth-anything/Depth-Anything-V2-Small-hf"
            self._hf_processor = AutoImageProcessor.from_pretrained(model_id)
            dtype = torch.float16 if self.device == "cuda" else torch.float32
            self._hf_model = (
                AutoModelForDepthEstimation.from_pretrained(model_id, torch_dtype=dtype)
                .to(self.device)
                .eval()
            )
            self.backend = "hf_depth_anything_v2_small"
            self.model_label = (
                f"Depth Anything V2 Small ({'CUDA FP16' if self.device == 'cuda' else 'CPU'})"
            )
            self.default_invert = True
            return
        except Exception as exc:
            self.last_error = f"HF Depth Anything V2 load failed: {exc}"

        # 3. Fallback geometric pseudo-depth
        self.backend = "fallback_geometric"
        self.model_label = "Geometric Pseudo-Depth (Offline Fallback)"
        self.default_invert = True

    @torch.inference_mode()
    def infer(self, frame_bgr: np.ndarray, input_size: int = 256, use_fp16: bool = True) -> np.ndarray:
        H, W = frame_bgr.shape[:2]
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)

        if self.backend == "local_v2_vits" and self._local_model is not None:
            if self.device == "cuda" and use_fp16:
                with torch.amp.autocast("cuda", dtype=torch.float16):
                    depth = self._local_model.infer_image(frame_bgr, input_size=input_size)
            else:
                depth = self._local_model.infer_image(frame_bgr, input_size=input_size)
            if depth.shape[:2] != (H, W):
                depth = cv2.resize(depth.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
            return depth.astype(np.float32)

        if self.backend == "hf_depth_anything_v2_small" and self._hf_model is not None:
            # Fast GPU resize + ImageNet normalization (much faster than PIL AutoImageProcessor per frame)
            # Round target dims to multiples of 14 (ViT patch size)
            target_h = max(140, int(round(input_size / 14.0)) * 14)
            target_w = max(140, int(round((input_size * (W / max(H, 1))) / 14.0)) * 14)
            small = cv2.resize(frame_rgb, (target_w, target_h), interpolation=cv2.INTER_AREA)
            arr = small.astype(np.float32) / 255.0
            mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
            std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
            arr = (arr - mean) / std
            tensor = torch.from_numpy(arr).permute(2, 0, 1).unsqueeze(0).to(self.device)
            if self.device == "cuda" and use_fp16:
                tensor = tensor.half()
            else:
                tensor = tensor.float()

            outputs = self._hf_model(pixel_values=tensor)
            pred = outputs.predicted_depth
            pred = torch.nn.functional.interpolate(
                pred.unsqueeze(1).float(),
                size=(H, W),
                mode="bilinear",
                align_corners=False,
            ).squeeze()
            return pred.detach().cpu().numpy().astype(np.float32)

        # Geometric fallback: vertical ground-plane depth gradient + edge shading
        y_grad = np.linspace(0.05, 1.0, H, dtype=np.float32)[:, None]
        gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        blur = cv2.GaussianBlur(gray, (15, 15), 0)
        return (0.85 * np.repeat(y_grad, W, axis=1) + 0.15 * blur).astype(np.float32)
