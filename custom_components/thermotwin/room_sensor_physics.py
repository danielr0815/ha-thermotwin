"""Causal virtual fast sensor for the passive room model.

For sensor i, tau_i dT_i/dt = (1-w_i) A + w_i W - T_i, and
tau_wall dW/dt = A - W. A is the common air temperature. W represents
a local mounting surface, not a measured wall or the building envelope.
Only the relative response of the two channels can be checked here.
"""

from datetime import timedelta
from itertools import product
from statistics import median

_MINUTE = timedelta(minutes=1)
_STEP = 5 * _MINUTE
_HISTORY = 13 * 60 * _MINUTE
_VALIDATION = 4 * 60 * _MINUTE
_LIMIT_K = 0.5
# Reference assumptions, not inferred absolute time constants or conductances.
_FAST_MIN = 2.
_FAST_WALL = 0.05
_BANK = tuple(product((5., 10., 20.), (0.15, 0.35, 0.55), (45., 150.)))


def _samples(rows, start, anchor):
    """Sample fresh steps on the left of each tick. Never backdate a snapshot."""
    index = 0
    tick = start
    while tick < anchor:
        tick += _STEP
        while index < len(rows) and rows[index].end < tick:
            index += 1
        span = rows[index] if index < len(rows) else None
        yield span if span and span.start < tick else None


def _history(primary, backup, anchor):
    """One step per distinct KNX reading and at most one vote per primary."""
    start = anchor - _HISTORY
    split = anchor - _VALIDATION
    previous = last_p = None
    steps, train, valid = [], [], []
    for p, b in zip(_samples(primary, start, anchor), _samples(backup, start, anchor), strict=True):
        if b is None or not 5 <= b.value <= 35:
            previous = None
            continue
        at = b.measurement_at or b.start
        if at < start or (previous and at <= previous[0]):
            continue
        dt = (at - previous[0]) / _MINUTE if previous else 0
        if not 0 < dt <= 30 or abs(b.value - previous[1]) > 1.5:
            dt = 0
        previous = at, b.value
        steps.append((dt, b.value))
        if not dt or p is None or not 5 <= p.value <= 35:
            continue
        measured = p.measurement_at or p.start
        if measured < start or abs(measured - at) > 10 * _MINUTE or (last_p and measured <= last_p):
            continue
        last_p = measured
        pair = len(steps) - 1, p.value - b.value
        if max(p.start, b.start) < split:
            train.append(pair)
        elif min(measured, at) >= split:
            valid.append(pair)
    return steps, train, valid


def _simulate(steps, params):
    """Backward Euler inverse driven solely by KNX, including during validation."""
    slow_min, slow_wall, wall_min = params
    corrections = []
    for dt, slow in steps:
        if not dt:
            wall = fast = slow
        else:
            # Solve the slow sensor and the wall step together for the air input.
            target = slow + slow_min * (slow - previous) / dt
            fraction = dt / (wall_min + dt)
            air = wall + (target - wall) / (1 - slow_wall * (1 - fraction))
            wall += fraction * (air - wall)
            fast += dt / (_FAST_MIN + dt) * (air + _FAST_WALL * (wall - air) - fast)
        previous = slow
        delta = fast - slow
        corrections.append(-_LIMIT_K if delta < -_LIMIT_K else min(_LIMIT_K, delta))
    return corrections


def _errors(pairs, offset, corrections):
    return [abs(delta - offset - corrections[i]) for i, delta in pairs]


def _gain(valid, offset, prediction):
    static = [abs(delta - offset) for _, delta in valid]
    dynamic = _errors(valid, offset, prediction)
    baseline, mae = sum(static) / len(valid), sum(dynamic) / len(valid)
    return baseline, mae, mae <= baseline * 0.9 and baseline - mae >= 0.02 and median(dynamic) < median(static)


def estimate(primary, backup, anchor, offset_k):
    """Evaluate prefiltered, chronological °C spans. Only correct the current fallback."""
    result = dict(correction_k=0., params=None, individually_identifiable=False)
    has_primary = any(s.start < anchor <= s.end for s in reversed(primary))
    current = next((s for s in reversed(backup) if s.start < anchor <= s.end), None)
    if current is None or not 5 <= current.value <= 35:
        return dict(result, status="missing")

    steps, train, valid = _history(primary, backup, anchor)
    result.update(training_pairs=len(train), validation_pairs=len(valid))
    if len(train) < 12 or len(valid) < 6 or not steps[-1][0]:
        return dict(result, status="insufficient_history")
    temperatures = [steps[i][1] for i, _ in train]
    if max(temperatures) - min(temperatures) < 0.3:
        return dict(result, status="insufficient_excitation")

    # The caller's quiet-pair offset can include the validation period. Freeze a
    # separate training-only baseline for both predictors to avoid look-ahead.
    offset = median(delta for _, delta in train)
    result.update(training_offset_k=offset)

    best = float("inf")
    for params in _BANK:
        corrections = _simulate(steps, params)
        # Capped absolute loss keeps a single implausible pair from driving the fit.
        loss = sum(min(e, 0.5) for e in _errors(train, offset, corrections))
        if loss < best:
            best, chosen, prediction = loss, params, corrections
    result.update(params=dict(primary_tau_min=_FAST_MIN, primary_wall_fraction=_FAST_WALL,
                              backup_tau_min=chosen[0], backup_wall_fraction=chosen[1],
                              wall_tau_min=chosen[2]))
    baseline, mae, gain = _gain(valid, offset, prediction)
    result.update(static_mae_k=baseline, validation_mae_k=mae)
    if not gain:
        return dict(result, status="no_validation_gain")
    if offset_k is None or not -2 <= offset_k <= 2:
        return dict(result, status="uncalibrated")
    if abs(offset - offset_k) > 0.15:
        return dict(result, status="offset_drift")
    # Additional veto only. The live offset cannot select parameters or rescue
    # a failed independent validation, even if it happens to improve the score.
    baseline, mae, gain = _gain(valid, offset_k, prediction)
    result.update(live_offset_static_mae_k=baseline, live_offset_dynamic_mae_k=mae)
    if not gain:
        return dict(result, status="no_offset_gain")
    if has_primary:
        return dict(result, status="validated")
    correction = prediction[-1]
    if not 5 <= current.value + offset_k + correction <= 35:
        return dict(result, status="out_of_range")
    return dict(result, correction_k=correction, status="applied")
