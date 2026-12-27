"""AETHER ADAS 2.0 — M08 Multi-Camera Stitching & Height-Aware Metric BEV Exports."""

from .backends import create_m08_health_monitor, register_m08_backends
from .bev import MetricBevBuilder, MetricBevConfig
from .projection import (
    ground_plane_ipm_pixel_to_base,
    project_base_points_to_camera,
    render_ground_plane_ipm,
    render_visual_panorama,
    validate_panorama_basis,
)
from .types import (
    BevCellState,
    CameraFrameInput,
    GroundIpmResult,
    MetricBevResult,
    PanoramaResult,
    SurroundOutputKind,
)

__all__ = [
    "SurroundOutputKind",
    "BevCellState",
    "CameraFrameInput",
    "PanoramaResult",
    "GroundIpmResult",
    "MetricBevResult",
    "validate_panorama_basis",
    "project_base_points_to_camera",
    "ground_plane_ipm_pixel_to_base",
    "render_ground_plane_ipm",
    "render_visual_panorama",
    "MetricBevConfig",
    "MetricBevBuilder",
    "register_m08_backends",
    "create_m08_health_monitor",
]
