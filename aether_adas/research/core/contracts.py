"""
AETHER ADAS 2.0 — F00 Versioned Data Contracts, Payloads, Metric Validity Gate & JSON Codec.

All contract records are frozen dataclasses with read-only NumPy arrays.
Legacy heuristic quantities (e.g. pseudo-depth, Agent3D, additive threat) are structurally
prevented from being represented as empirically validated metric measurements.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from typing import Any, Dict, Mapping, Optional, Sequence, Tuple, Union

import numpy as np

from .covariance import validate_covariance
from .geometry import (
    BevGridSpec,
    normalize_quaternion_xyzw,
    validate_intrinsics_matrix,
    validate_se3,
)
from .time_sync import (
    ClockOffsetModel,
    UINT32_MAX,
    UINT64_MAX,
    delta_ns,
    json_str_to_timestamp_ns,
    timestamp_ns_to_json_str,
    validate_timestamp_ns,
)
from .types import (
    BufferRef,
    ClaimStatus,
    ClockDomain,
    DepthKind,
    DistortionModel,
    EnvelopeStatus,
    EvaluationTier,
    HealthState,
    ImageEncoding,
    MessageKey,
    MessageType,
    MetricEvidence,
    MetricValidationStatus,
    Provenance,
    ReasonCode,
    SCHEMA_VERSION,
    SafetyActionLabel,
    ScaleStatus,
    TimeQuality,
    readonly_array,
    validate_finite_float,
    validate_non_bool_int,
    validate_nonempty_str,
)


# ---------------------------------------------------------------------------
# Sensor & Calibration Payloads
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SensorFrame:
    sensor_id: str
    image_variant: str
    width: int
    height: int
    encoding: ImageEncoding
    image_ref: BufferRef
    exposure_interval_ns: Optional[int] = None
    intrinsics_id: Optional[str] = None
    original_size: Optional[Tuple[int, int]] = None
    pixel_transform: Optional[np.ndarray] = None

    def __post_init__(self) -> None:
        validate_nonempty_str(self.sensor_id, "sensor_id")
        validate_nonempty_str(self.image_variant, "image_variant")
        validate_non_bool_int(self.width, "width", min_value=1)
        validate_non_bool_int(self.height, "height", min_value=1)
        if not isinstance(self.encoding, ImageEncoding):
            raise TypeError("encoding must be ImageEncoding")
        if not isinstance(self.image_ref, BufferRef):
            raise TypeError("image_ref must be BufferRef")
        if self.exposure_interval_ns is not None:
            validate_timestamp_ns(self.exposure_interval_ns, "exposure_interval_ns", allow_negative=False)
        if self.intrinsics_id is not None:
            validate_nonempty_str(self.intrinsics_id, "intrinsics_id")
        if self.original_size is not None:
            if len(self.original_size) != 2:
                raise ValueError("original_size must be (width, height)")
            validate_non_bool_int(self.original_size[0], "original_size[0]", min_value=1)
            validate_non_bool_int(self.original_size[1], "original_size[1]", min_value=1)
        if self.pixel_transform is not None:
            pt = readonly_array(self.pixel_transform, shape=(3, 3), name="pixel_transform")
            object.__setattr__(self, "pixel_transform", pt)

    def to_dict(self) -> dict[str, Any]:
        return {
            "sensor_id": self.sensor_id,
            "image_variant": self.image_variant,
            "width": self.width,
            "height": self.height,
            "encoding": self.encoding.value,
            "image_ref": self.image_ref.to_dict(),
            "exposure_interval_ns": (
                timestamp_ns_to_json_str(self.exposure_interval_ns)
                if self.exposure_interval_ns is not None
                else None
            ),
            "intrinsics_id": self.intrinsics_id,
            "original_size": list(self.original_size) if self.original_size is not None else None,
            "pixel_transform": self.pixel_transform.tolist() if self.pixel_transform is not None else None,
        }


@dataclass(frozen=True)
class CameraIntrinsics:
    camera_id: str
    distortion_model: DistortionModel
    K: np.ndarray
    distortion_coeffs: Tuple[float, ...]
    width: int
    height: int

    def __post_init__(self) -> None:
        validate_nonempty_str(self.camera_id, "camera_id")
        if not isinstance(self.distortion_model, DistortionModel):
            raise TypeError("distortion_model must be DistortionModel")
        Km = validate_intrinsics_matrix(self.K)
        object.__setattr__(self, "K", Km)
        validate_non_bool_int(self.width, "width", min_value=1)
        validate_non_bool_int(self.height, "height", min_value=1)
        coeffs = tuple(validate_finite_float(c, "distortion_coeff") for c in self.distortion_coeffs)
        if self.distortion_model == DistortionModel.NONE and len(coeffs) != 0:
            raise ValueError("DistortionModel.NONE must have 0 distortion coefficients")
        if self.distortion_model == DistortionModel.PINHOLE_RADTAN and len(coeffs) not in (5, 8):
            raise ValueError("PINHOLE_RADTAN requires 5 or 8 coefficients (k1,k2,p1,p2,k3[,k4,k5,k6])")
        if self.distortion_model == DistortionModel.FISHEYE_EQUIDISTANT and len(coeffs) != 4:
            raise ValueError("FISHEYE_EQUIDISTANT requires exactly 4 coefficients (k1..k4)")
        object.__setattr__(self, "distortion_coeffs", coeffs)

    def to_dict(self) -> dict[str, Any]:
        return {
            "camera_id": self.camera_id,
            "distortion_model": self.distortion_model.value,
            "K": self.K.tolist(),
            "distortion_coeffs": list(self.distortion_coeffs),
            "width": self.width,
            "height": self.height,
        }


@dataclass(frozen=True)
class TransformEstimate:
    """
    Canonical pose transform T_parent_child mapping child_frame -> parent_frame.
    Quaternion order [qx, qy, qz, qw] (qw >= 0). Covariance is 6x6 left-parent [rho, phi].
    """

    parent_frame: str
    child_frame: str
    quaternion_xyzw: np.ndarray
    translation_m: Optional[np.ndarray] = None
    translation_unscaled: Optional[np.ndarray] = None
    covariance6x6: Optional[np.ndarray] = None
    scale_factor: Optional[float] = None
    scale_variance: Optional[float] = None
    map_revision: Optional[int] = None

    def __post_init__(self) -> None:
        validate_nonempty_str(self.parent_frame, "parent_frame")
        validate_nonempty_str(self.child_frame, "child_frame")
        q = normalize_quaternion_xyzw(self.quaternion_xyzw, canonical_qw_nonneg=True)
        object.__setattr__(self, "quaternion_xyzw", q)
        if (self.translation_m is None) == (self.translation_unscaled is None):
            raise ValueError("Exactly one of translation_m or translation_unscaled must be provided")
        if self.translation_m is not None:
            tm = readonly_array(self.translation_m, shape=(3,), name="translation_m")
            object.__setattr__(self, "translation_m", tm)
        if self.translation_unscaled is not None:
            tu = readonly_array(self.translation_unscaled, shape=(3,), name="translation_unscaled")
            object.__setattr__(self, "translation_unscaled", tu)
        if self.covariance6x6 is not None:
            cov = validate_covariance(self.covariance6x6, dim=6, name="covariance6x6")
            object.__setattr__(self, "covariance6x6", cov)
        if self.scale_factor is not None:
            validate_finite_float(self.scale_factor, "scale_factor", strictly_positive=True)
        if self.scale_variance is not None:
            validate_finite_float(self.scale_variance, "scale_variance", min_value=0.0)
        if self.map_revision is not None:
            validate_non_bool_int(self.map_revision, "map_revision", min_value=0)

    def to_dict(self) -> dict[str, Any]:
        return {
            "parent_frame": self.parent_frame,
            "child_frame": self.child_frame,
            "quaternion_xyzw": self.quaternion_xyzw.tolist(),
            "translation_m": self.translation_m.tolist() if self.translation_m is not None else None,
            "translation_unscaled": (
                self.translation_unscaled.tolist() if self.translation_unscaled is not None else None
            ),
            "covariance6x6": self.covariance6x6.tolist() if self.covariance6x6 is not None else None,
            "scale_factor": self.scale_factor,
            "scale_variance": self.scale_variance,
            "map_revision": self.map_revision,
        }


@dataclass(frozen=True)
class Calibration:
    rig_id: str
    calibration_id: str
    intrinsics: Tuple[CameraIntrinsics, ...]
    extrinsics: Tuple[TransformEstimate, ...]
    clock_models: Tuple[ClockOffsetModel, ...]
    valid_from_ns: int
    source_method: str
    calibration_report_sha256: str

    def __post_init__(self) -> None:
        validate_nonempty_str(self.rig_id, "rig_id")
        validate_nonempty_str(self.calibration_id, "calibration_id")
        validate_timestamp_ns(self.valid_from_ns, "valid_from_ns")
        validate_nonempty_str(self.source_method, "source_method")
        if len(self.calibration_report_sha256) != 64:
            raise ValueError("calibration_report_sha256 must be 64-char hex")
        int(self.calibration_report_sha256, 16)
        for intr in self.intrinsics:
            if not isinstance(intr, CameraIntrinsics):
                raise TypeError("intrinsics entries must be CameraIntrinsics")
        for ext in self.extrinsics:
            if not isinstance(ext, TransformEstimate):
                raise TypeError("extrinsics entries must be TransformEstimate")
            if ext.translation_m is None:
                raise ValueError("Calibration extrinsics must provide metric translation_m")
        for cm in self.clock_models:
            if not isinstance(cm, ClockOffsetModel):
                raise TypeError("clock_models entries must be ClockOffsetModel")

    def to_dict(self) -> dict[str, Any]:
        return {
            "rig_id": self.rig_id,
            "calibration_id": self.calibration_id,
            "intrinsics": [i.to_dict() for i in self.intrinsics],
            "extrinsics": [e.to_dict() for e in self.extrinsics],
            "clock_models": [c.to_dict() for c in self.clock_models],
            "valid_from_ns": timestamp_ns_to_json_str(self.valid_from_ns),
            "source_method": self.source_method,
            "calibration_report_sha256": self.calibration_report_sha256,
        }


@dataclass(frozen=True)
class ImuSample:
    accel_mps2: np.ndarray
    gyro_radps: np.ndarray
    covariance6x6: Optional[np.ndarray] = None
    bias_compensated: bool = False
    saturated: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "accel_mps2", readonly_array(self.accel_mps2, shape=(3,), name="accel_mps2"))
        object.__setattr__(self, "gyro_radps", readonly_array(self.gyro_radps, shape=(3,), name="gyro_radps"))
        if self.covariance6x6 is not None:
            object.__setattr__(
                self, "covariance6x6", validate_covariance(self.covariance6x6, dim=6, name="imu.covariance6x6")
            )
        if type(self.bias_compensated) is not bool or type(self.saturated) is not bool:
            raise TypeError("bias_compensated and saturated must be exact bool")

    def to_dict(self) -> dict[str, Any]:
        return {
            "accel_mps2": self.accel_mps2.tolist(),
            "gyro_radps": self.gyro_radps.tolist(),
            "covariance6x6": self.covariance6x6.tolist() if self.covariance6x6 is not None else None,
            "bias_compensated": self.bias_compensated,
            "saturated": self.saturated,
        }


@dataclass(frozen=True)
class GnssFix:
    lat_deg: float
    lon_deg: float
    height_m: float
    datum: str
    fix_type: str
    covariance_enu3x3: Optional[np.ndarray] = None
    enu_origin_id: Optional[str] = None

    def __post_init__(self) -> None:
        validate_finite_float(self.lat_deg, "lat_deg", min_value=-90.0, max_value=90.0)
        validate_finite_float(self.lon_deg, "lon_deg", min_value=-180.0, max_value=180.0)
        validate_finite_float(self.height_m, "height_m", min_value=-1000.0, max_value=50000.0)
        validate_nonempty_str(self.datum, "datum")
        validate_nonempty_str(self.fix_type, "fix_type")
        if self.covariance_enu3x3 is not None:
            object.__setattr__(
                self,
                "covariance_enu3x3",
                validate_covariance(self.covariance_enu3x3, dim=3, name="covariance_enu3x3"),
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "lat_deg": self.lat_deg,
            "lon_deg": self.lon_deg,
            "height_m": self.height_m,
            "datum": self.datum,
            "fix_type": self.fix_type,
            "covariance_enu3x3": self.covariance_enu3x3.tolist() if self.covariance_enu3x3 is not None else None,
            "enu_origin_id": self.enu_origin_id,
        }


@dataclass(frozen=True)
class WheelSample:
    speed_mps: float
    yaw_rate_radps: Optional[float] = None
    covariance2x2: Optional[np.ndarray] = None
    slip_detected: bool = False

    def __post_init__(self) -> None:
        validate_finite_float(self.speed_mps, "speed_mps")
        if self.yaw_rate_radps is not None:
            validate_finite_float(self.yaw_rate_radps, "yaw_rate_radps")
        if self.covariance2x2 is not None:
            object.__setattr__(
                self, "covariance2x2", validate_covariance(self.covariance2x2, dim=2, name="covariance2x2")
            )
        if type(self.slip_detected) is not bool:
            raise TypeError("slip_detected must be exact bool")

    def to_dict(self) -> dict[str, Any]:
        return {
            "speed_mps": self.speed_mps,
            "yaw_rate_radps": self.yaw_rate_radps,
            "covariance2x2": self.covariance2x2.tolist() if self.covariance2x2 is not None else None,
            "slip_detected": self.slip_detected,
        }


@dataclass(frozen=True)
class LidarCloud:
    points_ref: BufferRef
    point_count: int
    field_names: Tuple[str, ...]
    motion_compensated: bool

    def __post_init__(self) -> None:
        if not isinstance(self.points_ref, BufferRef):
            raise TypeError("points_ref must be BufferRef")
        validate_non_bool_int(self.point_count, "point_count", min_value=0)
        for req in ("x_m", "y_m", "z_m"):
            if req not in self.field_names:
                raise ValueError(f"LidarCloud.field_names missing required {req!r}")
        if type(self.motion_compensated) is not bool:
            raise TypeError("motion_compensated must be exact bool")

    def to_dict(self) -> dict[str, Any]:
        return {
            "points_ref": self.points_ref.to_dict(),
            "point_count": self.point_count,
            "field_names": list(self.field_names),
            "motion_compensated": self.motion_compensated,
        }


@dataclass(frozen=True)
class RadarReturn:
    detection_id: str
    range_m: float
    azimuth_rad: float
    radial_velocity_mps: float  # Strictly radial Doppler (+ away), NEVER full ego velocity
    elevation_rad: Optional[float] = None
    rcs_dbsm: Optional[float] = None
    covariance3x3: Optional[np.ndarray] = None

    def __post_init__(self) -> None:
        validate_nonempty_str(self.detection_id, "detection_id")
        validate_finite_float(self.range_m, "range_m", min_value=0.0)
        validate_finite_float(self.azimuth_rad, "azimuth_rad", min_value=-math.pi, max_value=math.pi)
        validate_finite_float(self.radial_velocity_mps, "radial_velocity_mps")
        if self.elevation_rad is not None:
            validate_finite_float(self.elevation_rad, "elevation_rad", min_value=-math.pi / 2, max_value=math.pi / 2)
        if self.rcs_dbsm is not None:
            validate_finite_float(self.rcs_dbsm, "rcs_dbsm")
        if self.covariance3x3 is not None:
            object.__setattr__(
                self, "covariance3x3", validate_covariance(self.covariance3x3, dim=3, name="covariance3x3")
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "detection_id": self.detection_id,
            "range_m": self.range_m,
            "azimuth_rad": self.azimuth_rad,
            "radial_velocity_mps": self.radial_velocity_mps,
            "elevation_rad": self.elevation_rad,
            "rcs_dbsm": self.rcs_dbsm,
            "covariance3x3": self.covariance3x3.tolist() if self.covariance3x3 is not None else None,
        }


@dataclass(frozen=True)
class RadarDetections:
    returns: Tuple[RadarReturn, ...]

    def to_dict(self) -> dict[str, Any]:
        return {"returns": [r.to_dict() for r in self.returns]}


@dataclass(frozen=True)
class SynchronizedBundle:
    reference_time_ns: int
    input_keys_by_sensor: Tuple[Tuple[str, MessageKey], ...]
    missing_ids: Tuple[str, ...]
    skew_ns: int
    sync_quality: str

    def __post_init__(self) -> None:
        validate_timestamp_ns(self.reference_time_ns, "reference_time_ns")
        validate_timestamp_ns(self.skew_ns, "skew_ns", allow_negative=False)
        validate_nonempty_str(self.sync_quality, "sync_quality")

    def to_dict(self) -> dict[str, Any]:
        return {
            "reference_time_ns": timestamp_ns_to_json_str(self.reference_time_ns),
            "input_keys_by_sensor": {k: v.to_dict() for k, v in self.input_keys_by_sensor},
            "missing_ids": list(self.missing_ids),
            "skew_ns": timestamp_ns_to_json_str(self.skew_ns),
            "sync_quality": self.sync_quality,
        }


# ---------------------------------------------------------------------------
# Perception, Localization, BEV, Tracking, Forecast, Risk, Health, Safety Payloads
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Detection2D:
    detection_id: str
    class_id: int
    class_label: str
    class_namespace: str
    bbox_xyxy_px: Tuple[float, float, float, float]
    score: float
    confidence_calibrated: bool = False
    mask_ref: Optional[BufferRef] = None
    measurement_cov4x4: Optional[np.ndarray] = None

    def __post_init__(self) -> None:
        validate_nonempty_str(self.detection_id, "detection_id")
        validate_non_bool_int(self.class_id, "class_id", min_value=0)
        validate_nonempty_str(self.class_label, "class_label")
        validate_nonempty_str(self.class_namespace, "class_namespace")
        if len(self.bbox_xyxy_px) != 4:
            raise ValueError("bbox_xyxy_px must have 4 coordinates [x1, y1, x2, y2]")
        x1, y1, x2, y2 = (validate_finite_float(v, "bbox") for v in self.bbox_xyxy_px)
        if x2 <= x1 or y2 <= y1:
            raise ValueError(f"Degenerate bbox_xyxy_px: {(x1, y1, x2, y2)}")
        validate_finite_float(self.score, "score", min_value=0.0, max_value=1.0)
        if type(self.confidence_calibrated) is not bool:
            raise TypeError("confidence_calibrated must be exact bool")
        if self.measurement_cov4x4 is not None:
            object.__setattr__(
                self,
                "measurement_cov4x4",
                validate_covariance(self.measurement_cov4x4, dim=4, name="measurement_cov4x4"),
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "detection_id": self.detection_id,
            "class_id": self.class_id,
            "class_label": self.class_label,
            "class_namespace": self.class_namespace,
            "bbox_xyxy_px": list(self.bbox_xyxy_px),
            "score": self.score,
            "confidence_calibrated": self.confidence_calibrated,
            "mask_ref": self.mask_ref.to_dict() if self.mask_ref is not None else None,
            "measurement_cov4x4": self.measurement_cov4x4.tolist() if self.measurement_cov4x4 is not None else None,
        }


@dataclass(frozen=True)
class DetectionSet:
    image_key: MessageKey
    detections: Tuple[Detection2D, ...]
    detector_completed: bool

    def __post_init__(self) -> None:
        if not isinstance(self.image_key, MessageKey):
            raise TypeError("image_key must be MessageKey")
        if type(self.detector_completed) is not bool:
            raise TypeError("detector_completed must be exact bool")

    def to_dict(self) -> dict[str, Any]:
        return {
            "image_key": self.image_key.to_dict(),
            "detections": [d.to_dict() for d in self.detections],
            "detector_completed": self.detector_completed,
        }


@dataclass(frozen=True)
class DynamicMask:
    """True = dynamic (exclude); includes additive map_exclude_ref reconciled from M02."""

    image_key: MessageKey
    mask_ref: BufferRef
    unknown_mask_ref: BufferRef
    method: str
    coverage: float
    static_support_count: int
    dynamic_probability_ref: Optional[BufferRef] = None
    map_exclude_ref: Optional[BufferRef] = None

    def __post_init__(self) -> None:
        validate_nonempty_str(self.method, "method")
        validate_finite_float(self.coverage, "coverage", min_value=0.0, max_value=1.0)
        validate_non_bool_int(self.static_support_count, "static_support_count", min_value=0)

    def to_dict(self) -> dict[str, Any]:
        return {
            "image_key": self.image_key.to_dict(),
            "mask_ref": self.mask_ref.to_dict(),
            "unknown_mask_ref": self.unknown_mask_ref.to_dict(),
            "method": self.method,
            "coverage": self.coverage,
            "static_support_count": self.static_support_count,
            "dynamic_probability_ref": (
                self.dynamic_probability_ref.to_dict() if self.dynamic_probability_ref is not None else None
            ),
            "map_exclude_ref": self.map_exclude_ref.to_dict() if self.map_exclude_ref is not None else None,
        }


@dataclass(frozen=True)
class DepthMap:
    image_key: MessageKey
    values_ref: BufferRef
    valid_mask_ref: BufferRef
    depth_kind: DepthKind
    min_valid_value: float
    max_valid_value: float
    variance_ref: Optional[BufferRef] = None
    scale_model: Optional[str] = None

    def __post_init__(self) -> None:
        if not isinstance(self.depth_kind, DepthKind):
            raise TypeError("depth_kind must be DepthKind")
        lo = validate_finite_float(self.min_valid_value, "min_valid_value")
        hi = validate_finite_float(self.max_valid_value, "max_valid_value")
        if hi <= lo:
            raise ValueError("max_valid_value must exceed min_valid_value")

    def to_dict(self) -> dict[str, Any]:
        return {
            "image_key": self.image_key.to_dict(),
            "values_ref": self.values_ref.to_dict(),
            "valid_mask_ref": self.valid_mask_ref.to_dict(),
            "depth_kind": self.depth_kind.value,
            "min_valid_value": self.min_valid_value,
            "max_valid_value": self.max_valid_value,
            "variance_ref": self.variance_ref.to_dict() if self.variance_ref is not None else None,
            "scale_model": self.scale_model,
        }


@dataclass(frozen=True)
class EgoState:
    """
    Canonical fused ego state.
    Covariance 15x15 order: [rho(3), phi(3), delta_v_odom(3), delta_b_acc(3), delta_b_gyro(3)]
    with left-parent SE(3) pose error in odom.
    """

    T_odom_base: TransformEstimate
    tracking_state: HealthState
    reference_key: MessageKey
    T_map_odom: Optional[TransformEstimate] = None
    v_odom_mps: Optional[np.ndarray] = None
    omega_base_radps: Optional[np.ndarray] = None
    bias_accel_mps2: Optional[np.ndarray] = None
    bias_gyro_radps: Optional[np.ndarray] = None
    covariance15x15: Optional[np.ndarray] = None

    def __post_init__(self) -> None:
        if not isinstance(self.T_odom_base, TransformEstimate):
            raise TypeError("T_odom_base must be TransformEstimate")
        if not isinstance(self.tracking_state, HealthState):
            raise TypeError("tracking_state must be HealthState")
        if self.v_odom_mps is not None:
            object.__setattr__(self, "v_odom_mps", readonly_array(self.v_odom_mps, shape=(3,), name="v_odom_mps"))
        if self.omega_base_radps is not None:
            object.__setattr__(
                self, "omega_base_radps", readonly_array(self.omega_base_radps, shape=(3,), name="omega_base_radps")
            )
        if self.bias_accel_mps2 is not None:
            object.__setattr__(
                self, "bias_accel_mps2", readonly_array(self.bias_accel_mps2, shape=(3,), name="bias_accel_mps2")
            )
        if self.bias_gyro_radps is not None:
            object.__setattr__(
                self, "bias_gyro_radps", readonly_array(self.bias_gyro_radps, shape=(3,), name="bias_gyro_radps")
            )
        if self.covariance15x15 is not None:
            object.__setattr__(
                self, "covariance15x15", validate_covariance(self.covariance15x15, dim=15, name="covariance15x15")
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "T_odom_base": self.T_odom_base.to_dict(),
            "T_map_odom": self.T_map_odom.to_dict() if self.T_map_odom is not None else None,
            "v_odom_mps": self.v_odom_mps.tolist() if self.v_odom_mps is not None else None,
            "omega_base_radps": self.omega_base_radps.tolist() if self.omega_base_radps is not None else None,
            "bias_accel_mps2": self.bias_accel_mps2.tolist() if self.bias_accel_mps2 is not None else None,
            "bias_gyro_radps": self.bias_gyro_radps.tolist() if self.bias_gyro_radps is not None else None,
            "covariance15x15": self.covariance15x15.tolist() if self.covariance15x15 is not None else None,
            "tracking_state": self.tracking_state.value,
            "reference_key": self.reference_key.to_dict(),
        }


@dataclass(frozen=True)
class PoseConstraint:
    from_key: MessageKey
    to_key: MessageKey
    relative_transform: TransformEstimate
    is_loop: bool
    robust_kernel: str
    information6x6: Optional[np.ndarray] = None
    inlier_count: Optional[int] = None
    correlation_ids: Tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if type(self.is_loop) is not bool:
            raise TypeError("is_loop must be exact bool")
        validate_nonempty_str(self.robust_kernel, "robust_kernel")
        if self.information6x6 is not None:
            object.__setattr__(
                self, "information6x6", validate_covariance(self.information6x6, dim=6, name="information6x6")
            )
        if self.inlier_count is not None:
            validate_non_bool_int(self.inlier_count, "inlier_count", min_value=0)

    def to_dict(self) -> dict[str, Any]:
        return {
            "from_key": self.from_key.to_dict(),
            "to_key": self.to_key.to_dict(),
            "relative_transform": self.relative_transform.to_dict(),
            "is_loop": self.is_loop,
            "robust_kernel": self.robust_kernel,
            "information6x6": self.information6x6.tolist() if self.information6x6 is not None else None,
            "inlier_count": self.inlier_count,
            "correlation_ids": list(self.correlation_ids),
        }


@dataclass(frozen=True)
class MapUpdate:
    map_id: str
    revision: int
    frame_id: str
    keyframe_ids: Tuple[str, ...]
    removed_ids: Tuple[str, ...]
    scale_status: ScaleStatus
    pose_constraints: Tuple[PoseConstraint, ...] = field(default_factory=tuple)
    T_map_odom: Optional[TransformEstimate] = None

    def __post_init__(self) -> None:
        validate_nonempty_str(self.map_id, "map_id")
        validate_non_bool_int(self.revision, "revision", min_value=0)
        validate_nonempty_str(self.frame_id, "frame_id")
        if not isinstance(self.scale_status, ScaleStatus):
            raise TypeError("scale_status must be ScaleStatus")

    def to_dict(self) -> dict[str, Any]:
        return {
            "map_id": self.map_id,
            "revision": self.revision,
            "frame_id": self.frame_id,
            "keyframe_ids": list(self.keyframe_ids),
            "removed_ids": list(self.removed_ids),
            "scale_status": self.scale_status.value,
            "pose_constraints": [c.to_dict() for c in self.pose_constraints],
            "T_map_odom": self.T_map_odom.to_dict() if self.T_map_odom is not None else None,
        }


@dataclass(frozen=True)
class BevGrid:
    grid_spec: BevGridSpec
    occupancy_ref: BufferRef
    unknown_mask_ref: BufferRef
    reference_pose_key: MessageKey
    semantic_layer_ref: Optional[BufferRef] = None
    variance_ref: Optional[BufferRef] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "grid_spec": self.grid_spec.to_dict(),
            "occupancy_ref": self.occupancy_ref.to_dict(),
            "unknown_mask_ref": self.unknown_mask_ref.to_dict(),
            "reference_pose_key": self.reference_pose_key.to_dict(),
            "semantic_layer_ref": self.semantic_layer_ref.to_dict() if self.semantic_layer_ref is not None else None,
            "variance_ref": self.variance_ref.to_dict() if self.variance_ref is not None else None,
        }


@dataclass(frozen=True)
class Track3D:
    """Metric 3D track in odom frame. Covariance6x6 order: [px, py, pz, vx, vy, vz]."""

    track_id: str
    class_id: int
    class_namespace: str
    track_status: str
    observation_age_ns: int
    source_keys: Tuple[MessageKey, ...]
    existence_probability: Optional[float] = None
    position_odom_m: Optional[np.ndarray] = None
    velocity_odom_mps: Optional[np.ndarray] = None
    covariance6x6: Optional[np.ndarray] = None
    size_m: Optional[np.ndarray] = None
    yaw_rad: Optional[float] = None

    def __post_init__(self) -> None:
        validate_nonempty_str(self.track_id, "track_id")
        validate_non_bool_int(self.class_id, "class_id", min_value=0)
        validate_nonempty_str(self.class_namespace, "class_namespace")
        validate_nonempty_str(self.track_status, "track_status")
        validate_timestamp_ns(self.observation_age_ns, "observation_age_ns", allow_negative=False)
        if self.existence_probability is not None:
            validate_finite_float(self.existence_probability, "existence_probability", min_value=0.0, max_value=1.0)
        if self.position_odom_m is not None:
            object.__setattr__(
                self, "position_odom_m", readonly_array(self.position_odom_m, shape=(3,), name="position_odom_m")
            )
        if self.velocity_odom_mps is not None:
            object.__setattr__(
                self, "velocity_odom_mps", readonly_array(self.velocity_odom_mps, shape=(3,), name="velocity_odom_mps")
            )
        if self.covariance6x6 is not None:
            object.__setattr__(
                self, "covariance6x6", validate_covariance(self.covariance6x6, dim=6, name="track.covariance6x6")
            )
        if self.size_m is not None:
            sz = readonly_array(self.size_m, shape=(3,), name="size_m")
            if np.any(sz <= 0.0):
                raise ValueError("Track3D.size_m dimensions must be strictly positive")
            object.__setattr__(self, "size_m", sz)
        if self.yaw_rad is not None:
            validate_finite_float(self.yaw_rad, "yaw_rad")

    def to_dict(self) -> dict[str, Any]:
        return {
            "track_id": self.track_id,
            "class_id": self.class_id,
            "class_namespace": self.class_namespace,
            "track_status": self.track_status,
            "observation_age_ns": timestamp_ns_to_json_str(self.observation_age_ns),
            "source_keys": [k.to_dict() for k in self.source_keys],
            "existence_probability": self.existence_probability,
            "position_odom_m": self.position_odom_m.tolist() if self.position_odom_m is not None else None,
            "velocity_odom_mps": self.velocity_odom_mps.tolist() if self.velocity_odom_mps is not None else None,
            "covariance6x6": self.covariance6x6.tolist() if self.covariance6x6 is not None else None,
            "size_m": self.size_m.tolist() if self.size_m is not None else None,
            "yaw_rad": self.yaw_rad,
        }


@dataclass(frozen=True)
class TrackSet:
    tracks: Tuple[Track3D, ...]

    def to_dict(self) -> dict[str, Any]:
        return {"tracks": [t.to_dict() for t in self.tracks]}


@dataclass(frozen=True)
class ForecastMode:
    weight: float
    mean_xy_odom_m: np.ndarray  # shape (T, 2)
    cov_xy_m2: Optional[np.ndarray] = None  # shape (T, 2, 2)

    def __post_init__(self) -> None:
        validate_finite_float(self.weight, "weight", min_value=0.0, max_value=1.0)
        mean = readonly_array(self.mean_xy_odom_m, shape=(None, 2), name="mean_xy_odom_m")
        if mean.shape[0] == 0:
            raise ValueError("ForecastMode horizon length T must be >= 1")
        object.__setattr__(self, "mean_xy_odom_m", mean)
        if self.cov_xy_m2 is not None:
            covs = readonly_array(self.cov_xy_m2, shape=(mean.shape[0], 2, 2), name="cov_xy_m2")
            for idx in range(mean.shape[0]):
                validate_covariance(covs[idx], dim=2, name=f"cov_xy_m2[{idx}]")
            object.__setattr__(self, "cov_xy_m2", covs)

    def to_dict(self) -> dict[str, Any]:
        return {
            "weight": self.weight,
            "mean_xy_odom_m": self.mean_xy_odom_m.tolist(),
            "cov_xy_m2": self.cov_xy_m2.tolist() if self.cov_xy_m2 is not None else None,
        }


@dataclass(frozen=True)
class AgentForecast:
    track_id: str
    modes: Tuple[ForecastMode, ...]
    calibrated: bool = False

    def __post_init__(self) -> None:
        validate_nonempty_str(self.track_id, "track_id")
        if not self.modes:
            raise ValueError("AgentForecast must have at least one ForecastMode")
        weight_sum = sum(m.weight for m in self.modes)
        if abs(weight_sum - 1.0) > 1e-6:
            raise ValueError(f"ForecastMode weights must sum to 1 +- 1e-6, got {weight_sum}")
        if type(self.calibrated) is not bool:
            raise TypeError("calibrated must be exact bool")

    def to_dict(self) -> dict[str, Any]:
        return {
            "track_id": self.track_id,
            "modes": [m.to_dict() for m in self.modes],
            "calibrated": self.calibrated,
        }


@dataclass(frozen=True)
class ForecastSet:
    track_keys: Tuple[MessageKey, ...]
    horizon_s: Tuple[float, ...]
    agent_forecasts: Tuple[AgentForecast, ...]
    context_quality: str
    reference_pose_key: MessageKey
    joint_samples_ref: Optional[BufferRef] = None

    def __post_init__(self) -> None:
        if not self.horizon_s:
            raise ValueError("horizon_s must be non-empty")
        vals = tuple(validate_finite_float(h, "horizon_s", min_value=0.0) for h in self.horizon_s)
        for a, b in zip(vals[:-1], vals[1:]):
            if b <= a:
                raise ValueError("horizon_s must be strictly increasing")
        object.__setattr__(self, "horizon_s", vals)
        validate_nonempty_str(self.context_quality, "context_quality")
        for af in self.agent_forecasts:
            for mode in af.modes:
                if mode.mean_xy_odom_m.shape[0] != len(vals):
                    raise ValueError("ForecastMode horizon length must match ForecastSet.horizon_s")

    def to_dict(self) -> dict[str, Any]:
        return {
            "track_keys": [k.to_dict() for k in self.track_keys],
            "horizon_s": list(self.horizon_s),
            "agent_forecasts": [f.to_dict() for f in self.agent_forecasts],
            "context_quality": self.context_quality,
            "reference_pose_key": self.reference_pose_key.to_dict(),
            "joint_samples_ref": self.joint_samples_ref.to_dict() if self.joint_samples_ref is not None else None,
        }


@dataclass(frozen=True)
class RiskEstimate:
    event_definition: str
    horizon_s: float
    risk_method: str
    affected_track_ids: Tuple[str, ...]
    advisory_only: bool = True
    calibrated: bool = False
    probability: Optional[float] = None
    interval_95: Optional[Tuple[float, float]] = None
    ttc_s: Optional[float] = None
    closest_approach_m: Optional[float] = None
    calibration_eval_id: Optional[str] = None
    abstention_reason: Optional[ReasonCode] = None

    def __post_init__(self) -> None:
        validate_nonempty_str(self.event_definition, "event_definition")
        validate_finite_float(self.horizon_s, "horizon_s", strictly_positive=True)
        validate_nonempty_str(self.risk_method, "risk_method")
        if self.advisory_only is not True:
            raise ValueError("RiskEstimate.advisory_only must be True (never an autonomous actuator decision)")
        if type(self.calibrated) is not bool:
            raise TypeError("calibrated must be exact bool")
        if self.calibrated and self.calibration_eval_id is None:
            raise ValueError("calibrated=True requires non-null calibration_eval_id")
        if self.probability is not None:
            validate_finite_float(self.probability, "probability", min_value=0.0, max_value=1.0)
        if self.interval_95 is not None:
            if len(self.interval_95) != 2:
                raise ValueError("interval_95 must have 2 bounds [lo, hi]")
            lo = validate_finite_float(self.interval_95[0], "interval_95[0]", min_value=0.0, max_value=1.0)
            hi = validate_finite_float(self.interval_95[1], "interval_95[1]", min_value=0.0, max_value=1.0)
            if hi < lo:
                raise ValueError("interval_95 upper bound < lower bound")
        if self.ttc_s is not None:
            validate_finite_float(self.ttc_s, "ttc_s", min_value=0.0)
        if self.closest_approach_m is not None:
            validate_finite_float(self.closest_approach_m, "closest_approach_m", min_value=0.0)

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_definition": self.event_definition,
            "horizon_s": self.horizon_s,
            "risk_method": self.risk_method,
            "affected_track_ids": list(self.affected_track_ids),
            "advisory_only": self.advisory_only,
            "calibrated": self.calibrated,
            "probability": self.probability,
            "interval_95": list(self.interval_95) if self.interval_95 is not None else None,
            "ttc_s": self.ttc_s,
            "closest_approach_m": self.closest_approach_m,
            "calibration_eval_id": self.calibration_eval_id,
            "abstention_reason": self.abstention_reason.value if self.abstention_reason is not None else None,
        }


@dataclass(frozen=True)
class HealthReport:
    module_id: str
    state: HealthState
    reasons: Tuple[ReasonCode, ...]
    age_ns: Optional[int]
    recovery_attempts: int = 0
    failure_latched: bool = False
    last_good_key: Optional[MessageKey] = None
    counters: Tuple[Tuple[str, int], ...] = field(default_factory=tuple)
    latency_p50_ms: Optional[float] = None
    latency_p95_ms: Optional[float] = None
    rss_mb: Optional[float] = None

    def __post_init__(self) -> None:
        validate_nonempty_str(self.module_id, "module_id")
        if not isinstance(self.state, HealthState):
            raise TypeError("state must be HealthState")
        if not all(isinstance(r, ReasonCode) for r in self.reasons):
            raise TypeError("reasons must be tuple of ReasonCode")
        if self.age_ns is not None:
            validate_timestamp_ns(self.age_ns, "age_ns", allow_negative=False)
        validate_non_bool_int(self.recovery_attempts, "recovery_attempts", min_value=0)
        if type(self.failure_latched) is not bool:
            raise TypeError("failure_latched must be exact bool")
        if self.latency_p50_ms is not None:
            validate_finite_float(self.latency_p50_ms, "latency_p50_ms", min_value=0.0)
        if self.latency_p95_ms is not None:
            validate_finite_float(self.latency_p95_ms, "latency_p95_ms", min_value=0.0)
        if self.rss_mb is not None:
            validate_finite_float(self.rss_mb, "rss_mb", min_value=0.0)

    def to_dict(self) -> dict[str, Any]:
        return {
            "module_id": self.module_id,
            "state": self.state.value,
            "reasons": [r.value for r in self.reasons],
            "age_ns": timestamp_ns_to_json_str(self.age_ns) if self.age_ns is not None else None,
            "recovery_attempts": self.recovery_attempts,
            "failure_latched": self.failure_latched,
            "last_good_key": self.last_good_key.to_dict() if self.last_good_key is not None else None,
            "counters": {k: v for k, v in self.counters},
            "latency_p50_ms": self.latency_p50_ms,
            "latency_p95_ms": self.latency_p95_ms,
            "rss_mb": self.rss_mb,
        }


@dataclass(frozen=True)
class Explanation:
    """Strictly advisory-only VLM/rule explanation payload (zero control authority)."""

    evidence_keys: Tuple[MessageKey, ...]
    claim_text: str
    claim_status: ClaimStatus
    model_provenance: str
    abstained: bool
    control_authority: str = "NONE"

    def __post_init__(self) -> None:
        if not isinstance(self.claim_status, ClaimStatus):
            raise TypeError("claim_status must be ClaimStatus")
        validate_nonempty_str(self.model_provenance, "model_provenance")
        if type(self.abstained) is not bool:
            raise TypeError("abstained must be exact bool")
        if self.control_authority != "NONE":
            raise ValueError("Explanation.control_authority must always be 'NONE'")
        if not self.abstained and not self.claim_text.strip():
            raise ValueError("Non-abstained Explanation must include claim_text")

    def to_dict(self) -> dict[str, Any]:
        return {
            "evidence_keys": [k.to_dict() for k in self.evidence_keys],
            "claim_text": self.claim_text,
            "claim_status": self.claim_status.value,
            "model_provenance": self.model_provenance,
            "abstained": self.abstained,
            "control_authority": self.control_authority,
        }


@dataclass(frozen=True)
class SafetySupervisionDecision:
    """Simulation-only symbolic supervision decision (reconciled for M12; zero real actuators)."""

    state_name: str
    action_label: SafetyActionLabel
    reasons: Tuple[ReasonCode, ...]
    simulation_only: bool = True
    no_actuator_commands: bool = True
    stop_bound_m: Optional[float] = None
    recovery_eligible: bool = False

    def __post_init__(self) -> None:
        validate_nonempty_str(self.state_name, "state_name")
        if not isinstance(self.action_label, SafetyActionLabel):
            raise TypeError("action_label must be SafetyActionLabel")
        if self.simulation_only is not True or self.no_actuator_commands is not True:
            raise ValueError("SafetySupervisionDecision must enforce simulation_only=True and no_actuator_commands=True")
        if self.stop_bound_m is not None:
            validate_finite_float(self.stop_bound_m, "stop_bound_m", min_value=0.0)
        if type(self.recovery_eligible) is not bool:
            raise TypeError("recovery_eligible must be exact bool")

    def to_dict(self) -> dict[str, Any]:
        return {
            "state_name": self.state_name,
            "action_label": self.action_label.value,
            "reasons": [r.value for r in self.reasons],
            "simulation_only": self.simulation_only,
            "no_actuator_commands": self.no_actuator_commands,
            "stop_bound_m": self.stop_bound_m,
            "recovery_eligible": self.recovery_eligible,
        }


@dataclass(frozen=True)
class ResearchSnapshot:
    """Atomic read-only research snapshot keyed by run_id, epoch, and reference_time_ns."""

    run_id: str
    epoch: int
    reference_time_ns: int
    map_revision: Optional[int]
    result_keys: Tuple[MessageKey, ...]
    health_reports: Tuple[HealthReport, ...]
    capability_flags: Tuple[Tuple[str, bool], ...]
    omitted_reasons: Tuple[Tuple[str, ReasonCode], ...] = field(default_factory=tuple)
    legacy_display_separated: bool = True

    def __post_init__(self) -> None:
        validate_nonempty_str(self.run_id, "run_id")
        validate_non_bool_int(self.epoch, "epoch", min_value=0, max_value=UINT32_MAX)
        validate_timestamp_ns(self.reference_time_ns, "reference_time_ns")
        if self.map_revision is not None:
            validate_non_bool_int(self.map_revision, "map_revision", min_value=0)
        if self.legacy_display_separated is not True:
            raise ValueError("legacy_display_separated must remain True")

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "epoch": self.epoch,
            "reference_time_ns": timestamp_ns_to_json_str(self.reference_time_ns),
            "map_revision": self.map_revision,
            "result_keys": [k.to_dict() for k in self.result_keys],
            "health_reports": [h.to_dict() for h in self.health_reports],
            "capability_flags": {k: v for k, v in self.capability_flags},
            "omitted_reasons": {k: v.value for k, v in self.omitted_reasons},
            "legacy_display_separated": self.legacy_display_separated,
        }


PayloadType = Union[
    SensorFrame,
    Calibration,
    ImuSample,
    GnssFix,
    WheelSample,
    LidarCloud,
    RadarDetections,
    SynchronizedBundle,
    DetectionSet,
    DynamicMask,
    DepthMap,
    TransformEstimate,
    EgoState,
    PoseConstraint,
    MapUpdate,
    BevGrid,
    TrackSet,
    ForecastSet,
    RiskEstimate,
    HealthReport,
    Explanation,
    SafetySupervisionDecision,
    ResearchSnapshot,
]


# ---------------------------------------------------------------------------
# Versioned Envelope & Strict Metric Validity Enforcement
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Envelope:
    """
    Universal versioned F00 message envelope.

    Enforces:
    - Exact signed int64 nanosecond timestamps & causal ordering (t_measurement_ns <= t_capture_ns).
    - Explicit validity, scale, provenance, and metric validation separation.
    - Structural prevention of legacy heuristics or unvalidated SI estimates masquerading as
      empirically validated metric measurements.
    """

    message_type: MessageType
    run_id: str
    epoch: int
    source_id: str
    seq: int
    t_capture_ns: int
    t_measurement_ns: int
    clock_id: str
    clock_domain: ClockDomain
    time_quality: TimeQuality
    frame_id: str
    status: EnvelopeStatus
    scale_status: ScaleStatus
    metric_validation_status: MetricValidationStatus
    provenance: Provenance
    payload: Optional[PayloadType] = None
    calibration_id: Optional[str] = None
    t_ingest_mono_ns: Optional[int] = None
    t_publish_mono_ns: Optional[int] = None
    time_sigma_ns: Optional[int] = None
    reason_codes: Tuple[ReasonCode, ...] = field(default_factory=tuple)
    metric_evidence: Optional[MetricEvidence] = None
    schema_version: str = SCHEMA_VERSION

    def __post_init__(self) -> None:
        if self.schema_version != SCHEMA_VERSION:
            raise ValueError(f"Unsupported schema_version={self.schema_version!r}; expected {SCHEMA_VERSION!r}")
        if not isinstance(self.message_type, MessageType):
            raise TypeError("message_type must be MessageType")
        validate_nonempty_str(self.run_id, "run_id", max_len=128)
        validate_non_bool_int(self.epoch, "epoch", min_value=0, max_value=UINT32_MAX)
        validate_nonempty_str(self.source_id, "source_id", max_len=128)
        validate_non_bool_int(self.seq, "seq", min_value=0, max_value=UINT64_MAX)

        tc = validate_timestamp_ns(self.t_capture_ns, "t_capture_ns")
        tm = validate_timestamp_ns(self.t_measurement_ns, "t_measurement_ns")
        if tm > tc:
            raise ValueError(f"Causal violation: t_measurement_ns ({tm}) > t_capture_ns ({tc})")
        if self.t_ingest_mono_ns is not None:
            validate_timestamp_ns(self.t_ingest_mono_ns, "t_ingest_mono_ns", allow_negative=False)
        if self.t_publish_mono_ns is not None:
            validate_timestamp_ns(self.t_publish_mono_ns, "t_publish_mono_ns", allow_negative=False)
        if self.time_sigma_ns is not None:
            validate_timestamp_ns(self.time_sigma_ns, "time_sigma_ns", allow_negative=False)

        validate_nonempty_str(self.clock_id, "clock_id")
        if not isinstance(self.clock_domain, ClockDomain):
            raise TypeError("clock_domain must be ClockDomain")
        if not isinstance(self.time_quality, TimeQuality):
            raise TypeError("time_quality must be TimeQuality")
        validate_nonempty_str(self.frame_id, "frame_id")
        if self.calibration_id is not None:
            validate_nonempty_str(self.calibration_id, "calibration_id")
        if not isinstance(self.status, EnvelopeStatus):
            raise TypeError("status must be EnvelopeStatus")
        if not isinstance(self.scale_status, ScaleStatus):
            raise TypeError("scale_status must be ScaleStatus")
        if not isinstance(self.metric_validation_status, MetricValidationStatus):
            raise TypeError("metric_validation_status must be MetricValidationStatus")
        if not isinstance(self.provenance, Provenance):
            raise TypeError("provenance must be Provenance")
        if not all(isinstance(r, ReasonCode) for r in self.reason_codes):
            raise TypeError("reason_codes must contain ReasonCode values only")

        # Hard guard 1: Legacy heuristics / DISPLAY_ONLY can NEVER claim metric validity
        is_legacy_heuristic = (
            self.provenance.legacy_heuristic_ancestor
            or self.provenance.evaluation_tier == EvaluationTier.LEGACY_HEURISTIC
            or self.scale_status == ScaleStatus.DISPLAY_ONLY
        )
        if is_legacy_heuristic and self.metric_validation_status in (
            MetricValidationStatus.METRIC_UNVALIDATED,
            MetricValidationStatus.EMPIRICALLY_VALIDATED_METRIC,
        ):
            raise ValueError(
                "Legacy heuristic or DISPLAY_ONLY observations cannot be marked metric or empirically validated"
            )

        # Hard guard 2: EMPIRICALLY_VALIDATED_METRIC requires explicit held-out evidence, calibration & benchmarked tier
        if self.metric_validation_status == MetricValidationStatus.EMPIRICALLY_VALIDATED_METRIC:
            if self.metric_evidence is None or not isinstance(self.metric_evidence, MetricEvidence):
                raise ValueError(
                    "EMPIRICALLY_VALIDATED_METRIC requires explicit MetricEvidence (SI units alone are insufficient)"
                )
            if self.scale_status != ScaleStatus.METRIC:
                raise ValueError("EMPIRICALLY_VALIDATED_METRIC requires scale_status=METRIC")
            if self.calibration_id is None:
                raise ValueError("EMPIRICALLY_VALIDATED_METRIC requires non-null calibration_id")
            if self.metric_evidence.calibration_id != self.calibration_id:
                raise ValueError("metric_evidence.calibration_id must match Envelope.calibration_id")
            if self.provenance.synthetic:
                raise ValueError("Synthetic data cannot claim EMPIRICALLY_VALIDATED_METRIC")
            if self.provenance.evaluation_tier != EvaluationTier.BENCHMARKED:
                raise ValueError("EMPIRICALLY_VALIDATED_METRIC requires provenance.evaluation_tier=BENCHMARKED")
            if self.status in (EnvelopeStatus.INVALID, EnvelopeStatus.UNAVAILABLE):
                raise ValueError("INVALID/UNAVAILABLE envelope cannot claim EMPIRICALLY_VALIDATED_METRIC")

        # Hard guard 3: Relative / unscaled scale cannot claim metric validation
        if self.scale_status == ScaleStatus.RELATIVE and self.metric_validation_status in (
            MetricValidationStatus.METRIC_UNVALIDATED,
            MetricValidationStatus.EMPIRICALLY_VALIDATED_METRIC,
        ):
            raise ValueError("RELATIVE scale cannot be marked metric or empirically validated")
        if self.scale_status == ScaleStatus.UNSCALED and self.metric_validation_status in (
            MetricValidationStatus.METRIC_UNVALIDATED,
            MetricValidationStatus.EMPIRICALLY_VALIDATED_METRIC,
        ):
            raise ValueError("UNSCALED data cannot be marked metric or empirically validated")

        # Hard guard 4: UNAVAILABLE / INVALID must not carry non-diagnostic metric claims
        if self.status in (EnvelopeStatus.UNAVAILABLE, EnvelopeStatus.INVALID) and self.payload is not None:
            if not isinstance(self.payload, HealthReport):
                raise ValueError("UNAVAILABLE/INVALID envelopes must set payload=None (except HealthReport)")

    @property
    def key(self) -> MessageKey:
        return MessageKey(
            run_id=self.run_id,
            epoch=self.epoch,
            source_id=self.source_id,
            message_type=self.message_type,
            seq=self.seq,
        )

    @property
    def age_ns(self) -> int:
        return delta_ns(self.t_capture_ns, self.t_measurement_ns)

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "message_type": self.message_type.value,
            "run_id": self.run_id,
            "epoch": self.epoch,
            "source_id": self.source_id,
            "seq": str(self.seq),
            "t_capture_ns": timestamp_ns_to_json_str(self.t_capture_ns),
            "t_measurement_ns": timestamp_ns_to_json_str(self.t_measurement_ns),
            "t_ingest_mono_ns": (
                timestamp_ns_to_json_str(self.t_ingest_mono_ns) if self.t_ingest_mono_ns is not None else None
            ),
            "t_publish_mono_ns": (
                timestamp_ns_to_json_str(self.t_publish_mono_ns) if self.t_publish_mono_ns is not None else None
            ),
            "clock_id": self.clock_id,
            "clock_domain": self.clock_domain.value,
            "time_quality": self.time_quality.value,
            "time_sigma_ns": (
                timestamp_ns_to_json_str(self.time_sigma_ns) if self.time_sigma_ns is not None else None
            ),
            "frame_id": self.frame_id,
            "calibration_id": self.calibration_id,
            "status": self.status.value,
            "reason_codes": [r.value for r in self.reason_codes],
            "provenance": self.provenance.to_dict(),
            "scale_status": self.scale_status.value,
            "metric_validation_status": self.metric_validation_status.value,
            "metric_evidence": self.metric_evidence.to_dict() if self.metric_evidence is not None else None,
            "payload": self.payload.to_dict() if self.payload is not None else None,
        }

    def to_json(self) -> str:
        """Serialize strictly finite JSON (allow_nan=False, int64 timestamps as decimal strings)."""
        return json.dumps(self.to_dict(), allow_nan=False, sort_keys=True)


@dataclass(frozen=True)
class MetricEligibilityDecision:
    eligible: bool
    reasons: Tuple[ReasonCode, ...]
    detail: str


class MetricValidityGate:
    """
    Central consumer gate enforcing ADR-R002 / DATA_CONTRACTS metric eligibility rules.
    Consumers check this gate before using any spatial observation in metric pipelines.
    """

    @staticmethod
    def check(
        envelope: Envelope,
        *,
        require_empirically_validated: bool = False,
        allow_degraded: bool = False,
        max_age_ns: Optional[int] = None,
        reference_time_ns: Optional[int] = None,
        expected_calibration_id: Optional[str] = None,
    ) -> MetricEligibilityDecision:
        reasons: list[ReasonCode] = []

        if envelope.provenance.legacy_heuristic_ancestor or (
            envelope.provenance.evaluation_tier == EvaluationTier.LEGACY_HEURISTIC
        ):
            reasons.append(ReasonCode.LEGACY_HEURISTIC_REJECTED)
        if envelope.scale_status == ScaleStatus.DISPLAY_ONLY:
            reasons.append(ReasonCode.LEGACY_HEURISTIC_REJECTED)
        if envelope.scale_status != ScaleStatus.METRIC:
            reasons.append(ReasonCode.NO_SCALE)
        if envelope.calibration_id is None:
            reasons.append(ReasonCode.NO_CALIBRATION)
        elif expected_calibration_id is not None and envelope.calibration_id != expected_calibration_id:
            reasons.append(ReasonCode.NO_CALIBRATION)

        allowed_statuses = {EnvelopeStatus.VALID}
        if allow_degraded:
            allowed_statuses.add(EnvelopeStatus.DEGRADED)
        if envelope.status not in allowed_statuses:
            reasons.append(ReasonCode.INVALID_EVIDENCE)

        if require_empirically_validated:
            if envelope.metric_validation_status != MetricValidationStatus.EMPIRICALLY_VALIDATED_METRIC:
                reasons.append(ReasonCode.MISSING_METRIC_EVIDENCE)
        else:
            if envelope.metric_validation_status not in (
                MetricValidationStatus.METRIC_UNVALIDATED,
                MetricValidationStatus.EMPIRICALLY_VALIDATED_METRIC,
            ):
                reasons.append(ReasonCode.NO_SCALE)

        if max_age_ns is not None:
            max_age = validate_timestamp_ns(max_age_ns, "max_age_ns", allow_negative=False)
            ref = envelope.t_capture_ns if reference_time_ns is None else validate_timestamp_ns(reference_time_ns)
            age = delta_ns(ref, envelope.t_measurement_ns)
            if age < 0:
                reasons.append(ReasonCode.OUT_OF_ORDER)
            elif age > max_age:
                reasons.append(ReasonCode.STALE_INPUT)

        deduped = tuple(dict.fromkeys(reasons))
        if deduped:
            return MetricEligibilityDecision(
                eligible=False,
                reasons=deduped,
                detail="Rejected by MetricValidityGate: " + ", ".join(r.value for r in deduped),
            )
        return MetricEligibilityDecision(eligible=True, reasons=(), detail="eligible")


def parse_envelope_timestamps(raw_dict: Mapping[str, Any]) -> Dict[str, Optional[int]]:
    """Parse decimal-string int64 timestamp fields back into exact Python int64 values."""
    out: Dict[str, Optional[int]] = {}
    for req_field in ("t_capture_ns", "t_measurement_ns"):
        out[req_field] = json_str_to_timestamp_ns(raw_dict[req_field], req_field)
    for opt_field in ("t_ingest_mono_ns", "t_publish_mono_ns", "time_sigma_ns"):
        val = raw_dict.get(opt_field)
        out[opt_field] = None if val is None else json_str_to_timestamp_ns(val, opt_field)
    return out
