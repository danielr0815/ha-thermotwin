"""Experimental SHADOW-only stop search, conditional on the other planned runs."""

from math import ceil, floor, isfinite
from time import monotonic

from . import room_physics_observer as observer, room_physics_opt as network
from .room_mpc_physics import END, normalize, replay
from .room_mpc_score import Reference, _curve, _delta, _gap, _interp


def response(spans, params, *, frame=None):
    """Increment relative to identical weather, history and internal gains.

    By linearity, both trajectories start with the same stored heat. Only
    future valve power differs. Integrate every fractional stroke exactly
    into minute bins before the implicit RC step.
    """
    watts = [0.] * END
    for start, stop, left, right in spans:
        slope = (right - left) / (stop - start)
        for t in range(floor(start), ceil(stop)):
            a, b = max(t, start), min(t + 1, stop)
            watts[t] += (b-a) * (left + slope * ((a+b)/2-start))
    c = network._coefficients(params | dict(background=0.), 1)
    # Omit unavailable boundary conductances in both linear trajectories.
    boundary = (0., 0. if frame is None or frame.get("hall") is not None else None,
                0. if frame is None or frame.get("neighbor") is not None else None, 0., 0., 0.)
    state = (0., 0., 0.)
    values = [0.]
    for load in watts:
        state = network._advance(state, load, boundary, c)
        if not isfinite(state[0]):
            raise ValueError("Nonfinite pulse response")
        values.append(state[0])
    return values


def _groups(profile, args, key, paths, fallback=None):
    zone = profile["zones"][key]
    groups = {}
    for group, spec in args["groups"].items():
        valve = profile["circuits"][group]["valve"]
        rates = {k: paths.get(k, {}).get("trial_lph", c.get("flow_lph"))
                 for k, c in profile["circuits"].items() if c["valve"] == valve}
        parts = {k: zone["paths"][k]["fraction"] for k in rates if k in zone["paths"]}
        flow = sum(rates.values()) if all(rates.values()) else None
        density = 0.
        if parts and (not flow or None in parts.values() or not spec["spread_k"]):
            if fallback is None or not spec["gains"].get(key):
                return None
            fallback.add(group)
        elif parts:
            density = (1.163 * spec["spread_k"] * sum(rates[k]*part for k, part in parts.items())
                       / zone["area_m2"])
        elif spec["zone"] == key:
            return None
        # Both the configured and trial hydraulics must admit an edit.
        groups[group] = spec | {"gains": spec["gains"] | {key: density}, "flow_lph": flow}
    return groups


def _rank(ref, delta):
    """Conservative comparison over the same 48 h including later pulses."""
    gap = error = excess = 0.
    previous = 0
    i = 0
    for t in sorted(set(range(1, END+1)) | set(ref.times[1:])):
        _, low, nominal, high = ref.bands[i]
        h = (t-previous)/60
        if low is not None:
            gap += _gap(low-_interp(ref.comfort, previous)-_interp(delta, previous),
                        low-_interp(ref.comfort, t)-_interp(delta, t), h)
        if nominal is not None:
            x = nominal-_interp(ref.air, previous)-_interp(delta, previous)
            y = nominal-_interp(ref.air, t)-_interp(delta, t)
            error += h * (x*x+x*y+y*y)/3
        if i+1 < len(ref.times) and t == ref.times[i+1]:
            i += 1
            high = min(high, ref.bands[i][-1])
        excess = max(excess, _interp(ref.base, t)+_interp(delta, t)-high)
        previous = t
    return excess, gap, error


def _estimates(survey, snapshots):
    estimates = {}
    for key, snapshot in (snapshots or {}).items():
        sample = (snapshot or {}).get("observer")
        trial = survey["zones"].get(key, {}).get("trial", {})
        if not sample or not trial.get("params") or trial.get("reasons"):
            continue
        estimate = observer.reconstruct(sample["history"], snapshot["indoor"], trial["params"])
        if estimate:
            estimates[key] = estimate | dict(applied=False, experimental=True, validation=trial["status"])
    return estimates


def compare(profile, args, result, survey, stamp, *, budget_s=1.5, snapshots=None, storage=None):
    """Independent one-room perturbations. Never merge them into a pump plan."""
    estimates = _estimates(survey, snapshots)
    if storage is not None:
        storage.update(estimates)
    if not result.get("minute_verified") or result["status"] not in ("ok", "limited"):
        return {}
    deadline = monotonic() + budget_s
    sequence = tuple((p["start"], p["end"], p["group"]) for p in result["pulses"])
    output = {}
    paths = survey["hydraulics"]["circuits"]
    refs = {k: Reference(zone) for k, zone in args["zones"].items()}
    original = replay(sequence, **args)
    if original is None:
        return {}
    for key, ref in refs.items():
        trial = survey["zones"].get(key, {}).get("trial", {})
        params = trial.get("params")
        zone = args["zones"][key]
        runs = [r for r in sequence if args["groups"][r[2]]["zone"] == key]
        if not runs or not params or trial.get("reasons") or zone["blocked"]:
            continue
        fallback = set()
        groups = _groups(profile, args, key, paths, fallback)
        if not groups:
            continue
        # A shared valve with an unknown branch must never be treated
        # as just its metered sibling. Hold its old response for comparison.
        if runs[0][2] in fallback:
            continue
        legacy = {g: spec | {"gains": spec["gains"] | {key: 0.}} if g not in fallback else spec
                  for g, spec in args["groups"].items()}
        start, stop, group = runs[0]
        if replay(sequence, **(args | dict(groups=groups))) is None:
            continue
        # Keep the original references intact for the independent safety checks.
        estimate = estimates.get(key)
        frame = None
        if (estimate and estimate["hours"] >= .5 and estimate["input_wh_m2"] > 0
                and snapshots[key].get("window") == "closed"):
            frame = snapshots[key]["observer"]["frame"]
            base = observer.baseline(estimate, frame, params, ref.base)
            ref = Reference(zone | dict(base=base))
        best = None
        checked = 0
        limited = False
        for offset in (0, -15, 15, -5, 5, -1, 1, -30, 30):
            if monotonic() >= deadline:
                limited = True
                break
            end = stop + offset
            if not start < end <= END or (offset and end > END - 360):
                continue
            candidate = normalize([(start, end, group), *(r for r in sequence if r != runs[0])])
            if len(candidate) != len(sequence):
                continue
            trace = replay(candidate, **(args | dict(groups=groups)))
            if trace is None:
                continue
            delta = response(trace.heat[key], params, frame=frame)
            if fallback:
                other = replay(candidate, **(args | dict(groups=legacy)))
                if other is None:
                    continue
                for piece in _curve(other.heat[key]):
                    if piece[0] >= END:
                        delta[END] += _delta(piece, END)
                        break
                    for t in range(ceil(piece[0]), ceil(piece[1])):
                        delta[t] += _delta(piece, t)
            rank = (*_rank(ref, delta), end)
            checked += 1
            if best and rank >= best[0]:
                continue
            if offset:
                # The original solver still guards direct caps and weekly
                # terminal heat, also for changed parallel closing strokes.
                check = replay(candidate, **args)
                if check is None or any(
                    other.score(check.heat[k], set(range(END+1)) | other.events,
                                direct=check.direct[k])["added_excess_k"] > 1e-9
                    for k, other in refs.items() if check.heat[k] != original.heat[k]
                ):
                    continue
            dry = [b+d for b, d in zip(ref.base, delta, strict=True)]
            until = min([END, end+360, *(max(end, r[0]) for r in runs[1:] if r[1] > end)])
            peak = max([end, until, *range(ceil(end), ceil(until))], key=lambda t: _interp(dry, t))
            best = rank, dict(group=group, start=stamp(start), end=stamp(end), reference_end=stamp(stop),
                              off_c=_interp(dry, end), peak_c=_interp(dry, peak), peak_at=stamp(peak),
                              through=stamp(until), rise_k=_interp(dry, end)-_interp(dry, start),
                              hybrid=bool(fallback), estimated_spread=groups[group]["estimated_spread"], excess_k=rank[0])
        if best:
            if estimate:
                if frame is not None:
                    end = best[0][-1]
                    estimate.update(applied=True, correction_off_k=_interp(ref.base, end)-_interp(zone["base"], end))
                best[1]["storage"] = estimate
            output[key] = best[1] | dict(checked=checked, limited=limited, validation=trial["status"],
                                         trained_through=survey.get("through"), experimental=True)
    return output
