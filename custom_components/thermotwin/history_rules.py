"""Operator-confirmed historical inputs. Never synthesize live observations."""

from .observe_quality import utc, utc_text


def _instant(value):
    if not isinstance(value, str):
        raise ValueError("An explicit historical timestamp is required")
    try:
        return utc(value)
    except OverflowError as error:
        raise ValueError("Invalid history boundary") from error


def _seconds(value, limit):
    if type(value) is not int or not 1 <= value <= limit:
        raise ValueError("Invalid historical age in seconds")
    return value


def validate(rules, profile, roles, entity):
    """Only allow independent same-zone contacts and time-limited outdoor history."""
    if (profile.get("starter") or not isinstance(rules, dict) or not rules
            or rules.keys() - {"windows", "hold_seconds", "outdoor"}):
        raise ValueError("Invalid historical inputs")
    result = {}
    if "windows" in rules:
        windows = rules["windows"]
        if not isinstance(windows, dict) or not windows:
            raise ValueError("Expected historical window assignments")
        result["windows"] = {}
        for target, rule in windows.items():
            if not isinstance(rule, dict) or rule.keys() != {"source", "until"}:
                raise ValueError("Expected a window source and exclusive end")
            source = entity(rule["source"])
            owners = [z for z in profile["zones"].values() if target in z["windows"]]
            if source in windows or len(owners) != 1 or source not in owners[0]["windows"]:
                raise ValueError("Use a measured contact in the same zone")
            result["windows"][target] = dict(source=source, until=utc_text(_instant(rule["until"])))
    if "outdoor" in rules:
        rule = rules["outdoor"]
        if not isinstance(rule, dict) or rule.keys() != {"entity_id", "start", "until", "max_age_seconds"}:
            raise ValueError("Expected a bounded historical outdoor source")
        source = entity(rule["entity_id"])
        start, end = _instant(rule["start"]), _instant(rule["until"])
        if source in roles or not source.startswith("sensor.") or end <= start:
            raise ValueError("Use a separate retired outdoor sensor in a positive interval")
        result["outdoor"] = dict(entity_id=source, start=utc_text(start), until=utc_text(end),
                                 max_age_seconds=_seconds(rule["max_age_seconds"], 86400))
    if "hold_seconds" in rules:
        holds = rules["hold_seconds"]
        if not isinstance(holds, dict) or not holds or any(
                roles.get(k) not in {"room_temperature", "outdoor_temperature"} for k in holds):
            raise ValueError("Only room and outdoor temperatures may use historical holds")
        result["hold_seconds"] = {k: _seconds(value, 7200) for k, value in holds.items()}
    return result



def discard_unmounted(profile, *timelines):
    """Keep commissioning tests and their carried states out of recent forecasts."""
    for target, rule in profile.get("history_rules", {}).get("windows", {}).items():
        mounted = utc(rule["until"])
        for spans in timelines:
            if target in spans:
                spans[target] = [s for s in spans[target]
                                 if s.start >= mounted and (s.measurement_at or s.start) >= mounted]
