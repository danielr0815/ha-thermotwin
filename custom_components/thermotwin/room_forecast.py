"""Issue passive room forecasts and pair them with later observed hour means."""

from __future__ import annotations

import hashlib
import json
import logging
import re
from datetime import datetime, timedelta, timezone
from math import isfinite

from . import room_airing, room_cold, room_hydronics, room_outlook, room_presence, room_profile, room_shadow, room_slab
from .comfort import WeeklyPeriods
from .observe_forecast import hourly_weather
from .observe_quality import _collect, utc, utc_text
from .recorder_merge import (
    EXPLICIT_OUTAGE, RECORDER_HELD, RECORDER_MEAN, RECORDER_RAW, USABLE, RecorderEvidence, merge,
)
from .room_gaps import command_value as _command_value, coverage_gaps, reconstruct
from .room_gaps import span_overlaps as _span_overlaps
from .room_heat_plan import heat_plan
from .room_joint_plan import joint_plan
from .room_rolling import rolling_plan
from .room_thermal import frame, heat_inputs, predict, slab_balance, thermal_features
from .room_ventilation import predict_ventilation

HOUR = timedelta(hours=1)
SOURCE = "ha-local"
FEATURES = {
    "offset", "outsideGap", "slope", "ventilationGap", "heatingRecent",
    "officePipesRecent", "neighborGap",
}
ENTITY_PATTERN = re.compile(r"[a-z0-9_]+\.[a-z0-9_]+")
STEP_KINDS = {"pump_command", "valve_command", "window_contact"}


def _number(value, lower, upper):
    if type(value) not in (int, float) or not lower <= value <= upper:
        raise ValueError("Forecast configuration contains an invalid number")
    return value


def _entity(value):
    if not isinstance(value, str) or not ENTITY_PATTERN.fullmatch(value):
        raise ValueError("Forecast configuration requires a Home Assistant entity ID")
    return value


def validate_profile(profile):
    """Validate all inputs and strip keys extraneous to runtime."""
    if isinstance(profile, dict) and profile.get("schema_version") == 2:
        result = room_profile.validate_v2(profile, _entity, _number, validate_profile)
        roles = required_entities(result)
        if "history_rules" in profile:
            from . import history_rules
            result["history_rules"] = history_rules.validate(profile["history_rules"], result, roles, _entity)
        return result
    if not isinstance(profile, dict) or profile.get("schema_version") != 1:
        raise ValueError("Expected room forecast profile schema 1 or 2")
    zones = profile.get("zones")
    if not isinstance(zones, dict) or not 1 <= len(zones) <= 16:
        raise ValueError("Configure between one and sixteen forecast zones")
    result = {"pump": _entity(profile.get("pump")), "outdoor": _entity(profile.get("outdoor")), "zones": {}}
    for key, zone in zones.items():
        if not isinstance(key, str) or not re.fullmatch(r"[a-z0-9_]{1,48}", key) or not isinstance(zone, dict):
            raise ValueError("Invalid forecast zone")
        name, valves, models, windows = (zone.get(k) for k in ("name", "valves", "models", "windows"))
        if (
            not isinstance(name, str) or not 1 <= len(name.strip()) <= 80
            or not isinstance(valves, dict) or not 1 <= len(valves) <= 16
            or not isinstance(windows, list) or len(windows) > 16
            or not isinstance(models, dict) or not models or models.keys() - room_profile.SHORT_HORIZONS
        ):
            raise ValueError("Invalid forecast zone configuration")
        coefficients = {}
        for horizon, model in models.items():
            if not isinstance(model, dict) or not model or model.keys() - FEATURES:
                raise ValueError("Unsupported forecast feature")
            coefficients[horizon] = {
                feature: _number(value, -20 if feature == "offset" else 0, 20)
                for feature, value in model.items()
            }
        shared = zone.get("shared_valve")
        shared_weight = _number(zone.get("shared_weight", 0), 0, 1)
        if shared_weight and not shared:
            raise ValueError("The shared pipe weight requires a valve")
        result["zones"][key] = {
            "name": name.strip(), "indoor": _entity(zone.get("indoor")),
            "neighbor": _entity(zone.get("neighbor")), "windows": sorted({_entity(x) for x in windows}),
            "valves": {_entity(entity): _number(weight, 0, 1) for entity, weight in valves.items()},
            "models": coefficients, "shared_valve": _entity(shared) if shared else None,
            "shared_weight": shared_weight,
        }
        total = sum(result["zones"][key]["valves"].values())
        if not 0 < total <= 1.000000001:
            raise ValueError("Valve weights must sum to more than zero and at most one")
    required_entities(result)
    return result


def required_entities(profile):
    result = {}

    def add(entity, kind):
        if result.setdefault(entity, kind) != kind:
            raise ValueError("Forecast entity is configured with incompatible roles")

    add(profile["pump"], "pump_command")
    if profile.get("outdoor") or not profile.get("starter"):
        add(profile["outdoor"], "outdoor_temperature")
    if profile.get("schema_version") == 2:
        room_profile.roles(profile, add, required_entities)
        return result
    for zone in profile["zones"].values():
        add(zone["indoor"], "room_temperature")
        add(zone["neighbor"], "room_temperature")
        for entity in zone["windows"]:
            add(entity, "window_contact")
        for entity in zone["valves"]:
            add(entity, "valve_command")
        if zone["shared_valve"]:
            add(zone["shared_valve"], "valve_command")
    return result


def bind_profile(profile, bindings, previous=None):
    """Pin configured inputs to their observed signal IDs across entity renames."""
    expected = required_entities(profile)
    prior_roles = required_entities(previous) if previous else {}
    prior_signals = previous.get("signal_ids", {}) if previous else {}
    eligible = [
        b for b in bindings if b["enabled"] and b["source"] == SOURCE and b["origin"] == "observed"
    ]
    active = {b["signal_id"]: b for b in eligible}
    selected, invalid = {}, []
    optional = set()
    if profile.get("schema_version") == 2:
        required = {profile["pump"], profile["outdoor"]}
        for zone in profile["zones"].values():
            required.update([zone["indoor"], *zone["windows"]])
            required.update(profile["circuits"][k]["valve"] for k, part in zone["paths"].items() if part["own"])
        optional = expected.keys() - required
    for entity, kind in expected.items():
        pinned = active.get(prior_signals.get(entity))
        if prior_roles.get(entity) == kind and pinned and pinned["kind"] == kind:
            selected[entity] = pinned["signal_id"]
            continue
        candidates = [
            b["signal_id"] for b in eligible if b["entity_id"] == entity and b["kind"] == kind
        ]
        # Missing optional sources degrade to a neutral feature. Never quietly
        # switch a previously pinned identity to a replacement sensor.
        if entity in optional:
            if entity in prior_signals and prior_roles.get(entity) == kind:
                selected[entity] = prior_signals[entity]
                continue
            if not candidates:
                continue
        if len(candidates) != 1 or prior_roles.get(entity) == kind and entity in prior_signals:
            invalid.append(entity)
        else:
            selected[entity] = candidates[0]
    if invalid:
        raise ValueError("Missing or ambiguous OBSERVE bindings: " + ", ".join(sorted(invalid)))
    if len(set(selected.values())) != len(selected):
        raise ValueError("A forecast signal cannot use multiple entity aliases")
    return profile | {"signal_ids": selected}


def _policy(mapping):
    """Use event-based command holds and the configured maximum age for temperatures."""
    def adapt(p):
        p = dict(p, interpolation_max_gap_seconds=None)
        if p["kind"] in STEP_KINDS:
            p.update(max_age_seconds=None, expected_interval_seconds=365 * 86400)
        elif p.get("max_age_seconds"):
            p["expected_interval_seconds"] = p["max_age_seconds"] / 3
        return p

    return adapt(mapping) | {"config_history": [adapt(p) for p in mapping["config_history"]]}


def _spans(store, bindings, start, end, samples=None, *, history=None, evidence=None, journal_only=None):
    selected = {b["signal_id"]: b for b in bindings}
    if not selected:
        return {}
    mappings, events, coverage = store.report_inputs(
        start, end, source=SOURCE, signal_ids=selected, point_in_time=True,
    )
    events = [
        e for e in events
        if e["source_kind"] == "ha_live" and e["origin"] == "observed" and utc(e["received_at"]) < end
    ]
    coverage = [c for c in coverage if c["source_kind"] == "ha_live" and c["origin"] == "observed"]
    timelines = _collect([_policy(m) for m in mappings], events, coverage, start, end)
    if samples is not None and evidence is None:
        for key, timeline in timelines.items():
            if selected[key]["kind"] == "co2":
                samples[selected[key]["input_entity"]] = [
                    s for p in timeline.periods if p.binding.mapping["kind"] == "co2"
                    for s in p.binding.samples if s.at < end
                ]
    result = {
        selected[key]["input_entity"]: [
            span for period in timeline.periods
            if period.binding.mapping["kind"] == selected[key]["kind"]
            for span in period.binding.spans
            if span.value is not None and span.quality in USABLE and span.origin == "observed"
        ]
        for key, timeline in timelines.items()
    }
    if journal_only is not None:
        journal_only.update(result)
    if evidence is not None:
        return {
            selected[key]["input_entity"]: merge(
                timeline.periods, selected[key], (history or {}).get(key, {}), end, evidence,
                samples=samples,
            )
            for key, timeline in timelines.items()
        }
    return result


def _hour_segments(spans, entities, start):
    for left, right, active in _span_overlaps(spans, entities, start, start + HOUR):
        yield active, (right - left) / HOUR


def _temperature(spans, entity, start):
    weighted, coverage = 0.0, 0.0
    for left, right, (sample,) in _span_overlaps(spans, [entity], start, start + HOUR):
        if sample.unit == "°C":
            fraction = (right - left) / HOUR
            weighted += (sample.value * fraction if sample.end_value is None
                         else sample.integral(left, right) / HOUR.total_seconds())
            coverage += fraction
    return weighted / coverage if coverage >= 0.95 - 1e-9 else None


def _commands(spans, profile, zone, start):
    valves, windows = zone["valves"], zone["windows"]
    shared = zone["shared_valve"]
    entities = dict.fromkeys([profile["pump"], *valves, *windows, *([shared] if shared else [])])
    heat, pipes, opened, covered = 0.0, 0.0, 0.0, 0.0
    for samples, fraction in _hour_segments(spans, entities, start):
        values = {entity: _command_value(span) for entity, span in zip(entities, samples, strict=True)}
        if None in values.values():
            continue
        pump = values[profile["pump"]]
        heat += fraction * pump * sum(values[entity] * weight for entity, weight in valves.items())
        if shared:
            pipes += fraction * pump * values[shared] * zone["shared_weight"]
        opened += fraction * max((values[entity] for entity in windows), default=0)
        covered += fraction
    return (heat, pipes, opened) if covered >= 0.95 - 1e-9 else None


def forecast_features(spans, profile, zone, anchor):
    hours = [anchor - HOUR * lag for lag in (1, 2, 3)]
    inputs = []
    for hour in hours:
        indoor, neighbor, outside = (
            _temperature(spans, entity, hour)
            for entity in (zone["indoor"], zone["neighbor"], profile["outdoor"])
        )
        commands = _commands(spans, profile, zone, hour)
        if None in (indoor, neighbor, outside, commands):
            return None
        inputs.append((indoor, neighbor, outside, commands))
    indoor, neighbor, outside, commands = inputs[0]
    outside_gap = outside - indoor
    weights = (0.6, 0.3, 0.1)
    return indoor, {
        "offset": 1, "outsideGap": outside_gap, "slope": indoor - inputs[1][0],
        "ventilationGap": commands[2] * outside_gap, "neighborGap": neighbor - indoor,
        "heatingRecent": sum(weight * sample[3][0] for weight, sample in zip(weights, inputs, strict=True)),
        "officePipesRecent": sum(weight * sample[3][1] for weight, sample in zip(weights, inputs, strict=True)),
    }


def _selected(config, bindings):
    expected = required_entities(config)
    by_id = {b["signal_id"]: b for b in bindings if b["enabled"] and b["source"] == SOURCE
             and b["origin"] == "observed"}
    return {
        entity: dict(by_id[signal], input_entity=entity)
        for entity, signal in config["signal_ids"].items()
        if signal in by_id and by_id[signal]["kind"] == expected[entity]
    }


def _issue(store, config, bindings, anchor, history=None, starter_models=None):
    if config is None:
        return []
    selected = _selected(config, bindings)
    if config.get("schema_version") == 2:
        return _evaluate(store, config, selected, anchor, issue=True, history=history, starter_models=starter_models)[0]
    spans = _spans(store, selected.values(), anchor - 3 * HOUR, anchor)
    revision = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
    rows = []
    for key, zone in config["zones"].items():
        result = forecast_features(spans, config, zone, anchor)
        if result is None:
            continue
        indoor, features = result
        actual_binding = selected[zone["indoor"]]
        for horizon, model in zone["models"].items():
            value = indoor + sum(coefficient * features[feature] for feature, coefficient in model.items())
            if not isfinite(value):
                continue
            target_end = anchor + int(horizon) * HOUR
            rows.append({
                "zone": key, "name": zone["name"], "horizon": int(horizon),
                "anchor": utc_text(anchor), "revision": revision,
                "target_start": utc_text(target_end - HOUR), "target_end": utc_text(target_end),
                "predicted": value, "measured_entity": zone["indoor"], "signal_id": actual_binding["signal_id"],
            })
    return rows


def _now():
    return datetime.now(timezone.utc)


def cold_candidates(store, config, bindings, anchor, history=None):
    """Reuse the hourly read. Only the pre-start off period allows short reconstructed gaps."""
    if not room_cold.enabled(config):
        return []
    selected = _selected(config, bindings)
    evidence = RecorderEvidence()
    keys = {config["outdoor"], config["fallback_outdoor"]}
    for zone in config["zones"].values():
        for group in zone["shadow"]["groups"]:
            keys.update(room_cold.measurements(config, zone, group))
    spans = _spans(store, [v for k, v in selected.items() if k in keys], anchor - 24 * HOUR,
                   anchor, history=history, evidence=evidence)
    if config.get("history_rules"):
        from .history_rules import discard_unmounted
        discard_unmounted(config, spans)
    quiet_spans, _ = reconstruct(config, spans, evidence, anchor - 24 * HOUR, anchor)
    return room_cold.observations(config, selected, spans, evidence.gap_bounds, anchor, quiet_spans=quiet_spans)


def tick(store, bindings, anchor, clock=_now, history=None, starter_models=None, *,
         recorder_through=None, recorder_complete=True, recorder_expected=None, recorder_queried=None):
    """Issue only for this actual hour boundary and reconcile completed predictions."""
    bindings = tuple(bindings)
    cutoff = utc_text(anchor - 7 * 24 * HOUR)
    latest = anchor + timedelta(minutes=2)
    profile = None
    if anchor <= clock() < latest:
        profile = store.room_forecast_profile()
        issued = _issue(store, profile, bindings, anchor, history=history, starter_models=starter_models)
        issued_at = clock()
        if issued and anchor <= issued_at < latest:
            store.save_room_forecast_tick(
                [dict(row, issued_at=utc_text(issued_at)) for row in issued], (), cutoff,
            )
    rows = store.room_forecast_rows(
        max(cutoff, utc_text(anchor - 23 * HOUR)) if recorder_through is not None else cutoff,
        pending_before=utc_text(anchor), retry_before=utc_text(clock()) if recorder_through is not None else None,
    )
    settle_room_forecasts(
        store, bindings, rows, cutoff, history=history if recorder_complete else None,
        recorder_through=recorder_through, defer_missing=not recorder_complete,
        recorder_expected=recorder_expected, recorder_queried=recorder_queried,
    )
    if room_cold.enabled(profile):
        candidates = cold_candidates(store, profile, bindings, anchor, history)
        store.save_cold_samples(profile, candidates, utc(clock()))


def settle_room_forecasts(store, bindings, rows, cutoff, *, history=None, recorder_through=None,
                          defer_missing=False, retry_at=None, recorder_expected=None, recorder_queried=None):
    """Settle archived hours using their issued signal and evidence for the target hour."""
    completed = []
    by_hour = {}
    for row in rows:
        by_hour.setdefault(row["target_start"], []).append(row)
    observed_rooms = {
        b["signal_id"]: dict(b, input_entity=b["signal_id"])
        for b in bindings if b["enabled"] and b["source"] == SOURCE and b["origin"] == "observed"
        and b["kind"] == "room_temperature"
    }
    if recorder_expected is None:
        recorder_expected = set(observed_rooms) if defer_missing or recorder_through is not None else set()
    if recorder_queried is None:
        recorder_queried = set() if defer_missing else recorder_expected
    for start, group in by_hour.items():
        left = utc(start)
        airing_rows = [r for r in group if r.get("window_ids")]
        contacts = {s for r in airing_rows for s in r["window_ids"]}
        selected = [{"signal_id": s, "input_entity": s, "kind": "window_contact"} for s in contacts]
        earliest = min((utc(r["anchor"]) for r in airing_rows), default=left)
        spans = _spans(store, selected, earliest, left + HOUR)
        # A renamed sensor retains its stable signal ID. The historical policy
        # and Recorder's identity floor still constrain which states can be read.
        targets = {
            row["signal_id"]: {"signal_id": row["signal_id"], "input_entity": row["signal_id"],
                               "entity_id": row["measured_entity"], "kind": "room_temperature"}
            for row in group
        }
        recorder_due = recorder_through is None or left + HOUR <= recorder_through
        recorder = {signal: entry for signal, entry in (history or {}).items()
                    if recorder_due and signal in observed_rooms and signal in targets}
        measured = _spans(
            store, [observed_rooms.get(signal, target) for signal, target in targets.items()],
            left, left + HOUR, history=recorder, evidence=RecorderEvidence(),
        )
        for row in group:
            signal = row["signal_id"]
            if signal in recorder_expected and (not recorder_due or signal not in recorder_queried):
                continue
            qualities = {"held", "recorded", "measured", RECORDER_RAW}
            if "persistence" not in row:
                qualities |= USABLE
            temperature = [s for s in measured.get(signal, ()) if s.quality in qualities]
            actual = _temperature({signal: temperature}, signal, left)
            if actual is None and "persistence" in row and (defer_missing or not recorder_due):
                continue
            opened = _observed_opening(spans, row)
            completed.append((row["zone"], row["horizon"], row["anchor"], actual, opened))
    store.save_room_forecast_tick((), completed, cutoff, retry=rows if retry_at is not None else (), retry_at=retry_at)


def _observed_opening(spans, row):
    """Confirm a new closed → open edge, with unknown outcomes across gaps."""
    ids = row.get("window_ids")
    if not ids:
        return None
    start, end = utc(row["anchor"]), utc(row["target_end"])
    known = row.get("windows_complete", True)
    for key in ids:
        cursor, previous = start, row["window_states"][key]
        known &= previous is not None
        for s in spans.get(key, ()):
            if s.end <= start or s.start >= end:
                continue
            if s.start > cursor:
                previous, known = None, False
            value = _contact(s)
            if value is None:
                known = False
            if previous == 0 and value == 1:
                return True
            previous, cursor = value, s.end
        known &= cursor >= end
    return False if known else None


def _temperature_reading(spans, key, end):
    return next((s for s in reversed(spans.get(key, ()))
                 if s.start < end <= s.end and s.unit == "°C" and s.quality != RECORDER_HELD), None)


def _reading(spans, key, end):
    span = _temperature_reading(spans, key, end)
    return span.value if span is not None else None


def _demand(spans, key, end):
    return next((_command_value(s) for s in reversed(spans.get(key, ())) if s.start < end <= s.end), None)


def _contact(span):
    value = _command_value(span)
    return value if value in (0, 1) else None


def _window_at(spans, key, end):
    return next((_contact(s) for s in reversed(spans.get(key, ())) if s.start < end <= s.end), None)


def _windows(spans, keys, start):
    opened = known = 0.0
    for samples, fraction in _hour_segments(spans, keys, start):
        values = [_contact(s) for s in samples]
        if None in values:
            continue
        opened += max(values) * fraction
        known += fraction
    return opened if known >= 0.95 - 1e-9 else None


def _joint(spans, pump, valve, start):
    duty = coverage = 0.0
    for (p, v), fraction in _hour_segments(spans, [pump, valve], start):
        a, b = _command_value(p), _command_value(v)
        if None not in (a, b):
            duty += a * b * fraction
            coverage += fraction
    if coverage < 0.95 - 1e-9:
        return None
    settled = duty >= 1 - 1e-9 and all(
        _continuous_since(spans, k, start, 1) <= start - timedelta(minutes=10) for k in (pump, valve)
    )
    return duty, settled


def _continuous_since(spans, entity, end, desired=None):
    cursor = end
    for s in reversed(spans.get(entity, ())):
        if s.start >= cursor:
            continue
        value = _command_value(s)
        if s.end < cursor or value is None or desired is not None and value != desired:
            break
        cursor = s.start
    return cursor


def _co2_samples(spans, samples, zone, anchor):
    key = zone["co2"]
    measured = spans.get(key, ())
    if not measured or measured[-1].end < anchor:
        return []
    start = anchor - timedelta(minutes=30)
    # A ventilation transient must never be extrapolated as an occupancy trend.
    closed = max((_continuous_since(spans, w, anchor, 0) for w in zone["windows"]), default=start)
    cursor = anchor
    for span in reversed(measured):
        if span.end < cursor:
            break
        cursor = span.start
    start = max(start, cursor)
    result = []
    for sample in samples.get(key, ()):
        if sample.at < start:
            continue
        if start <= sample.measurement_at < anchor:
            result.append((sample.measurement_at, sample.value))
    if all(_window_at(spans, w, anchor) == 0 for w in zone["windows"]):
        return [s for s in result if s[0] >= closed]
    return result[-1:]


def _mean(spans, key, start, unit):
    """Keep ambiguous units out of a window. Convert pure kW hours locally."""
    total = known = 0.0
    units = set()
    for (s,), fraction in _hour_segments(spans, [key], start):
        units.add(s.unit)
        total += fraction * s.value
        known += fraction
    if known < 0.95 - 1e-9:
        return None
    if unit == "W" and units == {"kW"}:
        total *= 1000
    elif units != {unit}:
        return None
    value = total / known
    if not isfinite(value) or unit == "W" and abs(value) > 1_000_000:
        return None
    return value


def _hour_temperature(spans, means, entity, start):
    observed = _temperature(spans, entity, start)
    return means.get((entity, start)) if observed is None else observed


def _frames(config, spans, anchor, means=None, mean_use=None, *, feedback=None, heat_history=None):
    means = means or {}
    history = {key: [] for key in config["zones"]}
    valves = {c["valve"] for c in config["circuits"].values()}
    for lag in range(1, 13):
        start = anchor - lag * HOUR
        estimated = set()

        def temperature(entity):
            observed = _temperature(spans, entity, start)
            if observed is None and (entity, start) in means:
                estimated.add(entity)
                return means[entity, start]
            return observed

        commands = {v: pair for v in valves if (pair := _joint(spans, config["pump"], v, start))}
        outside_entity = config["outdoor"]
        outside = temperature(outside_entity)
        if outside is None:
            outside_entity = config["fallback_outdoor"]
            outside = temperature(outside_entity)
        returns = {k: temperature(c["return_sensor"]) for k, c in config["circuits"].items()}
        heat = heat_inputs(config["circuits"], commands, temperature(config["supply"]), returns)
        if feedback:
            room_hydronics.replace_reference(heat, feedback, start)
        if heat_history is not None:
            heat_history[start] = heat
        contacts = {e: _windows(spans, [e], start) for e in config["contacts"]}
        power = {}
        for role, sources in config["power"].items():
            values = [_mean(spans, k, start, "W") for k in sources]
            if None not in values:
                power[role] = sum(values)
        hall = temperature(config["hall"])
        for key, zone in config["zones"].items():
            windows = zone["windows"]
            last = [_window_at(spans, w, start + HOUR) for w in windows]
            result = frame(
                zone, heat, indoor=temperature(zone["indoor"]), outdoor=outside,
                neighbor=temperature(zone["neighbor"]), hall=hall,
                opened=_windows(spans, windows, start), end_open=None if None in last else max(last),
                others=sum(min(1, 4 * (v or 0)) for k, v in contacts.items() if k not in windows),
                power=power, ppm=_mean(spans, zone["co2"], start, "ppm"),
            )
            history[key].append(result)
            if mean_use is not None and result:
                used = set()
                if lag == 1:
                    used.update([outside_entity, zone["neighbor"], config["hall"]])
                if lag == 2 and history[key][0] and history[key][0]["hall"] is not None:
                    used.add(config["hall"])
                if lag <= 7:
                    used.add(zone["indoor"])
                for path in zone["paths"]:
                    if path in heat and heat[path][1]:
                        used.update([config["supply"], config["circuits"][path]["return_sensor"]])
                if used & estimated:
                    mean_use.add(key)
    return history


def _identity(signal_id):
    return hashlib.sha256(signal_id.encode()).hexdigest()[:16] if signal_id else None


def _gaps(config, zone, selected, spans, evidence, anchor):
    """Report which required inputs lack usable evidence in completed hours."""
    gaps = []

    def add(entity, start):
        blocked = [s for s in evidence.blocked.get(entity, ()) if s.start < start + HOUR and start < s.end]
        reason = "missing_history"
        if entity not in selected:
            reason = "missing_binding"
        elif any(s.quality in EXPLICIT_OUTAGE for s in blocked):
            reason = "explicit_outage"
        elif blocked:
            reason = "invalid_state"
        gaps.append({"entity_id": selected.get(entity, {}).get("entity_id", entity),
                     "start": utc_text(start), "reason": reason})

    pump = config["pump"]
    own = sorted({config["circuits"][k]["valve"] for k, part in zone["paths"].items() if part["own"]})
    for lag in range(1, 13):
        start = anchor - lag * HOUR
        if _hour_temperature(spans, evidence.means, zone["indoor"], start) is None:
            add(zone["indoor"], start)
        if all(_hour_temperature(spans, evidence.means, e, start) is None
               for e in (config["outdoor"], config["fallback_outdoor"])):
            add(config["outdoor"], start)
        if _joint(spans, pump, pump, start) is None:
            add(pump, start)
        else:
            for valve in own:
                if _joint(spans, pump, valve, start) is None:
                    add(valve, start)
        missing = [w for w in zone["windows"]
                   if _windows(spans, [w], start) is None or _window_at(spans, w, start + HOUR) is None]
        if not missing and _windows(spans, zone["windows"], start) is None:
            missing = zone["windows"]
        for window in missing:
            add(window, start)
    return gaps


def _recorder_flags(config, zone, spans, anchor):
    entities = {
        config["pump"], config["outdoor"], config["fallback_outdoor"], config["supply"],
        config["hall"], zone["indoor"], zone["neighbor"], zone["co2"], *zone["windows"],
        *config["contacts"],
    }
    for circuit in config["circuits"].values():
        entities.update((circuit["valve"], circuit["return_sensor"]))
    for sensors in config["power"].values():
        entities.update(sensors)
    start = anchor - 12 * HOUR
    qualities = {s.quality for key in entities for s in spans.get(key, ()) if start < s.end}
    if RECORDER_HELD in qualities:
        return [RECORDER_RAW, RECORDER_HELD]
    return [RECORDER_RAW] if RECORDER_RAW in qualities else []


class _ShadowDiagnostics:
    def __init__(self, selected, evidence, history, now, *, scoped=False):
        self.selected = selected
        self.evidence = evidence
        self.history = history
        self.now = now
        self.entries = set()
        self.scoped = scoped
        self.scope = ("", "")

    def add(self, entity, reason, start, end, *detail):
        if entity is None:
            return
        scope = self.scope if self.scoped else ("", "")
        self.entries.add((entity, reason, utc(start), utc(end), ";".join(detail), scope))

    def report(self):
        blockers = {}
        for entity, reason, start, end, _, _ in self.entries:
            if reason in {"history_gap", "missing_frame"}:
                blockers.setdefault(entity, []).append((start, end))
        rows = sorted(self.entries, key=lambda row: (row[0], row[2], row[3], row[1], row[4], row[5]))
        return [
            dict(entity_id=entity, reason=reason, start=utc_text(start), end=utc_text(end), detail=detail)
            | (dict(level=scope[0], zone=scope[1]) if self.scoped else {})
            for entity, reason, start, end, detail, scope in rows
            if reason != "reconstruction_blocked"
            or any(left < end and start < right for left, right in blockers.get(entity, ()))
        ]

    def coverage(self, entity, spans, start, end, gate, *, usable=None):
        if entity is None:
            return
        if entity not in self.selected:
            self.add(entity, "missing_binding", start, end, gate)
            return
        kind = self.selected[entity]["kind"]
        if usable is None:
            validator = _contact if kind == "window_contact" else _command_value
            usable = lambda span: validator(span) is not None
        observed = spans.get(entity, ())
        gaps = list(coverage_gaps(observed, start, end, usable))
        raw = self.history is None or any(
            row[0] < self.now
            for row in self.history.get(self.selected[entity]["signal_id"], {}).get("events", ())
        )
        for index, (left, right, before, after) in enumerate(gaps):
            if index not in (0, len(gaps) - 1):
                continue
            detail = (gate, "first_last" if len(gaps) == 1 else "last" if index else "first",
                      "before" if before else "no_before", "after" if after else "no_after")
            self.add(entity, "history_gap", left, right, *detail)
            if not raw:
                self.add(entity, "missing_recorder_raw", left, right, gate)
            for span in self.evidence.blocked.get(entity, ()):
                if span.start < right and left < span.end:
                    reason = "invalid_unit" if span.quality in {"missing_unit", "unsupported_unit"} else "blocked_quality"
                    self.add(entity, reason, max(left, span.start), min(right, span.end), gate, span.quality)
            for span in observed:
                if span.start < right and left < span.end and not usable(span):
                    units = {"°C"} if "temperature" in kind else {None, "%"}
                    reason = "invalid_unit" if span.unit not in units else "blocked_quality"
                    self.add(entity, reason, max(left, span.start), min(right, span.end), gate,
                             "unusable_span" if reason == "invalid_unit" else
                             RECORDER_HELD if span.quality == RECORDER_HELD else "invalid_state")


def _celsius_span(span):
    return span.unit == "°C"


def _temperature_span(span):
    return _celsius_span(span) and span.quality != RECORDER_HELD


def _contact_span(span):
    return _contact(span) is not None


def _missing_shadow_frames(config, zone, frames, spans, hour, diagnostic, *, rolling=False):
    pump = config["pump"]
    own = {config["circuits"][key]["valve"] for key, part in zone["paths"].items() if part["own"]}
    for lag, item in enumerate(frames, 1):
        start = hour - lag * HOUR
        end = start + HOUR
        if item is None and (lag <= 3 or rolling):
            for valve in own:
                if _joint(spans, pump, valve, start) is None:
                    pair = {pump, valve}
                    missing = {entity for entity in pair if _joint(spans, entity, entity, start) is None}
                    # Individual coverage can pass when gaps in the pair occur at different times.
                    for entity in missing or pair:
                        diagnostic.add(entity, "missing_frame", start, end, "frame_commands")
                        diagnostic.coverage(entity, spans, start, end, "frame_commands")
            continue
        if lag > 3 or item is None:
            continue
        if item["indoor"] is None:
            entity = zone["indoor"]
            diagnostic.add(entity, "missing_frame", start, end, "frame_indoor")
            diagnostic.coverage(entity, spans, start, end, "frame_indoor", usable=_celsius_span)
        affected = set()
        if item["opened"] is None:
            affected = {w for w in zone["windows"] if _windows(spans, [w], start) is None}
            if not affected:
                # Only contacts with an actual gap can reduce simultaneous coverage.
                affected = {w for w in zone["windows"] if next(
                    coverage_gaps(spans.get(w, ()), start, end, _contact_span), None
                ) is not None}
        if lag == 1 and item["end_open"] is None:
            affected.update(w for w in zone["windows"] if _window_at(spans, w, end) is None)
        for window in affected:
            diagnostic.add(window, "missing_frame", start, end, "frame_window")
            diagnostic.coverage(window, spans, start, end, "frame_window")
        if lag == 1 and item["outdoor"] is None:
            for entity in (config["outdoor"], config["fallback_outdoor"]):
                diagnostic.add(entity, "missing_frame", start, end, "frame_outdoor")
                diagnostic.coverage(entity, spans, start, end, "frame_outdoor", usable=_celsius_span)


def _shadow_at(config, zone, spans, selected, frames, hour, now, observed, diagnostic=None):
    pump = config["pump"]
    valves = {config["circuits"][key]["valve"] for key in zone["paths"]}
    own = {config["circuits"][key]["valve"] for key, part in zone["paths"].items() if part["own"]}
    required = {pump, *valves, zone["indoor"], *zone["windows"]}
    if not required <= selected.keys():
        if diagnostic is not None:
            for entity in required - selected.keys():
                diagnostic.add(entity, "missing_binding", hour - 12 * HOUR, now, "shadow_required")
        return None
    start = hour - 12 * HOUR
    missing = {e for e in {pump, *valves} if _continuous_since(spans, e, hour) > start}
    if missing:
        if diagnostic is not None:
            for entity in missing:
                diagnostic.coverage(entity, spans, start, hour, "shadow_commands")
        return None
    # The parallel-load feature uses all circuits in the most recent frame,
    # including valves whose routes do not cross this zone.
    if frames[0] and frames[0]["duty"] and any(
        model.get("parallel") for model in zone["shadow"]["baseline"].values()
    ):
        missing = {c["valve"] for c in config["circuits"].values()} - valves
        missing = {v for v in missing if v not in selected or _continuous_since(spans, v, hour) > hour - HOUR}
        if missing:
            if diagnostic is not None:
                for valve in missing:
                    diagnostic.coverage(valve, spans, hour - HOUR, hour, "shadow_parallel")
            return None
    for history, end, gate in ((spans, hour, "shadow_boundary"), (observed, now, "shadow_current")):
        windows = {w: state for w in zone["windows"] if (state := _window_at(history, w, end)) != 0}
        if windows:
            if diagnostic is not None:
                for window, state in windows.items():
                    if state is None:
                        diagnostic.coverage(window, history, end - HOUR, end, gate)
                    else:
                        since = _continuous_since(history, window, end, 1)
                        diagnostic.add(window, "window_open", max(since, end - HOUR), end, gate)
            return None
        demand = _demand(history, pump, end)
        calls = {valve: _demand(history, valve, end) for valve in own}
        if demand is None or None in calls.values() or demand and any(calls.values()):
            if diagnostic is not None:
                for entity, state in calls.items() | {(pump, demand)}:
                    if state is None:
                        diagnostic.coverage(entity, history, end - HOUR, end, gate)
                    elif demand and state and any(calls.values()):
                        diagnostic.add(entity, "heating_active", end, end, gate)
            return None
    # A short ventilation episode also invalidates this hour's comparison.
    recent = {w for w in zone["windows"] if _continuous_since(spans, w, now, 0) > hour}
    if recent:
        if diagnostic is not None:
            for window in recent:
                diagnostic.coverage(window, spans, hour, now, "shadow_elapsed")
                for left, right, (span,) in _span_overlaps(spans, [window], hour, now):
                    if _contact(span) == 1:
                        diagnostic.add(window, "window_open", left, right, "shadow_elapsed")
        return None
    for valve in own:
        covered = 0.0
        for left, right, (p, v) in _span_overlaps(spans, [pump, valve], hour, hour + HOUR):
            a, b = _command_value(p), _command_value(v)
            if a is None or b is None or (a and b):
                if diagnostic is not None:
                    for entity, state in ((pump, a), (valve, b)):
                        if state is None:
                            diagnostic.coverage(entity, spans, left, right, "shadow_elapsed")
                        elif a and b:
                            diagnostic.add(entity, "heating_active", left, right, "shadow_elapsed")
                return None
            covered += (right - left) / HOUR
        if covered + 1e-10 < (now - hour) / HOUR:
            if diagnostic is not None:
                for entity in (pump, valve):
                    diagnostic.coverage(entity, spans, hour, now, "shadow_elapsed")
            return None
    if _reading(observed, zone["indoor"], now) is None:
        if diagnostic is not None:
            diagnostic.coverage(zone["indoor"], observed, now - HOUR, now, "shadow_current",
                                usable=_temperature_span)
        return None
    features = thermal_features(frames, hour)
    if features is None:
        if diagnostic is not None:
            _missing_shadow_frames(config, zone, frames, spans, hour, diagnostic)
        return None
    return room_shadow.scenarios(zone["shadow"], config["circuits"], hour, frames[0]["indoor"], features)


def _joint_ready(config, current, spans, hour, now, diagnostic=None):
    if any(zone.get("shadow_plan") is None for zone in current.values()):
        return False
    pump = config["pump"]
    ready = _demand(spans, pump, hour) == 0 and _continuous_since(spans, pump, now, 0) <= hour
    if not ready and diagnostic is not None:
        diagnostic.coverage(pump, spans, hour - HOUR, now, "joint_pump")
        for left, right, (span,) in _span_overlaps(spans, [pump], hour, now):
            if _command_value(span):
                diagnostic.add(pump, "heating_active", left, right, "joint_pump")
        if _demand(spans, pump, hour):
            diagnostic.add(pump, "heating_active", hour, hour, "joint_pump")
    return ready


def _command_history(spans, entity, now):
    start = now - 12 * HOUR
    return [
        ((min(span.end, now) - max(span.start, start)).total_seconds(), _command_value(span))
        for span in spans[entity]
        if span.start < now and start < span.end
    ]


def _ventilation_recovery(spans, zone, now, indoor):
    """Find a proven transition from any window open to all windows closed."""
    start = now - 12 * HOUR
    cursor, previous = start, None
    opened_at = closed_at = None
    for left, right, active in _span_overlaps(spans, zone["windows"], start, now):
        contacts = [_contact(span) for span in active]
        opened = None if None in contacts else any(contacts)
        if left != cursor or opened is None:
            previous = opened_at = closed_at = None
        if opened is True:
            closed_at = None
            if previous is False:
                opened_at = left
        elif opened is False and previous is True:
            closed_at = left
        previous, cursor = opened, right
    if cursor != now or closed_at is None:
        return None, None
    baseline = _reading(spans, zone["indoor"], opened_at) if opened_at is not None else None
    dip = baseline - indoor if baseline is not None and baseline > indoor else None
    return utc(closed_at), dip


def _rolling_snapshot(config, zone, selected, spans, frames, hour, now, indoor, vent, observed, diagnostic=None):
    pump = config["pump"]
    valves = {c["valve"] for c in config["circuits"].values()}
    required = {pump, *valves, zone["indoor"], *zone["windows"]}
    if indoor is None or not required <= selected.keys() or not all(frames):
        if diagnostic is not None:
            for entity in required - selected.keys():
                diagnostic.add(entity, "missing_binding", hour - 12 * HOUR, now, "rolling_required")
            if indoor is None:
                diagnostic.coverage(zone["indoor"], observed, now - HOUR, now, "rolling_current",
                                    usable=_temperature_span)
            if not all(frames):
                _missing_shadow_frames(config, zone, frames, spans, hour, diagnostic, rolling=True)
        return None
    start = hour - 12 * HOUR
    missing = {e for e in {pump, *valves} if _continuous_since(spans, e, now) > start}
    if missing:
        if diagnostic is not None:
            for entity in missing:
                diagnostic.coverage(entity, spans, start, now, "rolling_commands")
        return None
    features = thermal_features(frames, hour)
    if features is None:
        if diagnostic is not None:
            _missing_shadow_frames(config, zone, frames, spans, hour, diagnostic, rolling=True)
        return None
    opened = recent = False
    for key in zone["windows"]:
        if _window_at(spans, key, hour) is None or _continuous_since(spans, key, now) > hour:
            if diagnostic is not None:
                start = hour - HOUR if _window_at(spans, key, hour) is None else hour
                diagnostic.coverage(key, spans, start, now, "rolling_window")
            return None
        window_now = _window_at(observed, key, now)
        if window_now is None or any(
            _contact(s) is None for s in spans[key] if s.start < now and s.end > hour
        ):
            if diagnostic is not None:
                diagnostic.coverage(key, observed, now - HOUR, now, "rolling_current")
                diagnostic.coverage(key, spans, hour, now, "rolling_window")
            return None
        opened |= bool(window_now)
        recent |= _continuous_since(spans, key, now, 0) > hour
    last = frames[0]
    recovering = recent or last["opened"] or last["end_open"]
    active, elapsed = [], []
    demand = _demand(observed, pump, now)
    for group in zone["shadow"]["groups"]:
        valve = config["circuits"][group]["valve"]
        if demand and _demand(observed, valve, now):
            active.append(group)
        for (p, v), _ in _hour_segments(spans, [pump, valve], hour):
            left, right = max(hour, p.start, v.start), min(now, p.end, v.end)
            duty = _command_value(p) * _command_value(v)
            if duty and left < right:
                elapsed.append((group, (left - hour) / HOUR, (right - hour) / HOUR, duty))
    state = dict(features=features, air=last["indoor"], indoor=indoor, outside=last["outdoor"], pump=bool(demand),
                 active=active, elapsed=elapsed, vent=vent,
                 slab=sum(slab_balance(frames, path)["slab_wh_m2"] for path in ("own", "cross")),
                 window="open" if opened else "recovery" if recovering else "closed",
                 dip=min(0., indoor - last["indoor"]) if recent and not last["end_open"] else 0.)
    stability = config.get("shadow_joint", {}).get("stability")
    if stability is not None:
        state["valves"] = {
            group: _command_history(spans, config["circuits"][group]["valve"], now)
            for group in zone["shadow"]["groups"]
        }
        state["pump_history"] = _command_history(spans, pump, now)
        owned = {config["circuits"][k]["valve"] for z in config["zones"].values()
                 for k in z["shadow"]["groups"]}
        state["other_closed_seconds"] = min(
            ((now - _continuous_since(observed, valve, now, 0)).total_seconds() for valve in valves - owned),
            default=None,
        )
        if diagnostic is not None:
            start = now - timedelta(minutes=stability["closing_minutes"])
            for valve in valves - owned:
                since = _continuous_since(observed, valve, now, 0)
                if since > start:
                    diagnostic.add(valve, "foreign_valve", start, now, "stable_closing")
                    diagnostic.coverage(valve, observed, start, now, "stable_closing")
        if "ventilation_recovery_minutes" in stability:
            closed_at, dip = _ventilation_recovery(observed, zone, now, indoor)
            state.update(last_window_closed_at=closed_at, vent_dip_k=dip, vent_indoor_c=indoor)
    return state


def _observer_profile(config, survey):
    """Match the hydraulic candidate used by both training and future pulses."""
    paths = survey.get("hydraulics", {}).get("circuits", {})
    return config | {"circuits": {
        k: circuit | {"flow_lph": paths.get(k, {}).get("trial_lph", circuit.get("flow_lph"))}
        for k, circuit in config["circuits"].items()
    }}


def _indoor_status(state, source, selected):
    if not source:
        return
    alias = source["entity_id"]
    state["indoor_source"] = source | {"entity_id": selected.get(alias, {}).get("entity_id", alias)}
    if source["source"] == "backup":
        state["quality"].append("indoor_backup")
    elif source["used_backup"]:
        state["quality"].append("indoor_backup_history")
    if source["uncertain"]:
        state["quality"].append("indoor_uncertain")


def _evaluate(store, config, selected, anchor, *, issue, history=None, allow_indoor_backup=True, rolling_inputs=None, cold_samples=(),
              cold_retention=room_cold.RETENTION, shadow_gaps=None, shadow_diagnostics=None, scoped_diagnostics=False,
              starter_models=None, include_timeline=False, habits=None, observer=False, advice=None):
    samples = {}
    hour = anchor if history is None else anchor.replace(minute=0, second=0, microsecond=0)
    evidence = RecorderEvidence()
    journal = {}
    mean_use = set()
    shadow_hour = hour
    has_shadow = not issue and any("shadow" in zone for zone in config["zones"].values())
    diagnostic = None
    if has_shadow:
        shadow_hour = utc(anchor).replace(minute=0, second=0, microsecond=0)
    spans = _spans(store, selected.values(), min(hour, shadow_hour) - 13 * HOUR, anchor, samples,
                   history=history, evidence=evidence, journal_only=journal)
    if config.get("history_rules"):
        from .history_rules import discard_unmounted
        discard_unmounted(config, spans, journal)
    # Estimate only the forecasting inputs. Settlement, calibration and pilot
    # checks retain the raw primary signal and its pinned measurement identity.
    measured = spans
    sources = {}
    if allow_indoor_backup and any(z.get("indoor_backup") for z in config["zones"].values()):
        from .room_indoor import fuse
        spans, sources = fuse(config, spans, anchor)
    from .room_indoor import current_temperature

    def current_value(key, zone, reading):
        # The independent outage replay did not confirm the internal gain.
        # Keep the candidate in diagnostics only, including for starter models.
        source = sources.get(key)
        if source is not None:
            candidate = current_temperature(zone, measured, anchor, reading, source)
            response = source["response"]
            if response["status"] == "applied":
                response.update(status="comparison", candidate_c=candidate)
        return reading.value if reading else None

    if config.get("starter"):
        from .starter_learning import forecasts
        readings = {k: _temperature_reading(spans, zone["indoor"], anchor) for k, zone in config["zones"].items()}
        rows, current, joint = forecasts(config, selected, anchor, {k: current_value(k, config["zones"][k], r) for k, r in readings.items()},
                                         starter_models or {})
        for key, source in sources.items():
            _indoor_status(current[key], source, selected)
        return rows, current, joint
    frames_by_zone = _frames(config, spans, hour, evidence.means, mean_use)
    shadow_spans = spans
    rebuilt = False
    if has_shadow:
        if shadow_diagnostics is not None:
            diagnostic = _ShadowDiagnostics(selected, evidence, history, anchor, scoped=scoped_diagnostics)
        shadow_spans, summary = reconstruct(
            config, spans, evidence, shadow_hour - 12 * HOUR, anchor,
            diagnostic=diagnostic.add if diagnostic is not None else None,
        )
        rebuilt = bool(summary["count"])
        if rebuilt and shadow_gaps is not None:
            shadow_gaps.update(summary)
    shadow_frames = (_frames(config, shadow_spans, shadow_hour, evidence.means)
                     if rebuilt or shadow_hour != hour else frames_by_zone)
    if include_timeline:
        trailing = _frames(config, shadow_spans, anchor) if anchor != shadow_hour else shadow_frames
    rolling_frames = shadow_frames
    feedback = None
    heat_history = {}
    if rolling_inputs is not None and config["shadow_joint"].get("return_feedback"):
        feedback = room_hydronics.feedback(config, spans, shadow_hour, utc(anchor), evidence.gap_bounds)
        calibrated = config["shadow_joint"].get("slab_feedback", {})
        if any(r.completed or (g in calibrated and r.landmark) for g, r in feedback.items()):
            rolling_frames = _frames(config, shadow_spans, shadow_hour, evidence.means, feedback=feedback,
                                     heat_history=heat_history)
    observed_feedback = None
    if observer and rolling_inputs is not None:
        try:
            observed_feedback = room_hydronics.feedback(config, spans, shadow_hour, utc(anchor),
                                                         evidence.gap_bounds, observer=True)
        except Exception:
            logging.getLogger(__name__).exception("Experimental spread unavailable")
    # The revision identifies the issued temperature model and its inputs.
    forecast_config = {k: v for k, v in config.items() if k not in ("shadow_joint", "physics")} | {"zones": {
        key: {k: v for k, v in zone.items() if k != "shadow"} for key, zone in config["zones"].items()
    }}
    activity = {}
    if presence := config.get("shadow_joint", {}).get("presence"):
        if rolling_inputs is not None:
            activity = room_presence.observe(presence, spans, utc(anchor))
        roles = required_entities(config)
        forecast_config["signal_ids"] = {
            k: v for k, v in config["signal_ids"].items()
            if roles.get(k) not in {"presence_contact", "presence_state"}
        }
    revision = hashlib.sha256(json.dumps(forecast_config, sort_keys=True).encode()).hexdigest()
    outdoor = _reading(spans, config["outdoor"], anchor)
    source = "primary"
    if outdoor is None:
        outdoor = _reading(spans, config["fallback_outdoor"], anchor)
        source = "fallback" if outdoor is not None else "missing"
    valves = {c["valve"] for c in config["circuits"].values()}
    contacts = set(config["contacts"]).union(*(z["windows"] for z in config["zones"].values()))
    quiet = all(_continuous_since(spans, e, anchor, 0) <= anchor - 6 * HOUR
                for e in [config["pump"], *valves, *contacts])
    hour_source = ("primary" if _hour_temperature(spans, evidence.means, config["outdoor"], hour - HOUR) is not None
                   else "fallback" if _hour_temperature(spans, evidence.means, config["fallback_outdoor"], hour - HOUR) is not None
                   else "missing")
    rows, current = [], {}
    for key, zone in config["zones"].items():
        reading = _temperature_reading(spans, zone["indoor"], anchor)
        indoor = current_value(key, zone, reading)
        signal = selected.get(zone["indoor"], {}).get("signal_id")
        last = {w: _window_at(spans, w, anchor) for w in zone["windows"]}
        opened = True if any(last.values()) else None if None in last.values() else False
        recent = _co2_samples(spans, samples, zone, anchor)
        vent = {h: predict_ventilation(
            zone["ventilation"], samples=recent, anchor=anchor, horizon=int(h),
            indoor=indoor, outdoor=outdoor, volume=zone["area_m2"] * zone["height_m"], window_open=opened,
        ) for h in room_profile.SHORT_HORIZONS}
        ppm = vent["1"]["ppm"]
        frames = frames_by_zone[key]
        features = thermal_features(frames, hour)
        reduced = history is not None and features is None and indoor is not None and signal is not None
        flags = []
        if not features:
            flags.append("missing_required" if None in (indoor, outdoor, opened) else "warming_up")
        if ppm is None:
            flags.append("no_co2")
        if source != "primary":
            flags.append("fallback_outside" if source == "fallback" else "no_outside")
        if opened is None:
            flags.append("missing_contact")
        flags.extend(_recorder_flags(config, zone, spans, hour))
        if features and key in mean_use:
            flags.append(RECORDER_MEAN)
        if reduced:
            flags.append("reduced")
        own = [config["circuits"][k] for k, part in zone["paths"].items() if part["own"]]
        pump = _demand(spans, config["pump"], anchor)
        calls = [_demand(spans, c["valve"], anchor) for c in own]
        if features and not all(frames):
            flags.append("short_history")
        if frames[0] and frames[0]["duty"] and not frames[0]["stable"]:
            flags.append("index_heat")
            if (_reading(spans, config["supply"], anchor) is None
                    or any(_reading(spans, c["return_sensor"], anchor) is None for c in own)):
                flags.append("no_pipes")
        if opened:
            mode = "ventilating"
        elif opened is None or pump is None or None in calls:
            mode = "unknown"
        elif frames[0] and frames[0]["opened"]:
            mode = "recovery"
        else:
            mode = "heating" if pump and any(calls) else "idle"
        current[key] = dict(name=zone["name"], provisional=zone["provisional"], indoor=indoor, ppm=ppm,
                            mode=mode, outside_source=source, quality=flags, ventilation=vent,
                            measurement_key=_identity(signal), revision=revision,
                            gaps=_gaps(config, zone, selected, spans, evidence, hour))
        _indoor_status(current[key], sources.get(key), selected)
        if include_timeline:
            closed = _ventilation_recovery(spans, zone, anchor, indoor)[0] if indoor is not None else None
            current[key]["timeline"] = room_outlook.timeline(
                config, zone, spans, anchor, indoor, thermal_features(trailing[key], anchor), opened, pump,
                {c["valve"]: call for c, call in zip(own, calls, strict=True)}, closed, outdoor=outdoor,
            )
            if habits:
                from . import room_habits
                view = current[key]["timeline"]
                curve = view["forecast"]
                if view["method"] == "thermal":
                    # Replace explicit airing terms only when a second path can be
                    # established. Keep actual initial temperature, heat and weather.
                    neutral = dict(thermal_features(trailing[key], anchor))
                    for term in ("window_loss", "window_recovery", "window_minutes", "cooling", "rebound"):
                        neutral[term] = 0.
                    curve = room_outlook.timeline(
                        config, zone, spans, anchor, indoor, neutral, opened, pump,
                        {c["valve"]: call for c, call in zip(own, calls, strict=True)}, closed, outdoor=outdoor,
                    )["forecast"]
                scenario = room_habits.predict(habits[1], config, spans, anchor, key, curve, habits[2])
                view["forecast"] = scenario.pop("baseline", view["forecast"])
                view["airing"] = scenario
        if not issue and "shadow" in zone:
            if diagnostic is not None:
                diagnostic.scope = ("zone", key)
            shadow = _shadow_at(config, zone, shadow_spans, selected, shadow_frames[key],
                                shadow_hour, anchor, spans, diagnostic)
            current[key]["shadow"] = shadow
            if "schedule" in zone["shadow"]:
                current[key]["shadow_plan"] = None if shadow is None else heat_plan(
                    schedule=zone["shadow"]["schedule"], baseline=shadow["baseline_c"],
                    groups=zone["shadow"]["groups"], hour=shadow_hour, now=anchor, ventilation=vent["3"],
                    **({"indoor": indoor} if isinstance(zone["shadow"]["schedule"]["periods"], WeeklyPeriods) else {}),
                )
        if rolling_inputs is not None:
            if diagnostic is not None:
                diagnostic.scope = ("rolling", key)
            rolling_inputs[key] = _rolling_snapshot(
                config, zone, selected, shadow_spans, rolling_frames[key], shadow_hour,
                utc(anchor), indoor, vent["3"], spans, diagnostic,
            )
            if observer and rolling_inputs[key] is not None:
                from . import room_physics_observer
                try:
                    rolling_inputs[key]["observer"] = room_physics_observer.capture(
                        _observer_profile(config, observer), zone, shadow_spans, shadow_hour, utc(anchor), observed_feedback or {},
                        rolling_frames[key][0])
                except Exception:
                    logging.getLogger(__name__).exception("Experimental storage history unavailable")
            if key in activity and rolling_inputs[key] is not None:
                rolling_inputs[key]["presence"] = activity[key]
            if feedback and rolling_inputs[key] is not None:
                groups = zone["shadow"]["groups"]
                rolling_inputs[key].update(
                    return_feedback={g: feedback[g].report for g in groups},
                    spread_segments={g: feedback[g].elapsed for g in groups if feedback[g].elapsed},
                )
                refs = room_cold.references(
                    config, zone, selected, feedback, measured, evidence.gap_bounds, utc(anchor), cold_samples,
                    retention=cold_retention,
                ) if room_cold.enabled(config) else None
                room_slab.attach(rolling_inputs[key], config, zone, feedback, heat_history,
                                 spans, shadow_spans, evidence.gap_bounds, shadow_hour, utc(anchor),
                                 references=refs)
        if not issue or (not features and not reduced) or not signal:
            continue
        base = indoor if reduced else frames[0]["indoor"]
        row_flags = flags
        if reduced:
            row_flags = [f for f in flags if f not in {RECORDER_RAW, RECORDER_HELD}]
            if reading.quality == RECORDER_RAW:
                row_flags.append(RECORDER_RAW)
        legacy = config.get("legacy", {})
        old = legacy.get("zones", {}).get(key)
        previous = forecast_features(journal, legacy, old, anchor) if old else None
        window_states = {}
        for w, model_state in last.items():
            if w in selected:
                # The issued model can use a Recorder contact. Settlement
                # needs a journal baseline for a proven live opening edge.
                observed = _window_at(journal, w, anchor)
                window_states[selected[w]["signal_id"]] = observed if observed == model_state else None
        for h, coefficients in zone["models"].items():
            # Long horizons require their model inputs. The existing reduced
            # persistence fallback covers the short outlook.
            if reduced and h not in vent:
                continue
            comparison = (predict(*previous, old["models"][h])
                          if previous and h in old["models"] else None)
            target = anchor + int(h) * HOUR
            value = base if reduced else predict(base, features, coefficients)
            if isfinite(value):
                row = dict(zone=key, name=zone["name"], horizon=int(h), revision=revision,
                           anchor=utc_text(anchor), target_start=utc_text(target - HOUR),
                           target_end=utc_text(target), measured_entity=zone["indoor"], signal_id=signal,
                           predicted=value, persistence=base, comparison=comparison, quiet=base if quiet else None,
                           provisional=zone["provisional"], quality=row_flags, mode=mode, outside_source=hour_source)
                if h in vent:
                    row.update(ventilation=vent[h], window_ids=list(window_states), window_states=window_states,
                               windows_complete=len(window_states) == len(last))
                rows.append(row)
    if advice is not None and not issue:
        from . import room_air_advice
        try:
            advice.update(room_air_advice.recommend(config, spans, utc(anchor), current, habits, advice["limit_ppm"]))
        except Exception:
            logging.getLogger(__name__).exception("Airing recommendations unavailable")
    if rolling_inputs is not None and config["shadow_joint"].get("shared_ventilation"):
        room_airing.observe(config, rolling_inputs, spans, shadow_hour, utc(anchor))
    joint_hour = None
    if diagnostic is not None:
        diagnostic.scope = ("joint", "")
    if not issue and "shadow_joint" in config and _joint_ready(
        config, current, shadow_spans, shadow_hour, utc(anchor), diagnostic,
    ):
        joint_hour = shadow_hour
    if diagnostic is not None:
        shadow_diagnostics.extend(diagnostic.report())
    return rows, current, joint_hour


def report(store, now, history=None, weather_archive=None, *, previous_stable=None, diagnostic_profile=None,
           cold_samples=None, comfort_state=None, pilot_limits=None, starter_models=None, include_timeline=False, habits=None,
           mpc_context=None, advice_limit=None, allow_indoor_backup=True):
    config = diagnostic_profile if diagnostic_profile is not None else store.room_forecast_profile()
    rows = [] if diagnostic_profile is not None else store.room_forecast_rows(utc_text(now - 48 * HOUR))
    public = ("zone", "name", "horizon", "issued_at", "target_start", "target_end", "predicted", "actual",
              "settled", "revision", "comparison", "persistence", "quiet", "ventilation", "provisional",
              "quality", "mode", "outside_source", "actual_opened")
    result = {
        "configured": config is not None,
        "profile": ({"schema_version": 1, **{k: v for k, v in config.items() if k != "signal_ids"}}
                    if config else None),
        "rows": [{k: row[k] for k in public if k in row}
                 | {"measurement_key": _identity(row["signal_id"])} for row in rows],
    }
    for row in result["rows"]:
        if "ventilation" not in row:
            row.pop("actual_opened", None)
    if config and config.get("schema_version") == 2:
        if habits and config != habits[0]:
            habits = None
        if comfort_state:
            from .comfort import apply

            config = apply(config, comfort_state)
        if pilot_limits is not None and "shadow_joint" not in config and all(
            "schedule" in zone.get("shadow", {}) for zone in config["zones"].values()
        ):
            config = config | {"shadow_joint": dict(
                max_groups=pilot_limits["maximum_groups"], max_flow_lph=pilot_limits["maximum_flow_lph"], rolling=True,
            )}
        bindings = list(store.mappings(source=SOURCE))
        selected = _selected(config, bindings)
        shadow_joint = config.get("shadow_joint", {})
        snapshots = {} if shadow_joint.get("rolling") else None
        shadow_gaps = {}
        shadow_diagnostics = []
        cold_retention = store.cold_retention() if room_cold.enabled(config) else room_cold.RETENTION
        if cold_samples is None:
            cold_samples = store.cold_samples() if room_cold.enabled(config) else ()
        advice = (dict(limit_ppm=advice_limit) if advice_limit and pilot_limits is None else None)
        _, result["current"], joint_hour = _evaluate(
            store, config, selected, now, issue=False, history=history, rolling_inputs=snapshots,
            cold_samples=cold_samples, cold_retention=cold_retention,
            shadow_gaps=shadow_gaps, shadow_diagnostics=shadow_diagnostics,
            scoped_diagnostics=diagnostic_profile is not None, starter_models=starter_models, include_timeline=include_timeline, habits=habits, advice=advice,
            allow_indoor_backup=allow_indoor_backup and pilot_limits is None,
            observer=mpc_context.get("survey") if mpc_context and pilot_limits is None else None,
        )
        if advice and "home" in advice:
            result["air_advice"] = advice
        # Keep storage parameters isolated from the existing joint and pilot paths.
        mpc_profile = config
        if "physics" in config:
            config = {k: v for k, v in config.items() if k != "physics"}
        if shadow_gaps:
            result["shadow_gaps"] = shadow_gaps
        if snapshots is not None:
            hour = utc(now).replace(minute=0, second=0, microsecond=0)
            result["shadow_rolling"] = rolling_plan(
                config=config, snapshots=snapshots, hour=hour, now=utc(now),
                weather=hourly_weather(weather_archive, bindings, hour, now),
            )
            if "stability" in shadow_joint:
                from .room_stability import stable_plan

                result["shadow_stable"] = stable_plan(
                    config=config, snapshots=snapshots, hour=hour, now=utc(now),
                    reference=result["shadow_rolling"],
                    previous=previous_stable if pilot_limits is None and allow_indoor_backup else None,
                )
                if mpc_context is not None and pilot_limits is None:
                    from . import room_adaptive

                    try:
                        result["mpc"] = room_adaptive.calculate(mpc_profile, snapshots, hour, utc(now), result,
                                                                habits, mpc_context)
                    except Exception:
                        if mpc_context.get("preview") is not None:
                            raise
                        logging.getLogger(__name__).exception("Passive MPC unavailable")
                        result["mpc"] = dict(status="blocked", complete=False, zones={}, as_of=utc_text(now))
        if "shadow_joint" in config:
            result["shadow_joint"] = None if joint_hour is None else joint_plan(
                config=config, current=result["current"], hour=joint_hour, now=utc(now),
            )
        if any(state.get("shadow_plan", state.get("shadow", True)) is None for state in result["current"].values()) or any(
            result[key] is None for key in ("shadow_joint", "shadow_rolling", "shadow_stable") if key in result
        ):
            result["shadow_diagnostics"] = shadow_diagnostics
    return result
