"""Common assessment windows, causal initialization and open-loop thermal forecasts."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import timedelta
from math import exp, isfinite
from zoneinfo import ZoneInfo

from .learning_data import HORIZONS_H, SUPPLEMENTARY_HORIZONS_H, LearningSample
from .model_observer import ThermalObserver
from .thermal_model import ThermalControls

_HOUR = timedelta(hours=1)
_USABLE = {"measured", "synthetic", "disturbed"}


def check_cancelled(cancel):
    if cancel is not None and cancel.is_set():
        raise ValueError("learning_job_cancelled")


def critical_rooms(model, profile):
    """Enforce each constituent room when a critical zone names multiple rooms."""
    zones = {
        label: tuple(sorted(room.id for room in model.rooms if label in (room.id, room.zone_id)))
        for label in profile.critical_zones
    }
    if any(not members for members in zones.values()):
        raise ValueError("the learning profile references an unknown critical zone")
    return zones, tuple(sorted({room for members in zones.values() for room in members}))


def _grid(start, end, step):
    for offset in range((end - start) // step + 1):
        yield start + offset * step


def _known_heat(row, room, circuits, minimum_lift):
    return sum(row.controls.effective_flow.get(circuit, 0) for circuit in circuits[room]) if (
        row.controls.pump_on and row.disturbances.supply_c is not None
        and room in row.observation.air_c
        and row.disturbances.supply_c - row.observation.air_c[room] >= minimum_lift
    ) else 0


def _interval_phases(covered, room, circuits, origin_air, profile):
    """Measure sustained thermal input and cooling within the forecast, excluding its right edge."""
    heat_s = cool_s = 0.0
    outside_exposures = defaultdict(float)
    for row, until in covered:
        seconds = (until - row.at).total_seconds()
        outside = row.disturbances.outdoor_c
        flow = _known_heat(row, room, circuits, profile.minimum_heating_lift_k)
        if flow >= profile.minimum_flow_change:
            heat_s += seconds
        elif flow <= 1e-8 and outside < origin_air - profile.minimum_heating_lift_k:
            cool_s += seconds
        outside_exposures[outside] += seconds
    minimum_s = 60 * profile.minimum_phase_minutes
    sustained_outside = [outdoor for outdoor, elapsed in outside_exposures.items() if elapsed >= minimum_s]
    outdoor_excitation = (bool(sustained_outside)
                          and max(sustained_outside) - min(sustained_outside) >= profile.minimum_outdoor_change_k)
    return heat_s >= minimum_s, cool_s >= minimum_s, outdoor_excitation


def _coverage_inputs(row):
    return (row is not None and row.source_status in _USABLE and row.disturbances.outdoor_c is not None
            and (not row.controls.pump_on or not any(row.controls.effective_flow.values())
                 or row.disturbances.supply_c is not None))


@dataclass(frozen=True)
class Target:
    room: str
    horizon_h: int | float
    actual_c: float
    sigma_k: float
    stratum: str
    regime: str
    coverage: float
    excited: bool
    heating: bool
    cooling: bool


@dataclass(frozen=True)
class Window:
    row: LearningSample
    segments: tuple
    initial_air_c: dict
    targets: tuple[Target, ...]

    @property
    def at(self):
        return self.row.at


def _actuals(block, rooms):
    actuals = defaultdict(dict)
    for row in block.samples:
        if row.source_status not in _USABLE:
            continue
        obs = row.observation
        for room in rooms:
            if room in obs.air_c:
                at = obs.air_measured_at.get(room, obs.measured_at)
                if at < block.start:
                    continue
                actual = obs.air_c[room], obs.air_sigma_k.get(room, .35), obs.available_at
                previous = actuals[room].get(at, actual)
                if previous is None or actual[:2] != previous[:2]:
                    actuals[room][at] = None  # conflicting revisions cannot establish a test target
                else:
                    actuals[room][at] = min(actual, previous, key=lambda evidence: evidence[2])
    return actuals


def _input_segments(row, weather_observer, max_horizon):
    """Resolve the same plan receipt, expiry, weather availability and fallback for both models."""
    issued, end = row.at, row.at + _HOUR * max_horizon
    plan, steps = row.known_plan()
    controls = {step.valid_at: step.controls for step in steps}
    if plan:
        controls[plan["expires_at"]] = ThermalControls(source="forecast_plan_expired")
    weather = weather_observer._eligible_weather(row.weather, issued)
    temperatures = {at: point["outdoor_c"] for at, point in weather}
    for at, _ in weather:
        temperatures.setdefault(at + _HOUR, row.disturbances.outdoor_c)
    marks = {issued, end, *(issued + _HOUR * value for value in (*HORIZONS_H, *SUPPLEMENTARY_HORIZONS_H)
                            if value <= max_horizon)}
    edges = sorted(marks | {time for time in controls.keys() | temperatures.keys() if issued <= time <= end})
    control, outdoor = row.controls, row.disturbances.outdoor_c
    segments = []
    for left, right in zip(edges, edges[1:]):
        control = controls.get(left, control)
        outdoor = temperatures.get(left, outdoor)
        inputs = replace(row.disturbances, outdoor_c=outdoor)
        hours = (right - issued).total_seconds() / 3600 if right in marks else None
        segments.append(((right - left).total_seconds(), control, inputs, hours))
    return tuple(segments)


def _observed_window(samples, times, start, end, data_step):
    first = bisect_left(times, start)
    last = bisect_left(times, end, first)
    events = samples[first:last]
    covered = tuple((event, min(event.at + data_step, right))
                    for event, right in zip(events, (*times[first + 1:last], end), strict=True)
                    if _coverage_inputs(event))
    if last < len(times) and times[last] == end:
        events = (*events, samples[last])
    return events, covered


def _joint_coverage(observed, grid, actuals):
    """Count time only where valid actuator evidence and the room sample coincide."""
    covered_s = 0.0
    for event, until in observed:
        instant = event.at
        while instant < until:
            left = bisect_right(grid, instant) - 1
            right = min(grid[left + 1], until)
            if left == 0 or actuals.get(grid[left]) is not None:
                covered_s += (right - instant).total_seconds()
            instant = right
    return covered_s / (grid[-1] - grid[0]).total_seconds()


def assessment_windows(model, profile, block, horizons=HORIZONS_H, *, cancel=None):
    """Gather candidate-independent masks and process receipt-time rows in stable order."""
    _, rooms = critical_rooms(model, profile)
    rows = {row.at: row for row in block.samples}
    times = tuple(rows)
    actuals = _actuals(block, rooms)
    circuits = {room: tuple(circuit for circuit, mapped_room in model.circuit_rooms.items()
                            if mapped_room == room) for room in rooms}
    issue_step = timedelta(hours=profile.issue_step_h)
    data_step = timedelta(minutes=profile.sample_step_minutes)
    latest_issue = block.end - max(horizons) * _HOUR
    weather = ThermalObserver(model, source=block.source, origin=block.origin)
    windows = []
    exclusions = Counter()
    cohorts = Counter()
    zone = ZoneInfo(profile.timezone)
    for at in _grid(block.start, latest_issue, issue_step):
        check_cancelled(cancel)
        day = at.astimezone(zone).date().isoformat()
        cohorts[day] += 1
        row = rows.get(at)
        if not _coverage_inputs(row):
            exclusions["origin_input_missing"] += len(rooms) * len(horizons)
            continue
        observed = {horizon: _observed_window(block.samples, times, at, at + _HOUR * horizon, data_step)
                    for horizon in horizons}
        initial = {}
        targets = []
        for room in rooms:
            # Issuance uses the sealed receipt row. A later conflicting revision can
            # invalidate an outcome, but cannot remove a previously known origin.
            observation = row.observation
            if (room not in observation.air_c or observation.available_at > at
                    or observation.air_measured_at.get(room, observation.measured_at) != at):
                exclusions["origin_temperature_missing"] += len(horizons)
                continue
            initial[room] = observation.air_c[room]
            for horizon in horizons:
                end = at + _HOUR * horizon
                grid = tuple(_grid(at, end, data_step))
                if grid[-1] != end:
                    grid = (*grid, end)
                target = actuals[room].get(end)
                if target is None:
                    exclusions["target_temperature_missing"] += 1
                    continue
                evaluated, covered = observed[horizon]
                coverage = _joint_coverage(covered, grid, actuals[room])
                if coverage < profile.coverage_min:
                    exclusions["insufficient_window_coverage"] += 1
                    continue
                ventilated = any(any(sample.disturbances.window_open.values()) for sample in evaluated)
                disturbed = any(sample.observation.has_unknown_disturbance or sample.source_status == "disturbed"
                                for sample in evaluated)
                stratum = "ventilation" if ventilated else "unknown_disturbance" if disturbed else "regular"
                room_floor = observation.floor_c.get(room)
                floor_time = observation.floor_measured_at.get(room, observation.measured_at)
                floor_fresh = (at - floor_time).total_seconds() <= profile.max_measurement_age_s
                current_heat = _known_heat(row, room, circuits, profile.minimum_heating_lift_k)
                if current_heat >= profile.minimum_flow_change:
                    regime = "heating"
                elif room_floor is not None and floor_fresh:
                    regime = "afterheat" if room_floor > initial[room] + .35 else "cooling"
                else:
                    regime = "unknown"
                heating, cooling, outdoor_excitation = _interval_phases(covered, room, circuits, initial[room], profile)
                excited = stratum == "regular" and (heating or outdoor_excitation)
                targets.append(Target(room, horizon, target[0], target[1], stratum, regime, coverage, excited, heating, cooling))
        if targets:
            windows.append(Window(row, _input_segments(row, weather, max(horizons)), initial, tuple(targets)))
    return tuple(windows), dict(sorted(exclusions.items())), dict(sorted(cohorts.items()))


def causal_states(model, profile, block, windows, *, cancel=None):
    observer = ThermalObserver(model, source=block.source, origin=block.origin,
                               max_measurement_age_s=profile.max_measurement_age_s)
    starts = {window.at for window in windows}
    states = {}
    controls = disturbances = None
    last_issue = max(starts, default=block.start)
    for row in block.samples:
        check_cancelled(cancel)
        if row.at > last_issue:
            break
        obs = row.observation
        if row.source_status not in _USABLE:
            obs = replace(obs, air_c={}, floor_c={}, return_c={}, has_unknown_disturbance=True)
        if _coverage_inputs(row):
            controls, disturbances = row.controls, row.disturbances
        estimate = observer.update(obs, controls, disturbances)
        if row.at in starts:
            states[row.at] = estimate.state
    return states


def thermal_predictions(model, state, window, max_horizon=24, *, cancel=None):
    """Advance a single intact state through the future inputs with zero target corrections."""
    predictions = {}
    if state is None:
        return predictions
    for seconds, controls, disturbances, hours in window.segments:
        check_cancelled(cancel)
        state = model.advance(state, seconds, controls, disturbances).state
        if hours is not None:
            predictions[hours] = state.air_c
            if hours == max_horizon:
                break
    return predictions


def inertial_predictions(model, baseline, window):
    """Temperature relaxes toward a thermal steady state with a fitted heating gain."""
    circuits = model.circuit_rooms
    current = dict(window.initial_air_c)
    results = {}
    for seconds, controls, disturbances, hours in window.segments:
        decay = exp(-seconds / (baseline["tau_h"] * 3600))
        for room, temperature in current.items():
            outside = disturbances.outdoor_c
            if outside is None:
                outside = temperature
            supply = disturbances.supply_c
            flow = sum(fraction for circuit, fraction in controls.effective_flow.items()
                       if circuits.get(circuit) == room) if controls.pump_on else 0
            lift = max(0, supply - window.initial_air_c[room]) if supply is not None else 0
            equilibrium = outside + baseline["gain"] * flow * lift
            current[room] = equilibrium + (temperature - equilibrium) * decay
        if hours is not None:
            results[hours] = dict(current)
    return results


def comparable_predictions(candidate, active, baseline, profile, block, windows, *, cancel=None):
    """One common scored intersection for four models and all requested horizons."""
    candidate_states = causal_states(candidate, profile, block, windows, cancel=cancel)
    active_states = candidate_states if candidate.version == active.version else causal_states(active, profile, block, windows, cancel=cancel)
    errors = []
    technical = []
    for window in windows:
        check_cancelled(cancel)
        try:
            candidate_values = thermal_predictions(candidate, candidate_states[window.at], window, cancel=cancel)
            active_values = (candidate_values if active_states is candidate_states
                             else thermal_predictions(active, active_states[window.at], window, cancel=cancel))
        except (ArithmeticError, ValueError, RuntimeError) as error:
            check_cancelled(cancel)
            technical.append({"issued_at": window.at, "code": type(error).__name__})
            continue
        inertial = inertial_predictions(active, baseline, window)
        for target in window.targets:
            room, horizon = target.room, target.horizon_h
            if horizon not in candidate_values or horizon not in active_values:
                technical.append({"issued_at": window.at, "room": room, "horizon_h": horizon, "code": "missing_state"})
                continue
            predictions = {
                "candidate": candidate_values[horizon][room], "active": active_values[horizon][room],
                "persistence": window.initial_air_c[room], "inertial": inertial[horizon][room],
            }
            if any(not isfinite(value) or not -20 <= value <= 65 for value in predictions.values()):
                technical.append({"issued_at": window.at, "room": room, "horizon_h": horizon,
                                  "code": "temperature_outside_assessment_range"})
                continue
            errors.append((window.at, target, {key: value - target.actual_c for key, value in predictions.items()}))
    return errors, technical
