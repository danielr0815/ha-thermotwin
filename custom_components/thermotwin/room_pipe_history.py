"""Ephemeral high-resolution evidence from valid Recorder spans, never hourly statistics."""
from bisect import bisect_right
from datetime import timedelta

from . import room_calibration, room_hydraulics
from .installation_fit_solver import check
from .observe_store import instant


def _at(spans, at):
    i = bisect_right(spans, at, key=lambda span: span[0]) - 1
    if i >= 0 and at < spans[i][1]:
        left, _, value = spans[i]
        return value, (at-left).total_seconds()
    return None, None


def _covers(spans, left, end, value):
    i = bisect_right(spans, left, key=lambda span: span[0]) - 1
    while i >= 0 and i < len(spans) and left < end:
        start, stop, actual = spans[i]
        if start > left or actual != value or stop <= left:
            return False
        left = stop
        i += 1
    return left >= end


def extract(profile, raw):
    """At most one complete isolated valve start per path and seven-day block."""
    supply = raw.get(profile.get("supply"), [])
    pump = raw.get(profile["pump"], [])
    valves = {c["valve"] for c in profile["circuits"].values()}
    sensors = [c["return_sensor"] for c in profile["circuits"].values()]
    events = {}
    if not supply or not pump or profile.get("pressure_stage") != 1:
        return events
    delay = (profile.get("physics") or {}).get("open_min", 3.) * 60
    pause = timedelta(minutes=max(10., (profile.get("physics") or {}).get("close_min", 0.)))
    for key, path in profile["circuits"].items():
        back = raw.get(path["return_sensor"], [])
        valve = path["valve"]
        if not back or sensors.count(path["return_sensor"]) != 1 or path["shared"] or not path["flow_lph"]:
            continue
        commands = raw.get(valve, [])
        for start, _, command in commands:
            end = start + timedelta(minutes=45)
            if (command != 1 or not _covers(commands, start-pause, start, 0)
                    or not _covers(commands, start, end, 1) or not _covers(pump, start, end, 1)
                    or any(not _covers(raw.get(v, []), start-pause, end, 0)
                           for v in valves - {valve})):
                continue
            base = _at(back, start)
            if base[0] is None or base[1] > 120 or not 0 <= base[0] <= 90:
                continue
            steps, lows = [], []
            for offset in range(0, 2700, 30):
                at = start + timedelta(seconds=offset)
                vl, age = _at(supply, at)
                rl, r_age = _at(back, at+timedelta(seconds=30))
                if vl is None or age > 120 or not 0 <= vl <= 90:
                    break
                if rl is None or r_age > 120 or not 0 <= rl <= 90:
                    rl = None
                elif offset < 900:
                    lows.append((rl, offset+30))
                steps.append((vl, age, rl, 0.))
            if len(steps) == 90 and len(lows) >= 15:
                low, sec = min(lows)
                events[key] = (end, (base, dict(value=low, offset_s=sec), delay, steps))
                break
    return events


def diagnose(profile, result, events, cancelled):
    """Retrospective test only. Do not feed fitted sensor values into heat or control."""
    if not events:
        return
    for key, path in result["hydraulics"]["circuits"].items():
        check(cancelled)
        if path.get("locked") or not path["flow_lph"] or not profile["circuits"][key]["length_m"]:
            continue
        stops = [room_calibration.selection_start(result["zones"][z])
                 for z, room in profile["zones"].items() if key in room["paths"]]
        if not stops or not all(stops):
            continue
        cutoff = min(instant(t) for t in stops)
        matches = [block[key] for block in events if key in block and block[key][0] <= cutoff]
        if not matches:
            continue
        rate = path["flow_lph"]
        balance = path.get("balance")
        if not balance or not balance["n"]:
            balance = dict(status="configured", pressure_stage=1, flow_lph=rate,
                           low_lph=rate, high_lph=rate)
        if balance["status"] not in ("indirect", "configured"):
            continue
        path["transport_trials"] = []
        for end, series in matches[-3:]:
            check(cancelled)
            diagnostic = room_hydraulics.search_transport(
                series, route_m=profile["circuits"][key]["length_m"], balance=balance,
                cancelled=cancelled or (lambda: False))
            path["transport_trials"].append(dict(through=end.isoformat(), **diagnostic))
