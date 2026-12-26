"""Passive CO₂ threshold and conditional one-opening air heat loss estimates."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta, timezone
from math import expm1, isfinite
from statistics import median

THRESHOLD_PPM = 1500
MAX_REPORT_GAP = timedelta(minutes=10)
OUTDOOR_CO2_PPM = 420  # Assumed ambient concentration, not a local measurement.
AIR_HEAT_CAPACITY_WH_PER_M3_K = 0.336
HORIZONS = {"1": timedelta(hours=1), "3": timedelta(hours=3)}
NEED_STATUSES = ("due", "expected", "below")
SOURCES = ("zone", "pooled", "unknown")
FIELDS = {
    "duration_min": (2, 30),
    "n_eff": (0, 10),
    "n_eff_low": (0, 10),
    "n_eff_high": (0, 10),
    "drop_k": (-30, 30),
    "recovery_k": (-30, 30),
}
RESULT_VALUES = (
    "ppm", "threshold_at", "probability", "duration_min", "drop_ppm", "drop_k",
    "recovery_k", "loss_wh", "expected_wh", "low_wh", "high_wh",
)


def _number(value, low, high):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and low <= value <= high


def _mapping(raw, allowed, label):
    if not isinstance(raw, dict) or raw.keys() - set(allowed):
        raise ValueError(f"{label} must be an object with supported keys")
    return raw


def validate_ventilation(raw) -> dict:
    """Validate optional fitted medians, air exchange range and contact probabilities."""
    _mapping(raw, (*FIELDS, "source", "opening", "opening_source", "drop_source", "recovery_source"), "ventilation")
    source = raw.get("source", "unknown")
    if source not in SOURCES:
        raise ValueError("ventilation source must be zone, pooled or unknown")
    result = {"source": source}
    for key in ("drop_source", "recovery_source"):
        result[key] = raw.get(key, source)
        if result[key] not in SOURCES:
            raise ValueError("Invalid thermal ventilation source")
    for key, (low, high) in FIELDS.items():
        value = raw.get(key)
        if value is not None and not _number(value, low, high):
            raise ValueError(f"{key} must be between {low} and {high}")
        result[key] = float(value) if value is not None else None
    low, middle, high = (result[key] for key in ("n_eff_low", "n_eff", "n_eff_high"))
    if (low is not None or high is not None) and (
        None in (low, middle, high) or not low <= middle <= high
    ):
        raise ValueError("effective exchange requires an ordered lower, middle and upper value")

    opening = _mapping(raw.get("opening", {}), HORIZONS, "opening")
    origins = _mapping(raw.get("opening_source", {}), HORIZONS, "opening_source")
    result["opening"], result["opening_source"] = {}, {}
    for horizon in HORIZONS:
        fitted = _mapping(opening.get(horizon, {}), NEED_STATUSES, f"opening {horizon}")
        fitted_origins = _mapping(origins.get(horizon, {}), fitted, f"opening_source {horizon}")
        result["opening"][horizon], result["opening_source"][horizon] = {}, {}
        for status, values in fitted.items():
            if not isinstance(values, (tuple, list)) or len(values) != 3 or not all(
                _number(value, 0, 1) for value in values
            ):
                raise ValueError("opening probability requires a value and two bounds")
            probability, lower, upper = values
            if not lower <= probability <= upper:
                raise ValueError("opening probability must lie between its bounds")
            origin = fitted_origins.get(status, source)
            if origin not in SOURCES:
                raise ValueError("opening probability source must be zone, pooled or unknown")
            result["opening"][horizon][status] = [float(value) for value in values]
            result["opening_source"][horizon][status] = origin
    return result


def _trend(samples):
    """Use a median pairwise slope from the latest contiguous run of measurements."""
    for index in range(len(samples) - 1, 0, -1):
        if samples[index][0] - samples[index - 1][0] > MAX_REPORT_GAP:
            samples = samples[index:]
            break
    if len(samples) < 3 or samples[-1][0] - samples[0][0] < MAX_REPORT_GAP:
        return None
    slopes = []
    for index, (left_at, left_ppm) in enumerate(samples[:-1]):
        for right_at, right_ppm in samples[index + 1:]:
            seconds = (right_at - left_at).total_seconds()
            if seconds >= 300:
                slopes.append((right_ppm - left_ppm) / seconds)
    if len(slopes) < 2:
        return None
    if sum(slope > 0 for slope in slopes) * 4 < len(slopes) * 3:
        return 0
    if samples[-1][1] <= median(ppm for _, ppm in samples[:-1]):
        return 0
    return median(slopes)


def _horizon_key(horizon):
    if isinstance(horizon, timedelta):
        return next((key for key, duration in HORIZONS.items() if duration == horizon), None)
    if isinstance(horizon, (int, float)) and not isinstance(horizon, bool):
        return next((key for key in HORIZONS if float(key) == horizon), None)
    return horizon if isinstance(horizon, str) and horizon in HORIZONS else None


def predict_ventilation(
    config: dict, *, samples: Iterable[tuple[datetime, float]], anchor: datetime,
    horizon: int | str | timedelta, indoor: float | None, outdoor: float | None,
    volume: float | None, window_open: bool | None,
) -> dict:
    """Estimate a need and report separately the chance that a window will open.

    Pass measured observations since the last data break or window opening.
    The input is point-in-time and an energy estimate represents at most one
    prospective opening with typical duration and mixing. Recovery is the
    measured change during 60 minutes after a typical closure.
    """
    result = dict.fromkeys(RESULT_VALUES) | {
        "status": "unknown", "source": config.get("source", "unknown"),
        "probability_source": "unknown",
        "drop_source": config.get("drop_source", "unknown"),
        "recovery_source": config.get("recovery_source", "unknown"),
    }
    key = _horizon_key(horizon)
    if key is None or anchor.utcoffset() is None:
        return result
    anchor = anchor.astimezone(timezone.utc)
    start = anchor - timedelta(minutes=30)
    recent = sorted({
        at: ppm for at, ppm in samples
        if at.utcoffset() is not None and start <= at <= anchor and _number(ppm, 0, 100_000)
    }.items())
    if recent and anchor - recent[-1][0] <= MAX_REPORT_GAP:
        result["ppm"] = float(recent[-1][1])
    if window_open is True:
        return result | {"status": "open"}
    ppm = result["ppm"]
    if window_open is not False or ppm is None:
        return result

    threshold_at = None
    if ppm >= THRESHOLD_PPM:
        status, threshold_at = "due", anchor
    else:
        slope = _trend(recent)
        if slope is None:
            return result
        status = "below"
        limit = anchor + HORIZONS[key]
        available_seconds = (limit - recent[-1][0]).total_seconds()
        if slope > 0 and THRESHOLD_PPM - ppm <= slope * available_seconds:
            status = "expected"
            estimate = recent[-1][0] + timedelta(seconds=(THRESHOLD_PPM - ppm) / slope)
            threshold_at = max(anchor, estimate)
    result["status"] = status
    if threshold_at is not None:
        result["threshold_at"] = threshold_at.isoformat()
    probability = config.get("opening", {}).get(key, {}).get(status)
    if probability is not None:
        result["probability"] = probability[0]
        result["probability_source"] = config.get("opening_source", {}).get(key, {}).get(
            status, result["source"],
        )
    if status == "below":
        return result

    for field in ("duration_min", "drop_k", "recovery_k"):
        result[field] = config.get(field)
    exchange = config.get("n_eff")
    if exchange is None:
        return result
    start_ppm = max(ppm, THRESHOLD_PPM)
    result["drop_ppm"] = (start_ppm - OUTDOOR_CO2_PPM) * -expm1(-exchange)
    if not all(_number(value, -100, 100) for value in (indoor, outdoor)):
        return result
    if not _number(volume, 0, 1_000_000) or volume == 0:
        return result
    factor = AIR_HEAT_CAPACITY_WH_PER_M3_K * volume * max(indoor - outdoor, 0)
    loss = factor * exchange
    if not isfinite(loss):
        return result
    result["loss_wh"] = loss
    if probability is not None:
        result["expected_wh"] = loss * probability[0]
        if config.get("n_eff_low") is not None and config.get("n_eff_high") is not None:
            low = factor * config["n_eff_low"] * probability[1]
            high = factor * config["n_eff_high"] * probability[2]
            if isfinite(low) and isfinite(high):
                result.update(low_wh=low, high_wh=high)
    return result
