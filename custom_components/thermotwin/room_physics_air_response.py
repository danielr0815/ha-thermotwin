"""Standalone passive comparison of given heating and ventilation trajectories.

No fitting, plan selection or actuator access. Powers and capacities refer to
the floor area of the same room as the underlying three-node RC parameters.
"""

from dataclasses import dataclass
from math import ceil, exp, expm1, isfinite
from typing import NamedTuple

from . import room_physics_opt as network


@dataclass(frozen=True)
class AirResponse:
    """Optional fast air/surface capacity split from the existing room core."""

    window_w_m2k: float
    fast_wh_m2k: float = 0.
    coupling_w_m2k: float = 0.
    memory_fraction: float = 0.
    flush_gain: float = 0.
    parallel_gain: float = 0.
    heat_scale: float = 1.
    exterior_scale: float = 1.
    flush_minutes: float = 15.

    def __post_init__(self):
        if (not all(isfinite(x) and x >= 0 for x in vars(self).values())
                or bool(self.fast_wh_m2k) != bool(self.coupling_w_m2k)
                or self.memory_fraction > 1 or self.memory_fraction and not self.fast_wh_m2k
                or not self.heat_scale or not self.exterior_scale or not self.flush_minutes):
            raise ValueError("Invalid thermal response")


@dataclass(frozen=True)
class Interval:
    """One exact joint interval. A peer probability is conditional on this scenario."""

    minutes: float
    power_w_m2: float
    opened: bool
    parallel: float = 0.

    def __post_init__(self):
        if (not 0 < self.minutes <= 24 * 60 or not 0 <= self.power_w_m2 <= 1e7
                or type(self.opened) is not bool or not 0 <= self.parallel <= 1):
            raise ValueError("Invalid contact or heating interval")


class State(NamedTuple):
    air: float
    floor: float
    mass: float
    core: float


def recent_air(history):
    """Causal one-hour low-pass of the held air series from the storage observer."""
    if not history:
        raise ValueError("Missing air history")
    slow = history[0][1]
    for hours, air, _, _ in history:
        if not 0 < hours <= 12 or not 5 <= air <= 35:
            raise ValueError("Invalid air history")
        slow += -expm1(-hours) * (air - slow)
    return slow


def _step(state, power, window, dt, params, boundary, response):
    """Implicit balance, eliminate the floor, building and fast node into the core."""
    air, floor, mass, core = state
    outdoor, hall, neighbor, _, pv, electric = boundary
    cf, cm = params["floor_capacity"], params["mass_capacity"]
    gf, gm = params["floor_exchange"], params["mass_exchange"]
    f, m = cf / (cf + gf * dt), cm / (cm + gm * dt)
    go = params["exterior"] * response.exterior_scale
    gh = params["hall"] if hall is not None else 0.
    gn = params["neighbor"] if neighbor is not None else 0.
    gains = (go * outdoor + gh * (hall or 0.) + gn * (neighbor or 0.)
             + params["background"] + params["solar"] * pv + params["electric"] * electric)
    fast, mix = response.fast_wh_m2k, response.coupling_w_m2k
    capacity = params["room_capacity"] - fast
    rhs = capacity * core + dt * (gf * f * floor + gm * m * mass + gains + (1 - f) * power)
    denom = capacity + dt * (gf * f + gm * m + go + gh + gn)
    if fast:
        old = fast * air + dt * window * outdoor
        total = fast + dt * (window + mix)
        rhs += dt * mix * old / total
        denom += dt * mix * (fast + dt * window) / total
        core = rhs / denom
        air = (old + dt * mix * core) / total
    else:
        core = air = (rhs + dt * window * outdoor) / (denom + dt * window)
    result = State(air, f * floor + (1 - f) * core + dt * power / (cf + gf * dt),
                   m * mass + (1 - m) * core, core)
    if not all(map(isfinite, result)):
        raise ValueError("Nonfinite thermal state")
    return result


def project(initial, frame, params, response, intervals, *, slow_air=None, open_age_minutes=0.):
    """Return one state per supplied interval end, holding the observed boundary.

    The caller supplies recorded commands/contacts or a separate forecast
    scenario on each interval. No automatic extension beyond its last end.
    Split at every command, window and evaluation edge before calling.
    """
    air, floor, mass = initial
    slow = air if slow_air is None else slow_air
    if (not all(map(isfinite, (air, floor, mass, slow, open_age_minutes))) or open_age_minutes < 0
            or not params["room_capacity"] > response.fast_wh_m2k
            or not params["floor_capacity"] > 0 or not params["mass_capacity"] > 0
            or not params["floor_exchange"] > 0 or not params["mass_exchange"] >= 0):
        raise ValueError("Invalid thermal initialization")
    boundary = network._boundary(frame, params["area_m2"])
    state = State(air, floor, mass, air + response.memory_fraction * (slow - air))
    age = open_age_minutes
    result = []
    for span in intervals:
        count = ceil(span.minutes / 5)
        step = span.minutes / count
        for _ in range(count):
            window = 0.
            if span.opened:
                flush = response.flush_gain * exp(-(age + step / 2) / response.flush_minutes)
                window = min(24., response.window_w_m2k * (1 + flush + response.parallel_gain * span.parallel))
                age += step
            else:
                age = 0.
            state = _step(state, response.heat_scale * span.power_w_m2, window, step / 60,
                          params, boundary, response)
        result.append(state)
    return result


def mix_air(without, with_opening, weight):
    """Expected air at paired evaluation times. Mix once after both independent solves."""
    if not 0 <= weight <= 1:
        raise ValueError("Invalid scenario weight")
    return [a.air + weight * (b.air - a.air) for a, b in zip(without, with_opening, strict=True)]
