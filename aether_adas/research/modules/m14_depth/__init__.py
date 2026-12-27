"""AETHER ADAS 2.0 — M14 Metric Depth Foundation Public Exports."""

from .anchoring import AnchorFitConfig, AnchorFitResult, estimate_scale_shift_anchored_depth
from .backends import (
    CpuAnchoredDepthBackend,
    CpuStereoSgbmDepthBackend,
    CpuSyntheticMetricDepthBackend,
    DepthBackend,
    LEGACY_CUDA_FP16_ISSUE_NOTE,
    create_m14_health_monitor,
    register_m14_backends,
)
from .geometry import (
    BackprojectedPointCloud,
    backproject_depth_with_uncertainty,
    disparity_to_metric_depth,
    project_metric_points_to_depth,
)
from .representations import (
    DepthEstimate,
    DepthQualityDiagnostics,
    METRIC_DEPTH_KINDS,
    NON_METRIC_DEPTH_KINDS,
    SUPPORTED_DEPTH_DISTORTION_MODELS,
    build_depth_estimate,
    convert_metric_depth_representation,
    inspect_depth_quality,
    validate_depth_camera,
)

__all__ = [
    "METRIC_DEPTH_KINDS",
    "NON_METRIC_DEPTH_KINDS",
    "SUPPORTED_DEPTH_DISTORTION_MODELS",
    "DepthQualityDiagnostics",
    "DepthEstimate",
    "validate_depth_camera",
    "inspect_depth_quality",
    "build_depth_estimate",
    "convert_metric_depth_representation",
    "AnchorFitConfig",
    "AnchorFitResult",
    "estimate_scale_shift_anchored_depth",
    "BackprojectedPointCloud",
    "backproject_depth_with_uncertainty",
    "disparity_to_metric_depth",
    "project_metric_points_to_depth",
    "LEGACY_CUDA_FP16_ISSUE_NOTE",
    "DepthBackend",
    "CpuSyntheticMetricDepthBackend",
    "CpuAnchoredDepthBackend",
    "CpuStereoSgbmDepthBackend",
    "register_m14_backends",
    "create_m14_health_monitor",
]
