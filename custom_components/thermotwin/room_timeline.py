"""Minute-resolved comfort boundaries for a model trained on hourly means.

The dry reference is linear between the current reading and subsequent
hourly midpoints. Evaluate the physical pulse kernel at each knot, including
both limits of each program interval, never at the next rounded hour. Between
knots the displayed deficits are piecewise-linear estimates, not readings.
"""

from datetime import timedelta
from functools import lru_cache
from itertools import pairwise
from math import fsum

from .comfort import WeeklyPeriods, comfort_ceiling
from .observe_quality import utc_text
from .room_shadow import instantaneous_response

HOUR = timedelta(hours=1)
DAY = 24 * HOUR


def point_baseline(hourly, indoor, elapsed, due):
    """Approximate the dry baseline with the current reading and hourly midpoints."""
    left, start = indoor, elapsed
    for i, right in enumerate(hourly):
        end = i + .5
        if end <= elapsed:
            continue
        if due <= end:
            return left + (right - left) * (due - start) / (end - start)
        left, start = right, end
    return left


@lru_cache(maxsize=8192)
def _response(seconds):
    return instantaneous_response(0, .25, seconds / 3600)


def _cooling(at, vent, opening, close):
    if close is None or at <= opening:
        return 0.
    drop = vent["drop_k"]
    if at < close:
        return drop * ((at - opening) / (close - opening))
    elapsed = (at - close) / HOUR
    return (drop - min(drop, vent["recovery_k"]) * min(1., elapsed)) * 2 ** (-max(0., elapsed - 1) / 12)


def _area(a, b, hours):
    """Integral of the positive part, splitting at a crossing of the target."""
    if a <= 0 and b <= 0:
        return 0.
    if min(a, b) < 0:
        height = max(a, b)
        return .5 * hours * height * (height / abs(a - b))
    return .5 * hours * (a + b)


def build(schedule, hour, now, base, indoor, vent, opening, close, loss, extra=()):
    periods = schedule["periods"]
    if not isinstance(periods, WeeklyPeriods):
        return None
    return Timeline(periods, hour, now, base, indoor, vent, opening, close if loss else None, extra)


class Timeline:
    """One bounded set of knots per zone. The original 24/48 means stay first."""

    def __init__(self, periods, hour, now, base, indoor, vent, opening, close, extra):
        self.offset = len(base)
        self.hour = hour
        self.stop = hour + DAY
        end = hour + self.offset * HOUR
        intervals = list(periods.intervals(now, end))
        # Include every change in slope of the reference. An entirely short
        # interval is represented even when it contains no hour or quarter.
        times = {now, self.stop, end, *(left for left, *_ in intervals)}
        times.update(hour + (i + .5) * HOUR for i in range(len(base)))
        times.update(t for t in extra if t is not None)
        if close:
            times.update((opening, close, close + HOUR))
        self.times = tuple(sorted(t for t in times if now <= t <= end))
        indexes = {t: i for i, t in enumerate(self.times)}
        self.count = indexes[self.stop] + 1
        self.segments = []
        self.caps = [float("inf")] * len(self.times)
        self.bands = [dict(minimum_c=-float("inf"), nominal_c=-float("inf")) for _ in self.times]
        self.loss = [_cooling(t, vent, opening, close) for t in self.times]
        anchor = indoor if indoor is not None else base[0]
        self.base = [point_baseline(base, anchor, (now - hour) / HOUR, (t - hour) / HOUR) for t in self.times]
        for left, right, band, due, source in intervals:
            a, b = indexes[left], indexes[right]
            # Air temperature cannot jump at a boundary. Check the preceding
            # limit and the incoming band against the same temperature.
            for i in range(a, b + 1):
                self.caps[i] = min(self.caps[i], comfort_ceiling(band["maximum_c"]))
                if i < self.count and left < self.stop:
                    goals = self.bands[i]
                    goals["minimum_c"] = max(goals["minimum_c"], band["minimum_c"])
                    if due:
                        goals["nominal_c"] = max(goals["nominal_c"], band["nominal_c"])
            if left < self.stop:
                self.segments.append((a, min(b, self.count - 1), band, due, source))
        self.partial = {}
        for i, t in enumerate(self.times[:self.count]):
            q, seconds = divmod((t - hour).total_seconds(), 900)
            if seconds:
                self.partial.setdefault(int(q), []).append((self.offset + i, seconds))

    def weights(self, hourly):
        seconds = [(t - self.hour).total_seconds() for t in self.times]
        return tuple(row + tuple(_response(t - 900 * q) if t > 900 * q else 0. for t in seconds)
                     for q, row in enumerate(hourly))

    def checks(self):
        """Keep legacy mean checks and chronological point deadlines independent."""
        return sorted([((i + 1) * HOUR, i) for i in range(24)] +
                      [(t - self.hour, self.offset + i) for i, t in enumerate(self.times[:self.count])])

    def report(self, dry):
        """Summarize effective intervals. Do not count extra knots as extra hours."""
        rows = []
        values = dry[self.offset:]
        for first, last, band, due, source in self.segments:
            row = dict(start=utc_text(self.times[first]), end=utc_text(self.times[last]), source=source,
                       **band, nominal_due=due)
            for key, label in (("minimum_c", "min"), ("nominal_c", "nominal")):
                gaps = [band[key] + self.loss[i] - values[i] if label == "min" or due else 0.
                        for i in range(first, last + 1)]
                row[label + "_gap_k"] = max(0., max(gaps))
                row[label + "_gap_kh"] = fsum(
                    _area(a, b, (self.times[i + 1] - self.times[i]) / HOUR)
                    for i, (a, b) in enumerate(pairwise(gaps), first)
                )
            row["max_excess_k"] = max(0., max(values[first:last + 1]) - comfort_ceiling(band["maximum_c"]))
            rows.append(row)
        return dict(timeline=rows, timeline_method="interpolated")
