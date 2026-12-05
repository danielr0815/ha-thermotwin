"""Bound the optional ventilation heat increment against the ordinary validated plan."""
from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from math import fsum

from .planner_objective import comfort_score
from .planner_physics import simulate
from .planner_timeline import Timeline
from .planner_types import Budget, DisturbanceStep

_EPSILON = 1e-8


def _window_energy(increments, low, high):
    return fsum(
        value * max(0, min(stop, high) - max(start, low)) / (stop - start)
        for start, stop, value in increments
        if start < high and stop > low
    )


def added_heat(path, reference, low, high):
    """Sum positive interval increments so withheld heat cannot build a credit."""
    edges = sorted({
        low, high, *(edge for trace in (path, reference) for start, stop, _ in trace.increments
                     for edge in (start, stop) if low < edge < high),
    })
    intervals = tuple(zip(edges, edges[1:]))
    return fsum(
        max(0.0, _window_energy(path.increments, start, stop) - _window_energy(reference.increments, start, stop))
        for start, stop in intervals
    )


def _scenario_source(source, scenario):
    anticipation = source.anticipation
    windows = [
        (item["room"], anticipation.opening_at + timedelta(seconds=item["offset_s"]),
         anticipation.opening_at + timedelta(seconds=item["offset_s"] + item["duration_s"]))
        for item in scenario["openings"]
    ]
    edges = sorted({*(step.at for step in source.forecast), *(edge for _, start, stop in windows for edge in (start, stop))})
    readings = []
    observed = source.disturbances
    forecast = {step.at: step.disturbances for step in source.forecast}
    for edge in edges:
        if edge <= source.now:
            continue
        observed = forecast.get(edge, observed)
        predicted = {room: True for room, start, stop in windows if start <= edge < stop}
        readings.append(DisturbanceStep(edge, replace(observed, window_open={**observed.window_open, **predicted})))
    return replace(source, forecast=tuple(readings))


def choose_anticipation(source, timeline, best, options, short_end, budget: Budget):
    anticipation = source.anticipation
    if anticipation is None or anticipation.budget <= 0 or any(source.disturbances.window_open.values()):
        return best, None
    ordinary = best[3]
    unit = "kWh_thermal_model" if anticipation.unit == "kWh" else anticipation.unit
    start, opening = timeline.second(anticipation.starts_at), timeline.second(anticipation.opening_at)
    if ordinary.unit != unit or opening <= timeline.origin or start < timeline.origin or opening >= short_end:
        return best, {"reason": "no_comparable_qualified_window", "added_heat": 0.0}

    def performance(timelines, hydraulic):
        quality = []
        for weight, scenario_timeline in timelines:
            sampled = simulate(
                source.model, source.state, scenario_timeline, hydraulic.spans, short_end, (), budget,
            )
            score, _ = comfort_score(source, scenario_timeline, sampled, short_end, {}, budget)
            quality.append(tuple(weight * part for part in score[1:4]))
        return tuple(fsum(column) for column in zip(*quality, strict=True))

    possible = []
    for option in options:
        budget.check()
        if option is best or option[0][0][:4] != best[0][0][:4]:
            continue
        path = option[3]
        extra = added_heat(path, ordinary, start, opening)
        if not _EPSILON < extra <= anticipation.budget + _EPSILON:
            continue
        if any(added_heat(path, ordinary, *interval) > _EPSILON
               for interval in ((timeline.origin, start), (opening, path.points[-1].at))
               if interval[0] < interval[1]):
            continue
        possible.append((extra, option))
    if not possible or not anticipation.joint_scenarios:
        return best, {"reason": "no_comparable_qualified_candidate", "added_heat": 0.0}
    scenarios = [
        (scenario["weight"], Timeline(_scenario_source(source, scenario), timeline.end, budget))
        for scenario in anticipation.joint_scenarios
    ]
    best_quality = performance(scenarios, best[1])
    selected = 0.0
    for extra, option in sorted(possible, key=lambda item: (item[0], item[1][0])):
        budget.check()
        quality = performance(scenarios, option[1])
        if quality < best_quality:
            best, best_quality, selected = option, quality, extra
    return best, {
        "reason": "paired_ventilation_comfort" if selected else "ordinary_candidate_preferred",
        "added_heat": selected, "budget": anticipation.budget, "unit": anticipation.unit,
        "starts_at": anticipation.starts_at.isoformat(), "opening_at": anticipation.opening_at.isoformat(),
        "no_opening_upper_check": True,
    }
