"""Commissioned local controller for the virtual heating system."""

from __future__ import annotations

from dataclasses import asdict, replace
from math import isfinite

from .actuation import ActuationProfile, Sequencer, ValveProfile
from .actuation_profiles import FlowMeasurement
from .fallback import RoomFallback, ThermalSample, fallback_capabilities
from .safety_module import ADDITIONAL_SIGNALS, CHANNELS, SAFETY_PROFILE, assess_safety, validate_safety_profile

# These limits describe only the simulated plant and are never applied to a house.
ENVIRONMENT = {
    "supply_limit_c": 42.0,
    "surface_limit_c": 29.0,
    "critical_age_s": 120,
    "grace_s": 1200,
    "recovery_s": 7200,
    "setback_k": 2.0,
    "frost_min_c": 6.0,
}
# Instrument readings use the synthetic clock even when the real HA clock is paused.
PRIMARY_SIGNALS = {
    "supply_c": 33.0,
    "surface_c": 23.0,
    "interlock": False,
    "supply_online": True,
    "surface_online": True,
    "frost": False,
}
SIGNALS = PRIMARY_SIGNALS | ADDITIONAL_SIGNALS

EDITABLE_PUMP_FIELDS = frozenset({
    "mode", "period_s", "duty", "pump_start_strategy", "start_fraction", "minimum_on_s", "minimum_off_s",
    "max_no_flow_s", "minimum_flow", "bypass_flow", "execution_lease_s", "acceptance_window_s",
    "fallback_max_pulse_s", "external_period_s", "latency_s", "watchdog_timeout_s",
    "no_flow_operation_allowed", "shutdown_behavior", "flow_measurement_source",
    "flow_measurement_max_age_s", "flow_measurement_minimum", "flow_measurement_maximum",
    "flow_measurement_uncertainty",
})
EDITABLE_VALVE_FIELDS = frozenset({
    "polarity", "open_delay_s", "close_delay_s", "open_time_constant_s", "close_time_constant_s",
    "minimum_dwell_s", "useful_opening", "weight", "uncertainty_factor",
    "mechanical_feedback",
})

FLOW_SIGNAL = "flow_measurement"


def number(value, lower, upper, *, integer=False):
    if (
        type(value) not in (int, float)
        or (integer and type(value) is not int)
        or not isfinite(value)
        or not lower <= value <= upper
    ):
        raise ValueError("Invalid virtual instrument value or setting")
    return value


class LocalControl:
    def __init__(self, now, installation, rooms, valves, preset, legacy_windows, legacy_openings):
        if preset not in ("reference", "flow_required"):
            raise ValueError("Unknown virtual plant")
        self.installation = installation
        self.preset = preset
        self.revision = 1
        self.changed_at = now
        self.settings = ENVIRONMENT.copy()
        self.signals = SIGNALS.copy()
        self.seen = dict.fromkeys(CHANNELS) | {"supply": now, "surface": now}
        self.safety_readings = dict.fromkeys(CHANNELS) | {
            "supply": self.signals["supply_c"], "surface": self.signals["surface_c"],
        }
        self.safety_profile = SAFETY_PROFILE.copy()
        self.safety_evidence_at = dict.fromkeys(SAFETY_PROFILE, now)
        self.room_offline = {}
        self.causes = set()
        self.watchdog_test = None
        self.decisions = {}
        self.fallback = {
            room: RoomFallback.from_legacy_window(legacy_windows[room], now=now) for room in rooms
        }
        self.valve_profiles = {group: ValveProfile(flow_qualified=True) for group in valves}
        pump = ActuationProfile(
            no_flow_operation_allowed=preset == "reference",
            internal_endpoints_qualified=True,
            rest_pwm_excluded=True,
            external_off_qualified=True,
            safety_qualified=True,
            watchdog_qualified=True,
            watchdog_timeout_s=30,
            commissioned=True,
            external_period_s=1800,
            fallback_max_pulse_s=720,
        )
        self.requested_pump = pump
        self.sequence = Sequencer(
            pump,
            self.valve_profiles,
            instance_id=installation,
            config_version=str(self.revision),
            now=now,
        )
        self.sequence.seed_openings(legacy_openings, now)
        qualification = self.sequence.qualify(now)
        if not qualification["all_passed"]:
            raise ValueError("Virtual commissioning failed: " + str(qualification["checks"]))
        self.safety(now)

    def reconfigure_topology(self, now, rooms, groups):
        old = self.valve_profiles
        if any(self.sequence.valves[g].opening > 0.001 for g in old.keys() - groups.keys()):
            raise ValueError("A removed valve must first finish closing")
        self.valve_profiles = {
            group: old.get(group, ValveProfile(flow_qualified=True)) for group in groups
        }
        self.fallback = {room: self.fallback.get(room, RoomFallback()) for room in rooms}
        self.room_offline = {
            r: since for r, since in self.room_offline.items() if r in self.fallback
        }
        self.changed_at = now
        self.revision += 1
        status = self.sequence.configure(
            now,
            self.requested_pump,
            groups=self.valve_profiles,
            config_version=str(self.revision),
        )
        if old.keys() != groups.keys() and status != "applied":
            raise ValueError(
                "The virtual pump must reach confirmed standstill for a topology change"
            )

    @staticmethod
    def validate_environment(env):
        if env.keys() != ENVIRONMENT.keys():
            raise ValueError("Unknown virtual environment setting")
        for key in ("grace_s", "recovery_s", "critical_age_s"):
            number(env[key], 1, 604800, integer=True)
        for key in ("surface_limit_c", "supply_limit_c"):
            number(env[key], 1, 100)
        number(env["setback_k"], 0, 20)
        number(env["frost_min_c"], 0, 20)

    @staticmethod
    def validate_signals(changes):
        if not isinstance(changes, dict) or not changes or changes.keys() - (SIGNALS.keys() | {FLOW_SIGNAL}):
            raise ValueError("Unknown synthetic instrument")
        for key, val in changes.items():
            if key == FLOW_SIGNAL:
                if val is not None and (not isinstance(val, dict) or val.keys() != {"source", "value", "observed_at"}):
                    raise ValueError("Invalid virtual flow sample")
            elif key.endswith("_c"):
                number(val, -50, 150)
            elif type(val) is not bool:
                raise ValueError("Simulated signal must be boolean")

    def patch_settings(self, now, patch):
        if (
            not isinstance(patch, dict)
            or not patch
            or set(patch) - {"pump", "valves", "environment", "safety"}
        ):
            raise ValueError("Unknown controller settings")
        environment = patch.get("environment", {})
        proof = patch.get("safety", {})
        if not isinstance(environment, dict) or not isinstance(proof, dict):
            raise ValueError("Settings patches must be objects")
        env = self.settings | environment
        self.validate_environment(env)
        safety_profile = self.safety_profile | proof
        validate_safety_profile(safety_profile)
        pumps = patch.get("pump", {})
        # Qualification flags are produced during commissioning of the synthetic endpoints.
        if not isinstance(pumps, dict) or set(pumps) - EDITABLE_PUMP_FIELDS:
            raise ValueError("Unsupported pump parameter")
        valves = self.valve_profiles.copy()
        for group, values in patch.get("valves", {}).items():
            if (
                group not in valves
                or not isinstance(values, dict)
                or set(values) - EDITABLE_VALVE_FIELDS
            ):
                raise ValueError("Unknown valve setting")
            valves[group] = replace(valves[group], **values)
        requested = replace(self.requested_pump, **pumps)
        revision = self.revision + 1
        result = self.sequence.configure(
            now,
            requested,
            groups=valves,
            config_version=str(revision),
        )
        if result not in ("applied", "pending"):
            raise ValueError(result)
        self.changed_at, self.revision = now, revision
        self.settings, self.requested_pump, self.valve_profiles = env, requested, valves
        self.safety_profile = safety_profile
        self.safety_evidence_at.update(dict.fromkeys(proof, now))
        self.safety(now)

    def instrument(self, now, changes):
        self.validate_signals(changes)
        if FLOW_SIGNAL in changes:
            sample = changes[FLOW_SIGNAL]
            self.sequence.report_flow_measurement(now, None if sample is None else FlowMeasurement(**sample))
        self.signals.update({key: value for key, value in changes.items() if key != FLOW_SIGNAL})
        self.safety(now)

    def room_sensor(self, now, room, online):
        if room not in self.fallback or type(online) is not bool:
            raise ValueError("Unknown virtual room sensor")
        if online:
            self.room_offline.pop(room, None)
        else:
            self.room_offline.setdefault(room, now)

    def instrument_is_emergency(self, now, changes):
        """Check prospective urgent causes without changing readings or observations."""
        self.validate_signals(changes)
        if FLOW_SIGNAL in changes:
            sample = changes[FLOW_SIGNAL]
            if self.sequence.loses_measured_flow(now, None if sample is None else FlowMeasurement(**sample)):
                return True
        return bool(self._assess_safety(now, self.signals | changes).causes - self.causes)

    def _assess_safety(self, now, signals, *, refresh=True):
        profile = self.safety_profile
        if not self.requested_pump.watchdog_qualified or self.requested_pump.watchdog_timeout_s is None:
            profile = profile | {"ha_outage_strategy_proven": False}
        return assess_safety(now, profile, self.settings, signals, self.seen, self.safety_readings,
                             self.safety_evidence_at, refresh=refresh)

    def safety(self, now, *, refresh=True):
        assessment = self._assess_safety(now, self.signals, refresh=refresh)
        causes = assessment.causes
        for cause in sorted(causes - self.causes):
            self.sequence.set_fault(now, cause)
        for cause in sorted(self.causes - causes):
            self.sequence.set_fault(now, cause, active=False)
        self.causes = causes
        self.seen = assessment.seen
        self.safety_readings = assessment.readings
        self.critical_channels = assessment.channels

    def evaluate(self, now, sim, *, dispatch=True):
        if dispatch:
            self.safety(now)
        active = {room for room, fb in self.fallback.items() if fb.window.reference_active}
        active = {r for origin in active for r in sim.window_component(origin)}
        self.decisions = {}
        lab = sim._model_lab
        model_available = lab and not (lab.learning and lab.learning.registry.fallback_required)
        for room, fb in self.fallback.items():
            node, shadow = sim._plant[room], sim._reference[room]
            reference = lab.ventilation.for_room(room) if model_available else None
            reference_air = reference.air_c[room] if reference else shadow.air
            reference_floor = reference.floor_c.get(room) if reference else shadow.floor
            settings = sim._rooms[room]
            measured = room not in self.room_offline and settings.temperature_sensor is not None
            target = sim._anchored_target(room, sim._now)
            self.decisions[room] = fb.evaluate(
                now,
                target,
                ThermalSample(node.air if measured else None, node.floor),
                shadow=ThermalSample(reference_air, reference_floor),
                reference_required=room in active,
                coasting=sim._coasting(
                    target, reference_air if room in active else node.air, sim._now, room
                ),
                minimum_c=settings.temperature_min_c,
                maximum_c=settings.temperature_max_c,
                setback_k=self.settings["setback_k"],
                freeze_reference=not self.sequence.is_controlled,
                nominal_tolerance_k=sim._configuration.nominal_tolerance_k,
                max_pulse_s=self.sequence.profile.fallback_max_pulse_s
                or self.sequence.profile.period_s,
            )
        permitted = sim._permitted_groups({r: d.permitted for r, d in self.decisions.items()})
        demand = {
            g: permitted[g]
            and any(
                self.decisions[r].demand
                or (self.signals["frost"] and sim._plant[r].air < self.settings["frost_min_c"])
                for r in rooms
            )
            for g, rooms in sim._group_demand_rooms.items()
        }
        if dispatch:
            self.sequence.step(now, permitted, demand, frost=self.signals["frost"])
        return permitted

    def probe_watchdog(self, now):
        """Remove the controller in an isolated copy of the running virtual plant."""
        if not self.sequence.pump_on:
            raise ValueError("The virtual pump must be running to test the cut-out")
        probe = Sequencer.restore(self.sequence.serialize(), now=now, restart=False)
        timeout = probe.profile.watchdog_timeout_s
        if not timeout:
            raise ValueError("No watchdog timeout is configured")
        triggered = probe.simulate_controller_outage(now + timeout)
        self.watchdog_test = {
            "scope": "virtual",
            "at": now,
            "deadline": now + timeout,
            "cut_out": triggered,
            "off_confirmed": probe.confirmed_off,
            "passed": triggered and probe.confirmed_off,
        }

    def snapshot(self):
        sequence = self.sequence.snapshot()
        return dict(
            sequence,
            started=True,
            virtual_only=True,
            instance_id=self.installation,
            revision=self.revision,
            changed_at=self.changed_at,
            watchdog_test=self.watchdog_test,
            environment=dict(self.settings),
            instruments=dict(self.signals),
            safety=dict(self.safety_profile),
            safety_evidence={key: {"at": at, "source": "virtual_profile"}
                             for key, at in self.safety_evidence_at.items()},
            critical_channels={key: dict(status) for key, status in self.critical_channels.items()},
            safety_ready=not self.causes and sequence["state"] != "FAULT",
            preset=self.preset,
            capabilities=fallback_capabilities(
                weather=False,
                presence=False,
                air_quality=False,
                pump_power=False,
                energy_anchor=False,
                room_volumes=False,
                pipe_length=False,
            ),
            cause_ids=sorted(self.causes),
            requested_pump=asdict(self.requested_pump),
            room_status={
                r: {
                    "regime": d.regime,
                    "reason": d.reason_code,
                    "demand": d.demand,
                    "permitted": d.permitted,
                    "estimated_peak_c": d.estimated_peak_c,
                    "comfort_gap": d.comfort_gap,
                    "max_pulse_s": d.max_pulse_s,
                    "reference_source": d.reference_source,
                    "changed_at": d.changed_at,
                    "ventilation_history": self.fallback[r].regime_report(self.sequence.now),
                }
                for r, d in self.decisions.items()
            },
            valve_profiles={g: asdict(v) for g, v in self.valve_profiles.items()},
        )

    def export(self):
        return dict(
            installation=self.installation,
            preset=self.preset,
            revision=self.revision,
            changed_at=self.changed_at,
            watchdog_test=self.watchdog_test,
            requested_pump=asdict(self.requested_pump),
            settings=dict(self.settings),
            signals=dict(self.signals),
            seen=dict(self.seen),
            safety=dict(self.safety_profile),
            safety_evidence_at=dict(self.safety_evidence_at),
            safety_readings=dict(self.safety_readings),
            room_offline=dict(self.room_offline),
            causes=sorted(self.causes),
            sequence=self.sequence.serialize(),
            valve_profiles={g: asdict(v) for g, v in self.valve_profiles.items()},
            fallback={r: f.snapshot() for r, f in self.fallback.items()},
        )

    @classmethod
    def restore(cls, data, now, *, restart, rooms, groups):
        result = cls.__new__(cls)
        for name in ("installation", "preset", "revision", "changed_at"):
            setattr(result, name, data[name])
        for name in ("settings", "signals", "seen", "room_offline"):
            setattr(result, name, dict(data[name]))
        if "safety" not in data:
            if result.signals.keys() != PRIMARY_SIGNALS.keys() or result.seen.keys() != {"supply", "surface"}:
                raise ValueError("Inconsistent legacy safety readings")
            result.signals.update(ADDITIONAL_SIGNALS)
            result.seen.update({"backup_supply": None, "backup_surface": None})
            result.safety_profile = SAFETY_PROFILE.copy()
            result.safety_evidence_at = dict.fromkeys(SAFETY_PROFILE, now)
            result.safety_readings = {
                key: None if at is None else result.signals[f"{key}_c"] for key, at in result.seen.items()
            }
        else:
            result.safety_profile = dict(data["safety"])
            result.safety_evidence_at = dict(data["safety_evidence_at"])
            result.safety_readings = dict(data["safety_readings"])
        if (
            result.settings.keys() != ENVIRONMENT.keys()
            or result.signals.keys() != SIGNALS.keys()
            or data["fallback"].keys() != rooms
            or data["valve_profiles"].keys() != groups
            or result.room_offline.keys() - rooms
        ):
            raise ValueError("Inconsistent local control checkpoint")
        result.validate_environment(result.settings)
        result.validate_signals(result.signals)
        validate_safety_profile(result.safety_profile)
        if (
            result.seen.keys() != set(CHANNELS)
            or result.safety_readings.keys() != set(CHANNELS)
            or result.safety_evidence_at.keys() != SAFETY_PROFILE.keys()
            or not isinstance(result.installation, str)
            or not result.installation
            or result.preset not in ("reference", "flow_required")
            or type(result.revision) is not int
            or result.revision < 1
        ):
            raise ValueError("Invalid virtual installation checkpoint")
        observations = [at for at in result.seen.values() if at is not None]
        for timestamp in (*observations, *result.safety_evidence_at.values(), *result.room_offline.values(), result.changed_at):
            number(timestamp, 0, now, integer=True)
        for channel, temperature in result.safety_readings.items():
            if (temperature is None) != (result.seen[channel] is None):
                raise ValueError("Invalid virtual safety-channel observation")
            if temperature is not None:
                number(temperature, -50, 150)
        result.watchdog_test = data.get("watchdog_test")
        result.causes = set(data["causes"])
        result.requested_pump = ActuationProfile(**data["requested_pump"])
        result.sequence = Sequencer.restore(data["sequence"], now=now, restart=restart)
        if result.sequence.instance_id != result.installation:
            raise ValueError("Stored actuator belongs to another installation")
        result.valve_profiles = {k: ValveProfile(**v) for k, v in data["valve_profiles"].items()}
        result.fallback = {r: RoomFallback.restore(v, now=now) for r, v in data["fallback"].items()}
        result.decisions = {}
        result.safety(now, refresh=False)
        return result
