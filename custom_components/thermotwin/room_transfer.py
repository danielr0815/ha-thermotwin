"""Optional passive circuit water → screed → surface → shared room balance."""

from collections import Counter
from datetime import timedelta

from .room_gaps import FLOW_SETTLE, command_value, span_overlaps
from .room_hydronics import _chronological, _command_spans

MIN = timedelta(minutes=1)


def validate(raw, zones, number, capacity):
    required = {"skin_wh_m2k", "conduction_w_m2k"}
    if not isinstance(raw, dict) or not required <= raw.keys() <= required | {"surface_by_zone", "weights", "room_by_zone"}:
        raise ValueError("Invalid surface model")
    skin = number(raw["skin_wh_m2k"], .01, 1000)
    if skin >= capacity:
        raise ValueError("Surface must leave positive core capacity")
    surfaces, weights = raw.get("surface_by_zone", {}), raw.get("weights", {})
    rooms = raw.get("room_by_zone", {})
    if any(not isinstance(d, dict) or d.keys() - zones.keys() for d in (surfaces, weights, rooms)):
        raise ValueError("Unknown air zone")
    result = dict(skin_wh_m2k=skin, conduction_w_m2k=number(raw["conduction_w_m2k"], .01, 1000),
                  surface_by_zone={k: number(v, .01, 100) for k, v in surfaces.items()}, weights={})
    if rooms:
        result["room_by_zone"] = {}
        for key, room in rooms.items():
            if not isinstance(room, dict) or room.keys() != {"room_wh_m2k", "loss_w_m2k"}:
                raise ValueError("Expected a complete local room balance")
            result["room_by_zone"][key] = dict(room_wh_m2k=number(room["room_wh_m2k"], .1, 1000),
                                                loss_w_m2k=number(room["loss_w_m2k"], 0, 100))
    for key, parts in weights.items():
        own = {k for k, path in zones[key]["paths"].items() if path["own"]}
        if not isinstance(parts, dict) or parts.keys() != own:
            raise ValueError("Specify a relative area for every owned circuit")
        result["weights"][key] = {k: number(v, .001, 10000) for k, v in parts.items()}
    return result


def step(state, branches, flows, hours, area, params, outside, measured=None, returns=None):
    """Eliminate series nodes into one implicit room equation (W, Wh/K, h).

    A qualified return replaces the modelled outlet in the water enthalpy
    flux during replay only. Never add that energy to the screed again.
    """
    stores, room = state
    t = params["transfer"]
    cr = area * params["room_wh_m2k"] / hours
    loss = area * params["loss_w_m2k"]
    rhs, diagonal = cr * room + loss * outside, cr + loss
    terms = []
    for (water, core, skin), (valve, capacity, link, rated, part, key) in zip(stores, branches, strict=True):
        flow = rated * flows[valve]
        cw = capacity / hours
        outlet = returns.get(key) if returns else None
        advected = flow * (params["supply_c"] - (outlet if outlet is not None else 0))
        den = cw + link + (flow if outlet is None else 0)
        x, y = (cw * water + advected) / den, link / den
        cc = part * (params["floor_wh_m2k"] - t["skin_wh_m2k"]) / hours
        conduct = part * t["conduction_w_m2k"]
        den = cc + conduct + link * (1 - y)
        a, b = (cc * core + link * x) / den, conduct / den
        cs = part * t["skin_wh_m2k"] / hours
        surface = part * params["surface_w_m2k"]
        den = cs + surface + conduct * (1 - b)
        u, v = (cs * skin + conduct * a) / den, surface / den
        rhs += surface * u
        diagonal += surface * (1 - v)
        terms.append((x, y, a, b, u, v))
    room = rhs / diagonal if measured is None else measured
    result = []
    for x, y, a, b, u, v in terms:
        skin = u + v * room
        core = a + b * skin
        result.append((x + y * core, core, skin))
    if returns:
        for previous, updated, branch in zip(stores, result, branches, strict=True):
            # An imposed heat flux is inadmissible if the water would be
            # hotter than every heat source, including stored heat.
            if (returns.get(branch[-1]) is not None
                    and updated[0] > max(params["supply_c"], room, *previous) + 1e-9):
                return step(state, branches, flows, hours, area, params, outside, measured)
    return result, room


def settled_runs(config, spans, valve, start, now):
    """Reject stale or contradictory snapshots before starting the clock."""
    settle = max(FLOW_SETTLE, config["physics"]["open_min"] * MIN)
    entities = [config["pump"], valve]
    observed = {k: list(_command_spans(spans.get(k, ()))) for k in entities}
    cursor = None
    for left, right, pair in span_overlaps(observed, entities, start, now):
        if not all(command_value(s) == 1 for s in pair):
            cursor = None
            continue
        if left != cursor:
            ready = left + settle
        cursor = right
        if right > ready:
            yield max(left, ready), right, ready


def return_history(config, keys, spans, start, now):
    """Only original paired measurements after full, uninterrupted demand."""
    supply = config.get("supply")
    if not supply:
        return
    counts = Counter(c["return_sensor"] for c in config["circuits"].values())
    for key in keys:
        circuit = config["circuits"][key]
        back = circuit["return_sensor"]
        if not back or back == supply or counts[back] != 1 or circuit["shared"] or not circuit["flow_lph"]:
            continue
        temperatures = {e: list(_chronological(spans.get(e, ()))) for e in (supply, back)}
        for left, right, ready in settled_runs(config, spans, circuit["valve"], start, now):
            for a, b, (hot, cold) in span_overlaps(temperatures, [supply, back], max(left, ready), right):
                if (min(hot.measurement_at or hot.start, cold.measurement_at or cold.start) >= ready
                        and 10 <= cold.value < hot.value <= 60 and 2 <= hot.value - cold.value <= 40):
                    yield a, b, key, cold.value
