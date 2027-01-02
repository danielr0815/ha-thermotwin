"""Finite-memory, passive estimate of floor and building heat relative to room air."""

from datetime import timedelta
from math import expm1, isfinite

from . import room_hydronics, room_physics_fit, room_physics_opt, room_thermal
from .room_gaps import command_value, span_overlaps
from .room_physics_storage import MEMORY

_HOUR = timedelta(hours=1)


def capture(config, zone, spans, hour, now, feedback, frame):
    """Align the last 12 hours of actual joint commands, room air and reliable ΔT.

    Ignore reconstructed gaps. An unknown active branch or missing measurement
    starts a new history. Never fill it with a fictitious zero-load period.
    """
    if not hour <= now < hour + _HOUR or not frame or frame.get("outdoor") is None:
        return None
    pump, indoor = config["pump"], zone["indoor"]
    paths = zone["paths"]
    valves = {k: config["circuits"][k]["valve"] for k in paths}
    entities = [pump, *sorted(set(valves.values()))]
    observed = {e: list(room_hydronics._command_spans(spans.get(e, ()))) for e in entities}
    observed[indoor] = [s for s in room_hydronics._chronological(spans.get(indoor, ()))
                        if 5 <= s.value <= 35]
    begin = now - MEMORY * _HOUR
    # ΔT intervals are already qualified by the single-valve return recovery
    # check. Insert their edges exactly, including fractional minutes.
    intervals = sorted((max(a, begin), min(b, now), k, spread)
                       for k, item in (feedback or {}).items() if k in paths
                       for a, b, spread in item.intervals if a < now and b > begin and 2 <= spread <= 40)
    cursor = None
    idx = 0
    history = []
    for left, right, samples in span_overlaps(observed, [indoor, *entities], begin, now):
        air = samples[0].value
        if left != cursor:
            history.clear()
        levels = dict(zip(entities, map(command_value, samples[1:]), strict=True))
        duties = {k: levels[pump] * levels[valve] for k, valve in valves.items()}
        nominal = room_physics_fit.load_w_m2(config, zone, duties)
        if nominal is None:
            history.clear()
            continue
        while left < right:
            while idx < len(intervals) and intervals[idx][1] <= left:
                idx += 1
            end, load, measured = right, nominal, False
            if idx < len(intervals):
                a, b, k, spread = intervals[idx]
                if left < a:
                    end = min(end, a)
                else:
                    end = min(end, b)
                    if duties[k] == 1 and sum(duties.values()) == 1:
                        load *= spread / room_thermal.REFERENCE_K
                        measured = True
            history.append(((end-left) / _HOUR, air, load, measured))
            left = end
        cursor = right
    if not history or cursor != now:
        return None
    return dict(history=history, frame=frame | dict(opened=0.))


def reconstruct(history, indoor, params):
    """Condition the two latent nodes on each causal, held air observation.

    Solve C dT/dt = G (air - T) + q exactly between changes. An air update
    never overwrites a latent temperature or deposits extra hydraulic heat.
    Energy is signed Wh/m² above the air at the end of the observation.
    """
    cf, cm = params["floor_capacity"], params["mass_capacity"]
    gf, gm = params["floor_exchange"], params["mass_exchange"]
    if (not history or not 5 <= indoor <= 35 or not all(map(isfinite, (cf, cm, gf, gm)))
            or not (cf > 0 and cm > 0 and gf > 0 and gm >= 0)):
        return None
    floor = mass = history[0][1]
    hours = measured = supplied = 0.
    for h, air, q, observed in history:
        if not (0 < h <= MEMORY and 5 <= air <= 35 and 0 <= q <= 1e7):
            return None
        hours += h
        measured += h if observed else 0.
        supplied += h * q
        floor += -expm1(-gf * h / cf) * (air - floor + q / gf)
        mass += -expm1(-gm * h / cm) * (air - mass)
        if not (5 <= floor <= 60 and 5 <= mass <= 35 and hours <= MEMORY + 1e-8):
            return None
    if not gm:
        mass = indoor
    floor_energy, mass_energy = cf * (floor-indoor), cm * (mass-indoor)
    if not isfinite(floor_energy) or not isfinite(mass_energy):
        return None
    return dict(status="estimated" if hours >= MEMORY - 1e-8 else "partial",
                hours=hours, measured_minutes=60 * measured, input_wh_m2=supplied,
                air_c=indoor, floor_c=floor, mass_c=mass,
                floor_wh_m2=floor_energy, mass_wh_m2=mass_energy)


def baseline(estimate, frame, params, base):
    """Replace the near-term baseline, which already includes previous heat.

    Add only future pulses downstream. Fade back to the existing weather
    baseline between six and twelve hours. Do not extrapolate old openings.
    """
    state = estimate["air_c"], estimate["floor_c"], estimate["mass_c"]
    boundary = room_physics_opt._boundary(frame, params["area_m2"])
    coefficients = room_physics_opt._coefficients(params, 1)
    values = list(base)
    for t in range(1, min(len(base), MEMORY * 60)):
        state = room_physics_opt._advance(state, 0., boundary, coefficients)
        weight = min(1., (MEMORY * 60 - t) / 360)
        values[t] += weight * (state[0] - base[t])
        if not isfinite(values[t]):
            raise ValueError("Invalid storage projection")
    return values
