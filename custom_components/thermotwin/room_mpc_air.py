"""Incremental ventilation balance relative to the dry SHADOW trajectory."""

from bisect import bisect_right
from datetime import datetime, timedelta
from math import exp, expm1, log

from . import room_habits
from .room_mpc_physics import END
from .room_ventilation import AIR_HEAT_CAPACITY_WH_PER_M3_K as AIR

MIN = timedelta(minutes=1)


class Stores:
    """Air/fast surfaces and slower building mass, expressed as missing Wh.

    The common temperature mode decays by reduced envelope losses. Exchange
    only redistributes energy. Temperature rebound does not erase the debt.
    """

    def __init__(self, physics, key, zone, wh, duration, drop, half):
        room = physics.get("transfer", {}).get("room_by_zone", {}).get(key, {})
        area = zone["area_m2"]
        air = AIR * area * zone["height_m"]
        self.capacity = area * (physics["floor_wh_m2k"] + room.get("room_wh_m2k", physics["room_wh_m2k"]))
        conductance = area * room.get("loss_w_m2k", physics["loss_w_m2k"])
        self.leak = exp(-conductance / (60 * self.capacity))
        self.mix = exp(-log(2) / half)
        # Match the observed end-of-opening drop under uniform extraction.
        # The fast store includes surfaces that respond during the opening.
        spread = -expm1(-log(2) * duration / half) / (duration * (1 - self.mix))
        inverse = 1 / self.capacity
        self.fast = min(self.capacity, max(air, 1 / (inverse + max(0., drop / wh - inverse) / spread)))

    def step(self, total, contrast, removed):
        total = self.leak * total + removed
        contrast = self.leak * self.mix * contrast + removed
        slow_k = (total - contrast) / self.capacity
        return total, contrast, slow_k + contrast / self.fast


class ObservedResponse:
    """Single observed relaxation mode. No inferred slab mass or envelope loss."""

    capacity = None

    def __init__(self, zone, wh, duration, drop, half):
        self.mix = exp(-log(2) / half)
        spread = -expm1(-log(2) * duration / half) / (duration * (1 - self.mix))
        self.fast = max(AIR * zone["area_m2"] * zone["height_m"], wh * spread / drop)

    def step(self, total, contrast, removed):
        contrast = self.mix * contrast + removed
        return None, contrast, contrast / self.fast


def trajectory(model, rates):
    total = contrast = 0.
    loss = [0.]
    for removed in rates:
        total, contrast, drop = model.step(total, contrast, removed)
        loss.append(drop)
    return loss, total


def _minutes(value, origin):
    return min(180, max(0, round((datetime.fromisoformat(value) - origin) / MIN)))


def _choices(origin, scenario, vent, aligned):
    """One possible opening, never three independent charges."""
    center = scenario.get("start")
    p = scenario.get("probability_3h") if center else None
    status = vent.get("status", "unknown")
    gas = vent.get("probability") if status in ("due", "expected", "below") else None
    threshold = vent.get("threshold_at") if status in ("due", "expected") else None
    if p is None and (not threshold or gas is None):
        return []
    if p is None:
        p = gas
    elif gas is not None:
        # Correlated forecasts. Pool them instead of summing their risks.
        p = (p + gas) / 2
    if not p:
        return []
    peak = _minutes(center or threshold, origin)
    if aligned:
        peak = _minutes(aligned, origin)
    elif threshold:
        peak = round((peak + _minutes(threshold, origin)) / 2)
    left = min(peak, _minutes(scenario["earliest"], origin) if scenario.get("earliest") else max(0, peak-15))
    right = max(peak, _minutes(scenario["latest"], origin) if scenario.get("latest") else min(180, peak+15))
    weights = {}
    for minute, weight in ((left, .25), (peak, .5), (right, .25)):
        weights[minute] = weights.get(minute, 0.) + p * weight
    return sorted(weights.items())


def reserve(key, zone, physics, state, view, origin, entry, tz, bands, grace, aligned=None):
    """Build fresh conditional losses. Never carry hypothetical events across solves."""
    if state["window"] != "closed":
        return None
    presence = state.get("presence", {})
    if presence.get("status") == "available" and presence.get("occupancy") == "vacation":
        return None
    vent = state.get("vent", {})
    scenario = view.get("airing", {})
    profile = zone.get("ventilation", {})
    learned = entry.get("response") if entry and entry["cutoff"] <= origin else None
    if not physics and not learned:
        return None
    if learned and state.get("outside") is not None:
        delta = max(0., state["indoor"] - state["outside"])
        profile = profile | dict(duration_min=learned["duration"], n_eff=learned["exchange"],
                                 drop_k=delta * -expm1(-learned["rate"] * learned["duration"]))
    choices = _choices(origin, scenario, vent, aligned)
    duration = scenario.get("duration_min") or profile.get("duration_min")
    drop = scenario.get("drop_k")
    if drop is None:
        drop = profile.get("drop_k")
    wh = scenario.get("loss_wh")
    outside = state.get("outside")
    typical = None
    if outside is not None and profile.get("n_eff"):
        typical = AIR * zone["area_m2"] * zone["height_m"] * profile["n_eff"] * max(0., state["indoor"] - outside)
    if wh is None:
        wh = vent.get("loss_wh")
    if wh is None:
        wh = typical
    if wh == 0 or drop == 0:
        return dict(loss=[0.] * (END + 1), ordinary_loss=[0.] * (END + 1), events=[])
    if not (duration and wh and wh > 0 and drop and drop > 0):
        return None
    duration = max(1, round(duration))
    typical_half = min(480., max(5., learned["half"])) if learned else 60.
    half = (scenario.get("recovery_min") or typical_half * log(10, 2)) / log(10, 2)

    def response(energy, minutes, cooling, relaxation):
        if physics:
            return Stores(physics, key, zone, energy, minutes, cooling, relaxation)
        return ObservedResponse(zone, energy, minutes, cooling, relaxation)

    model = response(wh, duration, drop, half)
    rates = [0.] * END
    events, checks, alternatives = [], [], []
    exempt = [0.] * (END + 1)
    times = [r[0] for r in bands]
    conditional, _ = trajectory(model, [wh / duration] * min(duration, END) + [0.] * grace)
    probability = sum(p for _, p in choices)
    for start, weight in choices:
        end = start + duration
        due = end + grace
        events.extend(t for t in (start, end, due) if t <= END)
        for t in range(start, min(end, END)):
            rates[t] += wh * weight / duration
        for t in range(start, min(due, END+1)):
            exempt[t] += weight * conditional[t-start]
        if due <= END:
            low = bands[bisect_right(times, due)-1][1]
            if low is not None:
                # Size the advance reserve for the expected extraction.
                # A tiny chance must not command a full conditional pulse.
                checks.append((start, due, low + probability * conditional[-1], weight / probability))
        alternatives.append(dict(start=start, close=end, deadline=due, probability=weight))
    # Beyond three hours integrate the learned local opening hazard once
    # per slot. Suppress overlapping openings for the typical duration.
    ordinary = [0.] * END
    if entry and entry["cutoff"] <= origin and entry.get("events") and typical and (profile.get("drop_k") or 0) > 0:
        length = max(1, round(profile.get("duration_min") or duration))
        occupied = [(x["close"], x["probability"]) for x in alternatives]
        background = []
        for minute in range(180, END, 15):
            local = (origin + minute * MIN).astimezone(tz)
            hazard = room_habits._hazard(entry["table"], local.hour*4 + local.minute//15,
                                        local.weekday() >= 5, (), "time")
            occupied = [(end, p) for end, p in occupied if end > minute]
            weight = hazard * max(0., 1 - sum(p for _, p in occupied))
            background = [(end, p) for end, p in background if end > minute]
            normal = hazard * max(0., 1 - sum(p for _, p in background))
            background.append((minute + length, normal))
            occupied.append((minute + length, weight))
            for t in range(minute, min(END, minute+length)):
                ordinary[t] += typical * normal / length
                rates[t] += typical * weight / length
    if not choices and not any(rates):
        return None
    loss, debt = trajectory(model, rates)
    info = dict(response_source="history" if learned else "profile", observed_only=not physics,
                co2_status=vent.get("status", "unknown"), ppm=vent.get("ppm"),
                threshold_at=vent.get("threshold_at"), alternatives=alternatives,
                no_opening=max(0., 1-probability), loss_wh=wh, expected_wh=wh*probability,
                horizon_wh=sum(rates), remaining_wh=debt, fast_wh_k=model.fast, capacity_wh_k=model.capacity)
    # Stable long-range estimate, independent of today's CO2 and timing.
    if any(ordinary):
        background_model = response(typical, length, profile["drop_k"], typical_half)
        ordinary = trajectory(background_model, ordinary)[0]
    else:
        ordinary.append(0.)
    return dict(loss=loss, ordinary_loss=ordinary, events=events, reserve_checks=checks, reserve_info=info, exempt=exempt)
