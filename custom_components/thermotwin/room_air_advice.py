"""Read-only, local advice. Behaviour, thermal forecasts and actions stay separate."""
from bisect import bisect_left
from datetime import datetime, timedelta
from statistics import median

from . import room_habits as habits

MIN = timedelta(minutes=1)


def limit(value):
    if value is None:
        return 1500
    if type(value) is not int or not 420 < value <= 100000:
        raise ValueError("Expected integer CO2 ceiling in ppm")
    return value


def _evidence(events, now, zone, state, outdoor, group):
    """Estimate sensible heat at today's temperatures for comparable openings."""
    events = sorted((e for e in events if e.start + MIN * e.duration <= now), key=lambda e: e.start)
    gaps = [(b.start - a.start) / MIN - a.duration for a, b in zip(events, events[1:])]
    pause = sorted(gaps)[len(gaps) // 4] if len(gaps) >= 3 else None
    exchanges = [e.exchange for e in events if e.group_known and set(e.peers) == group and e.exchange is not None]
    indoor = state.get("indoor")
    loss = None
    if len(exchanges) >= 3 and indoor is not None and outdoor is not None:
        loss = round(.336 * zone["area_m2"] * zone["height_m"] * median(exchanges) * max(0, indoor - outdoor))
    return pause, loss


def _fresh_since(rows, start, now, ppm):
    i = bisect_left(rows, now, key=lambda span: span.start)
    if not i or habits._at(rows, now) != ppm:
        return False
    sample = rows[i-1]
    return start < (sample.measurement_at or sample.start) < now


def recommend(config, spans, now, current, learned, limit_ppm):
    """Suggest opening only where individually indicated. No fixed closing target."""
    ceiling = limit(limit_ppm)
    zones = {}
    outdoor = habits._outdoor(config, spans, now)
    for key, zone in config["zones"].items():
        state = current.get(key, {})
        scenario = state.get("timeline", {}).get("airing", {})
        periods = habits._contacts(spans, zone, now - 720 * MIN, now) if zone["windows"] else []
        contact = habits._state(periods, now)
        ppm = state.get("ppm")
        due = ppm is not None and ppm >= ceiling
        expected = scenario.get("median_start") or scenario.get("start")
        end = scenario.get("end_co2_ppm")
        duration = scenario.get("typical_duration_min")
        remaining = scenario.get("remaining_min")
        entry = learned[1].get(key) if learned else None
        events = entry.get("completed", ()) if entry and entry["cutoff"] <= now else ()
        pause, _ = _evidence(events, now, zone, state, outdoor, set())
        action = "wait"
        if not contact:
            action = "check" if due else "unknown"
        elif contact[2]:
            # Unknown start or missing sensor must never generate a timed instruction.
            action = "observe"
            if due:
                action = "continue"
            elif remaining is not None and (ppm is not None or not zone.get("co2")):
                action = "close" if remaining <= 0 or (
                    end is not None and ppm is not None and ppm <= end
                    and _fresh_since(spans.get(zone["co2"], ()), contact[0], now, ppm)
                ) else "continue"
        elif due:
            action = "open"
        elif duration is None or (zone.get("co2") and ppm is None):
            action = "unknown"
        elif (scenario.get("probability_3h", 0) >= .5 and expected
              and (end is None or ppm is None or ppm > end)):
            lead = (datetime.fromisoformat(expected) - now) / MIN
            recently_closed = len(periods) >= 2 and periods[-2][1] == contact[0]
            if not recently_closed or pause is None or (now - contact[0]) / MIN + lead >= pause:
                action = "open" if lead <= habits.STEP / MIN / 2 else "plan"
        start = expected if action == "plan" else None
        zones[key] = dict(action=action, limit_ppm=ceiling, ppm=ppm, start=start,
                          duration_min=duration, remaining_min=remaining, end_co2_ppm=end,
                          samples=scenario.get("duration_sample_count", 0),
                          probability_3h=scenario.get("probability_3h"),
                          humidity=habits._at(spans.get(zone.get("humidity"), ()), now),
                          group=[], heat_wh=None)
    # A peer association alone is never a reason to air another room.
    for key, row in zones.items():
        if row["action"] not in ("open", "continue", "plan"):
            continue
        def peers(k):
            event = current.get(k, {}).get("timeline", {}).get("airing", {})
            evidence = event.get("group_sample_count", 0) * event.get("group_probability", 0)
            return event.get("zones", ()) if round(evidence) >= 3 else ()
        group = [k for k in zones if k != key and k in peers(key) and key in peers(k)
                 and (zones[k]["action"] in ("open", "continue") and row["action"] != "plan"
                      or row["start"] and zones[k]["start"] and
                      abs(datetime.fromisoformat(row["start"]) - datetime.fromisoformat(zones[k]["start"])) <= habits.STEP)]
        if set(group) != set(peers(key)) - {key}:
            group = []
        entry = learned[1].get(key) if learned else None
        events = entry.get("completed", ()) if entry and entry["cutoff"] <= now else ()
        _, loss = _evidence(events, now, config["zones"][key], current[key], outdoor, set(group))
        if group:
            _, alone = _evidence(events, now, config["zones"][key], current[key], outdoor, set())
            if alone is not None and loss is not None and alone < loss:
                group, loss = [], alone
        row.update(group=group, heat_wh=loss)
    # Reject a non-mutual or inconsistent group, including overlapping pairs
    # that were never observed as one whole-home opening.
    sets = {k: frozenset([k, *row["group"]]) for k, row in zones.items()}
    for key, row in zones.items():
        if any(sets[k] != sets[key] for k in row["group"]):
            row.update(group=[], heat_wh=None)
    by_action = {action: [k for k, row in zones.items() if row["action"] == action]
                 for action in ("open", "check", "close", "continue", "plan", "observe", "unknown", "wait")}
    action = next((a for a, members in by_action.items() if members), "unknown")
    home = dict(action=action, limit_ppm=ceiling, **{a: members for a, members in by_action.items() if members})
    return dict(zones=zones, home=home)


def sensors(advice, profile):
    from .observe_shadow_diagnostics import DiagnosticRow
    if not advice:
        return {}
    def row(title, values):
        return DiagnosticRow("ThermoTwin Lüftung " + title, values["action"],
                             {k: v for k, v in values.items() if isinstance(v, list) and v})
    return {"air_advice_home": row("Wohnung", advice["home"])} | {
        "air_advice_zone_" + k: row(profile["zones"][k]["name"], v) for k, v in advice["zones"].items()
    }
