"""Read-only, per-zone comparison of daily temperature bands and heat pulses."""

from datetime import datetime, timedelta, timezone
from math import ceil, expm1, isfinite, log
from zoneinfo import ZoneInfo

from . import room_timeline
from .comfort import comfort_ceiling
from .observe_quality import utc_text
from .room_shadow import HORIZONS, response_hours

_HOURS = tuple(range(1, 25))
_QUARTER = timedelta(minutes=15)
# Time invariance means the 96 translated 15-minute responses need only one table.
_LAGS = tuple(response_hours(0, .25, q / 4) for q in range(97))
_WEIGHTS = tuple(tuple(_LAGS[max(0, h * 4 - q)] for h in _HOURS) for q in range(96))


def hourly_baseline(baseline):
    """Interpolate target-hour means, without extrapolating beyond hour 24."""
    result = []
    for left, right in zip(HORIZONS, HORIZONS[1:]):
        for h in range(int(left), int(right)):
            w = (h - int(left)) / (int(right) - int(left))
            result.append(baseline[left] + w * (baseline[right] - baseline[left]))
    return result + [baseline["24"]]


def _band(periods, local):
    from .comfort import WeeklyPeriods

    if isinstance(periods, WeeklyPeriods):
        return periods.at(local)
    period = next((p for p in reversed(periods) if p["hour"] <= local.hour), periods[-1])
    # Grace and periods follow the wall clock, including repeated local hours.
    due = (local.hour - period["hour"]) % 24 >= period["grace_hours"]
    return period, due


def _opening(hour, vent):
    """Integrate one conditional dip and recovery. Energy is reported separately."""
    status = vent["status"]
    if status not in ("expected", "due"):
        return status, None, None, None
    start = datetime.fromisoformat(vent["threshold_at"]).astimezone(timezone.utc)
    duration, drop, recovery = (vent[k] for k in ("duration_min", "drop_k", "recovery_k"))
    close = start + timedelta(minutes=duration) if duration else None
    if None in (duration, drop, recovery) or drop <= 0 or recovery < 0:
        return "unquantified", start, close, None
    recovery = min(recovery, drop)
    length = duration / 60
    offset = (start - hour).total_seconds() / 3600

    def integral(t):
        # Linear decrease to closure, measured one-hour recovery, then slow decay.
        elapsed = max(0, t - offset)
        opened = min(elapsed, length)
        recovering = min(1, max(0, elapsed - length))
        tail = max(0, elapsed - length - 1)
        rate = log(2) / 12
        return (drop * opened**2 / (2 * length)
                + drop * recovering - recovery * recovering**2 / 2
                - (drop - recovery) * expm1(-rate * tail) / rate)

    losses = [max(0, integral(h) - integral(h - 1)) for h in _HOURS]
    return status, start, close, losses


def _select(base, bands, losses, slots, groups, timeline=None):
    """Bounded greedy search. Cover minima first, then due nominal targets.

    At each deadline prefer effective pulses. For an equal useful contribution
    take the smaller surplus, then the later pulse. A rejected slot cannot gain
    headroom as all contributions are nonnegative.
    """
    dry = base.copy()
    ceiling = [max(comfort_ceiling(b["maximum_c"]), v) for (b, _), v in zip(bands, base)]
    weights_by_slot = _WEIGHTS
    order = range(24)
    if timeline:
        weights_by_slot = timeline.weights(_WEIGHTS)
        order = [i for _, i in timeline.checks()]
        dry.extend(timeline.base)
        ceiling.extend(max(cap, v) for cap, v in zip(timeline.caps, timeline.base, strict=True))
        bands = bands + [(goals, isfinite(goals["nominal_c"])) for goals in timeline.bands]
        losses = losses + timeline.loss
    gains = sorted({(g["gain_k_per_h"], name) for name, g in groups.items() if g["gain_k_per_h"] > 0})
    chosen = {}
    for goal in ("minimum_c", "nominal_c"):
        for i in order:
            band, due = bands[i]
            if goal == "nominal_c" and not due:
                continue
            target = band[goal] + losses[i]
            while dry[i] < target:
                best = None
                for slot in tuple(slots):
                    weights = weights_by_slot[slot]
                    if not weights[i]:
                        continue
                    # Respect every later maximum even if the opening is skipped.
                    feasible = False
                    for gain, name in reversed(gains):
                        if all(v + gain * w <= limit for v, w, limit in zip(dry, weights, ceiling)):
                            feasible = True
                            effect = gain * weights[i]
                            candidate = (min(target - dry[i], effect), -effect, slot, name, gain)
                            if best is None or candidate > best:
                                best = candidate
                            if effect <= target - dry[i]:
                                break
                    if not feasible:
                        slots.remove(slot)
                if best is None:
                    break
                _, _, slot, name, gain = best
                chosen[slot] = name
                slots.remove(slot)
                dry = [v + gain * w for v, w in zip(dry, weights_by_slot[slot])]
    return dry, chosen


def _intervals(hour, chosen):
    intervals = []
    for q, name in sorted(chosen.items()):
        start = hour + q * _QUARTER
        if not intervals or intervals[-1]["group"] != name or intervals[-1]["end"] != utc_text(start):
            intervals.append(dict(group=name, start=utc_text(start)))
        intervals[-1]["end"] = utc_text(start + _QUARTER)
    return intervals


def heat_plan(*, schedule, baseline, groups, hour, now, ventilation, hourly=None, indoor=None):
    """Build a provisional 24-hour scenario. No persistence or actuator targets."""
    hour, now = hour.astimezone(timezone.utc), now.astimezone(timezone.utc)
    base = hourly_baseline(baseline) if hourly is None else hourly
    if not all(map(isfinite, base)) or not hour <= now < hour + timedelta(hours=1):
        return None
    tz = ZoneInfo(schedule["timezone"])
    ends = [hour + timedelta(hours=h) for h in _HOURS]
    bands = [_band(schedule["periods"], end.astimezone(tz)) for end in ends]
    status, start, close, loss = _opening(hour, ventilation)
    available = {q for q in range(ceil((now - hour) / _QUARTER), 96)
                 if close is None or hour + q * _QUARTER >= close or hour + (q + 1) * _QUARTER <= start}
    timeline = room_timeline.build(schedule, hour, now, base, indoor, ventilation, start, close, loss)
    dry, chosen = _select(base, bands, loss or [0] * 24, available, groups, timeline)
    rows = []
    for i, (band, due) in enumerate(bands):
        low = dry[i] - loss[i] if loss is not None else dry[i]
        rows.append(dict(
            end=utc_text(ends[i]), minimum_c=band["minimum_c"], nominal_c=band["nominal_c"],
            maximum_c=band["maximum_c"], nominal_due=due, baseline_c=base[i], dry_c=dry[i],
            vented_c=low if loss is not None else None, min_gap_k=max(0, band["minimum_c"] - low),
            nominal_gap_k=max(0, band["nominal_c"] - low) if due else 0,
            max_excess_k=max(0, dry[i] - comfort_ceiling(band["maximum_c"])),
        ))
    return dict(anchor=utc_text(hour), timezone=schedule["timezone"], ventilation=status,
                opening_at=utc_text(start) if start else None, loss_wh=ventilation.get("loss_wh"),
                intervals=_intervals(hour, chosen), rows=rows, **(timeline.report(dry) if timeline else {}))
