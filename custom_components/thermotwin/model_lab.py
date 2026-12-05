"""Passive M4 observer and bounded experiments on the simulator's commissioned actuators."""

from dataclasses import replace

from .model_observer import ModelObservation, ThermalObserver
from .model_trial import LearningTrial
from .model_ventilation import VentilationReference
from .thermal_model import ThermalControls, ThermalDisturbances
from .model_site import build_site_model


class ModelLab:
    def __init__(self, sim, site=None, *, validated_model=None, previous_supply=None):
        self.site = dict(site or {})
        self.learning = None
        self.model = validated_model or build_site_model(sim.configuration(), self.site)
        self.observer = ThermalObserver(self.model, source="virtual_plant", origin="synthetic")
        self.trial = LearningTrial()
        self.ventilation = VentilationReference()
        self.window_modes = {}
        self.revision = 1
        self.last_sample = -60
        self.last_actuation = None
        self.supply_setpoint_c = None
        self.supply_uncertain_until = -1
        self.supply_revision = 0
        self.supply_reason = "initial"
        self.last_supply = None
        if previous_supply is not None:
            (self.supply_setpoint_c, self.supply_revision, self.supply_uncertain_until,
             self.supply_reason, self.last_supply) = previous_supply
        self.observe(sim)

    @staticmethod
    def actuator_state(sim):
        actuators = sim._actuators
        return [bool(actuators.pump_on), sorted(group for group, valve in actuators.valves.items() if valve.command)]

    def inputs(self, sim):
        circuits = sim._actuators.flows(sim._circuit_groups)
        control = sim._local_control
        supply = control.signals["supply_c"] if control and control.signals["supply_online"] else None
        # The legacy plant also has a synthetic fixed supply; a disconnected M3 sensor
        # is deliberately kept missing rather than replaced by this commissioning value.
        if control is None:
            supply = 33.0
        external = bool(control and control.sequence.profile.mode == "EXTERNAL_DUTY")
        inputs = ThermalControls(pump_on=bool(sim._actuators.pump_on), effective_flow=circuits,
                                 source="external_duty_average" if external else "virtual_effective_flow",
                                 uncertainty_fraction=0.5 if external else 0.1)
        disturbances = ThermalDisturbances(outdoor_c=13.0, supply_c=supply,
                                            supply_setpoint_c=self.supply_setpoint_c,
                                            window_open={r: w.is_open for r, w in sim._windows.items()},
                                            input_uncertainty_k=1.5 if external or supply is None or sim._seconds < self.supply_uncertain_until else 0.3)
        return inputs, disturbances

    def observe(self, sim):
        inputs, disturbances = self.inputs(sim)
        if self.last_sample >= 0 and disturbances.supply_c != self.last_supply:
            self.supply_revision += 1
            self.supply_uncertain_until = sim._seconds + 1800
            self.supply_reason = "measured_supply_change"
        self.last_supply = disturbances.supply_c
        values = {r: p.air for r, p in sim._plant.items() if sim._rooms[r].temperature_sensor is not None
                  and not (sim._local_control and r in sim._local_control.room_offline)}
        if self.learning:
            offsets = self.learning.settings["sensor_offsets_k"]
            values = {r: v + offsets.get(r, 0) for r, v in values.items()}
        readings = values
        if self.last_sample == sim._seconds:
            values = {}
        unknown = any(getattr(w, "has_unknown_contact", False) for w in sim._windows.values())
        observation = ModelObservation(sim._now, air_c=values, has_unknown_disturbance=unknown,
                                       quality_issues=("unknown_window_contact",) if unknown else ())
        previous = self.observer.estimate
        estimate = self.observer.update(observation, inputs, disturbances)
        self.ventilation.update(sim, self, previous, estimate, inputs, disturbances)
        if self.learning:
            self.learning.record(sim, self, replace(observation, air_c=readings), inputs, disturbances)
        self.window_modes = {r: w.mode(sim._seconds) for r, w in sim._windows.items()}
        self.last_sample = sim._seconds
        self.last_actuation = self.actuator_state(sim)

    def set_supply(self, sim, value):
        if value is not None and (type(value) not in (int, float) or not 1 <= value <= 90):
            raise ValueError("Invalid manual supply setpoint")
        if value != self.supply_setpoint_c:
            self.trial.stop(sim, "supply_setpoint_changed")
            self.supply_setpoint_c = value
            self.supply_revision += 1
            self.supply_uncertain_until = sim._seconds + 1800
            self.supply_reason = "manual_supply_setpoint_changed"
            self.observe(sim)

    def advance(self, sim):
        if (sim._seconds - self.last_sample >= 60 or self.actuator_state(sim) != self.last_actuation
                or (self.learning and (self.learning.confirm_next_second or (sim._now.minute == 0 and sim._now.second == 0)))
                or any(w.mode(sim._seconds) != self.window_modes.get(r) for r, w in sim._windows.items())):
            self.observe(sim)

    def reconfigure(self, sim, *, site=None, reason="thermal_topology_changed"):
        if site is None:
            site = dict(self.site)
            if "rooms" in site:
                site["rooms"] = {r: v for r, v in site["rooms"].items() if r in sim._rooms}
            if "links" in site:
                site["links"] = [edge for edge in site["links"] if edge["room_a"] in sim._rooms and edge["room_b"] in sim._rooms]
        model = build_site_model(sim.configuration(), site)
        supply = (self.supply_setpoint_c, self.supply_revision, self.supply_uncertain_until,
                  self.supply_reason, self.last_supply)
        self.trial.stop(sim, "model_changed")
        previous = self.trial
        learning = self.learning
        revision = self.revision
        self.__init__(sim, site, validated_model=model, previous_supply=supply)
        self.revision = revision + 1
        self.trial.counts = previous.counts
        self.trial.journal = previous.journal
        if learning:
            settings = {key: {k: v for k, v in items.items() if key == "fixed_factors" or k in model.room_ids}
                        for key, items in learning.settings.items()}
            learning.change_generation(sim, model, settings=settings, reason=reason)
            self.learning = learning
            self.observer = ThermalObserver(model, source="virtual_plant", origin="synthetic")
            self.last_sample = -60
            self.observe(sim)

    def enable_learning(self, sim, installation):
        from .learning_lab import LearningLab, configured_actuators

        if self.learning:
            raise ValueError("Thermal learning is already enabled")
        self.learning = LearningLab(self.model, sim._configuration.timezone, installation, actuator_profile=configured_actuators(sim))
        self.observe(sim)

    def calibrated(self, rows):
        if not self.learning:
            return rows
        from .learning_lab import apply_bands
        registry = self.learning.registry
        return apply_bands(rows, registry.band_widths, registry.band_multiplier, registry.active_id,
                           allow_empirical=self.observer.estimate.quality == "estimated" and not registry.fallback_required,
                           suspended=registry.fallback_required)


    def forecast(self, sim):
        from .model_projection import project_heat
        _, disturbances = self.inputs(sim)
        initial, plan, steps = project_heat(sim)
        plan["supply_revision"] = self.supply_revision
        return self.calibrated(self.observer.predict(sim._now, controls=initial, disturbances=disturbances, plan=plan, plan_steps=steps))

    def snapshot(self):
        return {"started": True, "scope": "simulated", "revision": self.revision,
                "learning": self.learning.registry.snapshot() if self.learning else None,
                "model_version": self.model.version, "topology_revision": self.model.topology_revision, "estimate": self.observer.estimate.as_dict(),
                "last_sample_s": self.last_sample, "supply_revision": self.supply_revision,
                "supply_setpoint_c": self.supply_setpoint_c, "measured_supply_c": self.last_supply,
                "supply_reason": self.supply_reason, "supply_uncertain_until": self.supply_uncertain_until,
                "ventilation_reference": self.ventilation.summary(), "trial": self.trial.export()}

    def export(self):
        return {"revision": self.revision, "learning": self.learning.export() if self.learning else None, "site": self.site, "observer": self.observer.export(), "trial": self.trial.export(),
                "ventilation": self.ventilation.export(), "window_modes": self.window_modes,
                "last_sample": self.last_sample, "last_actuation": self.last_actuation, "last_supply": self.last_supply,
                "supply_revision": self.supply_revision, "supply_uncertain_until": self.supply_uncertain_until,
                "supply_setpoint_c": self.supply_setpoint_c, "supply_reason": self.supply_reason}

    @classmethod
    def restore(cls, sim, data, *, restart):
        self = cls.__new__(cls)
        self.site = dict(data.get("site", {}))
        self.model = build_site_model(sim.configuration(), self.site)
        self.learning = None
        if data.get("learning"):
            from .learning_lab import LearningLab, model_for
            self.learning = LearningLab.restore(self.model, sim, data["learning"], restart)
            self.model = model_for(self.model, self.learning.registry.factors)
        self.observer = ThermalObserver.restore(self.model, data["observer"])
        self.trial = LearningTrial.restore(data["trial"], sim, self.model)
        self.ventilation = VentilationReference.restore(data["ventilation"])
        self.window_modes = dict(data["window_modes"])
        for key in ("revision", "last_sample", "last_actuation", "last_supply", "supply_revision", "supply_setpoint_c", "supply_reason", "supply_uncertain_until"):
            setattr(self, key, data[key])
        if restart:
            sim._model_lab = self
            self.trial.stop(sim, "home_assistant_restart")
            self.observe(sim)
        return self
