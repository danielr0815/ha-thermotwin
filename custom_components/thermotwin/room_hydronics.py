"""Causal heat corrections for passive rolling plans, never an actuator input."""

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import timedelta
from math import isfinite

from .recorder_merge import RECORDER_RAW
from .room_gaps import FLOW_SETTLE, command_value, span_overlaps
from .room_thermal import REFERENCE_K

_HOUR = timedelta(hours=1)
_MINUTE = timedelta(minutes=1)
# A commissioning landmark, not a measured stroke or a slab thermometer.
_MINIMUM_WINDOW = 15 * _MINUTE
_RECOVERY_WINDOW = 45 * _MINUTE
_DROP_K = 0.5
_RISE_K = 1.0


@dataclass
class Feedback:
    """Only the measured difference from the proxy, partitioned at UTC hours."""

    report: dict = field(default_factory=lambda: dict(
        status="uncertain", minimum_c=None, rise_k=None, start_offset_k=None,
        spread_k=None, observed_minutes=0., estimated_wh=0., adjustment_wh=0.,
    ))
    completed: dict = field(default_factory=lambda: defaultdict(float))
    elapsed: list = field(default_factory=list)
    landmark: tuple | None = None
    starts: list = field(default_factory=list)
    intervals: list = field(default_factory=list)

    def integrate(self, left, right, spread, flow, hour):
        left = max(left, hour - 12 * _HOUR)
        while left < right:
            start = left.replace(minute=0, second=0, microsecond=0)
            end = min(right, start + _HOUR)
            duration = (end - left) / _HOUR
            scale = 1.163 * flow * duration
            delta = scale * (spread - REFERENCE_K)
            self.report["observed_minutes"] += 60 * duration
            self.report["estimated_wh"] += scale * spread
            self.report["adjustment_wh"] += delta
            if start == hour:
                self.elapsed.append(((left - hour) / _HOUR, (end - hour) / _HOUR,
                                     (spread - REFERENCE_K) / REFERENCE_K))
            else:
                self.completed[start] += delta
            left = end


def _observed(span):
    return (span.origin == "observed" and span.end_value is None and span.value is not None
            and isfinite(span.value) and span.quality in {RECORDER_RAW, "recorded", "measured", "confirmed", "held"})


def _degrees(span):
    return _observed(span) and span.unit == "°C"


def _chronological(samples):
    """A reconnect can replay a value older than the last actual measurement."""
    latest = value = None
    for s in samples:
        if not _degrees(s):
            continue
        at = s.measurement_at or s.start
        if at > s.start:
            continue
        if latest is not None and (at < latest or at == latest and s.value != value):
            continue
        latest, value = at, s.value
        yield s


def start_air(samples, start, periods=None):
    """Use only the last chronological state in the SHADOW indoor range."""
    for s in _chronological(samples):
        if s.start < start <= s.end and 5 <= s.value <= 35:
            if periods is None or any(a <= (s.measurement_at or s.start) < start <= b for a, b in periods):
                return s.value
    return None


def _command_spans(samples):
    """A later snapshot cannot date a changed command at its arrival time."""
    latest = value = None
    for s in samples:
        at = s.measurement_at or s.start
        current = command_value(s) if _observed(s) else None
        if current is None or at > s.start or (latest is not None and (
                at < latest or current != value and (at == latest or at < s.start))):
            continue
        latest, value = at, current
        yield s


def _commands(spans, pump, valves, start, now):
    """Classify actual simultaneous requests, not independent hourly averages."""
    observed = {k: list(_command_spans(spans.get(k, ()))) for k in [pump, *valves]}
    for left, right, samples in span_overlaps(observed, [pump, *valves], start, now):
        values = [command_value(s) if _observed(s) else None for s in samples]
        if None in values:
            continue
        p, *states = values
        parallel = sum(v > 0 for v in states) > 1
        yield left, right, {
            k: ("inactive" if not p or not v else "partial" if p < 1 or v < 1
                else "parallel" if parallel else "solo")
            for k, v in zip(valves, states, strict=True)
        }


def _runs(commands, valve, now, report):
    """Require a known joint off → solo edge. Never restart inside a data gap."""
    cursor = previous = start = None
    for left, right, states in commands:
        status = states[valve]
        if start is not None and (cursor != left or status != "solo"):
            yield start, cursor
            start = None
        if status == "solo" and left == cursor and previous == "inactive":
            start = left
        cursor, previous = right, status
    if cursor == now and previous != "solo":
        report["status"] = previous
    if start is not None:
        yield start, cursor


def _recoveries(returns, start, end):
    """Keep earlier credit but require a new rise after a deeper startup low."""
    first = minimum = cursor = recovered = None
    for s in returns:
        measured = s.measurement_at or s.start
        if measured < start:
            continue
        if s.start >= end:
            break
        if recovered is not None:
            if measured >= start + _MINIMUM_WINDOW:
                break
            if not 10 <= s.value < minimum:
                continue
            yield minimum, recovered, s.start
            recovered = None
            cursor = s.start
        if s.start >= start + _RECOVERY_WINDOW:
            break
        if not 10 <= s.value < 60:
            first = None
            continue
        if first is None or s.start != cursor:
            if measured >= start + _MINIMUM_WINDOW:
                break
            first = minimum = s.value
        cursor = s.end
        if s.value < minimum:
            if measured >= start + _MINIMUM_WINDOW:
                break
            minimum = s.value
        if first - minimum >= _DROP_K and s.value - minimum >= _RISE_K:
            recovered = s.start
    if recovered is not None:
        yield minimum, recovered, end


def _measure(result, spans, supply, path, indoor, start, end, hour, now, settle, *, track_slab, air_periods):
    back = path["return_sensor"]
    report = result.report
    if end == now:
        report["status"] = "settling" if now < start + _RECOVERY_WINDOW else "uncertain"
    for minimum, recovered, stop in _recoveries(spans.get(back, ()), start, end):
        if stop == now:
            air = start_air(spans.get(indoor, ()), start, air_periods)
            report.update(minimum_c=minimum, start_offset_k=None if air is None else minimum - air)
        ready = max(start + settle, recovered)
        if ready >= stop:
            continue
        if stop == now:
            report["status"] = "missing_temperature"
        for left, right, (flow, ret) in span_overlaps(spans, [supply, back], ready, stop):
            if (flow.measurement_at or flow.start) < start or ret.start < recovered:
                continue
            spread = flow.value - ret.value
            if not (minimum <= ret.value < flow.value <= 60 and 2 <= spread <= 40):
                continue
            if path["flow_lph"]:
                result.integrate(left, right, spread, path["flow_lph"], hour)
            if track_slab:
                result.intervals.append((left, right, spread))
                confirmed = max(left, start + _MINIMUM_WINDOW)
                if stop == end and confirmed < right and (not result.landmark or result.landmark[0] != start):
                    result.landmark = (start, confirmed, minimum)
                    result.starts.append(result.landmark)
            if right == now:
                report.update(status="active", spread_k=spread, rise_k=ret.value - minimum)


def feedback(config, spans, hour, now, bounds=None, *, learning=False, observer=False):
    """Analyse original spans once for all zones. Rebuilt gaps are not flow evidence."""
    circuits = config["circuits"]
    settings = config["shadow_joint"].get("stability", {})
    settle = max(FLOW_SETTLE, settings.get("opening_minutes", 0) * _MINUTE,
                 settings.get("closing_minutes", 0) * _MINUTE)
    pump, supply = config["pump"], config["supply"]
    valves = sorted({c["valve"] for c in circuits.values()})
    counts = Counter(c["return_sensor"] for c in circuits.values())
    commands = list(_commands(spans, pump, valves, hour - 13 * _HOUR, now))
    temperatures = {key: list(_chronological(spans.get(key, ()))) for key in counts.keys() | {supply}}
    observed = spans | temperatures
    results = {}
    for zone in config["zones"].values():
        for key in zone["shadow"]["groups"]:
            path = circuits[key]
            result = results[key] = Feedback()
            back = path["return_sensor"]
            # A confirmed temperature minimum needs no flow calibration. The
            # actual heat correction still requires a known reference flow.
            if not supply or not back or path["shared"] or counts[back] != 1 or (
                    not learning and not path["flow_lph"]):
                result.report["status"] = "unsupported"
                continue
            for start, end in _runs(commands, path["valve"], now, result.report):
                # If a binding changed during a run, the physical identity of its
                # signal on the other side of the change is no longer established.
                if bounds is not None:
                    end = min(end, *(next((b for a, b in bounds.get(e, ()) if a < start < b), start)
                                     for e in [pump, *valves, supply, back]))
                if start < end and end > hour - 12 * _HOUR:
                    _measure(result, observed, supply, path, zone["indoor"], start, end, hour, now, settle,
                             track_slab=observer or key in config["shadow_joint"].get("slab_feedback", {}),
                             air_periods=bounds.get(zone["indoor"], ()) if bounds is not None else None)
    return results


def replace_reference(heat, observations, start):
    """An hour already using actual spread must never receive a second credit."""
    for group, result in observations.items():
        if group in heat and start in result.completed:
            watts, settled, duty = heat[group]
            if not settled:
                heat[group] = watts + result.completed[start], False, duty


def elapsed_pulses(state, groups):
    """Extra signed contribution only where the original pulse was fully open."""
    for group, segments in state.get("spread_segments", {}).items():
        gain = groups[group]["gain_k_per_h"]
        for left, right, delta in segments:
            yield left, right, gain * delta
