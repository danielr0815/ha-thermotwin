"""Frozen, causal temperature model shared by the recorder replay and OBSERVE.

One frame represents a completed hour. Histories are newest first. Heat
features are proxies for input per m², never meter readings or commands.
"""
from __future__ import annotations

from math import cos, pi, sin

BASE = ("intercept", "outside_10k", "air_delta", "inertia_6h", "hall_gap",
        "neighbor_gap", "window_loss", "window_recovery", "day_sin", "day_cos")
FAST = ("recent_own", "recent_cross")
SLOW = ("floor_own", "floor_cross")
HYDRAULIC = ("parallel", "stable_heat")
AIR = ("window_minutes", "cooling", "rebound", "hall_trend", "other_windows")
POWER = ("oven", "load", "pv")
EXTRA = ("co2", "co2_change")
FEATURES = set(BASE + FAST + SLOW + HYDRAULIC + AIR + POWER + EXTRA)
DECAY = tuple(2 ** (-i / 4) for i in range(12))
RECENT = (0.6, 0.3, 0.1)


def heat_inputs(circuits, commands, supply, returns):
    """Integrate joint pump/valve duty. Require a fully settled hour for ΔT.

    commands maps valve to (joint duty, continuously at 100% including
    settling time). Shared valves cannot prove an individual branch flowed.
    """
    heat = {}
    for key, path in circuits.items():
        valve = path["valve"]
        if valve not in commands:
            continue
        duty, steady = commands[valve]
        back = returns.get(key)
        delta = (supply - back if supply is not None and back is not None
                 and 10 <= back < supply <= 60 else 0)
        stable = steady and not path["shared"] and 2 <= delta <= 40
        # A reference scale for unmeasured paths. Nominal flow is conditional
        # on unchanged inlet restriction and pump setting.
        flow = path.get("flow_lph") or 100
        heat[key] = (1.163 * flow * duty * (delta if stable else 12), stable, duty)
    return heat


def frame(zone, heat, *, indoor, outdoor, neighbor, hall, opened, end_open,
          others=None, power=None, ppm=None):
    """Project paths onto the air zone, including pipes crossing other rooms."""
    own = cross = stable = 0.0
    duty = []
    for key, part in zone["paths"].items():
        if key not in heat:
            if part["own"]:
                return None
            continue
        watts, settled, demand = heat[key]
        portion = watts * part["fraction"] / (50 * zone["area_m2"])
        if part["own"]:
            own += portion
            duty.append(demand)
            if settled:
                stable += portion
        else:
            cross += portion
    return dict(indoor=indoor, outdoor=outdoor, neighbor=neighbor, hall=hall,
                opened=opened, end_open=end_open, own=own, cross=cross,
                duty=max(duty), stable=stable, others=others, power=power or {}, ppm=ppm,
                parallel=max(duty) * sum(v[2] for v in heat.values() if v[2] > 0))


def thermal_features(history, anchor):
    """At least three complete hours. Missing optional features are neutral."""
    if len(history) < 3 or any(
        not row or row["indoor"] is None or row["opened"] is None for row in history[:3]
    ):
        return None
    now, prev = history[:2]
    air, outside = now["indoor"], now["outdoor"]
    if outside is None or now["end_open"] is None:
        return None
    gap = (outside - air) / 10
    angle = anchor.hour * pi / 12  # UTC, continuous through clock changes

    def mean(key, weights):
        pairs = [(r[key], w) for r, w in zip(history, weights) if r and r[key] is not None]
        return sum(v * w for v, w in pairs) / sum(w for _, w in pairs)

    older = [r["indoor"] for r in history[1:7] if r and r["indoor"] is not None]
    windows = mean("opened", RECENT)
    recovery = windows if not now["end_open"] else 0
    slope = air - prev["indoor"]
    hall = now["hall"]
    ppm = now["ppm"]
    return {
        "intercept": 1.0, "outside_10k": gap, "air_delta": slope,
        "inertia_6h": sum(older) / len(older) - air,
        "hall_gap": hall - air if hall is not None else 0,
        "neighbor_gap": now["neighbor"] - air if now["neighbor"] is not None else 0,
        "window_loss": gap * now["end_open"], "window_recovery": -gap * recovery,
        "day_sin": sin(angle), "day_cos": cos(angle),
        "recent_own": mean("own", RECENT), "recent_cross": mean("cross", RECENT),
        "floor_own": mean("own", DECAY), "floor_cross": mean("cross", DECAY),
        "parallel": now["parallel"] / 4, "stable_heat": now["stable"],
        "window_minutes": min(1, 4 * windows),
        "cooling": max(0, -slope) * min(1, 4 * recovery),
        "rebound": max(0, slope) * min(1, 4 * recovery),
        "hall_trend": hall - prev["hall"] if None not in (hall, prev["hall"]) else 0,
        "other_windows": min(4, now["others"] or 0),
        "co2": min(3, (ppm - 800) / 500) if ppm is not None else 0,
        "co2_change": min(2, max(-2, (ppm - prev["ppm"]) / 500))
        if None not in (ppm, prev["ppm"]) else 0,
        **{key: min(4, max(-2, (now["power"].get(key) or 0) / 500)) for key in POWER},
    }


def predict(indoor, features, coefficients):
    return indoor + sum(features[k] * value for k, value in coefficients.items())
