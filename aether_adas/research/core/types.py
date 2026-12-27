"""
AETHER ADAS 2.0 — F00 Core Shared Types, Enums, Provenance, and Validation Helpers.

Normative basis: Ratified ADR-R001..R005, DATA_CONTRACTS.md v1.0, COORDINATE_SYSTEMS.md v1.0.
CPU-only, zero GPU/PyTorch imports.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Mapping, Optional, Sequence, Tuple

import numpy as np

SCHEMA_VERSION: str = "1.0"
F00_VERSION: str = "0.1.0"


# ---------------------------------------------------------------------------
# Strict Validation Helpers
# ---------------------------------------------------------------------------


def validate_non_bool_int(
    value: Any,
    name: str,
    *,
    min_value: Optional[int] = None,
    max_value: Optional[int] = None,
) -> int:
    """Validate an integer while explicitly rejecting bool, np.bool_, and floats."""
    if isinstance(value, (bool, np.bool_)):
        raise TypeError(f"{name} must be an integer, not bool ({value!r})")
    if not isinstance(value, (int, np.integer)):
        raise TypeError(f"{name} must be an integer, got {type(value).__name__}")
    out = int(value)
    if min_value is not None and out < min_value:
        raise ValueError(f"{name}={out} is below minimum {min_value}")
    if max_value is not None and out > max_value:
        raise ValueError(f"{name}={out} exceeds maximum {max_value}")
    return out


def validate_finite_float(
    value: Any,
    name: str,
    *,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
    strictly_positive: bool = False,
) -> float:
    """Validate a finite float while explicitly rejecting bool and nonfinite values."""
    if isinstance(value, (bool, np.bool_)):
        raise TypeError(f"{name} must be a real number, not bool ({value!r})")
    if not isinstance(value, (int, float, np.integer, np.floating)):
        raise TypeError(f"{name} must be a real number, got {type(value).__name__}")
    try:
        out = float(value)
    except OverflowError as exc:
        raise ValueError(f"{name} overflows float64") from exc
    if not math.isfinite(out):
        raise ValueError(f"{name} must be finite, got {out!r}")
    if strictly_positive and out <= 0.0:
        raise ValueError(f"{name} must be > 0, got {out}")
    if min_value is not None and out < min_value:
        raise ValueError(f"{name}={out} is below minimum {min_value}")
    if max_value is not None and out > max_value:
        raise ValueError(f"{name}={out} exceeds maximum {max_value}")
    return out


def validate_nonempty_str(value: Any, name: str, *, max_len: int = 256) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    if len(value) > max_len:
        raise ValueError(f"{name} exceeds max length {max_len}")
    return value


def readonly_array(
    data: Any,
    *,
    dtype: Any = np.float64,
    shape: Optional[Tuple[Optional[int], ...]] = None,
    finite: bool = True,
    name: str = "array",
) -> np.ndarray:
    """Copy data to a contiguous, read-only NumPy array with shape and finiteness checks."""
    arr = np.array(data, dtype=dtype, copy=True)
    if shape is not None:
        if arr.ndim != len(shape):
            raise ValueError(f"{name} expected ndim={len(shape)}, got shape={arr.shape}")
        for axis, expected in enumerate(shape):
            if expected is not None and arr.shape[axis] != expected:
                raise ValueError(f"{name} expected shape {shape}, got {arr.shape}")
    if finite and np.issubdtype(arr.dtype, np.floating):
        if not np.all(np.isfinite(arr)):
            raise ValueError(f"{name} contains non-finite values (NaN or Inf)")
    arr.flags.writeable = False
    return arr


# ---------------------------------------------------------------------------
# Canonical Enumerations
# ---------------------------------------------------------------------------


class MessageType(str, Enum):
    SENSOR_FRAME = "SensorFrame"
    CALIBRATION = "Calibration"
    IMU_SAMPLE = "ImuSample"
    GNSS_FIX = "GnssFix"
    WHEEL_SAMPLE = "WheelSample"
    LIDAR_CLOUD = "LidarCloud"
    RADAR_DETECTIONS = "RadarDetections"
    SYNCHRONIZED_BUNDLE = "SynchronizedBundle"
    DETECTION_SET = "DetectionSet"
    DYNAMIC_MASK = "DynamicMask"
    DEPTH_MAP = "DepthMap"
    TRANSFORM_ESTIMATE = "TransformEstimate"
    EGO_STATE = "EgoState"
    POSE_CONSTRAINT = "PoseConstraint"
    MAP_UPDATE = "MapUpdate"
    BEV_GRID = "BevGrid"
    TRACK_SET = "TrackSet"
    FORECAST_SET = "ForecastSet"
    RISK_ESTIMATE = "RiskEstimate"
    HEALTH_REPORT = "HealthReport"
    EXPLANATION = "Explanation"
    SAFETY_SUPERVISION_DECISION = "SafetySupervisionDecision"
    RESEARCH_SNAPSHOT = "ResearchSnapshot"


class EnvelopeStatus(str, Enum):
    VALID = "VALID"
    DEGRADED = "DEGRADED"
    STALE = "STALE"
    UNAVAILABLE = "UNAVAILABLE"
    INVALID = "INVALID"


class ScaleStatus(str, Enum):
    METRIC = "METRIC"
    UNSCALED = "UNSCALED"
    RELATIVE = "RELATIVE"
    DISPLAY_ONLY = "DISPLAY_ONLY"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class MetricValidationStatus(str, Enum):
    """Explicit separation of scale observability and empirical validation."""

    INVALID_OBSERVATION = "INVALID_OBSERVATION"
    UNKNOWN_SCALE = "UNKNOWN_SCALE"
    RELATIVE_SCALE = "RELATIVE_SCALE"
    METRIC_UNVALIDATED = "METRIC_UNVALIDATED"
    EMPIRICALLY_VALIDATED_METRIC = "EMPIRICALLY_VALIDATED_METRIC"


class EvaluationTier(str, Enum):
    SYNTHETIC = "synthetic"
    EXPERIMENTAL = "experimental"
    BENCHMARKED = "benchmarked"
    LEGACY_HEURISTIC = "legacy_heuristic"


class TimeQuality(str, Enum):
    HARDWARE = "HARDWARE"
    PTS = "PTS"
    ESTIMATED = "ESTIMATED"
    SIM = "SIM"


class ClockDomain(str, Enum):
    RUN_LOCAL_CANONICAL = "run_local_canonical"
    SENSOR_HARDWARE = "sensor_hardware"
    VIDEO_PTS = "video_pts"
    MONOTONIC_HOST = "monotonic_host"
    SIMULATION = "simulation"


class DepthKind(str, Enum):
    AXIAL_M = "AXIAL_M"
    RANGE_M = "RANGE_M"
    INVERSE_M = "INVERSE_M"
    RELATIVE_INVERSE = "RELATIVE_INVERSE"
    RELATIVE_DEPTH = "RELATIVE_DEPTH"
    DISPLAY = "DISPLAY"


class DistortionModel(str, Enum):
    NONE = "none"
    PINHOLE_RADTAN = "pinhole_radtan"
    FISHEYE_EQUIDISTANT = "fisheye_equidistant"


class ImageEncoding(str, Enum):
    BGR8 = "BGR8"
    RGB8 = "RGB8"
    GRAY8 = "GRAY8"
    FLOAT32 = "FLOAT32"


class HealthState(str, Enum):
    """Canonical 6-state module health lifecycle."""

    INIT = "INIT"
    OK = "OK"
    DEGRADED = "DEGRADED"
    LOST = "LOST"
    RECOVERING = "RECOVERING"
    FAILED = "FAILED"


class ReasonCode(str, Enum):
    NONE = "NONE"
    NO_CALIBRATION = "NO_CALIBRATION"
    NO_SCALE = "NO_SCALE"
    NO_SENSOR = "NO_SENSOR"
    NO_EVIDENCE = "NO_EVIDENCE"
    INVALID_EVIDENCE = "INVALID_EVIDENCE"
    STALE_INPUT = "STALE_INPUT"
    OOD = "OOD"
    OOM = "OOM"
    BAD_SYNC = "BAD_SYNC"
    OUT_OF_ORDER = "OUT_OF_ORDER"
    NUMERIC = "NUMERIC"
    RESET = "RESET"
    DEADLINE = "DEADLINE"
    UNVERIFIED_BACKEND = "UNVERIFIED_BACKEND"
    LEGACY_HEURISTIC_REJECTED = "LEGACY_HEURISTIC_REJECTED"
    SIMULATION_ONLY_VIOLATION = "SIMULATION_ONLY_VIOLATION"
    CHECKSUM_MISMATCH = "CHECKSUM_MISMATCH"
    MODEL_UNAPPROVED = "MODEL_UNAPPROVED"
    QUEUE_OVERFLOW = "QUEUE_OVERFLOW"
    FAILURE_LATCHED = "FAILURE_LATCHED"
    RECOVERY_UNVERIFIED = "RECOVERY_UNVERIFIED"
    BACKEND_ERROR = "BACKEND_ERROR"
    CANCELLED = "CANCELLED"
    MISSING_METRIC_EVIDENCE = "MISSING_METRIC_EVIDENCE"


class ClaimStatus(str, Enum):
    SUPPORTED = "SUPPORTED"
    UNCERTAIN = "UNCERTAIN"
    UNSUPPORTED = "UNSUPPORTED"


class ExecutionMode(str, Enum):
    LEGACY = "legacy"
    REPLAY = "replay"
    LIVE_PASSIVE = "live_passive"
    SIMULATION = "simulation"


class SafetyActionLabel(str, Enum):
    """Symbolic simulation-only safety supervision labels (never physical actuators)."""

    OBSERVE = "OBSERVE"
    LIMITED_OPERATION_LABEL = "LIMITED_OPERATION_LABEL"
    CONTROLLED_STOP_LABEL = "CONTROLLED_STOP_LABEL"
    EMERGENCY_STOP_LABEL = "EMERGENCY_STOP_LABEL"
    STANDSTILL_LABEL = "STANDSTILL_LABEL"
    UNRESOLVED_STOP_LABEL = "UNRESOLVED_STOP_LABEL"


# ---------------------------------------------------------------------------
# Shared Metadata Value Objects
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class BufferRef:
    """Immutable descriptor for large numeric arrays/images transported out-of-band."""

    buffer_id: str
    shape: Tuple[int, ...]
    dtype: str
    encoding: str
    byte_length: int
    sha256: Optional[str] = None

    def __post_init__(self) -> None:
        validate_nonempty_str(self.buffer_id, "buffer_id")
        if not isinstance(self.shape, tuple) or len(self.shape) == 0:
            raise ValueError("BufferRef.shape must be a non-empty tuple of positive ints")
        for dim in self.shape:
            validate_non_bool_int(dim, "BufferRef.shape dim", min_value=1)
        validate_nonempty_str(self.dtype, "dtype", max_len=32)
        validate_nonempty_str(self.encoding, "encoding", max_len=32)
        validate_non_bool_int(self.byte_length, "byte_length", min_value=0)
        if self.sha256 is not None:
            if not isinstance(self.sha256, str) or len(self.sha256) != 64:
                raise ValueError("BufferRef.sha256 must be a 64-character hex digest or None")
            int(self.sha256, 16)

    def to_dict(self) -> dict[str, Any]:
        return {
            "buffer_id": self.buffer_id,
            "shape": list(self.shape),
            "dtype": self.dtype,
            "encoding": self.encoding,
            "byte_length": self.byte_length,
            "sha256": self.sha256,
        }


@dataclass(frozen=True)
class MessageKey:
    """Globally unique key referencing an Envelope within a run."""

    run_id: str
    epoch: int
    source_id: str
    message_type: MessageType
    seq: int

    def __post_init__(self) -> None:
        validate_nonempty_str(self.run_id, "run_id", max_len=128)
        validate_non_bool_int(self.epoch, "epoch", min_value=0, max_value=(1 << 32) - 1)
        validate_nonempty_str(self.source_id, "source_id", max_len=128)
        if not isinstance(self.message_type, MessageType):
            raise TypeError(f"message_type must be MessageType, got {type(self.message_type).__name__}")
        validate_non_bool_int(self.seq, "seq", min_value=0, max_value=(1 << 64) - 1)

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "epoch": self.epoch,
            "source_id": self.source_id,
            "message_type": self.message_type.value,
            "seq": str(self.seq),
        }

    @classmethod
    def from_dict(cls, raw: Mapping[str, Any]) -> "MessageKey":
        seq_raw = raw["seq"]
        if isinstance(seq_raw, str):
            seq_val = int(seq_raw, 10)
        else:
            seq_val = validate_non_bool_int(seq_raw, "seq", min_value=0)
        return cls(
            run_id=str(raw["run_id"]),
            epoch=validate_non_bool_int(raw["epoch"], "epoch", min_value=0),
            source_id=str(raw["source_id"]),
            message_type=MessageType(raw["message_type"]),
            seq=seq_val,
        )


@dataclass(frozen=True)
class MetricEvidence:
    """
    Mandatory provenance bundle required before any estimate may claim
    MetricValidationStatus.EMPIRICALLY_VALIDATED_METRIC.

    SI units alone NEVER satisfy metric validation.
    """

    calibration_id: str
    eval_protocol_id: str
    dataset_split_id: str
    evidence_sha256: str
    held_out: bool
    odd_scope: str

    def __post_init__(self) -> None:
        validate_nonempty_str(self.calibration_id, "calibration_id")
        validate_nonempty_str(self.eval_protocol_id, "eval_protocol_id")
        validate_nonempty_str(self.dataset_split_id, "dataset_split_id")
        if not isinstance(self.evidence_sha256, str) or len(self.evidence_sha256) != 64:
            raise ValueError("evidence_sha256 must be a 64-character hex digest")
        int(self.evidence_sha256, 16)
        if type(self.held_out) is not bool:
            raise TypeError("held_out must be exact bool")
        if not self.held_out:
            raise ValueError("Empirical metric validation evidence must come from a held-out split")
        validate_nonempty_str(self.odd_scope, "odd_scope")

    def to_dict(self) -> dict[str, Any]:
        return {
            "calibration_id": self.calibration_id,
            "eval_protocol_id": self.eval_protocol_id,
            "dataset_split_id": self.dataset_split_id,
            "evidence_sha256": self.evidence_sha256,
            "held_out": self.held_out,
            "odd_scope": self.odd_scope,
        }


@dataclass(frozen=True)
class Provenance:
    """Complete lineage and reproducibility record carried by every Envelope."""

    producer: str
    backend: str
    algorithm_version: str
    code_revision: str
    config_hash: str
    model_hash: Optional[str] = None
    input_keys: Tuple[MessageKey, ...] = field(default_factory=tuple)
    correlation_ids: Tuple[str, ...] = field(default_factory=tuple)
    synthetic: bool = False
    evaluation_tier: EvaluationTier = EvaluationTier.EXPERIMENTAL
    legacy_heuristic_ancestor: bool = False

    def __post_init__(self) -> None:
        validate_nonempty_str(self.producer, "producer")
        validate_nonempty_str(self.backend, "backend")
        validate_nonempty_str(self.algorithm_version, "algorithm_version")
        validate_nonempty_str(self.code_revision, "code_revision")
        validate_nonempty_str(self.config_hash, "config_hash")
        if self.model_hash is not None:
            validate_nonempty_str(self.model_hash, "model_hash", max_len=128)
        if not isinstance(self.input_keys, tuple) or not all(
            isinstance(k, MessageKey) for k in self.input_keys
        ):
            raise TypeError("input_keys must be a tuple of MessageKey")
        if not isinstance(self.correlation_ids, tuple) or not all(
            isinstance(c, str) and bool(c.strip()) for c in self.correlation_ids
        ):
            raise TypeError("correlation_ids must be a tuple of non-empty strings")
        if type(self.synthetic) is not bool:
            raise TypeError("synthetic must be exact bool")
        if not isinstance(self.evaluation_tier, EvaluationTier):
            raise TypeError("evaluation_tier must be EvaluationTier")
        if type(self.legacy_heuristic_ancestor) is not bool:
            raise TypeError("legacy_heuristic_ancestor must be exact bool")

    def to_dict(self) -> dict[str, Any]:
        return {
            "producer": self.producer,
            "backend": self.backend,
            "algorithm_version": self.algorithm_version,
            "code_revision": self.code_revision,
            "config_hash": self.config_hash,
            "model_hash": self.model_hash,
            "input_keys": [k.to_dict() for k in self.input_keys],
            "correlation_ids": list(self.correlation_ids),
            "synthetic": self.synthetic,
            "evaluation_tier": self.evaluation_tier.value,
            "legacy_heuristic_ancestor": self.legacy_heuristic_ancestor,
        }


def is_sequence_of_numbers(seq: Sequence[Any]) -> bool:
    return all(
        not isinstance(x, (bool, np.bool_))
        and isinstance(x, (int, float, np.integer, np.floating))
        and math.isfinite(float(x))
        for x in seq
    )
