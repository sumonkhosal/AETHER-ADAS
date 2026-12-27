from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field


ROOT_DIR = Path(__file__).resolve().parent.parent
VIDEOS_DIR = ROOT_DIR / "videos"
MODELS_DIR = ROOT_DIR / "models"
OUTPUT_DIR = ROOT_DIR / "output"
DEPTH_REPO_DIR = ROOT_DIR / "Depth-Anything-V2"
FRONTEND_DIST_DIR = ROOT_DIR / "frontend" / "dist"


BEV_PRESETS: Dict[str, List[List[float]]] = {
    "default": [
        [0.43, 0.62],
        [0.57, 0.62],
        [0.93, 0.98],
        [0.07, 0.98],
    ],
    "urban_dashcam": [
        [0.40, 0.58],
        [0.60, 0.58],
        [0.92, 0.94],
        [0.08, 0.94],
    ],
    "wide_hood": [
        [0.38, 0.60],
        [0.62, 0.60],
        [0.90, 0.86],
        [0.10, 0.86],
    ],
    "highway_narrow": [
        [0.45, 0.63],
        [0.55, 0.63],
        [0.86, 0.96],
        [0.14, 0.96],
    ],
}


class PipelineConfig(BaseModel):
    # Processing resolution (multiples of 32 for YOLO)
    proc_w: int = Field(default=960, ge=320, le=1280)
    proc_h: int = Field(default=544, ge=192, le=736)
    depth_input_size: int = Field(default=256, ge=160, le=518)

    # Intervals & performance
    coco_every_n: int = Field(default=2, ge=1, le=15)
    sign_every_n: int = Field(default=4, ge=1, le=20)
    lane_every_n: int = Field(default=2, ge=1, le=10)
    depth_every_n: int = Field(default=2, ge=1, le=6)
    max_fps_cap: float = Field(default=30.0, ge=0.0, le=60.0)
    use_fp16: bool = True

    # Detection thresholds
    coco_conf: float = Field(default=0.38, ge=0.10, le=0.90)
    coco_iou: float = Field(default=0.50, ge=0.10, le=0.90)
    sign_conf: float = Field(default=0.35, ge=0.10, le=0.90)
    sign_iou: float = Field(default=0.50, ge=0.10, le=0.90)

    # Tracking
    person_max_tracks: int = Field(default=10, ge=1, le=30)
    vehicle_max_tracks: int = Field(default=14, ge=1, le=30)
    sign_max_tracks: int = Field(default=12, ge=1, le=30)
    track_iou_thr: float = Field(default=0.25, ge=0.05, le=0.80)

    # Depth configuration
    enable_depth: bool = True
    depth_invert_mode: Literal["auto", "normal", "inverted"] = "auto"
    invert_warmup_frames: int = Field(default=60, ge=10, le=200)
    invert_ema: float = Field(default=0.90, ge=0.50, le=0.99)
    invert_lock: bool = True
    depth_colormap: Literal["turbo", "inferno", "plasma", "viridis", "magma"] = "turbo"

    # Road segmentation & BEV Lane detection
    enable_road_seg: bool = True
    enable_road_tint: bool = True
    road_tint_alpha: float = Field(default=0.32, ge=0.0, le=0.80)
    enable_lanes: bool = True
    lane_alpha: float = Field(default=0.55, ge=0.0, le=1.0)
    lane_debug_windows: bool = True
    bev_xray_stage: Literal["composite", "raw", "edges", "hough", "windows", "poly"] = "composite"
    bev_src_points: List[List[float]] = Field(
        default_factory=lambda: [list(pt) for pt in BEV_PRESETS["default"]]
    )

    # Visual overlay toggles on annotated feed
    show_boxes: bool = True
    show_trails: bool = True
    show_feet_band: bool = False
    show_perspective_grid: bool = False
    show_classic_hud: bool = False
    show_traffic_lights: bool = True
    show_signs: bool = True
    enable_classical_sign_fallback: bool = True

    # Playback
    loop_video: bool = True

    # Custom model paths (optional overrides)
    coco_model_path: Optional[str] = None
    sign_model_path: Optional[str] = None
    depth_ckpt_path: Optional[str] = None
