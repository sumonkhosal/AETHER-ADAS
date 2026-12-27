"""
AETHER ADAS 2.0 — M16 Experiment Configuration, Provenance & Environment Capture.

Enforces:
- Versioned ExperimentConfig with deterministic seeds, dataset/sequence IDs,
  and mandatory independent GroundTruthProvenance.
- Explicit epistemic separation between E0 (design), E1 (synthetic),
  E2 (real dataset), and E3 (closed-loop simulation).
- Reproducible environment capture (OS, Python, NumPy/SciPy/OpenCV, lockfile hash,
  zero implicit torch import, process RSS memory).
"""

from __future__ import annotations

import ctypes
import hashlib
import json
import os
import platform
import sys
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, Mapping, Optional, Tuple

import cv2
import numpy as np
import scipy

from ..core.types import (
    SCHEMA_VERSION,
    validate_non_bool_int,
    validate_nonempty_str,
)


class EvidenceLevel(str, Enum):
    E0_DESIGN_ONLY = "E0_design_only"
    E1_SYNTHETIC_VERIFICATION = "E1_synthetic_verification"
    E2_REAL_DATASET_BENCHMARK = "E2_real_dataset_benchmark"
    E3_CLOSED_LOOP_SIMULATION = "E3_closed_loop_simulation"


class ValidationMaturity(str, Enum):
    """Explicit separation required by M16-B between implementation and scientific validation."""

    IMPLEMENTED = "implemented"
    UNIT_TESTED = "unit_tested"
    SYNTHETICALLY_VERIFIED = "synthetically_verified"
    REAL_DATASET_TESTED = "real_dataset_tested"
    INDEPENDENTLY_SCIENTIFICALLY_VALIDATED = "independently_scientifically_validated"


@dataclass(frozen=True)
class GroundTruthProvenance:
    """Provenance record enforcing that ground truth is independent of the algorithm under test."""

    source_id: str
    independent_of_sut: bool
    synthetic: bool
    generator_version: str
    calibration_id: Optional[str]
    description: str

    def __post_init__(self) -> None:
        validate_nonempty_str(self.source_id, "source_id")
        if type(self.independent_of_sut) is not bool:
            raise TypeError("independent_of_sut must be exact bool")
        if not self.independent_of_sut:
            raise ValueError(
                "GroundTruthProvenance requires independent_of_sut=True; "
                "comparing two heuristic estimates cannot be reported as ground truth"
            )
        if type(self.synthetic) is not bool:
            raise TypeError("synthetic must be exact bool")
        validate_nonempty_str(self.generator_version, "generator_version")
        if self.calibration_id is not None:
            validate_nonempty_str(self.calibration_id, "calibration_id")
        validate_nonempty_str(self.description, "description", max_len=512)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source_id": self.source_id,
            "independent_of_sut": self.independent_of_sut,
            "synthetic": self.synthetic,
            "generator_version": self.generator_version,
            "calibration_id": self.calibration_id,
            "description": self.description,
        }


@dataclass(frozen=True)
class ExperimentConfig:
    """Versioned, deterministic benchmark experiment configuration."""

    experiment_id: str
    module_id: str
    dataset_id: str
    sequence_id: str
    seed: int
    evidence_level: EvidenceLevel
    gt_provenance: GroundTruthProvenance
    thresholds_file: Optional[str] = None
    parameters: Tuple[Tuple[str, Any], ...] = field(default_factory=tuple)
    schema_version: str = SCHEMA_VERSION

    def __post_init__(self) -> None:
        if self.schema_version != SCHEMA_VERSION:
            raise ValueError(f"Unsupported ExperimentConfig schema_version={self.schema_version!r}")
        validate_nonempty_str(self.experiment_id, "experiment_id")
        validate_nonempty_str(self.module_id, "module_id")
        validate_nonempty_str(self.dataset_id, "dataset_id")
        validate_nonempty_str(self.sequence_id, "sequence_id")
        validate_non_bool_int(self.seed, "seed", min_value=0)
        if not isinstance(self.evidence_level, EvidenceLevel):
            raise TypeError("evidence_level must be EvidenceLevel")
        if not isinstance(self.gt_provenance, GroundTruthProvenance):
            raise TypeError("gt_provenance must be GroundTruthProvenance")
        if self.gt_provenance.synthetic and self.evidence_level == EvidenceLevel.E2_REAL_DATASET_BENCHMARK:
            raise ValueError("Synthetic ground truth cannot claim E2_real_dataset_benchmark evidence level")
        # Ensure finite JSON serializability of parameters
        params_dict = dict(self.parameters)
        json.dumps(params_dict, allow_nan=False, sort_keys=True)

    def params_dict(self) -> Dict[str, Any]:
        return dict(self.parameters)

    def config_hash(self) -> str:
        payload = {
            "schema_version": self.schema_version,
            "experiment_id": self.experiment_id,
            "module_id": self.module_id,
            "dataset_id": self.dataset_id,
            "sequence_id": self.sequence_id,
            "seed": self.seed,
            "evidence_level": self.evidence_level.value,
            "gt_provenance": self.gt_provenance.to_dict(),
            "thresholds_file": self.thresholds_file,
            "parameters": self.params_dict(),
        }
        canonical = json.dumps(payload, allow_nan=False, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "experiment_id": self.experiment_id,
            "module_id": self.module_id,
            "dataset_id": self.dataset_id,
            "sequence_id": self.sequence_id,
            "seed": self.seed,
            "evidence_level": self.evidence_level.value,
            "gt_provenance": self.gt_provenance.to_dict(),
            "thresholds_file": self.thresholds_file,
            "config_hash": self.config_hash(),
            "parameters": self.params_dict(),
        }


@dataclass(frozen=True)
class EnvironmentSnapshot:
    platform: str
    python_version: str
    numpy_version: str
    scipy_version: str
    opencv_version: str
    cpu_count: int
    torch_loaded: bool
    lockfile_sha256: Optional[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "platform": self.platform,
            "python_version": self.python_version,
            "numpy_version": self.numpy_version,
            "scipy_version": self.scipy_version,
            "opencv_version": self.opencv_version,
            "cpu_count": self.cpu_count,
            "torch_loaded": self.torch_loaded,
            "lockfile_sha256": self.lockfile_sha256,
        }


def get_process_rss_mb() -> Optional[float]:
    """Return current process RSS in MiB using OS stdlib/ctypes (zero external deps)."""
    if sys.platform == "win32":
        try:
            class _PROCESS_MEMORY_COUNTERS(ctypes.Structure):
                _fields_ = [
                    ("cb", ctypes.c_ulong),
                    ("PageFaultCount", ctypes.c_ulong),
                    ("PeakWorkingSetSize", ctypes.c_size_t),
                    ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t),
                    ("PeakPagefileUsage", ctypes.c_size_t),
                ]

            counters = _PROCESS_MEMORY_COUNTERS()
            counters.cb = ctypes.sizeof(_PROCESS_MEMORY_COUNTERS)
            handle = ctypes.windll.kernel32.GetCurrentProcess()
            if ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
                return float(counters.WorkingSetSize) / (1024.0 * 1024.0)
        except Exception:
            return None
    try:
        import resource

        usage = resource.getrusage(resource.RUSAGE_SELF)
        # Linux reports KiB, macOS reports bytes
        divisor = 1024.0 * 1024.0 if sys.platform == "darwin" else 1024.0
        return float(usage.ru_maxrss) / divisor
    except Exception:
        return None


def capture_environment_snapshot(lockfile_path: Optional[Path] = None) -> EnvironmentSnapshot:
    """Capture runtime software & hardware metadata without importing GPU libraries."""
    lock_sha: Optional[str] = None
    if lockfile_path is None:
        candidate = Path(__file__).resolve().parents[3] / "requirements-core-cpu.lock.txt"
        if candidate.is_file():
            lockfile_path = candidate
    if lockfile_path is not None and lockfile_path.is_file():
        lock_sha = hashlib.sha256(lockfile_path.read_bytes()).hexdigest().lower()

    return EnvironmentSnapshot(
        platform=platform.platform(),
        python_version=platform.python_version(),
        numpy_version=str(np.__version__),
        scipy_version=str(scipy.__version__),
        opencv_version=str(cv2.__version__),
        cpu_count=max(1, int(os.cpu_count() or 1)),
        torch_loaded=("torch" in sys.modules),
        lockfile_sha256=lock_sha,
    )


def load_pre_registered_thresholds(thresholds_path: Path) -> Dict[str, Any]:
    """Load and verify a frozen pre-registered threshold specification."""
    raw = json.loads(thresholds_path.read_text(encoding="utf-8"))
    if raw.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"Unsupported threshold schema_version={raw.get('schema_version')!r}")
    if raw.get("frozen_before_execution") is not True:
        raise ValueError("Pre-registered threshold file must declare frozen_before_execution=true")
    return raw
