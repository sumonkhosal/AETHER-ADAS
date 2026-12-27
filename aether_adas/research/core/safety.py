"""
AETHER ADAS 2.0 — F00 Simulation-Only Safety Boundary & Advisory-Only VLM Guard.

Mandatory safety rules:
1. No real-vehicle actuator interfaces, no physical CAN control, no real-world
   autonomous manoeuvre execution.
2. Simulation-only safety supervision (e.g. M12) and scenario execution (M05)
   require an explicit, unforgeable `SimulationContext` issued solely in
   `ExecutionMode.SIMULATION` and fail closed outside simulation.
3. VLM outputs (M15) are strictly read-only and advisory (`control_authority == "NONE"`).
4. DISCLAIMER: This software boundary is an engineering research safeguard only and
   does NOT constitute an independently certified safety mechanism (e.g., ISO 26262
   or ISO 21448 / SOTIF).
"""

from __future__ import annotations

import secrets
from dataclasses import dataclass
from typing import Any, Mapping, Optional, Set, Tuple

from .contracts import Explanation, ResearchSnapshot, SafetySupervisionDecision
from .types import (
    ExecutionMode,
    ReasonCode,
    SafetyActionLabel,
    validate_non_bool_int,
    validate_nonempty_str,
)

SOFTWARE_BOUNDARY_DISCLAIMER: str = (
    "AETHER ADAS 2.0 software safety boundary is a research fail-closed safeguard only. "
    "It does NOT constitute an independently certified safety mechanism (not ISO 26262 / ISO 21448). "
    "No physical vehicle actuation, CAN bus control, or real-world autonomous manoeuvre is permitted."
)

PROHIBITED_ACTUATION_INTERFACES: frozenset[str] = frozenset(
    {
        "can_bus",
        "vehicle_can",
        "socketcan",
        "vehicle_actuator",
        "brake_actuator",
        "steering_actuator",
        "throttle_actuator",
        "drive_by_wire",
        "aeb_engage_hardware",
    }
)

PROHIBITED_VLM_MUTATION_KEYS: frozenset[str] = frozenset(
    {
        "brake",
        "brake_mps2",
        "steering",
        "steer_rad",
        "throttle",
        "actuator_command",
        "can_frame",
        "override_risk",
        "override_ego_state",
        "override_health",
        "set_control",
        "trigger_aeb",
    }
)


class SafetyBoundaryViolationError(RuntimeError):
    """Raised when simulation-only, no-actuation, or advisory-only boundaries are violated."""

    def __init__(self, message: str, reason: ReasonCode = ReasonCode.SIMULATION_ONLY_VIOLATION) -> None:
        super().__init__(message)
        self.reason = reason


# Private module-level token registry prevents external fabrication of SimulationContext
_ACTIVE_SIM_TOKENS: Set[str] = set()


@dataclass(frozen=True)
class SimulationContext:
    """
    Explicit capability context authorizing simulation-only research supervision/control.
    Must be constructed via `SimulationContext.create(...)` with ExecutionMode.SIMULATION.
    """

    run_id: str
    simulator_backend: str
    seed: int
    execution_mode: ExecutionMode
    _capability_token: str
    certified_safety_mechanism: bool = False

    def __post_init__(self) -> None:
        validate_nonempty_str(self.run_id, "run_id")
        validate_nonempty_str(self.simulator_backend, "simulator_backend")
        validate_non_bool_int(self.seed, "seed", min_value=0)
        if self.execution_mode != ExecutionMode.SIMULATION:
            raise SafetyBoundaryViolationError(
                f"SimulationContext forbidden in execution_mode={self.execution_mode.value!r}"
            )
        if self.certified_safety_mechanism is not False:
            raise SafetyBoundaryViolationError(
                "SimulationContext cannot claim certified_safety_mechanism=True"
            )
        if self._capability_token not in _ACTIVE_SIM_TOKENS:
            raise SafetyBoundaryViolationError(
                "Invalid or forged SimulationContext capability token; use SimulationContext.create()"
            )

    @classmethod
    def create(
        cls,
        *,
        run_id: str,
        simulator_backend: str,
        seed: int,
        execution_mode: ExecutionMode = ExecutionMode.SIMULATION,
    ) -> "SimulationContext":
        if not isinstance(execution_mode, ExecutionMode) or execution_mode != ExecutionMode.SIMULATION:
            raise SafetyBoundaryViolationError(
                f"Cannot create SimulationContext for non-simulation mode: {execution_mode!r}"
            )
        token = secrets.token_hex(32)
        _ACTIVE_SIM_TOKENS.add(token)
        try:
            return cls(
                run_id=run_id,
                simulator_backend=simulator_backend,
                seed=seed,
                execution_mode=execution_mode,
                _capability_token=token,
                certified_safety_mechanism=False,
            )
        except Exception:
            _ACTIVE_SIM_TOKENS.discard(token)
            raise

    def revoke(self) -> None:
        """Revoke capability token on simulation shutdown."""
        _ACTIVE_SIM_TOKENS.discard(self._capability_token)

    @property
    def is_active(self) -> bool:
        return self._capability_token in _ACTIVE_SIM_TOKENS


class SimulationOnlyGate:
    """
    Fail-closed gate guarding simulation-only safety supervision and scenario harnesses.
    """

    @staticmethod
    def require_simulation(
        context: Optional[SimulationContext],
        *,
        expected_run_id: Optional[str] = None,
    ) -> SimulationContext:
        if context is None or not isinstance(context, SimulationContext):
            raise SafetyBoundaryViolationError(
                "Simulation-only operation rejected: missing valid SimulationContext"
            )
        if context.execution_mode != ExecutionMode.SIMULATION:
            raise SafetyBoundaryViolationError(
                f"Simulation-only operation rejected in mode={context.execution_mode.value!r}"
            )
        if not context.is_active:
            raise SafetyBoundaryViolationError(
                "Simulation-only operation rejected: SimulationContext token is revoked or invalid"
            )
        if expected_run_id is not None and context.run_id != expected_run_id:
            raise SafetyBoundaryViolationError(
                f"SimulationContext run_id mismatch: {context.run_id!r} != {expected_run_id!r}"
            )
        return context

    @staticmethod
    def fail_closed_decision(reason: ReasonCode = ReasonCode.SIMULATION_ONLY_VIOLATION) -> SafetySupervisionDecision:
        """Produce a fail-closed symbolic decision (never an actuator command)."""
        return SafetySupervisionDecision(
            state_name="UNRESOLVED",
            action_label=SafetyActionLabel.UNRESOLVED_STOP_LABEL,
            reasons=(reason,),
            simulation_only=True,
            no_actuator_commands=True,
            stop_bound_m=None,
            recovery_eligible=False,
        )


def assert_interface_allowed(interface_name: str) -> None:
    """Explicitly reject registration or invocation of physical vehicle/CAN actuation interfaces."""
    normalized = validate_nonempty_str(interface_name, "interface_name").strip().lower()
    if normalized in PROHIBITED_ACTUATION_INTERFACES or any(
        prohibited in normalized for prohibited in ("can_bus", "actuator", "drive_by_wire")
    ):
        raise SafetyBoundaryViolationError(
            f"Physical vehicle / CAN actuation interface {interface_name!r} is strictly prohibited"
        )


class AdvisoryOnlyVlmGuard:
    """
    Enforces strict read-only boundary for vision-language advisory modules (M15):
    - Consumes only redacted, read-only snapshot copies.
    - Rejects any output attempting to inject actuation or state-mutation directives.
    """

    @staticmethod
    def redact_snapshot_for_advisory(snapshot: ResearchSnapshot) -> dict[str, Any]:
        if not isinstance(snapshot, ResearchSnapshot):
            raise TypeError("snapshot must be ResearchSnapshot")
        data = snapshot.to_dict()
        data["advisory_read_only"] = True
        data["control_authority"] = "NONE"
        data["disclaimer"] = SOFTWARE_BOUNDARY_DISCLAIMER
        return data

    @staticmethod
    def validate_advisory_payload(
        explanation: Explanation,
        raw_metadata: Optional[Mapping[str, Any]] = None,
    ) -> Explanation:
        if not isinstance(explanation, Explanation):
            raise TypeError("explanation must be Explanation")
        if explanation.control_authority != "NONE":
            raise SafetyBoundaryViolationError("VLM Explanation must maintain control_authority='NONE'")
        if raw_metadata is not None:
            lowered = {str(k).strip().lower() for k in raw_metadata.keys()}
            forbidden = lowered & PROHIBITED_VLM_MUTATION_KEYS
            if forbidden:
                raise SafetyBoundaryViolationError(
                    f"Advisory VLM output attempted prohibited control/mutation keys: {sorted(forbidden)}"
                )
        return explanation
