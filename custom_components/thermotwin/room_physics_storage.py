"""Identify loss on idle hours, then infer the gain of heat released by the floor.

All steps are one hour. Heat is a hydraulic proxy per square metre. The
storage balance concerns the known heat history only, not absolute slab heat.
"""
from collections import defaultdict
from math import exp, expm1, log1p, sqrt, sumprod

from .installation_fit_solver import check

MEMORY = 12


def floor_step(stored, supplied, delay):
    """Wh/m². Deposit one hourly dose, release a fraction, retain the rest."""
    available = stored + supplied
    retained = available * exp(-1 / delay)
    return retained, available - retained


def stored_heat(history, delay):
    stored = 0.
    for load in history:
        stored, _ = floor_step(stored, load, delay)
    return stored


def _loss(data, quiet, source, cancelled):
    """Huber fit of outdoor and optional internal exchange with an intercept."""
    a, b, y = [], [], []
    days = set()
    for i in quiet:
        prev = data.frames[i-1]
        if source and prev[source] is None:
            continue
        days.add(data.starts[i].date())
        a.append(prev["outdoor"] - prev["indoor"])
        b.append(prev[source] - prev["indoor"] if source else 0.)
        y.append(data.frames[i]["indoor"] - prev["indoor"])
    if len(days) < 5 or len(y) < 96 or len(y) < 0.9 * len(quiet):
        return None
    weights = [1.] * len(y)
    for _ in range(6):
        check(cancelled)
        n = sum(weights)
        ma, mb, my = (sumprod(weights, col) / n for col in (a, b, y))
        x, z, t = ([v - m for v in col] for col, m in ((a, ma), (b, mb), (y, my)))
        wx = [w * v for w, v in zip(weights, x, strict=True)]
        wz = [w * v for w, v in zip(weights, z, strict=True)]
        xx, xz, zz = sumprod(wx, x), sumprod(wx, z), sumprod(wz, z)
        xy, zy = sumprod(wx, t), sumprod(wz, t)
        if xx < n * 0.25**2:
            return None
        coupling = 0.
        if source:
            det = xx * zz - xz * xz
            if det <= n * max(0.1**2 * xx, 0.25**2 * zz):
                return None
            coupling = (zy * xx - xy * xz) / det
        exterior = (xy - coupling * xz) / xx
        background = my - exterior * ma - coupling * mb
        weights = [0.15 / max(0.15, abs(u * exterior + v * coupling - r))
                   for u, v, r in zip(x, z, t, strict=True)]
    total = exterior + coupling
    if not (exterior > 0 and coupling >= 0 and -expm1(-1/1000) < total < -expm1(-1/4)
            and abs(background) <= 1):
        return None
    return dict(cooling_tau_h=-1 / log1p(-total), background_k_per_h=background,
                interior_source=source, interior_fraction=coupling / total,
                loss_hours=len(y), loss_days=len(days))


def idle_models(data, indices, cancelled):
    """Exclude the complete input memory and three preceding airing hours."""
    quiet = [i for i in indices if not any(data.measured[i-MEMORY:i+1])
             and not any(r["opened"] or r["end_open"] for r in data.frames[i-3:i+1])]
    if len({data.starts[i].date() for i in quiet}) < 5:
        return []
    return [model for source in (None, "neighbor", "hall")
            if (model := _loss(data, quiet, source, cancelled))]


def heat_response(data, indices, loss, delay, cancelled):
    """Fit only the residual response, without paying for the background twice."""
    source = loss["interior_source"]
    cooling = -expm1(-1/loss["cooling_tau_h"])
    kernel = [-expm1(-1/delay) * exp(-age/delay) for age in range(MEMORY, -1, -1)]
    samples = []
    active_days = set()
    for i in indices:
        if not i % 256:
            check(cancelled)
        prev = data.frames[i-1]
        if source and prev[source] is None:
            continue
        released = sumprod(kernel, data.measured[i-MEMORY:i+1])
        if not released or any(r["opened"] or r["end_open"] for r in data.frames[i-3:i+1]):
            continue
        day = data.starts[i].date()
        if data.measured[i]:
            active_days.add(day)
        boundary = prev["outdoor"]
        if source:
            boundary += loss["interior_fraction"] * (prev[source] - boundary)
        idle = loss["background_k_per_h"] + cooling * (boundary - prev["indoor"])
        samples.append((day, released, data.frames[i]["indoor"] - prev["indoor"] - idle))
    if len(active_days) < 5 or len(samples) < 12:
        return None
    gain = 0.
    for _ in range(6):
        check(cancelled)
        wq = [q * 0.15 / max(0.15, abs(y - gain * q)) for _, q, y in samples]
        qq = sum(w * s[1] for w, s in zip(wq, samples, strict=True))
        if qq < len(samples) * 0.5**2:
            return None
        gain = sum(w * s[2] for w, s in zip(wq, samples, strict=True)) / qq
    influence = defaultdict(float)
    for w, (day, q, y) in zip(wq, samples, strict=True):
        influence[day] += w * (y - gain * q) / qq
    sensitivity = sqrt(sum(v*v for v in influence.values()))
    if not max(1e-4, 2 * sensitivity) < gain <= 0.2:
        return None
    conductance = cooling / gain
    params = dict(loss, delay_tau_h=delay, heating_gain_k_per_wh_m2=gain,
                  effective_conductance_w_m2_k=conductance,
                  effective_capacity_wh_m2_k=loss["cooling_tau_h"] * conductance)
    return params, dict(gain_sensitivity_k_per_wh_m2=sensitivity, heat_hours=len(samples),
                        active_days=len(active_days))


def continuation(data, indices):
    """Conditional survival of a running pulse. Never restart a stopped one."""
    transitions = [i for i in indices if data.measured[i-1] > 0]
    if len(transitions) < 12 or len({data.starts[i].date() for i in transitions}) < 5:
        return 0.
    # Require observed ends. Right-censored runs cannot establish infinite heat.
    ends = sum(not data.measured[i] for i in transitions)
    return 1 - ends / len(transitions) if ends >= 3 else 0.


def recurrent_load(data, indices):
    """Estimate a stationary input only where repeated starts are observable."""
    starts = [i for i in indices if data.measured[i] and not data.measured[i-1]]
    if len(starts) < 12 or len({data.starts[i].date() for i in starts}) < 5:
        return 0.
    return sum(data.measured[i] for i in indices) / len(indices)
