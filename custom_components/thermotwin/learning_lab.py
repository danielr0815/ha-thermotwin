"""Bind qualified virtual models to the primary observer and M3's existing safety authority."""
from __future__ import annotations

from dataclasses import asdict, replace
from datetime import timedelta
from math import isfinite

from .learning_data import LearningProfile, LearningSample, evidence_id
from .learning_registry import LearningRegistry
from .model_observer import ThermalObserver
from .model_projection import project_heat
from .observe_quality import utc, utc_text
from .model_identification import ParameterPrior


def configured_actuators(sim):
    control = sim._local_control
    if not control:
        return {"source": "legacy_virtual_plant"}
    return {"source": "commissioned_virtual_plant", "pump": asdict(control.requested_pump),
            "valves": {group: {"configured": asdict(profile), "default_fields": profile.default_times}
                       for group, profile in control.valve_profiles.items()}}


def settings_for(model, raw):
    if not isinstance(raw, dict) or raw.keys() - {"room_use", "sensor_offsets_k", "fixed_factors"}:
        raise ValueError("Invalid learning settings")
    uses, offsets, factors = (raw.get(key, {}) for key in ("room_use", "sensor_offsets_k", "fixed_factors"))
    if not all(isinstance(part, dict) for part in (uses, offsets, factors)):
        raise ValueError("Learning settings require named values")
    if (uses.keys() | offsets.keys()) - set(model.room_ids) or factors.keys() - {"heat", "loss"}:
        raise ValueError("Unknown room or learning parameter")
    if any(type(use) is not str or not use.strip() or len(use) > 100 for use in uses.values()):
        raise ValueError("Invalid room use")
    for group, lower, upper in ((offsets, -10, 10), (factors, .2, 2.5)):
        if any(type(v) not in (int, float) or not isfinite(v) or not lower <= v <= upper for v in group.values()):
            raise ValueError("Learning parameter outside its range")
    return {"room_use": dict(uses), "sensor_offsets_k": dict(offsets), "fixed_factors": dict(factors)}


def model_for(base, factors):
    return base.with_multipliers(**factors) if factors else base


def transfer_observer(observer, model):
    # The source and destination models validate topology and state before any live switch.
    new = ThermalObserver(model, source=observer.source, origin=observer.origin,
                          max_measurement_age_s=observer.max_measurement_age_s)
    if observer.estimate is not None:
        previous = observer.estimate
        state = model.transfer_state(previous.state, from_model=observer.model) if previous.state else None
        new.estimate = replace(previous, model_version=model.version, state=state)
    new._controls, new._disturbances = observer._controls, observer._disturbances
    new._suspect_rooms = set(observer._suspect_rooms)
    new._last_air, new._last_measurements = dict(observer._last_air), dict(observer._last_measurements)
    new._unknown = observer._unknown
    return new


def apply_bands(forecasts, widths, multiplier, identity, *, allow_empirical, suspended=False):
    result = []
    for row in forecasts:
        lower, upper, used, physical, empirical = {}, {}, [], {}, {}
        for room, central in row.air_c.items():
            calibrated = widths.get(room, {}).get(str(row.horizon_seconds // 3600)) if row.horizon_seconds % 3600 == 0 else None
            physical[room] = max(central - row.lower_c[room], row.upper_c[room] - central)
            width = physical[room]
            if (allow_empirical and calibrated is not None and row.regimes.get(room) not in
                    {"window_open", "unknown_disturbance"}):
                empirical[room] = calibrated
                width = max(width, calibrated)
                used.append(room)
            lower[room], upper[room] = central - width * multiplier, central + width * multiplier
        payload = dict(row.uncertainty_components, calibrated_rooms=used, drift_multiplier=multiplier,
                       learning_version=identity, physical_halfwidth_k=physical,
                       calibrated_residual_halfwidth_k=empirical)
        basis = "physical_and_calibrated_envelope" if used else row.band_basis
        result.append(replace(row, lower_c=lower, upper_c=upper, band_basis=basis, uncertainty_components=payload,
                              plan=dict(row.plan, learning_version=identity, predictive_use_suspended=suspended)))
    if result:
        digest = evidence_id("published-forecast", [r.as_dict() for r in result])
        result = [replace(row, issue_id=digest) for row in result]
    return tuple(result)


class LearningLab:
    def __init__(self, base, timezone, installation, *, serial=1, settings=None, actuator_profile=None):
        self.base = base
        self.serial = serial
        self.installation = installation
        self.actuator_profile = actuator_profile or {"source": "legacy_virtual_plant"}
        self.settings = settings_for(base, settings or {})
        self.profile = LearningProfile(tuple(base.room_ids), timezone)
        self.registry = LearningRegistry(self.generation, self.profile.profile_id, self.profile.critical_zones)
        self.shadow = None
        self.last_history = None
        self.last_recorded_at = None
        self.confirm_next_second = False
        self.pending_samples = []
        self.last_evaluation = None
        self.last_end_test = None

    @property
    def generation(self):
        return evidence_id("virtual-plant-generation", [self.installation, self.serial, self.base.version,
                                                       self.settings, self.profile.profile_id, self.actuator_profile])

    def priors(self):
        previous = {key: ParameterPrior(value, .2, 2.5, "last_approved")
                    for key, value in self.registry.factors.items()}
        fixed = {key: ParameterPrior(value, .2, 2.5, "user_fixed", True)
                 for key, value in self.settings["fixed_factors"].items()}
        return previous | fixed

    def change_generation(self, sim, base, *, settings=None, reason):
        self.base = base
        self.actuator_profile = configured_actuators(sim)
        self.serial += 1
        self.settings = settings_for(base, settings or {})
        self.profile = LearningProfile(tuple(base.room_ids), sim._configuration.timezone)
        self.registry.rebind(self.generation, self.profile.profile_id, self.profile.critical_zones,
                             now=sim._now, topology_change=reason if reason == "thermal_topology_changed" else None)
        self.shadow = self.last_history = self.last_evaluation = self.last_end_test = self.last_recorded_at = None
        self.confirm_next_second = False
        self.pending_samples = []

    def synchronize(self, sim, lab):
        registry = self.registry
        model = model_for(self.base, registry.factors)
        if lab.model.version != model.version:
            if lab.trial.current:
                raise ValueError("Finish the virtual learning trial before changing the model")
            lab.observer = (self.shadow if self.shadow and self.shadow.model.version == model.version
                            else transfer_observer(lab.observer, model))
            for members, (state, suppressed) in lab.ventilation.episodes.items():
                lab.ventilation.episodes[members] = model.transfer_state(state, from_model=lab.model), suppressed
            lab.model = model
        if registry.candidate_id:
            candidate = model_for(self.base, registry.candidate_factors)
            if self.shadow is None or self.shadow.model.version != candidate.version:
                self.shadow = transfer_observer(lab.observer, candidate)
        else:
            self.shadow = None
        self.enforce_fallback(sim)

    def enforce_fallback(self, sim):
        if self.registry.fallback_required and sim._local_control:
            sim._model_lab.trial.stop(sim, "learned_model_fallback")
            if sim._local_control.sequence.operating_state in {"READY", "CONTROL"}:
                sim._local_control.sequence.set_operating_state(sim._seconds, "FALLBACK")

    def record(self, sim, lab, observation, inputs, disturbances):
        at = sim._now
        measured = observation.air_c
        control = sim._local_control
        actuators_known = control and (
            control.sequence.config_version == str(control.revision) and control.sequence.profile.mode != "EXTERNAL_DUTY"
            and all(channel.electrical_state is not None and not channel.failure
                    for channel in control.sequence.adapter.channels.values()))
        qualified = (actuators_known and set(measured) >= set(self.profile.critical_zones) and not observation.has_unknown_disturbance and sim._local_control is not None
                     and disturbances.supply_c is not None and
                     not sim._local_control.causes and not sim._local_control.sequence.fault_active)
        self.observe_outcomes(sim, observation, inputs, disturbances, bool(qualified))
        hour = at.minute == 0 and at.second == 0
        # The plant continuously reports actual flow. Record changes and scheduled hourly origins.
        # Inputs belong to the instant they become known; future executed flows are never forecast inputs.
        status = "synthetic" if qualified else "missing"
        signature = [inputs.pump_on, dict(inputs.effective_flow), disturbances.supply_c, dict(disturbances.window_open), status]
        stamp = utc_text(at)
        if stamp == self.last_recorded_at:
            # Keep the first published origin immutable. Take a new real receipt at the next clock tick
            # when a second service call changes the plant at the same virtual instant.
            self.confirm_next_second |= signature != self.last_history
            return
        if not hour and not self.confirm_next_second and signature == self.last_history:
            return
        self.confirm_next_second = False
        self.last_recorded_at, self.last_history = stamp, signature
        initial, plan, steps = project_heat(sim) if hour else (inputs, {}, ())
        if hour and plan.get("expires_at"):
            from .model_observer import ForecastPlanStep
            frozen_plan = (ForecastPlanStep(at, initial), *steps)
            plan_times = [plan.get(key) for key in ("issued_at", "received_at", "expires_at")]
        else:
            frozen_plan, plan_times = (), (None, None, None)
        sample = LearningSample(observation, inputs, disturbances, tuple(frozen_plan), (), status, *plan_times)
        self.pending_samples.append(sample)
        if not hour or not qualified:
            return
        self.issue_due(lab, at, initial, disturbances, plan, steps)

    def observe_outcomes(self, sim, observation, inputs, disturbances, qualified):
        if self.shadow is not None:
            self.shadow.update(observation, inputs, disturbances)
        self.registry.observe(at=sim._now, air_c=observation.air_c, usable=qualified, technical_issue=not qualified)
        self.enforce_fallback(sim)

    def issue_due(self, lab, at, initial, disturbances, plan, steps, weather=()):
        registry = self.registry
        streams = []
        if registry.candidate_id and self.shadow:
            streams.append((registry.candidate_id, self.shadow, registry.candidate_band_widths))
        if registry.active_id != registry.base_id:
            streams.append((registry.active_id, lab.observer, registry.band_widths))
        for identity, observer, widths in streams:
            if not registry.wants_prediction(origin=at, model_id=identity):
                continue
            issued = observer.predict(at, controls=initial, disturbances=disturbances, plan=plan, plan_steps=steps, weather=weather)
            if not issued:
                continue
            predictions = forecast_cells(issued, widths, self.profile.critical_zones)
            registry.issue_prediction(origin=at, model_id=identity, forecasts=predictions)


    def export(self):
        return {"serial": self.serial, "installation": self.installation, "settings": self.settings,
                "registry": self.registry.export(),
                "shadow": self.shadow.export() if self.shadow else None,
                "last_history": self.last_history, "last_recorded_at": self.last_recorded_at,
                "confirm_next_second": self.confirm_next_second, "last_evaluation": self.last_evaluation,
                "last_end_test": self.last_end_test, "outbox": [sample.as_dict() for sample in self.pending_samples]}

    @classmethod
    def restore(cls, base, sim, data, restart):
        result = cls(base, sim._configuration.timezone, data["installation"], serial=data["serial"], settings=data["settings"],
                     actuator_profile=configured_actuators(sim))
        result.registry = LearningRegistry.restore(data["registry"], generation=result.generation,
                                                   profile=result.profile.profile_id, critical_zones=result.profile.critical_zones,
                                                   now=sim._now)
        if data.get("shadow") and result.registry.candidate_id:
            model = model_for(base, result.registry.candidate_factors)
            result.shadow = ThermalObserver.restore(model, data["shadow"])
        result.last_history = data["last_history"]
        result.last_recorded_at = data.get("last_recorded_at")
        result.confirm_next_second = data.get("confirm_next_second", False)
        result.last_evaluation = data.get("last_evaluation")
        result.last_end_test = data.get("last_end_test")
        if restart:
            from .learning_data import decode_sample
            result.pending_samples = [decode_sample(row) for row in data.get("outbox", [])]
        if restart and result.registry.pending_ticket:
            result.registry.cancel_fit(result.registry.pending_ticket, now=sim._now, reason="home_assistant_restart")
        return result


def forecast_cells(forecasts, widths, rooms):
    return {room: {str(row.horizon_seconds // 3600):
                   (row.air_c[room], row.air_c[room] - widths[room][str(row.horizon_seconds // 3600)],
                    row.air_c[room] + widths[room][str(row.horizon_seconds // 3600)])
                   for row in forecasts if row.horizon_seconds in (3600, 10800, 21600, 86400)} for room in rooms}
