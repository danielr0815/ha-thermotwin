"""Private, separately versioned calibration experiments. No active profile writes."""
from copy import deepcopy
from math import isfinite

from homeassistant.helpers.storage import Store

from . import room_hydraulics, room_hydraulics_supply
from .installation_profile import fingerprint
from .observe_store import instant

PRIMARY = {'knx_vl_total_c', 'knx_vl_total_age_s'}
NUMBERS = PRIMARY | {"ts", "stable_s", "power_w", "knx_vl_age_s", "knx_rl_age_s",
           "knx_vl_fbh_c", "knx_rl_c", "primary_lph", "supply_c", "return_c"}
REQUIRED = NUMBERS - PRIMARY - {"primary_lph", "supply_c", "return_c"}


def storage(hass, entry_id):
    return Store(hass, 1, f"thermotwin_calibration_{entry_id}", private=True, atomic_writes=True,
                 serialize_in_event_loop=False)


def _isolated(inputs):
    intervals = sorted((p["ts"]-p["stable_s"], p["ts"], key)
                       for key, item in inputs.items() for p in item["points"]
                       if p["solo"] and p["stable_s"] >= 0)
    end, previous = -1e20, None
    for start, stop, key in intervals:
        if start <= end and key != previous:
            raise ValueError("Conflicting single-circuit intervals")
        previous, end = key, max(stop, end)


def validate(state):
    if (not isinstance(state, dict) or state.keys() != empty().keys()
            or type(state["revision"]) is not int or state["revision"] < 0
            or not isinstance(state["stored"], dict)
            or not isinstance(state["scope"], str) or not isinstance(state["inputs"], dict)
            or not isinstance(state["facades"], dict)
            or any(type(v) not in (int, float) or not 0 <= v <= 10000 for v in state["facades"].values())
            or not isinstance(state["versions"], list) or len(state["versions"]) > 3):
        raise ValueError("Invalid local calibration")
    for item in state["inputs"].values():
        if (not isinstance(item, dict) or type(item.get("locked")) is not bool
                or not isinstance(item.get("points"), list) or len(item["points"]) > 512):
            raise ValueError("Invalid local measurements")
        room_hydraulics.calibrate(item["points"])
    _isolated(state["inputs"])
    for identity, block in state["stored"].items():
        if block.keys() != {"inputs", "facades", "versions"}:
            raise ValueError("Unexpected calibration archive")
        validate(empty() | block | dict(scope=identity))
    for version in state["versions"]:
        instant(version["through"])
    fingerprint(state)
    return state


def scope(profile):
    # Relearning the forecast alone does not invalidate hydraulic evidence.
    return fingerprint([profile.get(k) for k in (
        "pressure_stage", "pump", "supply", "circuits", "signal_ids", "physics", "_binding_scope"
    )] + [{k: [z.get("area_m2"), z["paths"]] for k, z in profile["zones"].items()}])


def empty():
    return dict(revision=0, scope=None, inputs={}, facades={}, versions=[], stored={})


def current(state, profile):
    identity = scope(profile)
    if state["scope"] != identity:
        stored = state["stored"].copy()
        if state["scope"] and (state["inputs"] or state["facades"]):
            stored[state["scope"]] = {k: state[k] for k in ("inputs", "facades", "versions")}
        return empty() | stored.pop(identity, {}) | dict(scope=identity, revision=state["revision"], stored=stored)
    return state


def change(state, profile, payload, now):
    state = current(state, profile)
    if (payload.keys() != {"scope", "version", "circuit", "operation", "value"}
            or payload["scope"] != state["scope"] or type(payload["version"]) is not int
            or payload["version"] != state["revision"]):
        raise ValueError("Calibration changed. Refresh first.")
    key, op, value = (payload[k] for k in ("circuit", "operation", "value"))
    if op == "facade" and isinstance(key, str) and key in profile["zones"]:
        updated = deepcopy(state)
        if value is None:
            updated["facades"].pop(key, None)
        elif type(value) in (float, int) and 0 <= value <= 10000:
            updated["facades"][key] = value
        else:
            raise ValueError("Invalid gross facade area")
        updated["revision"] += 1
        updated["versions"] = []
        return updated
    if not isinstance(key, str) or key not in profile["circuits"]:
        raise ValueError("Unknown circuit")
    updated = deepcopy(state)
    inputs = updated["inputs"]
    item = inputs.setdefault(key, dict(locked=False, points=[]))
    if op == "lock" and type(value) is bool:
        item["locked"] = value
    elif op == "reset" and value is True and not item["locked"]:
        item["points"] = []
    elif (op == "balance" and not item["locked"] and profile.get("pressure_stage") == 1
          and isinstance(value, list) and 1 <= len(value) <= 512):
        for row in value:
            if (not isinstance(row, dict) or not REQUIRED <= row.keys()
                    or row.keys() - NUMBERS - {"trial", "solo", "pressure_stage"}
                    or not isinstance(row.get("trial"), str) or not 1 <= len(row["trial"]) <= 64
                    or type(row.get("solo")) is not bool
                    or any(type(row[k]) not in (int, float) or not -1e11 <= row[k] <= 1e11
                           for k in row.keys() & NUMBERS)
                    or row["ts"] > now.timestamp()):
                raise ValueError("Invalid thermal balance record")
        room_hydraulics.calibrate(value)
        item["points"] = deepcopy(value)
        _isolated(inputs)
    else:
        raise ValueError("Invalid calibration operation or locked circuit")
    updated["revision"] += 1
    updated["versions"] = []
    return updated


def settings(state, profile):
    active = current(state, profile)
    return dict(scope=active["scope"], version=active["revision"], stage=profile.get("pressure_stage"),
                facades={k: active["facades"].get(k) for k in profile["zones"]},
                versions=[v["through"] for v in active["versions"]],
                circuits={k: dict(configured=c["flow_lph"], locked=active["inputs"].get(k, {}).get("locked", False),
                                  count=len(active["inputs"].get(k, {}).get("points", [])))
                          for k, c in profile["circuits"].items()})


def record(state, profile, result):
    updated = deepcopy(current(state, profile))
    version = dict(source=result.get("source"), through=result["through"], model=result["model"],
                   flows=result["hydraulics"]["circuits"],
                   rooms={k: z["trial"].get("params") for k, z in result["zones"].items()})
    updated["versions"] = [v for v in updated["versions"] if v["through"] != version["through"]][-2:] + [version]
    return updated


def selection_start(zone):
    seasonal = zone.get("trial", {}).get("seasonal_selection")
    return seasonal + "T00:00:00Z" if seasonal else zone["split"]["selection_start"]


def survey(profile, inputs, zones):
    result = room_hydraulics.survey(profile)
    for key, entry in inputs.items():
        path = result["circuits"][key]
        path["locked"] = entry["locked"]
        if not entry["points"] or result["pressure_stage"] != 1:
            continue
        # A later meter reading must never enter fitting or model selection.
        cutoffs = [selection_start(zones[z]) for z, room in profile["zones"].items()
                   if key in room["paths"]]
        cutoff = min(instant(t).timestamp() for t in cutoffs) if cutoffs and all(cutoffs) else 0
        points = [p for p in entry["points"] if p["ts"] < cutoff]
        estimate = room_hydraulics.calibrate(points, route_m=profile["circuits"][key]["length_m"],
                                            inner_mm=(profile.get("physics") or {}).get("inner_mm"))
        path["balance"] = {k: v for k, v in estimate.items() if k != "trials"}
        path["excluded"] = len(entry["points"]) - len(points)
        rate = estimate["flow_lph"]
        if (not entry["locked"] and path["flow_lph"] and rate and .01 <= rate <= 2000
                and "single_trial" not in estimate["limitations"]
                and not profile["circuits"][key]["shared"]):
            path["trial_lph"] = rate
    # Primary supply is common to all circuits. No correction crosses the mixer.
    primary = [p | {"trial": f"{len(key)}:{key}:{p['trial']}"}
               for key, entry in inputs.items() for p in entry["points"] if p["solo"] and p["stable_s"] >= 600 and PRIMARY <= p.keys()]
    if primary and result["pressure_stage"] == 1:
        check = room_hydraulics_supply.calibrate_supply(primary)
        result["primary_supply"] = {k: v for k, v in check.items() if k != "trials"}
    return result


def reproject(data, hours, zone, hydraulics):
    """Adjust only the network candidate. Keep the paired HA reference unchanged."""
    ratios = {k: p["trial_lph"]/p["flow_lph"] for k, p in hydraulics["circuits"].items()
              if k in zone["paths"] and "trial_lph" in p}
    if not ratios:
        return
    for i, hour in enumerate(hours):
        if not data.run[i]:
            continue
        for key, ratio in ratios.items():
            factor = zone["paths"][key]["fraction"] / zone["area_m2"]
            power = hour["path_w"][key]
            data.measured[i] += power * (ratio - 1) * factor
            if not isfinite(data.measured[i]) or data.measured[i] < -1e-8:
                raise ValueError("Invalid recalibrated energy")
            data.measured[i] = max(0., data.measured[i])
