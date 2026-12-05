"""Local heat demand, independent of the optimizer and actuator transport."""

from dataclasses import asdict, dataclass, field, replace
from math import isfinite

from .fallback_reporting import RegimeHistory
from .fallback_windows import WindowState
from .targets import Target

_HYSTERESIS_START_K = 0.08
_HYSTERESIS_STOP_K = 0.04
_DEMAND_FLOOR_FRACTION = 0.18
_PEAK_FLOOR_FRACTION = 0.36
_TREND_SAMPLE_SECONDS = 60
_TREND_STALE_SECONDS = 300
_TREND_LOOKAHEAD_SECONDS = 300
_MAX_TREND_ALLOWANCE_K = 0.25
DEFAULT_MAX_PULSE_SECONDS = 720


@dataclass(frozen=True)
class ThermalSample:
    air: float | None
    floor: float | None
    observed_at: int | None = None
    valid_for_s: int | None = None

    @property
    def air_usable(self) -> bool:
        return _valid_number(self.air)

    @property
    def floor_usable(self) -> bool:
        return _valid_number(self.floor)

    def at(self, now: int) -> "ThermalSample":
        if self.observed_at is None and self.valid_for_s is None:
            return self
        if (
            type(self.observed_at) is int and type(self.valid_for_s) is int
            and 0 <= self.observed_at <= now <= self.observed_at + self.valid_for_s
        ):
            return self
        return ThermalSample(None, None)


@dataclass(frozen=True)
class FallbackDecision:
    target: Target
    demand: bool
    permitted: bool
    reason_code: str
    regime: str
    comfort_gap: float | None
    estimated_peak_c: float | None
    changed_at: int
    reference_source: str
    max_pulse_s: int


@dataclass
class _Trend:
    """Hold a spaced baseline so rapid or repeated evaluation does not amplify noise."""

    at: int = -1
    air: float | None = None
    allowance_k: float = 0.0

    def observe(self, sample: ThermalSample, now: int) -> float:
        elapsed = now - self.at
        if not sample.air_usable:
            self.at, self.air, self.allowance_k = -1, None, 0.0
        elif self.air is None or elapsed > _TREND_STALE_SECONDS:
            self.at, self.air, self.allowance_k = now, sample.air, 0.0
        elif elapsed >= _TREND_SAMPLE_SECONDS:
            rise = (sample.air - self.air) * _TREND_LOOKAHEAD_SECONDS / elapsed
            self.at, self.air = now, sample.air
            self.allowance_k = min(_MAX_TREND_ALLOWANCE_K, max(0.0, rise))
        return self.allowance_k

    @classmethod
    def restore(cls, state: dict, now: int) -> "_Trend":
        trend = cls(**state)
        if (
            type(trend.at) is not int or not -1 <= trend.at <= now
            or (trend.at == -1) != (trend.air is None)
            or (trend.air is not None and not _valid_number(trend.air))
            or not _valid_number(trend.allowance_k)
            or not 0 <= trend.allowance_k <= _MAX_TREND_ALLOWANCE_K
            or (trend.at < 0 and trend.allowance_k != 0.0)
        ):
            raise ValueError("invalid saved fallback trend")
        return trend


@dataclass
class RoomFallback:
    """Persist room demand hysteresis, trend, reference and window state together."""

    window: WindowState = field(default_factory=WindowState)
    _real_trend: _Trend = field(default_factory=_Trend)
    _shadow_trend: _Trend = field(default_factory=_Trend)
    _baseline: ThermalSample | None = None
    _latch: bool = False
    _held_latch: bool = False
    _held_request: tuple[float, float, float, bool] | None = None
    _last_decision: tuple[bool, bool, str, str] | None = None
    _changed_at: int = -1
    _last_evaluation: int = -1
    _history: RegimeHistory = field(default_factory=RegimeHistory)

    def evaluate(
        self, now: int, target: Target, real: ThermalSample, *,
        shadow: ThermalSample | None = None, reference_required: bool = False, coasting: bool = False,
        minimum_c: float | None = None, maximum_c: float | None = None, setback_k: float = 2.0,
        freeze_reference: bool = True, max_pulse_s: int = DEFAULT_MAX_PULSE_SECONDS,
        nominal_tolerance_k: float = 0.1,
    ) -> FallbackDecision:
        """Return a heat request and a separate upper-limit permission for a shared circuit."""
        if type(now) is not int or now < 0 or now < self._last_evaluation:
            raise ValueError("fallback clock must advance monotonically")
        if not _valid_number(setback_k) or setback_k < 0:
            raise ValueError("invalid ventilation setback")
        if type(max_pulse_s) is not int or max_pulse_s < 1:
            raise ValueError("invalid fallback pulse limit")
        if not _valid_number(nominal_tolerance_k) or nominal_tolerance_k < 0:
            raise ValueError("invalid fallback tolerance")
        self._last_evaluation = now
        real = real.at(now)
        shadow = shadow.at(now) if shadow is not None and not freeze_reference else None
        regime = self.window.mode(now)
        use_reference = (reference_required or self.window.reference_active) and regime != "long"
        if regime == "long":
            nominal = target.nominal - setback_k
            if minimum_c is not None:
                nominal = max(nominal, minimum_c + target.lower_offset)
            target = replace(target, nominal=nominal)

        real_rise = self._real_trend.observe(real, now)
        sample, rise, reference_source = self._select_sample(real, real_rise, shadow, now, regime, use_reference)
        permitted, reason, peak = self._permission(real, real_rise, sample, rise, target, maximum_c)
        request = target.nominal, target.minimum, target.maximum, coasting
        limit = target.maximum if maximum_c is None else min(target.maximum, maximum_c)
        held = reference_source == "held"
        latched = self._held_latch if held else self._latch
        if sample is None or not sample.floor_usable or _peak(sample, rise) >= limit:
            latched = False
        elif not held or self._held_request != request:
            threshold = target.minimum
            if not coasting:
                delta = _HYSTERESIS_STOP_K if latched else -min(_HYSTERESIS_START_K, nominal_tolerance_k)
                threshold = max(threshold, target.nominal + delta)
            latched = sample.air + _stored_heat(sample, _DEMAND_FLOOR_FRACTION) + rise < threshold
        if held or (not use_reference and regime != "long" and real.air_usable and real.floor_usable):
            self._held_request, self._held_latch = request, latched
        self._latch = latched
        if permitted:
            reason = _demand_reason(reference_source, regime, coasting, latched)
        demand = latched and permitted
        transition = demand, permitted, reason, regime
        if self._last_decision != transition:
            self._changed_at = now
            self._last_decision = transition
        comfort_gap = max(0.0, target.minimum - real.air) if real.air_usable else None
        self._history.observe(now, regime, below_minimum=comfort_gap is not None and comfort_gap > 0)
        return FallbackDecision(
            target, demand, permitted, reason, regime, comfort_gap, peak, self._changed_at,
            reference_source, max_pulse_s if permitted else 0,
        )

    def _select_sample(
        self, real: ThermalSample, real_rise: float, shadow: ThermalSample | None, now: int,
        regime: str, use_reference: bool,
    ) -> tuple[ThermalSample | None, float, str]:
        if not use_reference:
            if regime != "long":
                self._shadow_trend = replace(self._real_trend)
                if real.air_usable and real.floor_usable:
                    self._baseline = ThermalSample(real.air, real.floor)
            return real if real.air_usable else None, real_rise, "real"
        if regime != "unknown" and shadow is not None and shadow.air_usable and shadow.floor_usable:
            return shadow, self._shadow_trend.observe(shadow, now), "shadow"
        if self._baseline is not None:
            return self._baseline, 0.0, "held"
        return None, 0.0, "missing"

    @staticmethod
    def _permission(
        real: ThermalSample, real_rise: float, sample: ThermalSample | None, rise: float,
        target: Target, maximum_c: float | None,
    ) -> tuple[bool, str, float | None]:
        if not real.air_usable:
            return False, "room_temperature_unavailable", None
        limit = target.maximum if maximum_c is None else min(target.maximum, maximum_c)
        if real.air >= limit:
            return False, "upper_limit", _peak(real, real_rise) if real.floor_usable else None
        if not real.floor_usable:
            return False, "residual_heat_unavailable", None
        peak = _peak(real, real_rise)
        if peak >= limit:
            return False, "residual_heat_limit", peak
        if sample is None:
            return False, "ventilation_reference_unavailable", peak
        if _peak(sample, rise) >= limit:
            return False, "reference_upper_limit", peak
        return True, "", peak

    def snapshot(self) -> dict:
        return {
            "window": self.window.snapshot(),
            "real_trend": asdict(self._real_trend),
            "shadow_trend": asdict(self._shadow_trend),
            "baseline": None if self._baseline is None else asdict(self._baseline),
            "latch": self._latch,
            "held_latch": self._held_latch,
            "held_request": self._held_request,
            "last_decision": self._last_decision,
            "changed_at": self._changed_at,
            "last_evaluation": self._last_evaluation,
            "ventilation_history": self._history.snapshot(),
        }

    def regime_report(self, now: int) -> dict:
        """Return elapsed observations and the raw edges available at this instant."""
        report = self._history.report(now)
        report["contact_edges"] = [edge for edge in self.window.contact_edges() if edge["at"] <= now]
        return report

    @classmethod
    def restore(cls, state: dict, *, now: int) -> "RoomFallback":
        if type(now) is not int or now < 0:
            raise ValueError("invalid saved fallback clock")
        baseline = None if state["baseline"] is None else ThermalSample(**state["baseline"])
        request = None if state["held_request"] is None else tuple(state["held_request"])
        decision = None if state["last_decision"] is None else tuple(state["last_decision"])
        changed_at, evaluated_at = state["changed_at"], state["last_evaluation"]
        history = RegimeHistory.restore(state.get("ventilation_history"), now)
        if (
            (baseline is not None and (not baseline.air_usable or not baseline.floor_usable
             or baseline.observed_at is not None or baseline.valid_for_s is not None))
            or (request is not None and (
                len(request) != 4 or not all(_valid_number(value) for value in request[:3])
                or type(request[3]) is not bool
            ))
            or (decision is not None and (
                len(decision) != 4 or any(type(value) is not bool for value in decision[:2])
                or any(not isinstance(value, str) or not value for value in decision[2:])
            ))
            or type(changed_at) is not int or type(evaluated_at) is not int
            or not -1 <= changed_at <= evaluated_at <= now
            or type(state["latch"]) is not bool
            or type(state["held_latch"]) is not bool
            or history.through is not None and history.through != evaluated_at
        ):
            raise ValueError("invalid saved room fallback")
        return cls(
            window=WindowState.restore(state["window"], now=now),
            _real_trend=_Trend.restore(state["real_trend"], now),
            _shadow_trend=_Trend.restore(state["shadow_trend"], now),
            _baseline=baseline, _latch=state["latch"], _held_latch=state["held_latch"], _held_request=request,
            _last_decision=decision, _changed_at=changed_at,
            _last_evaluation=evaluated_at, _history=history,
        )

    @classmethod
    def from_legacy_window(cls, state: dict, *, now: int) -> "RoomFallback":
        return cls(window=WindowState.from_legacy(state, now=now))


def _valid_number(value: object) -> bool:
    return type(value) in (float, int) and isfinite(value)


def _stored_heat(sample: ThermalSample, fraction: float) -> float:
    return fraction * max(0.0, sample.floor - sample.air) if _valid_number(sample.floor) else 0.0


def _peak(sample: ThermalSample, rise: float) -> float:
    return sample.air + _stored_heat(sample, _PEAK_FLOOR_FRACTION) + rise


def _demand_reason(source: str, regime: str, coasting: bool, active: bool) -> str:
    if source == "held":
        return "ventilation_reference_held"
    if source == "shadow":
        return "ventilation_reference"
    if regime == "recovery":
        return "recovery_demand" if active else "recovery_residual_heat"
    if regime == "long":
        return "ventilation_setback"
    if coasting:
        return "scheduled_coasting"
    return "fallback_heating" if active else "fallback_satisfied"


def fallback_capabilities(
    *, weather: bool = True, presence: bool = True, air_quality: bool = True,
    pump_power: bool = True, energy_anchor: bool = True, room_volumes: bool = True,
    pipe_length: bool = True, model_quality: bool = False,
) -> dict[str, dict[str, bool | str]]:
    """Describe independent capabilities and the reason for each fallback."""
    return {
        "weather_forecast": {"available": weather, "reason_code": "available" if weather else "weather_missing",
                             "method": "weather_forecast" if weather else "persistence_high_uncertainty"},
        "presence_adaptation": {"available": presence, "reason_code": "available" if presence else "presence_missing"},
        "air_quality": {"available": air_quality, "reason_code": "available" if air_quality else "air_quality_missing"},
        "pump_electrical_energy": {
            "available": pump_power, "reason_code": "available" if pump_power else "pump_power_missing",
            "method": "electrical_energy" if pump_power else "pump_runtime",
        },
        "absolute_energy_kwh": {
            "available": energy_anchor, "reason_code": "available" if energy_anchor else "energy_anchor_missing",
        },
        "quantitative_air_exchange": {
            "available": room_volumes, "reason_code": "available" if room_volumes else "room_volume_missing",
        },
        "empirical_learning": {
            "available": True, "reason_code": "available" if pipe_length else "pipe_length_missing",
        },
        "optimizer_model": {
            "available": model_quality, "reason_code": "available" if model_quality else "model_quality_unverified",
        },
    }
