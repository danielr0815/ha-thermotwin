"""Recompute a hypothetical shared plan from evidence available at report time."""

from datetime import timedelta
from math import ceil, fsum, isfinite

from .observe_quality import utc_text
from .room_heat_plan import heat_plan, hourly_baseline
from .room_joint_plan import joint_plan
from .room_shadow import HORIZONS, response_hours
from .room_thermal import predict

_QUARTER = timedelta(minutes=15)


def projection(model, snapshot, weather):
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
    heat = [fsum(gains[key] * duty * response_hours(left, right, h)
                 for key, left, right, duty in snapshot["elapsed"]) for h in range(1, 49)]
    # Only a new opening can introduce a dip not yet in the hourly features.
    # Decay the observed residual with a provisional one-hour half-life.
    dry = [base[min(i, 23)] + correction[min(i, 23)] + heat[i] + snapshot["dip"] * .5**i
           for i in range(48)]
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
        try:
            dry, heat, correction = projection(model, state, weather)
        except OverflowError:
            return None
        if not all(map(isfinite, dry)):
            return None
        paused = state["window"] == "open"
        vent = state["vent"]
        plan = heat_plan(schedule=model["schedule"], baseline=None, hourly=dry[:24],
                         groups={} if paused else model["groups"], hour=hour, now=now, ventilation=vent)
        current[key] = dict(shadow_plan=plan, ventilation={"3": vent}, paused=paused, tail_baseline=dry[24:])
        details[key] = dict(active_groups=sorted(state["active"]), window=state["window"],
                            slab_wh_m2=state["slab"], weather_delta_24_k=correction[-1],
                            ventilation=plan["ventilation"], baseline_c=dry, elapsed_delta_k=heat)
    result = joint_plan(config=config, current=current, hour=hour, now=now)
    first = utc_text(hour + ceil((now - hour) / _QUARTER) * _QUARTER)
    next_groups = next((p["groups"] for p in result["intervals"] if p["start"] == first), [])
    for key, zone in config["zones"].items():
        groups = zone["shadow"]["groups"]
        result["zones"][key].update(details[key], next_groups=[g for g in next_groups if g in groups])
    return result | dict(calculated_at=utc_text(now), weather_hours=len(weather),
                         missing_weather_hours=[h for h in range(1, 25) if h not in weather],
                         pump_running=any(s["pump"] for s in snapshots.values()), next_start=first)
