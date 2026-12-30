"""Small, passive estimates from completed UTC hours of a new installation.

Only the joint pump/valve request is observed. Its integral does not prove a
switching edge, water flow, heat delivery or a causal temperature effect.
Time constants are SHADOW assumptions. No room size or pipe geometry is used.
"""
from __future__ import annotations

from datetime import timedelta
from math import exp, expm1, log
from statistics import median
from typing import NamedTuple

from .observe_quality import utc
from .room_shadow import instantaneous_response, response_hours

_HOUR = timedelta(hours=1)
_TAIL = 3
_GAIN = 0.6
_DRIFT = -0.05
_SLAB = log(2) / 4
_ROOM = log(2) / 12


class _Hour(NamedTuple):
    indoor: float
    outdoor: float | None
    duty: float


def _number(value, low, high):
    return type(value) in (float, int) and low <= value <= high


def _observation(hour, zone, own, other, outdoor):
    values = hour["values"]
    indoor = values.get(zone["indoor"])
    if not _number(indoor, -20, 60) or any(
        not _number(values.get(window), 0, 0) for window in zone["windows"]
    ):
        return None
    outside = next((values[k] for k in outdoor if k in values), None)
    if outdoor and not _number(outside, -80, 65):
        return None
    # _project emits a duty only for a fully covered command pair. Never
    # multiply hourly averages, or silently count an unknown circuit as off.
    duties = hour["duties"]
    duty = duties.get(own[0])
    if (not _number(duty, 0, 1)
            or any(not _number(duties.get(k), duty, duty) for k in own[1:])
            or any(not _number(duties.get(k), 0, 0) for k in other)):
        return None
    return _Hour(indoor, outside, duty)


def _series(profile, zone, hours):
    own = [k for k, path in zone["paths"].items() if path["own"]]
    other = profile["circuits"].keys() - set(own)
    outdoor = [k for k in (profile.get("outdoor"), profile.get("fallback_outdoor")) if k]
    rows = []
    previous = None
    for hour in hours:
        stamp = utc(hour["start"])
        if stamp.minute or stamp.second or stamp.microsecond or previous is not None and stamp <= previous:
            raise ValueError("Expected distinct ascending UTC hours")
        if previous is not None and stamp - previous != _HOUR:
            rows.append(None)
        rows.append(_observation(hour, zone, own, other, outdoor))
        previous = stamp
    return rows


def _calm(rows):
    if any(row is None for row in rows):
        return False
    if any(abs(a.indoor - b.indoor) > 1 for a, b in zip(rows, rows[1:])):
        return False
    outside = [row.outdoor for row in rows if row.outdoor is not None]
    return not outside or max(outside) - min(outside) <= 5


def _episode(rows, index, lead):
    """Treat adjacent partial hours as one dose, never as independent trials."""
    stop = index + 1
    if stop < len(rows) and rows[stop] and rows[stop].duty:
        stop += 1
    tail = rows[stop:stop + _TAIL]
    if not _calm(rows[index - lead:stop + _TAIL]) or any(r.duty for r in tail):
        return None
    dose = sum(r.duty for r in rows[index:stop])
    if not 0.5 <= dose <= 1.5:
        return None
    # Approximate placement. There are no sub-hour edges in these aggregates.
    begin = (1 - dose) / 2 if stop == index + 1 else 1 - rows[index].duty
    before = rows[index - 1].indoor
    drift = before - rows[index - 2].indoor if lead == 2 else _DRIFT
    if abs(drift) > 0.5:
        return None
    # Compare like with like: the Recorder stores *hourly means*. Estimate the
    # response from the three trailing means, robust to one noisy target.

    def estimate(at):
        horizon = at - index + 1
        excess = rows[at].indoor - before - drift * horizon
        return excess / response_hours(begin, begin + dose, horizon)

    if len(tail) == _TAIL and lead == 2:
        return median(estimate(at) for at in range(stop, stop + _TAIL)), None
    last = stop + len(tail) - 1
    trend = dict(trend_k=rows[last].indoor - before, heat_minutes=60 * dose, tail_hours=len(tail))
    return estimate(last), trend


def _model(gains, drifts, provisional, stored):
    count = len(gains)
    center = median(gains) if gains else None
    spread = median(abs(g - center) for g in gains) if count >= 2 else None
    consistent = center is not None and 0.05 <= center <= 3 and (spread is None or spread <= 0.35 * center)
    measured = count >= 3 and consistent
    estimate, pending = provisional or (None, None)
    gain, source = _GAIN, "assumption"
    if consistent:
        gain = center if measured else (_GAIN + count * center) / (count + 1)
        source = "isolated_joint_duty"
    elif pending and not count:
        # A first-hour mean has very little sensitivity to a slow floor.
        # Let the early trend move the assumption only slightly.
        weight = 0.05 * (pending["tail_hours"] + 1)
        gain += weight * (max(0.0, min(3.0, estimate)) - gain)
        source = "provisional_trend"
    missing = []
    if not drifts:
        missing.append("quiet_drift")
    if not count and not pending:
        missing.append("isolated_pulse")
    if pending:
        missing.append("complete_tail" if pending["tail_hours"] < _TAIL else "quiet_lead")
    if count < 3 and (count or pending):
        missing.append("repeat_pulses")
    if count and not consistent:
        missing.append("consistent_response")
    return dict(
        status="measured" if measured else "learning" if count or pending else "prior",
        gain_k_per_h=gain, drift_k_per_h=median(drifts) if drifts else _DRIFT,
        samples=count, drift_samples=len(drifts), gain_mad_k_per_h=spread,
        source=source, drift_source="quiet_hours" if drifts else "assumption",
        uncertainty="moderate" if measured else "high", missing=missing, pending=pending,
        slab_half_life_h=4, room_half_life_h=12, stored_request_h=stored,
    )


def initial():
    """Weak planning assumptions, with no evidence of a past heating request."""
    return _model([], [], None, None)


def fit(profile, key, hours):
    """Rebuild from the ordered history, counting each isolated pulse once.

    quiet_drift needs a quiet pair of temperatures. isolated_pulse calls for
    30–90 equivalent minutes, quiet_lead for two hours before that request and
    complete_tail for three hours after. repeat_pulses calls for at least three
    complete episodes. consistent_response requires a plausible positive median
    with median absolute deviation at most 35% of it. These are screening rules,
    not a calibration certificate or a statistical confidence interval.
    """
    rows = _series(profile, profile["zones"][key], hours)
    gains, drifts = [], []
    provisional = stored = None
    quiet = 0
    for i, row in enumerate(rows):
        if row is None:
            quiet = 0
            stored = None
            continue
        # The known component of the slab state since the most recent gap.
        # Model the hourly duty uniformly here. No flow is inferred.
        stored = (stored or 0) * exp(-_SLAB) - row.duty * expm1(-_SLAB) / _SLAB
        if not row.duty:
            quiet += 1
            if (quiet == i + 1 and quiet >= 2 or quiet >= _TAIL + 2) and _calm(rows[i-1:i+1]):
                drift = row.indoor - rows[i - 1].indoor
                if abs(drift) <= 0.5:
                    drifts.append(drift)
            continue
        # Keep the trailing observations of a prior request out of the
        # baseline. A brand new installation may have just one initial hour.
        if quiet >= _TAIL + 2 or 0 < quiet == i:
            episode = _episode(rows, i, min(quiet, 2))
            if episode is not None:
                estimate, trend = episode
                if trend is None:
                    gains.append(estimate)
                    provisional = None
                else:
                    provisional = episode
        quiet = 0
    return _model(gains, drifts, provisional, stored)


def predict(model, indoor, hours, *, heat_minutes=0):
    """Temperature at a deadline for a hypothetical request beginning now.

    The room starts at the supplied air reading. Only heat still in the slab
    is added from history. Continue the local unheated trend with diminishing
    slope, assuming unchanged surroundings. No future measurements are used.
    """
    if (not _number(indoor, -20, 60) or not _number(hours, 0, 24)
            or not _number(heat_minutes, 0, 24 * 60)):
        raise ValueError("Invalid starter forecast")
    baseline = indoor - model["drift_k_per_h"] * expm1(-_ROOM * hours) / _ROOM
    stored = model.get("stored_request_h") or 0
    remaining = stored * _SLAB / (_SLAB - _ROOM) * (exp(-_ROOM * hours) - exp(-_SLAB * hours))
    return baseline + model["gain_k_per_h"] * (
        remaining + instantaneous_response(0, heat_minutes / 60, hours)
    )
