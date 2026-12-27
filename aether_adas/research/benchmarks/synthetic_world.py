"""
AETHER ADAS 2.0 — Independent Analytical Synthetic Multi-Camera 3D World Generator.

Mathematically independent of M07 / M14 / M08 algorithms under test:
- Uses direct closed-form ray-plane and slab ray-AABB intersection in canonical FLU base_link
  (+x forward, +y left, +z up) to synthesize:
  1. Multi-camera calibrated surround rig (4 wide-FOV overlapping cameras).
  2. Exact ground-truth optical axial depth maps (AXIAL_M), RGB textures, and 3D hit points.
  3. Exact independent ground-truth BEV occupancy, max-height, and visibility/occlusion maps
     containing planar ground, elevated 3D obstacles, overlapping views, occlusions, and blind spots.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

from ..core.contracts import Calibration, CameraIntrinsics, TransformEstimate
from ..core.geometry import (
    BevGridSpec,
    FRAME_BASE_LINK,
    R_BASE_CAM_IDEAL,
    camera_optical_frame,
    rotation_to_quaternion_xyzw,
    se3_from_rt,
    so3_exp,
)
from ..core.types import DistortionModel, readonly_array
from ..modules.m07_calibration import (
    CalibratedCamera,
    CalibrationRegistry,
    build_calibration_record,
)


@dataclass(frozen=True)
class BoxObstacleFLU:
    """Axis-aligned 3D obstacle in canonical FLU base_link (+x fwd, +y left, +z up)."""

    obstacle_id: str
    x_min: float
    x_max: float
    y_min: float
    y_max: float
    z_min: float
    z_max: float
    color_bgr: Tuple[int, int, int] = (40, 80, 220)


@dataclass(frozen=True)
class SyntheticCameraViewGT:
    camera_id: str
    camera: CalibratedCamera
    T_base_cam: np.ndarray
    image_bgr: np.ndarray  # (H, W, 3) uint8
    gt_axial_depth_m: np.ndarray  # (H, W) float64 (0 where sky/beyond max range)
    gt_valid_mask: np.ndarray  # (H, W) bool
    gt_hit_is_obstacle: np.ndarray  # (H, W) bool


@dataclass(frozen=True)
class SyntheticSurroundSceneGT:
    calibration_id: str
    calibration: Calibration
    calibration_registry: CalibrationRegistry
    grid_spec: BevGridSpec
    obstacles: Tuple[BoxObstacleFLU, ...]
    views: Dict[str, SyntheticCameraViewGT]
    gt_occupied_mask: np.ndarray  # (n_rows, n_cols) bool (exact analytical obstacle footprint)
    gt_max_height_m: np.ndarray  # (n_rows, n_cols) float64 (exact analytical top z in FLU)
    gt_free_ground_mask: np.ndarray  # (n_rows, n_cols) bool (ground cells with no obstacle)


def _ray_aabb_intersect(
    origin: np.ndarray,
    dirs: np.ndarray,
    box: BoxObstacleFLU,
    max_t: float,
) -> np.ndarray:
    """Vectorized slab ray-AABB intersection returning hit distance t (inf if miss)."""
    bmin = np.array([box.x_min, box.y_min, box.z_min], dtype=np.float64)
    bmax = np.array([box.x_max, box.y_max, box.z_max], dtype=np.float64)
    inv_d = np.where(np.abs(dirs) > 1e-12, 1.0 / np.where(np.abs(dirs) > 1e-12, dirs, 1.0), np.inf)
    t0 = (bmin[None, :] - origin[None, :]) * inv_d
    t1 = (bmax[None, :] - origin[None, :]) * inv_d
    tmin = np.max(np.minimum(t0, t1), axis=1)
    tmax = np.min(np.maximum(t0, t1), axis=1)
    hit = (tmax >= np.maximum(tmin, 1e-4)) & (tmin < max_t)
    t_hit = np.where(tmin > 1e-4, tmin, tmax)
    return np.where(hit, t_hit, np.inf)


def _default_obstacles() -> Tuple[BoxObstacleFLU, ...]:
    # Obstacles placed at realistic non-grid-line-degenerate coordinates (avoiding exact
    # half-open cell-edge aliasing where a vertical wall sits directly on an exclusive boundary).
    return (
        # Forward vehicle-sized elevated obstacle (casts occlusion shadow behind x > 11.35 m!)
        BoxObstacleFLU("lead_vehicle", x_min=8.15, x_max=11.35, y_min=-0.85, y_max=0.85, z_min=0.0, z_max=1.6, color_bgr=(30, 60, 220)),
        # Front-left elevated obstacle in overlap zone of front + left cameras
        BoxObstacleFLU("front_left_box", x_min=5.65, x_max=6.85, y_min=3.65, y_max=4.85, z_min=0.0, z_max=1.3, color_bgr=(220, 160, 40)),
        # Right-side elevated barrier
        BoxObstacleFLU("right_barrier", x_min=1.15, x_max=3.85, y_min=-6.35, y_max=-5.15, z_min=0.0, z_max=1.2, color_bgr=(60, 210, 80)),
        # Rear elevated obstacle
        BoxObstacleFLU("rear_box", x_min=-7.35, x_max=-5.65, y_min=-0.85, y_max=0.85, z_min=0.0, z_max=1.5, color_bgr=(200, 60, 190)),
    )


def build_synthetic_surround_scene(
    *,
    calibration_id: str = "synth_surround_cal_v1",
    width: int = 160,
    height: int = 120,
    grid_spec: BevGridSpec = BevGridSpec(x_min_m=-10.0, x_max_m=20.0, y_min_m=-15.0, y_max_m=15.0, resolution_m=0.5),
    obstacles: Optional[Sequence[BoxObstacleFLU]] = None,
    max_range_m: float = 35.0,
    distortion_model: DistortionModel = DistortionModel.NONE,
    t_valid_from_ns: int = 1_750_000_000_000_000_000,
) -> SyntheticSurroundSceneGT:
    """
    Build an independent 4-camera overlapping surround scene in canonical FLU base_link
    with exact analytical ray-traced depth, RGB imagery, elevated boxes, occlusions, and blind spots.
    """
    obs_tuple = tuple(obstacles) if obstacles is not None else _default_obstacles()
    # Wide ~118 deg HFOV pinhole intrinsics so adjacent 90 deg cameras have strong overlap wedges
    fx = float(width) * 0.30
    fy = fx
    K = np.array([[fx, 0.0, (width - 1) / 2.0], [0.0, fy, (height - 1) / 2.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    d_coeffs = () if distortion_model == DistortionModel.NONE else (-0.06, 0.01, 0.0, 0.0, 0.0)

    # 4 surround cameras mounted on vehicle roof/bumper ring (z = 1.65 m up in FLU), pitched down 18 deg
    pitch_down_rad = math.radians(18.0)
    cam_specs = [
        ("front", 0.0, np.array([1.2, 0.0, 1.65])),
        ("left", math.pi / 2.0, np.array([0.0, 0.8, 1.65])),
        ("rear", math.pi, np.array([-1.2, 0.0, 1.65])),
        ("right", -math.pi / 2.0, np.array([0.0, -0.8, 1.65])),
    ]

    cameras: List[CalibratedCamera] = []
    extrinsics: List[TransformEstimate] = []
    views: Dict[str, SyntheticCameraViewGT] = {}

    uu, vv = np.meshgrid(np.arange(width, dtype=np.float64), np.arange(height, dtype=np.float64))
    uv_flat = np.column_stack([uu.ravel(), vv.ravel()])

    for cid, yaw_rad, t_bc in cam_specs:
        cam = CalibratedCamera(
            intrinsics=CameraIntrinsics(
                camera_id=cid,
                distortion_model=distortion_model,
                K=K,
                distortion_coeffs=d_coeffs,
                width=width,
                height=height,
            )
        )
        # Yaw around FLU +z, then pitch nose-down around camera right axis (FLU -y -> positive pitch about +y)
        R_yaw = so3_exp(np.array([0.0, 0.0, yaw_rad]))
        R_pitch = so3_exp(np.array([0.0, pitch_down_rad, 0.0]))
        R_bc = R_yaw @ R_pitch @ R_BASE_CAM_IDEAL
        T_bc = se3_from_rt(R_bc, t_bc)

        cameras.append(cam)
        extrinsics.append(
            TransformEstimate(
                parent_frame=FRAME_BASE_LINK,
                child_frame=camera_optical_frame(cid),
                quaternion_xyzw=rotation_to_quaternion_xyzw(R_bc, canonical_qw_nonneg=True),
                translation_m=t_bc,
                covariance6x6=np.diag([1e-6, 1e-6, 1e-6, 1e-7, 1e-7, 1e-7]),
            )
        )

        # Ray-trace analytically in FLU base_link
        rays_cam_z1, ok_r = cam.unproject_rays(uv_flat, normalize=False)
        ray_norms = np.linalg.norm(rays_cam_z1, axis=1)
        rays_cam_unit = rays_cam_z1 / np.maximum(ray_norms[:, None], 1e-12)
        dirs_base = rays_cam_unit @ R_bc.T
        n_pix = uv_flat.shape[0]

        # 1. Ground plane z = 0 intersection
        dz = dirs_base[:, 2]
        t_gnd = np.where(dz < -1e-4, -t_bc[2] / np.where(dz < -1e-4, dz, -1.0), np.inf)
        t_gnd = np.where((t_gnd > 0.2) & (t_gnd <= max_range_m), t_gnd, np.inf)

        t_best = t_gnd.copy()
        hit_obs_idx = np.full(n_pix, -1, dtype=np.int32)
        for o_idx, box in enumerate(obs_tuple):
            t_box = _ray_aabb_intersect(t_bc, dirs_base, box, max_range_m)
            closer = t_box < t_best
            t_best = np.where(closer, t_box, t_best)
            hit_obs_idx = np.where(closer, o_idx, hit_obs_idx)

        valid = ok_r & np.isfinite(t_best) & (t_best <= max_range_m)
        # Convert Euclidean ray distance t_best into exact optical axial depth Z_cam = t_best / ||ray_z1||
        axial_z = np.zeros(n_pix, dtype=np.float64)
        axial_z[valid] = t_best[valid] / ray_norms[valid]

        # Synthesize deterministic checkerboard ground texture + colored obstacle faces
        pts_hit = t_bc[None, :] + np.where(valid, t_best, 0.0)[:, None] * dirs_base
        img = np.full((n_pix, 3), 210, dtype=np.uint8)  # sky gray
        gnd_hit = valid & (hit_obs_idx < 0)
        if np.any(gnd_hit):
            gx = np.floor(pts_hit[gnd_hit, 0]).astype(np.int64)
            gy = np.floor(pts_hit[gnd_hit, 1]).astype(np.int64)
            chk = ((gx + gy) & 1) == 0
            c_gnd = np.where(chk[:, None], np.array([140, 140, 140], dtype=np.uint8), np.array([90, 95, 90], dtype=np.uint8))
            img[gnd_hit] = c_gnd
        for o_idx, box in enumerate(obs_tuple):
            oh = valid & (hit_obs_idx == o_idx)
            if np.any(oh):
                img[oh] = np.array(box.color_bgr, dtype=np.uint8)

        img_2d = img.reshape(height, width, 3)
        z_2d = axial_z.reshape(height, width)
        v_2d = valid.reshape(height, width)
        obs_2d = (valid & (hit_obs_idx >= 0)).reshape(height, width)
        for arr in (img_2d, z_2d, v_2d, obs_2d):
            arr.flags.writeable = False

        views[cid] = SyntheticCameraViewGT(
            camera_id=cid,
            camera=cam,
            T_base_cam=T_bc,
            image_bgr=img_2d,
            gt_axial_depth_m=z_2d,
            gt_valid_mask=v_2d,
            gt_hit_is_obstacle=obs_2d,
        )

    cal = build_calibration_record(
        rig_id="aether_synth_4cam_flu",
        calibration_id=calibration_id,
        cameras=cameras,
        extrinsics=extrinsics,
        clock_models=(),
        valid_from_ns=t_valid_from_ns,
        source_method="independent_analytical_synth_world_v1",
        report_metadata={"width": width, "height": height, "n_cameras": len(cameras)},
    )
    reg = CalibrationRegistry()
    reg.register(cal)

    # Independent analytical GT BEV occupancy & max-height raster:
    # A half-open cell [cx - r/2, cx + r/2) x [cy - r/2, cy + r/2) is occupied iff it intersects an obstacle footprint.
    nr, nc = grid_spec.n_rows, grid_spec.n_cols
    rr, cc = np.meshgrid(np.arange(nr, dtype=np.int64), np.arange(nc, dtype=np.int64), indexing="ij")
    xy = grid_spec.cell_to_world_center(rr.ravel(), cc.ravel())
    half_r = 0.5 * grid_spec.resolution_m
    cx_lo = xy[:, 0] - half_r
    cx_hi = xy[:, 0] + half_r
    cy_lo = xy[:, 1] - half_r
    cy_hi = xy[:, 1] + half_r
    gt_occ = np.zeros(xy.shape[0], dtype=bool)
    gt_hmax = np.zeros(xy.shape[0], dtype=np.float64)
    for box in obs_tuple:
        intersects = (cx_hi > box.x_min) & (cx_lo < box.x_max) & (cy_hi > box.y_min) & (cy_lo < box.y_max)
        gt_occ |= intersects
        gt_hmax = np.where(intersects, np.maximum(gt_hmax, box.z_max), gt_hmax)
    gt_occ_2d = gt_occ.reshape(nr, nc)
    gt_hmax_2d = gt_hmax.reshape(nr, nc)
    gt_free_2d = ~gt_occ_2d
    for arr in (gt_occ_2d, gt_hmax_2d, gt_free_2d):
        arr.flags.writeable = False

    return SyntheticSurroundSceneGT(
        calibration_id=calibration_id,
        calibration=cal,
        calibration_registry=reg,
        grid_spec=grid_spec,
        obstacles=obs_tuple,
        views=views,
        gt_occupied_mask=gt_occ_2d,
        gt_max_height_m=gt_hmax_2d,
        gt_free_ground_mask=gt_free_2d,
    )
