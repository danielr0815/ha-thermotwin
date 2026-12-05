"""Inputs and results for the bounded synthetic heat planner."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from .actuation import Sequencer
from .targets import Target, TargetResolver
from .thermal_model import ThermalDisturbances, ThermalModel, ThermalState

HOUR = 3600
DEFAULT_HORIZON_S = 48 * HOUR
MAX_BUDGET_S = 20.0
SOLVER_VERSION = "deterministic_m3_m4_2"


@dataclass(frozen=True)
class DisturbanceStep:
    """Replace nominal disturbances from a future, timezone-aware instant."""

    at: datetime
    disturbances: ThermalDisturbances


@dataclass(frozen=True)
class RoomPlanningContext:
    target: Target
    anchored_target: Target
    regime: str
    demand: bool
    reference_source: str
    maximum_pulse_s: int
    minimum_c: float
    setback_k: float
    short_reference_required: bool = False


@dataclass(frozen=True)
class PlannerInput:
    model: ThermalModel
    state: ThermalState
    resolver: TargetResolver
    sequence: Sequencer
    now: datetime
    disturbances: ThermalDisturbances
    circuit_groups: Mapping[str, str]
    permitted: Mapping[str, bool]
    active_model_version: str
    forecast: tuple[DisturbanceStep, ...] = ()
    horizon_s: int = DEFAULT_HORIZON_S
    conservative_disturbances: ThermalDisturbances | None = None
    nominal_tolerance_k: float = 0.2
    coast_max_s: int = 7200
    nominal_achieved: Mapping[str, datetime] = field(default_factory=dict)
    anticipation: Any = None
    pump_power_w: float | None = None
    valve_power_w: float | None = None
    room_context: Mapping[str, RoomPlanningContext] = field(default_factory=dict)
    demand_state: ThermalState | None = None
    short_openings: frozenset[str] = frozenset()
    ventilation_protected_groups: frozenset[str] = frozenset()
    ventilation_pulse_caps: Mapping[str, int] = field(default_factory=dict)
    air_uncertainty_k: Mapping[str, float] = field(default_factory=dict)
    floor_uncertainty_k: Mapping[str, float] = field(default_factory=dict)
    mass_uncertainty_k: Mapping[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class PlannerResult:
    reason: str
    model_version: str
    horizon_s: int
    first_plan: dict | None = None
    actuator_steps: tuple[dict, ...] = ()
    predicted_room_temperatures: Mapping[str, list[dict]] = field(default_factory=dict)
    comfort: Mapping[str, dict] = field(default_factory=dict)
    candidates: tuple[dict, ...] = ()
    energy: Mapping[str, Any] = field(default_factory=dict)
    terminal: Mapping[str, Any] = field(default_factory=dict)
    solver: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "reason": self.reason,
            "model_version": self.model_version,
            "horizon_s": self.horizon_s,
            "first_plan": self.first_plan,
            "actuator_steps": list(self.actuator_steps),
            "predicted_room_temperatures": dict(self.predicted_room_temperatures),
            "comfort": dict(self.comfort),
            "candidates": list(self.candidates),
            "energy": dict(self.energy),
            "terminal": dict(self.terminal),
            "solver": dict(self.solver),
        }


class PlanningInterrupted(Exception):
    """Stop evaluation before making any partially evaluated candidate eligible."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


@dataclass(frozen=True)
class Budget:
    deadline: float
    clock: Callable[[], float]
    cancelled: Callable[[], bool]

    def check(self) -> None:
        if self.cancelled():
            raise PlanningInterrupted("cancelled")
        if self.clock() >= self.deadline:
            raise PlanningInterrupted("time_limit")
