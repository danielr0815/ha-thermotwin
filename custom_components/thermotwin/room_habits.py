"""Passive window behaviour. Only completed, observed intervals are training evidence."""

from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from math import exp, expm1, log, isfinite
from statistics import median
from zoneinfo import ZoneInfo

from .observe_quality import utc_text
from .recorder_merge import RECORDER_RAW, USABLE
from .room_gaps import command_value, span_overlaps
from .room_ventilation import AIR_HEAT_CAPACITY_WH_PER_M3_K, OUTDOOR_CO2_PPM

MIN = timedelta(minutes=1)
STEP = 15 * MIN
GOOD = USABLE | {RECORDER_RAW}
UNKNOWN = {"status": "unknown", "forecast": [], "windows": [], "source": "unknown"}


def _valid(s):
    return s.value is not None and isfinite(s.value) and s.origin == "observed" and s.quality in GOOD


def _at(rows, t):
    i = bisect_left(rows, t, key=lambda s: s.start)
    if i and rows[i - 1].end >= t and _valid(rows[i - 1]):
        return rows[i - 1].value
    return None


def _contacts(spans, zone, start, end):
    """Union within one air zone. An unknown pane breaks the evidence chain."""
    result = []
    for left, right, samples in span_overlaps(spans, zone["windows"], start, end):
        values = [command_value(s) if _valid(s) else None for s in samples]
        if all(v in (0, 1) for v in values):
            state = any(values)
            if result and result[-1][1:] == (left, state):
                left = result.pop()[0]
            result.append((left, right, state))
    return result


def _state(periods, at):
    i = bisect_left(periods, at, key=lambda p: p[0])
    if i and periods[i - 1][1] >= at:
        return periods[i - 1]
    return None


def _outdoor(config, spans, at):
    for field in ("outdoor", "fallback_outdoor"):
        value = _at(spans.get(config.get(field), ()), at)
        if value is not None:
            return value


def _features(config, spans, states, key, at):
    zone = config["zones"][key]
    gas = spans.get(zone.get("co2"), ())
    ppm = _at(gas, at)
    prev = _at(gas, at - 30 * MIN)
    level = (
        None
        if ppm is None
        else (int(ppm >= 1000) + int(ppm >= 1500), None if prev is None else ppm - prev > 100)
    )
    presence = config.get("shadow_joint", {}).get("presence", {})
    home = _at(spans.get(presence.get("state"), ()), at)
    sensors = [*presence.get("shared", ()), *presence.get("sensors", {}).get(key, ())]
    activity = []
    for entity in sensors:
        rows = spans.get(entity, ())
        if _at(rows, at) is not None:
            i = bisect_left(rows, at - 30 * MIN, key=lambda s: s.end)
            activity.append(
                any(
                    s.start < at and _valid(s) and s.value == 1
                    for s in rows[i : bisect_left(rows, at, key=lambda s: s.start)]
                )
            )
    active = any(activity) if activity else None
    opened = tuple(
        sorted(k for k, periods in states.items() if k != key and (s := _state(periods, at)) and s[2])
    )
    local = _state(states[key], at)
    recent = None
    if local and not local[2]:
        if at - local[0] >= 60 * MIN:
            recent = False
        elif any(b == local[0] and opened for a, b, opened in states[key]):
            recent = True
    return level, home, active, opened, recent


@dataclass(frozen=True)
class Episode:
    start: datetime
    duration: float
    peers: tuple
    outdoor: float | None
    exchange: float | None
    rate: float | None
    half: float | None
    order: tuple
    learned_until: datetime | None = None


def _episodes(config, spans, states, key, start, end):
    zone = config["zones"][key]
    indoor = spans.get(zone["indoor"], ())
    gas = spans.get(zone.get("co2"), ())
    periods = states[key]
    for previous, (a, b, opened), following in zip(periods, periods[1:], periods[2:]):
        if not (opened and previous[1] == a and following[0] == b and start <= a < end):
            continue
        duration = (b - a) / MIN
        # Only simultaneous openings form a group. A long local opening
        # can overlap two unrelated drafts at opposite ends of its duration.
        overlaps = [
            (k, x, y)
            for k, intervals in states.items()
            if k != key
            for x, y, on in intervals
            if on and x < b and y > a
        ]
        peers = {}
        for at in sorted({a, *(x for _, x, _ in overlaps if x > a)}):
            current = {k: (x - a) / MIN for k, x, y in overlaps if x <= at < y}
            if len(current) > len(peers):
                peers = current
        learned_until = b
        first, last = _at(gas, a), _at(gas, b)
        exchange = rate = half = None
        if first and last and first > last > OUTDOOR_CO2_PPM:
            exchange = log((first - OUTDOOR_CO2_PPM) / (last - OUTDOOR_CO2_PPM))
        before, after = _at(indoor, a), _at(indoor, b)
        outside = _outdoor(config, spans, a)
        if None not in (before, after, outside) and before > after > outside:
            # Effective cooling rate of the observed room, not air changes per hour.
            rate = log((before - outside) / (after - outside)) / duration
            values = []
            for minutes in (5, 15, 30, 60, 90, 120):
                t = b + minutes * MIN
                if t > following[1]:
                    break
                sample = _at(indoor, t)
                if sample is not None and after < sample < before:
                    learned_until = t
                    values.append(minutes * log(2) / log((before - after) / (before - sample)))
            if values:
                half = median(values)
        yield Episode(
            a,
            duration,
            tuple(sorted(peers)),
            outside,
            exchange,
            rate,
            half,
            tuple(sorted(peers.items())),
            learned_until,
        )


def collect(config, spans, start, end, timezone):
    """Extract derived examples from a block with context on both sides."""
    tz = ZoneInfo(timezone)
    states = {k: _contacts(spans, z, start - 180 * MIN, end + 180 * MIN) for k, z in config["zones"].items()}
    output = {}
    for key, periods in states.items():
        rows = []
        for i, (a, b, opened) in enumerate(periods):
            if opened:
                continue
            t = max(a, start)
            t += (-(t - t.replace(minute=0, second=0, microsecond=0))) % STEP
            while t < end and t < b:
                event = t + STEP >= b and i + 1 < len(periods) and periods[i + 1][0] == b and periods[i + 1][2]
                if t + STEP <= end and (event or t + STEP < b):
                    local = t.astimezone(tz)
                    rows.append(
                        (
                            t,
                            local.hour * 4 + local.minute // 15,
                            local.weekday() >= 5,
                            _features(config, spans, states, key, t),
                            bool(event),
                        )
                    )
                t += STEP
        output[key] = rows, list(_episodes(config, spans, states, key, start, end))
    return output


def _counts(rows, now, decay):
    totals = defaultdict(lambda: [0.0, 0.0])
    for t, slot, weekend, features, event in rows:
        weight = 2 ** (-(now - t).total_seconds() / (86400 * 28)) if decay else 1.0
        for key in [
            None,
            ("time", slot),
            ("day", slot, weekend),
            *((i, value) for i, value in enumerate(features) if value is not None),
        ]:
            pair = totals[key]
            pair[0] += weight * event
            pair[1] += weight
    return dict(totals)


def _hazard(table, slot, weekend, features, variant, lead=0):
    hits, total = table.get(None, (0, 0))
    base = (hits + 0.5) / (total + 1)
    risk = base
    if variant != "co2":
        for tag, suffix, strength in (("time", (), 12), ("day", (weekend,), 8)):
            a, b = 0.0, 0.0
            for offset in (-1, 0, 1):
                h, n = table.get((tag, (slot + offset) % 96, *suffix), (0, 0))
                a += h
                b += n
            risk = (a + strength * risk) / (b + strength)
    odds = risk / (1 - risk)
    for i, value in enumerate(features):
        if (
            value is None
            or (i > 0 and variant == "co2")
            or (i in (1, 2) and variant == "time")
            or (i == 3 and variant != "full")
        ):
            continue
        hits, n = table.get((i, value), (0, 0))
        p = (hits + 48 * base) / (n + 48)
        # Present context is increasingly uncertain further into the future.
        odds *= ((p / (1 - p)) / (base / (1 - base))) ** (2 ** (-lead / (2 if i in (2, 3, 4) else 8)))
    return odds / (1 + odds)


def _select(rows, events, now):
    """Replay daily challengers against the incumbent and its predecessor.

    A challenger uses only data before the comparison block. No tuning on
    that block after scoring. Rebuilding the same history reproduces rollback.
    """
    day = timedelta(days=1)
    first = rows[0][0]
    start = first.replace(hour=0, minute=0, second=0, microsecond=0) + 8 * day
    incumbent = previous = None
    physical = backup = None
    events = sorted(events, key=lambda e: e.start)
    tables = [{}, {}]
    index = 0
    while start + 3 * day <= now:
        end = start + 3 * day
        edge = bisect_left(rows, start - STEP, key=lambda r: r[0])
        last = bisect_left(rows, end - STEP, key=lambda r: r[0])
        for decay in (0, 1):
            totals = tables[decay]
            if decay:
                for pair in totals.values():
                    pair[0] *= 2 ** (-3 / 28)
                    pair[1] *= 2 ** (-3 / 28)
            for k, (a, b) in _counts(rows[index:edge], start, decay).items():
                pair = totals.setdefault(k, [0.0, 0.0])
                pair[0] += a
                pair[1] += b
        index = edge
        test = rows[bisect_left(rows, start, key=lambda r: r[0]) : last]
        prior = [e for e in events if e.start + (e.duration + 120) * MIN < start]
        checks = [e for e in events if start <= e.start and e.start + (e.duration + 120) * MIN < end]
        if len({r[0].date() for r in test}) >= 2 and edge:

            def risk(item):
                return sum((_hazard(item["table"], s, w, f, "full") - y) ** 2 for _, s, w, f, y in test)

            choices = [item for item in (incumbent, previous) if item is not None]
            for decay, table in enumerate(tables):
                choices.append(
                    dict(
                        table={k: tuple(v) for k, v in table.items()},
                        recent=bool(decay),
                        through=start,
                        checked=True,
                    )
                )
            winner = min(choices, key=risk)
            if winner is not incumbent:
                previous, incumbent = incumbent, winner
        # Compare completed episodes separately. Evidence for one parameter
        # cannot compensate for a deterioration of another.
        if prior and checks:
            if physical is None:
                physical = prior

            def errors(population):
                result = []
                for field in ("duration", "rate", "half", "exchange"):
                    predicted = _typical(population, field)
                    actual = [getattr(e, field) for e in checks if getattr(e, field) is not None]
                    if actual:
                        result.append(
                            sum(abs(predicted - y) for y in actual) if predicted is not None else float("inf")
                        )
                return result

            for candidate in (backup, prior):
                if candidate is None:
                    continue
                old, new = errors(physical), errors(candidate)
                if old != new and all(a <= b for a, b in zip(new, old, strict=True)):
                    backup, physical = physical, candidate
        start = end
    if incumbent is None:
        return dict(table=_counts(rows, now, False), events=events, recent=False, checked=False, through=now)
    return dict(incumbent, events=physical or events, checked=bool(physical))


def _recent_cooling(events, now):
    """Challenge the historical short-opening rate on two later, separate days.

    A rate is a slope of the log indoor/outdoor contrast. Compare the resulting
    fractional temperature loss for each actual duration, not raw slopes.
    No duration, CO2 or recovery parameter is promoted along with the rate.
    """
    day = timedelta(days=1)
    end = now.replace(hour=0, minute=0, second=0, microsecond=0)
    split = end - 2 * day
    short = [
        e for e in events if e.rate is not None and 0 < e.duration <= 30 and e.start + e.duration * MIN < end
    ]
    history = [e for e in short if e.start + e.duration * MIN < split]
    recent = [e for e in history if e.start >= split - 3 * day]
    if len(recent) < 4 or len(history) - len(recent) < 4:
        return None
    candidate = _typical(recent, "rate")
    reference = _typical(history, "rate")
    # A local response replaces a context-specific estimate only after a
    # pronounced shift. Small variations already belong to the regular fit.
    # This fast path only guards against excessive predicted cooling.
    # Stronger cooling still needs the ordinary multi-parameter qualification.
    if candidate >= reference / 2:
        return None
    checks = tuple(
        tuple(
            (e.duration, e.rate) for e in short if start <= e.start and e.start + e.duration * MIN < start + day
        )
        for start in (split, split + day)
    )
    if _better_rate(candidate, reference, checks):
        return candidate, checks
    return None


def _better_rate(candidate, reference, checks):
    """Require a win on both days, including against the rate for this particular scenario."""
    if reference is None or candidate >= reference:
        return False
    for samples in checks:

        def error(rate):
            return sum(abs(exp(-rate * minutes) - exp(-observed * minutes)) for minutes, observed in samples)

        if error(candidate) >= error(reference):
            return False
    return True


def _open_deficit(minutes, duration, contrast, prior, rate, half):
    """Concurrent heat replenishment and air exchange, referenced to pre-opening air.

    Fit the equilibrium to the observed fractional loss over the full duration.
    The relaxation rate must be at least as fast as either cooling or recovery.
    """
    relaxation = max(rate, log(2) / half)
    equilibrium = contrast * (-expm1(-rate * duration) / -expm1(-relaxation * duration))
    return prior + (equilibrium - prior) * -expm1(-relaxation * minutes)


def train(examples, now):
    """Select time weighting on later days, always retaining the stationary baseline."""
    result = {}
    for key, (rows, events) in examples.items():
        rows = sorted(r for r in rows if r[0] + STEP <= now)
        events = [
            replace(e, half=None, learned_until=None) if e.learned_until and e.learned_until > now else e
            for e in events
            if e.start + e.duration * MIN <= now
        ]
        if not rows:
            continue
        choice = _select(rows, events, now)
        # Contacts may predate the first trustworthy temperature pairing by
        # months. Keep the validated timing population intact, but retain
        # completed thermal observations for missing parameters separately.
        paired = [e for e in choice["events"] if e.rate and e.exchange and e.half]
        response = None
        if choice["checked"] and len({e.start.date() for e in paired}) >= 3:
            response = {field: _typical(paired, field) for field in ("duration", "rate", "exchange", "half")}
        result[key] = dict(choice, cutoff=now, short_rate=_recent_cooling(events, now),
                           completed=events, response=response)
    return result


def fit(config, spans, now, timezone="Europe/Berlin"):
    """Build the same model for offline replay. Discard all future observations."""
    past = {
        k: [replace(s, end=min(s.end, now)) for s in series if s.start < now] for k, series in spans.items()
    }
    start = min(
        (s.start for z in config["zones"].values() for w in z["windows"] for s in past.get(w, ())), default=now
    )
    return train(collect(config, past, start, now, timezone), now)


def _typical(events, field):
    values = [v for e in events if (v := getattr(e, field)) is not None]
    return median(values) if values else None


def _timing(model, features, now, zone, variant):
    table = model["table"]
    masses, windows = [], []
    survival = 1.0
    for i in range(96):
        stamp = now + i * STEP
        local = stamp.astimezone(zone)
        p = _hazard(table, local.hour * 4 + local.minute // 15, local.weekday() >= 5, features, variant, i)
        if i < 12:
            masses.append(p * survival)
            survival *= 1 - p
        elif i % 4 == 0:
            windows.append(dict(start=utc_text(stamp), probability=0.0))
        if i >= 12:
            # Conditional on starting the hour with the windows closed.
            windows[-1]["probability"] += (1 - windows[-1]["probability"]) * p

    def quantile(fraction):
        total = 0.0
        for i, p in enumerate(masses):
            total += p
            if total >= fraction * sum(masses):
                return i
        return 11

    peak = masses.index(max(masses))
    return dict(
        probability_1h=min(1.0, sum(masses[:4])),
        probability_3h=min(1.0, sum(masses)),
        start=utc_text(now + peak * STEP + STEP / 2),
        earliest=utc_text(now + min(peak, quantile(0.1)) * STEP),
        latest=utc_text(now + (1 + max(peak, quantile(0.9))) * STEP),
        windows=sorted(sorted(windows, key=lambda w: -w["probability"])[:3], key=lambda w: w["start"]),
    )


def predict(model, config, spans, now, key, forecast, timezone="Europe/Berlin", variant="full"):
    """Two conditional paths, never a probability-weighted change to SHADOW."""
    entry = model.get(key)
    if not entry or entry["cutoff"] > now or not forecast or not config["zones"][key]["windows"]:
        return dict(UNKNOWN)
    zone = config["zones"][key]
    states = {k: _contacts(spans, z, now - 720 * MIN, now) for k, z in config["zones"].items()}
    periods = states[key]
    if not periods or periods[-1][1] != now:
        return dict(UNKNOWN)
    left, _, opened = periods[-1]
    features = _features(config, spans, states, key, now)
    when = _timing(entry, features, now, ZoneInfo(timezone), variant)
    if opened:
        when.update(start=utc_text(now), earliest=None, latest=None, probability_1h=1.0, probability_3h=1.0)
    lead = (datetime.fromisoformat(when["start"]) - now) / MIN
    local = entry["events"]
    pooled = [
        e
        for item in model.values()
        if item["cutoff"] <= now and (item["checked"] or not entry["checked"])
        for e in item["events"]
    ]
    result = dict(
        when,
        status="open" if opened else "expected",
        events=len(local),
        forecast=[],
        source="zone" if local else "pooled" if pooled else "unknown",
        recent=entry["recent"],
        provisional=not entry["checked"],
        recovering=False,
        zones=[key],
    )
    if not pooled:
        return result
    at = (now + lead * MIN).astimezone(ZoneInfo(timezone))

    def similar(e):
        diff = abs(e.start.astimezone(at.tzinfo).hour - at.hour)
        return min(diff, 24 - diff) <= 1

    events = local or pooled
    nearby = [e for e in events if similar(e)]
    if len(nearby) >= 4:
        events = nearby
    if variant == "full" and local:
        peers = Counter(e.peers for e in events)
        actual = set(features[3]) if lead < 15 else set()
        groups = [p for p in peers if actual.intersection(p)] or list(peers)
        group = max(groups, key=peers.get)
        if peers[group] >= 3:
            events = [e for e in events if e.peers == group]
            result["zones"] += list(group)
            result["lags_min"] = {k: median(dict(e.order)[k] for e in events) for k in group}
    outside = _outdoor(config, spans, now)
    if outside is not None:
        weather = [e for e in events if e.outdoor is not None and abs(e.outdoor - outside) <= 5]
        if len(weather) >= 4:
            events = weather
    if opened and (len(periods) < 2 or periods[-2][1] != left):
        return result
    elapsed = (now - left) / MIN if opened else 0
    # Right-censored ongoing openings cannot be assigned a second full duration.
    survivors = [e for e in events if e.duration > elapsed]
    if opened and not survivors:
        survivors = [e for e in local if e.duration > elapsed]
        if not survivors:
            return result
    duration = _typical(survivors, "duration") - elapsed
    # Match the cooling rate to comparable durations. Brief drafts and
    # multi-hour openings have different exchange and replenishment.
    similar_duration = [
        e for e in survivors if 0.5 * (duration + elapsed) <= e.duration <= 2 * (duration + elapsed)
    ]
    events = similar_duration if len(similar_duration) >= 3 else survivors
    result["duration_min"] = duration

    total = duration + elapsed
    completed = entry.get("completed", local)

    def comparable_duration(e):
        return 0.5 * total <= e.duration <= 2 * total and (e.duration > 30) == (total > 30)

    compatible = [e for e in completed if comparable_duration(e)]
    result["paired_events"] = sum(e.rate is not None for e in compatible)

    def estimate(field):
        for data in (events, local, compatible, pooled):
            value = _typical(data, field)
            if value is not None:
                if data is compatible:
                    result.update(provisional=True, supplementary=True)
                if data is pooled:
                    result["source"] = "pooled"
                return value

    rate, half, exchange = estimate("rate"), estimate("half"), estimate("exchange")
    if duration + elapsed > 30:
        comparable = [e for e in (local or pooled) if comparable_duration(e)]
        # No extrapolation of an isolated long episode.
        if sum(e.rate is not None for e in comparable) < 3:
            if result["paired_events"] < 3:
                return result
            comparable = compatible
            result.update(provisional=True, supplementary=True)
        rate = _typical(comparable, "rate")
        exchange = _typical(comparable, "exchange")
    elif not opened and (adaptation := entry.get("short_rate")):
        candidate, checks = adaptation
        if _better_rate(candidate, rate, checks):
            rate = candidate
            result["recent_cooling"] = True
    if half is None:
        half = 60.0
        result["assumed_recovery"] = True
    half = min(480.0, max(5.0, half))
    result["recovery_min"] = half * log(10) / log(2)
    if outside is None:
        result["missing"] = "outdoor"
        return result
    if rate is None:
        # A profile drop is a temperature difference at a reference duration,
        # not an air exchange or an inferred rate at today's outdoor temperature.
        profile = zone.get("ventilation") or {}
        drop, reference = profile.get("drop_k"), profile.get("duration_min")
        if not (drop and drop > 0 and reference and reference > 0 and total <= 30):
            result["missing"] = "cooling"
            return result
        result.update(provisional=True, profile_drop=True)
        if profile.get("drop_source") == "pooled":
            result["source"] = "pooled"
    # Current sensor anchor. Only a proven opening can supply a prior deficit.
    current = forecast[0][1]
    prior = 0.0
    index = -1 if opened else -2
    if (
        len(periods) >= 1 - index
        and periods[index - 1][1] == periods[index][0]
        and (opened or (periods[index][1] == left and now - left <= 120 * MIN))
    ):
        before = _at(spans.get(zone["indoor"], ()), periods[index][0])
        if before is not None:
            prior = max(0.0, before - current)
            result["recovering"] = not opened and prior > 0
    baseline = []
    for stamp, value in forecast:
        minute = (datetime.fromisoformat(stamp) - now) / MIN
        baseline.append([stamp, value + prior * (1 - 2 ** (-minute / half))])
    result["baseline"] = baseline
    points = [((datetime.fromisoformat(t) - now) / MIN, v) for t, v in baseline]
    initial = next(
        (
            x + (y - x) * (lead - a) / (b - a)
            for (a, x), (b, y) in zip(points, points[1:])
            if a <= lead <= b and b > a
        ),
        current,
    )
    delta = max(0.0, initial - outside)

    def deficit(minutes):
        if rate is None:
            initial_loss = min(delta + (prior if opened else 0), drop)
            extra = initial_loss * (min(total, reference, elapsed + minutes) - min(elapsed, reference)) / reference
            return (prior if opened else 0) + min(delta, extra)
        if opened and duration + elapsed > 30:
            return _open_deficit(minutes, duration + elapsed, delta + prior, prior, rate, half)
        return (prior if opened else 0.0) + delta * -expm1(-rate * minutes)

    result["drop_k"] = max(0.0, deficit(duration) - (prior if opened else 0.0))
    if exchange is not None:
        if opened:
            exchange *= duration / (duration + elapsed)
        loss = AIR_HEAT_CAPACITY_WH_PER_M3_K * zone["area_m2"] * zone["height_m"] * exchange * delta
        result.update(loss_wh=loss, expected_wh=loss * when["probability_3h"])
    # Plot actual knots at opening and closing even for short ventilation.
    knots = [lead, lead + duration]
    if rate is None and elapsed < reference < total:
        knots.append(lead + reference - elapsed)
    for m in knots:
        for (a, x), (b, y) in zip(points, points[1:]):
            if a < m < b:
                points.append((m, x + (y - x) * (m - a) / (b - a)))
                points.sort()
                break
    closing_gap = None
    for m, base in points:
        minutes = max(0.0, m - lead)
        remaining = 2 ** (-max(0.0, minutes - duration) / half)
        # The close-now baseline already contains the recovery of the observed deficit.
        close_now = prior * 2 ** (-minutes / half) if opened else 0.0
        difference = deficit(min(minutes, duration)) * remaining - close_now
        if rate is None:
            # Profile drops are absolute. Constrain them against the evolving
            # baseline and decay only the deficit actually reached at closure.
            available = max(0.0, base - outside)
            if closing_gap is None:
                difference = min(available, difference)
                if m >= lead + duration:
                    closing_gap = difference
                    result["drop_k"] = max(0.0, difference + close_now - (prior if opened else 0.0))
            else:
                difference = min(available, closing_gap * remaining)
        result["forecast"].append([utc_text(now + m * MIN), base - difference])
    return result
