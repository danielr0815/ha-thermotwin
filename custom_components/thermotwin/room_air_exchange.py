"""Conditional, passive temperature response of one air zone.

Fit *effective cooling*, including replenishment from the room. No measured
pane angle, air changes per hour or CO2 removal can be inferred from this.
Only completed Recorder episodes supplied by the caller are eligible.
"""

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import timedelta
from math import expm1, isfinite

from . import room_air_balance as balance
from .room_air_balance import full_probability as full_probability
from statistics import median, stdev


def _number(x):
    return type(x) in (float, int) and isfinite(x)


@dataclass(frozen=True)
class _Curve:
    rate: float
    solo: float
    shared: float
    pairs: dict
    panes: float
    wind_center: float
    wind_slope: float
    half: float


@dataclass(frozen=True)
class Model:
    """Frozen winning fit. Counts describe the fit, MAEs the later days."""

    variant: str
    episodes: int
    shared_episodes: int
    pair_episodes: dict
    wind_episodes: int
    validation_episodes: int
    validation_mae_k: float
    reference_mae_k: float
    curve: _Curve
    durations: tuple


def _usable(e):
    return (
        _number(e.duration) and 0 < e.duration <= 1440
        and _number(e.contrast_k) and 3 <= e.contrast_k <= 90
        and _number(e.drop_k) and -e.contrast_k < e.drop_k < e.contrast_k
    )


def _wind(speed):
    return _number(speed) and 0 <= speed <= 60


def _multiple(panes):
    return type(panes) is int and panes > 1


def _relative(data, center):
    """Shrink sparse median effects towards the zone response."""
    if len(data) < 3 or center <= 0:
        return 1.
    ratio = max(.25, min(2., median(data) / center))
    return 1 + (ratio - 1) * len(data) / (len(data) + 4)


def _draft(curve, peers, panes):
    # Common exposure once. Peer-specific residuals are averaged, so opening
    # three other rooms never adds three copies of the shared response.
    if peers is None:
        return 1.
    total = sum(peers.values())
    shared = max(peers.values(), default=0.)
    effect = sum(w * curve.pairs.get(k, 1.) for k, w in peers.items()) / total if total else 1.
    factor = curve.solo * (1 - shared) + curve.shared * shared * effect
    return factor * (curve.panes if _multiple(panes) else 1.)


def _fit(values, variant, half):
    rate = median(x for e, x in values)
    plain = _Curve(rate, 1., 1., {}, 1., 0., 0., half)
    if variant == "duration":
        return plain
    common = [(e, x) for e, x in values if e.group_known and e.peers]
    solo = [x for e, x in values if e.group_known and not e.peers]
    shared = [x for e, x in common]
    pairs = {}
    for key in sorted({k for e, x in common for k in e.peers}):
        matched = [x for e, x in common if key in e.peers]
        if 3 <= len(matched) <= len(shared) - 3:
            pairs[key] = _relative(matched, median(shared))
    multi = [x for e, x in values if _multiple(e.panes)]
    pane_factor = _relative(multi, rate) if sum(e.panes == 1 for e, x in values) >= 3 else 1.
    curve = _Curve(rate, _relative(solo, rate), _relative(shared, rate), pairs, pane_factor, 0., 0., half)
    if variant == "draft":
        return curve
    # Only consistent, observed low/high wind groups can add a bounded
    # positive wind effect. A weather fit needs wind again at prediction.
    wind = [
        (e.wind_m_s, x / _draft(curve, dict.fromkeys(e.peers, 1.), e.panes))
        for e, x in values if e.group_known and _wind(e.wind_m_s)
    ]
    if len(wind) < 12 or not rate:
        return curve
    center = median(w for w, x in wind)
    low = [(w, x) for w, x in wind if w < center]
    high = [(w, x) for w, x in wind if w >= center]
    if min(len(low), len(high)) < 5:
        return curve
    spread = median(w for w, x in high) - median(w for w, x in low)
    gain = (median(x for w, x in high) - median(x for w, x in low)) / rate
    slope = min(.15, max(0., gain / max(1., spread))) / 2
    return _Curve(rate, curve.solo, curve.shared, pairs, pane_factor, center, slope, half)


def _modifier(curve, peers, wind, panes):
    multiplier = _draft(curve, peers, panes)
    if _wind(wind):
        multiplier *= min(1.5, max(.5, 1 + curve.wind_slope * (wind - curve.wind_center)))
    return multiplier


def factor(model, peers, wind, panes):
    if model is None or peers is None or model.variant == "draft_wind" and not _wind(wind):
        return None
    weights = peers if isinstance(peers, Mapping) else dict.fromkeys(peers, 1.)
    if not all(_number(w) and 0 <= w <= 1 for w in weights.values()):
        return None
    return _modifier(model.curve, weights, wind, panes)


def _loss(curve, contrast, age, minutes, peers, wind, panes):
    exchange = curve.rate * _modifier(curve, peers, wind, panes) * balance.opening(age, 0.)
    return balance.project(balance.uniform(curve.half), 0., contrast, exchange, minutes)


def _reference(history, minutes):
    rates = [
        e.rate for e in history if _number(e.rate) and e.rate > 0
        and (e.duration > 30) == (minutes > 30) and minutes / 2 <= e.duration <= minutes * 2
    ]
    if len(rates) < 3 and minutes <= 30:
        rates = [e.rate for e in history if e.duration <= 30 and _number(e.rate) and e.rate > 0]
    return median(rates) if len(rates) >= 3 else None


def _checks(training, later):
    rows = [
        (e, rate) for e in later if e.group_known
        and (rate := _reference(training, e.duration)) is not None
    ]
    if len(rows) < 3 or len({e.start.date() for e, _ in rows}) < 2:
        return None
    return rows


def _error(rows, curve=None):
    total = 0.
    for e, rate in rows:
        if curve is None:
            loss = e.contrast_k * -expm1(-rate * e.duration)
        else:
            loss = _loss(curve, e.contrast_k, 0., e.duration, dict.fromkeys(e.peers, 1.),
                         e.wind_m_s, e.panes)
        total += abs(e.drop_k - loss)
    return total / len(rows)


def learn(events):
    """Select then independently confirm cooling on strictly later days.

    The caller cuts events at its Recorder cutoff. The evaluation uses the
    observed scenario (duration, concurrent contacts) for both methods. This
    is not validation of a forecast of *when* a window will close. Do not
    refit the winning curve on its own validation observations.
    """
    data = sorted((e for e in events if _usable(e)), key=lambda e: e.start)
    days = sorted({e.start.date() for e in data})
    if len(days) < 7:
        return None
    block = max(2, len(days) // 6)
    selection, validation = days[-2 * block], days[-block]

    def closed_before(e, day):
        return (e.start + timedelta(minutes=e.duration)).date() < day

    history = [e for e in data if closed_before(e, selection)]
    if len(history) < 8:
        return None
    prior = [e for e in data if closed_before(e, validation)]
    choose = _checks(history, [e for e in prior if e.start.date() >= selection])
    # Challenge the selected curve against the incumbent *updated* up to
    # the validation boundary, not just against its stale selection score.
    checks = _checks(prior, [e for e in data if e.start.date() >= validation])
    if not choose or not checks:
        return None
    halves = [e.half for e in history if e.half and (not e.learned_until or e.learned_until.date() < selection)]
    # When recovery is not directly resolved, constrain the same exchange
    # coefficient using episodes of differing duration on the selection days.
    scales = (min(480., max(5., median(halves))),) if halves else (60., 8., 20., 120.)
    options = []
    for half in scales:
        thermal = balance.uniform(half)
        values = [(e, balance.identify(thermal, e.drop_k / e.contrast_k, e.duration)
                   / balance.opening(0, 0.)) for e in history]
        options.extend((name, _fit(values, name, half)) for name in ("duration", "draft", "draft_wind"))
    variant, curve = min(options, key=lambda item: _error(choose, item[1]))
    if _error(choose, curve) >= _error(choose) - 1e-9:
        return None
    if variant == "draft_wind":
        # A weather-dependent response only qualifies with observed weather.
        checks = [(e, r) for e, r in checks if _wind(e.wind_m_s)]
        if len(checks) < 3 or len({e.start.date() for e, _ in checks}) < 2:
            return None
    error, reference = _error(checks, curve), _error(checks)
    # One-standard-error screen on paired improvements. This is a
    # conservative selection heuristic, not a significance claim: several
    # openings on one day can share the same weather.
    gains = [_error([row]) - _error([row], curve) for row in checks]
    if reference - error <= stdev(gains) / len(gains) ** .5 + 1e-9:
        return None
    shared = [e for e in history if e.group_known and e.peers]
    counts = Counter(k for e in shared for k in e.peers)
    return Model(
        variant, len(history), len(shared), dict(counts), sum(_wind(e.wind_m_s) for e in history),
        len(checks), error, reference, curve, tuple(e.duration for e in history),
    )


def predict(model, indoor_c, outdoor_c, minutes, *, age_minutes=0., peers=(), wind_m_s=None, panes=None):
    """Additional cooling in K over a supplied *scenario*, from current air.

    Peers are known zone keys or conditional weights in [0, 1]. Return None
    for an unqualified model, unknown contacts or unsupported observations.
    Missing wind disables weather-dependent fits. Missing pane count is neutral.
    """
    if (model is None or peers is None or not all(_number(x) for x in (indoor_c, outdoor_c, minutes, age_minutes))
            or not 3 <= indoor_c - outdoor_c <= 90 or min(minutes, age_minutes) < 0):
        return None
    if model.variant == "draft_wind" and not _wind(wind_m_s):
        return None
    total = age_minutes + minutes
    if total > 30 and sum(t > 30 and total / 2 <= t <= total * 2 for t in model.durations) < 3:
        return None
    weights = peers if isinstance(peers, Mapping) else dict.fromkeys(peers, 1.)
    if not all(_number(w) and 0 <= w <= 1 for w in weights.values()):
        return None
    return _loss(model.curve, indoor_c - outdoor_c, age_minutes, minutes, weights, wind_m_s, panes)
