"""
AETHER ADAS 2.0 — M07 Calibrated Camera Model, Rectification & Validation Contracts.

Uses F00 canonical frames, DistortionModel, CameraIntrinsics, RigidTransform,
and pixel-center conventions exclusively. Zero GPU/PyTorch imports.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, Optional, Tuple

import cv2
import numpy as np

from ...core.contracts import CameraIntrinsics, TransformEstimate
from ...core.covariance import validate_covariance
from ...core.geometry import (
    camera_optical_frame,
    project_pinhole,
    transform_intrinsics_crop_resize,
    validate_intrinsics_matrix,
)
from ...core.types import (
    DistortionModel,
    ReasonCode,
    readonly_array,
    validate_finite_float,
    validate_non_bool_int,
    validate_nonempty_str,
)


def _check_2d_points(arr: Any, cols: int, name: str) -> np.ndarray:
    """Strictly validate (N, cols) float64 array without silent reshaping across axes."""
    a = readonly_array(arr, dtype=np.float64, finite=True, name=name)
    if a.ndim != 2 or a.shape[1] != cols:
        raise ValueError(f"{name} must have shape (N, {cols}), got {a.shape}")
    return a


@dataclass(frozen=True)
class CalibratedCamera:
    """
    Executable F00-native calibrated camera model supporting:
    - DistortionModel.NONE (rectified pinhole, 0 coeffs)
    - DistortionModel.PINHOLE_RADTAN (5 or 8 Brown-Conrady coeffs)
    - DistortionModel.FISHEYE_EQUIDISTANT (4 Kannala-Brandt coeffs)
    """

    intrinsics: CameraIntrinsics
    intrinsic_covariance: Optional[np.ndarray] = None

    def __post_init__(self) -> None:
        if not isinstance(self.intrinsics, CameraIntrinsics):
            raise TypeError("intrinsics must be F00 CameraIntrinsics")
        if self.intrinsic_covariance is not None:
            cov = validate_covariance(self.intrinsic_covariance, name="intrinsic_covariance")
            object.__setattr__(self, "intrinsic_covariance", cov)

    @property
    def camera_id(self) -> str:
        return self.intrinsics.camera_id

    @property
    def optical_frame_id(self) -> str:
        return camera_optical_frame(self.intrinsics.camera_id)

    @property
    def K(self) -> np.ndarray:
        return self.intrinsics.K

    @property
    def D(self) -> np.ndarray:
        return np.array(self.intrinsics.distortion_coeffs, dtype=np.float64)

    @property
    def width(self) -> int:
        return self.intrinsics.width

    @property
    def height(self) -> int:
        return self.intrinsics.height

    @property
    def distortion_model(self) -> DistortionModel:
        return self.intrinsics.distortion_model

    def project_points(
        self,
        points_cam: np.ndarray,
        *,
        min_z_m: float = 1e-9,
        check_image_bounds: bool = False,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Project 3D optical-frame points (N, 3) into pixel coordinates (N, 2).
        Handles empty arrays safely and marks Z <= min_z_m invalid without crashing.
        """
        pts = _check_2d_points(points_cam, 3, "points_cam")
        n = pts.shape[0]
        if n == 0:
            uv_empty = readonly_array(np.zeros((0, 2), dtype=np.float64), shape=(0, 2), name="uv")
            v_empty = readonly_array(np.zeros((0,), dtype=bool), dtype=bool, shape=(0,), name="valid")
            return uv_empty, v_empty

        if self.distortion_model == DistortionModel.NONE:
            uv, valid = project_pinhole(self.K, pts, min_z_m=min_z_m)
        else:
            z = pts[:, 2]
            valid_z = z > min_z_m
            uv_buf = np.zeros((n, 2), dtype=np.float64)
            if np.any(valid_z):
                rvec0 = np.zeros((3, 1), dtype=np.float64)
                tvec0 = np.zeros((3, 1), dtype=np.float64)
                pts_v = np.ascontiguousarray(pts[valid_z], dtype=np.float64)
                if self.distortion_model == DistortionModel.PINHOLE_RADTAN:
                    proj, _ = cv2.projectPoints(pts_v, rvec0, tvec0, self.K, self.D)
                    uv_buf[valid_z] = proj.reshape(-1, 2)
                elif self.distortion_model == DistortionModel.FISHEYE_EQUIDISTANT:
                    proj, _ = cv2.fisheye.projectPoints(
                        pts_v.reshape(-1, 1, 3), rvec0, tvec0, self.K, self.D.reshape(4, 1)
                    )
                    uv_buf[valid_z] = proj.reshape(-1, 2)
                else:
                    raise ValueError(f"Unsupported distortion model: {self.distortion_model.value}")
            valid = valid_z & np.all(np.isfinite(uv_buf), axis=1)
            uv_buf[~valid] = 0.0
            uv_buf.flags.writeable = False
            uv = uv_buf

        if check_image_bounds:
            in_bounds = (
                valid
                & (uv[:, 0] >= -0.5)
                & (uv[:, 0] < float(self.width) - 0.5)
                & (uv[:, 1] >= -0.5)
                & (uv[:, 1] < float(self.height) - 0.5)
            )
            in_bounds.flags.writeable = False
            return uv, in_bounds
        valid_out = np.array(valid, dtype=bool, copy=True)
        valid_out.flags.writeable = False
        return uv, valid_out

    def unproject_rays(
        self,
        uv: np.ndarray,
        *,
        normalize: bool = True,
        roundtrip_tol_px: float = 1e-3,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Back-project 2D pixel coordinates (N, 2) to optical-frame rays (N, 3) with
        50-iteration high-precision undistortion (fixing OpenCV's 5-iteration default)
        and forward round-trip verification.
        """
        uv_arr = _check_2d_points(uv, 2, "uv")
        n = uv_arr.shape[0]
        if n == 0:
            r_empty = readonly_array(np.zeros((0, 3), dtype=np.float64), shape=(0, 3), name="rays")
            v_empty = readonly_array(np.zeros((0,), dtype=bool), dtype=bool, shape=(0,), name="valid")
            return r_empty, v_empty

        if self.distortion_model == DistortionModel.NONE:
            rx = (uv_arr[:, 0] - self.K[0, 2]) / self.K[0, 0]
            ry = (uv_arr[:, 1] - self.K[1, 2]) / self.K[1, 1]
            rays = np.stack([rx, ry, np.ones(n, dtype=np.float64)], axis=1)
            valid = np.all(np.isfinite(rays), axis=1)
        else:
            criteria = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_MAX_ITER, 50, 1e-12)
            pts_in = np.ascontiguousarray(uv_arr.reshape(-1, 1, 2), dtype=np.float64)
            if self.distortion_model == DistortionModel.PINHOLE_RADTAN:
                und = cv2.undistortPointsIter(pts_in, self.K, self.D, None, None, criteria).reshape(-1, 2)
            elif self.distortion_model == DistortionModel.FISHEYE_EQUIDISTANT:
                und = cv2.fisheye.undistortPoints(pts_in, self.K, self.D.reshape(4, 1), criteria=criteria).reshape(-1, 2)
            else:
                raise ValueError(f"Unsupported distortion model: {self.distortion_model.value}")
            rays = np.concatenate([und, np.ones((n, 1), dtype=np.float64)], axis=1)
            valid = np.all(np.isfinite(rays), axis=1)
            if np.any(valid):
                uv_rt, rt_ok = self.project_points(rays[valid])
                err = np.linalg.norm(uv_rt - uv_arr[valid], axis=1)
                idx_valid = np.flatnonzero(valid)
                bad = idx_valid[(~rt_ok) | (err > roundtrip_tol_px)]
                valid[bad] = False

        if normalize:
            norms = np.linalg.norm(rays, axis=1, keepdims=True)
            safe = valid & (norms[:, 0] > 1e-12)
            out = np.zeros_like(rays)
            out[safe] = rays[safe] / norms[safe]
            valid = safe
            rays = out
        else:
            rays[~valid] = 0.0

        rays.flags.writeable = False
        valid.flags.writeable = False
        return rays, valid

    def crop_resize(
        self,
        *,
        new_width: int,
        new_height: int,
        crop_x: float = 0.0,
        crop_y: float = 0.0,
        pad_x: float = 0.0,
        pad_y: float = 0.0,
    ) -> Tuple["CalibratedCamera", np.ndarray]:
        """Return resized/cropped CalibratedCamera using F00 exact pixel-center affine transform."""
        nw = validate_non_bool_int(new_width, "new_width", min_value=1)
        nh = validate_non_bool_int(new_height, "new_height", min_value=1)
        scale_x = float(nw - 2.0 * pad_x) / float(self.width - crop_x)
        scale_y = float(nh - 2.0 * pad_y) / float(self.height - crop_y)
        K_new, A = transform_intrinsics_crop_resize(
            self.K, crop_x=crop_x, crop_y=crop_y, scale_x=scale_x, scale_y=scale_y, pad_x=pad_x, pad_y=pad_y
        )
        intr_new = CameraIntrinsics(
            camera_id=self.camera_id,
            distortion_model=self.distortion_model,
            K=K_new,
            distortion_coeffs=self.intrinsics.distortion_coeffs,
            width=nw,
            height=nh,
        )
        return CalibratedCamera(intrinsics=intr_new), A

    def undistort_image(
        self,
        image: np.ndarray,
        *,
        alpha: float = 0.0,
    ) -> Tuple[np.ndarray, np.ndarray, "CalibratedCamera"]:
        """
        Rectify/undistort a single camera image and return:
        (undistorted_image, valid_pixel_mask_bool, rectified_zero_distortion_camera).
        """
        arr = np.asarray(image)
        if arr.ndim not in (2, 3) or arr.shape[0] != self.height or arr.shape[1] != self.width:
            raise ValueError(f"Expected image shape ({self.height}, {self.width}[, C]), got {arr.shape}")
        validate_finite_float(alpha, "alpha", min_value=0.0, max_value=1.0)

        if self.distortion_model == DistortionModel.NONE:
            mask = np.ones((self.height, self.width), dtype=bool)
            mask.flags.writeable = False
            out = arr.copy()
            return out, mask, self

        size = (self.width, self.height)
        if self.distortion_model == DistortionModel.PINHOLE_RADTAN:
            K_new, _ = cv2.getOptimalNewCameraMatrix(self.K, self.D, size, alpha, size)
            K_new = validate_intrinsics_matrix(K_new)
            map1, map2 = cv2.initUndistortRectifyMap(self.K, self.D, np.eye(3), K_new, size, cv2.CV_32FC1)
        elif self.distortion_model == DistortionModel.FISHEYE_EQUIDISTANT:
            K_new = cv2.fisheye.estimateNewCameraMatrixForUndistortRectify(
                self.K, self.D.reshape(4, 1), size, np.eye(3), balance=alpha, new_size=size
            )
            K_new = validate_intrinsics_matrix(K_new)
            map1, map2 = cv2.fisheye.initUndistortRectifyMap(
                self.K, self.D.reshape(4, 1), np.eye(3), K_new, size, cv2.CV_32FC1
            )
        else:
            raise ValueError(f"Unsupported distortion model: {self.distortion_model.value}")

        undist = cv2.remap(arr, map1, map2, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        valid_mask = (
            np.isfinite(map1)
            & np.isfinite(map2)
            & (map1 >= 0.0)
            & (map1 <= float(self.width - 1))
            & (map2 >= 0.0)
            & (map2 <= float(self.height - 1))
        )
        valid_mask.flags.writeable = False
        rect_cam = CalibratedCamera(
            intrinsics=CameraIntrinsics(
                camera_id=self.camera_id,
                distortion_model=DistortionModel.NONE,
                K=K_new,
                distortion_coeffs=(),
                width=self.width,
                height=self.height,
            )
        )
        return undist, valid_mask, rect_cam


@dataclass(frozen=True)
class ReprojectionReport:
    count: int
    rmse_px: float
    median_px: float
    p95_px: float
    max_px: float
    limit_px: float
    within_limit: bool
    invalid_projection_count: int
    metric_certified: bool = False  # Epistemic honesty: reprojection alone never certifies real-world metric accuracy

    def to_dict(self) -> Dict[str, Any]:
        return {
            "count": self.count,
            "rmse_px": self.rmse_px,
            "median_px": self.median_px,
            "p95_px": self.p95_px,
            "max_px": self.max_px,
            "limit_px": self.limit_px,
            "within_limit": self.within_limit,
            "invalid_projection_count": self.invalid_projection_count,
            "metric_certified": self.metric_certified,
        }


@dataclass(frozen=True)
class ExtrinsicCalibrationResult:
    """
    Canonical F00 extrinsic estimate plus explicit raw OpenCV solver parameterization
    retained so covariance conversion is mathematically exact even near ||rvec|| -> pi.
    """

    transform: TransformEstimate  # T_parent_child (e.g. T_ref_cam or T_base_cam)
    reference_frame_id: str
    raw_rvec_cam_ref: np.ndarray  # exact solver rvec on T_cam_ref before inversion
    raw_tvec_cam_ref: np.ndarray  # exact solver tvec on T_cam_ref before inversion
    raw_cov_rodrigues_cam_ref: Optional[np.ndarray]  # 6x6 [rvec, tvec] on T_cam_ref
    jacobian_condition_number: float
    jacobian_rank: int
    observable: bool
    reprojection: ReprojectionReport
    solver_status: str
    reference_is_base_link: bool


@dataclass(frozen=True)
class StereoRectificationResult:
    left_camera_id: str
    right_camera_id: str
    rectified_left: CalibratedCamera
    rectified_right: CalibratedCamera
    R1: np.ndarray
    R2: np.ndarray
    P1: np.ndarray
    P2: np.ndarray
    Q: np.ndarray
    baseline_m: float
    map1_left: np.ndarray
    map2_left: np.ndarray
    map1_right: np.ndarray
    map2_right: np.ndarray
    valid_roi_left: Tuple[int, int, int, int]
    valid_roi_right: Tuple[int, int, int, int]


@dataclass(frozen=True)
class CalibrationValidationReport:
    """Structured outcome covering all 9 mandatory M07 validation & failure checks."""

    calibration_id: str
    valid: bool
    checks_passed: Dict[str, bool]
    reasons: Tuple[ReasonCode, ...]
    details: Tuple[str, ...]
    max_reprojection_rmse_px: Optional[float] = None
    max_translation_std_m: Optional[float] = None
    max_rotation_std_deg: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "calibration_id": self.calibration_id,
            "valid": self.valid,
            "checks_passed": dict(self.checks_passed),
            "reasons": [r.value for r in self.reasons],
            "details": list(self.details),
            "max_reprojection_rmse_px": self.max_reprojection_rmse_px,
            "max_translation_std_m": self.max_translation_std_m,
            "max_rotation_std_deg": self.max_rotation_std_deg,
        }
