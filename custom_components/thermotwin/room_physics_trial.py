"""Chronological, read-only thermal comparison. Never feeds actuator or forecast policy."""
from collections import defaultdict
from datetime import timedelta
from math import isfinite

from . import room_physics_fit as rc, room_thermal
from .installation_fit_solver import check
from .installation_policy import DEFAULT
from .room_shadow import HORIZONS

MODEL = "room-network-1"
PHASES = ("heating", "tail", "idle")


def paired(data, models, params, cancelled=None, *, collect=None):
    """Use future controls for labels and a separate forced replay only."""
    from . import room_physics_opt as opt

    bins = defaultdict(list)
    for i, length in rc._origins(data, 2, cancelled):
        check(cancelled)
        origin = data.starts[i] + timedelta(hours=1)
        features = room_thermal.thermal_features(data.frames[i-11:i+1][::-1], origin) if models else None
        air = data.frames[i]["indoor"]
        projected = opt.forecast(data, i, length, params)
        forced = opt.reconstruct(data, i, length, params)
        for h in HORIZONS:
            step = int(h)
            if step > length:
                break
            j = i + step
            phase = ("heating" if any(data.nominal[i+1:j+1]) else
                     "tail" if any(data.nominal[i-11:i+1]) else "idle")
            actual = data.frames[j]["indoor"]
            coef = models.get(h)
            ref = (room_thermal.predict(air, features, coef) if coef and coef != {"intercept": 0} else None)
            pred, replay = projected[step-1], forced[step-1]
            if not all(isfinite(x) for x in (pred, replay, actual)):
                raise ValueError("Invalid thermal trajectory")
            row = (data.starts[j].date(), phase, pred-actual, ref-actual if ref is not None else None,
                   air-actual, replay-actual)
            for group in (phase, "all"):
                bins[h, group].append(row)
            if collect is not None:
                collect(i, step, phase, actual, pred, replay, ref)
    metrics = {}
    for h in HORIZONS:
        metrics[h] = {}
        for phase in (*PHASES, "all"):
            rows = bins[h, phase]
            stats = rc._score(rows) | rc.history._errors([r[5] for r in rows], "forced_")
            limit = .05 if int(h) <= 6 else .10
            enough = (stats["test"] >= DEFAULT.activity_hours and stats["test_days"] >= DEFAULT.activity_days
                      and stats["previous_mae_k"] is not None and stats["mae_k"] is not None)
            stats["within"] = stats["mae_k"] <= stats["previous_mae_k"] + limit if enough else None
            metrics[h][phase] = stats
    cells = [metrics[h][p]["within"] for h in HORIZONS for p in PHASES[:2]]
    return dict(metrics=metrics, met=cells.count(True), missing=cells.count(None),
                status="insufficient" if None in cells else "within" if all(cells) else "outside")


def _seasonal_split(data):
    """If summer has no excitation, reserve the final one or two winter days.

    Preserve the final test and five closed-window training days. Never look
    at errors, labels or heating activity from the final test to choose a cut.
    """
    days = sorted({data.starts[i].date() for i, count in enumerate(data.run)
                   if count > 12 and data.phases[i] == 0 and data.nominal[i]
                   and not any(f["opened"] or f["end_open"] for f in data.frames[i-1:i+1])})
    if len(days) <= 5 or any(phase == 1 and data.run[i] and data.nominal[i]
                             for i, phase in enumerate(data.phases)):
        return None
    cutoff = days[max(5, len(days)-2)]
    data.phases = [1 if phase == 0 and t.date() >= cutoff else phase
                   for phase, t in zip(data.phases, data.starts, strict=True)]
    return cutoff.isoformat()


def compare(profile, hours, baseline, cancelled=None, *, test_after=None, collect=None, inputs=None, facades=None):
    """One common origin set for candidate and active coefficients, including sparse zones."""
    from . import room_calibration, room_physics_cycles, room_physics_opt as opt
    prepared = {}
    starts = rc.history._timeline(hours, cancelled)
    for key, zone in profile["zones"].items():
        check(cancelled)
        result = baseline["zones"][key]
        trial = result["trial"] = dict(model=MODEL, status="insufficient")
        blocked = [r for r in result["reasons"] if r in {
            "missing_hydraulics", "insufficient_training", "few_heating_days",
            "insufficient_idle_hours", "no_temperature_variation"}]
        if blocked or not zone["area_m2"]:
            trial.update(reasons=blocked or ["missing_area"])
            continue
        data, _ = rc._series(profile, key, zone, hours, starts, test_after, cancelled)
        trial["seasonal_selection"] = _seasonal_split(data)
        prepared[key] = data
    baseline["hydraulics"] = room_calibration.survey(profile, inputs or {}, baseline["zones"])
    for key, data in prepared.items():
        check(cancelled)
        zone = profile["zones"][key]
        trial = baseline["zones"][key]["trial"]
        room_calibration.reproject(data, hours, zone, baseline["hydraulics"])
        params, evidence, reasons = opt.fit(data, cancelled, area_m2=zone["area_m2"])
        trial.update(params=params, evidence=evidence, reasons=reasons)
        if params and not reasons:
            params["cycles"], evidence["boundaries"] = room_physics_cycles.compare(data, params, cancelled)
            params, evidence["joint"] = room_physics_cycles.refine(data, params, (facades or {}).get(key), cancelled)
            trial["params"] = params
            trial.update(paired(data, zone["models"], params, cancelled,
                                collect=collect(key, data) if collect else None))
