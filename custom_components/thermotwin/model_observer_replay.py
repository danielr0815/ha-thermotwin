"""Point-in-time replay of M2 observation events through the thermal observer."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import sqrt

from .model_archive import ForecastActual, ModelForecast, ModelForecastArchive, forecast_metrics
from .model_observer import ModelEstimate, ModelObservation, ThermalObserver, WeatherInput
from .observe_forecast import ForecastArchive
from .observe_quality import _active_entity, _normalize, _version_periods, fuse_temperatures, utc, utc_text
from .observe_store import ObserveStore
from .thermal_model import ThermalControls, ThermalDisturbances

_TICK = timedelta(seconds=60)
_FORECAST_INTERVAL = timedelta(hours=1)
_TEMPERATURES = {"room_temperature", "floor_temperature", "outdoor_temperature", "supply_temperature", "return_temperature"}
_BINARY = {"window_contact", "pump_feedback", "valve_feedback"}
_SUPPORTED = _TEMPERATURES | _BINARY | {"solar_irradiance"}


@dataclass(frozen=True)
class ModelReplay:
    source: str
    origin: str
    start: datetime
    end: datetime
    mode: str
    estimates: tuple[ModelEstimate, ...]
    forecasts: tuple[ModelForecast, ...]
    actuals: tuple[ForecastActual, ...]
    limitations: Mapping[str, int]
    metrics: tuple[dict, ...]

    def as_dict(self, *, include_estimates: bool = True) -> dict:
        return {
            "source": self.source, "origin": self.origin, "start": utc_text(self.start), "end": utc_text(self.end),
            "mode": self.mode, "estimate_count": len(self.estimates), "forecast_count": len(self.forecasts),
            "actual_count": len(self.actuals), "last_estimate": self.estimates[-1].as_dict() if self.estimates else None,
            "estimates": [estimate.as_dict() for estimate in self.estimates] if include_estimates else [],
            "forecasts": [forecast.as_dict() for forecast in self.forecasts], "limitations": dict(self.limitations),
            "metrics": list(self.metrics),
        }


def _active_policy(periods, at):
    return next((policy for policy, effective, until in reversed(periods) if effective <= at < until), None)


def _weather_points(archive, signal, source, origin, issued):
    if archive is None or signal is None:
        return ()
    valid = issued.replace(minute=0, second=0, microsecond=0)
    if valid < issued:
        valid += _FORECAST_INTERVAL
    points = []
    end = issued + timedelta(hours=24)
    while valid <= end:
        row = archive.as_of(signal, issued, valid, source=source, origin=origin)
        if row["status"] == "available":
            sample = _normalize({"event_at": valid, "value": row["value"], "unit": row["unit"]}, {"kind": "outdoor_temperature"})
            if sample.value is not None and -100 <= sample.value <= 150:
                points.append(WeatherInput(valid, row["received_at"], sample.value, row["source"], row["issued_at"], origin))
        valid += _FORECAST_INTERVAL
    return tuple(points)


def _signal_sample(event, policy):
    if event["quality"] in ("unavailable", "missing", "suspect") and event["source_kind"] != "ha_csv":
        return None, event["quality"]
    if policy["kind"] == "valve_feedback" and policy.get("value_type") == "continuous":
        sample = _normalize(event, policy)
        if sample.value is None:
            return None, sample.reason
        converted = sample.value / 100 if sample.unit == "%" else sample.value
        if sample.unit not in ("%", "1", "fraction") or not 0 <= converted <= 1:
            return None, "unsupported_valve_feedback_unit"
        return converted, None
    if policy["kind"] == "solar_irradiance":
        sample = _normalize(event, policy)
        if sample.value is None or sample.unit not in ("W/m²", "W/m2") or sample.value < 0:
            return None, sample.reason or "unsupported_solar_unit"
        return sample.value, None
    sample = _normalize(event, policy)
    if sample.value is not None and policy["kind"] in _TEMPERATURES and not -100 <= sample.value <= 150:
        return None, "temperature_outside_model_range"
    return sample.value, sample.reason


def _replay_events(events, policies, start, end, origin, retrospective, limitations):
    by_receipt = defaultdict(list)
    for event in events:
        if event["origin"] != origin:
            continue
        at, received = utc(event["event_at"]), utc(event["received_at"])
        available = max(at, received)
        if retrospective and event["source_kind"] in ("ha_csv", "ha_rest"):
            available = at
        if available >= end:
            limitations["unavailable_within_replay"] += 1
            continue
        if event["source_kind"] == "ha_csv" and not retrospective:
            limitations["csv_without_historical_receipt"] += 1
            continue
        policy = _active_policy(policies.get(event["signal_id"], ()), at)
        if policy is None or not policy.get("enabled", True) or policy["kind"] not in _SUPPORTED:
            continue
        if (event.get("binding_version_unverified") or event["config_version"] != policy["config_version"]
                or event["entity_id"] != _active_entity(policy, at)):
            limitations["unverified_binding"] += 1
            continue
        measured = utc(event["measurement_at"]) if event.get("measurement_at") else at
        raw = {key: event[key] for key in ("event_id", "event_at", "received_at", "signal_id", "unit", "state", "quality")}
        if (event.get("boundary") and not event.get("measurement_at")) or measured > at:
            value, reason = None, "unverified_prior_age"
        else:
            value, reason = _signal_sample(event, policy)
        if reason:
            limitations[reason] += 1
        by_receipt[max(start, available)].append((at, measured, event, policy, value, raw))
    return by_receipt


def _update_signals(changes, current, policies, at, limitations):
    by_signal = defaultdict(list)
    for change in changes:
        by_signal[change[2]["signal_id"]].append(change)
    new_measurements = set()
    for signal, candidates in by_signal.items():
        latest = max(row[0] for row in candidates)
        if signal in current and latest < current[signal][0]:
            limitations["out_of_order_delivery"] += 1
            continue
        candidates = [row for row in candidates if row[0] == latest]
        if signal in current and latest == current[signal][0] and current[signal] not in candidates:
            candidates.append(current[signal])
        signatures = {row[4] for row in candidates}
        order_groups = {row[2].get("order_group") for row in candidates}
        sequences = {row[2].get("source_order") for row in candidates}
        chosen = max(candidates, key=lambda row: row[2]["source_order"])
        if len(signatures) > 1 and (len(order_groups) != 1 or None in order_groups or len(sequences) != len(candidates)):
            chosen = (*chosen[:4], None, chosen[5] | {"quality": "ambiguous_order"})
            limitations["ambiguous_order"] += 1
        policy = _active_policy(policies[signal], at)
        if policy is None or policy["config_version"] != chosen[3]["config_version"] or (
            chosen[2]["entity_id"] != _active_entity(policy, at)
        ):
            continue
        if current.get(signal) != chosen:
            new_measurements.add(signal)
        current[signal] = chosen
    return new_measurements


def _input_output(model, policies, current, changed, at, coverage, max_age):
    rooms, floors, returns = defaultdict(dict), defaultdict(list), defaultdict(list)
    outdoor, supply, pumps, windows, flow, sun = [], [], [], defaultdict(list), defaultdict(list), defaultdict(list)
    floor_room_ids = {floor.room_id for floor in model.floors}
    expected_signals, missing = set(), set()
    measurement_times, floor_times, return_times = defaultdict(list), defaultdict(list), defaultdict(list)
    for signal, history in policies.items():
        policy = _active_policy(history, at)
        if policy is None or not policy.get("enabled", True) or policy["kind"] not in _SUPPORTED:
            continue
        kind, room, circuit = policy["kind"], policy.get("room_id"), policy.get("circuit_id")
        if kind in ("valve_feedback", "return_temperature") and circuit is None:
            matching = [key for key, target in model.circuit_rooms.items() if target == room]
            circuit = matching[0] if len(matching) == 1 else None
        expected_signals.add(kind)
        if kind in {"pump_feedback", "valve_feedback"} and policy.get("confirmed") is not True:
            missing.add("unqualified_" + kind)
            continue
        row = current.get(signal)
        if row is None:
            missing.add(kind)
            continue
        event_at, measured, event, recorded_policy, value, _ = row
        age_limit = policy.get("max_age_seconds") or max_age
        if (recorded_policy["config_version"] != policy["config_version"] or event["entity_id"] != _active_entity(policy, at)
                or value is None or ((at - measured).total_seconds() >= age_limit and not (
                    kind in _BINARY and policy.get("value_type") == "binary" and _continuous_coverage(coverage.get(signal, ()), event, event_at, at)
                ))):
            missing.add(kind)
            continue
        if kind == "room_temperature" and room in model.room_ids:
            if signal in changed:
                rooms[room][signal] = value
                measurement_times[room].append(measured)
        elif kind == "floor_temperature" and room in floor_room_ids and signal in changed:
            floors[room].append(value)
            floor_times[room].append(measured)
        elif kind == "return_temperature" and circuit in model.circuit_ids and signal in changed:
            returns[circuit].append(value)
            return_times[circuit].append(measured)
        elif kind == "outdoor_temperature":
            outdoor.append(value)
        elif kind == "supply_temperature":
            supply.append(value)
        elif kind == "pump_feedback":
            pumps.append(bool(value))
        elif kind == "window_contact" and room in model.room_ids:
            windows[room].append(bool(value))
        elif kind == "valve_feedback" and circuit in model.circuit_ids:
            if policy.get("value_type") == "continuous":
                flow[circuit].append(value)
            elif policy.get("feedback_semantics") == "open_end_switch" and value:
                flow[circuit].append(1.0)
            elif policy.get("feedback_semantics") == "closed_end_switch" and value:
                flow[circuit].append(0.0)
            else:
                missing.add("mechanical_valve_position_unknown")
        elif kind == "solar_irradiance" and policy.get("orientation"):
            sun[policy["orientation"]].append(value)
        elif kind not in _TEMPERATURES:
            missing.add(kind)

    air, air_sigma = {}, {}
    for room, values in rooms.items():
        weights = {signal: _active_policy(policies[signal], at).get("fusion_weight", 1.0) for signal in values}
        fused = fuse_temperatures(values, weights)
        air[room] = fused["value"]
        air_sigma[room] = max(.2, .35 / sqrt(sum(fused["weights"].values())), (fused["spread_kelvin"] or 0) / 2)
    pump_conflict = len(set(pumps)) > 1
    flow_conflicts = {key for key, values in flow.items() if len(set(values)) > 1}
    controls = ThermalControls(
        bool(pumps) and all(pumps), {key: values[0] for key, values in flow.items() if key not in flow_conflicts},
        source="m2_pump_and_valve_feedback_proxy", uncertainty_fraction=.45,
    )
    # Missing pump or valve evidence stays visible when projecting a neutral input.
    absent = {"outdoor_temperature", "pump_feedback", "valve_feedback"} - expected_signals
    if controls.pump_on and not supply:
        absent.add("supply_temperature")
    issues = sorted(missing | absent | ({"pump_feedback_conflict"} if pump_conflict else set())
                    | ({"valve_feedback_conflict"} if flow_conflicts else set()))
    disturbances = ThermalDisturbances(
        outdoor_c=sum(outdoor) / len(outdoor) if outdoor else None,
        supply_c=sum(supply) / len(supply) if supply else None,
        window_open={key: any(values) for key, values in windows.items()},
        irradiance_w_m2={key: sum(values) / len(values) for key, values in sun.items()},
        input_uncertainty_k=.65 if issues else .2,
    )
    observations = dict(
        air_c=air, air_sigma_k=air_sigma, air_measured_at={room: max(times) for room, times in measurement_times.items()},
        floor_c={key: sum(values) / len(values) for key, values in floors.items()},
        floor_measured_at={room: max(times) for room, times in floor_times.items()},
        return_c={key: sum(values) / len(values) for key, values in returns.items()},
        return_measured_at={circuit: max(times) for circuit, times in return_times.items()},
        quality_issues=tuple(f"missing_or_ambiguous_{issue}" for issue in issues),
        has_unknown_disturbance=bool(issues),
    )
    return controls, disturbances, observations


def _continuous_coverage(rows, event, event_at, at):
    cursor = event_at
    for start, end, known, row in rows:
        if (known > at or row["origin"] != event["origin"] or row.get("config_version") != event["config_version"]
                or row.get("entity_id") != event["entity_id"] or row.get("source_kind") != event["source_kind"]
                or start > cursor or end <= cursor):
            continue
        cursor = end
        if cursor >= at:
            return True
    return False


def replay_observer(observer: ThermalObserver, store: ObserveStore, start, end, *, source: str,
                    origin: str = "observed", archive: ModelForecastArchive | None = None,
                    weather_archive: ForecastArchive | None = None, weather_signal_id: str | None = None,
                    weather_source: str | None = None, warmup_seconds: int = 0, retrospective: bool = False,
                    forecast_interval_seconds: int = 3600) -> ModelReplay:
    """Replay original deliveries and sixty-second heartbeats, with explicit provenance and optional warmup."""
    start, end = utc(start), utc(end)
    if start >= end or source != observer.source or origin != observer.origin or observer.estimate is not None:
        raise ValueError("a fresh observer with the requested source and origin and a nonempty interval is required")
    if warmup_seconds < 0 or forecast_interval_seconds < 60:
        raise ValueError("invalid replay warmup or issuance interval")
    if retrospective and archive is not None:
        raise ValueError("retrospective values cannot be added to the point-in-time archive")
    read_start = start - timedelta(seconds=warmup_seconds)
    predecessor_search = read_start - timedelta(seconds=observer.max_measurement_age_s)
    mappings, events, coverage = store.report_inputs(utc_text(predecessor_search), utc_text(end), source=source, point_in_time=not retrospective)
    policies = {mapping["signal_id"]: [(policy, effective, right) for policy, effective, _, right in _version_periods(mapping, predecessor_search, end)]
                for mapping in mappings}
    coverage_by_signal = defaultdict(list)
    for row in coverage:
        if row.get("complete") and (row.get("received_at") or retrospective):
            until = utc(row["end"])
            received = max(until, utc(row["received_at"])) if row.get("received_at") else until
            coverage_by_signal[row["signal_id"]].append((utc(row["start"]), until, received, row))
    for rows in coverage_by_signal.values():
        rows.sort(key=lambda row: row[:3])
    limitations = Counter()
    deliveries = _replay_events(events, policies, read_start, end, origin, retrospective, limitations)
    schedule = set(deliveries) | {read_start, start}
    for history in policies.values():
        for policy, effective, right in history:
            if read_start <= effective < end:
                schedule.add(effective)
            for alias in policy.get("aliases", ()):
                for key in ("from", "until"):
                    if alias.get(key) is not None and read_start <= utc(alias[key]) < min(right, end):
                        schedule.add(utc(alias[key]))
    for rows in deliveries.values():
        for _, measured, _, policy, value, _ in rows:
            if value is not None:
                expires = measured + timedelta(seconds=policy.get("max_age_seconds") or observer.max_measurement_age_s)
                if read_start <= expires < end:
                    schedule.add(expires)
    tick = read_start
    while tick < end:
        schedule.add(tick)
        tick += _TICK
    issues = set()
    issued = start
    while issued < end:
        issues.add(issued)
        issued += timedelta(seconds=forecast_interval_seconds)
    schedule.update(issues)

    estimates, forecasts, actuals = [], [], []
    current = {}
    data_through = None
    for at in sorted(schedule):
        changes = deliveries.get(at, ())
        if changes:
            # The clamped warmup-start processing timestamp does not re-date a prior reading.
            observed_through = max(max(row[0], utc(row[2]["received_at"])) for row in changes)
            cutoff = min(at, observed_through)
            data_through = max(data_through, cutoff) if data_through is not None else cutoff
        changed = _update_signals(changes, current, policies, at, limitations)
        controls, disturbances, values = _input_output(observer.model, policies, current, changed, at, coverage_by_signal,
                                                        observer.max_measurement_age_s)
        raw = tuple(row[5] for row in changes)
        estimate = observer.update(ModelObservation(at, raw_observations=raw, data_through=data_through, **values),
                                   controls, disturbances)
        if at < start:
            continue
        estimates.append(estimate)
        rejected = {row["id"] for row in estimate.raw_observations
                    if row.get("kind") == "air" and row.get("quality") == "suspect"}
        for room, value in values["air_c"].items():
            measured = values["air_measured_at"][room]
            if room not in rejected and measured >= start:
                actuals.append(ForecastActual(measured, room, value, source, origin,
                                              estimate.regimes.get(room) if measured == at else None, at))
        if at in issues:
            weather_bindings = [signal for signal, history in policies.items()
                                if (policy := _active_policy(history, at)) is not None
                                and policy["kind"] == "weather_forecast" and policy.get("enabled", True)]
            selected_weather = weather_signal_id or (weather_bindings[0] if len(weather_bindings) == 1 else None)
            if weather_signal_id is None and len(weather_bindings) > 1:
                limitations["ambiguous_weather_binding"] += 1
            points = _weather_points(weather_archive, selected_weather, weather_source or source, origin, at)
            if not points:
                limitations["historical_weather_forecast_missing"] += 1
            forecasts.extend(observer.predict(at, weather=points))
    if archive is not None:
        archive.append(forecasts)
    metrics = forecast_metrics(forecasts, actuals)
    limitations["forecast_targets_without_eligible_actual"] += sum(len(point.air_c) for point in forecasts) - sum(
        row["samples"] for row in metrics
    )
    return ModelReplay(source, origin, start, end, "retrospective" if retrospective else "point_in_time",
                       tuple(estimates), tuple(forecasts), tuple(actuals), dict(limitations),
                       tuple(metrics))
