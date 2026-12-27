"""
AETHER ADAS 2.0 — M08 Surround Vision & Metric BEV Canonical Data Types.

Explicitly distinguishes:
1. VISUAL_PANORAMA — display-only spherical/cylindrical stitching (never metric).
2. GROUND_PLANE_IPM — conditional flat-plane inverse perspective mapping (invalid for elevated objects).
3. METRIC_SPATIAL_BEV — depth-assisted 3D height-aware metric grid in canonical FLU base_link.
4. OCCUPANCY_EVIDENCE — correlation-damped tri-valued (UNKNOWN / FREE / OCCUPIED) evidence.
5. VALIDATED_OCCUPANCY — empirically validated occupancy requiring independent MetricEvidence.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, IntEnum
from typing import Any, Dict, Optional, Tuple

import numpy as np

from ...core.contracts import Envelope
from ...core.geometry import BevGridSpec
from ...core.time_sync import validate_timestamp_ns
from ...core.types import MessageKey, ReasonCode, validate_nonempty_str


class SurroundOutputKind(str, Enum):
    VISUAL_PANORAMA = "visual_panorama"
    GROUND_PLANE_IPM = "ground_plane_ipm"
    METRIC_SPATIAL_BEV = "metric_spatial_bev"
    OCCUPANCY_EVIDENCE = "occupancy_evidence"
    VALIDATED_OCCUPANCY = "validated_occupancy"


class BevCellState(IntEnum):
    """Explicit tri-valued cell semantics: unobserved cells MUST remain UNKNOWN (0), never FREE (1)."""

    UNKNOWN = 0
    FREE = 1
    OCCUPIED = 2


@dataclass(frozen=True)
class CameraFrameInput:
    """Calibrated camera frame input with exact signed int64 nanosecond timestamps."""

    camera_id: str
    image_bgr: Optional[np.ndarray]
    t_capture_ns: int
    t_measurement_ns: int
    clock_id: str
    calibration_id: str
    image_key: MessageKey
    valid_pixel_mask: Optional[np.ndarray] = None

    def __post_init__(self) -> None:
        validate_nonempty_str(self.camera_id, "camera_id")
        tc = validate_timestamp_ns(self.t_capture_ns, "t_capture_ns")
        tm = validate_timestamp_ns(self.t_measurement_ns, "t_measurement_ns")
        if tm > tc:
            raise ValueError(f"Causal violation: t_measurement_ns ({tm}) > t_capture_ns ({tc})")
        validate_nonempty_str(self.clock_id, "clock_id")
        validate_nonempty_str(self.calibration_id, "calibration_id")
        if not isinstance(self.image_key, MessageKey):
            raise TypeError("image_key must be MessageKey")
        if self.image_bgr is not None:
            img = np.array(self.image_bgr, dtype=np.uint8, copy=True)
            if img.ndim != 3 or img.shape[2] != 3:
                raise ValueError(f"image_bgr must have shape (H, W, 3) uint8, got {img.shape}")
            img.flags.writeable = False
            object.__setattr__(self, "image_bgr", img)
        if self.valid_pixel_mask is not None:
            vm = np.array(self.valid_pixel_mask, dtype=bool, copy=True)
            if self.image_bgr is not None and vm.shape != self.image_bgr.shape[:2]:
                raise ValueError("valid_pixel_mask shape must match image_bgr (H, W)")
            vm.flags.writeable = False
            object.__setattr__(self, "valid_pixel_mask", vm)


@dataclass(frozen=True)
class PanoramaResult:
    """Visual display-only surround panorama (explicitly NOT a metric spatial representation)."""

    output_kind: SurroundOutputKind
    projection_mode: str  # "spherical" | "cylindrical"
    image_bgr: np.ndarray  # (H, W, 3) uint8
    visibility_mask: np.ndarray  # (H, W) bool
    unknown_mask: np.ndarray  # (H, W) bool (exact complement of visibility_mask)
    source_count: np.ndarray  # (H, W) uint16
    owner_index: np.ndarray  # (H, W) int32 (-1 where unknown)
    camera_ids: Tuple[str, ...]
    missing_camera_ids: Tuple[str, ...]
    frame_id: str
    reference_time_ns: int
    calibration_id: str
    overlap_mae_8bit: Optional[float]
    reasons: Tuple[ReasonCode, ...]
    diagnostics: Tuple[Tuple[str, Any], ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if self.output_kind != SurroundOutputKind.VISUAL_PANORAMA:
            raise ValueError("PanoramaResult must have output_kind=VISUAL_PANORAMA")


@dataclass(frozen=True)
class GroundIpmResult:
    """Conditional flat-ground-plane inverse perspective mapping (explicitly NOT valid for elevated objects)."""

    output_kind: SurroundOutputKind
    grid_spec: BevGridSpec
    image_bgr: np.ndarray  # (n_rows, n_cols, 3) uint8
    visibility_mask: np.ndarray  # (n_rows, n_cols) bool
    unknown_mask: np.ndarray  # (n_rows, n_cols) bool
    source_count: np.ndarray  # (n_rows, n_cols) uint16
    owner_index: np.ndarray  # (n_rows, n_cols) int32
    camera_ids: Tuple[str, ...]
    missing_camera_ids: Tuple[str, ...]
    reference_time_ns: int
    calibration_id: str
    overlap_mae_8bit: Optional[float]
    planar_assumption_warning: str
    reasons: Tuple[ReasonCode, ...]
    diagnostics: Tuple[Tuple[str, Any], ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if self.output_kind != SurroundOutputKind.GROUND_PLANE_IPM:
            raise ValueError("GroundIpmResult must have output_kind=GROUND_PLANE_IPM")


@dataclass(frozen=True)
class MetricBevResult:
    """
    Depth-assisted, height-aware metric BEV & correlation-damped occupancy evidence in
    canonical FLU base_link (+x forward, +y left, +z upward-positive) on F00 BevGridSpec
    half-open [x_min, x_max) x [y_min, y_max).
    """

    envelope: Envelope
    output_kind: SurroundOutputKind
    grid_spec: BevGridSpec
    cell_state: np.ndarray  # (n_rows, n_cols) int8 (BevCellState: 0=UNKNOWN, 1=FREE, 2=OCCUPIED)
    occupancy_prob: np.ndarray  # (n_rows, n_cols) float64 in [0, 1] (0.5 where UNKNOWN)
    confidence: np.ndarray  # (n_rows, n_cols) float64 in [0, 1] (0.0 where UNKNOWN)
    visibility_mask: np.ndarray  # (n_rows, n_cols) bool
    unknown_mask: np.ndarray  # (n_rows, n_cols) bool (strictly ~visibility_mask; NEVER FREE!)
    surface_observed_mask: np.ndarray  # (n_rows, n_cols) bool (cells with >= 1 depth surface hit)
    hit_count: np.ndarray  # (n_rows, n_cols) int32
    source_count: np.ndarray  # (n_rows, n_cols) uint16 distinct cameras
    height_min_m: np.ndarray  # (n_rows, n_cols) float64 (0.0 where ~surface_observed_mask; upward-positive FLU +z)
    height_max_m: np.ndarray  # (n_rows, n_cols) float64 (0.0 where ~surface_observed_mask; upward-positive FLU +z)
    height_mean_m: np.ndarray  # (n_rows, n_cols) float64
    height_variance_m2: np.ndarray  # (n_rows, n_cols) float64
    camera_ids: Tuple[str, ...]
    missing_or_rejected_cameras: Tuple[str, ...]
    overlap_height_rmse_m: Optional[float]
    reasons: Tuple[ReasonCode, ...]
    diagnostics: Tuple[Tuple[str, Any], ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if self.output_kind not in (
            SurroundOutputKind.METRIC_SPATIAL_BEV,
            SurroundOutputKind.OCCUPANCY_EVIDENCE,
            SurroundOutputKind.VALIDATED_OCCUPANCY,
        ):
            raise ValueError(f"Invalid MetricBevResult output_kind={self.output_kind.value}")
        # Hard invariant: NO unobserved cell may EVER be labeled FREE or OCCUPIED!
        if np.any(self.cell_state[self.unknown_mask] != int(BevCellState.UNKNOWN)):
            raise ValueError("SAFETY INVARIANT VIOLATION: unobserved BEV cell labeled as FREE or OCCUPIED!")

    def diagnostics_dict(self) -> Dict[str, Any]:
        return dict(self.diagnostics)
