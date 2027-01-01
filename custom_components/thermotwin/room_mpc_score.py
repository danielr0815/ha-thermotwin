"""Continuous two-store heat response and duration-weighted comfort scoring."""

from bisect import bisect_right
from functools import lru_cache
from itertools import pairwise
from math import exp, isfinite, log

from .room_mpc_physics import END
from .room_shadow import _ROOM_RATE as B, _SLAB_RATE as A

_SCALE = A / (A - B)


@lru_cache(maxsize=16384)
def _decay(minutes):
    return exp(-A * minutes / 60), exp(-B * minutes / 60)


def _curve(heat):
    """Solve both exponential stores exactly for linear valve motion.

    Each term of the impulse response is an exponential convolution. Under
    q(t) = p + s*t, a store with rate r has the particular solution
    (p+s*t)/r - s/r². Only its initial residual needs exponential decay.
    """
    changes = {0: [0., 0.], END: [0., 0.]}
    for left, right, start, end in heat:
        slope = (end - start) * 60 / (right - left)
        for t, power, direction in ((left, start, 1), (right, end, -1)):
            event = changes.setdefault(t, [0., 0.])
            event[0] += direction * power
            event[1] += direction * slope
    slow = fast = power = slope = 0.
    for left, right in pairwise(sorted(changes)):
        dp, ds = changes[left]
        power += dp
        slope += ds
        x = power / A - slope / A**2
        y = power / B - slope / B**2
        # Added room temperature c + m*t + u*exp(-A*t) + v*exp(-B*t).
        yield left, right, _SCALE * (y - x), slope / B, _SCALE * (x - fast), _SCALE * (slow - y)
        a, b = _decay(right - left)
        rise = slope * (right - left) / 60
        fast = x + rise / A + (fast - x) * a
        slow = y + rise / B + (slow - y) * b
        power += rise
    # After the final command the slab can still raise the room temperature.
    yield END, float("inf"), 0., 0., -_SCALE * fast, _SCALE * slow


def stored_at(heat, opening, deadline):
    """Only credit energy already delivered before a possible window lock."""
    prior = [(a, min(b, opening), x, x + (y-x)*(min(b, opening)-a)/(b-a))
             for a, b, x, y in heat if a < opening]
    return _delta(next(p for p in _curve(prior) if p[0] <= deadline < p[1]), deadline)


def _delta(piece, at):
    left, _, c, m, u, v = piece
    dt = at - left
    a, b = _decay(dt)
    return max(0., c + m * dt / 60 + u * a + v * b)


def _extrema(piece, start, stop, gradient):
    """Find both possible derivative roots on one linear baseline segment."""
    left, _, _, m, u, v = piece
    m += gradient
    if not m:
        if u * v < 0:
            t = left + 60 * log(-A * u / (B * v)) / (A - B)
            if start < t < stop:
                yield t
        return

    def derivative(t):
        a, b = _decay(t - left)
        return m - A * u * a - B * v * b

    # The second derivative has at most one zero. Bracket on either side,
    # including a peak followed by a trough in the same coarse grid interval.
    knots = [start, stop]
    if u * v < 0:
        t = left + 60 * log(-A**2 * u / (B**2 * v)) / (A - B)
        if start < t < stop:
            knots.insert(1, t)
    for lo, hi in pairwise(knots):
        a = derivative(lo)
        if a * derivative(hi) < 0:
            for _ in range(32):
                mid = (lo + hi) / 2
                if a * derivative(mid) > 0:
                    lo = mid
                else:
                    hi = mid
            yield (lo + hi) / 2


def _interp(series, at):
    i = int(at)
    if i == at:
        return series[i]
    return series[i] + (series[i + 1] - series[i]) * (at - i)


def _gap(left, right, hours):
    """Area of the positive part of linearly interpolated minimum error."""
    if left <= 0 and right <= 0:
        return 0.
    if left * right < 0:
        return .5 * hours * max(left, right)**2 / abs(left - right)
    return .5 * hours * (left + right)


class Reference:
    """Immutable forecast, with two-sided limits at schedule changes."""

    def __init__(self, zone):
        self.preheat = zone.get("preheat", ())
        self.nights = zone.get("night_windows", ())
        self.base = zone["base"]
        self.air = [b - drop for b, drop in zip(self.base, zone["loss"], strict=True)]
        if len(self.base) != END + 1 or not all(map(isfinite, self.air)) or not all(map(isfinite, self.base)):
            raise ValueError("MPC requires a finite 48 h forecast")
        self.checks = zone.get("reserve_checks", ())
        self.comfort = [a + e for a, e in zip(self.air, zone["exempt"], strict=True)] if self.checks else self.air
        self.bands = zone["bands"]
        self.tail = zone.get("tail") or [(END, self.bands[-1][-1])]
        self.times = [row[0] for row in self.bands]
        # A later rise remains a deadline even after the preceding night
        # has ended, and also when full flow could start after the transition.
        self.targets = {t: low for (_, prior, _, _), (t, low, _, _) in pairwise(self.bands)
                        if low is not None and (prior is None or low > prior)}
        if not self.times or self.times[0] != 0 or self.times[-1] > END or any(
            a >= b for a, b in pairwise(self.times)
        ) or not all(isfinite(x) or (i == 3 and x == float("inf"))
                     for band in self.bands for i, x in enumerate(band) if x is not None):
            raise ValueError("MPC requires ordered, finite comfort bands from now")
        self.knees = [0] + [i for i in range(1, END) if abs(
            self.base[i + 1] - 2 * self.base[i] + self.base[i - 1]
        ) > 1e-10] + [END]
        # Only an actual rising preheat target calls for arriving just
        # at the lower edge. Other minima are floors, never upper limits.
        self.arrival = {end for _, _, end, _, _, _, _, _, _ in self.preheat
                        if _interp(self.air, end) < self.targets.get(end, float("-inf"))}
        # A pulse needed to maintain the current minimum is not an
        # unnecessarily early start for a later, higher target.
        self.holding = {
            end for start, latest, end, *_ in self.preheat
            if any(low is not None and min(self.comfort[max(int(start), int(t)):int(min(latest, stop))+1]) < low
                   for (t, low, _, _), stop in zip(self.bands, self.times[1:] + [END], strict=True)
                   if t < latest and stop > start)
        }
        self.events = set(self.times) | set(self.knees)
        self.events.update(due for _, due, _, _ in self.checks)
        self.events.update(w[1] for w in self.preheat)
        self.events.update(t for t in zone.get("events", ()) if 0 <= t <= END)
        for (start, low, nominal, high), stop in zip(self.bands, self.times[1:] + [END], strict=True):
            for series, threshold in ((self.base, high), (self.air, low), (self.air, nominal)):
                if threshold is None or threshold == float("inf"):
                    continue
                for i in range(int(start), min(END, int(stop) + 1)):
                    x, y = series[i] - threshold, series[i + 1] - threshold
                    if x * y < 0:
                        t = i + x / (x - y)
                        if start < t < stop:
                            self.events.add(t)

    def _knots(self, pieces):
        for piece in pieces[:-1]:
            left, right = piece[:2]
            yield left
            yield from _extrema(piece, left, right, 0.)
            i = bisect_right(self.knees, left)
            while left < right:
                end = min(right, self.knees[i])
                slope = (_interp(self.base, end) - _interp(self.base, left)) * 60 / (end - left)
                if slope:
                    yield from _extrema(piece, left, end, slope)
                left = end
                i += 1

    def _residual_caps(self, spans, pieces):
        """No new optional direct heat during an exempt night.

        On an unforced interval the two-store response has at most one
        peak. Its derivative at entry therefore decides whether it decays.
        """
        for start, end, high, cap, _ in self.nights:
            if any(left < end and right > start for left, right, *_ in spans):
                continue
            piece = next(p for p in pieces if p[0] <= start < p[1])
            left, _, _, slope, u, v = piece
            a, b = _decay(start - left)
            if slope - A * u * a - B * v * b <= 0:
                yield start, end, high, cap

    def score(self, heat, grid, *, export=False, direct=None):
        """Evaluate the same hydraulic trace on either search or minute knots."""
        # Comfort caps restrict only the zone's own actuators. Transit heat
        # still changes the measured error and consumes available headroom.
        origins = []
        if self.preheat:
            raw = heat if direct is None else direct
            origins = [s[4] if len(s) == 5 else s[0] if s[3] >= s[2] else None for s in raw]
            direct = tuple(s[:4] for s in raw)
        own = None if direct is None or direct == heat else list(_curve(direct))
        own_index = 0
        pieces = list(_curve(heat))
        caps = list(self._residual_caps(heat if direct is None else direct, own or pieces)) if self.nights else []
        deadlines, exceptions = self.targets.copy(), []
        premature = 0.
        spans = heat if direct is None else direct
        for start, latest, end, due, high, maximum, targets, shared, _ in self.preheat:
            deadlines.update(targets)
            # Do not reward an earlier start just to improve the later nominal.
            # Existing minimum deficits retain their normal protection.
            for left, right, *_ in spans:
                if end not in self.holding and start <= left < latest:
                    low = self.bands[bisect_right(self.times, left)-1][1]
                    if low is not None and _interp(self.air, left) >= low:
                        premature += min(right, latest)-left
            if high is None:
                continue
            # Only the targeted preheating interval can override a night cap.
            # Heat from a previous daytime pulse alone is never sufficient.
            release = start if shared else latest
            # Recheck the counterfactual without the qualifying direct input.
            # A later pulse cannot retroactively legalize an earlier excess.
            allowed, prior = [], []
            for span, command in zip(spans, origins, strict=True):
                if command is not None and release <= command < end:
                    allowed.append(span)
                else:
                    prior.append(span)
            if allowed:
                without = list(_curve([*heat, *((a, b, -x, -y) for a, b, x, y in allowed)]))
                prior_own = list(_curve(prior))
                residual = next((limit for a, b, _, limit in self._residual_caps(prior, prior_own)
                                 if b == end), high)
                if residual > high:
                    caps.append((start, release, high, residual))
                exceptions.append((release, end, high, maximum, residual, without, prior_own))
        missed = overshoot = 0.
        knots = set(self._knots(pieces)) if heat else set()
        for _, _, _, _, _, without, _ in exceptions:
            knots.update(self._knots(without))
        times = sorted(grid | knots)
        dry_series, air_series = [], []
        minimum = error = excess = added_excess = 0.
        allowed_excess = 0.
        peak = float("-inf")
        peak_at = 0
        index = band = 0
        _, low, nominal, high = self.bands[band]
        previous = prev_air = prev_comfort = 0.
        recovery_gap = 0.
        for at in times:
            while at >= pieces[index][1]:
                index += 1
            added = _delta(pieces[index], at) if heat else 0.
            base = _interp(self.base, at)
            dry = base + added
            air = _interp(self.air, at) + added
            comfort = _interp(self.comfort, at) + added if self.checks else air
            if at in deadlines:
                missed += max(0., deadlines[at] - comfort)
                if at in self.arrival:
                    overshoot += max(0., air - deadlines[at])
            if dry > peak:
                peak, peak_at = dry, at
            if export and at == int(at):
                dry_series.append(dry)
                air_series.append(air)
            hours = (at - previous) / 60
            if low is not None:
                minimum += _gap(low - prev_comfort, low - comfort, hours)
            if nominal is not None:
                x, y = nominal - prev_air, nominal - air
                error += hours * (x * x + x * y + y * y) / 3
            # At a discontinuity the old and new maximum both apply.
            cap = high
            if band + 1 < len(self.bands) and at == self.times[band + 1]:
                band += 1
                _, low, nominal, high = self.bands[band]
                cap = min(cap, high)
            if dry > cap:
                excess = max(excess, dry - cap)
                if caps:
                    for start, end, night_high, ceiling in caps:
                        if start <= at <= end and cap == night_high:
                            cap = min(ceiling, self.bands[band][-1]) if at == end else ceiling
                            allowed_excess = max(allowed_excess, dry - night_high)
                            break
                for release, end, night_high, ceiling, residual, without, prior_own in exceptions:
                    if release <= at <= end and cap == night_high:
                        old_heat = _delta(next(p for p in without if p[0] <= at < p[1]), at)
                        prior = _delta(next(p for p in prior_own if p[0] <= at < p[1]), at)
                        added_excess = max(added_excess, min(prior, base + old_heat - max(base, residual)))
                        cap = ceiling
                        break
                attributable = dry - max(base, cap)
                if own is not None:
                    while at >= own[own_index][1]:
                        own_index += 1
                    attributable = min(attributable, _delta(own[own_index], at))
                added_excess = max(added_excess, attributable)
            previous, prev_air, prev_comfort = at, air, comfort

        for opening, due, required, weight in self.checks:
            available = self.base[due] + stored_at(heat, opening, due)
            recovery_gap += weight * max(0., required - available)

        # Do not buy apparent comfort with a pulse whose peak is beyond 48 h.
        # Persist only the dry baseline. Check the decaying response against
        # both sides of each scheduled maximum after the horizon.
        tail = next(_extrema(pieces[-1], END, float("inf"), 0.), END)
        tail_added = _delta(pieces[-1], tail)
        if heat:
            for i, (start, cap) in enumerate(self.tail):
                stop = self.tail[i+1][0] if i+1 < len(self.tail) else float("inf")
                at = min(stop, max(start, tail))
                for a, b, high, ceiling in caps:
                    if a <= start < b and cap == high:
                        cap = ceiling
                        break
                attributable = _delta(pieces[-1], at) - max(0., cap - self.base[-1])
                if own is not None:
                    attributable = min(attributable, _delta(own[-1], at))
                added_excess = max(added_excess, attributable)
        if not all(map(isfinite, (tail_added, error, minimum, peak, excess, added_excess))):
            raise OverflowError("nonfinite MPC forecast")
        result = dict(min_gap_kh=minimum, nominal_error_k2h=error, max_excess_k=excess,
                      added_excess_k=added_excess, peak_at=peak_at, peak_c=peak,
                      tail_peak_at=tail, tail_delta_k=tail_added)
        if self.checks:
            result["recovery_risk_k"] = recovery_gap
        if deadlines:
            result.update(morning_shortfall_k=missed, morning_overshoot_k=overshoot, early_minutes=premature)
            if export:
                result["morning_targets"] = sorted(deadlines.items())
                result["preheat_intervals"] = [(a, b) for a, b, *_ in exceptions]
        if export and self.nights:
            result["night_excess_k"] = allowed_excess
        if export:
            result.update(dry=dry_series, air=air_series, knots=knots)
        return result
