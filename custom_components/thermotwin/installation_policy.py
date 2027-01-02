"""Conservative evidence rules for passive room forecasts.

These configurable comparison thresholds are engineering assumptions, not
equipment safety limits. The caller pins the Recorder scope, active profile
and cutoff, serializes decisions and commits a change only if still current.
"""

from array import array
from collections import deque
from copy import deepcopy
from dataclasses import dataclass
from datetime import timedelta
from math import isclose, isfinite

from . import installation_fit as learning
from .installation_fit_solver import check
from .installation_profile import fingerprint
from .observe_quality import utc, utc_text
from .room_shadow import HORIZONS
from .room_thermal import FEATURES, predict, thermal_features

_HOUR = timedelta(hours=1)
_INVALID = (KeyError, TypeError, ValueError, AttributeError, OverflowError)
_FIELDS = ("mae_k", "bias_k", "p90_k")
_PREFIXES = ("", "previous_", "persistence_")


@dataclass(frozen=True)
class Limits:
    """Minimum support and equally weighted mean absolute improvements."""

    test_hours: int = 96
    test_days: int = 7
    activity_hours: int = 12
    activity_days: int = 2
    improvement_k: float = 0.01
    improvement_fraction: float = 0.05
    rollback_k: float = 0.02
    rollback_fraction: float = 0.10

    def __post_init__(self):
        if (any(type(n) is not int or n <= 0 for n in
                (self.test_hours, self.test_days, self.activity_hours, self.activity_days))
                or any(type(x) not in (int, float) or not isfinite(x) or x <= 0 for x in
                       (self.improvement_k, self.improvement_fraction, self.rollback_k, self.rollback_fraction))
                or self.improvement_fraction > 1 or self.rollback_fraction > 1):
            raise ValueError("Invalid comparison assumptions")


DEFAULT = Limits()


def _models(models):
    return (models.keys() == set(HORIZONS)
            and all(coefs.keys() <= FEATURES and any(coefs.values()) and all(
                type(x) in (float, int) and -20 <= x <= 20 for x in coefs.values()
            ) for coefs in models.values()))


def replace_models(active, source, selected):
    """Copy only approved temperature coefficients, including on reversion."""
    if not selected or len(selected) != len(set(selected)) or not set(selected) <= active["zones"].keys():
        raise ValueError("Expected distinct existing zones")
    result = deepcopy(active)
    for key in selected:
        models = source["zones"][key]["models"]
        if not _models(models):
            raise ValueError("Incomplete temperature model")
        result["zones"][key]["models"] = deepcopy(models)
    return result


def _support(row, phase, count, days):
    n, d = row[phase], row[phase + "_days"]
    return (type(n) is int and type(d) is int and n >= count and days <= d <= n <= 24 * d)


def _values(row):
    for prefix in _PREFIXES:
        for field in _FIELDS:
            x = row[prefix + field]
            if type(x) not in (int, float) or not isfinite(x) or (field != "bias_k" and x < 0):
                return False
        if abs(row[prefix + "bias_k"]) > row[prefix + "mae_k"] + 1e-10:
            return False
    return True


def _paired(row, horizon, limits):
    if not _support(row, "test", limits.test_hours, limits.test_days) or not _values(row):
        return False
    parts = row["heating"], row["inactive"]
    for part in parts:
        minimum = (limits.activity_hours, limits.activity_days) if horizon == "1" else (0, 0)
        if not _support(part, "test", *minimum) or part["test_days"] > row["test_days"]:
            return False
        if part["test"] and not _values(part):
            return False
    # Unknown activity cannot silently disappear from the comparison. The
    # aggregate and both subgroups must describe the very same targets.
    if sum(p["test"] for p in parts) != row["test"]:
        return False
    for prefix in _PREFIXES:
        for field in ("mae_k", "bias_k"):
            name = prefix + field
            total = sum(p[name] * p["test"] for p in parts if p["test"])
            if not isclose(total / row["test"], row[name], abs_tol=1e-10):
                return False
    return True


def _compare(metrics, limits, *, reverting=False):
    """Every horizon must pass before averaging the advantage across horizons."""
    if metrics.keys() != set(HORIZONS) or not all(_paired(metrics[h], h, limits) for h in HORIZONS):
        return "insufficient"
    for row in metrics.values():
        if (any(abs(row[name]) > abs(row["previous_" + name]) for name in _FIELDS)
                or any(p["test"] and p["mae_k"] > p["previous_mae_k"] for p in (row["heating"], row["inactive"]))):
            return "regression"
        if row["mae_k"] > row["persistence_mae_k"]:
            return "persistence"
    prior = sum(m["previous_mae_k"] for m in metrics.values()) / len(HORIZONS)
    candidate = sum(m["mae_k"] for m in metrics.values()) / len(HORIZONS)
    absolute, relative = ((limits.rollback_k, limits.rollback_fraction) if reverting else
                          (limits.improvement_k, limits.improvement_fraction))
    if prior - candidate < max(absolute, relative * prior):
        return "small_improvement"
    return "revert" if reverting else "selected"


def _consider_zone(zone, outcome, last, limits):
    if last is None:
        return dict(reason="missing_evidence", end=None)
    if outcome["status"] != "tested" or outcome["reasons"]:
        return dict(reason="insufficient", end=None)
    models, split, metrics = outcome["models"], outcome["split"], outcome["metrics"]
    if (not _models(zone["models"]) or not _models(models)
            or any(coefs.keys() != FEATURES for coefs in models.values())
            or outcome.get("comparison") != fingerprint([zone, models, split, metrics])):
        return dict(reason="changed_comparison", end=None)
    selection, test, end = (utc(split[k]) for k in ("selection_start", "test_start", "end"))
    if (not selection < test < end or test <= utc(last) or selection.hour or test.hour
            or any(t.minute or t.second or t.microsecond for t in (selection, test, end))):
        return dict(reason="stale_test", end=None)
    for h, row in metrics.items():
        score = row["selection_mae_k"]
        if (type(score) not in (int, float) or not isfinite(score) or score < 0
                or not all(_support(row, phase, *minimum)
                           for phase, minimum in zip(("train", "selection", "test"), learning._LIMITS, strict=True))
                or row["test_days"] > ((end - test) // _HOUR + 23) // 24
                or row["selection_days"] > (test - selection).days
                or row["test"] + int(h) - 1 > (end - test) // _HOUR
                or row["selection"] + int(h) - 1 > (test - selection) // _HOUR):
            return dict(reason="insufficient", end=None)
    reason = _compare(metrics, limits)
    return dict(reason=reason, end=None if reason == "insufficient" else utc_text(end))


def consider(active, report, evidence, *, limits=DEFAULT):
    """Evaluate the new fit against its pinned incumbent, separately per zone."""
    zones = {}
    for key, zone in active["zones"].items():
        try:
            zones[key] = _consider_zone(zone, report["zones"][key], evidence.get(key), limits)
        except _INVALID:
            zones[key] = dict(reason="invalid", end=None)
    return dict(selected=sorted(k for k, item in zones.items() if item["reason"] == "selected"), zones=zones)


class _Errors:
    """Packed doubles for exact empirical quantiles, no retained frames."""

    def __init__(self):
        self.days = 0
        self.last = None
        self.values = [array("d") for _ in _PREFIXES]

    def add(self, day, errors):
        if day != self.last:
            self.days += 1
            self.last = day
        for column, value in zip(self.values, errors, strict=True):
            column.append(value)

    def report(self):
        result = dict(test=len(self.values[0]), test_days=self.days)
        for prefix, column in zip(_PREFIXES, self.values, strict=True):
            result.update(learning._errors(column, prefix))
        return result


def _replay(active, old, key, hours, since, cancelled):
    """Issue from 12 already completed post-release frames. Score only later means."""
    zone = active["zones"][key]
    groups = learning._groups(zone, active["circuits"])
    old_models = old["zones"][key]["models"]
    history, issued, activity = deque(maxlen=12), deque(maxlen=24), deque(maxlen=24)
    scores = {h: (_Errors(), _Errors(), _Errors()) for h in HORIZONS}
    last = None
    for i, hour in enumerate(hours):
        if not i % 128:
            check(cancelled)
        start = utc(hour["start"])
        if start.minute or start.second or start.microsecond or last is not None and start <= last:
            raise ValueError("Expected ordered UTC hours")
        gap = last is None or start != last + _HOUR
        last = start
        if start < since:
            continue
        frame = hour["zones"].get(key)
        usable = learning._usable(frame) and not frame.get("indoor_held")
        if gap or not usable:
            history.clear()
            issued.clear()
            activity.clear()
        if not usable:
            continue
        demands = [learning._demand(hour.get("duties", {}), paths) for paths in groups.values()]
        activity.appendleft(None if None in demands else any(demands))
        actual = frame["indoor"]
        for h, (all_rows, heating, inactive) in scores.items():
            n = int(h)
            if len(issued) < n:
                continue
            predictions = issued[-n][h]
            errors = tuple(p - actual for p in predictions)
            all_rows.add(start.date(), errors)
            states = list(activity)[:n]
            if None not in states:
                (heating if any(states) else inactive).add(start.date(), errors)
        history.appendleft(frame)
        if len(history) == 12:
            features = thermal_features(list(history), start + _HOUR)
            issued.append({h: (predict(actual, features, old_models[h]),
                               predict(actual, features, zone["models"][h]), actual) for h in HORIZONS})
    check(cancelled)
    return {h: total.report() | dict(heating=on.report(), inactive=off.report())
            for h, (total, on, off) in scores.items()}


def rollback(active, previous, key, hours, *, cancelled=None, limits=DEFAULT):
    """Test a frozen predecessor as challenger on untrained, post-release hours.

    In returned metrics 'previous_' denotes the incumbent, just as in consider.
    No refitting, projecting future conditions or replacing SHADOW parameters.
    """
    check(cancelled)
    try:
        if (not previous or previous["applied"] != fingerprint(active)
                or not isinstance(previous["zones"], list) or key not in previous["zones"]
                or not _models(active["zones"][key]["models"])
                or replace_models(active, previous["profile"], previous["zones"]) != previous["profile"]):
            return dict(revert=False, reason="changed_profile", metrics={})
        metrics = _replay(active, previous["profile"], key, hours, utc(previous["at"]), cancelled)
        reason = _compare(metrics, limits, reverting=True)
        return dict(revert=reason == "revert", reason=reason, metrics=metrics)
    except _INVALID:
        return dict(revert=False, reason="invalid", metrics={})
