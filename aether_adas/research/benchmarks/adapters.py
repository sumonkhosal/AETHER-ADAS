"""
AETHER ADAS 2.0 — M16 Future Real-World & Simulation Dataset Adapter Interfaces.

Defines strict local-only adapter contracts for:
- KITTI Odometry / Raw
- EuRoC MAV
- nuScenes
- CARLA Replay Logs

NO datasets are downloaded or required in Phase 2. Every adapter verifies local presence,
forbids implicit downloads, reports coordinate/sensor conventions explicitly, and fails
closed with DatasetUnavailableError(ReasonCode.NO_SENSOR) when local data is absent.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Protocol, Sequence, Tuple, runtime_checkable

from ..core.types import ReasonCode, validate_nonempty_str
from .config import EvidenceLevel, GroundTruthProvenance
from .replay import ReplayObservation


class DatasetUnavailableError(FileNotFoundError):
    """Raised when an external dataset is not installed locally (no implicit downloads)."""

    def __init__(self, dataset_id: str, reason: ReasonCode, detail: str) -> None:
        super().__init__(f"Dataset {dataset_id!r} unavailable ({reason.value}): {detail}")
        self.dataset_id = dataset_id
        self.reason = reason
        self.detail = detail


@dataclass(frozen=True)
class DatasetAdapterSpec:
    dataset_id: str
    supported_modalities: Tuple[str, ...]
    native_frame_convention: str
    target_f00_frame: str
    timestamp_source: str
    evidence_level: EvidenceLevel
    allow_download: bool = False
    license_note: str = ""

    def __post_init__(self) -> None:
        validate_nonempty_str(self.dataset_id, "dataset_id")
        if self.allow_download is not False:
            raise ValueError("Implicit dataset downloads are strictly prohibited (allow_download must be False)")


@runtime_checkable
class DatasetAdapter(Protocol):
    @property
    def spec(self) -> DatasetAdapterSpec: ...

    def is_locally_available(self) -> bool: ...

    def list_sequences(self) -> Tuple[str, ...]: ...

    def ground_truth_provenance(self, sequence_id: str) -> GroundTruthProvenance: ...

    def load_sequence(self, sequence_id: str) -> Sequence[ReplayObservation[Any]]: ...


class _BaseExternalDatasetAdapter:
    """Shared local-only preflight base for external datasets (zero network access)."""

    def __init__(self, local_root: Path, spec: DatasetAdapterSpec, required_subdirs: Tuple[str, ...]) -> None:
        self._root = Path(local_root)
        self._spec = spec
        self._required_subdirs = required_subdirs

    @property
    def spec(self) -> DatasetAdapterSpec:
        return self._spec

    @property
    def local_root(self) -> Path:
        return self._root

    def is_locally_available(self) -> bool:
        if not self._root.is_dir():
            return False
        return all((self._root / sub).exists() for sub in self._required_subdirs)

    def _require_local(self) -> None:
        if not self.is_locally_available():
            raise DatasetUnavailableError(
                self._spec.dataset_id,
                ReasonCode.NO_SENSOR,
                f"Local directory {str(self._root)!r} missing required layout {list(self._required_subdirs)}; "
                "automatic downloads are disabled.",
            )

    def list_sequences(self) -> Tuple[str, ...]:
        self._require_local()
        return ()

    def ground_truth_provenance(self, sequence_id: str) -> GroundTruthProvenance:
        validate_nonempty_str(sequence_id, "sequence_id")
        return GroundTruthProvenance(
            source_id=f"{self._spec.dataset_id}:{sequence_id}",
            independent_of_sut=True,
            synthetic=(self._spec.evidence_level == EvidenceLevel.E3_CLOSED_LOOP_SIMULATION),
            generator_version="external_dataset_adapter_v1",
            calibration_id=f"{self._spec.dataset_id}_{sequence_id}_calib",
            description=f"External dataset adapter interface for {self._spec.dataset_id} ({self._spec.native_frame_convention}).",
        )

    def load_sequence(self, sequence_id: str) -> Sequence[ReplayObservation[Any]]:
        self._require_local()
        raise NotImplementedError(
            f"Sequence loader for {self._spec.dataset_id!r} requires local dataset verification during E2/E3 phase."
        )


class KittiOdometryAdapter(_BaseExternalDatasetAdapter):
    """Future KITTI Odometry/Raw adapter (camera RDF + Velodyne FLU -> F00 canonical FLU)."""

    def __init__(self, local_root: Path) -> None:
        super().__init__(
            local_root=local_root,
            spec=DatasetAdapterSpec(
                dataset_id="kitti_odometry",
                supported_modalities=("stereo_rgb", "lidar_velodyne", "gt_poses_se3", "calibration"),
                native_frame_convention="cam0_rdf_and_velodyne_flu",
                target_f00_frame="base_link",
                timestamp_source="times.txt_converted_to_int64_ns",
                evidence_level=EvidenceLevel.E2_REAL_DATASET_BENCHMARK,
                license_note="CC BY-NC-SA 3.0 (non-commercial research only)",
            ),
            required_subdirs=("sequences", "poses"),
        )


class EurocMavAdapter(_BaseExternalDatasetAdapter):
    """Future EuRoC MAV stereo-inertial adapter (ASL format -> F00 canonical FLU)."""

    def __init__(self, local_root: Path) -> None:
        super().__init__(
            local_root=local_root,
            spec=DatasetAdapterSpec(
                dataset_id="euroc_mav",
                supported_modalities=("stereo_gray", "imu", "gt_leica_vicon", "calibration"),
                native_frame_convention="euroc_body_and_cam_rdf",
                target_f00_frame="base_link",
                timestamp_source="native_int64_ns_csv",
                evidence_level=EvidenceLevel.E2_REAL_DATASET_BENCHMARK,
                license_note="CC BY-SA 4.0",
            ),
            required_subdirs=("mav0",),
        )


class NuScenesAdapter(_BaseExternalDatasetAdapter):
    """Future nuScenes multi-camera + LiDAR + radar adapter."""

    def __init__(self, local_root: Path) -> None:
        super().__init__(
            local_root=local_root,
            spec=DatasetAdapterSpec(
                dataset_id="nuscenes",
                supported_modalities=("surround_6cam", "lidar", "radar", "ego_pose", "3d_boxes", "calibration"),
                native_frame_convention="ego_flu_and_cam_rdf",
                target_f00_frame="base_link",
                timestamp_source="microseconds_exact_x1000_int64_ns",
                evidence_level=EvidenceLevel.E2_REAL_DATASET_BENCHMARK,
                license_note="CC BY-NC-SA 4.0 (non-commercial research only)",
            ),
            required_subdirs=("samples", "sweeps"),
        )


class CarlaReplayAdapter(_BaseExternalDatasetAdapter):
    """Future CARLA 0.9.15 simulation replay adapter (UE left-handed -> F00 FLU via geometry.py)."""

    def __init__(self, local_root: Path) -> None:
        super().__init__(
            local_root=local_root,
            spec=DatasetAdapterSpec(
                dataset_id="carla_sim_replay",
                supported_modalities=("multi_cam_rgb", "depth_gt", "semantic_gt", "ego_pose_ue", "calibration"),
                native_frame_convention="unreal_left_handed_x_fwd_y_right_z_up",
                target_f00_frame="base_link",
                timestamp_source="sim_fixed_step_int64_ns",
                evidence_level=EvidenceLevel.E3_CLOSED_LOOP_SIMULATION,
                license_note="MIT (CARLA simulator; requires separate Python 3.10 carla-sim env)",
            ),
            required_subdirs=("manifest.json",),
        )


def create_default_adapter_registry(datasets_root: Path) -> Dict[str, DatasetAdapter]:
    """Instantiate local-only dataset adapter interfaces without touching the network."""
    root = Path(datasets_root)
    return {
        "kitti_odometry": KittiOdometryAdapter(root / "kitti"),
        "euroc_mav": EurocMavAdapter(root / "euroc"),
        "nuscenes": NuScenesAdapter(root / "nuscenes"),
        "carla_sim_replay": CarlaReplayAdapter(root / "carla"),
    }
