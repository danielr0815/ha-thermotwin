"""Passive estimate of the deficit remaining after a confirmed shared airing.

All times are in minutes. The caller supplies the observed deficit *now*, never
a subsequent minimum or a simulated heating contribution. No state is retained.
"""

from dataclasses import dataclass
from math import exp, expm1, inf, isfinite, log

_LOG_TWO = log(2)
_MAX_EXTRA_K = 0.5


def _number(value):
    return type(value) in (float, int) and -1e100 < value < 1e100 and isfinite(value)


@dataclass(frozen=True, slots=True)
class Rewarming:
    """Bounded early cooling, then fast and slow exponential rewarming."""

    cooling_minutes: float
    extra_fraction: float
    fast_minutes: float
    fast_half_minutes: float
    slow_half_minutes: float

    def __post_init__(self):
        if not (all(_number(value) for value in (
                self.cooling_minutes, self.extra_fraction, self.fast_minutes,
                self.fast_half_minutes, self.slow_half_minutes))
                and 1 <= self.cooling_minutes <= 30
                and 0 <= self.extra_fraction <= 0.5
                and 1 <= self.fast_minutes <= 120
                and 5 <= self.fast_half_minutes < self.slow_half_minutes <= 480):
            raise ValueError("Invalid rewarming parameters")


def _segments(gap, age, profile):
    """Yield start, end, initial deficit, linear slope and decay rate from now."""
    if not _number(gap) or gap < 0:
        raise ValueError("Expected a non-negative current deficit")
    if not isinstance(profile, Rewarming) or not _number(age) or age < 0:
        yield 0.0, inf, gap, 0.0, _LOG_TWO / 60
        return

    cooling = profile.cooling_minutes
    start = max(0.0, cooling - age)
    if start:
        # Invert the part of the linear ramp already observed at this age.
        # The absolute cap also scales with the time still left on the ramp.
        slope = min(_MAX_EXTRA_K / cooling,
                    gap * profile.extra_fraction / (cooling + age * profile.extra_fraction))
        yield 0.0, start, gap, slope, 0.0
        gap += start * slope

    stop = max(0.0, cooling + profile.fast_minutes - age)
    if stop > start:
        rate = _LOG_TWO / profile.fast_half_minutes
        yield start, stop, gap, 0.0, rate
        gap *= exp(-rate * (stop - start))
    yield stop, inf, gap, 0.0, _LOG_TWO / profile.slow_half_minutes


def remaining(gap_k, age_minutes, ahead_minutes, profile=None):
    """Return deficit in K. Without a usable age or profile, halve every hour."""
    if not _number(ahead_minutes) or ahead_minutes < 0:
        raise ValueError("Expected a non-negative forecast horizon")
    for start, end, initial, slope, rate in _segments(gap_k, age_minutes, profile):
        if ahead_minutes <= end:
            offset = ahead_minutes - start
            return initial * exp(-rate * offset) if rate else initial + slope * offset


def integral(gap_k, age_minutes, start_minutes, end_minutes, profile=None):
    """Integrate only the requested future part of the deficit, in K·minutes."""
    if not (_number(start_minutes) and _number(end_minutes) and 0 <= start_minutes <= end_minutes):
        raise ValueError("Expected a forward interval from now")
    result = 0.0
    for start, end, initial, slope, rate in _segments(gap_k, age_minutes, profile):
        left = max(start_minutes, start) - start
        right = min(end_minutes, end) - start
        if right > left:
            length = right - left
            if rate:
                result += initial * exp(-rate * left) * -expm1(-rate * length) / rate
            else:
                result += length * (initial + slope * (left + right) / 2)
        if end >= end_minutes:
            break
    return result
