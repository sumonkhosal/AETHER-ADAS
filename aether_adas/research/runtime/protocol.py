"""
AETHER ADAS 2.0 — F00 Runtime Protocols, Lifecycle, Resource Budgets,
Timeouts/Cancellation, and Structured Diagnostic Logging.

Zero PyTorch/CUDA/GPU dependencies. All runtime interfaces are CPU-executable.
"""

from __future__ import annotations

import json
import threading
from collections import deque
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Deque, Dict, Mapping, Optional, Protocol, Sequence, Tuple, runtime_checkable

from ..core.contracts import Envelope, HealthReport
from ..core.geometry import FrameRegistry
from ..core.model_registry import ModelRegistry
from ..core.safety import SimulationContext
from ..core.time_sync import MonotonicClock, UINT32_MAX, validate_timestamp_ns
from ..core.types import (
    ExecutionMode,
    MessageType,
    ReasonCode,
    SCHEMA_VERSION,
    validate_finite_float,
    validate_non_bool_int,
    validate_nonempty_str,
)


class OperationCancelledError(RuntimeError):
    """Raised when a CancellationToken triggers before or during execution."""


class ExecutionTimeoutError(TimeoutError):
    """Raised when a step exceeds its declared monotonic deadline."""


class LifecycleError(RuntimeError):
    """Raised on illegal module/backend lifecycle state transitions."""


class LifecycleState(str, Enum):
    CREATED = "CREATED"
    CONFIGURED = "CONFIGURED"
    RUNNING = "RUNNING"
    CLOSED = "CLOSED"
    FAILED = "FAILED"


@dataclass(frozen=True)
class ResourceBudget:
    max_ram_mb: int = 1024
    max_vram_mb: int = 0
    max_cpu_threads: int = 4
    max_latency_ms: float = 50.0
    requires_gpu: bool = False
    allow_network_downloads: bool = False

    def __post_init__(self) -> None:
        validate_non_bool_int(self.max_ram_mb, "max_ram_mb", min_value=16)
        validate_non_bool_int(self.max_vram_mb, "max_vram_mb", min_value=0)
        validate_non_bool_int(self.max_cpu_threads, "max_cpu_threads", min_value=1, max_value=128)
        validate_finite_float(self.max_latency_ms, "max_latency_ms", strictly_positive=True)
        if type(self.requires_gpu) is not bool or type(self.allow_network_downloads) is not bool:
            raise TypeError("requires_gpu and allow_network_downloads must be exact bool")
        if self.requires_gpu and self.max_vram_mb <= 0:
            raise ValueError("requires_gpu=True requires max_vram_mb > 0")
        if self.allow_network_downloads:
            raise ValueError("Implicit network downloads are prohibited in F00 ResourceBudget")

    def to_dict(self) -> dict[str, Any]:
        return {
            "max_ram_mb": self.max_ram_mb,
            "max_vram_mb": self.max_vram_mb,
            "max_cpu_threads": self.max_cpu_threads,
            "max_latency_ms": self.max_latency_ms,
            "requires_gpu": self.requires_gpu,
            "allow_network_downloads": self.allow_network_downloads,
        }


@dataclass(frozen=True)
class CapabilityDeclaration:
    backend_name: str
    module_id: str
    version: str
    supported_modes: Tuple[ExecutionMode, ...]
    input_types: Tuple[MessageType, ...]
    output_types: Tuple[MessageType, ...]
    requires_gpu: bool
    requires_calibration: bool
    deterministic: bool
    simulation_only: bool
    resource_budget: ResourceBudget
    notes: str = ""

    def __post_init__(self) -> None:
        validate_nonempty_str(self.backend_name, "backend_name")
        validate_nonempty_str(self.module_id, "module_id")
        validate_nonempty_str(self.version, "version")
        if not self.supported_modes or not all(isinstance(m, ExecutionMode) for m in self.supported_modes):
            raise ValueError("supported_modes must be non-empty tuple of ExecutionMode")
        if not all(isinstance(t, MessageType) for t in self.input_types):
            raise TypeError("input_types must contain MessageType")
        if not all(isinstance(t, MessageType) for t in self.output_types):
            raise TypeError("output_types must contain MessageType")
        for flag_name, flag_val in (
            ("requires_gpu", self.requires_gpu),
            ("requires_calibration", self.requires_calibration),
            ("deterministic", self.deterministic),
            ("simulation_only", self.simulation_only),
        ):
            if type(flag_val) is not bool:
                raise TypeError(f"{flag_name} must be exact bool")
        if self.simulation_only and set(self.supported_modes) != {ExecutionMode.SIMULATION}:
            raise ValueError("simulation_only=True capability may only support ExecutionMode.SIMULATION")
        if not isinstance(self.resource_budget, ResourceBudget):
            raise TypeError("resource_budget must be ResourceBudget")

    def to_dict(self) -> dict[str, Any]:
        return {
            "backend_name": self.backend_name,
            "module_id": self.module_id,
            "version": self.version,
            "supported_modes": [m.value for m in self.supported_modes],
            "input_types": [t.value for t in self.input_types],
            "output_types": [t.value for t in self.output_types],
            "requires_gpu": self.requires_gpu,
            "requires_calibration": self.requires_calibration,
            "deterministic": self.deterministic,
            "simulation_only": self.simulation_only,
            "resource_budget": self.resource_budget.to_dict(),
            "notes": self.notes,
        }


@dataclass(frozen=True)
class TimeoutPolicy:
    step_timeout_ns: int = 100_000_000  # 100 ms
    shutdown_timeout_ns: int = 2_000_000_000  # 2 s
    fail_closed_on_timeout: bool = True

    def __post_init__(self) -> None:
        s = validate_timestamp_ns(self.step_timeout_ns, "step_timeout_ns", allow_negative=False)
        d = validate_timestamp_ns(self.shutdown_timeout_ns, "shutdown_timeout_ns", allow_negative=False)
        if s <= 0 or d <= 0:
            raise ValueError("step_timeout_ns and shutdown_timeout_ns must be > 0")
        if type(self.fail_closed_on_timeout) is not bool:
            raise TypeError("fail_closed_on_timeout must be exact bool")


class CancellationToken:
    """Thread-safe cooperative cancellation token for runtime steps & replay jobs."""

    def __init__(self) -> None:
        self._event = threading.Event()
        self._lock = threading.Lock()
        self._reason: Optional[str] = None

    def cancel(self, reason: str = "cancelled_by_caller") -> None:
        validate_nonempty_str(reason, "reason")
        with self._lock:
            if self._reason is None:
                self._reason = reason
            self._event.set()

    @property
    def is_cancelled(self) -> bool:
        return self._event.is_set()

    @property
    def reason(self) -> Optional[str]:
        with self._lock:
            return self._reason

    def check_cancelled(self) -> None:
        if self._event.is_set():
            raise OperationCancelledError(f"Operation cancelled: {self.reason}")


@dataclass(frozen=True)
class ModuleConfig:
    """Validated, immutable module configuration."""

    module_id: str
    backend_name: str
    enabled: bool = False
    deterministic: bool = True
    seed: int = 11
    device: str = "cpu"
    execution_mode: ExecutionMode = ExecutionMode.REPLAY
    required_inputs: Tuple[MessageType, ...] = field(default_factory=tuple)
    optional_inputs: Tuple[MessageType, ...] = field(default_factory=tuple)
    max_input_age_ns: int = 250_000_000
    timeout_policy: TimeoutPolicy = field(default_factory=TimeoutPolicy)
    resource_budget: ResourceBudget = field(default_factory=ResourceBudget)
    parameters: Tuple[Tuple[str, Any], ...] = field(default_factory=tuple)
    schema_version: str = SCHEMA_VERSION

    def __post_init__(self) -> None:
        if self.schema_version != SCHEMA_VERSION:
            raise ValueError(f"Unsupported ModuleConfig schema_version={self.schema_version!r}")
        validate_nonempty_str(self.module_id, "module_id")
        validate_nonempty_str(self.backend_name, "backend_name")
        if type(self.enabled) is not bool or type(self.deterministic) is not bool:
            raise TypeError("enabled and deterministic must be exact bool")
        validate_non_bool_int(self.seed, "seed", min_value=0)
        if self.device not in ("cpu", "cuda"):
            raise ValueError(f"Unsupported device={self.device!r}; expected 'cpu' or 'cuda'")
        if self.device == "cuda" and not self.resource_budget.requires_gpu:
            raise ValueError("device='cuda' requires resource_budget.requires_gpu=True")
        if not isinstance(self.execution_mode, ExecutionMode):
            raise TypeError("execution_mode must be ExecutionMode")
        validate_timestamp_ns(self.max_input_age_ns, "max_input_age_ns", allow_negative=False)
        if not isinstance(self.timeout_policy, TimeoutPolicy):
            raise TypeError("timeout_policy must be TimeoutPolicy")
        if not isinstance(self.resource_budget, ResourceBudget):
            raise TypeError("resource_budget must be ResourceBudget")
        # Ensure parameters are strictly finite JSON-serializable key-value pairs
        params_dict = dict(self.parameters)
        json.dumps(params_dict, allow_nan=False)

    def params_dict(self) -> dict[str, Any]:
        return dict(self.parameters)

    @classmethod
    def from_dict(cls, raw: Mapping[str, Any]) -> "ModuleConfig":
        allowed_keys = {
            "schema_version",
            "module_id",
            "backend_name",
            "enabled",
            "deterministic",
            "seed",
            "device",
            "execution_mode",
            "required_inputs",
            "optional_inputs",
            "max_input_age_ns",
            "timeout_policy",
            "resource_budget",
            "parameters",
        }
        unknown = set(raw.keys()) - allowed_keys
        if unknown:
            raise ValueError(f"Unknown ModuleConfig keys rejected: {sorted(unknown)}")
        tp_raw = raw.get("timeout_policy", {})
        rb_raw = raw.get("resource_budget", {})
        params = raw.get("parameters", {})
        if not isinstance(params, Mapping):
            raise TypeError("parameters must be a JSON object/mapping")
        return cls(
            schema_version=raw.get("schema_version", SCHEMA_VERSION),
            module_id=raw["module_id"],
            backend_name=raw["backend_name"],
            enabled=raw.get("enabled", False),
            deterministic=raw.get("deterministic", True),
            seed=raw.get("seed", 11),
            device=raw.get("device", "cpu"),
            execution_mode=ExecutionMode(raw.get("execution_mode", "replay")),
            required_inputs=tuple(MessageType(x) for x in raw.get("required_inputs", ())),
            optional_inputs=tuple(MessageType(x) for x in raw.get("optional_inputs", ())),
            max_input_age_ns=raw.get("max_input_age_ns", 250_000_000),
            timeout_policy=TimeoutPolicy(**tp_raw) if isinstance(tp_raw, Mapping) else tp_raw,
            resource_budget=ResourceBudget(**rb_raw) if isinstance(rb_raw, Mapping) else rb_raw,
            parameters=tuple(sorted(params.items())),
        )


@dataclass(frozen=True)
class InputBatch:
    """Immutable batch of input Envelopes delivered to Module.process()."""

    run_id: str
    epoch: int
    reference_time_ns: int
    envelopes: Tuple[Envelope, ...]
    deadline_mono_ns: Optional[int] = None
    cancellation_token: Optional[CancellationToken] = None
    simulation_context: Optional[SimulationContext] = None

    def __post_init__(self) -> None:
        validate_nonempty_str(self.run_id, "run_id")
        validate_non_bool_int(self.epoch, "epoch", min_value=0, max_value=UINT32_MAX)
        validate_timestamp_ns(self.reference_time_ns, "reference_time_ns")
        if not isinstance(self.envelopes, tuple) or not all(isinstance(e, Envelope) for e in self.envelopes):
            raise TypeError("envelopes must be tuple of Envelope")
        for env in self.envelopes:
            if env.run_id != self.run_id or env.epoch != self.epoch:
                raise ValueError(
                    f"Envelope (run={env.run_id}, epoch={env.epoch}) mismatches batch "
                    f"(run={self.run_id}, epoch={self.epoch})"
                )
        if self.deadline_mono_ns is not None:
            validate_timestamp_ns(self.deadline_mono_ns, "deadline_mono_ns", allow_negative=False)


class StructuredDiagnosticLogger:
    """
    Thread-safe structured JSON diagnostic logger (strictly finite JSON, bounded ring buffer).
    File writes occur outside the ring-buffer lock to minimize contention.
    """

    def __init__(self, *, max_records: int = 1000, jsonl_path: Optional[Path] = None) -> None:
        self._max = validate_non_bool_int(max_records, "max_records", min_value=1)
        self._records: Deque[dict[str, Any]] = deque(maxlen=self._max)
        self._jsonl_path = jsonl_path
        self._lock = threading.Lock()
        self._file_lock = threading.Lock()

    def log(
        self,
        *,
        level: str,
        component: str,
        event: str,
        t_mono_ns: int,
        reason: ReasonCode = ReasonCode.NONE,
        fields: Optional[Mapping[str, Any]] = None,
    ) -> dict[str, Any]:
        validate_nonempty_str(level, "level", max_len=16)
        validate_nonempty_str(component, "component", max_len=64)
        validate_nonempty_str(event, "event", max_len=128)
        ts = validate_timestamp_ns(t_mono_ns, "t_mono_ns", allow_negative=False)
        record: dict[str, Any] = {
            "level": level.upper(),
            "component": component,
            "event": event,
            "t_mono_ns": str(ts),
            "reason": reason.value,
            "fields": dict(fields) if fields is not None else {},
        }
        serialized = json.dumps(record, allow_nan=False, sort_keys=True)
        with self._lock:
            self._records.append(record)
        if self._jsonl_path is not None:
            with self._file_lock:
                self._jsonl_path.parent.mkdir(parents=True, exist_ok=True)
                with self._jsonl_path.open("a", encoding="utf-8") as fh:
                    fh.write(serialized + "\n")
        return record

    def records(self) -> Tuple[dict[str, Any], ...]:
        with self._lock:
            return tuple(self._records)


@dataclass(frozen=True)
class RuntimeContext:
    """Read-only shared runtime services injected during Module.configure()."""

    clock: MonotonicClock
    frame_registry: FrameRegistry
    model_registry: ModelRegistry
    logger: StructuredDiagnosticLogger
    execution_mode: ExecutionMode
    host_gpu_available: bool = False
    host_vram_mb: int = 0


@runtime_checkable
class Backend(Protocol):
    """Pluggable algorithmic backend protocol."""

    @property
    def name(self) -> str: ...

    def capability(self) -> CapabilityDeclaration: ...

    def initialize(self, config: ModuleConfig, context: RuntimeContext) -> None: ...

    def infer(self, batch: InputBatch) -> Sequence[Envelope]: ...

    def shutdown(self) -> None: ...


@runtime_checkable
class Module(Protocol):
    """Canonical F00 Module lifecycle protocol (DATA_CONTRACTS.md & ADR-R002)."""

    module_id: str

    def configure(self, config: ModuleConfig, context: RuntimeContext) -> None: ...

    def start(self) -> None: ...

    def process(self, inputs: InputBatch) -> Sequence[Envelope]: ...

    def reset(self, epoch: int, reason: str) -> None: ...

    def health(self) -> HealthReport: ...

    def close(self) -> None: ...


class LifecycleGuard:
    """Enforces explicit CREATED -> CONFIGURED -> RUNNING -> CLOSED lifecycle transitions."""

    def __init__(self, owner_id: str) -> None:
        self._owner_id = validate_nonempty_str(owner_id, "owner_id")
        self._state = LifecycleState.CREATED

    @property
    def state(self) -> LifecycleState:
        return self._state

    def mark_configured(self) -> None:
        if self._state not in (LifecycleState.CREATED, LifecycleState.CLOSED):
            raise LifecycleError(f"{self._owner_id}: cannot configure from state {self._state.value}")
        self._state = LifecycleState.CONFIGURED

    def mark_running(self) -> None:
        if self._state != LifecycleState.CONFIGURED:
            raise LifecycleError(f"{self._owner_id}: cannot start from state {self._state.value}")
        self._state = LifecycleState.RUNNING

    def assert_running(self) -> None:
        if self._state != LifecycleState.RUNNING:
            raise LifecycleError(f"{self._owner_id}: operation requires RUNNING state, currently {self._state.value}")

    def mark_failed(self) -> None:
        self._state = LifecycleState.FAILED

    def mark_closed(self) -> None:
        self._state = LifecycleState.CLOSED
