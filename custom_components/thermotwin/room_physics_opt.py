"""Passive hourly floor, room and building balance. No control authority.

Capacities in Wh/(m² K), conductances in W/(m² K), powers in W/m².
All areas refer to the same room floor area. Hydraulic input is a proxy.
"""
from math import copysign, exp, isfinite
from statistics import median

from .room_physics_storage import MEMORY


def _coefficients(p, minutes=60):
    if not 0 < minutes <= 60:
        raise ValueError("Invalid thermal step")
    scale = 60 / minutes
    # Backward Euler, with both internal nodes eliminated analytically.
    # c * (T' - T) = q + g * (room' - T') for the heated floor.
    # A bypassed floor delivers its input directly to the room for ablation.
    cf, cm = p["floor_capacity"] * scale, p["mass_capacity"] * scale
    gf, gm = p["floor_exchange"], p["mass_exchange"]
    f, m = cf / (cf + gf), cm / (cm + gm)
    return (p["room_capacity"] * scale, f, m, gf * f, gm * m,
            1 / (cf + gf) if gf else 0., 1 - f if gf else 1.,
            p["exterior"], p["hall"], p["neighbor"], p["window"],
            p["background"], p["solar"], p["electric"])


def _advance(state, load, boundary, c):
    air, slab, wall = state
    outdoor, hall, neighbor, opened, pv, electric = boundary
    cr, f, m, gf, gm, deposit, release, go, gh, gn, gw, base, sun, use = c
    go += gw * opened
    if hall is None:
        gh = hall = 0.
    if neighbor is None:
        gn = neighbor = 0.
    gains = base + sun * pv + use * electric
    room = ((cr * air + gf * slab + gm * wall + go * outdoor + gh * hall
             + gn * neighbor + gains + load * release) / (cr + gf + gm + go + gh + gn))
    return room, f * slab + (1 - f) * room + deposit * load, m * wall + (1 - m) * room


def _boundary(frame, area):
    # PV is a proxy for incident radiation. The total load may include
    # the oven, so never add them. Cap before fitting conversion fractions.
    power = frame.get("power") or {}
    pv = min(40., max(0., power.get("pv") or 0.) / area)
    electric = min(30., max(0., power.get("oven") or 0., power.get("load") or 0.) / area)
    return (frame["outdoor"], frame.get("hall"), frame.get("neighbor"),
            frame.get("opened", 0.), pv, electric)


def step(state, load_w_m2, frame, params, *, minutes=60):
    """Advance (room, floor, building) in °C over a constant boundary interval."""
    return _advance(state, load_w_m2, _boundary(frame, params["area_m2"]), _coefficients(params, minutes))


def _history(data, i, area):
    if i < MEMORY - 1 or data.run[i] < MEMORY:
        raise ValueError("Twelve consecutive completed hours required")
    result = []
    for j in range(i - MEMORY + 1, i + 1):
        frame = data.frames[j]
        closed = (j > i - 5 and not frame["opened"] and not frame["end_open"]
                  and not data.frames[j-1]["end_open"])
        result.append((frame["indoor"], data.measured[j], _boundary(frame, area) if closed else None))
    return result


def _initialize(history, c, p):
    # At the first observation assume zero temperature gradients. Then
    # condition only the two latent nodes on each observed end-of-hour room.
    if not p["warm_start"]:
        return (history[-1][0],) * 3
    previous = slab = wall = history[0][0]
    cr, f, m, gf, gm, deposit = c[:6]
    observe = p.get("observer", 0.) if gm else 0.
    residuals = []
    for room, load, boundary in history:
        if observe:
            if boundary is None:
                residuals.clear()
            else:
                predicted = _advance((previous, slab, wall), load, boundary, c)[0]
                # Invert the implicit room balance. Ignore errors inside
                # a 0.02 K dead band and reject an isolated spike by median.
                error = room - predicted
                conductance = c[7] + (c[8] if boundary[1] is not None else 0.) + (c[9] if boundary[2] is not None else 0.)
                residuals.append(copysign(max(0., abs(error) - .02), error) * (cr + gf + gm + conductance))
        slab = f * slab + (1 - f) * room + deposit * load
        wall = m * wall + (1 - m) * room
        previous = room
    if len(residuals) >= 3:
        # Attribute at most 8 W/m² to a latent mass gradient of at most
        # 1.5 K. No correction to measured room air, no repeated injection.
        limit = min(8., 1.5 * gm)
        wall += observe * max(-limit, min(limit, median(residuals))) / gm
    return previous, slab, wall


def initial_state(data, i, params):
    """Initialize only from the last twelve hours through origin i."""
    return _initialize(_history(data, i, params["area_m2"]), _coefficients(params), params)


def _scenario(data, i, length, area):
    history = _history(data, i, area)
    now = data.frames[i]
    fixed = _boundary(now, area)
    # A damped three-hour change, bounded also for an abrupt sensor jump.
    # No interpolation across missing neighboring measurements.
    def trend(key, limit):
        a, b = now.get(key), data.frames[i-3].get(key)
        return 0. if None in (a, b) else max(-limit, min(limit, a - b))

    out, hall, neighbor, _, pv, electric = fixed
    do, dh, dn = trend("outdoor", 4.), trend("hall", 1.), trend("neighbor", 1.)
    dynamic, held = [], []
    for h in range(1, length + 1):
        decay = exp(-h / 3)
        delta = 1 - decay
        # The contact at the origin, not next hour's measured open fraction.
        extra = (now["end_open"] * .65 ** h, pv * decay, electric * .5 ** h)
        dynamic.append((out + do * delta, None if hall is None else hall + dh * delta,
                        None if neighbor is None else neighbor + dn * delta, *extra))
        held.append((out, hall, neighbor, *extra))
    return history, dynamic, held


def _path(scenario, p, c):
    history, dynamic, held = scenario
    state = _initialize(history, c, p)
    load = history[-1][1]
    result = []
    for boundary in dynamic if p["dynamic"] else held:
        # A stopped pulse cannot add more energy. Stored heat persists.
        load *= p["continuation"]
        state = _advance(state, load, boundary, c)
        result.append(state[0])
    return result


def forecast(data, i, length, params):
    """Causal scenario. No access to measurements or commands after i."""
    if params.get("cycles"):
        from .room_physics_cycles import path, prepare
        return path(prepare(data, i, length, params), params, params["cycles"])
    return _path(_scenario(data, i, length, params["area_m2"]), params, _coefficients(params))


def reconstruct(data, i, length, params):
    """Replay realized inputs, kept entirely separate from predictions."""
    if i + length >= len(data.run) or data.run[i + length] < MEMORY + length:
        raise ValueError("Incomplete reconstruction window")
    state = initial_state(data, i, params)
    result = []
    for j in range(i + 1, i + length + 1):
        state = step(state, data.measured[j], data.frames[j], params)
        result.append(state[0])
    return result


def fit(data, cancelled=None, *, area_m2=1.):
    """Fit on phase zero, select on phase one, never evaluate phase two."""
    from .room_physics_opt_search import optimize

    if not isfinite(area_m2) or area_m2 <= 0:
        raise ValueError("Room area must be positive")
    return optimize(data, area_m2, cancelled)
