"""Retrospective primary supply comparisons. Never alter measured inputs."""

from collections import defaultdict
from statistics import fmean, median

from .room_hydraulics import _valid


def _pair(row):
    """Match only the meter and the KNX primary supply before the mixer."""
    stage = row.get("pressure_stage", 1)
    if (type(stage) is not int or stage != 1 or row.get("solo") is not True
            or not _valid(row.get("stable_s"), 600, 1e9)
            or not _valid(row.get("power_w"), .001, 1e6)
            or not _valid(row.get("knx_vl_total_age_s"), 0, 120)
            or not _valid(row.get("supply_c"), 0, 150)
            or not _valid(row.get("knx_vl_total_c"), 0, 150)):
        return None
    return row["supply_c"] - row["knx_vl_total_c"]


def calibrate_supply(points):
    """Test a fixed additive KNX correction on whole, strictly later trials.

    Each trial must name a distinct experiment. For repeated meter readings
    against a single recorder state retain the earliest fresh pairing. Weight
    trials equally both for the fitted median and for errors. The pre-mixer
    difference includes transport, timing and contact, even after settling.
    """
    result = dict(status="insufficient", identified=False, applied=False, n=0,
                  offset_k=None, raw_mae_k=None, corrected_mae_k=None, trials=[],
                  fit_trials=0, test_trials=0, improved_trials=0)
    groups = defaultdict(list)
    seen = set()
    for row in points:
        if not isinstance(row, dict):
            raise ValueError("Expected primary supply observations")
        trial, ts = row.get("trial"), row.get("ts")
        if (not isinstance(trial, str) or not trial.strip()
                or not _valid(ts, 0, 1e11) or ts in seen):
            raise ValueError("Expected trial and unique meter timestamp")
        seen.add(ts)
        delta = _pair(row)
        if delta is not None:
            groups[trial].append((ts, ts - row["stable_s"], ts - row["knx_vl_total_age_s"], delta))

    runs = []
    for trial, rows in groups.items():
        paired = {}
        for ts, start, sample, delta in sorted(rows):
            paired.setdefault(sample, delta)
        if len(paired) >= 3:
            runs.append((min(r[1] for r in rows), max(r[0] for r in rows), trial, list(paired.values())))
    runs.sort()
    result["n"] = sum(len(r[3]) for r in runs)
    if any(left[1] >= right[0] for left, right in zip(runs, runs[1:])):
        return result | {"status": "overlap"}
    if len(runs) < 4:
        return result

    split = 2 * len(runs) // 3
    offset = median(median(r[3]) for r in runs[:split])
    reports = result["trials"]
    for i, (_, _, name, deltas) in enumerate(runs):
        reports.append(dict(trial=name, n=len(deltas), phase="fit" if i < split else "test",
                            median_k=median(deltas), raw_mae_k=fmean(map(abs, deltas)),
                            corrected_mae_k=fmean(abs(d - offset) for d in deltas)))
    test = reports[split:]
    before = fmean(t["raw_mae_k"] for t in test)
    after = fmean(t["corrected_mae_k"] for t in test)
    improved = sum(t["corrected_mae_k"] < t["raw_mae_k"] for t in test)
    result.update(status="improved" if after < before else "not_improved", offset_k=offset,
                  raw_mae_k=before, corrected_mae_k=after, fit_trials=split,
                  test_trials=len(test), improved_trials=improved)
    return result
