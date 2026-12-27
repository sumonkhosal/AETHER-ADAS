"""
AETHER ADAS 2.0 — M07 Versioned Calibration Registry & F00 FrameRegistry Bridge.

Replaces M07 v0.1.1 `io_sync.load()` (which rejected anything other than
`status == 'experimental_unvalidated'`) with full Draft 2020-12 `calibration_v1.schema.json`
serialization, version/provenance lookup, and direct F00 `FrameRegistry` population.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple

import jsonschema
import numpy as np

from ...core.contracts import Calibration, CameraIntrinsics, TransformEstimate
from ...core.geometry import (
    FrameRegistry,
    RigidTransform,
    camera_optical_frame,
    quaternion_xyzw_to_rotation,
    se3_from_rt,
)
from ...core.time_sync import ClockOffsetModel, json_str_to_timestamp_ns
from ...core.types import ClockDomain, DistortionModel, ReasonCode, TimeQuality, validate_nonempty_str
from .models import CalibratedCamera


class CalibrationRegistryError(ValueError):
    """Raised on missing calibration, frame mismatch, or calibration version mismatch."""

    def __init__(self, message: str, reason: ReasonCode = ReasonCode.NO_CALIBRATION) -> None:
        super().__init__(message)
        self.reason = reason


def _load_calibration_schema(schema_path: Optional[Path] = None) -> Dict[str, Any]:
    if schema_path is None:
        schema_path = Path(__file__).resolve().parents[4] / "schemas" / "research" / "calibration_v1.schema.json"
    return json.loads(schema_path.read_text(encoding="utf-8"))


def calibration_from_dict(raw: Mapping[str, Any], *, validate_schema: bool = True) -> Calibration:
    """Deserialize and schema-validate a canonical F00 Calibration payload."""
    if validate_schema:
        jsonschema.Draft202012Validator(_load_calibration_schema()).validate(dict(raw))

    intrinsics = tuple(
        CameraIntrinsics(
            camera_id=item["camera_id"],
            distortion_model=DistortionModel(item["distortion_model"]),
            K=np.array(item["K"], dtype=np.float64),
            distortion_coeffs=tuple(float(v) for v in item["distortion_coeffs"]),
            width=int(item["width"]),
            height=int(item["height"]),
        )
        for item in raw["intrinsics"]
    )
    extrinsics = tuple(
        TransformEstimate(
            parent_frame=item["parent_frame"],
            child_frame=item["child_frame"],
            quaternion_xyzw=np.array(item["quaternion_xyzw"], dtype=np.float64),
            translation_m=np.array(item["translation_m"], dtype=np.float64),
            covariance6x6=(
                np.array(item["covariance6x6"], dtype=np.float64) if item.get("covariance6x6") is not None else None
            ),
            scale_factor=item.get("scale_factor"),
            scale_variance=item.get("scale_variance"),
            map_revision=item.get("map_revision"),
        )
        for item in raw["extrinsics"]
    )
    clock_models = tuple(
        ClockOffsetModel(
            clock_id=item["clock_id"],
            source_domain=ClockDomain(item["source_domain"]),
            target_domain=ClockDomain(item["target_domain"]),
            sensor_origin_ns=json_str_to_timestamp_ns(item["sensor_origin_ns"], "sensor_origin_ns"),
            canonical_origin_ns=json_str_to_timestamp_ns(item["canonical_origin_ns"], "canonical_origin_ns"),
            offset_ns=json_str_to_timestamp_ns(item["offset_ns"], "offset_ns"),
            drift_ppm=float(item["drift_ppm"]),
            time_quality=TimeQuality(item["time_quality"]),
            time_sigma_ns=(
                json_str_to_timestamp_ns(item["time_sigma_ns"], "time_sigma_ns")
                if item.get("time_sigma_ns") is not None
                else None
            ),
        )
        for item in raw["clock_models"]
    )
    return Calibration(
        rig_id=raw["rig_id"],
        calibration_id=raw["calibration_id"],
        intrinsics=intrinsics,
        extrinsics=extrinsics,
        clock_models=clock_models,
        valid_from_ns=json_str_to_timestamp_ns(raw["valid_from_ns"], "valid_from_ns"),
        source_method=raw["source_method"],
        calibration_report_sha256=raw["calibration_report_sha256"],
    )


class CalibrationRegistry:
    """
    Versioned local calibration registry integrated with F00 FrameRegistry.

    Enforces strict calibration_id matching (no silent version fallback) and
    validates every persisted JSON calibration file against calibration_v1.schema.json.
    """

    def __init__(self) -> None:
        self._records: Dict[str, Calibration] = {}
        self._active_id: Optional[str] = None

    def register(self, calibration: Calibration, *, set_active: bool = True) -> None:
        if not isinstance(calibration, Calibration):
            raise TypeError("calibration must be F00 Calibration")
        if calibration.calibration_id in self._records:
            raise CalibrationRegistryError(
                f"Duplicate calibration_id={calibration.calibration_id!r}",
                reason=ReasonCode.INVALID_EVIDENCE,
            )
        self._records[calibration.calibration_id] = calibration
        if set_active or self._active_id is None:
            self._active_id = calibration.calibration_id

    @property
    def active_calibration_id(self) -> Optional[str]:
        return self._active_id

    def list_calibration_ids(self) -> Tuple[str, ...]:
        return tuple(sorted(self._records.keys()))

    def get(
        self,
        calibration_id: str,
        *,
        expected_calibration_id: Optional[str] = None,
    ) -> Calibration:
        validate_nonempty_str(calibration_id, "calibration_id")
        if expected_calibration_id is not None and calibration_id != expected_calibration_id:
            raise CalibrationRegistryError(
                f"Calibration version mismatch: requested {calibration_id!r} != expected {expected_calibration_id!r}",
                reason=ReasonCode.NO_CALIBRATION,
            )
        if calibration_id not in self._records:
            raise CalibrationRegistryError(
                f"Calibration {calibration_id!r} not found in CalibrationRegistry",
                reason=ReasonCode.NO_CALIBRATION,
            )
        return self._records[calibration_id]

    def get_camera(
        self,
        calibration_id: str,
        camera_id: str,
        *,
        expected_calibration_id: Optional[str] = None,
    ) -> CalibratedCamera:
        cal = self.get(calibration_id, expected_calibration_id=expected_calibration_id)
        for intr in cal.intrinsics:
            if intr.camera_id == camera_id:
                return CalibratedCamera(intrinsics=intr)
        raise CalibrationRegistryError(
            f"Camera {camera_id!r} missing from calibration {calibration_id!r}",
            reason=ReasonCode.NO_CALIBRATION,
        )

    def get_extrinsic(
        self,
        calibration_id: str,
        camera_id: str,
        *,
        expected_parent_frame: Optional[str] = None,
        expected_calibration_id: Optional[str] = None,
    ) -> TransformEstimate:
        cal = self.get(calibration_id, expected_calibration_id=expected_calibration_id)
        opt_frame = camera_optical_frame(camera_id)
        for ext in cal.extrinsics:
            if ext.child_frame == opt_frame:
                if expected_parent_frame is not None and ext.parent_frame != expected_parent_frame:
                    raise CalibrationRegistryError(
                        f"Extrinsic parent frame mismatch for {opt_frame!r}: "
                        f"got {ext.parent_frame!r}, expected {expected_parent_frame!r}",
                        reason=ReasonCode.NO_CALIBRATION,
                    )
                return ext
        raise CalibrationRegistryError(
            f"Extrinsic for {opt_frame!r} missing from calibration {calibration_id!r}",
            reason=ReasonCode.NO_CALIBRATION,
        )

    def populate_frame_registry(
        self,
        calibration_id: str,
        frame_registry: Optional[FrameRegistry] = None,
        *,
        expected_calibration_id: Optional[str] = None,
    ) -> FrameRegistry:
        """Register every calibrated extrinsic from `calibration_id` into an F00 FrameRegistry."""
        cal = self.get(calibration_id, expected_calibration_id=expected_calibration_id)
        reg = frame_registry if frame_registry is not None else FrameRegistry()
        for ext in cal.extrinsics:
            if ext.translation_m is None:
                raise CalibrationRegistryError(
                    f"Extrinsic {ext.parent_frame}<-{ext.child_frame} lacks metric translation_m",
                    reason=ReasonCode.NO_SCALE,
                )
            T = se3_from_rt(quaternion_xyzw_to_rotation(ext.quaternion_xyzw), ext.translation_m)
            reg.register(
                RigidTransform(parent_frame=ext.parent_frame, child_frame=ext.child_frame, matrix=T)
            )
        return reg

    def save_json(self, calibration_id: str, path: Path) -> None:
        cal = self.get(calibration_id)
        payload = cal.to_dict()
        jsonschema.Draft202012Validator(_load_calibration_schema()).validate(payload)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, indent=2, allow_nan=False, sort_keys=True), encoding="utf-8")

    def load_json(self, path: Path, *, set_active: bool = True) -> Calibration:
        raw = json.loads(path.read_text(encoding="utf-8"))
        cal = calibration_from_dict(raw, validate_schema=True)
        self.register(cal, set_active=set_active)
        return cal
