"""Chronological, passive learning from a local installation's completed hours.

The caller supplies normalized V2 room profiles and observed hourly frames.
The final block is only scored. SHADOW conditions on the recorded future
commands, never on future temperature features. No result authorizes use.
"""

from collections import Counter
from dataclasses import dataclass, replace
from datetime import timedelta
from math import ceil, expm1, isfinite, sumprod

from . import installation_fit_solver as solver
from . import room_physics_storage as storage
from .observe_quality import utc, utc_text
from .room_shadow import HORIZONS, response_hours
from .room_thermal import thermal_features

_HOUR = timedelta(hours=1)
_KERNELS = {h: tuple(response_hours(t, t + 1, int(h)) for t in range(int(h))) for h in HORIZONS}
_LIMITS = ((96, 5), (24, 2), (24, 2))


@dataclass(slots=True)
class _Sample:
    x: tuple
    y: float
    day: int
    heating: bool | None
    dose: tuple | None


def _timeline(hours, cancelled):
    starts = []
    for i, hour in enumerate(hours):
        if not i % 256:
            solver.check(cancelled)
        start = utc(hour["start"])
        if start.minute or start.second or start.microsecond or starts and start <= starts[-1]:
            raise ValueError("Expected strictly ascending, UTC-hour aligned observations")
        starts.append(start)
    return starts


def _split(starts, consecutive, test_after=None):
    # Temperature-only statistics can precede usable local commands by years.
    days = list(dict.fromkeys(t.replace(hour=0) for t, run in zip(starts, consecutive, strict=True) if run))
    end = utc_text(starts[-1] + _HOUR) if starts else None
    if not days:
        return [0] * len(starts), dict(selection_start=None, test_start=None, end=end)
    selection, test = (days[len(days) * n // 5] for n in (3, 4))
    if test_after is not None:
        earliest = utc(test_after).replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
        if test < earliest:
            # Reserve fresh target days only. Preserve the 3:1 ratio in
            # training and selection even when the archive spans years.
            test = earliest
            selection = days[3 * sum(day < test for day in days) // 4]
    phases = [int(s >= selection) + int(s >= test) for s in starts]
    split = dict(selection_start=utc_text(selection), test_start=utc_text(test), end=end)
    return phases, split


def _usable(frame):
    if not frame or any(frame.get(k) is None for k in ("indoor", "outdoor", "opened", "end_open")):
        return False
    return (0 <= frame["opened"] <= 1 and frame["end_open"] in (0, 1)
            and all(frame[k] is None or -100 <= frame[k] <= 100 for k in ("indoor", "outdoor", "neighbor", "hall"))
            and all(v is None or isfinite(v) for k, v in frame.items() if k != "power")
            and all(v is None or isfinite(v) for v in frame["power"].values()))


def _groups(zone, circuits):
    """One gain per own valve. Keep an existing representative if present."""
    own = {}
    for key, part in zone["paths"].items():
        if part["own"]:
            own.setdefault(circuits[key]["valve"], []).append(key)
    previous = zone.get("shadow", {}).get("groups", {})
    return {next((k for k in paths if k in previous), min(paths)): paths for paths in own.values()}


def _demand(values, paths):
    duty = values.get(paths[0])
    if (type(duty) not in (int, float) or not 0 <= duty <= 1
            or any(values.get(k) != duty for k in paths[1:])):
        return None
    return float(duty)


def _days(totals):
    return sum(value >= 2 for value in totals.values())


@dataclass(slots=True)
class _Cooling:
    """Separate idle balance. A diagnostic only, never a forecast candidate."""

    frames: list
    starts: list

    def report(self, train, test, prior, cancelled):
        # Use the same robust exterior balance and physical bounds as the RC
        # comparison. No hydraulic scale or heating response is inferred.
        params = storage._loss(self, train, None, cancelled)
        metrics = {}
        for h, rows in test.items():
            coefficients = None
            if params:
                tau = params["cooling_tau_h"]
                loss = -expm1(-int(h) / tau)
                # Freeze outdoor air at the origin and integrate the hourly
                # intercept over the same exponential cooling trajectory.
                values = {"outside_10k": 10 * loss,
                          "intercept": params["background_k_per_h"] * loss / -expm1(-1 / tau)}
                coefficients = tuple(values.get(k, 0.) for k in solver.FEATURES)
            old = prior.get(h)
            previous = (tuple(old.get(k, 0.) for k in solver.FEATURES)
                        if old and old != {"intercept": 0} else None)
            metrics[h] = _score(rows, coefficients, (), previous, (), cancelled)
        return dict(train=len(train), train_days=len({self.starts[i].date() for i in train}),
                    params=params, metrics=metrics)


def _samples(key, zone, groups, hours, starts, cancelled, *, test_after=None):
    """One feature vector per origin. No padding or interpolation across gaps."""
    samples = {h: ([], [], []) for h in HORIZONS}
    frames, duties, consecutive, command_run = [], [], [], []
    idle_run, idle_train = [], []
    idle_test = {h: [] for h in HORIZONS}
    heating = Counter()
    usable = missing_duty = 0
    for i, hour in enumerate(hours):
        if not i % 256:
            solver.check(cancelled)
        frame = hour["zones"].get(key)
        ok = _usable(frame)
        contiguous = i and starts[i] == starts[i-1] + _HOUR
        consecutive.append((consecutive[-1] if contiguous else 0) + 1 if ok else 0)
        frames.append(frame)
        usable += int(ok)
        values = hour.get("duties", {})
        demand = tuple(_demand(values, paths) for paths in groups.values())
        known = None not in demand
        duties.append(demand if known else None)
        missing_duty += int(not known)
        complete = known and all(_demand(values, [k]) is not None for k in zone["paths"])
        command_run.append((command_run[-1] if contiguous else 0) + 1 if complete else 0)
        idle = (ok and complete and not any(values[k] for k in zone["paths"])
                and frame["own"] == frame["cross"] == frame["opened"] == frame["end_open"] == 0)
        idle_run.append((idle_run[-1] if contiguous else 0) + 1 if idle else 0)
        if ok and known:
            heating[starts[i].date()] += max(demand)
    phases, split = _split(starts, consecutive, test_after)
    for i in range(11, len(hours) - 1):
        if not i % 128:
            solver.check(cancelled)
        if consecutive[i] < 12:
            continue
        features = thermal_features(frames[i-11:i+1][::-1], starts[i] + _HOUR)
        x = tuple(float(features[k]) for k in solver.FEATURES)
        if not all(map(isfinite, x)):
            continue
        for h, kernel in _KERNELS.items():
            n = len(kernel)
            end = i + n
            if end >= len(hours) or phases[i+1] != phases[end] or consecutive[end] < 12 + n:
                break
            # A carried-forward input cannot serve as a measured target.
            # A longer horizon may still have its own genuine observation.
            if frames[end].get("indoor_held"):
                continue
            day = starts[end].date().toordinal()
            future = duties[i+1:end+1]
            active = dose = None
            if None not in future:
                active = any(any(d) for d in future)
                if (command_run[i] >= 12 and not frames[i]["end_open"]
                        and all(not row["opened"] and not row["end_open"] for row in frames[i+1:end+1])):
                    dose = tuple(sumprod(kernel, column) for column in zip(*future, strict=True))
            y = float(frames[end]["indoor"] - frames[i]["indoor"])
            sample = _Sample(x, y, day, active, dose)
            samples[h][phases[end]].append(sample)
            if idle_run[end] >= storage.MEMORY + n:
                if phases[end] == 0 and n == 1 and not frames[i].get("indoor_held"):
                    idle_train.append(end)
                elif phases[end] == 2:
                    idle_test[h].append(sample)
    span = (starts[-1] - starts[0]) // _HOUR + 1 if starts else 0
    coverage = dict(hours=usable, missing_hours=span - usable, missing_duty_hours=span - len(hours) + missing_duty,
                    heating_days=_days(heating),
                    cooling=_Cooling(frames, starts).report(idle_train, idle_test, zone["models"], cancelled))
    return samples, coverage, split


def _errors(errors, prefix=""):
    # A legacy gain may be finite yet overflow on a full day's response.
    if not isfinite(sum(map(abs, errors))):
        errors = []
    absolute = sorted(map(abs, errors))
    count = len(errors)
    return {prefix + "mae_k": sum(absolute) / count if count else None,
            prefix + "bias_k": sum(errors) / count if count else None,
            prefix + "p90_k": absolute[ceil(0.9 * count) - 1] if count else None}


def _score(rows, coefficients, gains, previous, prior_gains, cancelled):
    errors, old, persistence = [], [], []
    for i, row in enumerate(rows):
        if not i % 256:
            solver.check(cancelled)
        if coefficients:
            errors.append(sumprod(coefficients, row.x) + (sumprod(gains, row.dose) if gains else 0.) - row.y)
        if previous:
            old.append(sumprod(previous, row.x) + (sumprod(prior_gains, row.dose) if prior_gains else 0.) - row.y)
        persistence.append(-row.y)
    return (dict(test=len(rows), test_days=len({r.day for r in rows})) | _errors(errors)
            | _errors(old, "previous_") | _errors(persistence, "persistence_"))


def _exposure_days(groups, parts):
    """Count each duty hour once via the one-hour response, never per horizon."""
    for name, rows in zip(("training_days", "selection_days", "test_days"), parts, strict=True):
        totals = [Counter() for _ in groups]
        for row in rows:
            for daily, dose in zip(totals, row.dose, strict=True):
                daily[row.day] += dose / _KERNELS["1"][0]
        for record, total in zip(groups.values(), totals, strict=True):
            record[name] = _days(total)


def _subset(samples, groups, supported):
    """Exclude any pulse by an unidentifiable valve instead of treating it as off."""
    keep = [i for i, key in enumerate(groups) if key in supported]
    omit = [i for i, key in enumerate(groups) if key not in supported]
    return {h: tuple([replace(r, dose=tuple(r.dose[i] for i in keep))
                     for r in rows if not any(r.dose[i] for i in omit)] for rows in parts)
            for h, parts in samples.items()}


def _evaluate(samples, prior, groups, cancelled, *, partial=False):
    """Split by complete target windows. Only training and selection reach the solver."""
    shadow = groups is not None
    if shadow:
        samples = {h: tuple([r for r in part if r.dose is not None] for part in parts)
                   for h, parts in samples.items()}
    training, selection, test = ({h: parts[j] for h, parts in samples.items()} for j in range(3))
    reasons = []
    eligible = []
    for h, parts in samples.items():
        enough = True
        for phase, rows, (size, days) in zip(("train", "selection", "test"), parts, _LIMITS, strict=True):
            if len(rows) < size or len({r.day for r in rows}) < days:
                reasons.append(f"{phase}_{h}h")
                if phase != "test":
                    enough = False
        if enough:
            eligible.append(h)
    # Only train/selection support determines which coefficients can be
    # estimated. Missing test support blocks the complete profile downstream.
    active_train = {h: training[h] for h in eligible}
    active_selection = {h: selection[h] for h in eligible}
    if eligible and len({r.day for h in eligible for r in training[h] if abs(r.y) >= 0.05}) < 3:
        reasons.append("no_temperature_variation")
        active_train.clear()
    models, scores, gains, penalty = {}, {}, [], None
    if shadow:
        _exposure_days(groups, samples["1"])
        for record in groups.values():
            if record["training_days"] < 5:
                record["reason"] = "few_heating_days"
        if active_train:
            try:
                variation = solver.independent_variation(active_train, len(groups), cancelled)
                for record, rms in zip(groups.values(), variation, strict=True):
                    record["independent_rms_h"] = rms
                    if not record["reason"] and rms < 0.05:
                        record["reason"] = "confounded_demand"
            except ArithmeticError:
                reasons.append("singular_demand")
                active_train.clear()
        supported = {k: r for k, r in groups.items() if not r["reason"]}
        if len(supported) != len(groups):
            reasons.append("insufficient_excitation")
            if active_train and supported and not partial:
                # A useful independent group can still be diagnosed. Never
                # publish a partial profile or replace a missing gain by zero.
                subset = _subset(samples, groups, supported)
                _, metrics, issues = _evaluate(subset, prior, supported, cancelled, partial=True)
                for entry in metrics.values():
                    entry["excluded_active_groups"] = sorted(groups.keys() - supported.keys())
                return {}, metrics, sorted(set(reasons + issues))
            active_train.clear()
    if active_train:
        try:
            models, gains, sensitivity, penalty, scores = solver.select(
                active_train, active_selection, len(groups or {}), cancelled)
            if shadow:
                for record, gain, spread in zip(groups.values(), gains, sensitivity, strict=True):
                    record.update(gain_k_per_h=gain, sensitivity_k_per_h=spread, horizons=eligible)
                    if gain <= 0 or gain <= 2 * spread:
                        record["reason"] = "uncertain_gain"
                    elif record["test_days"] < 2:
                        record["reason"] = "few_test_heating_days"
                    if record["reason"] and record["reason"] not in reasons:
                        reasons.append(record["reason"])
        except ArithmeticError:
            reasons.append("unstable_fit")
    metrics = {}
    for h, rows in test.items():
        previous = prior.get("baseline", {}).get(h) if shadow else prior.get(h)
        old = tuple(float(previous.get(k, 0)) for k in solver.FEATURES) if previous else None
        if not shadow and previous == {"intercept": 0}:
            old = None
        prior_gains = [prior["groups"][k]["gain_k_per_h"] for k in groups] if shadow and prior else []

        def score(subset):
            return _score(subset, models.get(h), gains, old, prior_gains, cancelled)

        metrics[h] = score(rows) | dict(train=len(training[h]), train_days=len({r.day for r in training[h]}),
                                        selection=len(selection[h]), selection_days=len({r.day for r in selection[h]}),
                                        selection_mae_k=scores.get(h), penalty=penalty if h in models else None,
                                        heating=score([r for r in rows if r.heating is True]),
                                        inactive=score([r for r in rows if r.heating is False]))
    coefficients = {h: dict(zip(solver.FEATURES, values, strict=True)) for h, values in models.items()}
    return coefficients, metrics, reasons


def fit(profile, hours, *, cancelled=None, test_after=None):
    """Return JSON-compatible candidates and paired evidence, never a release."""
    solver.check(cancelled)
    if test_after is not None:
        test_after = utc(test_after)
    starts = _timeline(hours, cancelled)
    results = {}
    for key, zone in profile["zones"].items():
        solver.check(cancelled)
        groups = _groups(zone, profile["circuits"])
        samples, coverage, split = _samples(key, zone, groups, hours, starts, cancelled, test_after=test_after)
        evidence = {k: dict(reason=None) for k in groups}
        models, metrics, reasons = _evaluate(samples, zone["models"], None, cancelled)
        baseline, conditional, issues = _evaluate(samples, zone.get("shadow", {}), evidence, cancelled)
        shadow = None
        if not issues and not reasons:
            gains = {k: dict(training_days=r["training_days"], gain_k_per_h=r["gain_k_per_h"])
                     for k, r in evidence.items()}
            shadow = dict(baseline=baseline, groups=gains)
        results[key] = dict(status="insufficient" if reasons else "tested", models={} if reasons else models,
                            shadow=shadow, split=split,
                            metrics=metrics, shadow_metrics=conditional, reasons=reasons, shadow_reasons=issues,
                            groups=evidence, **coverage)
        if test_after is not None:
            from .installation_profile import fingerprint

            results[key]["comparison"] = fingerprint([zone, results[key]["models"], split, metrics])
    solver.check(cancelled)
    common = next(iter(results.values()))["split"]
    return dict(split=common if all(r["split"] == common for r in results.values()) else None, zones=results)
