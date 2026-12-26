"""Schema 2 for passive room forecasting. No expressions or service targets."""
from __future__ import annotations

import re
from collections import Counter

from .room_thermal import FEATURES, POWER
from .room_ventilation import validate_ventilation


def _object(raw, minimum=1, maximum=32):
    if (not isinstance(raw, dict) or not minimum <= len(raw) <= maximum
            or any(not isinstance(k, str) or not re.fullmatch(r"[a-z0-9_]{1,48}", k) for k in raw)):
        raise ValueError("Invalid forecast object")
    return raw


def _flag(value):
    if type(value) is not bool:
        raise ValueError("Expected boolean")
    return value


def validate_v2(raw, entity, number, validate_legacy):
    def optional(value):
        return entity(value) if value is not None else None

    def signals(values):
        if not isinstance(values, list) or len(values) > 32:
            raise ValueError("Invalid signal list")
        return sorted({entity(v) for v in values})

    result = {"schema_version": 2, "pump": entity(raw.get("pump")),
              "outdoor": entity(raw.get("outdoor")), "zones": {}, "circuits": {},
              "power": {}, "contacts": signals(raw.get("contacts", []))}
    for key in ("fallback_outdoor", "supply", "hall"):
        result[key] = optional(raw.get(key))
    for role, values in _object(raw.get("power", {}), 0).items():
        if role not in POWER or not values:
            raise ValueError("Invalid power source")
        result["power"][role] = signals(values)
    circuits = result["circuits"]
    for key, item in _object(raw.get("circuits")).items():
        item = _object(item)
        length = number(item.get("length_m"), 0.01, 2000)
        flow = item.get("flow_lph")
        circuits[key] = dict(valve=entity(item.get("valve")), length_m=length,
                             return_sensor=optional(item.get("return_sensor")),
                             flow_lph=None if flow is None else number(flow, 0.01, 2000))
    counts = Counter(c["valve"] for c in circuits.values())
    for item in circuits.values():
        item["shared"] = counts[item["valve"]] > 1
    totals = Counter()
    for key, zone in _object(raw.get("zones"), 1, 16).items():
        zone = _object(zone)
        name = zone.get("name")
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 80:
            raise ValueError("Invalid zone name")
        paths = {}
        for path, part in _object(zone.get("paths")).items():
            if path not in circuits:
                raise ValueError("Unknown heating circuit")
            part = _object(part)
            length = circuits[path]["length_m"]
            meters = number(part.get("meters"), 0.001, length)
            totals[path] += meters
            if totals[path] > length + 0.01:
                raise ValueError("Pipe assigned to more than its physical length")
            paths[path] = dict(meters=meters, fraction=meters / length, own=_flag(part.get("own")))
        windows = signals(zone.get("windows"))
        if not windows or not any(p["own"] for p in paths.values()):
            raise ValueError("Missing window or own circuit")
        models = {}
        if _object(zone.get("models")).keys() != {"1", "3"}:
            raise ValueError("Both horizons required")
        for horizon, coefficients in zone["models"].items():
            if _object(coefficients).keys() - FEATURES:
                raise ValueError("Unsupported thermal feature")
            models[horizon] = {k: number(v, -20, 20) for k, v in coefficients.items()}
        result["zones"][key] = dict(
            name=name.strip(), indoor=entity(zone.get("indoor")), neighbor=optional(zone.get("neighbor")),
            windows=windows, paths=paths, area_m2=number(zone.get("area_m2"), 0.1, 10000),
            height_m=number(zone.get("height_m"), 0.1, 100), models=models,
            provisional=_flag(zone.get("provisional", True)), co2=optional(zone.get("co2")),
            ventilation=validate_ventilation(zone.get("ventilation", {})),
        )
    legacy = raw.get("legacy")
    if legacy is not None:
        if not isinstance(legacy, dict) or legacy.get("schema_version") != 1:
            raise ValueError("Comparison requires schema 1")
        prior = validate_legacy(legacy)
        for key, old in prior["zones"].items():
            if old["indoor"] != result["zones"].get(key, {}).get("indoor"):
                raise ValueError("Comparison requires the same measured temperature")
        result["legacy"] = {"schema_version": 1, **prior}
    return result


def roles(profile, add, legacy_roles):
    for key, kind in (("fallback_outdoor", "outdoor_temperature"), ("supply", "supply_temperature"),
                      ("hall", "room_temperature")):
        if profile[key]:
            add(profile[key], kind)
    for values in profile["power"].values():
        for entity in values:
            add(entity, "power")
    for entity in profile["contacts"]:
        add(entity, "window_contact")
    for path in profile["circuits"].values():
        add(path["valve"], "valve_command")
        if path["return_sensor"]:
            add(path["return_sensor"], "return_temperature")
    for zone in profile["zones"].values():
        add(zone["indoor"], "room_temperature")
        if zone["neighbor"]:
            add(zone["neighbor"], "room_temperature")
        if zone["co2"]:
            add(zone["co2"], "co2")
        for entity in zone["windows"]:
            add(entity, "window_contact")
    if profile.get("legacy"):
        for entity, kind in legacy_roles(profile["legacy"]).items():
            add(entity, kind)
