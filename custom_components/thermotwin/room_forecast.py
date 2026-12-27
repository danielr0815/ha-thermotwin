"""Issue passive room forecasts and pair them with later observed hour means."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from math import isfinite

from . import room_profile
from .observe_quality import _collect, utc, utc_text
from .recorder_merge import (
    EXPLICIT_OUTAGE, RECORDER_HELD, RECORDER_MEAN, RECORDER_RAW, USABLE, RecorderEvidence, merge,
)
from .room_thermal import frame, heat_inputs, predict, thermal_features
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
        required_entities(result)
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
            or not isinstance(models, dict) or not models or models.keys() - {"1", "3"}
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
    """Intersect usable spans so concurrent command fractions are exact."""
    end = start + HOUR
    streams = [[s for s in spans.get(entity, ()) if s.start < end and start < s.end] for entity in entities]
    if not all(streams):
        return
    indexes = [0] * len(streams)
    while all(index < len(stream) for index, stream in zip(indexes, streams, strict=True)):
        active = [stream[index] for index, stream in zip(indexes, streams, strict=True)]
        left, right = max(start, *(s.start for s in active)), min(end, *(s.end for s in active))
        if left < right:
            yield active, (right - left) / HOUR
        if right >= end:
            break
        for index, span in enumerate(active):
            if span.end == right:
                indexes[index] += 1


def _temperature(spans, entity, start):
    weighted, coverage = 0.0, 0.0
    for (sample,), fraction in _hour_segments(spans, [entity], start):
        if sample.unit == "°C":
            weighted += sample.value * fraction
            coverage += fraction
    return weighted / coverage if coverage >= 0.95 - 1e-9 else None


def _command_value(span):
    if span.unit is None and 0 <= span.value <= 1:
        return span.value
    if span.unit == "%" and 0 <= span.value <= 100:
        return span.value / 100
    return None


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


def _issue(store, config, bindings, anchor, history=None):
    if config is None:
        return []
    selected = _selected(config, bindings)
    if config.get("schema_version") == 2:
        return _evaluate(store, config, selected, anchor, issue=True, history=history)[0]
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


def tick(store, bindings, anchor, clock=_now, history=None):
    """Issue only for this actual hour boundary and reconcile completed predictions."""
    bindings = tuple(bindings)
    cutoff = utc_text(anchor - 7 * 24 * HOUR)
    latest = anchor + timedelta(minutes=2)
    if anchor <= clock() < latest:
        issued = _issue(store, store.room_forecast_profile(), bindings, anchor, history=history)
        issued_at = clock()
        if issued and anchor <= issued_at < latest:
            store.save_room_forecast_tick(
                [dict(row, issued_at=utc_text(issued_at)) for row in issued], (), cutoff,
            )
    rows = store.room_forecast_rows(cutoff, pending_before=utc_text(anchor))
    completed = []
    by_hour = {}
    for row in rows:
        by_hour.setdefault(row["target_start"], []).append(row)
    observed_rooms = {
        b["signal_id"]: dict(b, input_entity=b["signal_id"])
        for b in bindings if b["enabled"] and b["source"] == SOURCE and b["origin"] == "observed"
        and b["kind"] == "room_temperature"
    }
    for start, group in by_hour.items():
        left = utc(start)
        selected = [
            {"signal_id": row["signal_id"], "input_entity": row["signal_id"], "kind": "room_temperature"}
            for row in group
        ]
        contacts = {s for r in group for s in r.get("window_ids", [])}
        selected.extend({"signal_id": s, "input_entity": s, "kind": "window_contact"} for s in contacts)
        earliest = min(utc(r["anchor"]) for r in group) if contacts else left
        spans = _spans(store, selected, earliest, left + HOUR)
        # Read direct evidence under the policy in force during the target
        # hour. Recorder additionally requires a currently eligible binding.
        targets = {
            row["signal_id"]: {"signal_id": row["signal_id"], "input_entity": row["signal_id"],
                               "entity_id": row["measured_entity"], "kind": "room_temperature"}
            for row in group if "ventilation" in row
        }
        recorder = {signal: entry for signal, entry in (history or {}).items() if signal in observed_rooms}
        measured = _spans(
            store, [observed_rooms.get(signal, target) for signal, target in targets.items()],
            left, left + HOUR, history=recorder, evidence=RecorderEvidence(),
        )
        for row in group:
            signal = row["signal_id"]
            if "ventilation" in row:
                temperature = [s for s in measured.get(signal, ())
                               if s.quality in {"held", "recorded", "measured", RECORDER_RAW}]
                actual = _temperature({signal: temperature}, signal, left)
            else:
                actual = _temperature(spans, signal, left)
            opened = _observed_opening(spans, row)
            completed.append((row["zone"], row["horizon"], row["anchor"], actual, opened))
    store.save_room_forecast_tick((), completed, cutoff)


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


def _continuous_since(spans, entity, end, desired):
    cursor = end
    for s in reversed(spans.get(entity, ())):
        if s.start >= cursor:
            continue
        if s.end < cursor or _command_value(s) != desired:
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
    closed = max(_continuous_since(spans, w, anchor, 0) for w in zone["windows"])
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


def _frames(config, spans, anchor, means=None, mean_use=None):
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


def _evaluate(store, config, selected, anchor, *, issue, history=None):
    samples = {}
    hour = anchor if history is None else anchor.replace(minute=0, second=0, microsecond=0)
    evidence = RecorderEvidence()
    journal = {}
    mean_use = set()
    spans = _spans(store, selected.values(), hour - 13 * HOUR, anchor, samples,
                   history=history, evidence=evidence, journal_only=journal)
    frames_by_zone = _frames(config, spans, hour, evidence.means, mean_use)
    revision = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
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
        indoor = reading.value if reading else None
        signal = selected.get(zone["indoor"], {}).get("signal_id")
        last = {w: _window_at(spans, w, anchor) for w in zone["windows"]}
        opened = True if any(last.values()) else None if None in last.values() else False
        recent = _co2_samples(spans, samples, zone, anchor)
        vent = {h: predict_ventilation(
            zone["ventilation"], samples=recent, anchor=anchor, horizon=int(h),
            indoor=indoor, outdoor=outdoor, volume=zone["area_m2"] * zone["height_m"], window_open=opened,
        ) for h in zone["models"]}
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
            comparison = (predict(*previous, old["models"][h])
                          if previous and h in old["models"] else None)
            target = anchor + int(h) * HOUR
            value = base if reduced else predict(base, features, coefficients)
            if isfinite(value):
                rows.append(dict(zone=key, name=zone["name"], horizon=int(h), revision=revision,
                                 anchor=utc_text(anchor), target_start=utc_text(target - HOUR),
                                 target_end=utc_text(target), measured_entity=zone["indoor"], signal_id=signal,
                                 predicted=value, persistence=base, comparison=comparison,
                                 quiet=base if quiet else None, ventilation=vent[h], window_ids=list(window_states),
                                 window_states=window_states, windows_complete=len(window_states) == len(last),
                                 provisional=zone["provisional"],
                                 quality=row_flags, mode=mode, outside_source=hour_source))
    return rows, current


def report(store, now, history=None):
    config = store.room_forecast_profile()
    rows = store.room_forecast_rows(utc_text(now - 48 * HOUR))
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
        selected = _selected(config, store.mappings(source=SOURCE))
        result["current"] = _evaluate(store, config, selected, now, issue=False, history=history)[1]
    return result
