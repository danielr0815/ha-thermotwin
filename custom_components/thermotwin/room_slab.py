"""Experimental SHADOW observation of the slow store, never a new heat input."""

from datetime import timedelta
from math import fsum, isfinite, log

from .observe_quality import utc_text
from .room_gaps import SHORT_GAP, command_value, span_overlaps
from .room_hydronics import _observed, start_air
from .room_shadow import stored_response
from .room_thermal import REFERENCE_K, advance_storage

_HOUR = timedelta(hours=1)


def _closed(spans, windows, start, confirmed):
    """Only trust short, equally closed, resolved outages before the start."""
    cursor = start - _HOUR
    for a, b, samples in span_overlaps(spans, windows, cursor, confirmed):
        if a != cursor:
            return False
        for s in samples:
            short = (s.origin == "estimated" and s.quality == "shadow_reconstructed"
                     and s.end < start and s.end - s.start <= SHORT_GAP)
            if not (_observed(s) or short) or command_value(s) != 0:
                return False
        cursor = b
    return cursor == confirmed


def _partial_segments(spans, pump, circuit, begin, start, intervals):
    """Split only the part before the new start, keeping measured spread once."""
    cursor = begin
    power = 1.163 * circuit["flow_lph"]
    for a, b, pair in span_overlaps(spans, [pump, circuit["valve"]], begin, start):
        p, v = map(command_value, pair)
        if a != cursor or p is None or v is None:
            return
        rate = power * REFERENCE_K * p * v
        for left, right, spread in intervals:
            if right <= a:
                continue
            if left >= b:
                break
            if cursor < left:
                yield cursor, left, rate
                cursor = left
            stop = min(b, right)
            yield cursor, stop, power * spread
            cursor = stop
        if cursor < b:
            yield cursor, b, rate
            cursor = b


def _prior(hours, group, anchor, start, spans, pump, circuit, intervals):
    """Slow store of this circuit in the represented history, strictly before start.

    Completed bins use the same heat as the thermal features. Never use the
    average of a bin containing the new run to reconstruct its start state.
    """
    pipe = slab = 0.
    cursor = anchor - 12 * _HOUR
    while cursor + _HOUR <= start:
        if group not in hours.get(cursor, {}):
            return None
        pipe, slab = advance_storage(pipe, slab, hours[cursor][group][0], 1)
        cursor += _HOUR
    if cursor == start:
        return slab
    current = cursor == anchor
    for a, b, watts in _partial_segments(spans, pump, circuit, cursor, start, intervals):
        duration = (b - a) / _HOUR
        # Current-hour pulses enter the slow store directly in response_hours.
        # Older inputs, including the pipe's remaining energy, use both stores.
        pipe, slab = advance_storage(pipe, slab, 0. if current else watts, duration)
        if current:
            slab += watts * (1 - 2 ** (-duration / 4)) * 4 / log(2)
        cursor = b
    return slab if cursor == start else None


def estimate(config, zone, group, feedback, hours, observed, spans, bounds, hour, now, *, reference=None):
    """Replace only the residual relative to already modelled pre-start heat."""
    unavailable = {"status": "unavailable"}
    if not feedback.landmark:
        return unavailable
    start, confirmed, minimum = feedback.landmark
    age = (now - start) / _HOUR
    if not 0 < age < 12 or confirmed >= now:
        return unavailable
    circuit = config["circuits"][group]
    if not circuit.get("flow_lph"):
        return unavailable
    indoor, windows = zone["indoor"], zone["windows"]
    sources = [indoor, config["pump"], circuit["valve"],
               config["supply"], circuit["return_sensor"]]
    if any(not any(a < start and now <= b for a, b in bounds.get(key, ())) for key in sources):
        return unavailable
    if any(not any(a <= start - _HOUR and now <= b for a, b in bounds.get(key, ())) for key in windows):
        return unavailable
    if not _closed(spans, windows, start, confirmed):
        return unavailable
    air = start_air(observed.get(indoor, ()), start, bounds.get(indoor, ()))
    if air is None:
        return unavailable
    prior = _prior(hours, group, hour, start, spans, config["pump"], circuit, feedback.intervals)
    if prior is None:
        return unavailable
    setting = config["shadow_joint"]["slab_feedback"][group]
    raw = minimum - air
    offset = reference["reference_k"] if reference else setting["offset_k"]
    estimate_wh = setting["capacity_wh_k"] * max(0., raw - offset)
    # Even continuous heating at the largest accepted spread cannot
    # exceed this model's steady-state store at the reference flow.
    if estimate_wh > 1.163 * circuit["flow_lph"] * 40 * 4 / log(2):
        return unavailable
    residual = (estimate_wh - prior) * 2 ** (-age / 4)
    reference_w = 1.163 * circuit["flow_lph"] * REFERENCE_K
    scale = residual / reference_w * zone["shadow"]["groups"][group]["gain_k_per_h"]
    if not all(map(isfinite, (estimate_wh, residual, scale))):
        return unavailable
    return dict(status="estimated", started_at=utc_text(start), age_minutes=60 * age,
                offset_k=raw, minimum_c=minimum, start_air_c=air, estimated_wh=estimate_wh,
                prior_wh=prior, residual_wh=residual, response_scale_k=scale)


def attach(state, config, zone, feedback, hours, observed, spans, bounds, hour, now, *, references=None):
    """Compute one correction per circuit from its last confirmed observation."""
    settings = config["shadow_joint"].get("slab_feedback", {})
    if references:
        state["cold_reference"] = references
    results = {g: estimate(config, zone, g, feedback[g], hours, observed, spans, bounds, hour, now,
                           reference=(references or {}).get(g))
               for g in zone["shadow"]["groups"] if g in settings}
    if not results:
        return
    state["slab_feedback"] = results
    try:
        scale = fsum(v.get("response_scale_k", 0.) for v in results.values())
    except OverflowError:
        state["slab_feedback"] = {g: {"status": "unavailable"} for g in results}
        return
    if scale:
        elapsed = (now - hour) / _HOUR
        state["slab_delta_k"] = [scale * stored_response(elapsed, h) for h in range(1, 49)]
