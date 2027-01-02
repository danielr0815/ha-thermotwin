"""Passive identification of an effective room RC model from complete UTC hours.

A single aggregate heat input avoids attributing shared valves to individual
circuits. Flow and supply/return spread are proxies, so the scale of the
effective capacity and conductance is conditional on the hydraulic assumptions.
Future inputs are scenarios, never future measurements. No result grants control.
"""
from collections import defaultdict
from dataclasses import dataclass
from math import exp, expm1, log1p, sqrt, sumprod

from . import installation_fit as history
from . import room_thermal, room_physics_storage as storage
from .installation_fit_solver import check
from .observe_quality import utc
from .room_shadow import HORIZONS

_MEMORY = storage.MEMORY
_DELAYS = (0.5, 1., 2., 4., 6., 8.)
_PRIOR_DELAY = 4.


def _supported(profile, zone):
    # A shared valve cannot operate a known path in isolation from a sibling
    # whose flow at this pump stage is unknown.
    blocked = {c["valve"] for c in profile["circuits"].values() if not c.get("flow_lph")}
    return [k for k in zone["paths"] if profile["circuits"][k]["valve"] not in blocked]


def load_w_m2(profile, zone, duties):
    """Nominal heat density for simultaneous pump/valve duties by circuit.

    Use the same reference spread as the Recorder projection. Never
    replace missing hydraulic evidence with an arbitrary nominal flow.
    """
    if not zone.get("area_m2"):
        return None
    supported = _supported(profile, zone)
    valves = {}
    watts = 0.
    for key, part in zone["paths"].items():
        circuit = profile["circuits"][key]
        duty = duties.get(key)
        if (type(duty) not in (int, float) or not 0 <= duty <= 1 or part["fraction"] is None
                or valves.setdefault(circuit["valve"], duty) != duty):
            return None
        if duty:
            if key not in supported:
                return None
            watts += 1.163 * circuit["flow_lph"] * room_thermal.REFERENCE_K * duty * part["fraction"]
    return watts / zone["area_m2"]


def _kernel(delay):
    # Normalized, finite geometric response: conserve the pulse energy and
    # never reach beyond the same 12 completed hours available to OBSERVE.
    weights = [exp(-age / delay) for age in range(_MEMORY, -1, -1)]
    total = sum(weights)
    return tuple(value / total for value in weights)


def predict(params, indoor_c, outdoor_c, loads_w_m2, *, past_w_m2=(), interior_c=None):
    """Return successive hourly room temperatures, oldest first, at held weather.

    Both power series run oldest to newest. The optional past ends at the
    origin. A shorter past explicitly models a cold start before that series.
    """
    tau, delay = params["cooling_tau_h"], params["delay_tau_h"]
    gain, background = params["heating_gain_k_per_wh_m2"], params["background_k_per_h"]
    past, future = list(past_w_m2)[-_MEMORY:], list(loads_w_m2)
    if not (4 <= tau <= 1000 and 0.5 <= delay <= 8 and 0 < gain <= 0.2
            and -1 <= background <= 1 and -100 <= indoor_c <= 100 and -100 <= outdoor_c <= 100
            and all(type(q) in (float, int) and 0 <= q <= 1e7 for q in past + future)):
        raise ValueError("Invalid physical scenario")
    separate = "interior_fraction" in params
    if separate:
        stored = storage.stored_heat(past, delay)
        fraction = params["interior_fraction"]
        if not 0 <= fraction <= 1 or interior_c is not None and not -100 <= interior_c <= 100:
            raise ValueError("Invalid thermal boundary")
        # No inner observation means no inferred initial gradient to that boundary.
        outdoor_c += fraction * ((indoor_c if interior_c is None else interior_c) - outdoor_c)
    else:
        kernel = _kernel(delay)
    cooling = -expm1(-1 / tau)
    inputs = [0.] * (_MEMORY - len(past)) + past + future
    air = indoor_c
    result = []
    for i in range(len(future)):
        if separate:
            stored, released = storage.floor_step(stored, future[i], delay)
        else:
            released = sumprod(kernel, inputs[i:i + _MEMORY + 1])
        air += cooling * (outdoor_c - air) + gain * released + background
        result.append(air)
    return result


@dataclass(slots=True)
class _Series:
    frames: list
    measured: list
    nominal: list
    run: list
    phases: list
    starts: list


def _series(profile, key, zone, hours, starts, test_after, cancelled):
    frames, measured, nominal, runs = [], [], [], []
    for i, hour in enumerate(hours):
        if not i % 256:
            check(cancelled)
        frame = hour["zones"].get(key)
        load = load_w_m2(profile, zone, hour.get("duties", {}))
        valid = load is not None and history._usable(frame) and not frame.get("indoor_held")
        observed = 50 * (frame["own"] + frame["cross"]) if valid else None
        valid = valid and 0 <= observed <= 1e7 and load <= 1e7
        contiguous = i and starts[i] == starts[i-1] + history._HOUR
        runs.append((runs[-1] if contiguous else 0) + 1 if valid else 0)
        frames.append(frame)
        measured.append(observed)
        nominal.append(load)
    phases, split = history._split(starts, runs, test_after)
    return _Series(frames, measured, nominal, runs, phases, starts), split


def _response(data, indices, dx, dq, dy, wx, wq):
    """Unregularized slopes and sensitivity to the removal of UTC days.

    This is a linearized perturbation diagnostic, not a confidence interval.
    Separate commanded heat from weather before testing its observed effect.
    """
    xx, qq, xq = sumprod(wx, dx), sumprod(wq, dq), sumprod(wx, dq)
    det = xx * qq - xq * xq
    xy, qy = sumprod(wx, dy), sumprod(wq, dy)
    loss, gain = (xy * qq - qy * xq) / det, (qy * xx - xy * xq) / det
    days = defaultdict(float)
    for i, a, b, y, wa, wb in zip(indices, dx, dq, dy, wx, wq, strict=True):
        days[data.starts[i].date()] += (y - loss * a - gain * b) * (xx * wb - xq * wa) / det
    sensitivity = sqrt(sum(value**2 for value in days.values()))
    return loss, gain, sensitivity


def _estimate(data, indices, delay, cancelled):
    """Huber IRLS on the hourly energy balance, centered to remove the offset.

    Diagnose both independent variations *before* weak prior regularization.
    Reject solutions outside the physical box instead of publishing clipped
    gains when another heat source or thermostat confounds the observations.
    """
    kernel = _kernel(delay)
    x, q, y = [], [], []
    for i in indices:
        if not i % 256:
            check(cancelled)
        now, prev = data.frames[i], data.frames[i-1]
        x.append(prev["outdoor"] - prev["indoor"])
        q.append(sumprod(kernel, data.measured[i-_MEMORY:i+1]))
        y.append(now["indoor"] - prev["indoor"])
    weights = [1.] * len(x)
    for _ in range(6):
        check(cancelled)
        n = sum(weights)
        mx, mq, my = (sumprod(weights, col) / n for col in (x, q, y))
        dx, dq, dy = ([v - mean for v in column] for column, mean in ((x, mx), (q, mq), (y, my)))
        wx = [w * v for w, v in zip(weights, dx, strict=True)]
        wq = [w * v for w, v in zip(weights, dq, strict=True)]
        xx, qq, xq = sumprod(wx, dx), sumprod(wq, dq), sumprod(wx, dq)
        det = xx * qq - xq * xq
        if det <= 0 or det < n * max(qq * 0.25**2, xx * 0.5**2):
            return None, "insufficient_independent_variation"
        evidence = dict(temperature_rms_k=sqrt(det / (n * qq)), heat_rms_w_m2=sqrt(det / (n * xx)))
        # Two weak pseudo-observations around a 72 h room and 100 Wh/m²K.
        xx, qq = xx + 2, qq + 50
        xy, qy = sumprod(wx, dy) + 2 / 72, sumprod(wq, dy) + 50 / 100
        det = xx * qq - xq * xq
        cooling, gain = (xy * qq - qy * xq) / det, (qy * xx - xy * xq) / det
        background = my - cooling * mx - gain * mq
        weights = [0.15 / max(0.15, abs(a * cooling + b * gain - c))
                   for a, b, c in zip(dx, dq, dy, strict=True)]
    if not (-expm1(-1 / 1000) < cooling < -expm1(-1 / 4) and 0 < gain <= 0.2 and abs(background) <= 1):
        return None, "outside_physical_bounds"
    # A weak prior alone can give an unheated room a positive fitted gain.
    loss, raw_gain, sensitivity = _response(data, indices, dx, dq, dy, wx, wq)
    if loss <= 0 or raw_gain <= max(1e-4, 2 * sensitivity):
        return None, "uncertain_heat_response"
    evidence.update(unregularized_gain_k_per_wh_m2=raw_gain, gain_sensitivity_k_per_wh_m2=sensitivity)
    tau = -1 / log1p(-cooling)
    # Exact zero-order hold for room loss over 1 h: gain = (1 - exp(-1/tau)) / H.
    conductance = cooling / gain
    params = dict(cooling_tau_h=tau, delay_tau_h=delay, heating_gain_k_per_wh_m2=gain,
                  background_k_per_h=background, effective_conductance_w_m2_k=conductance,
                  effective_capacity_wh_m2_k=tau * conductance)
    return (params, evidence), None


def _origins(data, phase, cancelled):
    """All target hours in one block, with continuous history across its origin."""
    for i in range(_MEMORY - 1, len(data.frames) - 1):
        if not i % 256:
            check(cancelled)
        if data.phases[i+1] != phase or data.run[i] < _MEMORY:
            continue
        length = 0
        for h in HORIZONS:
            j = i + int(h)
            if j >= len(data.frames) or data.phases[j] != phase or data.run[j] < _MEMORY + int(h):
                break
            length = int(h)
        if length:
            yield i, length


def _scenario(data, i, length, params):
    origin = data.frames[i]
    past = data.measured[i-_MEMORY+1:i+1]
    if "recurrent_w_m2" in params:
        # Alternative scenario for intermittent external operation. This is
        # an independent training estimate, never added to pulse survival.
        future = [params["recurrent_w_m2"]] * length
    elif "continuation" in params:
        # Residual floor heat is in the state already. Only an ongoing
        # input can add a new dose, weighted by learned run survival.
        future = [past[-1] * params["continuation"] ** h for h in range(1, length + 1)]
    else:
        future = [sum(past) / _MEMORY] * length  # frozen v1 comparison
    return predict(params, origin["indoor"], origin["outdoor"], future, past_w_m2=past,
                   interior_c=origin.get(params.get("interior_source")))


def _select(data, indices, cancelled, loss=None):
    """Identify delay from observed excitation within the calibration block.

    Only this system identification step replays the known calibration
    commands. Forecast testing below has no access to future commands.
    """
    scores, candidates, issues = {}, {}, set()
    for delay in _DELAYS:
        if loss is None:
            candidate, issue = _estimate(data, indices, delay, cancelled)
        else:
            candidate = storage.heat_response(data, indices, loss, delay, cancelled)
            issue = None if candidate else "uncertain_heat_response"
        if issue:
            issues.add(issue)
            continue
        errors = {h: [] for h in HORIZONS}
        for i, length in _origins(data, 1, cancelled):
            origin = data.frames[i]
            temperatures = predict(candidate[0], origin["indoor"], origin["outdoor"],
                                   data.measured[i+1:i+length+1] if loss else data.nominal[i+1:i+length+1],
                                   past_w_m2=data.measured[i-_MEMORY+1:i+1],
                                   interior_c=origin.get(candidate[0].get("interior_source")))
            for h in HORIZONS:
                if int(h) <= length:
                    errors[h].append(abs(temperatures[int(h)-1] - data.frames[i+int(h)]["indoor"]))
        if len(errors["1"]) < 24:
            return None, {}, ["insufficient_selection"]
        # Score the average hourly drift. Otherwise uncertain held weather at
        # 24 h can outweigh the whole observed short-term heating response.
        means = [sum(e) / (len(e) * int(h)) for h, e in errors.items() if e]
        scores[delay] = sum(means) / len(means)
        candidates[delay] = candidate
    if not candidates:
        return None, {}, sorted(issues)
    best = min(scores, key=scores.get)
    # When errors are practically tied, prefer the generic delay. Make the
    # ambiguity visible instead of reporting a precise time constant.
    tied = [d for d in scores if scores[d] <= scores[best] + 0.001]
    choice = min(tied, key=lambda d: abs(d - _PRIOR_DELAY))
    params, evidence = candidates[choice]
    evidence.update(delay_identified=len(tied) == 1 and len(candidates) > 1,
                    selection_mae_k_per_h={str(d): score for d, score in scores.items()})
    return params, evidence, []


def _identify(data, train, idle, cancelled):
    """Select the entire causal forecast on calibration days only."""
    base, evidence, reasons = _select(data, train, cancelled)
    candidates = [(base, evidence)] if base else []
    for loss in idle:
        params, details, _ = _select(data, train, cancelled, loss)
        if params:
            candidates.append((params, details))
    if not candidates:
        return None, {}, reasons

    survival = storage.continuation(data, train)
    recurrent = storage.recurrent_load(data, train)
    ranked = []
    for params, details in candidates:
        forecasts = [dict(params, continuation=p) for p in sorted({0., survival})]
        # Keep the frozen v1 option in contention, especially for continuous
        # operation with no observable start/stop statistics.
        if params is base:
            forecasts.append(dict(params, trailing_mean=True))
        if recurrent:
            forecasts.append(dict(params, recurrent_w_m2=recurrent))
        for trial in forecasts:
            errors = {h: [] for h in HORIZONS}
            for i, length in _origins(data, 1, cancelled):
                values = _scenario(data, i, length, trial)
                for h in HORIZONS:
                    if int(h) <= length:
                        errors[h].append(abs(values[int(h)-1] - data.frames[i+int(h)]["indoor"]))
            means = {h: sum(e) / len(e) for h, e in errors.items() if e}
            ranked.append((sum(means.values()) / len(means), trial, details, means))
    _, result, details, scores = min(ranked, key=lambda row: row[0])
    return result, dict(details, selection_forecast_mae_k=scores,
                        balance="separate" if "interior_fraction" in result else "joint",
                        continuation_observed=survival), []


def _score(rows):
    return (dict(test=len(rows), test_days=len({r[0] for r in rows}))
            | history._errors([r[2] for r in rows if r[2] is not None])
            | history._errors([r[3] for r in rows if r[3] is not None], "previous_")
            | history._errors([r[4] for r in rows], "persistence_"))


def _test(data, models, params, incumbent, cancelled):
    rows = {h: [] for h in HORIZONS}
    for i, length in _origins(data, 2, cancelled):
        temperatures = _scenario(data, i, length, params) if params else None
        reference = _scenario(data, i, length, incumbent) if incumbent else None
        indoor = data.frames[i]["indoor"]
        features = room_thermal.thermal_features(data.frames[i-_MEMORY+1:i+1][::-1],
                                                data.starts[i] + history._HOUR)
        for h in HORIZONS:
            if int(h) > length:
                break
            j = i + int(h)
            target = data.frames[j]["indoor"]
            error = temperatures[int(h)-1] - target if temperatures else None
            previous = models.get(h)
            old = (room_thermal.predict(indoor, features, previous) - target
                   if previous and previous != {"intercept": 0} else None)
            if reference is not None:
                old = reference[int(h)-1] - target
            rows[h].append((data.starts[j].date(), any(data.nominal[i+1:j+1]), error, old, indoor - target))
    return {h: _score(values) | dict(heating=_score([r for r in values if r[1]]),
                                     inactive=_score([r for r in values if not r[1]]))
            for h, values in rows.items()}


def fit(profile, hours, *, cancelled=None, test_after=None, incumbent=None):
    """Identify independent passive candidates and paired chronological errors."""
    check(cancelled)
    starts = history._timeline(hours, cancelled)
    test_after = utc(test_after) if test_after is not None else None
    zones = {}
    for key, zone in profile["zones"].items():
        check(cancelled)
        supported = _supported(profile, zone)
        full = load_w_m2(profile, zone, {k: float(k in supported) for k in zone["paths"]})
        data, split = _series(profile, key, zone, hours, starts, test_after, cancelled)
        train = [i for i, run in enumerate(data.run) if run > _MEMORY and not data.phases[i]
                 and not any(data.frames[j]["opened"] or data.frames[j]["end_open"] for j in (i-1, i))]
        train_days = len({starts[i].date() for i in train})
        heating_days = len({starts[i].date() for i in train if data.nominal[i]})
        returns = sum(data.frames[i]["stable"] > 0 for i in train)
        reasons = []
        if not full or full > 1e7 or not any(zone["paths"][k]["own"] for k in supported):
            reasons.append("missing_hydraulics")
        if len(train) < 96 or train_days < 5:
            reasons.append("insufficient_training")
        if heating_days < 5:
            reasons.append("few_heating_days")
        if sum(not data.nominal[i] for i in train) < 12:
            reasons.append("insufficient_idle_hours")
        if not any(abs(data.frames[i]["indoor"] - data.frames[i-1]["indoor"]) >= 0.01 for i in train):
            reasons.append("no_temperature_variation")
        params, evidence = None, {}
        idle = storage.idle_models(data, train, cancelled)
        if not reasons:
            params, evidence, reasons = _identify(data, train, idle, cancelled)
        evidence["idle_candidates"] = idle
        if params:
            params.update(full_load_w_m2=full, full_gain_k_per_h=full * params["heating_gain_k_per_wh_m2"],
                          supported_paths=supported,
                          excluded_paths=sorted(zone["paths"].keys() - set(supported)))
        metrics = _test(data, zone.get("models", {}), params, (incumbent or {}).get(key), cancelled)
        reasons.extend(f"test_{h}h" for h, score in metrics.items() if score["test"] < 24 or score["test_days"] < 2)
        zones[key] = dict(status="insufficient" if reasons else "tested", params=params, split=split,
                          metrics=metrics, reasons=reasons, train=len(train), train_days=train_days,
                          heating_days=heating_days, stable_return_hours=returns, evidence=evidence)
    check(cancelled)
    return dict(zones=zones)
