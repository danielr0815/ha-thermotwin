"""Schema 2 for passive room forecasting. No expressions or service targets."""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import asdict, fields
from sys import float_info
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from . import room_balance, room_presence, room_transfer
from .room_rewarming import Rewarming
from .room_shadow import HORIZONS

from .room_thermal import FEATURES, POWER
from .room_ventilation import validate_ventilation

SHORT_HORIZONS = ("1", "3")
TEMPERATURE_HORIZONS = set(HORIZONS)


def _object(raw, minimum=1, maximum=32):
    if (not isinstance(raw, dict) or not minimum <= len(raw) <= maximum
            or any(not isinstance(k, str) or not re.fullmatch(r"[a-z0-9_]{1,48}", k) for k in raw)):
        raise ValueError("Invalid forecast object")
    return raw


def _flag(value):
    if type(value) is not bool:
        raise ValueError("Expected boolean")
    return value


def _models(raw, number):
    models = {}
    for horizon, coefficients in raw.items():
        if _object(coefficients).keys() - FEATURES:
            raise ValueError("Unsupported thermal feature")
        models[horizon] = {k: number(v, -20, 20) for k, v in coefficients.items()}
    return models


def _schedule(raw, number):
    if _object(raw).keys() != {"timezone", "periods"}:
        raise ValueError("SHADOW schedule requires timezone and periods")
    timezone = raw["timezone"]
    if (type(timezone) is not str or len(timezone) > 255
            or not re.fullmatch(r"[A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+)*", timezone)
            or timezone in {"localtime", "posixrules"} or timezone.startswith(("posix/", "right/"))):
        raise ValueError("SHADOW schedule requires an IANA timezone")
    try:
        ZoneInfo(timezone)
    except (ValueError, ZoneInfoNotFoundError) as error:
        raise ValueError("SHADOW schedule requires an IANA timezone") from error

    periods = raw["periods"]
    if not isinstance(periods, list) or not 1 <= len(periods) <= 24:
        raise ValueError("SHADOW schedule requires between one and 24 periods")
    result = []
    previous = -1
    for period in periods:
        if _object(period).keys() - {"maximum_c"} != {"hour", "minimum_c", "nominal_c", "grace_hours"}:
            raise ValueError("SHADOW schedule period requires hour, temperature band and grace hours")
        hour, grace = period["hour"], period["grace_hours"]
        if type(hour) is not int or not previous < hour <= 23:
            raise ValueError("SHADOW schedule hours must be unique and ascending from 0 to 23")
        if type(grace) is not int or not 0 <= grace <= 23:
            raise ValueError("SHADOW schedule grace hours must be integers from 0 to 23")
        minimum, nominal = (number(period[key], 5, 35) for key in ("minimum_c", "nominal_c"))
        maximum = None if period.get("maximum_c") is None else number(period["maximum_c"], 5, 35)
        if minimum > nominal or (maximum is not None and nominal > maximum):
            raise ValueError("SHADOW schedule temperatures must be in increasing order")
        result.append(dict(hour=hour, minimum_c=minimum, nominal_c=nominal, maximum_c=maximum, grace_hours=grace))
        previous = hour
    ends = [period["hour"] for period in result[1:]] + [result[0]["hour"] + 24]
    if any(period["grace_hours"] >= end - period["hour"] for period, end in zip(result, ends, strict=True)):
        raise ValueError("SHADOW schedule grace must be shorter than its period")
    return dict(timezone=timezone, periods=result)


def _shadow(raw, paths, circuits, number):
    fields = _object(raw).keys()
    if not {"baseline", "groups"} <= fields <= {"baseline", "groups", "schedule", "night_setback"}:
        raise ValueError("SHADOW requires baseline and groups")
    baseline = _object(raw["baseline"])
    if baseline.keys() != TEMPERATURE_HORIZONS:
        raise ValueError("SHADOW baseline requires horizons 1, 3, 6, 12 and 24")
    own = {key: circuits[key]["valve"] for key, part in paths.items() if part["own"]}
    groups = {}
    valves = set()
    for key, group in _object(raw["groups"]).items():
        if key not in own or own[key] in valves:
            raise ValueError("SHADOW groups require one own circuit per valve")
        if _object(group).keys() != {"gain_k_per_h", "training_days"}:
            raise ValueError("SHADOW group requires gain and training days")
        days = group["training_days"]
        if type(days) is not int or days < 0:
            raise ValueError("SHADOW training days must be a nonnegative integer")
        gain = float(number(group["gain_k_per_h"], 0, float_info.max))
        groups[key] = dict(gain_k_per_h=gain, training_days=days)
        valves.add(own[key])
    if valves != set(own.values()):
        raise ValueError("SHADOW groups require one own circuit per valve")
    result = dict(baseline=_models(baseline, number), groups=groups)
    if "schedule" in raw:
        result["schedule"] = _schedule(raw["schedule"], number)
    if "night_setback" in raw:
        policy = raw["night_setback"]
        if "schedule" not in result or _object(policy).keys() - {"morning_preheat"} != {
            "start_hour", "end_hour", "maximum_c", "ceiling_c", "residual_k"
        }:
            raise ValueError("Invalid SHADOW night setback")
        start, end = policy["start_hour"], policy["end_hour"]
        if type(start) is not int or type(end) is not int or not 0 <= end < start <= 23:
            raise ValueError("Night setback must cross midnight")
        maximum = number(policy["maximum_c"], 5, 35)
        ceiling = number(policy["ceiling_c"], maximum, 35)
        extra = number(policy["residual_k"], 0, 30)
        if not 0 < extra <= ceiling - maximum + 1e-12:
            raise ValueError("Residual heat must fit within the absolute ceiling")
        result["night_setback"] = dict(start_hour=start, end_hour=end, maximum_c=maximum,
                                       ceiling_c=ceiling, residual_k=extra)
        if "morning_preheat" in policy:
            result["night_setback"]["morning_preheat"] = _flag(policy["morning_preheat"])
    return result


def _shadow_stability(raw, number):
    dwell = {"minimum_run_minutes", "minimum_pause_minutes"}
    delays = {"opening_minutes", "closing_minutes"}
    required = dwell | delays | {"switch_tolerance_k"}
    optional = {"ventilation_recovery_minutes", "anticipate_ventilation", "stabilize_hour", "manual_ventilation"}
    if not required <= _object(raw).keys() <= required | optional:
        raise ValueError("SHADOW stability requires dwell times, valve times and switching tolerance")
    for key in dwell:
        minutes = raw[key]
        if type(minutes) is not int or not 15 <= minutes <= 120 or minutes % 15:
            raise ValueError("SHADOW stability dwell times must be 15 to 120 minutes in 15-minute steps")
    for key in delays:
        minutes = raw[key]
        if type(minutes) is not int or not 1 <= minutes <= 15:
            raise ValueError("SHADOW stability valve times must be integers from 1 to 15 minutes")
    for flag in ("anticipate_ventilation", "stabilize_hour", "manual_ventilation"):
        if flag in raw:
            _flag(raw[flag])
    if raw.get("manual_ventilation") and not raw.get("anticipate_ventilation"):
        raise ValueError("Manual airing requires the conditional ventilation preview")
    if raw.get("anticipate_ventilation") and "ventilation_recovery_minutes" not in raw:
        raise ValueError("SHADOW ventilation anticipation requires a recovery duration")
    if "ventilation_recovery_minutes" in raw:
        minutes = raw["ventilation_recovery_minutes"]
        if type(minutes) is not int or not 1 <= minutes <= 180:
            raise ValueError("SHADOW ventilation recovery must be an integer from 1 to 180 minutes")
    return raw | {"switch_tolerance_k": float(number(raw["switch_tolerance_k"], 0, 1))}


def _shadow_joint(raw, zones, circuits, number, entity):
    if _object(raw, 0).keys() - {"max_flow_lph", "max_groups", "rolling", "stability",
                                  "return_feedback", "slab_feedback", "learn_cold_reference", "presence",
                                  "shared_ventilation", "shared_rewarming"}:
        raise ValueError("Invalid joint SHADOW limits")
    flow, groups = raw.get("max_flow_lph"), raw.get("max_groups")
    if flow is not None:
        flow = float(number(flow, 0, float_info.max))
        if flow == 0:
            raise ValueError("Joint SHADOW flow limit must be positive")
    if groups is not None and (type(groups) is not int or not 1 <= groups <= 32):
        raise ValueError("Joint SHADOW group limit must be an integer from 1 to 32")

    used = set()
    for zone in zones.values():
        if "schedule" not in zone.get("shadow", {}):
            raise ValueError("Joint SHADOW requires a schedule in every zone")
        valves = {circuits[key]["valve"] for key, part in zone["paths"].items() if part["own"]}
        if used & valves:
            raise ValueError("Joint SHADOW does not support valves owned by multiple zones")
        used.update(valves)
    limits = dict(max_flow_lph=flow, max_groups=groups)
    if "rolling" in raw:
        limits["rolling"] = _flag(raw["rolling"])
    if "presence" in raw:
        if not limits.get("rolling"):
            raise ValueError("Presence requires rolling SHADOW planning")
        limits["presence"] = room_presence.validate(raw["presence"], zones, entity, number)
    if "return_feedback" in raw:
        limits["return_feedback"] = _flag(raw["return_feedback"])
        if limits["return_feedback"] and not limits.get("rolling"):
            raise ValueError("Return feedback requires rolling SHADOW planning")
    if "slab_feedback" in raw:
        if not limits.get("return_feedback"):
            raise ValueError("Slab feedback requires return feedback")
        known = {g for zone in zones.values() for g in zone["shadow"]["groups"]}
        limits["slab_feedback"] = {}
        for key, entry in _object(raw["slab_feedback"]).items():
            if key not in known or _object(entry).keys() != {"capacity_wh_k", "offset_k"}:
                raise ValueError("Slab feedback requires a configured group, capacity and offset")
            capacity = number(entry["capacity_wh_k"], 0, float_info.max)
            if not capacity:
                raise ValueError("Slab capacity must be positive")
            limits["slab_feedback"][key] = dict(capacity_wh_k=capacity,
                                                 offset_k=number(entry["offset_k"], -50, 50))
    if "learn_cold_reference" in raw:
        limits["learn_cold_reference"] = _flag(raw["learn_cold_reference"])
        if limits["learn_cold_reference"] and not limits.get("slab_feedback"):
            raise ValueError("Learning cold references requires slab feedback")
    if "stability" in raw:
        if not limits.get("rolling"):
            raise ValueError("SHADOW stability requires rolling planning")
        limits["stability"] = _shadow_stability(raw["stability"], number)
    if "shared_ventilation" in raw:
        limits["shared_ventilation"] = _flag(raw["shared_ventilation"])
        if limits["shared_ventilation"]:
            if not limits.get("stability", {}).get("manual_ventilation") or len(zones) < 2:
                raise ValueError("Shared airing requires several zones and manual ventilation")
            contacts = [w for zone in zones.values() for w in zone["windows"]]
            if len(contacts) != len(set(contacts)):
                raise ValueError("Shared airing requires distinct window contacts per zone")
    if "shared_rewarming" in raw:
        if not limits.get("shared_ventilation"):
            raise ValueError("Shared rewarming requires shared airing")
        profile = _object(raw["shared_rewarming"])
        if profile.keys() != {field.name for field in fields(Rewarming)}:
            raise ValueError("Expected a complete shared rewarming curve")
        limits["shared_rewarming"] = asdict(Rewarming(**profile))
    return limits


def validate_v2(raw, entity, number, validate_legacy):
    def optional(value):
        return entity(value) if value is not None else None

    def signals(values):
        if not isinstance(values, list) or len(values) > 32:
            raise ValueError("Invalid signal list")
        return sorted({entity(v) for v in values})

    starter = _flag(raw.get("starter", False))

    def dimension(value, low, high):
        return None if starter and value is None else number(value, low, high)

    result = {"schema_version": 2, "pump": entity(raw.get("pump")),
              "outdoor": (optional if starter else entity)(raw.get("outdoor")), "zones": {}, "circuits": {},
              "power": {}, "contacts": signals(raw.get("contacts", []))}
    if starter:
        if "shadow_joint" in raw or raw.get("legacy"):
            raise ValueError("Starter model is independent of the qualified planner")
        result["starter"] = True
    for key in ("fallback_outdoor", "supply", "hall"):
        result[key] = optional(raw.get(key))
    if raw.get("outdoor_humidity") is not None:
        result["outdoor_humidity"] = entity(raw["outdoor_humidity"])
    for role, values in _object(raw.get("power", {}), 0).items():
        if role not in POWER or not values:
            raise ValueError("Invalid power source")
        result["power"][role] = signals(values)
    stage = raw.get("pressure_stage")
    if "pressure_stage" in raw:
        if type(stage) is not int or stage not in (1, 2, 3):
            raise ValueError("Expected constant pressure stage 1, 2 or 3")
        result["pressure_stage"] = stage
    circuits = result["circuits"]
    for key, item in _object(raw.get("circuits")).items():
        item = _object(item)
        length = dimension(item.get("length_m"), 0.01, 2000)
        flow = item.get("flow_lph")
        circuits[key] = dict(valve=entity(item.get("valve")), length_m=length,
                             return_sensor=optional(item.get("return_sensor")),
                             flow_lph=None if flow is None else number(flow, 0.01, 2000))
        if stage is not None:
            # The scalar is a derived view for existing consumers, never a
            # second source of truth when switching a normalized profile.
            table = _object(item.get("flow_by_stage_lph"), 0, 3)
            if table.keys() - {"1", "2", "3"}:
                raise ValueError("Unknown pump pressure stage")
            rates = {str(i): None if table.get(str(i)) is None else number(table[str(i)], .01, 2000)
                     for i in (1, 2, 3)}
            circuits[key].update(flow_by_stage_lph=rates, flow_lph=rates[str(stage)])
        elif "flow_by_stage_lph" in item:
            raise ValueError("Select the pressure stage for the flow table")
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
            if length is None and part.get("meters") is None:
                paths[path] = dict(meters=None, fraction=None, own=_flag(part.get("own")))
                continue
            if length is None:
                raise ValueError("Cannot allocate a pipe of unknown length")
            meters = number(part.get("meters"), 0.001, length)
            totals[path] += meters
            if totals[path] > length + 0.01:
                raise ValueError("Pipe assigned to more than its physical length")
            paths[path] = dict(meters=meters, fraction=meters / length, own=_flag(part.get("own")))
        windows = signals(zone.get("windows"))
        if not windows and not starter or not any(p["own"] for p in paths.values()):
            raise ValueError("Missing window or own circuit")
        raw_models = _object(zone.get("models"))
        if not set(SHORT_HORIZONS) <= raw_models.keys() <= TEMPERATURE_HORIZONS:
            raise ValueError("Forecast models require horizons 1 and 3 and optionally 6, 12 and 24")
        result["zones"][key] = dict(
            name=name.strip(), indoor=entity(zone.get("indoor")), neighbor=optional(zone.get("neighbor")),
            windows=windows, paths=paths, area_m2=dimension(zone.get("area_m2"), 0.1, 10000),
            height_m=dimension(zone.get("height_m"), 0.1, 100), models=_models(raw_models, number),
            provisional=_flag(zone.get("provisional", True)), co2=optional(zone.get("co2")),
            ventilation=validate_ventilation(zone.get("ventilation", {})),
        )
        if zone.get("indoor_backup") is not None:
            result["zones"][key]["indoor_backup"] = entity(zone["indoor_backup"])
        if zone.get("humidity") is not None:
            result["zones"][key]["humidity"] = entity(zone["humidity"])
        if starter:
            if "shadow" in zone or not result["zones"][key]["provisional"]:
                raise ValueError("Starter forecasts are always provisional")
        if "shadow" in zone:
            result["zones"][key]["shadow"] = _shadow(zone["shadow"], paths, circuits, number)
    backups = [z["indoor_backup"] for z in result["zones"].values() if "indoor_backup" in z]
    primary_counts = Counter(z["indoor"] for z in result["zones"].values())
    if any(primary_counts[z["indoor"]] > 1 for z in result["zones"].values() if "indoor_backup" in z):
        raise ValueError("A primary with backup must belong to one zone")
    if len(set(backups)) != len(backups) or set(backups) & primary_counts.keys():
        raise ValueError("A backup temperature must belong to one zone and differ from every primary")
    if starter:
        owners = Counter(path for z in result["zones"].values() for path, part in z["paths"].items() if part["own"])
        if owners != Counter(list(circuits)) or len({z["indoor"] for z in result["zones"].values()}) != len(result["zones"]):
            raise ValueError("Confirm one owner per circuit and distinct room sensors")
    if "shadow_joint" in raw:
        result["shadow_joint"] = _shadow_joint(raw["shadow_joint"], result["zones"], circuits, number, entity)
    if "physics" in raw:
        if starter:
            raise ValueError("Heat balance requires pipe geometry")
        model = _object(raw["physics"]).copy()
        transfer = model.pop("transfer", None)
        result["physics"] = room_balance.validate(model, number)
        if "transfer" in raw["physics"]:
            result["physics"]["transfer"] = room_transfer.validate(
                transfer, result["zones"], number, result["physics"]["floor_wh_m2k"])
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
    if profile.get("outdoor_humidity"):
        add(profile["outdoor_humidity"], "humidity")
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
        if "indoor_backup" in zone:
            add(zone["indoor_backup"], "room_temperature")
        if zone["neighbor"]:
            add(zone["neighbor"], "room_temperature")
        if zone.get("humidity"):
            add(zone["humidity"], "humidity")
        if zone["co2"]:
            add(zone["co2"], "co2")
        for entity in zone["windows"]:
            add(entity, "window_contact")
    if presence := profile.get("shadow_joint", {}).get("presence"):
        for items in [*presence["sensors"].values(), presence["shared"]]:
            for entity in items:
                add(entity, "presence_contact")
        if "state" in presence:
            add(presence["state"], "presence_state")
    if profile.get("legacy"):
        for entity, kind in legacy_roles(profile["legacy"]).items():
            add(entity, kind)
