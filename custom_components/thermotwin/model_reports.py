"""Read-only model calculations against a frozen simulator or the local observation store."""
from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import hypot, sqrt

from .model_archive import ModelForecastArchive
from .model_observer import ThermalObserver
from .model_observer_replay import replay_observer
from .model_projection import project_heat
from .observe_store import instant
from .thermal_model import ThermalControls

_TIMELINE_STEP = timedelta(minutes=5)
_WARM_FLOOR_K = .35


@dataclass(frozen=True)
class _TimelineSample:
    at: datetime
    air_c: dict
    floor_c: dict
    air_half_band_k: dict
    floor_half_band_k: dict


def _forecast_inputs(sim):
    controls, plan, steps = project_heat(sim)
    plan["supply_revision"] = sim._model_lab.supply_revision
    _, disturbances = sim._model_lab.inputs(sim)
    return controls, plan, steps, disturbances


def _target_sections(sim, room, end):
    left = sim._now
    while left < end:
        # Resolve the scheduled M1 target independently of an unscheduled window setback.
        target = sim._anchored_target(room, left)
        right = min(end, target.ends_at or end)
        if right <= left:
            raise ValueError("comfort target interval did not advance")
        yield left, right, target
        left = right


def _free_trace(sim, rows, boundaries, projection):
    lab = sim._model_lab
    estimate = lab.observer.estimate
    current = sim._now
    state = estimate.state
    controls, plan, steps, disturbances = projection
    if estimate.at < current:
        # The forecast origin may lie between sixty-second observation updates.
        previous_controls, previous_disturbances = lab.observer._controls, lab.observer._disturbances
        state = lab.model.advance(state, (current - estimate.at).total_seconds(), previous_controls, previous_disturbances).state
    deltas = {instant(step.valid_at): step.controls for step in steps}
    if plan.get("expires_at"):
        deltas[instant(plan["expires_at"])] = ThermalControls(source="forecast_plan_expired")
    issued_samples = sorted((instant(row["target_at"]), row) for row in rows)
    horizon_times = [at for at, _ in issued_samples]
    end = horizon_times[-1]
    grid = {sim._now, end, *boundaries, *horizon_times, *deltas}
    step = current
    while step < end:
        grid.add(step)
        step += _TIMELINE_STEP
    samples, heat_intervals = [], defaultdict(list)
    floors = {floor.id: floor.room_id for floor in lab.model.floors}
    for at in sorted(point for point in grid if current <= point <= end):
        if at > current:
            evolved = lab.model.advance(state, (at - current).total_seconds(), controls, disturbances)
            heated_rooms = {floors[floor] for floor, effect in evolved.diagnostics.floor_heating_effect_k.items()
                            if floor in floors and effect > 0}
            for room in heated_rooms:
                heat_intervals[room].append((current, at))
            state = evolved.state
        controls = deltas.get(at, controls)
        current = at
        next_index = bisect_left(horizon_times, at)
        next_at, next_row = issued_samples[next_index]
        envelope = (next_row,) if next_at == at or next_index == 0 else (issued_samples[next_index - 1][1], next_row)
        # Use the enclosing issued bands as an uncertainty floor between archived horizons.
        # This does not interpolate later observations or narrow the published prediction band.
        process = next_row["uncertainty_components"].get("process_model_k_per_sqrt_hour", 0.0)
        hours = (at - sim._now).total_seconds() / 3600
        air_width, floor_width = {}, {}
        for room in state.air_c:
            estimate_width = 1.645 * estimate.air_uncertainty_k[room]
            if at == sim._now:
                air_width[room] = estimate_width
            else:
                air_width[room] = max(estimate_width, *(max(row["upper_c"][room] - row["air_c"][room],
                                                           row["air_c"][room] - row["lower_c"][room]) for row in envelope))
            if room in state.floor_c:
                floor_width[room] = 1.645 * hypot(estimate.floor_uncertainty_k[room], hypot(.35, process) * sqrt(hours))
        samples.append(_TimelineSample(at, dict(state.air_c), dict(state.floor_c), air_width, floor_width))
    return samples, heat_intervals


def _time_band(sim, status, reason, earliest=None, latest=None, **extra):
    return {"status": status, "reason": reason, "from": sim._local(earliest), "to": sim._local(latest), **extra}


def _arrival(sim, samples, room, threshold):
    earliest = latest = None
    previous = samples[0].at if samples else None
    for sample in samples:
        air, width = sample.air_c[room], sample.air_half_band_k[room]
        if earliest is None and air + width >= threshold:
            earliest = previous
        if latest is None and air - width >= threshold:
            latest = sample.at
            break
        previous = sample.at
    reason = "temperature_band_crossing" if latest else "lower_band_below_target" if earliest else "target_not_reached_in_section"
    return _time_band(sim, "bounded" if latest else "open", reason, earliest, latest)


def _coasting(sim, samples, room, target, heat):
    seconds = sim._configuration.coast_max_s
    lower_at = target.next_lower_at
    if lower_at is None or not seconds:
        return _time_band(sim, "not_applicable", "no_scheduled_lower_target")
    cutoff = lower_at - timedelta(seconds=seconds)
    if not samples or samples[-1].at < lower_at:
        return _time_band(sim, "open", "lower_target_outside_forecast", ends_at=sim._local(lower_at))
    # Any committed heating before the lower target ends a prospective coast interval.
    cutoff = max([cutoff, *(min(end, lower_at) for start, end in heat if start < lower_at)])
    if cutoff >= lower_at:
        return _time_band(sim, "open", "committed_heat_until_transition", ends_at=sim._local(lower_at))
    threshold = sim._holding_minimum(target)
    possible = certain = None
    possible_stays = certain_stays = True
    for sample in reversed([point for point in samples if cutoff <= point.at <= lower_at]):
        air, width = sample.air_c[room], sample.air_half_band_k[room]
        possible_stays = possible_stays and air + width >= threshold
        certain_stays = certain_stays and air - width >= threshold
        if possible_stays:
            possible = sample.at
        if certain_stays:
            certain = sample.at
    if possible == lower_at:
        possible = None
    if certain == lower_at:
        certain = None
    reason = "coast_band_sustains_target" if certain else "coast_not_confirmed_by_lower_band" if possible else "coast_target_not_sustained"
    return _time_band(sim, "bounded" if certain else "open", reason, possible, certain, ends_at=sim._local(lower_at))


def _afterheat(sim, samples, room, heat):
    if room not in samples[0].floor_c:
        unavailable = _time_band(sim, "not_applicable", "floor_state_unavailable")
        return {"peak": unavailable, "end": unavailable}
    start = heat[-1][1] if heat else samples[0].at
    passive = [sample for sample in samples if sample.at >= start]
    stored = any(sample.floor_c[room] - sample.air_c[room] > _WARM_FLOOR_K for sample in passive)
    if len(passive) < 2 or not stored:
        reason = "heating_end_not_in_forecast" if len(passive) < 2 else "no_projected_afterheat"
        unavailable = _time_band(sim, "open" if len(passive) < 2 else "not_applicable", reason,
                                 starts_at=sim._local(start))
        return {"peak": unavailable, "end": unavailable}
    strongest_lower = max(sample.floor_c[room] - sample.floor_half_band_k[room] for sample in passive)
    candidates = [i for i, sample in enumerate(passive)
                  if sample.floor_c[room] + sample.floor_half_band_k[room] >= strongest_lower]
    left, right = candidates[0], candidates[-1]
    censored = right == len(passive) - 1
    peak = _time_band(sim, "open" if censored else "bounded",
                      "peak_not_bounded_in_forecast" if censored else "floor_peak_within_band",
                      passive[max(0, left - 1)].at, None if censored else passive[right + 1].at,
                      starts_at=sim._local(start),
                      lower_peak_c=strongest_lower,
                      upper_peak_c=max(sample.floor_c[room] + sample.floor_half_band_k[room] for sample in passive))
    earliest = latest = None
    possible_stays = confirmed_stays = True
    # Find the first persistent end of residual release after the central warm-floor episode.
    last_warm = max(index for index, sample in enumerate(passive)
                    if sample.floor_c[room] - sample.air_c[room] > _WARM_FLOOR_K)
    for index in range(len(passive) - 1, last_warm - 1, -1):
        sample = passive[index]
        difference = sample.floor_c[room] - sample.air_c[room]
        width = sample.floor_half_band_k[room] + sample.air_half_band_k[room]
        possible_stays = possible_stays and difference - width <= _WARM_FLOOR_K
        confirmed_stays = confirmed_stays and difference + width <= _WARM_FLOOR_K
        if possible_stays:
            earliest = passive[max(0, index - 1)].at
        if confirmed_stays:
            latest = sample.at
    end = _time_band(sim, "bounded" if latest else "open", "floor_air_difference_below_threshold" if latest else
                     "residual_heat_end_not_confirmed", earliest, latest, threshold_k=_WARM_FLOOR_K)
    return {"peak": peak, "end": end}


def _recovery(sim, room, samples, target, window_mode):
    window = sim._windows[room]
    if window_mode == "unknown":
        return _time_band(sim, "open", "window_state_unknown")
    if window.is_open or window_mode in ("short", "long", "opening"):
        return _time_band(sim, "open", "window_close_unknown")
    if window_mode != "recovery":
        return _time_band(sim, "not_applicable", "no_current_ventilation_recovery")
    result = _arrival(sim, samples, room, target.minimum)
    return result | {"threshold_c": target.minimum, "reference": "m1_minimum_after_confirmed_close",
                     "controller_recovery_until": sim._time(window.recovery_until)}


def _preheat(sim, room, start, end, target, previous, heat, plan):
    conflict = target.incoming_conflict or previous.outgoing_conflict and previous.next_lower_at == start
    if conflict:
        return None, "target_transition_conflict"
    if plan.get("external_phase") == "unknown":
        return None, "external_heat_phase_unknown"
    if start == sim._now:
        lead = start
        limit = min(end, target.deadline) if target.deadline and target.deadline > start else start
    elif target.nominal > previous.nominal or target.minimum > previous.minimum:
        lead = max(previous.starts_at, start - timedelta(seconds=sim._configuration.nominal_recovery_time_s))
        limit = start
    else:
        return None, "no_upcoming_target_increase"
    # The first M3 group flow is dated by the detached projection. Require modeled heat delivery
    # in the room and a start before the relevant target time.
    starts = [instant(at) for group, at in plan.get("first_heat_by_group", {}).items() if group in sim._room_groups[room]]
    for at in sorted(starts):
        if lead <= at < limit and any(left <= at < right for left, right in heat):
            return sim._local(at), "committed_m3_heat"
    return None, "no_committed_preheat"


def target_timeline(sim, rows, *, projection=None):
    """Use the frozen target configuration and the free forecast to bracket comfort and passive phases."""
    lab = sim._model_lab
    estimate = lab.observer.estimate
    if not rows or estimate.state is None:
        return []
    if any(instant(row["issued_at"]) != sim._now or row["model_version"] != lab.model.version
           or row["issue_id"] != rows[0]["issue_id"] for row in rows):
        raise ValueError("comfort timeline must use a forecast issued from this simulation snapshot")
    end = max(instant(row["target_at"]) for row in rows)
    sections = {room: list(_target_sections(sim, room, end)) for room in sim._rooms}
    bounds = {at for periods in sections.values() for left, right, _ in periods for at in (left, right)}
    for periods in sections.values():
        for _, _, target in periods:
            if target.next_lower_at is not None:
                bounds.add(target.next_lower_at - timedelta(seconds=sim._configuration.coast_max_s))
    projection = projection if projection is not None else _forecast_inputs(sim)
    samples, heat_intervals = _free_trace(sim, rows, bounds, projection)
    plan = rows[0]["plan"]
    projections = []
    for room, periods in sections.items():
        room_sections = []
        for left, right, target in periods:
            in_section = [sample for sample in samples if left <= sample.at < right]
            previous = sim._anchored_target(room, left - timedelta(microseconds=1))
            preheat, preheat_reason = _preheat(sim, room, left, right, target, previous, heat_intervals[room], plan)
            transition = "unchanged"
            if target.nominal > previous.nominal or target.minimum > previous.minimum:
                transition = "increase"
            elif target.nominal < previous.nominal or target.minimum < previous.minimum:
                transition = "decrease"
            elif target.maximum != previous.maximum:
                transition = "band_change"
            room_sections.append({
                "starts_at": sim._local(left), "ends_at": sim._local(right), "source": target.source,
                "transition": transition,
                "source_id": target.source_id, "minimum_c": target.minimum, "nominal_c": target.nominal,
                "nominal_deadline": sim._local(target.deadline), "minimum_required_at": sim._local(target.minimum_required_at),
                "minimum_arrival": _arrival(sim, in_section, room, target.minimum),
                "nominal_arrival": _arrival(sim, in_section, room, target.nominal),
                "scheduled_preheat_at": preheat, "preheat_reason": preheat_reason,
                "coasting_projection": _coasting(sim, samples, room, target, heat_intervals[room]),
                "start_air_half_band_k": in_section[0].air_half_band_k[room],
                "end_air_half_band_k": in_section[-1].air_half_band_k[room],
            })
        window_mode = sim._windows[room].mode(sim._seconds)
        first_end = periods[0][1]
        first_samples = [sample for sample in samples if sample.at < first_end]
        projections.append({
            "room": room, **room_sections[0], "target_sections": room_sections,
            "regime": estimate.regimes.get(room), "window_mode": window_mode,
            "afterheat": _afterheat(sim, samples, room, heat_intervals[room]),
            "ventilation_recovery": _recovery(sim, room, first_samples, periods[0][2], window_mode),
            "scenario": plan.get("assumption", "pump_off"), "sample_resolution_seconds": int(_TIMELINE_STEP.total_seconds()),
            "band_basis": rows[0]["band_basis"], "data_through": rows[0]["data_through"],
        })
    return projections


def model_report(sim, observer, action, payload):
    lab = sim._model_lab
    if lab is None:
        raise ValueError("Start passive model observation first")
    archive = ModelForecastArchive(observer.directory / "model_forecasts.sqlite3")
    if action == "identify" and not payload:
        from .model_identification import synthetic_identification_report
        return synthetic_identification_report()
    if action == "issue":
        if payload:
            raise ValueError("Unexpected forecast arguments")
        projection = _forecast_inputs(sim)
        controls, plan, steps, disturbances = projection
        series = lab.calibrated(lab.observer.predict(sim._now, controls=controls, disturbances=disturbances, plan=plan, plan_steps=steps))
        if not series:
            return {"forecasts": [], "timeline": [], "reason": "room_measurements_missing"}
        from dataclasses import replace
        from hashlib import sha256
        from json import dumps
        timeline = target_timeline(sim, [item.as_dict() for item in series], projection=projection)
        issue = sha256((series[0].issue_id + dumps(timeline, sort_keys=True)).encode()).hexdigest()
        series = [replace(item, plan=dict(item.plan, comfort=timeline), issue_id=issue) for item in series]
        archive.append(series)
        rows = [item.as_dict() for item in series]
        return {"forecasts": rows, "timeline": timeline}
    if action == "report" and not payload:
        rows = archive.latest(source=lab.observer.source, origin="synthetic", model_version=lab.model.version, known_at=sim._now)
        return {"model": lab.model.describe(), "site": lab.site, "forecasts": rows,
                "timeline": rows[0]["plan"].get("comfort", []) if rows else []}
    if action == "replay" and payload.keys() == {"start", "end", "source", "origin"}:
        start, end = instant(payload["start"]), instant(payload["end"])
        if not timedelta() < end - start <= timedelta(hours=24):
            raise ValueError("Select a replay window of up to 24 hours")
        source, origin = payload["source"], payload["origin"]
        if not isinstance(source, str) or not source or len(source) > 160 or origin not in ("observed", "synthetic"):
            raise ValueError("Invalid replay source")
        replay = replay_observer(ThermalObserver(lab.model, source=source, origin=origin),
                                 observer.store, start, end, source=source, origin=origin,
                                 warmup_seconds=3600, weather_archive=observer.forecasts)
        return replay.as_dict(include_estimates=False)
    raise ValueError("Unknown model query")
