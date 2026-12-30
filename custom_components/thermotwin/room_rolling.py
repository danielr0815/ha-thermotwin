"""Recompute a hypothetical shared plan from evidence available at report time."""

from datetime import timedelta
from math import ceil, fsum, isfinite

from . import room_airing
from .observe_quality import utc_text
from .room_heat_plan import heat_plan, hourly_baseline
from .room_hydronics import elapsed_pulses
from .room_joint_plan import joint_plan
from .room_shadow import HORIZONS, response_hours
from .room_thermal import predict

_QUARTER = timedelta(minutes=15)


def projection(model, snapshot, weather, *, details=None):
    """Update the no-new-heat trajectory without crediting any earlier plan."""
    fits = model["baseline"]
    features = snapshot["features"]
    base = hourly_baseline({h: predict(snapshot["air"], features, fits[h]) for h in HORIZONS})
    # Coefficients describe a 10 K outside-minus-inside difference. Missing
    # hours persist the observed outside value, never a future measurement.
    slopes = hourly_baseline({h: max(0., fits[h].get("outside_10k", 0.)) / 10 for h in HORIZONS})
    gap = 0.
    correction = []
    for h, slope in enumerate(slopes, 1):
        gap += weather.get(h, snapshot["outside"]) - snapshot["outside"]
        correction.append(slope * gap / h)
    # Completed hours are in the fitted storage features. Integrate only
    # overlapping pump/valve requests since the hour boundary, once per valve.
    gains = {key: group["gain_k_per_h"] for key, group in model["groups"].items()}
    pulses = [(left, right, gains[key] * duty) for key, left, right, duty in snapshot["elapsed"]]
    pulses.extend(elapsed_pulses(snapshot, model["groups"]))
    heat = [fsum(power * response_hours(left, right, h) for left, right, power in pulses)
            for h in range(1, 49)]
    # Only a new opening can introduce a dip not yet in the hourly features.
    # Decay the observed residual with a provisional one-hour half-life.
    dry = [base[min(i, 23)] + correction[min(i, 23)] + heat[i] + snapshot["dip"] * .5**i
           for i in range(48)]
    if "shared_ventilation" in snapshot:
        delta = room_airing.adjustment(snapshot, base)
        elapsed, measured = snapshot["airing_elapsed"]
        replaced = room_airing.replaced_heat(snapshot, pulses)
        if measured is not None:
            presence = snapshot["presence"]["delta_k"]["1"] if "presence" in snapshot else 0.
            delta[0] -= replaced + elapsed * (correction[0] + presence)
        if details is not None:
            details["shared_ventilation"] = snapshot["shared_ventilation"] | {
                "delta_k": delta, "replaced_heat_k": replaced,
            }
        dry = [x + d for x, d in zip(dry, delta, strict=True)]
    # This is stored heat at the report instant. The stability pass replaces
    # only the elapsed pulses, so the residual must stay in the baseline.
    if "slab_delta_k" in snapshot:
        dry = [x + d for x, d in zip(dry, snapshot["slab_delta_k"], strict=True)]
    if "presence" in snapshot:
        delta = hourly_baseline(snapshot["presence"]["delta_k"])
        # Beyond the last fitted hour let the residual fade to zero by hour 48.
        delta.extend(delta[23] * (48 - h) / 24 for h in range(25, 49))
        dry = [x + d for x, d in zip(dry, delta, strict=True)]
    return dry, heat, correction


def rolling_plan(*, config, snapshots, hour, now, weather):
    """All zones share the same instant. An unknown required input suspends the comparison."""
    if not hour <= now < hour + timedelta(hours=1):
        return None
    current, details = {}, {}
    for key, zone in config["zones"].items():
        state = snapshots.get(key)
        if not state:
            return None
        model = zone["shadow"]
        details[key] = {}
        try:
            dry, heat, correction = projection(model, state, weather, details=details[key])
        except OverflowError:
            return None
        if not all(map(isfinite, dry)):
            return None
        paused = state["window"] == "open"
        vent = state["vent"]
        indoor = state.get("indoor", state["air"])
        plan = heat_plan(schedule=model["schedule"], baseline=None, hourly=dry[:24], indoor=indoor,
                         groups={} if paused else model["groups"], hour=hour, now=now, ventilation=vent)
        current[key] = dict(shadow_plan=plan, ventilation={"3": vent}, indoor=indoor,
                            paused=paused, tail_baseline=dry[24:])
        details[key].update(active_groups=sorted(state["active"]), window=state["window"],
                            slab_wh_m2=state["slab"], weather_delta_24_k=correction[-1],
                            ventilation=plan["ventilation"], baseline_c=dry, elapsed_delta_k=heat)
        if "return_feedback" in state:
            details[key]["return_feedback"] = state["return_feedback"]
        if "slab_feedback" in state:
            details[key]["slab_feedback"] = state["slab_feedback"]
        if "presence" in state:
            details[key]["presence"] = state["presence"]
        if "cold_reference" in state:
            details[key]["cold_reference"] = state["cold_reference"]
    result = joint_plan(config=config, current=current, hour=hour, now=now)
    first = utc_text(hour + ceil((now - hour) / _QUARTER) * _QUARTER)
    next_groups = next((p["groups"] for p in result["intervals"] if p["start"] == first), [])
    for key, zone in config["zones"].items():
        groups = zone["shadow"]["groups"]
        result["zones"][key].update(details[key], next_groups=[g for g in next_groups if g in groups])
    return result | dict(calculated_at=utc_text(now), weather_hours=len(weather),
                         missing_weather_hours=[h for h in range(1, 25) if h not in weather],
                         pump_running=any(s["pump"] for s in snapshots.values()), next_start=first)
