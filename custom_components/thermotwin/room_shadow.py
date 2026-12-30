"""Passive temperature differences for hypothetical, standalone heat pulses."""

from math import expm1, isfinite, log

from .observe_quality import utc_text
from .room_thermal import predict

HORIZONS = ("1", "3", "6", "12", "24")
DURATIONS_MINUTES = (15, 30, 60, 120)
_SLAB_RATE = log(2) / 4
_ROOM_RATE = log(2) / 12


def stored_response(elapsed_h, horizon_h):
    """Mean room response to one unit already in the slab at the report instant."""
    right = horizon_h - elapsed_h
    if right <= 0:
        return 0.
    left = max(0., right - 1)

    def integral(rate):
        return (expm1(-rate * left) - expm1(-rate * right)) / rate

    return _SLAB_RATE / (_SLAB_RATE - _ROOM_RATE) * (integral(_ROOM_RATE) - integral(_SLAB_RATE))


def _integrated_step(hours):
    """Integral of the room response to a unit step, starting at hour zero."""
    if hours <= 0:
        return 0.0

    def integrated_decay(rate):
        x = rate * hours
        return (expm1(-x) + x) / rate**2

    return _SLAB_RATE / (_SLAB_RATE - _ROOM_RATE) * (
        integrated_decay(_ROOM_RATE) - integrated_decay(_SLAB_RATE)
    )


def response_hours(start_h, end_h, horizon_h):
    """Return the mean unit-gain pulse response in [horizon_h - 1, horizon_h].

    The impulse response of the two serial stores is a/(a-b) times
    (exp(-b*t) - exp(-a*t)), where a and b are the slab and room rates.
    A rectangular pulse is the difference of two shifted steps.
    """
    if end_h <= start_h or horizon_h <= start_h:
        return 0.0
    right = _integrated_step(horizon_h - start_h) - _integrated_step(horizon_h - end_h)
    left = _integrated_step(horizon_h - 1 - start_h) - _integrated_step(horizon_h - 1 - end_h)
    return max(0.0, right - left)


def scenarios(profile, circuits, anchor, indoor, features):
    """Build target-hour means and differences for a complete observed snapshot."""
    baseline = {h: predict(indoor, features, profile["baseline"][h]) for h in HORIZONS}
    if not all(map(isfinite, baseline.values())):
        return None
    groups = []
    for key, group in profile["groups"].items():
        valve = circuits[key]["valve"]
        paths = sorted(path for path, circuit in circuits.items() if circuit["valve"] == valve)
        pulses = []
        for minutes in DURATIONS_MINUTES:
            delta = {h: group["gain_k_per_h"] * response_hours(0, minutes / 60, int(h)) for h in HORIZONS}
            predicted = {h: baseline[h] + delta[h] for h in HORIZONS}
            if not all(map(isfinite, predicted.values())):
                return None
            pulses.append(dict(minutes=minutes, delta_k=delta, predicted_c=predicted))
        groups.append(dict(circuits=paths, training_days=group["training_days"], pulses=pulses))
    return dict(anchor=utc_text(anchor), baseline_c=baseline, groups=sorted(groups, key=lambda group: group["circuits"]))


def instantaneous_response(start_h, end_h, at_h):
    """Unit-gain rectangular pulse at a deadline, using the same two thermal stores."""
    def step(hours):
        if hours <= 0:
            return 0.
        return _SLAB_RATE / (_SLAB_RATE - _ROOM_RATE) * (
            expm1(-_SLAB_RATE * hours) / _SLAB_RATE - expm1(-_ROOM_RATE * hours) / _ROOM_RATE
        )

    if end_h <= start_h:
        return 0.
    return max(0., step(at_h - start_h) - step(at_h - end_h))
