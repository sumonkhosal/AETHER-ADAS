"""AETHER ADAS 2.0 — M07 Multi-Camera Calibration Public Exports."""

from .calibration import (
    build_calibration_record,
    calibrate_extrinsic_to_reference,
    calibrate_intrinsics,
    calibrate_multi_camera_rig,
    checkerboard_points,
    compute_stereo_rectification,
    evaluate_reprojection,
    fit_clock_offset_ns,
    validate_calibration,
)
from .models import (
    CalibratedCamera,
    CalibrationValidationReport,
    ExtrinsicCalibrationResult,
    ReprojectionReport,
    StereoRectificationResult,
)
from .module import M07CalibrationModule, register_m07_backends
from .registry import CalibrationRegistry, CalibrationRegistryError, calibration_from_dict

__all__ = [
    "CalibratedCamera",
    "ReprojectionReport",
    "ExtrinsicCalibrationResult",
    "StereoRectificationResult",
    "CalibrationValidationReport",
    "checkerboard_points",
    "evaluate_reprojection",
    "calibrate_intrinsics",
    "calibrate_extrinsic_to_reference",
    "calibrate_multi_camera_rig",
    "compute_stereo_rectification",
    "fit_clock_offset_ns",
    "build_calibration_record",
    "validate_calibration",
    "CalibrationRegistry",
    "CalibrationRegistryError",
    "calibration_from_dict",
    "M07CalibrationModule",
    "register_m07_backends",
]
