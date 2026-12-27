"""
AETHER ADAS 2.0 — M08 Calibrated Multi-Camera Projection, Ground-Plane IPM & Visual Panorama.

Fixes all geometry/stitching defects identified in M08 handover v0.1.1:
1. Canonical FLU base_link (+x forward, +y left, +z up) with explicit upward normal [0, 0, +1].
2. Exact F00 BevGridSpec half-open [x_min, x_max) x [y_min, y_max) cell centers & boundaries.
3. Enforces right-handed non-mirrored panorama triad det([right, forward, up]) == +1.
4. Enforces strict causal int64 ns timestamp skew & staleness checks (rejects future/bool/float).
5. Uses M07 CalibratedCamera (supports distorted models + optional valid_pixel_mask).
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import cv2
import numpy as np

from ...core.geometry import (
    BevGridSpec,
    FRAME_BASE_LINK,
    intersect_ground_plane,
    quaternion_xyzw_to_rotation,
    se3_from_rt,
    se3_inv,
    validate_se3,
)
from ...core.time_sync import delta_ns, validate_timestamp_ns
from ...core.types import ReasonCode, readonly_array, validate_finite_float, validate_non_bool_int
from ..m07_calibration.models import CalibratedCamera
from ..m07_calibration.registry import CalibrationRegistry
from .types import CameraFrameInput, GroundIpmResult, PanoramaResult, SurroundOutputKind


def _unit_vec(v: Sequence[float], name: str) -> np.ndarray:
    a = readonly_array(v, dtype=np.float64, shape=(3,), finite=True, name=name)
    n = float(np.linalg.norm(a))
    if n <= 1e-12:
        raise ValueError(f"{name} must be non-zero")
    out = a / n
    out.flags.writeable = False
    return out


def validate_panorama_basis(
    forward: Sequence[float],
    right: Sequence[float],
    up: Sequence[float],
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Validate orthonormal right-handed non-mirrored viewing triad (forward, right, up).

    In right-handed coordinates (e.g., FLU: forward=[1,0,0], right=[0,-1,0], up=[0,0,1]),
    a non-mirrored camera viewer satisfies:
        (right x forward) . up == +1   <=>   det([right, forward, up]) == +1.
    Rejects mirrored triads (fixing M08 v0.1.1 audit bug #3).
    """
    f = _unit_vec(forward, "forward")
    r = _unit_vec(right, "right")
    u = _unit_vec(up, "up")
    B_rfu = np.column_stack([r, f, u])
    if float(np.max(np.abs(B_rfu.T @ B_rfu - np.eye(3)))) > 1e-6:
        raise ValueError("Panorama basis (forward, right, up) must be mutually orthogonal")
    det_rfu = float(np.linalg.det(B_rfu))
    if abs(det_rfu - 1.0) > 1e-6:
        raise ValueError(
            f"Panorama basis is mirrored / wrong-handed: det([right, forward, up])={det_rfu:.6f} (expected +1.0). "
            "In FLU (+x fwd, +y left, +z up), right is [0, -1, 0]."
        )
    return f, r, u


def project_base_points_to_camera(
    points_base: np.ndarray,
    camera: CalibratedCamera,
    T_base_cam: np.ndarray,
    *,
    check_image_bounds: bool = True,
) -> Tuple[np.ndarray, np.ndarray]:
    """Project 3D base_link (FLU) points (N, 3) into camera pixel coordinates (N, 2)."""
    T_bc = validate_se3(T_base_cam, name="T_base_cam")
    T_cb = se3_inv(T_bc)
    pts = readonly_array(points_base, dtype=np.float64, shape=(None, 3), finite=True, name="points_base")
    pts_cam = pts @ T_cb[:3, :3].T + T_cb[:3, 3][None, :]
    return camera.project_points(pts_cam, check_image_bounds=check_image_bounds)


def ground_plane_ipm_pixel_to_base(
    uv_px: np.ndarray,
    camera: CalibratedCamera,
    T_base_cam: np.ndarray,
    *,
    ground_z_m: float = 0.0,
    min_denom: float = 1e-4,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Inverse perspective mapping: intersect calibrated camera rays with horizontal FLU plane z = ground_z_m
    (explicit upward normal [0, 0, +1], plane equation [0,0,1]^T p - ground_z_m = 0).

    Handles both DistortionModel.NONE and distorted cameras by undistorting rays first.
    Zeroes invalid rows with valid_mask=False (never returns NaN).
    """
    T_bc = validate_se3(T_base_cam, name="T_base_cam")
    gz = validate_finite_float(ground_z_m, "ground_z_m")
    rays_cam, ok_ray = camera.unproject_rays(uv_px, normalize=True)
    n_pts = rays_cam.shape[0]
    pts_out = np.zeros((n_pts, 3), dtype=np.float64)
    valid_out = np.zeros((n_pts,), dtype=bool)
    if not np.any(ok_ray):
        pts_out.flags.writeable = False
        valid_out.flags.writeable = False
        return pts_out, valid_out

    # Canonical upward FLU ground normal: +z = [0, 0, +1]
    n_up = np.array([0.0, 0.0, 1.0], dtype=np.float64)
    o = T_bc[:3, 3]
    R = T_bc[:3, :3]
    rays_base = rays_cam[ok_ray] @ R.T
    denom = rays_base @ n_up
    numer = -(float(np.dot(n_up, o)) - gz)

    ok_sub = np.abs(denom) >= min_denom
    lam = np.zeros(rays_base.shape[0], dtype=np.float64)
    lam[ok_sub] = numer / denom[ok_sub]
    ok_sub &= (lam > 0.0) & np.isfinite(lam)

    idx_ok = np.flatnonzero(ok_ray)
    good_idx = idx_ok[ok_sub]
    if good_idx.size > 0:
        pts_out[good_idx] = o[None, :] + lam[ok_sub, None] * rays_base[ok_sub]
        valid_out[good_idx] = True

    pts_out.flags.writeable = False
    valid_out.flags.writeable = False
    return pts_out, valid_out


def _check_frame_bundle_sync(
    expected_camera_ids: Sequence[str],
    frames: Mapping[str, CameraFrameInput],
    reference_time_ns: int,
    expected_calibration_id: str,
    *,
    max_skew_ns: int,
    max_age_ns: int,
    allow_partial: bool,
) -> Tuple[List[CameraFrameInput], List[str], List[ReasonCode], Dict[str, Any]]:
    """
    Validate exact int64 ns causal timestamps, calibration IDs, pairwise skew, and staleness.
    Returns (accepted_frames, rejected_or_missing_ids, reasons, sync_diagnostics).
    """
    ref_ns = validate_timestamp_ns(reference_time_ns, "reference_time_ns")
    tol_skew = validate_timestamp_ns(max_skew_ns, "max_skew_ns", allow_negative=False)
    tol_age = validate_timestamp_ns(max_age_ns, "max_age_ns", allow_negative=False)

    accepted: List[CameraFrameInput] = []
    missing_or_bad: List[str] = []
    reasons: List[ReasonCode] = []

    for cid in sorted(expected_camera_ids):
        if cid not in frames:
            missing_or_bad.append(cid)
            reasons.append(ReasonCode.NO_SENSOR)
            continue
        fr = frames[cid]
        if fr.camera_id != cid:
            missing_or_bad.append(cid)
            reasons.append(ReasonCode.INVALID_EVIDENCE)
            continue
        if fr.calibration_id != expected_calibration_id:
            missing_or_bad.append(cid)
            reasons.append(ReasonCode.NO_CALIBRATION)
            continue
        if fr.t_capture_ns > ref_ns or fr.t_measurement_ns > ref_ns:
            # Strict causality: reject future timestamps!
            missing_or_bad.append(cid)
            reasons.append(ReasonCode.OUT_OF_ORDER)
            continue
        age_ns = delta_ns(ref_ns, fr.t_measurement_ns)
        if age_ns > tol_age:
            missing_or_bad.append(cid)
            reasons.append(ReasonCode.STALE_INPUT)
            continue
        accepted.append(fr)

    if len(accepted) >= 2:
        times = [f.t_measurement_ns for f in accepted]
        spread_ns = max(times) - min(times)
        if spread_ns > tol_skew:
            reasons.append(ReasonCode.BAD_SYNC)
            if not allow_partial:
                return [], list(sorted(expected_camera_ids)), list(dict.fromkeys(reasons)), {
                    "spread_ns": spread_ns,
                    "max_skew_ns": tol_skew,
                    "sync_failed": True,
                }
            # Keep only frames within tol_skew of newest accepted timestamp
            t_max = max(times)
            kept: List[CameraFrameInput] = []
            for f in accepted:
                if (t_max - f.t_measurement_ns) <= tol_skew:
                    kept.append(f)
                else:
                    missing_or_bad.append(f.camera_id)
            accepted = kept
    else:
        spread_ns = 0

    if missing_or_bad and not allow_partial:
        return [], sorted(set(missing_or_bad)), list(dict.fromkeys(reasons)), {
            "spread_ns": spread_ns,
            "missing_or_bad": sorted(set(missing_or_bad)),
        }

    return accepted, sorted(set(missing_or_bad)), list(dict.fromkeys(reasons)), {
        "spread_ns": spread_ns,
        "accepted_count": len(accepted),
        "missing_or_rejected_count": len(set(missing_or_bad)),
    }


def _blend_warped_views(
    warped_imgs: Sequence[np.ndarray],
    weights: Sequence[np.ndarray],
    valids: Sequence[np.ndarray],
    *,
    blend: str = "feather",
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, Optional[float]]:
    """Blend warped camera images with explicit visibility, source_count, owner_index, and overlap MAE."""
    if blend not in ("feather", "owner"):
        raise ValueError(f"Unsupported blend mode {blend!r}; expected 'feather' or 'owner'")
    h, w = valids[0].shape
    n_cams = len(warped_imgs)
    source_count = np.zeros((h, w), dtype=np.uint16)
    for v in valids:
        source_count += v.astype(np.uint16)
    vis = source_count > 0

    w_stack = np.stack(weights, axis=0)  # (C, H, W)
    owner = np.argmax(w_stack, axis=0).astype(np.int32)
    owner[~vis] = -1

    out = np.zeros((h, w, 3), dtype=np.uint8)
    if blend == "owner":
        for i, img in enumerate(warped_imgs):
            sel = owner == i
            out[sel] = img[sel]
    else:
        acc = np.zeros((h, w, 3), dtype=np.float64)
        w_sum = np.zeros((h, w), dtype=np.float64)
        for img, wt, v in zip(warped_imgs, weights, valids):
            wf = np.where(v, wt.astype(np.float64), 0.0)
            acc += img.astype(np.float64) * wf[:, :, None]
            w_sum += wf
        safe = w_sum > 0.0
        out[safe] = np.clip(np.rint(acc[safe] / w_sum[safe, None]), 0.0, 255.0).astype(np.uint8)

    # Pairwise overlap photometric consistency MAE (8-bit)
    overlap_diffs: List[float] = []
    for i in range(n_cams):
        for j in range(i + 1, n_cams):
            ov = valids[i] & valids[j]
            if np.any(ov):
                diff = np.mean(np.abs(warped_imgs[i][ov].astype(np.float64) - warped_imgs[j][ov].astype(np.float64)))
                overlap_diffs.append(float(diff))
    overlap_mae = float(np.mean(overlap_diffs)) if overlap_diffs else None

    out.flags.writeable = False
    vis.flags.writeable = False
    source_count.flags.writeable = False
    owner.flags.writeable = False
    return out, vis, source_count, owner, overlap_mae


def render_ground_plane_ipm(
    calibration_registry: CalibrationRegistry,
    calibration_id: str,
    camera_ids: Sequence[str],
    frames: Mapping[str, CameraFrameInput],
    grid_spec: BevGridSpec,
    reference_time_ns: int,
    *,
    ground_z_m: float = 0.0,
    blend: str = "feather",
    max_skew_ns: int = 10_000_000,
    max_age_ns: int = 250_000_000,
    allow_partial_cameras: bool = True,
) -> GroundIpmResult:
    """
    Render conditional flat-ground-plane IPM on canonical F00 BevGridSpec in FLU base_link.
    Explicitly warns that elevated (non-planar) objects distort onto incorrect ground locations.
    """
    if grid_spec.frame_id != FRAME_BASE_LINK:
        raise ValueError(f"Ground IPM requires grid_spec.frame_id={FRAME_BASE_LINK!r}, got {grid_spec.frame_id!r}")

    accepted, missing_bad, reasons, sync_diag = _check_frame_bundle_sync(
        camera_ids,
        frames,
        reference_time_ns,
        calibration_id,
        max_skew_ns=max_skew_ns,
        max_age_ns=max_age_ns,
        allow_partial=allow_partial_cameras,
    )
    nr, nc = grid_spec.n_rows, grid_spec.n_cols
    if not accepted:
        empty_img = readonly_array(np.zeros((nr, nc, 3), dtype=np.uint8), dtype=np.uint8, shape=(nr, nc, 3), name="img")
        empty_vis = readonly_array(np.zeros((nr, nc), dtype=bool), dtype=bool, shape=(nr, nc), name="vis")
        full_unk = readonly_array(np.ones((nr, nc), dtype=bool), dtype=bool, shape=(nr, nc), name="unk")
        empty_sc = readonly_array(np.zeros((nr, nc), dtype=np.uint16), dtype=np.uint16, shape=(nr, nc), name="sc")
        empty_ow = readonly_array(np.full((nr, nc), -1, dtype=np.int32), dtype=np.int32, shape=(nr, nc), name="ow")
        return GroundIpmResult(
            output_kind=SurroundOutputKind.GROUND_PLANE_IPM,
            grid_spec=grid_spec,
            image_bgr=empty_img,
            visibility_mask=empty_vis,
            unknown_mask=full_unk,
            source_count=empty_sc,
            owner_index=empty_ow,
            camera_ids=(),
            missing_camera_ids=tuple(missing_bad),
            reference_time_ns=reference_time_ns,
            calibration_id=calibration_id,
            overlap_mae_8bit=None,
            planar_assumption_warning="CONDITIONAL_GROUND_PLANE_ONLY_ELEVATED_OBJECTS_DISTORTED",
            reasons=tuple(reasons) if reasons else (ReasonCode.NO_SENSOR,),
            diagnostics=tuple(sorted(sync_diag.items())),
        )

    # Exact F00 BevGridSpec cell centers in FLU base_link
    rr, cc = np.meshgrid(np.arange(nr, dtype=np.int64), np.arange(nc, dtype=np.int64), indexing="ij")
    xy_centers = grid_spec.cell_to_world_center(rr.ravel(), cc.ravel())
    pts_base = np.column_stack([xy_centers, np.full(xy_centers.shape[0], float(ground_z_m), dtype=np.float64)])

    warped_imgs: List[np.ndarray] = []
    weights: List[np.ndarray] = []
    valids: List[np.ndarray] = []
    used_ids: List[str] = []

    for fr in accepted:
        if fr.image_bgr is None:
            missing_bad.append(fr.camera_id)
            reasons.append(ReasonCode.NO_EVIDENCE)
            continue
        cam = calibration_registry.get_camera(calibration_id, fr.camera_id)
        ext = calibration_registry.get_extrinsic(calibration_id, fr.camera_id, expected_parent_frame=FRAME_BASE_LINK)
        T_bc = se3_from_rt(quaternion_xyzw_to_rotation(ext.quaternion_xyzw), ext.translation_m)
        uv, ok = project_base_points_to_camera(pts_base, cam, T_bc, check_image_bounds=True)
        # Strict bilinear remap bounds [0, w-1] x [0, h-1]
        u = uv[:, 0].reshape(nr, nc)
        v = uv[:, 1].reshape(nr, nc)
        ok_2d = ok.reshape(nr, nc) & (u >= 0.0) & (u <= float(cam.width - 1)) & (v >= 0.0) & (v <= float(cam.height - 1))
        if fr.valid_pixel_mask is not None:
            ui = np.clip(np.rint(u).astype(np.int64), 0, cam.width - 1)
            vi = np.clip(np.rint(v).astype(np.int64), 0, cam.height - 1)
            ok_2d &= fr.valid_pixel_mask[vi, ui]

        map_x = np.where(ok_2d, u, -1.0).astype(np.float32)
        map_y = np.where(ok_2d, v, -1.0).astype(np.float32)
        warped = cv2.remap(
            fr.image_bgr, map_x, map_y, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0
        )
        edge = np.minimum(np.minimum(u, v), np.minimum(float(cam.width - 1) - u, float(cam.height - 1) - v))
        wt = np.where(ok_2d, np.maximum(1.0, edge), 0.0).astype(np.float32)

        warped_imgs.append(warped)
        weights.append(wt)
        valids.append(ok_2d)
        used_ids.append(fr.camera_id)

    if not warped_imgs:
        return render_ground_plane_ipm(
            calibration_registry, calibration_id, (), {}, grid_spec, reference_time_ns, allow_partial_cameras=True
        )

    out, vis, sc, owner, ov_mae = _blend_warped_views(warped_imgs, weights, valids, blend=blend)
    unk = (~vis).copy()
    unk.flags.writeable = False
    diag = dict(sync_diag)
    diag["visibility_coverage"] = float(np.mean(vis))
    diag["unknown_coverage"] = float(np.mean(unk))
    diag["overlap_coverage"] = float(np.mean(sc >= 2))
    return GroundIpmResult(
        output_kind=SurroundOutputKind.GROUND_PLANE_IPM,
        grid_spec=grid_spec,
        image_bgr=out,
        visibility_mask=vis,
        unknown_mask=unk,
        source_count=sc,
        owner_index=owner,
        camera_ids=tuple(used_ids),
        missing_camera_ids=tuple(sorted(set(missing_bad))),
        reference_time_ns=reference_time_ns,
        calibration_id=calibration_id,
        overlap_mae_8bit=ov_mae,
        planar_assumption_warning="CONDITIONAL_GROUND_PLANE_ONLY_ELEVATED_OBJECTS_DISTORTED",
        reasons=tuple(dict.fromkeys(reasons)),
        diagnostics=tuple(sorted(diag.items())),
    )


def render_visual_panorama(
    calibration_registry: CalibrationRegistry,
    calibration_id: str,
    camera_ids: Sequence[str],
    frames: Mapping[str, CameraFrameInput],
    reference_time_ns: int,
    *,
    width: int = 360,
    height: int = 90,
    projection_mode: str = "spherical",
    vertical_fov_rad: float = math.pi / 2.0,
    forward: Sequence[float] = (1.0, 0.0, 0.0),
    right: Sequence[float] = (0.0, -1.0, 0.0),
    up: Sequence[float] = (0.0, 0.0, 1.0),
    blend: str = "feather",
    max_skew_ns: int = 10_000_000,
    max_age_ns: int = 250_000_000,
    allow_partial_cameras: bool = True,
) -> PanoramaResult:
    """
    Render display-only visual surround panorama with enforced right-handed basis
    det([right, forward, up]) == +1 (fixing M08 mirrored panorama bug).
    """
    w = validate_non_bool_int(width, "width", min_value=16)
    h = validate_non_bool_int(height, "height", min_value=8)
    if projection_mode not in ("spherical", "cylindrical"):
        raise ValueError(f"Unsupported projection_mode={projection_mode!r}")
    vfov = validate_finite_float(vertical_fov_rad, "vertical_fov_rad", min_value=0.1, max_value=math.pi - 0.05)
    f, r, u_vec = validate_panorama_basis(forward, right, up)

    accepted, missing_bad, reasons, sync_diag = _check_frame_bundle_sync(
        camera_ids,
        frames,
        reference_time_ns,
        calibration_id,
        max_skew_ns=max_skew_ns,
        max_age_ns=max_age_ns,
        allow_partial=allow_partial_cameras,
    )
    if not accepted:
        empty_img = readonly_array(np.zeros((h, w, 3), dtype=np.uint8), dtype=np.uint8, shape=(h, w, 3), name="img")
        empty_vis = readonly_array(np.zeros((h, w), dtype=bool), dtype=bool, shape=(h, w), name="vis")
        full_unk = readonly_array(np.ones((h, w), dtype=bool), dtype=bool, shape=(h, w), name="unk")
        empty_sc = readonly_array(np.zeros((h, w), dtype=np.uint16), dtype=np.uint16, shape=(h, w), name="sc")
        empty_ow = readonly_array(np.full((h, w), -1, dtype=np.int32), dtype=np.int32, shape=(h, w), name="ow")
        return PanoramaResult(
            output_kind=SurroundOutputKind.VISUAL_PANORAMA,
            projection_mode=projection_mode,
            image_bgr=empty_img,
            visibility_mask=empty_vis,
            unknown_mask=full_unk,
            source_count=empty_sc,
            owner_index=empty_ow,
            camera_ids=(),
            missing_camera_ids=tuple(missing_bad),
            frame_id=FRAME_BASE_LINK,
            reference_time_ns=reference_time_ns,
            calibration_id=calibration_id,
            overlap_mae_8bit=None,
            reasons=tuple(reasons) if reasons else (ReasonCode.NO_SENSOR,),
            diagnostics=tuple(sorted(sync_diag.items())),
        )

    az = ((np.arange(w, dtype=np.float64) + 0.5) / float(w)) * (2.0 * math.pi) - math.pi  # [-pi, pi)
    el = (0.5 - (np.arange(h, dtype=np.float64) + 0.5) / float(h)) * vfov
    az_g, el_g = np.meshgrid(az, el)
    horiz = np.cos(az_g)[..., None] * f[None, None, :] + np.sin(az_g)[..., None] * r[None, None, :]
    if projection_mode == "spherical":
        dirs_base = np.cos(el_g)[..., None] * horiz + np.sin(el_g)[..., None] * u_vec[None, None, :]
    else:
        y_cyl = (0.5 - (np.arange(h, dtype=np.float64) + 0.5) / float(h)) * (2.0 * math.tan(vfov / 2.0))
        _, yc_g = np.meshgrid(az, y_cyl)
        dirs_base = horiz + yc_g[..., None] * u_vec[None, None, :]
    dirs_flat = dirs_base.reshape(-1, 3)

    warped_imgs: List[np.ndarray] = []
    weights: List[np.ndarray] = []
    valids: List[np.ndarray] = []
    used_ids: List[str] = []

    for fr in accepted:
        if fr.image_bgr is None:
            missing_bad.append(fr.camera_id)
            continue
        cam = calibration_registry.get_camera(calibration_id, fr.camera_id)
        ext = calibration_registry.get_extrinsic(calibration_id, fr.camera_id, expected_parent_frame=FRAME_BASE_LINK)
        R_bc = quaternion_xyzw_to_rotation(ext.quaternion_xyzw)
        dirs_cam = dirs_flat @ R_bc  # R_bc^T @ d_base
        uv, ok = cam.project_points(dirs_cam, check_image_bounds=True)
        u = uv[:, 0].reshape(h, w)
        v = uv[:, 1].reshape(h, w)
        ok_2d = ok.reshape(h, w) & (u >= 0.0) & (u <= float(cam.width - 1)) & (v >= 0.0) & (v <= float(cam.height - 1))
        map_x = np.where(ok_2d, u, -1.0).astype(np.float32)
        map_y = np.where(ok_2d, v, -1.0).astype(np.float32)
        warped = cv2.remap(
            fr.image_bgr, map_x, map_y, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0
        )
        edge = np.minimum(np.minimum(u, v), np.minimum(float(cam.width - 1) - u, float(cam.height - 1) - v))
        wt = np.where(ok_2d, np.maximum(1.0, edge), 0.0).astype(np.float32)
        warped_imgs.append(warped)
        weights.append(wt)
        valids.append(ok_2d)
        used_ids.append(fr.camera_id)

    out, vis, sc, owner, ov_mae = _blend_warped_views(warped_imgs, weights, valids, blend=blend)
    unk = (~vis).copy()
    unk.flags.writeable = False
    diag = dict(sync_diag)
    diag["display_only_non_metric"] = True
    diag["visibility_coverage"] = float(np.mean(vis))
    return PanoramaResult(
        output_kind=SurroundOutputKind.VISUAL_PANORAMA,
        projection_mode=projection_mode,
        image_bgr=out,
        visibility_mask=vis,
        unknown_mask=unk,
        source_count=sc,
        owner_index=owner,
        camera_ids=tuple(used_ids),
        missing_camera_ids=tuple(sorted(set(missing_bad))),
        frame_id=FRAME_BASE_LINK,
        reference_time_ns=reference_time_ns,
        calibration_id=calibration_id,
        overlap_mae_8bit=ov_mae,
        reasons=tuple(dict.fromkeys(reasons)),
        diagnostics=tuple(sorted(diag.items())),
    )
