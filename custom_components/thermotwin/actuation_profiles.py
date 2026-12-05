"""Validated, virtual-only configuration for the local actuation sequence."""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil, isfinite

INTERNAL_PWM = "INTERNAL_PWM"
EXTERNAL_DUTY = "EXTERNAL_DUTY"


def seconds(value: int, field: str, *, minimum: int = 0) -> None:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{field} must be an integer >= {minimum}")


def number(value: float, field: str, lower: float, upper: float | None = None) -> None:
    if type(value) not in (int, float) or not isfinite(value) or value < lower or (
        upper is not None and value > upper
    ):
        raise ValueError(f"{field} is outside its valid range")


def flags(obj: object, fields: tuple[str, ...]) -> None:
    for field in fields:
        if type(getattr(obj, field)) is not bool:
            raise ValueError(f"{field} must be boolean")


@dataclass(frozen=True)
class ActuationProfile:
    mode: str = INTERNAL_PWM
    period_s: int = 1800
    duty: float = 40.0
    pump_start_strategy: str = "adaptive"
    start_fraction: float = 0.5
    minimum_on_s: int = 1
    minimum_off_s: int = 0
    no_flow_operation_allowed: bool = False
    max_no_flow_s: int | None = None
    minimum_flow: float = 0.1
    bypass_flow: float = 0.0
    latency_s: int = 10
    ack_delay_s: int = 0
    electrical_delay_s: int = 0
    internal_endpoints_qualified: bool = False
    external_off_qualified: bool = False
    rest_pwm_excluded: bool = False
    safety_qualified: bool = False
    watchdog_qualified: bool = False
    commissioned: bool = False
    observe: bool = False
    external_period_s: int | None = None
    execution_lease_s: int = 1800
    acceptance_window_s: int = 600
    fallback_max_pulse_s: int | None = None
    watchdog_timeout_s: int | None = None
    legacy_controller_active: bool = False

    def __post_init__(self) -> None:
        if self.mode not in (INTERNAL_PWM, EXTERNAL_DUTY):
            raise ValueError("invalid pump mode")
        if self.pump_start_strategy not in ("immediate", "fractional", "wait", "adaptive"):
            raise ValueError("invalid pump start strategy")
        for field in ("period_s", "latency_s", "execution_lease_s", "acceptance_window_s", "minimum_on_s"):
            seconds(getattr(self, field), field, minimum=1)
        for field in ("minimum_off_s", "ack_delay_s", "electrical_delay_s"):
            seconds(getattr(self, field), field)
        for field in ("max_no_flow_s", "external_period_s", "fallback_max_pulse_s", "watchdog_timeout_s"):
            if getattr(self, field) is not None:
                seconds(getattr(self, field), field, minimum=1)
        number(self.duty, "duty", 0, 100)
        number(self.start_fraction, "start_fraction", 0, 1)
        number(self.minimum_flow, "minimum_flow", 0)
        number(self.bypass_flow, "bypass_flow", 0)
        if self.minimum_on_s + self.minimum_off_s > self.period_s:
            raise ValueError("period_s cannot fit the pump minimum times")
        flags(self, (
            "no_flow_operation_allowed", "internal_endpoints_qualified", "external_off_qualified",
            "rest_pwm_excluded", "safety_qualified", "watchdog_qualified", "commissioned", "observe",
            "legacy_controller_active",
        ))

    @property
    def blocked_reason(self) -> str | None:
        if self.observe:
            return "observe_only"
        if self.legacy_controller_active:
            return "legacy_controller_active"
        if not self.commissioned or not self.safety_qualified:
            return "commissioning_required"
        if max(self.ack_delay_s, self.electrical_delay_s) > self.latency_s:
            return "pump_latency_unqualified"
        if self.mode == EXTERNAL_DUTY:
            return None if self.external_off_qualified else "external_off_unqualified"
        if not self.internal_endpoints_qualified or not self.rest_pwm_excluded:
            return "internal_endpoints_unqualified"
        return None if self.watchdog_qualified and self.watchdog_timeout_s is not None else "watchdog_unqualified"

    @property
    def fraction(self) -> float:
        return {"immediate": 0.0, "wait": 1.0, "adaptive": 0.5}.get(
            self.pump_start_strategy, self.start_fraction
        )


_VALVE_DEFAULTS = {
    "open_delay_s": 60,
    "close_delay_s": 60,
    "open_time_constant_s": 90,
    "close_time_constant_s": 120,
}


@dataclass(frozen=True)
class ValveProfile:
    polarity: str = "NC"
    open_delay_s: int | None = None
    close_delay_s: int | None = None
    open_time_constant_s: int | None = None
    close_time_constant_s: int | None = None
    minimum_dwell_s: int = 0
    useful_opening: float = 0.2
    weight: float = 1.0
    flow_qualified: bool = False
    travel_seconds: int | None = None
    ack_delay_s: int = 0
    electrical_delay_s: int = 0
    uncertainty_factor: float | None = None
    command_qualified: bool = True

    def __post_init__(self) -> None:
        if self.polarity not in ("NO", "NC"):
            raise ValueError("invalid valve polarity")
        for field in ("minimum_dwell_s", "ack_delay_s", "electrical_delay_s"):
            seconds(getattr(self, field), field)
        for field in (*_VALVE_DEFAULTS, "travel_seconds"):
            configured = getattr(self, field)
            if configured is not None:
                seconds(configured, field, minimum=int(field.endswith("constant_s") or field == "travel_seconds"))
        number(self.useful_opening, "useful_opening", 0, 1)
        if self.useful_opening == 1:
            raise ValueError("useful_opening must be below fully open")
        number(self.weight, "weight", 0)
        if self.uncertainty_factor is not None:
            number(self.uncertainty_factor, "uncertainty_factor", 1)
        flags(self, ("flow_qualified", "command_qualified"))

    def model_time(self, field: str) -> int:
        configured = getattr(self, field)
        return _VALVE_DEFAULTS[field] if configured is None else configured

    @property
    def default_times(self) -> list[str]:
        return [field for field in _VALVE_DEFAULTS if getattr(self, field) is None] if self.travel_seconds is None else []

    def time_bounds(self, field: str) -> tuple[float, float]:
        central = self.model_time(field)
        factor = self.uncertainty_factor
        if factor is None:
            factor = 2 if getattr(self, field) is None else 1
        return central / factor, central * factor

    @property
    def upper_readiness_s(self) -> int:
        if self.travel_seconds is not None:
            return self.travel_seconds
        return ceil(self.time_bounds("open_delay_s")[1] + 3 * self.time_bounds("open_time_constant_s")[1])

    @property
    def upper_closing_s(self) -> int:
        if self.travel_seconds is not None:
            return self.travel_seconds
        return ceil(self.time_bounds("close_delay_s")[1] + 3 * self.time_bounds("close_time_constant_s")[1])

    def electrical(self, logical_open: bool) -> int:
        return 100 * (logical_open == (self.polarity == "NC"))

    def logical(self, electrical_state: float) -> bool:
        return electrical_state == self.electrical(True)
