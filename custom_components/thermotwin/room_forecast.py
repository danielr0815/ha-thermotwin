"""Issue passive room forecasts and pair them with later observed hour means."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from math import isfinite

from .observe_quality import _collect, utc, utc_text

HOUR = timedelta(hours=1)
SOURCE = "ha-local"
FEATURES = {
    "offset", "outsideGap", "slope", "ventilationGap", "heatingRecent",
    "officePipesRecent", "neighborGap",
}
ENTITY_PATTERN = re.compile(r"[a-z0-9_]+\.[a-z0-9_]+")
USABLE = {"confirmed", "held", "recorded", "measured", "derived"}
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
    if not isinstance(profile, dict) or profile.get("schema_version") != 1:
        raise ValueError("Expected room forecast profile schema 1")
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
    for entity, kind in expected.items():
        pinned = active.get(prior_signals.get(entity))
        if prior_roles.get(entity) == kind and pinned and pinned["kind"] == kind:
            selected[entity] = pinned["signal_id"]
            continue
        candidates = [
            b["signal_id"] for b in eligible if b["entity_id"] == entity and b["kind"] == kind
        ]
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


def _spans(store, bindings, start, end):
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
    return {
        selected[key]["input_entity"]: [
            span for period in timeline.periods
            if period.binding.mapping["kind"] == selected[key]["kind"]
            for span in period.binding.spans
            if span.value is not None and span.quality in USABLE and span.origin == "observed"
        ]
        for key, timeline in timelines.items()
    }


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


def _issue(store, config, bindings, anchor):
    if config is None:
        return []
    expected = required_entities(config)
    by_id = {b["signal_id"]: b for b in bindings if b["enabled"] and b["source"] == SOURCE
             and b["origin"] == "observed"}
    selected = {
        entity: dict(by_id[signal], input_entity=entity)
        for entity, signal in config["signal_ids"].items()
        if signal in by_id and by_id[signal]["kind"] == expected[entity]
    }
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


def tick(store, bindings, anchor, clock=_now):
    """Issue only for this actual hour boundary and reconcile completed predictions."""
    cutoff = utc_text(anchor - 7 * 24 * HOUR)
    latest = anchor + timedelta(minutes=2)
    if anchor <= clock() < latest:
        issued = _issue(store, store.room_forecast_profile(), bindings, anchor)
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
    for start, group in by_hour.items():
        left = utc(start)
        selected = [
            {"signal_id": row["signal_id"], "input_entity": row["signal_id"], "kind": "room_temperature"}
            for row in group
        ]
        spans = _spans(store, selected, left, left + HOUR)
        for row in group:
            actual = _temperature(spans, row["signal_id"], left)
            completed.append((row["zone"], row["horizon"], row["anchor"], actual))
    store.save_room_forecast_tick((), completed, cutoff)


def report(store, now):
    config = store.room_forecast_profile()
    rows = store.room_forecast_rows(utc_text(now - 48 * HOUR))
    return {
        "configured": config is not None,
        "profile": ({"schema_version": 1, **{k: config[k] for k in ("pump", "outdoor", "zones")}} if config else None),
        "rows": [
            {k: row[k] for k in ("zone", "name", "horizon", "issued_at", "target_start", "target_end",
                                  "predicted", "actual", "settled")}
            | {"measurement_key": hashlib.sha256(
                row["signal_id"].encode()
            ).hexdigest()[:16]}
            for row in rows
        ],
    }
