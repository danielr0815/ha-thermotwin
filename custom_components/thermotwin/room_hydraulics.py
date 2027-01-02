"""Read-only hydraulic evidence. No flow commands or automatic profile updates."""

from collections import defaultdict
from math import ceil, fsum, pi
from statistics import median

from .thermal_air import finite
from .thermal_water import PipeSensor, pipe_step

WATER_WH_L_K = 1.163


def volume_l(route_m, inner_mm):
    """Water volume from full route and *internal* diameter."""
    finite(route_m, "pipe route", minimum=.01, maximum=2000)
    finite(inner_mm, "internal diameter", minimum=1, maximum=50)
    return pi * (inner_mm / 2) ** 2 * route_m / 1000


def _minutes(route_m, inner_mm, flow_lph):
    if None in (route_m, inner_mm, flow_lph):
        return None
    return 60 * volume_l(route_m, inner_mm) / flow_lph


class DistributedPipe:
    """Upwind finite volumes with implicit stepping and a separate clamp sensor.

    Each cell exchanges heat with a prescribed local boundary. A floor surface
    measurement is not a measurement of that boundary or of the water inventory.
    """

    def __init__(self, *, route_m, inner_mm, pipe_w_mk, initial_c, sensor: PipeSensor,
                 initial_reading_c, cells=24):
        if type(cells) is not int or not 2 <= cells <= 200:
            raise ValueError("Expected 2–200 pipe cells")
        finite(pipe_w_mk, "pipe conductance", minimum=0, maximum=100)
        finite(initial_c, "initial water", minimum=-10, maximum=120)
        finite(initial_reading_c, "clamp reading", minimum=-20, maximum=130)
        self.capacity = WATER_WH_L_K * volume_l(route_m, inner_mm) / cells
        self.link = pipe_w_mk * route_m / cells
        self.water = [initial_c] * cells
        self.sensor = sensor
        self.pipe_c = initial_c
        self.reading_c = initial_reading_c

    def step(self, *, seconds, flow_lph, supply_c, boundary_c, ambient_c):
        """Advance with constant inputs. Return signed Wh integrated over this interval."""
        finite(seconds, "step duration", minimum=.01, maximum=3600)
        finite(flow_lph, "secondary flow", minimum=0, maximum=2000)
        for temp in (supply_c, ambient_c, boundary_c):
            finite(temp, "temperature", minimum=-10, maximum=120)
        steps = ceil(seconds / 5)
        dt = seconds / steps
        hours = dt / 3600
        storage = self.capacity / hours
        flow = WATER_WH_L_K * flow_lph
        denominator = storage + flow + self.link
        start = fsum(self.water)
        entered = transferred = 0.
        for _ in range(steps):
            upstream = supply_c
            for i, old in enumerate(self.water):
                upstream = (storage * old + flow * upstream + self.link * boundary_c) / denominator
                self.water[i] = upstream
                transferred += hours * self.link * (upstream - boundary_c)
            entered += hours * flow * (supply_c - upstream)
            self.pipe_c, self.reading_c = pipe_step(
                self.sensor, self.pipe_c, self.reading_c, upstream, ambient_c, flow_lph > 0, dt,
            )
        return dict(return_c=self.water[-1], reading_c=self.reading_c, input_wh=entered,
                    stored_wh=self.capacity * (fsum(self.water) - start), transferred_wh=transferred)


def _valid(value, low, high):
    return type(value) in (float, int) and low <= value <= high


def _point(row):
    """Use only previously aligned, fully isolated observations after settling."""
    if (row.get("solo") is not True or not _valid(row.get("stable_s"), 600, 1e9)
            or not _valid(row.get("power_w"), .001, 1e6)
            or not all(_valid(row.get(k), 0, 120) for k in ("knx_vl_age_s", "knx_rl_age_s"))
            or not all(_valid(row.get(k), 0, 100) for k in ("knx_vl_fbh_c", "knx_rl_c"))):
        return None
    spread = row["knx_vl_fbh_c"] - row["knx_rl_c"]
    if not 2 <= spread <= 40:
        return None
    watts = row["power_w"]
    q = watts / (WATER_WH_L_K * spread)
    primary = row.get("primary_lph")
    supply, back = row.get("supply_c"), row.get("return_c")
    if primary is not None and not _valid(primary, .001, 1e5):
        return None
    if not all(t is None or _valid(t, 0, 150) for t in (supply, back)):
        return None
    check = None
    if None not in (primary, supply, back):
        if not 1 <= supply - back <= 60:
            return None
        check = primary * (supply - back) / spread
    # ±50 W and ±1 K are sensitivity scenarios, not a confidence interval.
    return dict(flow_lph=q, low_lph=max(0., watts - 50) / (WATER_WH_L_K * (spread + 1)),
                high_lph=(watts + 50) / (WATER_WH_L_K * (spread - 1)), balance_lph=check,
                inversion=primary is not None and (q < primary or check is not None and check < primary),
                gap_k=None if back is None else abs(back - row["knx_rl_c"]))


def _summary(name, rows):
    def typical(key):
        values = [r[key] for r in rows if r[key] is not None]
        return median(values) if values else None

    metrics = {key: typical(key) for key in ("flow_lph", "low_lph", "high_lph", "balance_lph", "gap_k")}
    return dict(trial=name, n=len(rows), inversions=sum(r["inversion"] for r in rows), **metrics)


def calibrate(points, *, route_m=None, inner_mm=None, pressure_stage=1):
    """One physical branch at a fixed mixer and restrictor setting.

    'solo' is an explicit confirmation of sole operation, full commands and
    closed auxiliary branches, including manually isolated shared actuators.
    The two primary balances share a meter and are not independent validation.
    """
    if type(pressure_stage) is not int or pressure_stage not in (1, 2, 3):
        raise ValueError("Invalid pressure stage")
    result = dict(status="insufficient", source="indirect_balance", identified=False, n=0,
                  pressure_stage=pressure_stage, flow_lph=None, low_lph=None, high_lph=None,
                  transport_minutes=None, trials=[], limitations=["indirect", "parallel_unverified",
                                                                 "sensor_parameters_unidentified"])
    if pressure_stage != 1:
        return result | {"status": "uncalibrated_stage"}
    trials = defaultdict(list)
    seen = set()
    for row in points:
        if not isinstance(row, dict):
            raise ValueError("Expected hydraulic observations")
        trial, ts = row.get("trial"), row.get("ts")
        if (not isinstance(trial, str) or not trial.strip() or not _valid(ts, 0, 1e11)
                or ts in seen or type(row.get("pressure_stage", 1)) is not int
                or row.get("pressure_stage", 1) != pressure_stage):
            raise ValueError("Each observation requires a trial, unique timestamp and matching stage")
        seen.add(ts)
        point = _point(row)
        if point is not None:
            trials[trial].append(point)
    summaries = [_summary(name, rows) for name, rows in sorted(trials.items())]
    result.update(trials=summaries, n=sum(t["n"] for t in summaries))
    if any(t["inversions"] or (t["gap_k"] or 0) > 3 for t in summaries):
        return result | {"status": "contradiction"}
    usable = [t for t in summaries if t["n"] >= 3]
    if not usable:
        return result
    if len(usable) == 1:
        result["limitations"].append("single_trial")
    # Give each trial one vote, regardless of its reading frequency.
    flow = median(t["flow_lph"] for t in usable)
    result.update(status="indirect", flow_lph=flow, low_lph=min(t["low_lph"] for t in usable),
                  high_lph=max(t["high_lph"] for t in usable), transport_minutes=_minutes(route_m, inner_mm, flow))
    return result


def survey(profile):
    """Summarise the original profile without assuming a stage or pipe diameter."""
    stage = profile.get("pressure_stage")
    diameter = (profile.get("physics") or {}).get("inner_mm")
    circuits = {}
    for key, path in profile.get("circuits", {}).items():
        rate = path.get("flow_lph") if stage is None else path.get("flow_by_stage_lph", {}).get(str(stage))
        limits = ["parallel_unverified", "sensor_parameters_unidentified"]
        if path.get("shared"):
            limits.append("shared_valve")
        if not path.get("return_sensor") or not profile.get("supply"):
            limits.append("missing_temperature")
        if diameter is None or path.get("length_m") is None:
            limits.append("missing_geometry")
        if stage is None:
            limits.append("unspecified_stage")
        status = "configured" if rate is not None else "insufficient"
        if stage in (2, 3):
            status = "uncalibrated_stage"
        circuits[key] = dict(status=status, source="configured" if rate is not None else None,
                             identified=False, flow_lph=rate, limitations=limits,
                             transport_minutes=_minutes(path.get("length_m"), diameter, rate))
    return dict(status="passive", pressure_stage=stage, circuits=circuits)


def _series_ok(series):
    (base, age), low, onset, steps = series
    if not (_valid(base, 0, 80) and _valid(age, 0, 3600) and _valid(low.get("value"), 0, 80)
            and _valid(low.get("offset_s"), 0, 900) and _valid(onset, 0, 600) and len(steps) == 90):
        return False
    counts = [0, 0]
    for i, (supply, age, reading, change) in enumerate(steps):
        if i * 30 + 15 >= onset and not (_valid(supply, 0, 80) and _valid(age, 0, 300)):
            return False
        if not _valid(change, -10, 10) or (reading is not None and not _valid(reading, 0, 80)):
            return False
        counts[i >= 50] += reading is not None
    return counts[0] >= 20 and counts[1] >= 12


def _replay(series, route, q, d, u, sensor_case):
    (base, age), low, onset, steps = series
    offset, ambient, lag = sensor_case
    sensor = PipeSensor(offset_k=offset, response_s=lag, ambient_fraction=ambient, pipe_flow_s=20)
    model = DistributedPipe(route_m=route, inner_mm=d, pipe_w_mk=u, initial_c=low["value"],
                            initial_reading_c=base, sensor=sensor)
    errors = [[], []]
    curve = []
    entered = stored = transferred = max_age = 0.
    for i, (supply, supply_age, reading, change) in enumerate(steps):
        active = i * 30 + 15 >= onset
        if active:
            max_age = max(max_age, supply_age)
        row = model.step(seconds=30, flow_lph=q if active else 0, supply_c=supply if active else low["value"],
                         boundary_c=low["value"] + change, ambient_c=20)
        entered += row["input_wh"]
        stored += row["stored_wh"]
        transferred += row["transferred_wh"]
        curve.append(((i + 1) / 2, reading, row["reading_c"], row["return_c"], supply if active else None))
        if reading is not None:
            errors[i >= 50].append(abs(row["reading_c"] - reading))
    early, late = errors
    return dict(route=route, q=q, d=d, u=u, offset=offset, ambient=ambient, lag=lag,
                exchange_min=_minutes(route, d, q), minimum_min=low["offset_s"] / 60,
                pre_age_s=age, assumed_onset_s=onset, mae_0_25=fsum(early) / len(early),
                mae_25_45=fsum(late) / len(late), n_fit=len(early), n_hold=len(late),
                max_supply_age_s=max_age, entered_wh=entered, stored_wh=stored, transferred_wh=transferred), curve


def search_transport(series, *, route_m, balance, cancelled=lambda: False, detailed=False):
    """Compare a single isolated start. Never write parameters or infer a valve travel time.

    Supply and age at the left of each 30 s interval, fresh return or None
    at its right, and an optional surface *change* scenario (zero otherwise).
    A retrospective start minimum seeds the water. Only the first 25 minutes
    select a scenario. Later errors never break ties. The compact survey uses
    the central rate and a subset of the full offline sensitivity grid.
    """
    result = dict(status="insufficient", identified=False, best=None, variants=0, near_n=0,
                  limitations=["assumed_initial_water", "assumed_ambient", "confounded_flow_geometry"])
    if type(balance.get("pressure_stage")) is not int or balance["pressure_stage"] != 1:
        return result | {"status": "uncalibrated_stage"}
    rate = balance.get("flow_lph")
    if (balance.get("status") not in ("configured", "indirect") or not _valid(rate, .01, 2000)
            or not _valid(route_m, .01, 2000) or not _series_ok(series)):
        return result
    flows = [rate]
    if detailed and balance["status"] == "indirect":
        flows.extend(q for q in (balance.get("low_lph"), balance.get("high_lph"))
                     if _valid(q, .01, 2000) and q not in flows)
    sensors = [(0, .05, lag) for lag in ((15, 45, 90, 120, 180) if detailed else (45, 90, 180))]
    sensors += [(-.5, .05, 45), (.5, .05, 45), (0, .15, 45)]
    conductances = (1.5, 2.5, 3.5, 4.5, 6.) if detailed else (2.5, 3.5)
    profiles = []
    best = None
    for q in flows:
        for diameter in (10, 12, 14, 16):
            for link in conductances:
                for sensor in sensors:
                    if cancelled():
                        raise InterruptedError
                    row, curve = _replay(series, route_m, q, diameter, link, sensor)
                    profiles.append(row)
                    if best is None or row["mae_0_25"] < best["mae_0_25"]:
                        best, winner = row, curve
    near = [r for r in profiles if r["mae_0_25"] <= best["mae_0_25"] + .2]
    for key in ("d", "lag", "u"):
        values = [r[key] for r in profiles]
        if best[key] in (min(values), max(values)):
            result["limitations"].append(f"{key}_grid_boundary")
    if best["pre_age_s"] > 120 or best["max_supply_age_s"] > 120:
        result["limitations"].append("stale_initial_or_supply")
    if detailed:
        result.update(profiles=profiles, curve=winner)
    return result | dict(status="tested", best=best, variants=len(profiles), near_n=len(near))
