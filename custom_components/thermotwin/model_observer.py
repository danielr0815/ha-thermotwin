"""Read-only causal state estimation and open-loop thermal forecasts."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
from hashlib import sha256
import json
from math import hypot, isfinite, sqrt

from .model_archive import HORIZON_SECONDS, BandCalibration, ModelForecast
from .observe_quality import utc, utc_text
from .thermal_model import ThermalControls, ThermalDisturbances, ThermalModel, ThermalState


@dataclass(frozen=True)
class ModelObservation:
    """An event or heartbeat. Inputs submitted with it take effect at ``at``."""

    at: datetime | str
    air_c: Mapping[str, float] = field(default_factory=dict)
    floor_c: Mapping[str, float] = field(default_factory=dict)
    return_c: Mapping[str, float] = field(default_factory=dict)
    available_at: datetime | str | None = None
    air_sigma_k: Mapping[str, float] = field(default_factory=dict)
    floor_sigma_k: Mapping[str, float] = field(default_factory=dict)
    return_sigma_k: Mapping[str, float] = field(default_factory=dict)
    measured_at: datetime | str | None = None
    raw_observations: tuple[dict, ...] = ()
    quality_issues: tuple[str, ...] = ()
    has_unknown_disturbance: bool = False
    air_measured_at: Mapping[str, datetime | str] = field(default_factory=dict)
    data_through: datetime | str | None = None
    floor_measured_at: Mapping[str, datetime | str] = field(default_factory=dict)
    return_measured_at: Mapping[str, datetime | str] = field(default_factory=dict)


@dataclass(frozen=True)
class WeatherInput:
    """One outdoor temperature prediction and its independently recorded availability."""

    valid_at: datetime | str
    received_at: datetime | str
    outdoor_c: float
    source: str
    issued_at: datetime | str | None = None
    origin: str = "observed"


@dataclass(frozen=True)
class ForecastPlanStep:
    valid_at: datetime | str
    controls: ThermalControls


@dataclass(frozen=True)
class ModelEstimate:
    at: datetime
    data_through: datetime
    model_version: str
    quality: str
    state: ThermalState | None
    air_uncertainty_k: Mapping[str, float]
    floor_uncertainty_k: Mapping[str, float]
    mass_uncertainty_k: Mapping[str, float]
    return_uncertainty_k: Mapping[str, float]
    diagnoses: tuple[dict, ...]
    raw_observations: tuple[dict, ...]
    regimes: Mapping[str, str]

    def as_dict(self) -> dict:
        state = self.state
        return {
            "at": utc_text(self.at), "data_through": utc_text(self.data_through),
            "model_version": self.model_version, "quality": self.quality,
            "air_c": dict(state.air_c) if state else {}, "floor_c": dict(state.floor_c) if state else {},
            "mass_c": dict(state.mass_c) if state else {}, "return_c": dict(state.return_c) if state else {},
            "air_uncertainty_k": dict(self.air_uncertainty_k), "floor_uncertainty_k": dict(self.floor_uncertainty_k),
            "mass_uncertainty_k": dict(self.mass_uncertainty_k), "return_uncertainty_k": dict(self.return_uncertainty_k),
            "diagnoses": list(self.diagnoses), "raw_observations": list(self.raw_observations), "regimes": dict(self.regimes),
        }


def _temperature(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or value < -273.15:
        raise ValueError("a finite temperature in Celsius is required")
    return float(value)


def _noise(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or value <= 0:
        raise ValueError("measurement uncertainty must be positive in Kelvin")
    return float(value)


class ThermalObserver:
    """Reduced, diagonal Kalman observer with bounded innovations and separate latent states."""

    def __init__(self, model: ThermalModel, *, source: str = "local", origin: str = "observed",
                 max_measurement_age_s: float = 300, calibration_k: Mapping[tuple[str, int], float] | None = None,
                 parameter_uncertainty_k: float = .55, calibration: BandCalibration | None = None,
                 calibration_model_version: str | None = None):
        if not source or origin not in ("observed", "synthetic"):
            raise ValueError("an explicit observer stream is required")
        self.model = model
        self.source = source
        self.origin = origin
        self.max_measurement_age_s = _noise(max_measurement_age_s)
        self.parameter_uncertainty_k = _noise(parameter_uncertainty_k)
        if calibration_k and calibration_model_version != model.version:
            raise ValueError("configured forecast widths must match the thermal model revision")
        self.calibration_k = {key: _noise(value) for key, value in (calibration_k or {}).items()}
        if calibration is not None and (calibration.source != source or calibration.origin != origin):
            raise ValueError("forecast calibration must match the observer source and origin")
        if calibration is not None and calibration.model_version != model.version:
            raise ValueError("forecast calibration must match the thermal model revision")
        self.calibration = calibration
        self.estimate: ModelEstimate | None = None
        self._controls = ThermalControls()
        self._disturbances = ThermalDisturbances()
        self._last_air: dict[str, datetime] = {}
        self._last_measurements: dict[tuple[str, str], datetime] = {}
        self._unknown = False
        self._suspect_rooms: set[str] = set()

    def update(self, observation: ModelObservation, controls: ThermalControls | None = None,
               disturbances: ThermalDisturbances | None = None) -> ModelEstimate:
        """Propagate past inputs, apply available readings, then remember the new inputs."""
        at = utc(observation.at)
        available = utc(observation.available_at) if observation.available_at is not None else at
        measured = utc(observation.measured_at) if observation.measured_at is not None else available
        if measured > available or available > at:
            raise ValueError("observation was not yet known at the estimation time")
        previous = self.estimate
        if previous is not None and at < previous.at:
            raise ValueError("observer updates must be time ordered")
        next_controls = self._controls if controls is None else controls
        next_disturbances = self._disturbances if disturbances is None else disturbances
        diagnoses = [{"code": issue} for issue in observation.quality_issues]
        state = previous.state if previous else None
        elapsed = (at - previous.at).total_seconds() if previous else 0.0
        model_noise = 0.0
        if state is not None and elapsed:
            evolved = self.model.advance(state, elapsed, self._controls, self._disturbances)
            state = evolved.state
            model_noise = evolved.diagnostics.process_uncertainty_k

        raw = [dict(item) for item in observation.raw_observations]
        corrections = {kind: {} for kind in ("air", "floor", "return")}
        reading_times = dict(self._last_measurements)
        room_ids = self.model.room_ids
        floor_ids = {floor.room_id for floor in self.model.floors}
        known_targets = {"air": room_ids, "floor": floor_ids, "return": self.model.circuit_ids}
        modeled_measurement = self.model.observation(state) if state is not None else None
        for kind, temperatures, sigmas, times in (
            ("air", observation.air_c, observation.air_sigma_k, observation.air_measured_at),
            ("floor", observation.floor_c, observation.floor_sigma_k, observation.floor_measured_at),
            ("return", observation.return_c, observation.return_sigma_k, observation.return_measured_at),
        ):
            for key, submitted in temperatures.items():
                value = _temperature(submitted)
                reading_at = utc(times.get(key, measured))
                if reading_at > available:
                    raise ValueError("measurement time exceeds availability")
                valid = key in known_targets[kind]
                if not valid:
                    raise ValueError(f"unknown {kind} measurement target: {key}")
                stale = (at - reading_at).total_seconds() > self.max_measurement_age_s
                age = reading_times.get((kind, key))
                raw.append({"kind": kind, "id": key, "value_c": value, "measured_at": utc_text(reading_at),
                            "available_at": utc_text(available),
                            "quality": "stale" if stale else "duplicate" if age is not None and reading_at <= age else "measured"})
                if stale or (age is not None and reading_at <= age):
                    continue
                default_sigma = .35 if kind == "air" else .6
                kernel_sigma = modeled_measurement.measurement_uncertainty_k if modeled_measurement else 0
                if kind == "return" and modeled_measurement is not None:
                    kernel_sigma = modeled_measurement.return_uncertainty_k[key]
                corrections[kind][key] = value, _noise(sigmas[key]) if key in sigmas else hypot(default_sigma, kernel_sigma)
                reading_times[kind, key] = reading_at

        if state is None and any(corrections.values()):
            air = {room: corrections["air"].get(room, (20.0,))[0] for room in room_ids}
            floor = {room: corrections["floor"].get(room, (20.0,))[0] for room in floor_ids}
            returns = {key: value for key, (value, _) in corrections["return"].items()}
            state = self.model.initial_state(air, floor, return_c=returns, mass_c=dict.fromkeys(room_ids, 20.0))
            diagnoses.append({"code": "cold_start", "unmeasured_floor_rooms": sorted(floor_ids - corrections["floor"].keys())})

        prior_air = previous.air_uncertainty_k if previous else {}
        prior_floor = previous.floor_uncertainty_k if previous else {}
        prior_mass = previous.mass_uncertainty_k if previous else {}
        prior_return = previous.return_uncertainty_k if previous else {}
        air_sigma = self._propagate_sigma(room_ids, prior_air, 2.5, .65, elapsed, model_noise)
        floor_sigma = self._propagate_sigma(floor_ids, prior_floor, 4.0, .35, elapsed, model_noise)
        mass_sigma = self._propagate_sigma(room_ids, prior_mass, 5.0, .2, elapsed, model_noise)
        return_sigma = self._propagate_sigma(self.model.circuit_ids, prior_return, 5.0, .65, elapsed, model_noise)
        regimes = self._regimes(state, next_controls, next_disturbances, observation.has_unknown_disturbance)
        last_air = dict(self._last_air)
        suspicious = []
        suspect_rooms = set(self._suspect_rooms)
        if state is not None:
            residuals = {}
            corrected = {kind: {} for kind in corrections}
            for kind, values, sigmas in (("air", state.air_c, air_sigma), ("floor", state.floor_c, floor_sigma),
                                        ("return", state.return_c, return_sigma)):
                for key, (value, measurement_sigma) in corrections[kind].items():
                    predicted = values[key]
                    residual = value - predicted
                    detector = max(1.0, 3 * hypot(min(sigmas[key], .6), measurement_sigma))
                    ventilation = kind == "air" and residual < 0 and (
                        self._disturbances.window_open.get(key, False) or next_disturbances.window_open.get(key, False)
                    )
                    suspect = abs(residual) > detector and not ventilation
                    if kind == "air":
                        residuals[key] = residual
                        if not suspect:
                            last_air[key] = reading_times[kind, key]
                            suspect_rooms.discard(key)
                        else:
                            suspect_rooms.add(key)
                    variance = sigmas[key] ** 2
                    if ventilation:
                        variance = max(variance, 1.0)
                    gain = variance / (variance + measurement_sigma ** 2)
                    if suspect:
                        clipped = max(-detector, min(detector, residual))
                        change = min(gain, .25) * clipped
                        sigmas[key] = hypot(sigmas[key], .35)
                        suspicious.append((kind, key))
                    else:
                        change = gain * residual
                        sigmas[key] = max(.08, sqrt(variance * (1 - gain)))
                    if ventilation and abs(residual) > detector:
                        diagnoses.append({"code": "ventilation_drop", "room_id": key, "innovation_k": residual})
                    corrected[kind][key] = predicted + change
            state = self.model.with_observations(state, air_c=corrected["air"], floor_c=corrected["floor"], return_c=corrected["return"])
            for item in raw:
                if (item.get("kind"), item.get("id")) in suspicious and item.get("quality") == "measured":
                    item["quality"] = "suspect"
            diagnoses.extend(self._diagnose(suspicious, residuals, self._disturbances, next_disturbances))
            for room in suspect_rooms:
                if regimes.get(room) != "window_open":
                    regimes[room] = "unknown_disturbance"
            if suspect_rooms and not any(kind == "air" for kind, _ in suspicious):
                diagnoses.append({"code": "unresolved_sensor_or_disturbance", "room_ids": sorted(suspect_rooms)})

        stale_air = sorted(room for room in room_ids if room not in last_air
                           or (at - last_air[room]).total_seconds() > self.max_measurement_age_s)
        if stale_air:
            diagnoses.append({"code": "air_measurement_gap", "room_ids": stale_air})
        quality = "unavailable" if state is None else "degraded" if stale_air or diagnoses else "estimated"
        evidence = utc(observation.data_through) if observation.data_through is not None else available
        if evidence > at:
            raise ValueError("input data cutoff exceeds estimation time")
        through = previous.data_through if previous else evidence
        if observation.data_through is not None and previous is not None and previous.state is None:
            through = evidence
        elif observation.data_through is not None or raw or controls is not None or disturbances is not None:
            through = max(through, evidence)
        estimate = ModelEstimate(at, through, self.model.version, quality, state, air_sigma, floor_sigma, mass_sigma,
                                 return_sigma, tuple(diagnoses), tuple(raw), regimes)
        self.estimate = estimate
        self._controls, self._disturbances = next_controls, next_disturbances
        self._last_air, self._last_measurements = last_air, reading_times
        self._unknown = observation.has_unknown_disturbance
        self._suspect_rooms = suspect_rooms
        return estimate

    @staticmethod
    def _propagate_sigma(ids, prior, cold, rate, elapsed, model_noise):
        return {key: hypot(prior.get(key, cold), hypot(rate, model_noise) * sqrt(elapsed / 3600)) for key in ids}

    def _diagnose(self, suspicious, residuals, previous, current) -> list[dict]:
        result = []
        if previous.supply_c is not None and current.supply_c is not None and abs(current.supply_c - previous.supply_c) >= 2:
            result.append({"code": "supply_temperature_change", "difference_k": current.supply_c - previous.supply_c})
        air = {key: residuals[key] for kind, key in suspicious if kind == "air"}
        if len(air) == 1:
            result.append({"code": "sensor_offset_or_local_disturbance", "innovations_k": air})
        elif len(air) > 1:
            if min(air.values()) * max(air.values()) > 0:
                code = "common_jump_or_system_disturbance"
            elif any(link.adjacency == "connected" and link.room_a in air and link.room_b in air
                     and air[link.room_a] * air[link.room_b] < 0 for link in self.model.links):
                code = "possible_room_coupling_change"
            else:
                code = "ambiguous_multiroom_disturbance"
            result.append({"code": code, "innovations_k": air})
        for kind, key in suspicious:
            if kind != "air":
                result.append({"code": "suspect_measurement", "kind": kind, "id": key})
        return result

    def _regimes(self, state, controls, disturbances, unknown):
        heating = self.model.heated_rooms(controls)
        result = {}
        for room in self.model.room_ids:
            if disturbances.window_open.get(room, False):
                result[room] = "window_open"
            elif unknown or state is None:
                result[room] = "unknown_disturbance"
            elif room in heating:
                result[room] = "heating"
            elif state.floor_c.get(room, state.air_c[room]) > state.air_c[room] + .35:
                result[room] = "afterheat"
            else:
                result[room] = "cooling"
        return result

    def predict(self, issued_at, *, controls: ThermalControls | None = None, disturbances: ThermalDisturbances | None = None,
                plan: Mapping | None = None, weather: Iterable[WeatherInput] = (),
                plan_steps: Iterable[ForecastPlanStep] = ()) -> tuple[ModelForecast, ...]:
        """Emit all six horizons from one estimate, keeping intermediate states uncorrected."""
        issued = utc(issued_at)
        estimate = self.estimate
        if estimate is None or estimate.state is None:
            return ()
        if issued < estimate.at:
            raise ValueError("forecast issue precedes the observer state")
        state = estimate.state
        age = (issued - estimate.at).total_seconds()
        if age:
            state = self.model.advance(state, age, self._controls, self._disturbances).state
        controls = self._controls if controls is None else controls
        base = self._disturbances if disturbances is None else disturbances
        plan_info = {"mode": "persistence", **controls.to_dict()} if plan is None else dict(plan)
        for field_name in ("issued_at", "received_at", "expires_at"):
            if plan_info.get(field_name) is not None:
                instant = utc(plan_info[field_name])
                if field_name != "expires_at" and instant > issued:
                    raise ValueError("forecast plan was not known at issuance")
                plan_info[field_name] = utc_text(instant)
        if plan_info.get("issued_at") and plan_info.get("received_at") and utc(plan_info["issued_at"]) > utc(plan_info["received_at"]):
            raise ValueError("forecast plan receipt precedes its issue")
        steps = tuple(plan_steps)
        if steps and not all(plan_info.get(field_name) for field_name in ("issued_at", "received_at", "expires_at")):
            raise ValueError("scheduled projection requires explicit issue, receipt and expiry times")
        expiry = utc(plan_info["expires_at"]) if plan_info.get("expires_at") else None
        plan_changes = {}
        for step in steps:
            at = utc(step.valid_at)
            if at < issued or at >= expiry or at in plan_changes:
                raise ValueError("forecast plan step falls outside the known plan or conflicts with another step")
            plan_changes[at] = step.controls
        if steps:
            plan_info["steps"] = [{"valid_at": utc_text(at), **item.to_dict()} for at, item in sorted(plan_changes.items())]
        if expiry is not None:
            plan_info["after_expiry_assumption"] = "no_further_heat"
            plan_changes[max(expiry, issued)] = ThermalControls(source="forecast_plan_expired")
        forecast_controls = plan_changes.get(issued, controls)
        started_regimes = self._regimes(state, forecast_controls, base, self._unknown)
        for room in self._suspect_rooms:
            if started_regimes.get(room) != "window_open":
                started_regimes[room] = "unknown_disturbance"
        eligible = self._eligible_weather(weather, issued)
        weather_changes = dict(eligible)
        for index, (valid_at, _) in enumerate(eligible):
            expires_at = valid_at + timedelta(hours=1)
            if index + 1 == len(eligible) or eligible[index + 1][0] > expires_at:
                weather_changes[expires_at] = None
        changes = sorted(plan_changes.keys() | weather_changes.keys())
        change_index = 0
        forecasts = []
        current, current_inputs = issued, base
        max_process_noise = 0.0
        weather_seconds = 0.0
        weather_active = False

        def propagate(until):
            nonlocal current, state, max_process_noise, weather_seconds
            if until > current:
                elapsed = (until - current).total_seconds()
                if weather_active:
                    weather_seconds += elapsed
                evolved = self.model.advance(state, elapsed, forecast_controls, current_inputs)
                state = evolved.state
                max_process_noise = max(max_process_noise, evolved.diagnostics.process_uncertainty_k)
                current = until

        for horizon in HORIZON_SECONDS:
            target = issued + timedelta(seconds=horizon)
            while change_index < len(changes) and changes[change_index] <= target:
                boundary = changes[change_index]
                propagate(boundary)
                if boundary in weather_changes:
                    point = weather_changes[boundary]
                    weather_active = point is not None
                    current_inputs = replace(base, outdoor_c=point["outdoor_c"]) if point is not None else base
                forecast_controls = plan_changes.get(boundary, forecast_controls)
                change_index += 1
            propagate(target)
            eligible_for_horizon = [row for at, row in eligible if at < target]
            fallback = "persistence" if base.outdoor_c is not None else "missing"
            weather_mode = "archived_forecast" if weather_seconds == horizon else f"archived_with_{fallback}" if weather_seconds else fallback
            hours = (horizon + age) / 3600
            fallback_seconds = horizon + age - weather_seconds
            fallback_sigma = .6 if fallback == "persistence" else .95
            weather_sigma = hypot(.23 * sqrt(weather_seconds / 3600), fallback_sigma * sqrt(fallback_seconds / 3600))
            disturbance_sigma = hypot(.9 if self._unknown or self._suspect_rooms or any(base.window_open.values()) else .4, max_process_noise) * sqrt(hours)
            parameter_sigma = self.parameter_uncertainty_k * sqrt(hours)
            applied_calibration, low, high = {}, {}, {}
            known_calibration = self.calibration if self.calibration is not None and self.calibration.frozen_at <= issued else None
            empirical_rooms = []
            for room, central in state.air_c.items():
                sigma = sqrt(estimate.air_uncertainty_k[room] ** 2 + parameter_sigma ** 2 + weather_sigma ** 2 + disturbance_sigma ** 2)
                floor_width = 1.645 * sigma
                empirical_width = self.calibration_k.get((room, horizon))
                if known_calibration is not None:
                    known_error = known_calibration.widths_k.get((room, horizon, started_regimes[room]))
                    if known_error is not None:
                        empirical_rooms.append(room)
                        empirical_width = max(known_error, empirical_width or 0)
                if empirical_width is not None:
                    applied_calibration[room] = empirical_width
                width = max(floor_width, empirical_width or 0)
                low[room], high[room] = central - width, central + width
            components = {"filter_k": dict(estimate.air_uncertainty_k), "parameter_k": parameter_sigma,
                          "weather_k": weather_sigma, "disturbance_k": disturbance_sigma,
                          "empirical_floor_k": applied_calibration, "process_model_k_per_sqrt_hour": max_process_noise,
                          "calibration_frozen_at": utc_text(known_calibration.frozen_at) if known_calibration else None,
                          "calibration_model_version": self.model.version if applied_calibration else None,
                          "calibrated_rooms": sorted(empirical_rooms)}
            forecasts.append(ModelForecast(
                issued, target, estimate.data_through, self.model.version, self.source, self.origin, plan_info,
                {"mode": weather_mode, "persistence_outdoor_c": base.outdoor_c, "points": eligible_for_horizon,
                 "forecast_coverage_fraction": weather_seconds / horizon, "forecast_hold_seconds": 3600},
                started_regimes, dict(state.air_c), low, high, components,
                "empirical_error_floor" if len(empirical_rooms) == len(state.air_c) else "provisional_uncalibrated",
            ))
        issue_bytes = json.dumps([forecast.as_dict() for forecast in forecasts], sort_keys=True,
                                 separators=(",", ":"), allow_nan=False).encode()
        issue_id = sha256(issue_bytes).hexdigest()
        return tuple(replace(forecast, issue_id=issue_id) for forecast in forecasts)

    def _eligible_weather(self, points, issued):
        eligible = {}
        for point in points:
            valid, receipt = utc(point.valid_at), utc(point.received_at)
            issue = utc(point.issued_at) if point.issued_at is not None else None
            if point.origin != self.origin or not point.source or valid < issued or receipt > issued:
                continue
            if issue is not None and (issue > receipt or issue > issued):
                continue
            key = issue or receipt, receipt
            row = {"valid_at": utc_text(valid), "received_at": utc_text(receipt), "source": point.source,
                   "issued_at": utc_text(issue) if issue else None, "origin": point.origin,
                   "outdoor_c": _temperature(point.outdoor_c)}
            current = eligible.get(valid)
            if current is None or key > current[0]:
                eligible[valid] = key, row
            elif key == current[0] and row != current[1]:
                eligible[valid] = key, None
        return [(at, row) for at, (_, row) in sorted(eligible.items()) if row is not None]

    def export(self) -> dict:
        estimate = self.estimate
        return {
            "schema_version": 2, "model_version": self.model.version, "source": self.source, "origin": self.origin,
            "max_measurement_age_s": self.max_measurement_age_s, "parameter_uncertainty_k": self.parameter_uncertainty_k,
            "calibration_k": [[room, horizon, value] for (room, horizon), value in self.calibration_k.items()],
            "estimate": estimate.as_dict() if estimate else None,
            "state": estimate.state.to_dict() if estimate and estimate.state else None,
            "controls": self._controls.to_dict(), "disturbances": self._disturbances.to_dict(),
            "calibration": self.calibration.as_dict() if self.calibration else None,
            "suspect_rooms": sorted(self._suspect_rooms),
            "last_air": {room: utc_text(at) for room, at in self._last_air.items()},
            "last_measurements": [[kind, key, utc_text(at)] for (kind, key), at in self._last_measurements.items()],
            "unknown_disturbance": self._unknown,
        }

    @classmethod
    def restore(cls, model: ThermalModel, data: Mapping) -> ThermalObserver:
        if data.get("schema_version") != 2 or data.get("model_version") != model.version:
            raise ValueError("observer checkpoint is incompatible with the model")
        observer = cls(model, source=data["source"], origin=data["origin"],
                       max_measurement_age_s=data["max_measurement_age_s"],
                       parameter_uncertainty_k=data["parameter_uncertainty_k"],
                       calibration_k={(room, horizon): value for room, horizon, value in data["calibration_k"]},
                       calibration_model_version=data["model_version"],
                       calibration=BandCalibration.from_dict(data["calibration"]) if data.get("calibration") else None)
        observer._controls = ThermalControls.from_dict(data["controls"])
        observer._disturbances = ThermalDisturbances.from_dict(data["disturbances"])
        observer._suspect_rooms = set(data.get("suspect_rooms", ()))
        observer._last_air = {room: utc(at) for room, at in data["last_air"].items()}
        observer._last_measurements = {(kind, key): utc(at) for kind, key, at in data["last_measurements"]}
        observer._unknown = data["unknown_disturbance"]
        if saved := data["estimate"]:
            state = ThermalState.from_dict(data["state"]) if data["state"] is not None else None
            if state is not None:
                state = model.with_observations(state)
            observer.estimate = ModelEstimate(
                utc(saved["at"]), utc(saved["data_through"]), model.version, saved["quality"], state,
                saved["air_uncertainty_k"], saved["floor_uncertainty_k"], saved["mass_uncertainty_k"],
                saved["return_uncertainty_k"], tuple(saved["diagnoses"]), tuple(saved["raw_observations"]), saved["regimes"],
            )
        return observer
