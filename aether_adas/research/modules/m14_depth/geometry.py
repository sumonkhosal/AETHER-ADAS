"""
AETHER ADAS 2.0 — M14 Calibration-Aware Back-Projection, Stereo Disparity & Sparse Anchor Projection.

Enforces:
- F00 MetricValidityGate on every metric back-projection (refuses relative/display/uncalibrated depth).
- Exact K[0,1] AND K[1,0] skew checking via F00 validate_intrinsics_matrix (fixes M14 skew bug).
- Only explicitly implemented & verified camera models (NONE, PINHOLE_RADTAN).
- Exact signed int64 nanosecond skew checks (fixes M14 NaN timestamp bypass).
- Principal-point stereo disparity correction d_corr = d - (cx_left - cx_right).
- Analytical 3D point covariance propagation from depth uncertainty sigma_z_m.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np

from ...core.contracts import MetricValidityGate
from ...core.geometry import validate_se3
from ...core.time_sync import delta_ns, validate_timestamp_ns
from ...core.types import (
    DepthKind,
    MessageKey,
    Provenance,
    ReasonCode,
    readonly_array,
    validate_finite_float,
    validate_non_bool_int,
)
from ..m07_calibration.models import CalibratedCamera
from .representations import (
    DepthEstimate,
    METRIC_DEPTH_KINDS,
    build_depth_estimate,
    convert_metric_depth_representation,
    validate_depth_camera,
)


@dataclass(frozen=True)
class BackprojectedPointCloud:
    points_m: np.ndarray  # (N, 3) in target frame (camera optical or base_link)
    uv_px: np.ndarray  # (N, 2) source pixel indices
    depth_z_m: np.ndarray  # (N,) axial depth in camera optical frame
    sigma_z_m: Optional[np.ndarray]  # (N,) radial/axial std dev if available
    point_covariances_3x3: Optional[np.ndarray]  # (N, 3, 3) propagated 3D covariance in target frame
    frame_id: str
    calibration_id: str


def backproject_depth_with_uncertainty(
    depth: DepthEstimate,
    camera: CalibratedCamera,
    *,
    T_target_cam: Optional[np.ndarray] = None,
    target_frame_id: Optional[str] = None,
    expected_calibration_id: Optional[str] = None,
    stride: int = 1,
    max_age_ns: Optional[int] = None,
    reference_time_ns: Optional[int] = None,
    require_empirically_validated: bool = False,
) -> BackprojectedPointCloud:
    """
    Back-project a metric DepthEstimate into 3D points (camera optical or transformed target frame)
    with propagated 3D covariance Sigma_p = R (d d^T * sigma_z^2) R^T.

    Structurally rejects relative/display/invalid/uncalibrated/stale depth via F00 MetricValidityGate.
    """
    validate_depth_camera(camera)
    st = validate_non_bool_int(stride, "stride", min_value=1)

    gate = MetricValidityGate.check(
        depth.envelope,
        require_empirically_validated=require_empirically_validated,
        allow_degraded=False,
        max_age_ns=max_age_ns,
        reference_time_ns=reference_time_ns,
        expected_calibration_id=expected_calibration_id,
    )
    if not gate.eligible:
        raise ValueError(f"M14 backprojection rejected by MetricValidityGate: {gate.detail}")

    if depth.depth_kind not in METRIC_DEPTH_KINDS:
        raise ValueError(f"Non-metric depth_kind={depth.depth_kind.value} cannot be backprojected")
    if depth.shape != (camera.height, camera.width):
        raise ValueError(f"Depth shape {depth.shape} != camera shape {(camera.height, camera.width)}")

    # Ensure optical axial depth Z explicitly (converting RANGE_M / INVERSE_M properly)
    axial_est = (
        depth
        if depth.depth_kind == DepthKind.AXIAL_M
        else convert_metric_depth_representation(depth, DepthKind.AXIAL_M, camera=camera)
    )

    h, w = axial_est.shape
    rows_grid = np.arange(0, h, st, dtype=np.int64)
    cols_grid = np.arange(0, w, st, dtype=np.int64)
    uu, vv = np.meshgrid(cols_grid, rows_grid)
    sub_mask = axial_est.valid_mask[0:h:st, 0:w:st]
    sub_z = axial_est.values[0:h:st, 0:w:st]
    sub_sig = axial_est.sigma_z_m[0:h:st, 0:w:st] if axial_est.sigma_z_m is not None else None

    if not np.any(sub_mask):
        empty_pts = readonly_array(np.zeros((0, 3), dtype=np.float64), shape=(0, 3), name="pts")
        empty_uv = readonly_array(np.zeros((0, 2), dtype=np.float64), shape=(0, 2), name="uv")
        empty_z = readonly_array(np.zeros((0,), dtype=np.float64), shape=(0,), name="z")
        return BackprojectedPointCloud(
            points_m=empty_pts,
            uv_px=empty_uv,
            depth_z_m=empty_z,
            sigma_z_m=empty_z if sub_sig is not None else None,
            point_covariances_3x3=(
                readonly_array(np.zeros((0, 3, 3), dtype=np.float64), shape=(0, 3, 3), name="cov")
                if sub_sig is not None
                else None
            ),
            frame_id=target_frame_id or camera.optical_frame_id,
            calibration_id=depth.envelope.calibration_id or "",
        )

    uv_sel = np.column_stack([uu[sub_mask].astype(np.float64), vv[sub_mask].astype(np.float64)])
    z_sel = sub_z[sub_mask].astype(np.float64)
    sig_sel = sub_sig[sub_mask].astype(np.float64) if sub_sig is not None else None

    rays_z1, ok_r = camera.unproject_rays(uv_sel, normalize=False)
    uv_sel = uv_sel[ok_r]
    z_sel = z_sel[ok_r]
    rays_z1 = rays_z1[ok_r]
    if sig_sel is not None:
        sig_sel = sig_sel[ok_r]

    pts_cam = rays_z1 * z_sel[:, None]

    if T_target_cam is not None:
        T = validate_se3(T_target_cam, name="T_target_cam")
        R = T[:3, :3]
        t = T[:3, 3]
        pts_out = pts_cam @ R.T + t[None, :]
        dir_out = rays_z1 @ R.T
        frame_out = target_frame_id or "target_frame"
    else:
        pts_out = pts_cam
        dir_out = rays_z1
        frame_out = camera.optical_frame_id

    cov_out: Optional[np.ndarray] = None
    if sig_sel is not None:
        var_z = np.square(np.where(sig_sel > 0.0, sig_sel, 0.0))
        # Sigma_i = var_z_i * (dir_i dir_i^T)
        cov_out = (dir_out[:, :, None] * dir_out[:, None, :]) * var_z[:, None, None]
        cov_out.flags.writeable = False
        sig_sel.flags.writeable = False

    pts_out.flags.writeable = False
    uv_sel.flags.writeable = False
    z_sel.flags.writeable = False
    return BackprojectedPointCloud(
        points_m=pts_out,
        uv_px=uv_sel,
        depth_z_m=z_sel,
        sigma_z_m=sig_sel,
        point_covariances_3x3=cov_out,
        frame_id=frame_out,
        calibration_id=depth.envelope.calibration_id or "",
    )


def disparity_to_metric_depth(
    disparity_px: np.ndarray,
    left_camera: CalibratedCamera,
    baseline_m: float,
    *,
    right_cx_px: Optional[float] = None,
    run_id: str,
    epoch: int,
    source_id: str,
    seq: int,
    t_capture_ns: int,
    t_measurement_ns: int,
    image_key: MessageKey,
    provenance: Provenance,
    calibration_id: str,
    valid_mask: Optional[np.ndarray] = None,
    min_depth_m: float = 0.2,
    max_depth_m: float = 80.0,
    sigma_disparity_px: float = 0.5,
    sigma_baseline_m: float = 0.0,
    sigma_focal_px: float = 0.0,
) -> DepthEstimate:
    """
    Convert rectified stereo disparity (px) to metric AXIAL_M depth with exact principal-point
    difference correction d_corr = d - (cx_left - cx_right) and first-order uncertainty propagation.
    """
    validate_depth_camera(left_camera)
    B = validate_finite_float(baseline_m, "baseline_m", strictly_positive=True)
    min_d = validate_finite_float(min_depth_m, "min_depth_m", strictly_positive=True)
    max_d = validate_finite_float(max_depth_m, "max_depth_m", strictly_positive=True)
    sig_d = validate_finite_float(sigma_disparity_px, "sigma_disparity_px", strictly_positive=True)
    sig_b = validate_finite_float(sigma_baseline_m, "sigma_baseline_m", min_value=0.0)
    sig_f = validate_finite_float(sigma_focal_px, "sigma_focal_px", min_value=0.0)

    disp = np.asarray(disparity_px, dtype=np.float64)
    if disp.shape != (left_camera.height, left_camera.width):
        raise ValueError(f"Disparity shape {disp.shape} != camera shape {(left_camera.height, left_camera.width)}")

    fx = float(left_camera.K[0, 0])
    cx_l = float(left_camera.K[0, 2])
    cx_r = cx_l if right_cx_px is None else validate_finite_float(right_cx_px, "right_cx_px")
    d_corr = disp - (cx_l - cx_r)

    mask = np.isfinite(d_corr) & (d_corr > 0.0)
    if valid_mask is not None:
        vm = np.asarray(valid_mask, dtype=bool)
        if vm.shape != disp.shape:
            raise ValueError("valid_mask shape mismatch")
        mask &= vm

    z = np.zeros_like(disp)
    z[mask] = (fx * B) / d_corr[mask]
    mask &= (z >= min_d) & (z <= max_d)
    z[~mask] = 0.0

    sig_z = np.zeros_like(disp)
    if np.any(mask):
        rel_var = (sig_d / d_corr[mask]) ** 2 + (sig_b / B) ** 2 + (sig_f / fx) ** 2
        sig_z[mask] = z[mask] * np.sqrt(rel_var)

    return build_depth_estimate(
        raw_values=z,
        depth_kind=DepthKind.AXIAL_M,
        run_id=run_id,
        epoch=epoch,
        source_id=source_id,
        seq=seq,
        t_capture_ns=t_capture_ns,
        t_measurement_ns=t_measurement_ns,
        frame_id=left_camera.optical_frame_id,
        image_key=image_key,
        provenance=provenance,
        calibration_id=calibration_id,
        valid_mask=mask,
        sigma_z_m=sig_z,
        min_depth_m=min_d,
        max_depth_m=max_d,
        scale_model="stereo_rectified_baseline_v1",
        extra_diagnostics={"baseline_m": B, "cx_diff_px": cx_l - cx_r},
    )


def project_metric_points_to_depth(
    points_sensor_m: np.ndarray,
    camera: CalibratedCamera,
    T_cam_sensor: np.ndarray,
    *,
    sensor_timestamp_ns: int,
    image_timestamp_ns: int,
    max_skew_ns: int = 20_000_000,
    run_id: str,
    epoch: int,
    source_id: str,
    seq: int,
    image_key: MessageKey,
    provenance: Provenance,
    calibration_id: str,
    sigma_z_scalar_m: Optional[float] = None,
    min_depth_m: float = 0.2,
    max_depth_m: float = 80.0,
) -> DepthEstimate:
    """
    Project sparse 3D metric points (e.g., LiDAR) into a z-buffered AXIAL_M depth image.
    Uses exact signed int64 nanosecond skew checks (fixes M14 NaN timestamp bypass).
    """
    validate_depth_camera(camera)
    T_cs = validate_se3(T_cam_sensor, name="T_cam_sensor")
    ts = validate_timestamp_ns(sensor_timestamp_ns, "sensor_timestamp_ns")
    ti = validate_timestamp_ns(image_timestamp_ns, "image_timestamp_ns")
    tol = validate_timestamp_ns(max_skew_ns, "max_skew_ns", allow_negative=False)

    pts = np.asarray(points_sensor_m, dtype=np.float64)
    if pts.ndim != 2 or pts.shape[1] != 3:
        raise ValueError(f"points_sensor_m must have shape (N, 3), got {pts.shape}")

    skew = abs(delta_ns(ts, ti))
    if skew > tol:
        return build_depth_estimate(
            raw_values=np.zeros((camera.height, camera.width), dtype=np.float64),
            depth_kind=DepthKind.AXIAL_M,
            run_id=run_id,
            epoch=epoch,
            source_id=source_id,
            seq=seq,
            t_capture_ns=max(ts, ti),
            t_measurement_ns=ti,
            frame_id=camera.optical_frame_id,
            image_key=image_key,
            provenance=provenance,
            calibration_id=calibration_id,
            extra_reasons=(ReasonCode.BAD_SYNC,),
            extra_diagnostics={"skew_ns": skew, "max_skew_ns": tol},
            force_invalid=True,
        )

    finite_rows = np.all(np.isfinite(pts), axis=1)
    pts_f = pts[finite_rows]
    pts_cam = pts_f @ T_cs[:3, :3].T + T_cs[:3, 3][None, :]
    z = pts_cam[:, 2]
    in_z = (z >= min_depth_m) & (z <= max_depth_m)
    pts_cam = pts_cam[in_z]
    z = z[in_z]

    uv, ok = camera.project_points(pts_cam, min_z_m=min_depth_m, check_image_bounds=True)
    uv = uv[ok]
    z = z[ok]

    depth_img = np.full((camera.height, camera.width), np.inf, dtype=np.float64)
    if uv.shape[0] > 0:
        cols = np.rint(uv[:, 0]).astype(np.int64)
        rows = np.rint(uv[:, 1]).astype(np.int64)
        inside = (cols >= 0) & (cols < camera.width) & (rows >= 0) & (rows < camera.height)
        np.minimum.at(depth_img, (rows[inside], cols[inside]), z[inside])

    valid_mask = np.isfinite(depth_img)
    depth_clean = np.where(valid_mask, depth_img, 0.0)
    sigma_arr: Optional[np.ndarray] = None
    if sigma_z_scalar_m is not None:
        s_val = validate_finite_float(sigma_z_scalar_m, "sigma_z_scalar_m", strictly_positive=True)
        sigma_arr = np.where(valid_mask, s_val, 0.0)

    return build_depth_estimate(
        raw_values=depth_clean,
        depth_kind=DepthKind.AXIAL_M,
        run_id=run_id,
        epoch=epoch,
        source_id=source_id,
        seq=seq,
        t_capture_ns=max(ts, ti),
        t_measurement_ns=ti,
        frame_id=camera.optical_frame_id,
        image_key=image_key,
        provenance=provenance,
        calibration_id=calibration_id,
        valid_mask=valid_mask,
        sigma_z_m=sigma_arr,
        min_depth_m=min_depth_m,
        max_depth_m=max_depth_m,
        scale_model="sparse_metric_sensor_zbuffer_v1",
        extra_diagnostics={"projected_points": int(np.sum(valid_mask)), "skew_ns": skew},
    )
