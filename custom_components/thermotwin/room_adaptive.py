"""Read-only conversion between Recorder evidence, the MPC search and the panel."""

from bisect import bisect_right
from datetime import datetime, timedelta, timezone
from math import ceil, log2
from zoneinfo import ZoneInfo

from . import room_airing, room_habits, room_mpc, room_mpc_air
from .comfort import comfort_ceiling
from .observe_quality import utc_text
from .room_heat_plan import _band
from .room_joint_plan import group_flows
from .room_stability import _inputs
from .room_thermal import REFERENCE_K

MIN = timedelta(minutes=1)
END = 2880
TEMP = ("minimum_c", "nominal_c", "maximum_c")


def validate_preview(data, config, now):
    if isinstance(data, dict):
        data = {"maximum_c": None} | data
    if not isinstance(data, dict) or set(data) != {"zone", "start", "end", "grace_minutes", *TEMP}:
        raise ValueError("Invalid SHADOW preview fields")
    if not isinstance(data["zone"], str) or data["zone"] not in (config or {}).get("zones", {}):
        raise ValueError("Unknown preview zone")
    maximum = data["maximum_c"]
    if not all(type(data[k]) in (int, float) for k in TEMP[:2]) or not (
        5 <= data["minimum_c"] <= data["nominal_c"] <= 35
        and (maximum is None or type(maximum) in (int, float) and data["nominal_c"] <= maximum <= 35)
    ):
        raise ValueError("Invalid preview temperatures")
    if not all(isinstance(data[k], str) for k in ("start", "end")):
        raise ValueError("Invalid preview dates")
    start, end = (datetime.fromisoformat(data[k]) for k in ("start", "end"))
    grace = data["grace_minutes"]
    if (any(t.utcoffset() is None or t.second or t.microsecond for t in (start, end))
            or not now < start < end <= now + END * MIN
            or type(grace) is not int or not 0 <= grace <= 1380 or grace * MIN >= end - start):
        raise ValueError("Invalid preview interval or deadline")
    return data | dict(start=start, end=end)


def _bands(schedule, now, preview, recovery):
    tz = ZoneInfo(schedule["timezone"])
    periods = schedule["periods"]
    cuts = {0, recovery, END}
    if hasattr(periods, "intervals"):
        cuts.update((t - now) / MIN for t, *_ in periods.intervals(now, now + END * MIN))
    else:
        cuts.update(m for m in range(1, END) if (now + m*MIN).astimezone(tz).minute == 0)
    if preview:
        due = preview["start"] + preview["grace_minutes"] * MIN
        cuts.update((t - now) / MIN for t in (preview["start"], due, preview["end"]))
    rows = []
    for minute in sorted(t for t in cuts if 0 <= t <= END):
        at = now + minute * MIN
        if preview and preview["start"] <= at < preview["end"]:
            period, ready = preview, at >= due
        else:
            period, ready = _band(periods, at.astimezone(tz))
        band = (period["minimum_c"] if minute >= recovery else None,
                period["nominal_c"] if ready else None, comfort_ceiling(period["maximum_c"]))
        if not rows or rows[-1][1:] != band:
            rows.append((minute, *band))
    return rows


def _tail(schedule, now):
    """After the endpoint, recheck every maximum for a full weekly cycle."""
    limits = []
    for day in (2, 4, 6, 8):
        offset = day * 1440
        for t, _, _, high in _bands(schedule, now + offset*MIN, None, 0):
            if not limits or high != limits[-1][1]:
                limits.append((offset+t, high))
    return limits


def _night_windows(model, origin, zone, previous):
    """Only explicit nightly reductions qualify, never an arbitrary low band."""
    rule = model.get("night_setback")
    if not rule:
        return []
    tz = ZoneInfo(model["schedule"]["timezone"])
    local = origin.astimezone(tz)
    high = rule["maximum_c"]
    limits = [(t, cap) for t, _, _, cap in zone["bands"]] + zone["tail"][1:]
    # The last weekly tail transition may be the start of a night.
    # Resolve its actual end beyond the sampled tail before qualifying it.
    if limits[-1][1] == high:
        offset = 10 * 1440
        limits.extend((offset + t, cap) for t, _, _, cap in
                      _bands(model["schedule"], origin + offset*MIN, None, 0) if t > 0)
    windows = []
    for day in range(11):
        start = (local + timedelta(days=day)).replace(hour=rule["start_hour"], minute=0, fold=0)
        end = (start + timedelta(days=1)).replace(hour=rule["end_hour"], fold=0)
        a, b = ((t.astimezone(timezone.utc) - origin) / MIN for t in (start, end))
        if not 0 < a < b or a > 10 * 1440:
            continue
        i = next((i for i, (t, _) in enumerate(limits) if t == a), None)
        if not i or limits[i-1][1] <= high or limits[i][1] != high:
            continue
        if any(cap != high for t, cap in limits if a <= t < b):
            continue
        if not any(t == b and cap > high for t, cap in limits):
            continue
        # A single absolute cap for the entire night. A warmer reforecast
        # must never replenish an allowance already used by earlier pulses.
        series = zone["base"]
        floor = min(series[min(int(a), END):min(ceil(b), END)+1])
        stamp = utc_text(start.astimezone(timezone.utc))
        cap = min(rule["ceiling_c"], max(high, floor) + rule["residual_k"],
                  previous.get(stamp, rule["ceiling_c"]), limits[i-1][1])
        windows.append((a, b, high, cap, stamp))
    return windows



def _night_permission(model, origin, bands, i):
    """Only explicit night policy can relax an existing ceiling."""
    rule = model.get("night_setback", {})
    if not rule.get("morning_preheat"):
        return None
    high = rule["maximum_c"]
    end, _, _, maximum = bands[i]
    if maximum <= high or bands[i-1][3] != high:
        return None
    tz = ZoneInfo(model["schedule"]["timezone"])
    local = (origin + end * MIN).astimezone(tz)
    if (local.hour, local.minute) != (rule["end_hour"], 0):
        return None
    night = (local - timedelta(days=1)).replace(hour=rule["start_hour"], fold=0)
    start = max(0, (night.astimezone(timezone.utc) - origin) / MIN)
    if start == 0:
        # A restart inside the night must not turn a different weekly
        # period into an opt-in. Reconstruct the original wall-clock edge.
        before = night.astimezone(timezone.utc) - MIN
        full_night = _bands(model["schedule"], before, None, 0)
        stop = (origin + end*MIN - before) / MIN
        if (full_night[0][3] <= high
                or not any(t == 1 and cap == high for t, _, _, cap in full_night)
                or any(cap != high for t, _, _, cap in full_night if 1 <= t < stop)):
            return None
    if not any(t == start and cap == high for t, _, _, cap in bands):
        return None
    if any(cap != high for t, _, _, cap in bands if start <= t < end):
        return None
    if start and max(b for b in bands if b[0] < start)[3] <= high:
        return None
    return start, high


def _preheat(model, origin, args, key):
    """Latest full-flow start for each rising minimum, in real minutes."""
    from .room_mpc_score import _curve, _delta

    from .room_mpc_physics import disabled

    zone = args["zones"][key]
    limits = args["limits"]
    settings = limits["stability"]
    if zone["blocked"]:
        return []
    bands = zone["bands"]
    available = [g for g in args["groups"].values()
                 if g["gains"][g["zone"]] > 0 and not disabled(g, args["zones"], limits)]
    slots, flow = limits.get("max_groups"), limits.get("max_flow_lph")
    shared = len({g["zone"] for g in available}) > 1 and (
        (slots is not None and len(available) > slots)
        or (flow is not None and sum(g["flow_lph"] for g in available) > flow))
    # Keep the non-dominated flow/gain combinations for each valve count.
    # A single large circuit may displace two stronger combined circuits.
    frontier = {0: [(0., 0., ())]}
    for name, group in args["groups"].items():
        if group["zone"] != key or group not in available:
            continue
        for count in sorted(frontier, reverse=True):
            if slots is not None and count >= slots:
                continue
            cost = group["flow_lph"] if flow is not None else 0.
            choices = frontier.get(count + 1, []) + [
                (used + cost, gain + group["gains"][key], keys + (name,))
                for used, gain, keys in frontier[count] if flow is None or used + cost <= flow
            ]
            if not choices:
                continue
            kept = []
            for item in sorted(choices, key=lambda x: (x[0], -x[1])):
                if not kept or item[1] > kept[-1][1]:
                    kept.append(item)
            # Bound memory for exceptionally large manifolds.
            if len(kept) > 1024:
                kept = [kept[i * (len(kept)-1) // 1023] for i in range(1024)]
            frontier[count+1] = kept
    selected = max((x for choices in frontier.values() for x in choices),
                   key=lambda x: (x[1], -x[0]))[2]
    own = [args["groups"][name] for name in selected]
    if not own:
        return []
    opening = settings["opening_minutes"]
    ceilings = {a: cap for a, cap in zone.get("tail", ()) if a > END}
    ceilings.update({a: cap for a, _, _, cap in bands})
    ordered = sorted(ceilings.items())
    ceiling_before = {at: previous for (_, previous), (at, _) in zip(ordered, ordered[1:])}
    residual = {(a, high): cap for a, _, high, cap, _ in zone.get("night_windows", ())}

    def latest_start(t, value):
        deficit = value - (zone["base"][int(t)] - zone.get("ordinary_loss", zone["loss"])[int(t)])
        if deficit <= 0:
            return int(t)

        # Continuous heating up to the deadline can leave too much
        # heat at the next lower ceiling. Estimate the latest start using
        # the longest pulse that fits the remaining headroom.
        # Full joint replay still checks every intermediate extremum.
        # Test the next reduction, irrespective of the local hour.
        limit = next(((at, cap) for at, cap in ordered if at > t and cap < ceiling_before[at]), None)

        def response(left, stop):
            heat = []
            for group in own:
                gain = group["gains"][key]
                pos = group["position"] if left == 0 else 0.
                full = min(stop, left + opening * (1 - pos))
                if full > left:
                    heat.append((left, full, gain * pos, gain * min(1., pos + (full-left)/opening)))
                if full < stop:
                    heat.append((full, stop, gain, gain))
            pieces = list(_curve(heat))
            return lambda at: _delta(next(p for p in pieces if p[0] <= at < p[1]), at)

        def enough(left):
            pulse = response(left, t)
            if pulse(t) < deficit:
                return False
            if limit is None:
                return True
            at, cap = limit
            cap = residual.get((at, cap), cap)
            remaining = cap - zone["base"][min(int(at), END)]
            if pulse(at) <= remaining:
                return True
            # For a fixed start both contributions grow monotonically
            # with duration. Test the shortest effective input.
            lo, hi = left, int(t)
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if response(left, mid)(t) >= deficit:
                    hi = mid
                else:
                    lo = mid
            stop = max(hi, left + settings["minimum_run_minutes"])
            return stop <= t and response(left, stop)(at) <= remaining

        left, right = 0, int(t)
        while right - left > 1:
            mid = (right + left) // 2
            if enough(mid):
                left = mid
            else:
                right = mid
        return left

    # Later steps can constrain several preceding leads. Solve each only once.
    starts = {}
    windows = []
    for i, (end, low, _, maximum) in enumerate(bands):
        if not i or low is None or bands[i-1][1] is None or low <= bands[i-1][1]:
            continue
        # A change in the nominal value or grace alone does not reset the lead.
        start = bands[i-1][0]
        for prior in reversed(bands[:i-1]):
            if prior[1] != bands[i-1][1]:
                break
            start = prior[0]
        permission = _night_permission(model, origin, bands, i)
        high = None
        if permission is not None:
            start, high = permission
        # Each step gets its own deadline. A later rise may already need
        # heat during this lead, even across midnight or a civil-time fold.
        targets = [(end, low)]
        for t, value, _, cap in bands[i+1:]:
            if value is None or value < targets[-1][1] or (high is not None and cap <= high):
                break
            if value > targets[-1][1]:
                targets.append((t, value))
        latest = end
        due = end
        for t, value in targets:
            if t not in starts:
                starts[t] = latest_start(t, value)
            left = max(int(start), starts[t])
            if left < latest:
                latest, due = left, t
        if latest < end:
            windows.append((start, latest, end, due, high, maximum, tuple(targets), shared, selected))
    return windows


def _series(points):
    """Piecewise linear interpolation. Persist the final available estimate."""
    times = [p[0] for p in points]
    result = []
    for m in range(END + 1):
        i = bisect_right(times, m)
        if i == 0 or i == len(times):
            result.append(points[0 if not i else -1][1])
        else:
            a, x = points[i-1]
            b, y = points[i]
            result.append(x + (y-x) * (m-a) / (b-a))
    return result


def _loss(view, now, entry, tz, profile):
    """Short conditional trajectory, then expected loss from future independent slots."""
    scenario = view.get("airing", {})
    loss = [0.] * (END + 1)
    events = set()
    if scenario.get("forecast") and view.get("forecast"):
        def relative(rows):
            return [((datetime.fromisoformat(t) - now) / MIN, value) for t, value in rows]

        dry = _series(relative(view["forecast"]))
        wet_points = relative(scenario["forecast"])
        wet = _series(wet_points)
        probability = scenario["probability_3h"]
        loss = [max(0., d-w) * probability for d, w in zip(dry, wet, strict=True)]
        last = max(0, min(END, ceil(wet_points[-1][0])))
        recovery = scenario.get("recovery_min") or 60 * log2(10)
        for t in range(last+1, END+1):
            loss[t] = loss[last] * 10**(-(t-last)/recovery)
        start = (datetime.fromisoformat(scenario["start"]) - now) / MIN
        events.update((start, start + scenario["duration_min"]))
    if entry and entry["cutoff"] <= now and entry.get("events"):
        drop = scenario.get("drop_k") or profile.get("drop_k") or 0.
        if drop <= 0:
            return loss, sorted(t for t in events if 0 < t < END)
        duration = max(1., scenario.get("duration_min") or profile.get("duration_min") or 15)
        half = (scenario.get("recovery_min") or 60 * log2(10)) / log2(10)
        # 3–6 h: individual weighted openings. Later: aggregate each hour.
        for m in (*range(180, 360, 15), *range(360, END, 60)):
            survival = 1.
            width = 15 if m < 360 else 60
            for offset in range(0, width, 15):
                local = (now + (m+offset)*MIN).astimezone(tz)
                survival *= 1 - room_habits._hazard(entry["table"], local.hour*4 + local.minute//15,
                                                   local.weekday() >= 5, (), "time")
            power = drop * (1 - survival)
            for i in range(1, min(END-m, ceil(duration+10*half))+1):
                loss[m+i] += power * min(1., i/duration) * 2**(-max(0., i-duration)/half)
    return loss, sorted(t for t in events if 0 < t < END)


def prepare(config, snapshots, hour, now, reference, current, *, preview=None, habits=None, manual=()):
    limits = config["shadow_joint"]
    settings = limits["stability"]
    origin = now.replace(second=0, microsecond=0)
    if origin < now:
        origin += MIN
    _, positions, ages, bases = _inputs(config, snapshots, hour, now, reference, settings,
                                         (origin-now).total_seconds())
    flows = group_flows(config)
    groups, zones = {}, {}
    reserve = settings.get("anticipate_ventilation")
    shared = (room_airing.scenarios(snapshots, config["zones"], origin)
              if reserve and limits.get("shared_ventilation") else {})
    for key, zone in config["zones"].items():
        state = snapshots[key]
        schedule = zone["shadow"]["schedule"]
        view = current[key].get("timeline", {})
        loss, events = _loss(view, origin, habits[1].get(key) if habits else None,
                             ZoneInfo(habits[2] if habits else schedule["timezone"]), zone.get("ventilation", {}))
        # Hourly means are interpolation anchors, never additional heat inputs.
        offset = (hour-origin) / MIN
        base = _series([(0, state["indoor"])] + [(offset+30+60*i, v)
                       for i, v in enumerate(bases[key]["baseline_c"]) if offset+30+60*i > 0])
        close = state.get("last_window_closed_at")
        opened = state["window"] == "open"
        recovery = settings.get("ventilation_recovery_minutes", 60)
        if opened:
            recovery += view.get("airing", {}).get("duration_min") or 0
        elif close:
            recovery += (close-origin) / MIN
        else:
            recovery = 0
        bands = _bands(schedule, origin, preview if preview and preview["zone"] == key else None, recovery)
        zones[key] = dict(base=base, loss=loss, events=events, bands=bands, tail=_tail(schedule, origin), blocked=key in manual or opened)
        if reserve:
            storage = room_mpc_air.reserve(
                key, zone, config.get("physics"), state, view, origin, habits[1].get(key) if habits else None,
                ZoneInfo(habits[2] if habits else schedule["timezone"]), bands,
                settings.get("ventilation_recovery_minutes", 60), shared.get(key, {}).get("opening"),
            )
            if storage:
                zones[key].update(storage)
            elif shared.get(key, {}).get("status") == "away" or (
                state.get("presence", {}).get("status") == "available"
                and state["presence"].get("occupancy") == "vacation" and not opened
            ):
                zones[key].update(loss=[0.] * (END + 1), ordinary_loss=[0.] * (END + 1), events=[])
        if state["window"] == "closed" and "ordinary_loss" not in zones[key] and view.get("airing", {}).get("forecast"):
            # Retain the conditional curve even if no thermal mass or
            # exchange is known. It cannot order heat on its own.
            zones[key]["ordinary_loss"] = _loss(
                {}, origin, habits[1].get(key) if habits else None,
                ZoneInfo(habits[2] if habits else schedule["timezone"]), zone.get("ventilation", {})
            )[0]
        if "night_setback" in zone["shadow"] and preview is None:
            zones[key]["night_model"] = zone["shadow"]
        for group, model in zone["shadow"]["groups"].items():
            on, age = ages[group]
            feedback = state.get("return_feedback", {}).get(group, {})
            spread = feedback.get("spread_k") if feedback.get("status") == "active" else None
            gain = model["gain_k_per_h"]
            gains = {key: gain}
            branches = {k for k, c in config["circuits"].items()
                        if c["valve"] == config["circuits"][group]["valve"]}
            lengths = {other: sum(path["meters"] for k, path in target.get("paths", {}).items() if k in branches)
                       for other, target in config["zones"].items()}
            for other, length in lengths.items():
                if other != key and length and lengths[key]:
                    gains[other] = gain * length / lengths[key] * zone["area_m2"] / config["zones"][other]["area_m2"]
            groups[group] = dict(zone=key, gains=gains, flow_lph=flows[group], spread_k=spread or REFERENCE_K,
                                 estimated_spread=spread is None, on=on, age_min=age/60, position=positions[group])
    on, age = ages[None]
    return origin, dict(zones=zones, groups=groups, pump=dict(on=on, age_min=age/60), limits=limits)


# (elapsed minutes between searches, editable minutes). Every candidate
# still goes through the full 48 h physics and the terminal afterheat check.
CADENCE = ((1, 60), (5, 180), (15, 360), (30, 720), (60, 1440), (180, END))


def _due(old, origin, args, weather):
    if not old or not old.get("minute_verified") or old.get("status") not in ("ok", "limited"):
        return END, "initial"
    elapsed = (origin - datetime.fromisoformat(old["origin"])) / MIN
    if not 0 <= elapsed <= 10 or old["zones"].keys() != args["zones"].keys():
        return END, "expired"
    tolerance = args["limits"]["stability"]["switch_tolerance_k"]
    drift = ventilation = False
    for key, zone in args["zones"].items():
        row = old["zones"][key]
        if zone["blocked"] != row["blocked"]:
            return END, "lock"
        before = row.get("ventilation_reserve", {})
        after = zone.get("reserve_info", {})
        if (before.get("co2_status") != after.get("co2_status")
                or before.get("threshold_at") != after.get("threshold_at")):
            ventilation = True
        if abs(weather[key] - old.get("weather_anchor", {}).get(key, weather[key])) > tolerance:
            return END, "weather"
        # The first hour has one actual knot per minute, including minute 0.
        if abs(zone["base"][0] - row["points"][int(elapsed)][3]) > tolerance:
            drift = True
    stamps = old.get("searched_at", {})
    for period, horizon in reversed(CADENCE):
        last = stamps.get(str(horizon))
        if last is None or origin - datetime.fromisoformat(last) >= period * MIN:
            if horizon >= 360 and old.get("unfinished"):
                return max(horizon, old["unfinished"]), "resume"
            if ventilation and horizon < 360:
                return 360, "ventilation"
            if drift and horizon < 180:
                return 180, "temperature"
            return horizon, "periodic"
    if ventilation:
        return 360, "ventilation"
    return (180, "temperature") if drift else (60, "event")


def staged(args, old, origin, weather, *, preview=False):
    horizon, reason = (END, "preview") if preview else _due(old, origin, args, weather)
    previous = [((datetime.fromisoformat(p["start"])-origin)/MIN,
                 (datetime.fromisoformat(p["end"])-origin)/MIN, p["group"])
                for row in old.get("zones", {}).values() for p in row["pulses"]]
    anchors = {}
    args = args | {"zones": {k: dict(z) for k, z in args["zones"].items()}}
    for key, zone in args["zones"].items():
        zone.pop("night_windows", None)
        if not preview and "night_model" in zone:
            windows = _night_windows(zone["night_model"], origin, zone, old.get("night_caps", {}).get(key, {}))
            zone["night_windows"] = windows
            anchors[key] = {stamp: cap for _, _, _, cap, stamp in windows}
        model = {} if preview else zone.get("night_model", {})
        zone["preheat"] = _preheat(model, origin, args, key)
    result = room_mpc.solve(**args, previous=previous, horizon=horizon)
    if anchors:
        result["night_caps"] = anchors
    actual = result["optimized_minutes"]
    if actual > horizon:
        reason = "invalid_previous"
    stamps = dict(old.get("searched_at", {}))
    for _, span in CADENCE:
        if span <= max(60, actual):
            stamps[str(span)] = utc_text(origin)
    pending = old.get("unfinished", 0)
    if actual >= pending:
        pending = 0
    if not result["complete"]:
        pending = max(pending, actual)
    if pending and result["status"] == "ok":
        result.update(status="limited", complete=False, limited_reason="pending")
    result.update(searched_at=stamps, refresh_reason=reason, unfinished=pending,
                  weather_anchor=weather if actual == END else old.get("weather_anchor", weather))
    return result


def calculate(config, snapshots, hour, now, report, habits, context):
    preview = context.get("preview")
    if preview is not None:
        preview = validate_preview(preview, config, now)
    if not report.get("shadow_stable"):
        zones = {}
        if context.get("survey"):
            from .room_mpc_network import _estimates
            zones = {k: dict(blocked=True, storage_trial=v)
                     for k, v in _estimates(context["survey"], snapshots).items()}
        return dict(status="blocked", as_of=utc_text(now), zones=zones, complete=False)
    origin, args = prepare(config, snapshots, hour, now, report["shadow_rolling"], report["current"],
                           preview=preview, habits=habits, manual=context.get("manual", ()))
    old = context.get("previous") or {}
    revision = report["shadow_stable"]["stability"]["revision"]
    if old.get("revision") != revision or old.get("preview") or old.get("status") not in ("limited", "ok"):
        old = {}
    weather = {k: row.get("weather_delta_24_k", 0.) for k, row in report["shadow_rolling"]["zones"].items()}
    if "night_caps" in context:
        old = old | {"night_caps": context["night_caps"]}
    result = staged(args, old, origin, weather, preview=preview is not None)

    def stamp(t):
        return utc_text(origin + t*MIN) if t is not None else None

    if context.get("survey"):
        from . import room_mpc_network
        import logging

        try:
            estimates = {}
            comparison = room_mpc_network.compare(config, args, result, context["survey"], stamp,
                                                   snapshots=snapshots, storage=estimates)
            for key, estimate in estimates.items():
                result["zones"][key]["storage_trial"] = estimate
            for key, check in comparison.items():
                result["zones"][key]["network_trial"] = check
        except Exception:
            logging.getLogger(__name__).exception("Experimental pulse comparison unavailable")

    result.update(revision=revision, as_of=utc_text(now), origin=stamp(0), preview=preview is not None)
    grid = sorted({round(t) for t in result.pop("grid") if 0 <= t <= END})
    pulses = result.pop("pulses")
    for key, row in result["zones"].items():
        z = args["zones"][key]
        dry, air = row.pop("dry"), row.pop("air")
        times = [v[0] for v in z["bands"]]
        row.update(blocked=z["blocked"], pulses=[], points=[])
        if shift := row.get("reserve_shift"):
            for name in ("original_start", "start"):
                shift[name] = stamp(shift[name])
        if "reserve_info" in z:
            info = z["reserve_info"]
            row["ventilation_reserve"] = info | {"alternatives": [
                a | {field: stamp(a[field]) for field in ("start", "close", "deadline")}
                for a in info["alternatives"]
            ]}
        for p in pulses:
            g = args["groups"][p["group"]]
            if g["zone"] == key:
                row["pulses"].append(p | dict(start=stamp(p["start"]), end=stamp(p["end"]),
                                              off_c=dry[round(p["end"])], estimated_spread=g["estimated_spread"]))
        for t in grid:
            band = z["bands"][bisect_right(times, t)-1]
            row["points"].append([stamp(t), z["base"][t], dry[t], air[t], *band[1:3], None if band[3] == float("inf") else band[3]])
        if "morning_targets" in row:
            row["morning_targets"] = [[stamp(t), low] for t, low in row["morning_targets"]]
            row["preheat_intervals"] = [[stamp(a), stamp(b)] for a, b in row["preheat_intervals"]]
        for name in ("earliest", "latest", "peak_at", "tail_peak_at"):
            row[name] = stamp(row[name])
    return result
