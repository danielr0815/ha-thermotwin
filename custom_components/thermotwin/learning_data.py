"""Frozen point-in-time records and assessment profiles for thermal learning."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass, fields, replace
from datetime import datetime
from hashlib import sha256
import json
from math import isfinite
from zoneinfo import ZoneInfo

from .model_observer import ForecastPlanStep, ModelObservation, WeatherInput
from .observe_quality import utc, utc_text
from .thermal_model import ThermalControls, ThermalDisturbances

HORIZONS_H = (1, 3, 6, 24)
SUPPLEMENTARY_HORIZONS_H = (.5, 12)
ROLES = ("training", "selection", "end", "reference", "shadow", "drift")
SOURCE_STATUSES = frozenset({"measured", "synthetic", "disturbed", "missing", "unverified"})
SCHEMA = "thermal-learning/1"


class _FrozenDict(dict):
    # The M4 observation and disturbance serializers accept ordinary dict subclasses.
    def __deepcopy__(self, memo):
        # _freeze recursively converts nested containers before an evidence record is published.
        return self

    def _immutable(self, *_args, **_kwargs):
        raise TypeError("learning evidence is immutable")

    __setitem__ = __delitem__ = __ior__ = clear = pop = popitem = setdefault = update = _immutable


def _freeze(value):
    if isinstance(value, Mapping):
        return _FrozenDict((key, _freeze(item)) for key, item in value.items())
    if isinstance(value, (tuple, list)):
        return tuple(_freeze(item) for item in value)
    return value


def _freeze_record(record):
    return replace(record, **{item.name: _freeze(getattr(record, item.name)) for item in fields(record)})


def _json_value(value):
    if isinstance(value, datetime):
        return utc_text(value)
    if isinstance(value, dict):
        return {key: _json_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_json_value(item) for item in value]
    return value


def evidence_json(value):
    """Stable bytes for content identities and immutable report snapshots."""
    return json.dumps(_json_value(value), sort_keys=True, separators=(",", ":"), allow_nan=False)


def evidence_id(kind, value):
    return sha256(evidence_json([SCHEMA, kind, value]).encode()).hexdigest()


@dataclass(frozen=True)
class LearningProfile:
    critical_zones: tuple[str, ...]
    timezone: str = "UTC"
    sample_step_minutes: int = 60
    issue_step_h: int = 6
    max_measurement_age_s: int = 300
    minimum_calendar_days: int = 14
    minimum_usable_days: int = 7
    minimum_shadow_days: int = 7
    minimum_reference_days: int = 2
    coverage_min: float = .90
    mae_limits_k: tuple[float, ...] = (.5, .8, 1.2, 2.0)
    bias_3h_limit_k: float = .3
    minimum_baseline_gain: float = .10
    maximum_active_degradation: float = .10
    minimum_active_improvement_k: float = .01
    active_equivalence_margin_k: float = .01
    band_coverage_goal: tuple[float, float] = (.80, .98)
    weights: tuple[float, ...] = (1, 1, 1)
    minimum_excited_mae_k: float = .05
    minimum_flow_change: float = .15
    minimum_outdoor_change_k: float = 1.0
    minimum_heating_lift_k: float = 3.0
    minimum_phase_minutes: int = 30
    prior_regularization: float = .005
    version: str = "start-profile-3"

    def __post_init__(self):
        for name in ("critical_zones", "mae_limits_k", "weights", "band_coverage_goal"):
            object.__setattr__(self, name, tuple(getattr(self, name)))
        if (not self.critical_zones or any(not isinstance(zone, str) or not zone for zone in self.critical_zones)
                or len(set(self.critical_zones)) != len(self.critical_zones) or not self.version):
            raise ValueError("the profile requires explicit, distinct critical zones and a version")
        object.__setattr__(self, "critical_zones", tuple(sorted(self.critical_zones)))
        ZoneInfo(self.timezone)
        for value in (self.sample_step_minutes, self.issue_step_h, self.max_measurement_age_s,
                      self.minimum_calendar_days, self.minimum_usable_days, self.minimum_reference_days,
                      self.minimum_shadow_days, self.minimum_phase_minutes):
            if type(value) is not int or value < 1:
                raise ValueError("positive whole measurement intervals and day counts are required")
        if 60 % self.sample_step_minutes or self.minimum_usable_days > self.minimum_calendar_days:
            raise ValueError("the data interval must divide one hour and the usable-day count must fit")
        if len(self.mae_limits_k) != 4 or len(self.weights) != 3 or len(self.band_coverage_goal) != 2:
            raise ValueError("thresholds must cover 1/3/6/24 hours and weights must cover 1/3/6 hours")
        positive = (*self.mae_limits_k, *self.weights, self.bias_3h_limit_k, self.minimum_excited_mae_k,
                    self.minimum_flow_change, self.minimum_outdoor_change_k, self.minimum_heating_lift_k,
                    self.prior_regularization, self.minimum_active_improvement_k, self.active_equivalence_margin_k)
        fractions = (self.coverage_min, self.minimum_baseline_gain, self.maximum_active_degradation,
                     *self.band_coverage_goal)
        if (any(type(value) not in (int, float) or not isfinite(value) or value <= 0 for value in positive)
                or any(type(value) not in (int, float) or not 0 < value <= 1 for value in fractions)
                or self.band_coverage_goal[0] >= self.band_coverage_goal[1]):
            raise ValueError("invalid thermal quality thresholds")

    @property
    def profile_id(self):
        return evidence_id("profile", self.as_dict())

    def as_dict(self):
        return _json_value(asdict(self))


@dataclass(frozen=True)
class LearningSample:
    """One issue-time input/receipt event; target reading timestamps can precede receipt."""

    observation: ModelObservation
    controls: ThermalControls
    disturbances: ThermalDisturbances
    plan: tuple[ForecastPlanStep, ...] = ()
    weather: tuple[WeatherInput, ...] = ()
    source_status: str = "measured"
    plan_issued_at: datetime | str | None = None
    plan_received_at: datetime | str | None = None
    plan_expires_at: datetime | str | None = None

    def __post_init__(self):
        if self.source_status not in SOURCE_STATUSES:
            raise ValueError("unknown learning input source status")
        obs = self.observation
        at = utc(obs.at)
        available = utc(obs.available_at) if obs.available_at is not None else at
        measured = utc(obs.measured_at) if obs.measured_at is not None else available
        through = utc(obs.data_through) if obs.data_through is not None else measured
        if not measured <= available <= at or through > available:
            raise ValueError("learning observations require measured <= available <= issue time")
        times = {}
        for name in ("air_measured_at", "floor_measured_at", "return_measured_at"):
            series = {key: utc(value) for key, value in getattr(obs, name).items()}
            if any(value > available for value in series.values()):
                raise ValueError("learning input measurement time exceeds its availability")
            times[name] = series
        if any(type(value) not in (int, float) or not isfinite(value) or value < -273.15
               for readings in (obs.air_c, obs.floor_c, obs.return_c) for value in readings.values()):
            raise ValueError("thermal learning readings must be finite Celsius temperatures")
        if any(type(value) not in (int, float) or not isfinite(value) or value <= 0
               for sigmas in (obs.air_sigma_k, obs.floor_sigma_k, obs.return_sigma_k) for value in sigmas.values()):
            raise ValueError("thermal learning measurement uncertainty must be positive")
        obs = replace(obs, at=at, available_at=available, measured_at=measured, data_through=through, **times)
        object.__setattr__(self, "observation", _freeze_record(obs))
        object.__setattr__(self, "controls", _freeze_record(self.controls))
        object.__setattr__(self, "disturbances", _freeze_record(self.disturbances))
        for name in ("plan_issued_at", "plan_received_at", "plan_expires_at"):
            value = getattr(self, name)
            if value is not None:
                object.__setattr__(self, name, utc(value))
        if self.plan:
            if (None in (self.plan_issued_at, self.plan_received_at, self.plan_expires_at)
                    or not self.plan_issued_at <= self.plan_received_at < self.plan_expires_at):
                raise ValueError("plan evidence requires issue, receipt and expiry in chronological order")
        steps = tuple(ForecastPlanStep(utc(step.valid_at), _freeze_record(step.controls)) for step in self.plan)
        if len({step.valid_at for step in steps}) != len(steps):
            raise ValueError("the issued plan contains conflicting times")
        object.__setattr__(self, "plan", tuple(sorted(steps, key=lambda step: step.valid_at)))
        object.__setattr__(self, "weather", tuple(
            replace(point, valid_at=utc(point.valid_at), received_at=utc(point.received_at),
                    issued_at=utc(point.issued_at) if point.issued_at is not None else None)
            for point in self.weather
        ))

    @property
    def at(self):
        return self.observation.at

    def known_plan(self):
        if not self.plan or self.plan_received_at > self.at or self.plan_expires_at <= self.at:
            return None, ()
        steps = tuple(step for step in self.plan if self.at <= step.valid_at < self.plan_expires_at)
        return {
            "mode": "issued_schedule", "issued_at": self.plan_issued_at, "received_at": self.plan_received_at,
            "expires_at": self.plan_expires_at,
        }, steps

    def as_dict(self):
        return _json_value({
            "observation": asdict(self.observation), "controls": self.controls.to_dict(),
            "disturbances": self.disturbances.to_dict(),
            "plan": [{"valid_at": step.valid_at, "controls": step.controls.to_dict()} for step in self.plan],
            "weather": [asdict(point) for point in self.weather], "source_status": self.source_status,
            "plan_issued_at": self.plan_issued_at, "plan_received_at": self.plan_received_at,
            "plan_expires_at": self.plan_expires_at,
        })



def decode_sample(row):
    return LearningSample(
        ModelObservation(**row["observation"]), ThermalControls.from_dict(row["controls"]),
        ThermalDisturbances.from_dict(row["disturbances"]),
        tuple(ForecastPlanStep(p["valid_at"], ThermalControls.from_dict(p["controls"])) for p in row["plan"]),
        tuple(WeatherInput(**p) for p in row["weather"]), row["source_status"],
        row["plan_issued_at"], row["plan_received_at"], row["plan_expires_at"],
    )


@dataclass(frozen=True)
class LearningBlock:
    """One inclusive UTC evidence interval with an explicit use and provenance."""

    role: str
    start: datetime | str
    end: datetime | str
    samples: tuple[LearningSample, ...]
    source: str = "local"
    origin: str = "observed"

    def __post_init__(self):
        start, end = utc(self.start), utc(self.end)
        samples = tuple(self.samples)
        if (self.role not in ROLES or not isinstance(self.source, str) or not self.source.strip()
                or self.origin not in ("observed", "synthetic")):
            raise ValueError("learning blocks must declare their role and source")
        if start >= end or any(not start <= row.at <= end for row in samples):
            raise ValueError("learning events must be within the frozen block interval")
        if any(a.at >= b.at for a, b in zip(samples, samples[1:])):
            raise ValueError("learning events must be strictly chronological")
        if self.origin == "observed" and any(row.source_status == "synthetic" for row in samples):
            raise ValueError("synthetic events cannot qualify as observed")
        object.__setattr__(self, "start", start)
        object.__setattr__(self, "end", end)
        object.__setattr__(self, "samples", samples)
        object.__setattr__(self, "_block_id", evidence_id("block", [self.interval(), [row.as_dict() for row in samples]]))

    @property
    def block_id(self):
        return self._block_id

    def interval(self):
        return {"role": self.role, "start": utc_text(self.start), "end": utc_text(self.end),
                "source": self.source, "origin": self.origin}

    def as_dict(self):
        return self.interval() | {"block_id": self.block_id, "samples": len(self.samples)}


@dataclass(frozen=True)
class LearningManifest:
    """Freeze allowed historical blocks before fit; shadow and drift arrive later."""

    profile: LearningProfile
    training: LearningBlock
    selection: LearningBlock
    end: LearningBlock
    reference: LearningBlock

    def __post_init__(self):
        blocks = (self.training, self.selection, self.end, self.reference)
        if tuple(block.role for block in blocks) != ROLES[:4]:
            raise ValueError("manifest must contain training, selection, end and reference roles")
        if not self.training.end < self.selection.start or not self.selection.end < self.end.start:
            raise ValueError("the end test must be held out chronologically")
        by_time = sorted(blocks, key=lambda block: block.start)
        if any(a.end >= b.start for a, b in zip(by_time, by_time[1:])):
            raise ValueError("training, selection, end and reference data must be disjoint")
        if len({(block.source, block.origin) for block in blocks}) != 1:
            raise ValueError("manifest must bind one source and origin")

    @property
    def manifest_id(self):
        return evidence_id("manifest", self.as_dict())

    def as_dict(self):
        return {"profile_id": self.profile.profile_id, "blocks": {
            phase: getattr(self, phase).as_dict() for phase in ROLES[:4]
        }}
