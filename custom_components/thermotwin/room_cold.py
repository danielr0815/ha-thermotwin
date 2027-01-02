"""One-way, per-circuit learning from earlier passive cold starts only."""

from datetime import timedelta
from hashlib import sha256
import json
from math import fsum
import re

from . import room_hydronics as hydro
from .observe_quality import utc, utc_text
from .room_gaps import SHORT_GAP, command_value, span_overlaps
from .room_slab import _closed

HOUR = timedelta(hours=1)
# Keep the last 12 hours in reserve for already active observations.
RETENTION = timedelta(days=365) - 12 * HOUR
LIMIT = 32
# Screening assumptions, not measured thermal constants. A sub-second
# equivalent switch transient is far shorter than an actuator stroke.
_MAX_TRANSIENT_SECONDS = 1.
_MAX_START_DELAY = timedelta(minutes=45)


def enabled(profile):
    return bool((profile or {}).get("shadow_joint", {}).get("learn_cold_reference"))


def measurements(config, zone, group):
    circuits = config["circuits"]
    return {config["pump"], config["supply"], circuits[group]["return_sensor"], zone["indoor"],
            *zone["windows"], *(c["valve"] for c in circuits.values())}


def _signal(binding):
    # LiveObserver's initial binding omits the store's default version.
    return [binding.get("config_version", 1), *(binding.get(f) for f in (
        "signal_id", "entity_id", "registry_id", "kind", "max_age_seconds"))]


def _active(binding, at):
    return binding.get("effective_from") is None or utc(binding["effective_from"]) <= at


def identity(config, zone, group, selected):
    """Match the physical observation, independently of schedules and learned gains."""
    keys = measurements(config, zone, group)
    if not keys <= selected.keys():
        return None
    signals = {k: _signal(selected[k]) for k in keys}
    paths = {k: (config["circuits"][k]["valve"], p["meters"]) for k, p in zone["paths"].items()}
    data = [1, group, config["circuits"][group]["return_sensor"], zone["indoor"], paths, signals,
            config["pump"], config["supply"], sorted(zone["windows"])]
    windows = config.get("history_rules", {}).get("windows", {})
    mounted = {key: windows[key]["until"] for key in zone["windows"] if key in windows}
    if mounted:
        data.append(mounted)
    return sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def _outside(config, selected, spans, at, bounds):
    for source, key in (("primary", config["outdoor"]), ("fallback", config.get("fallback_outdoor"))):
        if key not in selected:
            continue
        for s in hydro._chronological(spans.get(key, ())):
            measured = s.measurement_at or s.start
            # Always inside the 13 h report, even near expiry of the 12 h landmark.
            if (at - HOUR <= measured <= s.start < at <= s.end and -60 <= s.value <= 60
                    and _active(selected[key], measured)
                    and any(a <= measured < at <= b for a, b in bounds.get(key, ()))):
                return s.value, source, sha256(json.dumps(_signal(selected[key])).encode()).hexdigest()
    return None, None, None


def _quiet_commands(spans, start):
    """Only bridge a bounded off → off outage strictly before the real start edge."""
    raw = list(hydro._command_spans(spans))
    before = {s.end for s in raw if command_value(s) == 0}
    after = {s.start for s in raw if command_value(s) == 0}
    gaps = [s for s in spans if s.origin == "estimated" and s.quality == "shadow_reconstructed"
            and s.start in before and s.end in after and s.end < start and s.end - s.start <= SHORT_GAP
            and s.value == 0 and s.end_value is None]
    return sorted(raw + gaps, key=lambda span: span.start)


def _quiet(config, zone, spans, start):
    """Return whether gaps were bridged, or None for unproven zone-wide rest."""
    valves = {config["circuits"][k]["valve"] for k in zone["paths"]}
    keys = [config["pump"], *sorted(valves)]
    raw = {k: _quiet_commands(spans.get(k, ()), start) for k in keys}
    cursor = start - 12 * HOUR
    exposure = 0.
    bridged = False
    for left, right, samples in span_overlaps(raw, keys, cursor, start):
        if left != cursor:
            return None
        bridged |= any(s.origin == "estimated" for s in samples)
        pump, *demands = map(command_value, samples)
        exposure += pump * fsum(demands) * (right - left).total_seconds()
        if exposure > _MAX_TRANSIENT_SECONDS:
            return None
        cursor = right
    return bridged if cursor == start else None


def observations(config, selected, spans, bounds, cutoff, *, quiet_spans=None):
    """Extract derived offsets from one past 24 h snapshot, without writing it."""
    if not enabled(config):
        return []
    cutoff = utc(cutoff)
    hour = cutoff.replace(minute=0, second=0, microsecond=0)
    values = hydro.feedback(config, spans, hour, cutoff, bounds, learning=True)
    records = []
    for zone in config["zones"].values():
        for group in zone["shadow"]["groups"]:
            if group not in config["shadow_joint"]["slab_feedback"]:
                continue
            signature = identity(config, zone, group, selected)
            if not signature:
                continue
            for start, confirmed, minimum in values[group].starts:
                if not cutoff - 12 * HOUR <= start <= cutoff - _MAX_START_DELAY:
                    continue
                if any(not _active(selected[k], start - 12 * HOUR) or
                       not any(a <= start - 12 * HOUR and cutoff <= b for a, b in bounds.get(k, ()))
                       for k in measurements(config, zone, group)):
                    continue
                air = hydro.start_air(spans.get(zone["indoor"], ()), start, bounds[zone["indoor"]])
                prehistory = quiet_spans or spans
                if air is None or not _closed(prehistory, zone["windows"], start, confirmed):
                    continue
                bridged = _quiet(config, zone, prehistory, start)
                if bridged is None:
                    continue
                bridged |= any(s.origin == "estimated" and s.end > start - HOUR and s.start < start
                               for k in zone["windows"] for s in prehistory[k])
                outdoor, source, outdoor_id = _outside(config, selected, spans, start, bounds)
                records.append(dict(group=group, identity=signature, start=utc_text(start),
                                    learned_at=utc_text(cutoff), offset_k=minimum - air,
                                    bridged=bridged, outdoor_c=outdoor, source=source, outdoor_id=outdoor_id))
    return records


def valid(row):
    """Validate persisted derived values, including those from an older backup."""
    if not isinstance(row, dict) or set(row) != {
        "group", "identity", "start", "learned_at", "offset_k", "outdoor_c", "source", "outdoor_id", "bridged",
    }:
        return False
    try:
        air, offset, source = row["outdoor_c"], row["offset_k"], row["source"]
        return bool(
            re.fullmatch(r"[a-z0-9_]{1,48}", row["group"])
            and re.fullmatch(r"[0-9a-f]{64}", row["identity"])
            and type(offset) in (float, int) and -25 <= offset <= 55
            and type(row["bridged"]) is bool
            and ((air is None and source is None and row["outdoor_id"] is None) or (
                type(air) in (float, int) and -60 <= air <= 60 and source in ("primary", "fallback")
                and re.fullmatch(r"[0-9a-f]{64}", row["outdoor_id"])))
            and all(isinstance(row[k], str) and utc_text(utc(row[k])) == row[k] for k in ("start", "learned_at"))
            and _MAX_START_DELAY <= utc(row["learned_at"]) - utc(row["start"]) <= 12 * HOUR
        )
    except (TypeError, ValueError, OverflowError, AttributeError):
        return False


def _location(rows, prior, at, outdoor, source, outdoor_id):
    """Robust local level. Shrink sparse evidence towards one profile observation."""
    weighted = []
    for r in rows:
        days = (at - utc(r["start"])).total_seconds() / 86400
        weight = 2 ** (-days / 90)
        if r["bridged"]:
            weight *= .5
        if outdoor is not None:
            weight *= (1 / (1 + abs(outdoor - r["outdoor_c"]) / 5)
                       if source == r["source"] and outdoor_id == r["outdoor_id"] else .5)
        weighted.append((r["offset_k"], weight))
    total = fsum(w for _, w in weighted)
    cumulative = 0.
    for value, weight in sorted(weighted):
        cumulative += weight
        if cumulative >= total / 2:
            return (prior + total * value) / (1 + total)
    return prior


def references(config, zone, selected, feedback, observed, bounds, now, samples, *, retention=RETENTION):
    """Freeze each reference before its own start, including after switch-off."""
    settings = config["shadow_joint"]["slab_feedback"]
    result = {}
    for group in zone["shadow"]["groups"]:
        if group not in settings:
            continue
        landmark = feedback[group].landmark
        at = landmark[0] if landmark and now - landmark[0] < 12 * HOUR else now
        signature = identity(config, zone, group, selected)
        unique = {}
        for r in samples:
            if not valid(r) or r["group"] != group or r["identity"] != signature:
                continue
            if at - retention <= utc(r["start"]) and utc(r["learned_at"]) < at:
                unique.setdefault(r["start"], r)
        rows = sorted(unique.values(), key=lambda r: utc(r["start"]))[-LIMIT:]
        prior = settings[group]["offset_k"]
        weather = _outside(config, selected, observed, at, bounds)
        reference = _location(rows, prior, at, *weather)
        result[group] = dict(status="learned" if rows else "fixed", count=len(rows),
                             bridged_count=sum(r["bridged"] for r in rows),
                             reference_k=reference, last_at=rows[-1]["start"] if rows else None)
    return result
