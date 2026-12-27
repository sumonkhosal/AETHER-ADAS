"""
AETHER ADAS 2.0 — F00 Lazy Backend Registry & Capability Discovery.

- Registers backend factories by (module_id, backend_name) without importing optional heavy libs at import time.
- Enforces host hardware capability checks (CPU-only hosts cleanly report GPU backends UNAVAILABLE).
- Blocks prohibited physical vehicle/CAN actuation interface names.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional, Tuple

from ..core.safety import assert_interface_allowed
from ..core.types import ExecutionMode, ReasonCode
from .protocol import Backend, CapabilityDeclaration


class BackendUnavailableError(RuntimeError):
    """Raised when a requested backend cannot run on the active host/mode."""

    def __init__(self, message: str, reason: ReasonCode = ReasonCode.UNVERIFIED_BACKEND) -> None:
        super().__init__(message)
        self.reason = reason


@dataclass(frozen=True)
class BackendRegistration:
    capability: CapabilityDeclaration
    factory: Callable[[], Backend]


class BackendRegistry:
    """Central lazy registry for research backends and capability advertising."""

    def __init__(self, *, host_gpu_available: bool = False, host_vram_mb: int = 0) -> None:
        if type(host_gpu_available) is not bool:
            raise TypeError("host_gpu_available must be exact bool")
        self._host_gpu_available = host_gpu_available
        self._host_vram_mb = int(host_vram_mb)
        self._entries: Dict[Tuple[str, str], BackendRegistration] = {}

    def register(self, capability: CapabilityDeclaration, factory: Callable[[], Backend]) -> None:
        if not isinstance(capability, CapabilityDeclaration):
            raise TypeError("capability must be CapabilityDeclaration")
        if not callable(factory):
            raise TypeError("factory must be callable")
        assert_interface_allowed(capability.backend_name)
        assert_interface_allowed(capability.module_id)
        key = (capability.module_id, capability.backend_name)
        if key in self._entries:
            raise ValueError(f"Duplicate backend registration for {key}")
        self._entries[key] = BackendRegistration(capability=capability, factory=factory)

    def get_capability(self, module_id: str, backend_name: str) -> CapabilityDeclaration:
        key = (module_id, backend_name)
        if key not in self._entries:
            raise KeyError(f"Backend {key} is not registered")
        return self._entries[key].capability

    def is_eligible(
        self,
        module_id: str,
        backend_name: str,
        *,
        execution_mode: ExecutionMode = ExecutionMode.REPLAY,
    ) -> Tuple[bool, Optional[ReasonCode], str]:
        key = (module_id, backend_name)
        if key not in self._entries:
            return False, ReasonCode.UNVERIFIED_BACKEND, f"Unregistered backend {key}"
        cap = self._entries[key].capability
        if execution_mode not in cap.supported_modes:
            return (
                False,
                ReasonCode.SIMULATION_ONLY_VIOLATION if cap.simulation_only else ReasonCode.UNVERIFIED_BACKEND,
                f"Backend {backend_name!r} does not support execution_mode={execution_mode.value!r}",
            )
        if cap.requires_gpu and not self._host_gpu_available:
            return (
                False,
                ReasonCode.UNVERIFIED_BACKEND,
                f"Backend {backend_name!r} requires GPU, but host_gpu_available=False",
            )
        if cap.requires_gpu and cap.resource_budget.max_vram_mb > self._host_vram_mb:
            return (
                False,
                ReasonCode.OOM,
                f"Backend {backend_name!r} requires {cap.resource_budget.max_vram_mb} MB VRAM, "
                f"host has {self._host_vram_mb} MB",
            )
        return True, None, "eligible"

    def create(
        self,
        module_id: str,
        backend_name: str,
        *,
        execution_mode: ExecutionMode = ExecutionMode.REPLAY,
    ) -> Backend:
        ok, reason, detail = self.is_eligible(module_id, backend_name, execution_mode=execution_mode)
        if not ok:
            raise BackendUnavailableError(detail, reason or ReasonCode.UNVERIFIED_BACKEND)
        backend = self._entries[(module_id, backend_name)].factory()
        return backend

    def capability_report(self, *, execution_mode: ExecutionMode = ExecutionMode.REPLAY) -> dict[str, Any]:
        entries = []
        for (mod_id, bname) in sorted(self._entries.keys()):
            ok, reason, detail = self.is_eligible(mod_id, bname, execution_mode=execution_mode)
            cap = self._entries[(mod_id, bname)].capability
            entries.append(
                {
                    "module_id": mod_id,
                    "backend_name": bname,
                    "eligible": ok,
                    "reason": reason.value if reason is not None else ReasonCode.NONE.value,
                    "detail": detail,
                    "capability": cap.to_dict(),
                }
            )
        return {
            "host_gpu_available": self._host_gpu_available,
            "host_vram_mb": self._host_vram_mb,
            "execution_mode": execution_mode.value,
            "backends": entries,
        }
