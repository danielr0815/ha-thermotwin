"""Interval-level energy evidence, with separate physical measurement boundaries."""

from datetime import datetime
from math import fsum, isfinite

from .observe_meter import BOUNDARIES
from .observe_store import utc_text

THERMAL_PROXY_UNIT = "K_floor_effect"
_FLOOR_PROXY_SOURCE = "integrated_heat_input_over_floor_capacity"
_J_PER_KWH = 3_600_000
_ORIGINS = {"synthetic", "site_observation", "unverified"}


def floor_input_proxy(diagnostics):
    """Sum the modeled direct temperature effect of heat routed into each floor."""
    return fsum(max(0.0, value) for value in diagnostics.floor_heating_effect_k.values())


def _number(value, name, minimum=0):
    if type(value) not in (int, float) or not isfinite(value) or value < minimum:
        raise ValueError(f"invalid {name}")
    return float(value)


def _identity(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"missing {name}")
    return value


def _origin(value):
    if not isinstance(value, str) or value not in _ORIGINS:
        raise ValueError("invalid energy evidence origin")
    return value


def _period(start, end):
    start, end = utc_text(start), utc_text(end)
    if start >= end:
        raise ValueError("energy interval must be nonempty")
    return start, end


def _duration(start, end):
    return (datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds()


def _quantity(boundary, source, unit, kind, value, uncertainty=None):
    return {
        "measurement_boundary": boundary,
        "source": source,
        "unit": unit,
        "measured_or_estimated": kind,
        "value": value,
        "uncertainty": uncertainty,
    }


def modeled_input(diagnostics, start, end, *, uncertainty_kwh=None, meter_id=None, origin="synthetic"):
    """Convert calibrated M4 hydronic input, or export the normalized floor proxy."""
    start, end = _period(start, end)
    if abs(_duration(start, end) - diagnostics.duration_s) > 1e-6:
        raise ValueError("thermal result does not cover the energy interval")
    if diagnostics.energy_scale_source and diagnostics.heat_input_j:
        result = _quantity(
            "circuit_heat", diagnostics.energy_scale_source, "kWh", "estimated",
            fsum(diagnostics.heat_input_j.values()) / _J_PER_KWH,
            None if uncertainty_kwh is None else _number(uncertainty_kwh, "uncertainty"),
        )
        result["heat_input_by_circuit_kwh"] = {
            key: value / _J_PER_KWH for key, value in diagnostics.heat_input_j.items()
        }
    else:
        result = _quantity("floor_heat_input_proxy", _FLOOR_PROXY_SOURCE, THERMAL_PROXY_UNIT,
                           "estimated", floor_input_proxy(diagnostics))
    return dict(result, start=start, end=end, meter_id=meter_id, origin=_origin(origin))


def _estimate_rows(estimates):
    rows = []
    for row in estimates:
        start, end = _period(row["start"], row["end"])
        boundary, unit = row["measurement_boundary"], row["unit"]
        if (unit, boundary) != (THERMAL_PROXY_UNIT, "floor_heat_input_proxy") and (
            unit != "kWh" or boundary not in BOUNDARIES
        ):
            raise ValueError("unsupported thermal estimate boundary or unit")
        source = _identity(row["source"], "energy estimate source")
        uncertainty = row.get("uncertainty")
        quantity = _quantity(boundary, source, unit, "estimated",
                             _number(row["value"], "energy estimate"),
                             None if uncertainty is None else _number(uncertainty, "uncertainty"))
        meter = row.get("meter_id")
        if meter is not None:
            _identity(meter, "matching meter")
        rows.append(dict(quantity, start=start, end=end, meter_id=meter, origin=_origin(row.get("origin"))))
    return rows


def _coverage(segments, start, end):
    if not segments:
        return "missing_estimate"
    cursor = start
    for segment in segments:
        if segment["start"] != cursor:
            return "overlap_or_gap"
        cursor = segment["end"]
    return "complete" if cursor == end else "overlap_or_gap"


def _balance(interval, estimates, meter_installation):
    start, end, boundary, meter = (interval[k] for k in ("start", "end", "measurement_boundary", "meter_id"))
    measured = interval["status"] == "measured"
    origin = _meter_origin(meter, meter_installation)
    result = dict(interval, uncertainty=interval["uncertainty_kwh"], resolution_scope="meter_interval_total",
                  estimate=None, scale=None, origin=origin)
    if not measured:
        return dict(result, calibration_status=interval["status"])
    if boundary == "dwelling_import" and not _verified_dwelling_meter(meter, meter_installation):
        return dict(result, calibration_status="uncertain_dwelling_boundary")
    same_boundary = sorted(
        (row for row in estimates if row["meter_id"] == meter and row["measurement_boundary"] == boundary
         and row["start"] < end and start < row["end"]),
        key=lambda row: row["start"],
    )
    if same_boundary and (origin == "unverified" or any(row["origin"] != origin for row in same_boundary)):
        return dict(result, calibration_status="unmatched_evidence_origin")
    compatible = same_boundary
    coverage = _coverage(compatible, start, end)
    if coverage != "complete":
        return dict(result, calibration_status=coverage)
    if len({row["source"] for row in compatible}) != 1:
        return dict(result, calibration_status="mixed_estimate_sources")
    total = fsum(row["value"] for row in compatible)
    estimate_uncertainty = (
        fsum(row["uncertainty"] for row in compatible)
        if all(row["uncertainty"] is not None for row in compatible) else None
    )
    result["estimate"] = _quantity(boundary, compatible[0]["source"], "kWh", "estimated",
                                   total, estimate_uncertainty)
    result["estimate"]["origin"] = origin
    if total == 0:
        return dict(result, calibration_status="zero_estimate")
    measured_kwh, measurement_uncertainty = interval["energy_kwh"], interval["uncertainty_kwh"]
    if measured_kwh <= measurement_uncertainty or estimate_uncertainty is None or total <= estimate_uncertainty:
        return dict(result, calibration_status="uncertain_scale")
    return dict(result, calibration_status="interval_scale", scale={
        "factor": measured_kwh / total,
        "lower": (measured_kwh - measurement_uncertainty) / (total + estimate_uncertainty),
        "upper": (measured_kwh + measurement_uncertainty) / (total - estimate_uncertainty),
        "scope": "same_measurement_boundary_interval_total",
    })


def _installation(data):
    data = data or {}
    location = data.get("location", "unknown")
    if location not in {"unknown", "primary_before_mixer", "secondary_after_mixer"}:
        raise ValueError("unknown meter location")
    meter = data.get("meter_id")
    origin = _origin(data.get("origin", "unverified"))
    if location != "unknown" or origin != "unverified" or meter is not None:
        _identity(meter, "inspected meter")
    consumers = []
    for row in data.get("other_consumers", ()):
        if type(row["included"]) is not bool or type(row["accounted_for"]) is not bool:
            raise ValueError("consumer inclusion and accounting require explicit flags")
        consumers.append({
            "name": _identity(row["name"], "other consumer"),
            "included": row["included"],
            "accounted_for": row["accounted_for"],
        })
    return {
        "meter_id": meter,
        "origin": origin,
        "location": location,
        "source": _identity(data["source"], "meter boundary source") if location != "unknown" else None,
        "uses_primary_flow_as_secondary": False,
        "other_consumers": consumers,
        "issues": [
            *([] if location != "unknown" else ["meter_location_unverified"]),
            *(["primary_flow_does_not_measure_circuit_flow"] if location == "primary_before_mixer" else []),
            *(["unaccounted_other_consumers"] if any(r["included"] and not r["accounted_for"] for r in consumers) else []),
        ],
    }


def _verified_dwelling_meter(meter_id, installation):
    return (installation["meter_id"] == meter_id and installation["location"] != "unknown"
            and "unaccounted_other_consumers" not in installation["issues"])


def _meter_origin(meter_id, installation):
    return installation["origin"] if installation["meter_id"] == meter_id else "unverified"


def _pump_report(pump):
    if pump is None:
        return _quantity("pump_electricity", None, "kWh", "missing", None)
    if "energy_kwh" in pump:
        return dict(_quantity("pump_electricity", _identity(pump["source"], "pump meter source"), "kWh", "measured",
                              _number(pump["energy_kwh"], "pump energy"),
                              _number(pump["uncertainty_kwh"], "pump meter uncertainty")),
                    origin=_origin(pump.get("origin", "unverified")))
    if "runtime_s" not in pump:
        power = _number(pump["power_w"], "estimated pump power")
        source = _identity(pump["power_source"], "estimated pump power source")
        if pump.get("power_uncertainty_w") is not None:
            _number(pump["power_uncertainty_w"], "pump power uncertainty")
        return dict(_quantity("pump_electricity", source, "kWh", "missing", None), power_w=power,
                    reason="pump_runtime_unavailable")
    runtime_s = _number(pump["runtime_s"], "pump runtime")
    if "power_w" not in pump:
        return dict(_quantity("pump_runtime", pump.get("runtime_source"), "s", "observed", runtime_s),
                    energy_kwh=None, origin=_origin(pump.get("origin", "unverified")))
    power = _number(pump["power_w"], "estimated pump power")
    source = _identity(pump["power_source"], "estimated pump power source")
    uncertainty = pump.get("power_uncertainty_w")
    return dict(_quantity("pump_electricity", source, "kWh", "estimated", runtime_s * power / _J_PER_KWH,
                          None if uncertainty is None else runtime_s * _number(uncertainty, "pump power uncertainty")
                          / _J_PER_KWH),
                runtime_s=runtime_s, power_w=power, runtime_source=pump.get("runtime_source"),
                origin=_origin(pump.get("origin", "unverified")))


def _sum_measured(rows, meter, start, end):
    selected = sorted((row for row in rows if row["meter_id"] == meter and
                       row["measurement_boundary"] == "dwelling_import" and
                       row["start"] < end and start < row["end"]), key=lambda row: row["start"])
    if _coverage(selected, start, end) != "complete" or any(row["status"] != "measured" for row in selected):
        return None
    return fsum(row["energy_kwh"] for row in selected), fsum(row["uncertainty_kwh"] for row in selected)


def _savings(intervals, comparison, installation):
    result = {"status": "not_demonstrated", "reason": "missing_comparison", "saving_kwh": None,
              "saving_percent": None}
    if not comparison:
        return result
    mode = comparison["method"]
    if mode not in {"alternating_blocks", "documented_comparison_model"}:
        raise ValueError("invalid measured comparison method")
    meter = _identity(comparison["meter_id"], "comparison meter")
    blocks = []
    for block in comparison["blocks"]:
        start, end = _period(block["start"], block["end"])
        cohort = block["mode"]
        if cohort not in {"baseline", "adaptive"}:
            raise ValueError("invalid comparison block mode")
        blocks.append(dict(block, start=start, end=end, duration_s=_duration(start, end)))
    blocks.sort(key=lambda block: block["start"])
    if len(blocks) < 2 or any(a["end"] > b["start"] for a, b in zip(blocks, blocks[1:])):
        return dict(result, reason="insufficient_or_overlapping_blocks")
    if min(block["duration_s"] for block in blocks) <= 86400:
        return dict(result, reason="single_day_comparison")
    if mode == "alternating_blocks" and (
        len(blocks) < 4 or any(a["mode"] == b["mode"] for a, b in zip(blocks, blocks[1:]))
    ):
        return dict(result, reason="alternation_unproved")
    if not _verified_dwelling_meter(meter, installation):
        return dict(result, reason="uncertain_dwelling_boundary")
    origin = _origin(comparison.get("origin", "unverified"))
    if origin == "unverified" or origin != _meter_origin(meter, installation):
        return dict(result, reason="unmatched_evidence_origin")
    if not all(isinstance(comparison.get(key), str) and comparison[key].strip()
               for key in ("evidence_reference", "usage_basis", "weather_basis", "thermal_storage_basis",
                           "external_heat_basis")):
        return dict(result, reason="missing_comparability_evidence")
    if not all(comparison.get(key) is True for key in ("comparable_usage", "comparable_weather",
                                                      "comparable_start_end_storage", "comparable_external_heat")):
        return dict(result, reason="incomparable_blocks")
    if any(row["meter_id"] == meter and row["measurement_boundary"] == "dwelling_import"
           and blocks[0]["start"] < row["end"] <= blocks[-1]["end"]
           and row["status"] in {"replacement", "reset", "needs_review"} for row in intervals):
        return dict(result, reason="meter_discontinuity")
    summarized = {"baseline": [], "adaptive": []}
    for block in blocks:
        measured = _sum_measured(intervals, meter, block["start"], block["end"])
        if measured is None:
            return dict(result, reason="measured_coverage_missing")
        correction = block.get("correction_kwh", 0)
        if type(correction) not in (int, float) or not isfinite(correction):
            raise ValueError("invalid comparison correction")
        uncertainty = _number(block.get("correction_uncertainty_kwh", 0), "correction uncertainty")
        if correction and (not uncertainty or mode != "documented_comparison_model"):
            return dict(result, reason="unsubstantiated_weather_or_storage_correction")
        summarized[block["mode"]].append((measured[0] + correction, measured[1] + uncertainty, block["duration_s"]))
    if not all(summarized.values()):
        return dict(result, reason="missing_operating_mode")
    baseline, adaptive = (
        tuple(fsum(column) for column in zip(*values, strict=True)) for values in summarized.values()
    )
    basis = adaptive[2] / baseline[2]
    adjusted = baseline[0] * basis
    difference = adjusted - adaptive[0]
    uncertainty = baseline[1] * basis + adaptive[1]
    result.update(uncertainty_kwh=uncertainty, method=mode, blocks=blocks, origin=origin,
                  evidence={key: comparison[key] for key in ("evidence_reference", "usage_basis", "weather_basis",
                                                             "thermal_storage_basis", "external_heat_basis")})
    if adjusted <= 0 or adaptive[0] < 0 or difference <= uncertainty:
        return dict(result, reason="difference_within_uncertainty_or_no_reduction")
    if origin == "synthetic":
        return dict(result, status="synthetic_comparison", reason=None, synthetic_reduction_kwh=difference,
                    synthetic_reduction_percent=100 * difference / adjusted)
    return dict(result, status="measured_comparison", reason=None, saving_kwh=difference,
                saving_percent=100 * difference / adjusted)


def energy_report(meters, *, estimates=(), pump=None, comparison=None, period=None, metrics=None,
                  meter_installation=None):
    """Assess integrated quantities against whole meter intervals from the local journal."""
    estimate_rows = _estimate_rows(estimates)
    installation = _installation(meter_installation)
    intervals = meters["intervals"]
    if period is None:
        ends = [(row["start"], row["end"]) for row in [*intervals, *estimate_rows]]
        period = (min(a for a, _ in ends), max(b for _, b in ends)) if ends else None
    if period is not None:
        period = _period(*period)
    active_metrics = metrics or {}
    visible = intervals if not period else [
        row for row in intervals if row["start"] < period[1] and period[0] < row["end"]
    ]
    return {
        "period": {"start": period[0], "end": period[1]} if period else None,
        "thermal": {
            "meter_intervals": [_balance(row, estimate_rows, installation) for row in visible],
            "meter_readings": meters.get("readings", []),
            "estimates": estimate_rows,
            "unanchored_proxy": _quantity("floor_heat_input_proxy", _FLOOR_PROXY_SOURCE, THERMAL_PROXY_UNIT,
                                          "estimated", None),
            "meter_installation": installation,
        },
        "pump": _pump_report(pump),
        "comfort_degree_hours": active_metrics.get("comfort_degree_hours"),
        "overheating_degree_hours": active_metrics.get("overheating_degree_hours"),
        "forecast_quality": active_metrics.get("forecast_quality"),
        "data_gaps": active_metrics.get("data_gaps", []),
        "weather_correction": active_metrics.get("weather_correction"),
        "external_heat_events": active_metrics.get("external_heat_events", []),
        "uncertainty": {
            "meter": "rounded_displays",
            "model": "reported_per_estimate",
            "comparison": "bounded_by_measured_and_documented_correction_uncertainty",
        },
        "savings": _savings(intervals, comparison, installation),
    }
