"""Bounded hydraulic and pipe sensor models for virtual thermal calculations."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from functools import lru_cache
from math import exp, fsum, isclose, nextafter

from .thermal_air import finite


@dataclass(frozen=True)
class PipeSensor:
    offset_k: float = 0.0
    response_s: float = 45.0
    ambient_fraction: float = 0.15
    pipe_flow_s: float = 75.0
    pipe_idle_s: float = 600.0
    uncertainty_k: float = 1.0

    def __post_init__(self) -> None:
        finite(self.offset_k, "sensor offset", minimum=-10, maximum=10)
        finite(self.ambient_fraction, "ambient fraction", minimum=0, maximum=1)
        finite(self.uncertainty_k, "sensor uncertainty", minimum=0)
        for seconds in (self.response_s, self.pipe_flow_s, self.pipe_idle_s):
            finite(seconds, "sensor or pipe response time", minimum=1, maximum=86400)


@dataclass(frozen=True)
class HeatingCircuit:
    id: str
    valve_group: str
    floor_shares: tuple[tuple[str, float], ...]
    other_losses_share: float = 0.0
    heat_transfer_w_k: float = 110.0
    route_source: str = "configured"
    route_uncertainty_fraction: float = 0.25
    return_effectiveness: float = 0.45
    sensor: PipeSensor = field(default_factory=PipeSensor)
    room_id: str | None = None

    def __post_init__(self) -> None:
        if not self.id or not self.valve_group or not self.floor_shares:
            raise ValueError("circuit requires an ID, valve group and floor allocation")
        if len(set(floor_id for floor_id, _ in self.floor_shares)) != len(self.floor_shares):
            raise ValueError("duplicate floor in circuit allocation")
        for floor_id, share in self.floor_shares:
            if not floor_id:
                raise ValueError("invalid floor ID in circuit allocation")
            finite(share, "floor heat share", minimum=0, maximum=1)
        finite(self.other_losses_share, "other heat losses share", minimum=0, maximum=1)
        if abs(fsum(share for _, share in self.floor_shares) + self.other_losses_share - 1) > 1e-12:
            raise ValueError("floor shares and losses must sum to one")
        finite(self.heat_transfer_w_k, "circuit heat transfer", minimum=0)
        finite(self.route_uncertainty_fraction, "route uncertainty", minimum=0, maximum=1)
        finite(self.return_effectiveness, "return effectiveness", minimum=0, maximum=1)


@dataclass(frozen=True)
class ThermalControls:
    pump_on: bool = False
    effective_flow: Mapping[str, float] = field(default_factory=dict)
    source: str = "m3_effective_flow_estimate"
    uncertainty_fraction: float = 0.0
    flow_boundary: str = "modeled_secondary"

    def __post_init__(self) -> None:
        if type(self.pump_on) is not bool:
            raise ValueError("pump status must be boolean")
        if self.flow_boundary not in {"modeled_secondary", "measured_secondary"}:
            raise ValueError("circuit flow requires a secondary measurement or model")
        for flow in self.effective_flow.values():
            finite(flow, "normalized M3 flow", minimum=0, maximum=1)
        if self.flow_boundary == "measured_secondary" and not self.pump_on and any(self.effective_flow.values()):
            raise ValueError("measured secondary flow contradicts pump state")
        finite(self.uncertainty_fraction, "flow uncertainty", minimum=0, maximum=1)

    def to_dict(self) -> dict:
        data = {"pump_on": self.pump_on, "effective_flow": dict(self.effective_flow),
                "source": self.source, "uncertainty_fraction": self.uncertainty_fraction}
        if self.flow_boundary != "modeled_secondary":
            data["flow_boundary"] = self.flow_boundary
        return data

    @classmethod
    def from_dict(cls, data: Mapping) -> ThermalControls:
        return cls(**data)


@dataclass(frozen=True)
class NaturalCirculation:
    """Separately observed secondary circuit flow while the pump is stopped."""

    effective_flow: Mapping[str, float]
    evidence_reference: str
    uncertainty_fraction: float

    def __post_init__(self) -> None:
        if not isinstance(self.evidence_reference, str) or not self.evidence_reference.strip():
            raise ValueError("natural circulation requires a separate secondary flow observation")
        if not self.effective_flow:
            raise ValueError("natural circulation requires observed circuit shares")
        for flow in self.effective_flow.values():
            finite(flow, "observed natural circulation flow", minimum=0, maximum=1)
        finite(self.uncertainty_fraction, "natural circulation uncertainty", minimum=0, maximum=1)


def allocate_flows(
    circuits: tuple[HeatingCircuit, ...], controls: ThermalControls, pump_capacity: float,
) -> dict[str, float]:
    """Accept effective M3 circuit shares and cap their sum at the common pump capacity."""
    raw = {circuit.id: controls.effective_flow.get(circuit.id, 0) for circuit in circuits}
    if controls.flow_boundary == "measured_secondary":
        if controls.effective_flow.keys() - raw.keys():
            raise ValueError("measured secondary flow references an unknown circuit")
        if fsum(raw.values()) > (pump_capacity if controls.pump_on else 0):
            raise ValueError("measured secondary flow contradicts pump state or capacity")
    if not controls.pump_on:
        return dict.fromkeys(raw, 0.0)
    # M3 normally allocated these shares. Only constrain an overcommitted manifold.
    total = fsum(raw.values())
    factor = nextafter(pump_capacity / total, 0) if total > pump_capacity else 1.0
    return {circuit_id: share * factor for circuit_id, share in raw.items()}


def route_temperature(circuit: HeatingCircuit, floors: Mapping[str, float]) -> float:
    if len(circuit.floor_shares) == 1:
        floor, share = circuit.floor_shares[0]
        if share == 1.0:
            # Adding positive zero also retains fsum's canonical zero for -0.0.
            return 0.0 + floors[floor]
    return fsum(floors[floor] * share for floor, share in circuit.floor_shares) / fsum(
        share for _, share in circuit.floor_shares
    )


@lru_cache(maxsize=256)
def _pipe_coefficients(pipe_s: float, response_s: float, seconds: float) -> tuple[float, float, float]:
    pipe_decay, sensor_decay = exp(-seconds / pipe_s), exp(-seconds / response_s)
    if isclose(pipe_s, response_s, rel_tol=1e-8):
        transient_weight = seconds / response_s * sensor_decay
    else:
        transient_weight = pipe_s / (pipe_s - response_s) * (pipe_decay - sensor_decay)
    return pipe_decay, sensor_decay, transient_weight


def pipe_step(
    sensor: PipeSensor,
    pipe_c: float,
    reading_c: float,
    target_c: float,
    ambient_c: float,
    active: bool,
    seconds: float,
) -> tuple[float, float]:
    """Exact response of a pipe and a first-order clamp sensor under constant inputs."""
    pipe_s = sensor.pipe_flow_s if active else sensor.pipe_idle_s
    pipe_decay, sensor_decay, transient_weight = _pipe_coefficients(pipe_s, sensor.response_s, seconds)
    difference = pipe_c - target_c
    pipe_next = target_c + difference * pipe_decay
    settled_reading = (1 - sensor.ambient_fraction) * target_c + sensor.ambient_fraction * ambient_c + sensor.offset_k
    reading_next = (
        settled_reading
        + (reading_c - settled_reading) * sensor_decay
        + (1 - sensor.ambient_fraction) * difference * transient_weight
    )
    return pipe_next, reading_next


def fit_sensor_offset(
    sensor: PipeSensor, reference: tuple[tuple[float, float, float], ...], *,
    lower_k: float, upper_k: float, minimum_samples: int = 3,
) -> PipeSensor:
    """Fit only clamp offset using aligned settled pipe, ambient and observed temperatures."""
    for bound in (lower_k, upper_k):
        finite(bound, "sensor offset bound", minimum=-10, maximum=10)
    if lower_k > upper_k or type(minimum_samples) is not int or minimum_samples < 3:
        raise ValueError("invalid bounded sensor reference experiment")
    if len(reference) < minimum_samples:
        raise ValueError("insufficient settled reference observations")
    differences = []
    for pipe_c, ambient_c, observed_c in reference:
        for value in (pipe_c, ambient_c, observed_c):
            finite(value, "sensor reference temperature")
        differences.append(observed_c - (1 - sensor.ambient_fraction) * pipe_c - sensor.ambient_fraction * ambient_c)
    mean = fsum(differences) / len(differences)
    return replace(sensor, offset_k=min(upper_k, max(lower_k, mean)))
