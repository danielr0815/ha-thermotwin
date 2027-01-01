"""Weekly comfort points and exclusive, timed overrides for passive SHADOW plans."""

from __future__ import annotations

import re
from copy import deepcopy
from datetime import UTC, datetime, time, timedelta
from itertools import pairwise
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .configuration import _program
from .targets import _WeeklyClock, _civil_instant

OFFSETS = {"minimum_offset_k", "maximum_offset_k"}
BAND = OFFSETS | {"nominal_c"}
PRESET = BAND | {"name", "id", "mode", "delta_k", "duration_minutes", "end_time"}


def _require(condition):
    if not condition:
        raise ValueError("Invalid zone program, temperature range or time")


def _fields(obj, keys):
    _require(isinstance(obj, dict) and obj.keys() == keys)


def _clock(value):
    _require(isinstance(value, str) and re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value))
    return time.fromisoformat(value)


def instant(value):
    _require(isinstance(value, str))
    dt = datetime.fromisoformat(value)
    _require(dt.tzinfo is not None and 2 <= dt.year <= 9998)
    return dt.astimezone(UTC)


def comfort_ceiling(value):
    """Only for numeric comparisons. Keep absent comfort maxima null on the wire."""
    return float("inf") if value is None else value


def _offsets(item, *, optional=False):
    for key in OFFSETS:
        if optional and key == "maximum_offset_k" and item[key] is None:
            continue
        _require(type(item[key]) in (int, float) and 0 <= item[key] <= 30)


def _band(item, shift=0):
    _offsets(item, optional=True)
    _require(type(item["nominal_c"]) in (int, float))
    nominal = item["nominal_c"] + shift
    low = nominal - item["minimum_offset_k"]
    high = None if item["maximum_offset_k"] is None else nominal + item["maximum_offset_k"]
    _require(5 <= low <= nominal <= 35 and (high is None or nominal <= high <= 35))
    return dict(minimum_c=low, nominal_c=nominal, maximum_c=high)


def _validate_program(item, points):
    _fields(item, PRESET)
    _require(isinstance(item["name"], str) and 1 <= len(item["name"].strip()) <= 64)
    _require(item["mode"] in ("absolute", "delta"))
    _require(type(item["delta_k"]) in (int, float) and -30 <= item["delta_k"] <= 30)
    _band(item)
    if item["mode"] == "delta":
        for point in points:
            _band(point, item["delta_k"])
    duration = item["duration_minutes"]
    if duration is None:
        _clock(item["end_time"])
    else:
        _require(item["end_time"] is None and type(duration) is int and 1 <= duration <= 10080)


def _weekly(points):
    # The civil clock only needs identity and time. Resolve the nullable
    # upper bound from the original point in WeeklyPeriods.at.
    return _program(dict(id="weekly", name="Weekly", points=[
        {k: (0 if k == "maximum_offset_k" and v is None else v)
         for k, v in p.items() if k != "grace_minutes"} for p in points
    ]), 2)


def validate(state):
    _fields(state, {"revision", "timezone", "config", "active"})
    _require(type(state["revision"]) is int and state["revision"] >= 0)
    try:
        ZoneInfo(state["timezone"])
    except (ZoneInfoNotFoundError, TypeError) as error:
        raise ValueError("Invalid program timezone") from error
    config = state["config"]
    _fields(config, {"defaults", "zones"})
    _fields(config["defaults"], OFFSETS)
    _offsets(config["defaults"])
    zones, active = config["zones"], state["active"]
    _require(isinstance(zones, dict) and isinstance(active, dict) and active.keys() <= zones.keys())
    for key, zone in zones.items():
        _require(isinstance(key, str) and re.fullmatch("[a-z0-9_]{1,48}", key))
        _fields(zone, {"points", "presets"})
        points, presets = zone["points"], zone["presets"]
        for items in (points, presets):
            _require(isinstance(items, list))
            for item in items:
                _require(isinstance(item, dict) and isinstance(item.get("id"), str)
                         and re.fullmatch("[a-z0-9_]{1,48}", item["id"]))
            _require(len({item["id"] for item in items}) == len(items))
        for p in points:
            _fields(p, BAND | {"id", "weekdays", "local_time", "grace_minutes"})
            _require(type(p["grace_minutes"]) is int and 0 <= p["grace_minutes"] <= 1380)
            _band(p)
        _require(bool(points) or (not presets and key not in active))
        if points:
            _weekly(points)
        for preset in presets:
            _validate_program(preset, points)
        if key in active:
            run = active[key]
            _fields(run, BAND | {"start", "end", "preset", "name", "source"})
            _require(instant(run["start"]) < instant(run["end"]))
            _require(run["source"] in ("manual", "signal") and isinstance(run["name"], str))
            _require(run["preset"] in [p["id"] for p in presets] or
                     (run["preset"] is None and run["source"] == "manual"))
            _band(run)
    return state


def initial(profile, fallback_tz, saved=None):
    """Import the existing daily scenario once. Never infer a heating target."""
    zones = (profile or {}).get("zones", {}) if (profile or {}).get("schema_version") == 2 else {}
    # A weekly program can be prepared before the heating response is
    # identifiable. Only apply() may overlay it on a validated SHADOW model.
    schedules = {k: z.get("shadow", {}).get("schedule") for k, z in zones.items()}
    tz = next((s["timezone"] for s in schedules.values() if s), fallback_tz)
    if any(s and s["timezone"] != tz for s in schedules.values()):
        # Keep legacy forecasts available but never reinterpret weekly points in another zone.
        if saved and saved["config"]["zones"]:
            raise ValueError("Weekly programs require one shared installation timezone")
        schedules = {}
    old = validate(saved) if saved is not None else None
    config = dict(defaults=dict(minimum_offset_k=1, maximum_offset_k=2), zones={})
    state = dict(revision=0, timezone=tz, active={}, config=config)
    if old:
        config["defaults"] = old["config"]["defaults"]
        state["revision"] = old["revision"]
    for key, schedule in schedules.items():
        existing = old and old["config"]["zones"].get(key)
        if existing and (existing["points"] or not schedule):
            config["zones"][key] = existing
            if key in old["active"]:
                state["active"][key] = old["active"][key]
            continue
        points = [
            dict(id=f"daily_{p['hour']}", weekdays=list(range(1, 8)), local_time=f"{p['hour']:02}:00",
                 nominal_c=p["nominal_c"], minimum_offset_k=p["nominal_c"] - p["minimum_c"],
                 maximum_offset_k=None if p["maximum_c"] is None else p["maximum_c"] - p["nominal_c"], grace_minutes=60 * p["grace_hours"])
            for p in (schedule or {}).get("periods", ())
        ]
        config["zones"][key] = dict(points=points, presets=[])
    return validate(state)


def _end(program, now, tz):
    if program["duration_minutes"] is not None:
        return now + timedelta(minutes=program["duration_minutes"])
    wall = datetime.combine(now.astimezone(tz).date(), _clock(program["end_time"]))
    return next(t for day in (0, 1, 2) for t in _civil_instant(wall + timedelta(days=day), tz) if t > now)


def running(state, key, now):
    run = state["active"].get(key)
    if run and instant(run["start"]) <= now < instant(run["end"]):
        return run
    return None


class WeeklyPeriods(dict):
    """JSON identity for the stability digest, with a cached civil-time resolver."""

    def __init__(self, state, key):
        points = state["config"]["zones"][key]["points"]
        super().__init__(points=points, active=state["active"].get(key))
        self.clock = _WeeklyClock(_weekly(points), ZoneInfo(state["timezone"])) if points else None
        self.by_id = {p["id"]: p for p in points}

    def at(self, local):
        now = local.astimezone(UTC)
        run = self["active"]
        if run and instant(run["start"]) <= now < instant(run["end"]):
            return _band(run), True
        if not self.clock:
            return None, False
        start, point = self.clock.at(now)
        data = self.by_id[point.id]
        return _band(data), now >= start + timedelta(minutes=data["grace_minutes"])

    def intervals(self, start, end):
        """Resolve effective half-open UTC bands for at most two forecast days."""
        cuts = {start, end}
        timeline = self.clock.timeline(start)
        for at, point in zip(timeline.times, timeline.points, strict=True):
            if at >= end:
                break
            due = at + timedelta(minutes=self.by_id[point.id]["grace_minutes"])
            cuts.update(t for t in (at, due) if start < t < end)
        run = self["active"]
        if run:
            first, last = instant(run["start"]), instant(run["end"])
            cuts.update(t for t in (first, last) if start < t < end)
        previous = None
        for left, right in pairwise(sorted(cuts)):
            source = run["source"] if run and first <= left < last else "weekly"
            band, due = self.at(left)
            # A displaced weekly point or superseded grace deadline is not
            # a change of the active program. Resume the then-current band.
            if previous and previous[2:] == (band, due, source):
                previous = previous[0], right, band, due, source
                continue
            if previous:
                yield previous
            previous = left, right, band, due, source
        if previous:
            yield previous


def apply(profile, state):
    """Overlay only planning inputs. Never mutate the forecast profile or history."""
    if not state or not state["revision"]:
        return profile
    zones = profile["zones"].copy()
    for key, zone in zones.items():
        if key not in state["config"]["zones"] or "shadow" not in zone:
            continue
        points = state["config"]["zones"][key]["points"]
        shadow = zone["shadow"].copy()
        if points:
            shadow["schedule"] = dict(timezone=state["timezone"], periods=WeeklyPeriods(state, key))
        elif "schedule" in shadow:
            raise ValueError("Weekly plan must retain a baseline")
        zones[key] = zone | {"shadow": shadow}
    return profile | {"zones": zones}


def change(state, action, payload, now, *, signal=False):
    """Return a new revision. Redundant ON and OFF never extend or displace another run."""
    now = now.astimezone(UTC)
    result = deepcopy(state)
    active = result["active"]
    zones = state["config"]["zones"]
    if action == "save":
        _fields(payload, {"defaults", "zones"})
        _fields(payload["zones"], zones.keys())
        result["config"] = deepcopy(payload)
        for key in list(active):
            preset = active[key]["preset"]
            items = payload["zones"][key]["presets"]
            if preset is not None and not any(isinstance(p, dict) and p.get("id") == preset for p in items):
                del active[key]
    elif action == "expire":
        result["active"] = {k: v for k, v in active.items() if instant(v["end"]) > now}
    else:
        key = payload["zone"]
        _require(key in zones)
        _fields(payload, (BAND | {"zone", "end"}) if action == "override" else
                ({"zone", "preset"} if signal or action == "start" else {"zone"}))
        if action == "stop":
            if key in active and (not signal or active[key]["preset"] == payload["preset"]):
                del active[key]
        elif action == "override":
            end = instant(payload["end"])
            _require(now < end)
            active[key] = dict(start=now.isoformat(), end=end.isoformat(), preset=None, name="Manuell",
                               source="manual", **{k: payload[k] for k in BAND})
        elif action == "start":
            p = next((p for p in zones[key]["presets"] if p["id"] == payload["preset"]), None)
            _require(p is not None)
            if (running(state, key, now) or {}).get("preset") == p["id"]:
                return state
            band = {k: p[k] for k in BAND}
            if p["mode"] == "delta":
                periods = WeeklyPeriods(state, key)
                _require(periods.clock is not None)
                _, point = periods.clock.at(now)
                band = {k: periods.by_id[point.id][k] for k in BAND}
                band["nominal_c"] += p["delta_k"]
            end = _end(p, now, ZoneInfo(state["timezone"]))
            active[key] = dict(start=now.isoformat(), end=end.isoformat(), preset=p["id"], name=p["name"],
                               source="signal" if signal else "manual", **band)
        else:
            raise ValueError("Unknown program action")
    if result == state:
        return state
    result["revision"] += 1
    return validate(result)
