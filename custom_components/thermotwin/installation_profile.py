"""Build a read-only installation proposal from operator-confirmed HA sources."""

from __future__ import annotations

from collections import Counter
import hashlib
import json
from math import isfinite

from . import room_forecast
from .room_shadow import HORIZONS

MODEL_VERSION = "thermal-v2.1"
COMMAND_DOMAINS = {"switch", "input_boolean", "number", "input_number", "binary_sensor", "sensor"}


def fingerprint(document):
    encoded = json.dumps(document, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(encoded.encode()).hexdigest()


def source_key(profile, bindings):
    """Cover identities, policy, renamed entities and versions, not changing HA values."""
    ids = set(profile["signal_ids"].values())
    rows = {b["signal_id"]: {k: b.get(k) for k in (
        "entity_id", "registry_id", "source", "origin", "kind", "value_type", "max_age_seconds",
        "effective_from", "config_version", "aliases", "live", "enabled", "unit", "dimensionless", "expected_interval_seconds",
    )} for b in bindings if b["signal_id"] in ids}
    return fingerprint([MODEL_VERSION, profile, rows])


def _object(item, required, optional=()):
    if not isinstance(item, dict) or not set(required) <= item.keys() <= set(required) | set(optional):
        raise ValueError("Check installation fields")


def proposal(raw, *, starter=False):
    """No hidden control addresses, model values or assumed comfort schedules."""
    if starter and isinstance(raw, dict):
        raw = {"outdoor": None, **raw}
    _object(raw, ("pump", "outdoor", "zones", "circuits"), ("supply", "fallback_outdoor", "hall", "pressure_stage", "outdoor_humidity"))
    zones, circuits = raw["zones"], raw["circuits"]
    if not isinstance(zones, dict) or not isinstance(circuits, dict):
        raise ValueError("Expected zones and circuits")
    if starter:
        if not all(isinstance(v, dict) for v in circuits.values()):
            raise ValueError("Invalid starter circuits")
        circuits = raw["circuits"] = {k: {"length_m": None, **v} for k, v in circuits.items()}
    for item in circuits.values():
        _object(item, ("valve", "length_m"), ("return_sensor", "flow_lph", "flow_by_stage_lph"))
        if "flow_by_stage_lph" in item and "flow_lph" in item:
            raise ValueError("Specify only the pressure table for staged circuits")
    owners = Counter()
    prepared = {}
    for key, zone in zones.items():
        if starter and isinstance(zone, dict):
            zone = {"area_m2": None, "height_m": None, "windows": [], **zone}
        _object(zone, ("name", "indoor", "area_m2", "height_m", "windows", "paths"), ("co2", "neighbor", "humidity", "indoor_backup"))
        if not isinstance(zone["paths"], dict):
            raise ValueError("Expected zone paths")
        for path, part in zone["paths"].items():
            _object(part, ("meters", "own"))
            if part["own"] is True:
                owners[path] += 1
        # These are comparison intercepts for the fit and are never published as an active model.
        prepared[key] = zone | {"models": {h: {"intercept": 0.0} for h in HORIZONS}, "provisional": True}
    if set(owners) != set(circuits) or any(value != 1 for value in owners.values()):
        raise ValueError("Each circuit needs exactly one owner")
    profile = room_forecast.validate_profile(raw | {"starter": starter, "schema_version": 2, "zones": prepared})
    if len({z["indoor"] for z in prepared.values()}) != len(zones):
        raise ValueError("One air measurement cannot represent two independent zones")
    by_valve = {}
    for key, zone in prepared.items():
        for path, part in zone["paths"].items():
            valve = circuits[path]["valve"]
            if part["own"] and by_valve.setdefault(valve, key) != key:
                raise ValueError("A shared valve requires a common zone")
    return profile


def candidates(observer):
    """Suggest sensor roles using binding metadata, device classes, areas and labels only."""
    from homeassistant.helpers import area_registry as ar, device_registry as dr, entity_registry as er

    hass = observer.hass
    registry, devices, areas = er.async_get(hass), dr.async_get(hass), ar.async_get(hass)
    bindings = {b["entity_id"]: b for b in observer.bindings.values() if b.get("enabled")}
    choices = []
    for row in registry.entities.values():
        domain = row.domain
        if row.disabled or row.config_entry_id == observer.entry_id or domain not in COMMAND_DOMAINS:
            continue
        state = hass.states.get(row.entity_id)
        if state is None:
            continue
        device = devices.async_get(row.device_id) if row.device_id else None
        area_id = row.area_id or (device.area_id if device else None)
        area = areas.async_get_area(area_id) if area_id else None
        attrs = state.attributes
        unit = attrs.get("unit_of_measurement")
        category = attrs.get("device_class")
        label = state.name
        text = f"{label} {row.entity_id}".casefold()
        binding = bindings.get(row.entity_id)
        if binding and binding.get("registry_id") != row.id:
            continue
        if unit in ("°C", "°F", "K"):
            roles = ["room_temperature", "outdoor_temperature", "supply_temperature", "return_temperature"]
            for role, markers in (
                ("outdoor_temperature", ("außen", "aussen", "outdoor", "outside")),
                ("supply_temperature", ("vorlauf", "supply", "flow_temperature")),
                ("return_temperature", ("rücklauf", "rucklauf", "ruecklauf", "return")),
            ):
                if any(m in text for m in markers):
                    roles.insert(0, roles.pop(roles.index(role)))
                    break
        elif domain == "sensor" and unit == "%" and (category == "humidity" or "humidity" in text or "feuchte" in text):
            roles = ["humidity"]
        elif unit == "ppm" and (category == "carbon_dioxide" or "co2" in text or "co₂" in text):
            roles = ["co2"]
        elif domain in ("binary_sensor", "input_boolean", "switch") or unit == "%":
            roles = ["pump_command", "valve_command"]
            if domain in ("binary_sensor", "input_boolean", "switch"):
                roles.append("window_contact")
            if category in ("window", "door", "opening") or "window" in text or "fenster" in text:
                preferred = "window_contact"
            elif "pump" in text:
                preferred = "pump_command"
            elif "valve" in text or "ventil" in text:
                preferred = "valve_command"
            else:
                preferred = None
            if preferred not in roles:
                preferred = None
            if preferred:
                roles.insert(0, roles.pop(roles.index(preferred)))
            else:
                roles.insert(0, None)
        else:
            continue
        if binding:
            if binding["kind"] not in roles:
                continue
            roles = [binding["kind"]]
        choices.append(dict(entity_id=row.entity_id, identity=row.id, name=label,
                            device_id=row.device_id, platform=getattr(row, "platform", None),
                            area=area.name if area else None, role=roles[0], roles=list(filter(None, roles)),
                            bound=bool(binding), max_age_seconds=binding.get("max_age_seconds") if binding else None))
    return sorted(choices, key=lambda x: (x["area"] or "", x["name"], x["entity_id"]))


def validate_ages(profile, ages):
    roles = room_forecast.required_entities(profile)
    if not isinstance(ages, dict) or any(
        not roles.get(entity, "").endswith("_temperature") or type(value) not in (int, float)
        or not 0 < value or not isfinite(value) for entity, value in ages.items()
    ):
        raise ValueError("Expected positive age limits for temperature signals")


def prepare_sources(observer, profile, identities, ages):
    """Pin new sources only on explicit selection. Never reassign existing bindings."""
    if not isinstance(identities, dict) or identities.keys() != room_forecast.required_entities(profile).keys():
        raise ValueError("Confirm the identity of every selected signal")
    validate_ages(profile, ages)
    created = []
    for entity, kind in room_forecast.required_entities(profile).items():
        mapping = observer._mapping(entity, kind)
        if not mapping["registry_id"] or identities[entity] != mapping["registry_id"]:
            raise ValueError("Signal identity changed. Reload the installation.")
        if mapping["signal_id"] in observer.bindings:
            if entity in ages:
                raise ValueError("Edit existing measurement age in observation settings")
            continue
        if entity in ages:
            mapping["max_age_seconds"] = ages[entity]
        if observer.hass.states.get(entity) is None:
            raise ValueError("Selected signal is unavailable")
        created.append(mapping | {"confirmed": True, "config_version": 1})
    bound = room_forecast.bind_profile(profile, [*observer.bindings.values(), *created])
    if set(bound["signal_ids"]) != set(identities):
        raise ValueError("Selected signal is disabled or incompatible")
    return bound, created


def merge_selected(profile, report, selected, *, fresh):
    """Change only explicit, tested zone models. Missing gains never become zero gains."""
    zones = profile["zones"].copy()
    if not isinstance(selected, list) or not selected or len(set(selected)) != len(selected):
        raise ValueError("Select distinct tested zones")
    if not set(selected) <= zones.keys():
        raise ValueError("Unknown zone")
    if fresh:
        # Never publish a placeholder for an untested room. Preserve the hydraulic
        # topology so a missing zone cannot make an occupied pump appear free.
        zones = {key: zones[key] for key in selected}
    for key in selected:
        outcome = report["zones"][key]
        if outcome["status"] != "tested" or outcome["models"].keys() != set(HORIZONS):
            raise ValueError("Missing out-of-sample evidence")
        zone = zones[key] | {"models": outcome["models"]}
        if outcome["shadow"]:
            zone["shadow"] = zone.get("shadow", {}) | outcome["shadow"]
        elif "shadow" in zone:
            # Fitted forecasting and the counterfactual baseline have separate evidence.
            zone["shadow"] = zones[key]["shadow"]
        zones[key] = zone
    raw = profile | {"zones": zones}
    normalized = room_forecast.validate_profile(raw)
    if normalized != {k: v for k, v in raw.items() if k != "signal_ids"}:
        raise ValueError("Unsupported installation profile")
    roles = room_forecast.required_entities(normalized)
    return normalized | {"signal_ids": {k: v for k, v in profile["signal_ids"].items() if k in roles}}
