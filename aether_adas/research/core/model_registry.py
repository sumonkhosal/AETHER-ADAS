"""
AETHER ADAS 2.0 — F00 Trusted Model Provenance & Security Registry.

Enforces:
- Explicit model metadata (id, version, backend, source, license, SHA-256, format,
  capabilities, resource requirements, validation status, approval).
- Zero implicit network downloads (rejects remote URLs).
- Rejects checksum mismatches, unapproved models, format mismatches, and raw pickle loading.
- CRITICAL EPISTEMIC RULE: A SHA-256 checksum match verifies byte integrity ONLY.
  It NEVER establishes model trust or scientific validity on its own.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Dict, Mapping, Optional, Tuple

from .types import ReasonCode, validate_finite_float, validate_non_bool_int, validate_nonempty_str


class ModelFormat(str, Enum):
    SAFETENSORS = "safetensors"
    ONNX = "onnx"
    PYTORCH_STATE_DICT_WEIGHTS_ONLY = "pytorch_weights_only"
    LEGACY_PT_UNSAFE_RESTRICTED = "legacy_pt_restricted"


class ModelValidationStatus(str, Enum):
    """Explicit separation between byte integrity and scientific validation."""

    UNVALIDATED = "UNVALIDATED"
    CHECKSUM_VERIFIED_ONLY = "CHECKSUM_VERIFIED_ONLY"
    SYNTHETIC_SMOKE_ONLY = "SYNTHETIC_SMOKE_ONLY"
    EMPIRICALLY_BENCHMARKED = "EMPIRICALLY_BENCHMARKED"


_FORMAT_EXTENSIONS: Dict[ModelFormat, Tuple[str, ...]] = {
    ModelFormat.SAFETENSORS: (".safetensors",),
    ModelFormat.ONNX: (".onnx",),
    ModelFormat.PYTORCH_STATE_DICT_WEIGHTS_ONLY: (".pth", ".pt"),
    ModelFormat.LEGACY_PT_UNSAFE_RESTRICTED: (".pt", ".pth"),
}


class ModelSecurityError(RuntimeError):
    """Raised when model verification, approval, or format policy fails."""

    def __init__(self, message: str, reason: ReasonCode) -> None:
        super().__init__(message)
        self.reason = reason


@dataclass(frozen=True)
class ModelRecord:
    model_id: str
    version: str
    backend: str
    source: str
    license: str
    sha256: str
    expected_format: ModelFormat
    capabilities: Tuple[str, ...]
    min_ram_mb: int
    min_vram_mb: int
    requires_gpu: bool
    validation_status: ModelValidationStatus
    approved: bool
    local_relative_path: Optional[str] = None
    notes: str = ""

    def __post_init__(self) -> None:
        validate_nonempty_str(self.model_id, "model_id")
        validate_nonempty_str(self.version, "version")
        validate_nonempty_str(self.backend, "backend")
        validate_nonempty_str(self.source, "source")
        validate_nonempty_str(self.license, "license")
        if not isinstance(self.sha256, str) or len(self.sha256) != 64:
            raise ValueError("ModelRecord.sha256 must be a 64-character hex digest")
        int(self.sha256, 16)
        object.__setattr__(self, "sha256", self.sha256.lower())
        if not isinstance(self.expected_format, ModelFormat):
            raise TypeError("expected_format must be ModelFormat")
        if not isinstance(self.capabilities, tuple) or not all(
            isinstance(c, str) and bool(c.strip()) for c in self.capabilities
        ):
            raise TypeError("capabilities must be tuple of non-empty strings")
        validate_non_bool_int(self.min_ram_mb, "min_ram_mb", min_value=0)
        validate_non_bool_int(self.min_vram_mb, "min_vram_mb", min_value=0)
        if type(self.requires_gpu) is not bool or type(self.approved) is not bool:
            raise TypeError("requires_gpu and approved must be exact bool")
        if not isinstance(self.validation_status, ModelValidationStatus):
            raise TypeError("validation_status must be ModelValidationStatus")
        if self.local_relative_path is not None:
            p = validate_nonempty_str(self.local_relative_path, "local_relative_path")
            if p.startswith(("http://", "https://", "ftp://", "s3://")):
                raise ValueError("Remote model URLs are forbidden; local files only")
            if ".." in Path(p).parts:
                raise ValueError("Path traversal ('..') is forbidden in local_relative_path")

    def to_dict(self) -> dict[str, Any]:
        return {
            "model_id": self.model_id,
            "version": self.version,
            "backend": self.backend,
            "source": self.source,
            "license": self.license,
            "sha256": self.sha256,
            "expected_format": self.expected_format.value,
            "capabilities": list(self.capabilities),
            "min_ram_mb": self.min_ram_mb,
            "min_vram_mb": self.min_vram_mb,
            "requires_gpu": self.requires_gpu,
            "validation_status": self.validation_status.value,
            "approved": self.approved,
            "local_relative_path": self.local_relative_path,
            "notes": self.notes,
        }


@dataclass(frozen=True)
class ModelVerificationResult:
    ok: bool
    model_id: str
    reason_code: ReasonCode
    computed_sha256: Optional[str]
    checksum_matched: bool
    scientifically_validated: bool
    detail: str


def compute_file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().lower()


class ModelRegistry:
    """
    Local-only model registry enforcing checksum verification, approval gates,
    safe format checks, and explicit epistemic separation between integrity and validity.
    """

    def __init__(self, allowed_root: Optional[Path] = None) -> None:
        self._records: Dict[str, ModelRecord] = {}
        self._allowed_root = allowed_root.resolve() if allowed_root is not None else None

    def register(self, record: ModelRecord) -> None:
        if not isinstance(record, ModelRecord):
            raise TypeError("record must be ModelRecord")
        if record.model_id in self._records:
            raise ValueError(f"Duplicate model_id={record.model_id!r}")
        self._records[record.model_id] = record

    def get(self, model_id: str) -> ModelRecord:
        if model_id not in self._records:
            raise KeyError(f"Unregistered model_id={model_id!r}")
        return self._records[model_id]

    @property
    def model_ids(self) -> Tuple[str, ...]:
        return tuple(sorted(self._records.keys()))

    @classmethod
    def from_json_file(cls, manifest_path: Path, *, allowed_root: Optional[Path] = None) -> "ModelRegistry":
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict) or not isinstance(raw.get("models"), list):
            raise ValueError("Model registry JSON must contain a top-level 'models' list")
        reg = cls(allowed_root=allowed_root)
        for item in raw["models"]:
            rec = ModelRecord(
                model_id=item["model_id"],
                version=item["version"],
                backend=item["backend"],
                source=item["source"],
                license=item["license"],
                sha256=item["sha256"],
                expected_format=ModelFormat(item["expected_format"]),
                capabilities=tuple(item["capabilities"]),
                min_ram_mb=item["min_ram_mb"],
                min_vram_mb=item["min_vram_mb"],
                requires_gpu=item["requires_gpu"],
                validation_status=ModelValidationStatus(item["validation_status"]),
                approved=item["approved"],
                local_relative_path=item.get("local_relative_path"),
                notes=item.get("notes", ""),
            )
            reg.register(rec)
        return reg

    def verify_for_load(
        self,
        model_id: str,
        file_path: Path,
        *,
        require_scientifically_validated: bool = False,
        allow_restricted_legacy_format: bool = False,
    ) -> ModelVerificationResult:
        """
        Verify a local model artifact prior to loading.
        Never downloads remote files. Checksum match NEVER upgrades scientific validity.
        """
        if model_id not in self._records:
            return ModelVerificationResult(
                ok=False,
                model_id=model_id,
                reason_code=ReasonCode.MODEL_UNAPPROVED,
                computed_sha256=None,
                checksum_matched=False,
                scientifically_validated=False,
                detail=f"Model {model_id!r} is not registered in ModelRegistry",
            )
        rec = self._records[model_id]

        if not rec.approved:
            return ModelVerificationResult(
                ok=False,
                model_id=model_id,
                reason_code=ReasonCode.MODEL_UNAPPROVED,
                computed_sha256=None,
                checksum_matched=False,
                scientifically_validated=False,
                detail=f"Model {model_id!r} is registered but NOT approved for loading",
            )

        if rec.expected_format == ModelFormat.LEGACY_PT_UNSAFE_RESTRICTED and not allow_restricted_legacy_format:
            return ModelVerificationResult(
                ok=False,
                model_id=model_id,
                reason_code=ReasonCode.MODEL_UNAPPROVED,
                computed_sha256=None,
                checksum_matched=False,
                scientifically_validated=False,
                detail=f"Model {model_id!r} uses restricted legacy pickle format; refused in research core",
            )

        resolved = file_path.resolve()
        if self._allowed_root is not None:
            try:
                resolved.relative_to(self._allowed_root)
            except ValueError:
                return ModelVerificationResult(
                    ok=False,
                    model_id=model_id,
                    reason_code=ReasonCode.MODEL_UNAPPROVED,
                    computed_sha256=None,
                    checksum_matched=False,
                    scientifically_validated=False,
                    detail=f"Model path {resolved} escapes allowed_root {self._allowed_root}",
                )

        if not resolved.exists() or not resolved.is_file():
            return ModelVerificationResult(
                ok=False,
                model_id=model_id,
                reason_code=ReasonCode.NO_EVIDENCE,
                computed_sha256=None,
                checksum_matched=False,
                scientifically_validated=False,
                detail=f"Local model file not found (implicit downloads forbidden): {resolved}",
            )

        valid_exts = _FORMAT_EXTENSIONS[rec.expected_format]
        if resolved.suffix.lower() not in valid_exts:
            return ModelVerificationResult(
                ok=False,
                model_id=model_id,
                reason_code=ReasonCode.INVALID_EVIDENCE,
                computed_sha256=None,
                checksum_matched=False,
                scientifically_validated=False,
                detail=f"Unexpected file extension {resolved.suffix!r} for format {rec.expected_format.value}",
            )

        actual_sha = compute_file_sha256(resolved)
        if actual_sha != rec.sha256:
            return ModelVerificationResult(
                ok=False,
                model_id=model_id,
                reason_code=ReasonCode.CHECKSUM_MISMATCH,
                computed_sha256=actual_sha,
                checksum_matched=False,
                scientifically_validated=False,
                detail=f"SHA-256 mismatch: expected {rec.sha256}, got {actual_sha}",
            )

        # CRITICAL: Checksum match verifies byte integrity ONLY, NOT scientific validity!
        sci_valid = rec.validation_status == ModelValidationStatus.EMPIRICALLY_BENCHMARKED
        if require_scientifically_validated and not sci_valid:
            return ModelVerificationResult(
                ok=False,
                model_id=model_id,
                reason_code=ReasonCode.MISSING_METRIC_EVIDENCE,
                computed_sha256=actual_sha,
                checksum_matched=True,
                scientifically_validated=False,
                detail=(
                    f"Checksum verified for {model_id!r}, but validation_status="
                    f"{rec.validation_status.value} does NOT establish scientific validity"
                ),
            )

        return ModelVerificationResult(
            ok=True,
            model_id=model_id,
            reason_code=ReasonCode.NONE,
            computed_sha256=actual_sha,
            checksum_matched=True,
            scientifically_validated=sci_valid,
            detail=(
                f"Checksum verified for {model_id!r}; scientific_validation={sci_valid} "
                f"(status={rec.validation_status.value})"
            ),
        )

    def require_verified_load(
        self,
        model_id: str,
        file_path: Path,
        *,
        require_scientifically_validated: bool = False,
        allow_restricted_legacy_format: bool = False,
    ) -> ModelVerificationResult:
        res = self.verify_for_load(
            model_id,
            file_path,
            require_scientifically_validated=require_scientifically_validated,
            allow_restricted_legacy_format=allow_restricted_legacy_format,
        )
        if not res.ok:
            raise ModelSecurityError(res.detail, res.reason_code)
        return res
