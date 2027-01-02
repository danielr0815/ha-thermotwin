"""Estimate the two dissipative modes of an air/surface temperature deficit."""

from dataclasses import dataclass
from datetime import timedelta
from statistics import median, mean, stdev


@dataclass(frozen=True)
class Recovery:
    fast_min: float
    slow_min: float
    fast_share: float

    def residual(self, minutes, age=0.):
        """Fraction remaining, conditioned on an already observed recovery age."""
        a = self.fast_share * 2 ** (-age / self.fast_min)
        b = (1 - self.fast_share) * 2 ** (-age / self.slow_min)
        return (a * 2 ** (-minutes / self.fast_min) + b * 2 ** (-minutes / self.slow_min)) / (a + b)


def _error(model, events):
    return mean(mean(abs(event.drop_k * model.residual(t) - deficit)
                     for t, deficit in event.recovery) for event in events)


def learn(events):
    """Freeze on earlier days. Retain the single mode if evidence is weak.

    These are effective time scales, not independently measured heat capacities.
    Fit in K so a tiny temperature change cannot dominate through division.
    """
    eligible = [e for e in events if e.recovery and e.drop_k is not None and e.drop_k > 0]
    days = sorted({e.start.date() for e in eligible})
    if len(days) < 6:
        return None
    split = days[-max(2, len(days) // 4)]
    history = [e for e in eligible
               if (e.start + timedelta(minutes=e.duration + e.recovery[-1][0])).date() < split
               and (e.learned_until is None or e.learned_until.date() < split)]
    checks = [e for e in eligible if e.start.date() >= split]
    if len({e.start.date() for e in history}) < 4:
        return None
    # Require independent early and later readings showing a real decline
    # in the deficit on multiple days in both partitions.
    for block in (history, checks):
        supported = {e.start.date() for e in block
                     if any(0 < t <= 15 for t, _ in e.recovery)
                     and any(t >= 30 and 0 <= d < e.drop_k for t, d in e.recovery)}
        if len(supported) < 2:
            return None
    halves = [e.half for e in history if e.half]
    reference = min(480., max(5., median(halves))) if halves else 60.
    grid = (Recovery(a, b, weight) for a in (5, 15, 30) for b in (45, 90, 180, 360)
            for weight in (.25, .5, .75))
    best = min(grid, key=lambda model: _error(model, history))
    baseline = Recovery(reference, reference, .5)
    score, old = _error(best, checks), _error(baseline, checks)
    # A marginal win on correlated samples from one day is not evidence
    # for the extra degree of freedom. Compare paired day means.
    gains = []
    for day in sorted({e.start.date() for e in checks}):
        rows = [e for e in checks if e.start.date() == day]
        gains.append(_error(baseline, rows) - _error(best, rows))
    if score >= old or mean(gains) <= stdev(gains) / len(gains) ** .5:
        return None
    return best, score, old, len(checks)
