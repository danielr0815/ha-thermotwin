"""Deterministic, configurable synthetic heating with a caller-driven clock."""

from __future__ import annotations

from dataclasses import asdict, dataclass, fields, replace
from datetime import datetime, timedelta, timezone
from math import isfinite

from .configuration import Configuration, DEMO_PROFILE, demo_configuration, utc_time, zone
from .targets import Target, TargetResolver, prepare_overrides

_DEMO_PUMP = DEMO_PROFILE.pumps[0]
_DEMO_VALVE = DEMO_PROFILE.valve_groups[0]
_DEMO_ROOMS = {room.id: room for room in DEMO_PROFILE.rooms}
_PERIOD_SECONDS = int(_DEMO_PUMP.period_seconds.value)
_PULSE_SECONDS = int(_DEMO_PUMP.pulse_seconds.value)
_VALVE_TRAVEL_SECONDS = int(_DEMO_VALVE.travel_seconds.value)
_USABLE_OPENING = float(_DEMO_VALVE.useful_opening.value)
_OPEN_ROOM_COUPLING = float(DEMO_PROFILE.links[0].coupling.value)
_MIN_USEFUL_SECONDS = 60
_OPEN_DEBOUNCE_SECONDS = 10
_CLOSE_DEBOUNCE_SECONDS = 30
_SHORT_WINDOW_SECONDS = 1200
_RECOVERY_SECONDS = 7200
_FLOOR_TO_AIR_PER_HOUR = 0.31
_UTC = timezone.utc


@dataclass
class _ThermalState:
    air: float = 19.5
    floor: float = 20.3

    @classmethod
    def initial(cls, room_id: str) -> _ThermalState:
        room = _DEMO_ROOMS.get(room_id)
        return cls(float(room.initial_air.value), float(room.initial_floor.value)) if room is not None else cls()


@dataclass
class _Window:
    is_open: bool = False
    changed_at: int = 0
    opened_at: int = -1
    confirmed: bool = False
    long: bool = False
    recovery_until: int = 0

    def set(self, is_open: bool, now: int) -> None:
        if is_open == self.is_open:
            return
        self.is_open = is_open
        self.changed_at = now
        if is_open and not self.confirmed:
            self.opened_at = now

    def advance(self, now: int) -> None:
        if self.opened_at < 0:
            return
        held_seconds = now - self.changed_at
        if self.is_open:
            self.confirmed = self.confirmed or held_seconds >= _OPEN_DEBOUNCE_SECONDS
            if self.confirmed and now - self.opened_at > _SHORT_WINDOW_SECONDS:
                self.long = True
        elif held_seconds >= _CLOSE_DEBOUNCE_SECONDS:
            if self.confirmed:
                self.recovery_until = now + _RECOVERY_SECONDS
            self.opened_at = -1
            self.confirmed = self.long = False

    def mode(self, now: int) -> str:
        if self.long:
            return "long"
        if self.confirmed:
            return "short"
        if self.opened_at >= 0:
            return "opening"
        return "recovery" if now < self.recovery_until else "closed"


@dataclass
class _Valve:
    travel: int = 0
    command: bool = False

    @property
    def opening(self) -> float:
        return self.travel / _VALVE_TRAVEL_SECONDS

    @property
    def capacity(self) -> float:
        return max(0.0, (self.opening - _USABLE_OPENING) / (1 - _USABLE_OPENING))

    def advance(self) -> None:
        self.travel = min(self.travel + 1, _VALVE_TRAVEL_SECONDS) if self.command else max(self.travel - 1, 0)


@dataclass
class _Pulse:
    pulse_id: int = 0
    pulse_started_at: int = -1
    pulse_finished_at: int = -1
    pulse_requested_seconds: int = 0
    pulse_elapsed_seconds: int = 0
    pulse_end_reason: str = ""


class _Actuators:
    def __init__(self, groups: tuple[str, ...], pulse: _Pulse | None = None) -> None:
        self.valves = {group: _Valve() for group in groups}
        self.pulse = pulse or _Pulse()
        self.interlocked_groups: set[str] = set()

    @property
    def active(self) -> bool:
        return any(valve.command for valve in self.valves.values())

    @property
    def pump_on(self) -> bool:
        return self.active and not self.interlocked_groups

    def update_hold(self, allowed: dict[str, bool]) -> None:
        self.interlocked_groups = {
            group for group, valve in self.valves.items()
            if valve.travel > 0 and (group in self.interlocked_groups or not allowed[group])
        }

    def control(self, now: int, want: dict[str, bool], allowed: dict[str, bool]) -> None:
        pulse = self.pulse
        self.update_hold(allowed)
        if self.active:
            if pulse.pulse_elapsed_seconds >= pulse.pulse_requested_seconds:
                self.stop(now, "completed")
            else:
                for group, valve in self.valves.items():
                    valve.command = valve.command and allowed[group]
                if not self.active:
                    self.stop(now, "target_limit")
            return

        period, elapsed = divmod(now, _PERIOD_SECONDS)
        if pulse.pulse_started_at >= 0 and pulse.pulse_started_at // _PERIOD_SECONDS == period:
            return
        useful_travel = int(_VALVE_TRAVEL_SECONDS * _USABLE_OPENING)
        requested = min(_PULSE_SECONDS, _PERIOD_SECONDS - elapsed)
        if any(
            demand and group not in self.interlocked_groups
            and requested >= max(0, useful_travel - self.valves[group].travel) + _MIN_USEFUL_SECONDS + 1
            for group, demand in want.items()
        ):
            for group, valve in self.valves.items():
                valve.command = want[group] and group not in self.interlocked_groups
            self.pulse = _Pulse(pulse.pulse_id + 1, now, -1, requested)

    def stop(self, now: int, reason: str) -> None:
        for valve in self.valves.values():
            valve.command = False
        self.pulse.pulse_finished_at = now
        self.pulse.pulse_end_reason = reason

    def flows(self, circuit_groups: dict[str, str]) -> dict[str, float]:
        if not self.pump_on:
            return dict.fromkeys(circuit_groups, 0.0)
        capacities = {group: valve.capacity for group, valve in self.valves.items()}
        flows = {circuit: capacities[group] for circuit, group in circuit_groups.items()}
        total = max(1.0, sum(flows.values()))
        return {key: value / total for key, value in flows.items()}

    def advance(self) -> None:
        if self.active:
            self.pulse.pulse_elapsed_seconds += 1
        for valve in self.valves.values():
            valve.advance()


@dataclass(frozen=True)
class _Anchor:
    applied_at: datetime
    nominal: float
    nominal_since: datetime | None
    deadline: datetime | None
    minimum: float
    minimum_since: datetime | None
    minimum_required_at: datetime | None


class Simulation:
    """Synthetic room and circuit states identified by the active configuration."""

    def __init__(self, time_zone: str = "Europe/Berlin") -> None:
        self._seconds = 0
        self._anchors: dict[str, _Anchor] = {}
        self._comfort_reached: dict[str, datetime] = {}
        self._initialize_clock(time_zone)
        self._install(demo_configuration(time_zone))
        self._control()

    def _initialize_clock(self, time_zone: str) -> None:
        self._epoch = datetime(2026, 1, 5, 7, tzinfo=zone(time_zone)).astimezone(_UTC)
        self._now = self._epoch

    def _install(self, configuration: Configuration, resolver: TargetResolver | None = None) -> None:
        self._audit = getattr(self, "_audit", ())
        self._planning = getattr(self, "_planning", None)
        self._predictive_lease = getattr(self, "_predictive_lease", None)
        self._model_lab = getattr(self, "_model_lab", None)
        self._configuration = configuration
        self._resolver = resolver or TargetResolver(configuration)
        self._rooms = {room.id: room for room in configuration.rooms}
        self._circuits = {circuit.id: circuit for circuit in configuration.circuits}
        self._circuit_groups = {circuit.id: circuit.valve_group for circuit in configuration.circuits}
        self._room_circuits = {room_id: [] for room_id in self._rooms}
        self._room_groups = {room_id: set() for room_id in self._rooms}
        self._group_rooms: dict[str, set[str]] = {}
        self._group_demand_rooms: dict[str, set[str]] = {}
        self._circuit_zones = {}
        zones: dict[str, set[str]] = {}
        for room in configuration.rooms:
            zones.setdefault(room.effective_zone, set()).add(room.id)
        for circuit in configuration.circuits:
            zone_id = circuit.zone_id or self._rooms[circuit.room_id].effective_zone
            self._circuit_zones[circuit.id] = zone_id
            zone_rooms = zones.get(zone_id, set())
            physical_rooms = {circuit.room_id, *circuit.path_room_ids}
            for room_id in physical_rooms:
                self._room_circuits[room_id].append((circuit.id, len(physical_rooms)))
            for room_id in physical_rooms | zone_rooms:
                self._room_groups[room_id].add(circuit.valve_group)
            self._group_rooms.setdefault(circuit.valve_group, set()).update(physical_rooms | zone_rooms)
            self._group_demand_rooms.setdefault(circuit.valve_group, set()).update(zone_rooms)
        old_plant = getattr(self, "_plant", {})
        old_reference = getattr(self, "_reference", {})
        old_windows = getattr(self, "_windows", {})
        controller = getattr(self, "_local_control", None)
        self._local_control = controller
        old_actuators = getattr(self, "_actuators", None)
        self._plant = {
            room_id: old_plant[room_id] if room_id in old_plant else _ThermalState.initial(room_id)
            for room_id in self._rooms
        }
        self._reference = {
            room_id: old_reference[room_id] if room_id in old_reference else replace(node)
            for room_id, node in self._plant.items()
        }
        if controller:
            controller.reconfigure_topology(self._seconds, self._rooms, self._group_rooms)
            self._windows = {room: fallback.window for room, fallback in controller.fallback.items()}
            self._actuators = controller.sequence
            return
        old_actuators = old_actuators or _Actuators(())
        was_running = old_actuators.active
        self._windows = {room_id: old_windows.get(room_id, _Window()) for room_id in self._rooms}
        self._actuators = _Actuators(tuple(self._group_rooms), old_actuators.pulse)
        for group in self._actuators.valves.keys() & old_actuators.valves.keys():
            self._actuators.valves[group] = old_actuators.valves[group]
        self._actuators.interlocked_groups = old_actuators.interlocked_groups & self._actuators.valves.keys()
        if was_running and not self._actuators.active:
            self._actuators.stop(self._seconds, "target_limit")

    def configuration(self) -> dict:
        return self._configuration.to_dict()

    def reset(self, *, program_assignments: dict[str, str] | None = None) -> Simulation:
        """Return a fresh thermal run with the validated configuration and override history."""
        if self._local_control or self._model_lab or self._planning:
            # A user resetting the virtual run cannot erase commissioning or a latched fault.
            return self.from_state(self.export_state(),restart=True)
        assignments = program_assignments or {}
        if assignments.keys() - self._rooms.keys():
            raise ValueError("reset assignment refers to an unknown room")
        configuration = replace(self._configuration, rooms=tuple(
            replace(room, program_id=assignments[room.id]) if room.id in assignments else room
            for room in self._rooms.values()
        ))
        configuration.validate()
        if configuration != self._configuration:
            configuration = prepare_overrides(configuration, self._configuration, now=self._now)
        simulation = self.__class__.__new__(self.__class__)
        simulation._seconds = 0
        simulation._anchors = {}
        simulation._comfort_reached = {}
        simulation._initialize_clock(configuration.timezone)
        simulation._install(configuration)
        simulation._audit = self._audit
        simulation._control()
        return simulation

    def configure(self, config: dict) -> None:
        """Validate a complete candidate before changing configuration or runtime state."""
        configuration = prepare_overrides(Configuration.from_dict(config), self._configuration, now=self._now)
        if self._configuration == configuration:
            return
        previous = self.configuration()
        self._apply_configuration(configuration)
        updated = self.configuration()
        changed = [key for key, value in updated.items() if value != previous.get(key)]
        self.record_change("configuration", {key: previous.get(key) for key in changed},
                           {key: updated[key] for key in changed})

    def record_change(self, action, previous, current):
        if previous != current:
            self._audit = (*self._audit[-63:], {"at": self._now.isoformat(), "action": action,
                                                "previous": previous, "current": current})

    def _apply_configuration(self, configuration: Configuration) -> None:
        resolver = TargetResolver(configuration)
        old_targets = {room_id: self._anchored_target(room_id, self._now) for room_id in self._rooms}
        anchors = {}
        for room in configuration.rooms:
            candidate = resolver.resolve(room.id, self._now)
            if room.id not in old_targets:
                continue
            current = old_targets[room.id]
            nominal_since = current.nominal_since
            deadline = current.deadline
            if candidate.nominal != current.nominal:
                nominal_since = self._now
                deadline = self._now + timedelta(seconds=configuration.nominal_recovery_time_s) if candidate.nominal > current.nominal else None
            minimum_since = current.minimum_since
            minimum_required_at = current.minimum_required_at
            if candidate.minimum != current.minimum:
                minimum_since = minimum_required_at = self._now
            anchors[room.id] = _Anchor(
                self._now, candidate.nominal, nominal_since, deadline, candidate.minimum,
                minimum_since, minimum_required_at,
            )
        def room_model_keys(rooms):
            return {(r.id, r.temperature_sensor, r.effective_zone, r.temperature_min_c, r.temperature_max_c) for r in rooms}
        topology_changed = (room_model_keys(self._configuration.rooms) != room_model_keys(configuration.rooms)
                            or self._configuration.circuits != configuration.circuits)
        calendar_changed = self._configuration.timezone != configuration.timezone
        if self._model_lab and self._model_lab.trial.current:
            self._model_lab.trial.stop(self, "configuration_changed")
        self._install(configuration, resolver)
        if self._model_lab and (topology_changed or calendar_changed):
            self._model_lab.reconfigure(self, reason="thermal_topology_changed" if topology_changed else "calendar_changed")
        self._anchors = anchors
        self._comfort_reached = {
            room_id: when for room_id, when in self._comfort_reached.items()
            if room_id in anchors and anchors[room_id].nominal_since == when
        }
        self._control()

    def arm_planning_fallback(self):
        """Hand an unanswered initial CONTROL request back to M3 at its next safe boundary."""
        if not self._planning or not self._planning.settings["enabled"] or not self._local_control or self._predictive_lease:
            return
        seq = self._local_control.sequence
        if seq.operating_state == "CONTROL":
            status = seq.snapshot()
            due = status["plan"]["execution_until"] if status["plan"] else min(self._seconds + 300, status["period_end"])
            self._predictive_lease = (due, seq.generation)

    def step(self, seconds: int) -> None:
        """Advance whole elapsed seconds regardless of the controller's local time."""
        if type(seconds) is not int or seconds < 0:
            raise ValueError("seconds must be a nonnegative integer")
        try:
            end = self._now + timedelta(seconds=seconds)
        except OverflowError as error:
            raise ValueError("simulation time is outside the supported calendar") from error
        if end.year > 9998:
            raise ValueError("simulation time is outside the supported calendar")
        for _ in range(seconds):
            flows = self._room_flows(self._actuators.flows(self._circuit_groups))
            self._advance_thermal(self._plant, flows, ventilated=True)
            if self._has_episode():
                self._advance_thermal(self._reference, flows, ventilated=False)
            if not self._local_control:
                self._actuators.advance()
            self._seconds += 1
            self._now += timedelta(seconds=1)
            for window in self._windows.values():
                if self._local_control:
                    window.advance(self._seconds, recovery_s=self._local_control.settings["recovery_s"])
                else:
                    window.advance(self._seconds)
            if self._model_lab and self._model_lab.trial.current:
                self._model_lab.trial.check(self)
            self._control()
            if self._predictive_lease and self._seconds >= self._predictive_lease[0]:
                _, generation = self._predictive_lease
                self._predictive_lease = None
                seq = self._local_control.sequence
                if seq.operating_state == "CONTROL" and seq.generation == generation and not seq.fault_active:
                    seq.set_operating_state(self._seconds, "FALLBACK")
            if self._model_lab:
                self._model_lab.advance(self)
            if self._planning:
                self._planning.assistance.observe(self)

    def window_component(self, room):
        """Rooms with a known open air path, including the original open demo pair."""
        members = {room}
        links = [("main", "neighbor")] if {"main", "neighbor"} <= self._rooms.keys() else []
        if self._model_lab:
            links += [(link.room_a, link.room_b) for link in self._model_lab.model.links
                      if link.adjacency == "connected" and link.link_type == "open"]
        while True:
            expanded = members | {r for a, b in links if a in members or b in members for r in (a, b)}
            if expanded == members:
                return members
            members = expanded

    def _has_episode(self) -> bool:
        return any(window.opened_at >= 0 for window in self._windows.values())

    def _room_flows(self, circuit_flows: dict[str, float]) -> dict[str, float]:
        return {
            room_id: sum(circuit_flows[circuit] / room_count for circuit, room_count in circuits)
            for room_id, circuits in self._room_circuits.items()
        }

    def _advance_thermal(self, plant, flows, *, ventilated: bool) -> None:
        # The existing synthetic profile couples these two nodes. Every configured
        # room also has its own air/floor nodes and receives heat from its circuits.
        door = 0.0
        if "main" in plant and "neighbor" in plant:
            door = _OPEN_ROOM_COUPLING * (plant["neighbor"].air - plant["main"].air)
        for room_id, node in plant.items():
            exchange = _FLOOR_TO_AIR_PER_HOUR * (node.floor - node.air)
            opening = ventilated and self._windows[room_id].is_open
            loss = (0.022 + 0.30 * opening) * (node.air - 13.0)
            coupling = door if room_id == "main" else -door if room_id == "neighbor" else 0.0
            node.air += (exchange + coupling - loss) / 3600
            node.floor += (4.8 * flows[room_id] - 0.5 * exchange) / 3600

    def set_window(self, is_open: bool, *, room: str = "main") -> None:
        """Deliver a raw window edge for the selected room."""
        if type(is_open) is not bool or room not in self._windows:
            raise ValueError("invalid window state or unknown room")
        if self._local_control:
            self._set_contact(room,"default",is_open)
            return
        if is_open and not self._has_episode():
            self._reference = {key: replace(node) for key, node in self._plant.items()}
        window = self._windows[room]
        window.set(is_open, self._seconds)
        window.advance(self._seconds)
        self._control()
        if self._model_lab:
            self._model_lab.observe(self)

    def _set_contact(self, room, contact, state):
        if (
            room not in self._rooms
            or not isinstance(contact, str)
            or not contact.strip()
            or len(contact) > 128
        ):
            raise ValueError("Invalid virtual window contact")
        control = self._local_control
        affected = self.window_component(room)
        if state is not False and not any(self._windows[r].reference_active for r in affected):
            for r in affected:
                self._reference[r] = replace(self._plant[r])
        window = self._windows[room]
        window.set_contact(contact, state, self._seconds, grace_s=control.settings["grace_s"])
        window.advance(self._seconds, recovery_s=control.settings["recovery_s"])
        self._control()
        if self._model_lab:
            self._model_lab.trial.check(self)
            self._model_lab.observe(self)

    def is_emergency(self, action, payload):
        if not self._local_control or action != "instruments" or not isinstance(payload, dict):
            return False
        signals = payload.get("signals")
        if not isinstance(signals, dict):
            return False
        return self._local_control.instrument_is_emergency(self._seconds, signals)

    def confirmed_standstill(self):
        return self._local_control.sequence.confirmed_off

    def quiesce(self):
        seq = self._local_control.sequence
        if seq.operating_state != "OBSERVE":
            seq.request_standstill(self._seconds)
        for _ in range(min(seq.profile.latency_s + 1, 120)):
            if self.confirmed_standstill():
                break
            self.step(1)

    def control_action(self, action, payload, *, installation):
        """Apply one authenticated action to virtual devices in the selected installation."""
        if not isinstance(payload, dict):
            raise ValueError("Invalid controller request")
        self.controller_outcome = "accepted"
        now = self._seconds
        control = self._local_control
        if action == "commission":
            if control:
                raise ValueError("This simulator is already commissioned")
            if (
                payload.keys() - {"preset", "legacy_controller_active"}
                or payload.get("legacy_controller_active", False) is not False
            ):
                raise ValueError("Release the previous simulated controller before taking ownership")
            from .local_control import LocalControl

            control = LocalControl(
                now,
                installation,
                self._rooms,
                self._group_rooms,
                payload["preset"],
                {k: asdict(w) for k, w in self._windows.items()},
                {g: v.opening for g, v in self._actuators.valves.items()},
            )
            from .virtual_handover import prepare_handover

            evidence = prepare_handover(control, self._group_rooms)
            if self._actuators.active:
                self._actuators.stop(now, "commissioning")
            if self._actuators.active or self._actuators.pump_on:
                raise ValueError("Previous virtual controller still active")
            evidence["legacy_off"] = True
            control.sequence.adapter.log(now, "virtual_handover", **evidence)
            self.record_change("virtual_handover", None, evidence)
            self._local_control = control
            self._actuators = control.sequence
            self._windows = {r: f.window for r, f in control.fallback.items()}
        elif control is None or installation != control.installation:
            raise ValueError("Commission this virtual installation first")
        elif self._model_lab and self._model_lab.trial.current and action in {
            "mode", "plan", "manual", "configure", "clock_jump",
        }:
            if action == "mode" and payload.get("mode") == "OFF":
                self._model_lab.trial.stop(self, "operator_off")
            else:
                raise ValueError("Cancel the active virtual trial before changing the controller")
        elif action == "configure":
            requested = payload["settings"]
            def edited_values():
                data = {"pump": asdict(control.requested_pump), "environment": control.settings,
                        "safety": control.safety_profile, "valves": {g: asdict(p) for g, p in control.valve_profiles.items()}}
                def select(values, fields):
                    return {k: select(values[k], v) if isinstance(v, dict) else values[k] for k, v in fields.items()}
                return select(data, requested)
            # Validate on the fork before extracting any user-provided field names.
            try:
                previous = edited_values()
            except (TypeError, KeyError, AttributeError) as error:
                raise ValueError("Invalid controller settings") from error
            control.patch_settings(now, requested)
            self.record_change("controller_profile", previous, edited_values())
        elif action == "window":
            self._set_contact(payload["room"], payload["contact"], payload["open"])
            return
        elif action == "instruments":
            control.instrument(now, payload["signals"])
        elif action == "room_sensor":
            control.room_sensor(now, payload["room"], payload["online"])
        elif (action == "mode" and payload.get("mode") in {"CONTROL", "READY"} or action == "plan") and (
            self._model_lab and self._model_lab.learning and self._model_lab.learning.registry.fallback_required
        ):
            raise ValueError("Forecast model suspended after drift")
        elif action == "mode":
            kwargs = {"duration_s": payload["duration_s"]} if "duration_s" in payload else {}
            previous = control.sequence.operating_state
            result = control.sequence.set_operating_state(now, payload["mode"], **kwargs)
            self.record_change("operating_mode", previous, control.sequence.operating_state)
            self.controller_outcome = result
            if result == "accepted" and previous != control.sequence.operating_state:
                self._predictive_lease = None
                self.arm_planning_fallback()
        elif action == "manual":
            permitted = self._permitted_groups({r: d.permitted for r, d in control.decisions.items()})
            self.controller_outcome = control.sequence.request_manual(
                now, payload["groups"], payload["duty"], payload["duration_s"], permitted
            )
        elif action == "watchdog_test":
            control.probe_watchdog(now)
        elif action == "plan":
            permissions = self._permitted_groups({r: d.permitted for r, d in control.decisions.items()})
            if str(control.revision) != control.sequence.config_version:
                raise ValueError("A controller profile revision is pending")
            proposal = payload["plan"].copy()
            if "pump_id" in proposal and proposal.pop("pump_id") != "pump":
                raise ValueError("Unknown virtual pump")
            for key in ("issued_at", "valid_until", "starts_at", "prepare_at"):
                if isinstance(proposal.get(key), str):
                    seconds = (_stored_time(proposal[key]) - self._epoch).total_seconds()
                    if not seconds.is_integer():
                        raise ValueError("Use whole seconds in plan times")
                    proposal[key] = int(seconds)
            result = control.sequence.submit_plan(now, proposal, permissions)
            if result == "accepted":
                self._predictive_lease = None
            self.controller_outcome = result
        elif action == "reset_fault":
            if not control.sequence.reconcile(now):
                self.controller_outcome = "Safe restart conditions are not fulfilled"
        elif action == "transport":
            control.sequence.inject_transport(now, payload["endpoint"], **payload["options"])
        elif action == "qualify":
            control.sequence.qualify(now)
        elif action == "external_change":
            control.sequence.report_external_change(now, payload["endpoint"], payload["electrical_state"])
        elif action == "clock_jump":
            delta = payload["seconds"]
            if type(delta) is not int or abs(delta) > 86400:
                raise ValueError("Virtual wall-clock correction must be within one day")
            self._epoch += timedelta(seconds=delta)
            self._now += timedelta(seconds=delta)
            self._anchors = {room: a for room, a in self._anchors.items() if a.applied_at <= self._now}
            self._comfort_reached = {
                room: at for room, at in self._comfort_reached.items() if at <= self._now
            }
            control.sequence.clock_jump(now, delta)
        else:
            raise ValueError("Unknown virtual controller operation")
        lab = self._model_lab
        if lab and lab.learning and action in {"commission", "configure"}:
            from .learning_lab import configured_actuators
            if configured_actuators(self) != lab.learning.actuator_profile:
                lab.learning.change_generation(self, lab.learning.base, settings=lab.learning.settings,
                                               reason="actuator_profile_changed")
                lab.learning.synchronize(self, lab)
        self._control()
        if self._model_lab:
            self._model_lab.trial.check(self)
            if action == "clock_jump":
                self._model_lab.reconfigure(self, reason="simulation_clock_corrected")
            else:
                self._model_lab.observe(self)

    def model_action(self, action, payload, revision):
        lab = self._model_lab
        if type(revision) is not int or (action != "cancel" and revision != (lab.revision if lab else 0)):
            raise ValueError("The model settings have changed")
        if action == "enable" and not lab and not payload:
            from .model_lab import ModelLab
            self._model_lab = ModelLab(self)
            return
        if lab is None:
            raise ValueError("Start passive model observation first")
        if action == "site" and payload.keys() == {"profile"} and isinstance(payload["profile"], dict):
            lab.reconfigure(self, site=payload["profile"])
            return
        if action == "authorize" and payload.keys() == {"policy"}:
            lab.trial.configure(self, payload["policy"])
        elif action == "supply" and payload.keys() == {"setpoint_c"}:
            previous = lab.supply_setpoint_c
            lab.set_supply(self, payload["setpoint_c"])
            self.record_change("manual_supply_c", previous, lab.supply_setpoint_c)
        elif action == "start" and payload.keys() == {"group"}:
            lab.trial.start(self, lab.model, lab.observer.estimate, payload["group"])
        elif action == "cancel" and not payload:
            lab.trial.cancel(self)
        else:
            raise ValueError("Unknown model operation")
        lab.revision += 1

    def set_program(self, program: str, *, room: str = "main") -> None:
        """Choose a named program, preserving the legacy neighbor select alias."""
        config = self._configuration
        programs = {entry.id for entry in config.programs}
        if room == "neighbor" and program == "comfort" and "comfort_neighbor" in programs:
            program = "comfort_neighbor"
        if program not in programs or room not in self._rooms:
            raise ValueError("unknown program or room")
        if self._rooms[room].program_id != program:
            candidate = replace(config, rooms=tuple(
                replace(item, program_id=program) if item.id == room else item for item in config.rooms
            ))
            candidate.validate()
            self._apply_configuration(prepare_overrides(candidate, config, now=self._now))

    def _anchored_target(self, room_id: str, moment: datetime) -> Target:
        target = self._resolver.resolve(room_id, moment)
        anchor = self._anchors.get(room_id)
        if anchor is None or moment < anchor.applied_at:
            return target
        if target.nominal == anchor.nominal and (target.nominal_since is None or target.nominal_since <= anchor.applied_at):
            target = replace(target, nominal_since=anchor.nominal_since, deadline=anchor.deadline)
        if target.minimum == anchor.minimum and (target.minimum_since is None or target.minimum_since <= anchor.applied_at):
            target = replace(target, minimum_since=anchor.minimum_since, minimum_required_at=anchor.minimum_required_at)
        return target

    def _targets(self) -> dict[str, Target]:
        return {room_id: self._target_at(room_id, self._now) for room_id in self._rooms}

    def _target_at(self, room_id: str, instant: datetime) -> Target:
        target = self._anchored_target(room_id, instant)
        if self._local_control and instant==self._now and room_id in self._local_control.decisions:
            return self._local_control.decisions[room_id].target
        if instant == self._now and self._windows[room_id].long:
            lowest_nominal = self._rooms[room_id].temperature_min_c + target.lower_offset
            return replace(target, nominal=max(lowest_nominal, target.nominal - 2.0))
        return target

    def _demands(self, targets: dict[str, Target]) -> tuple[dict[str, bool], dict[str, bool]]:
        if self._local_control:
            decisions = self._local_control.decisions
            return ({r:d.demand for r,d in decisions.items()}, {r:d.permitted for r,d in decisions.items()})
        wanted, allowed = {}, {}
        has_episode = self._has_episode()
        for room_id, target in targets.items():
            plant = self._plant[room_id]
            reference = self._reference[room_id] if has_episode and not self._windows[room_id].long else plant
            allowed[room_id] = self._heat_allowed(plant, target) and (
                reference is plant or self._heat_allowed(reference, target)
            ) and self._rooms[room_id].temperature_sensor is not None
            coasting = self._coasting(target, reference.air, self._now, room_id)
            requested = target.minimum if coasting else target.nominal - 0.08
            wanted[room_id] = allowed[room_id] and (
                reference.air + 0.18 * max(0.0, reference.floor - reference.air) < requested
            )
        return wanted, allowed

    @staticmethod
    def _heat_allowed(node: _ThermalState, target: Target) -> bool:
        return node.air + 0.36 * max(0.0, node.floor - node.air) < target.maximum

    def _control(self) -> None:
        if self._local_control:
            self._local_control.evaluate(self._seconds,self)
        targets = self._targets()
        for room_id, target in targets.items():
            if (target.deadline is None or self._windows[room_id].long
                or self._rooms[room_id].temperature_sensor is None):
                continue
            if self._plant[room_id].air >= self._holding_minimum(target):
                self._comfort_reached[room_id] = target.nominal_since
        if self._local_control:
            return
        wants, allowed = self._demands(targets)
        permitted = self._permitted_groups(allowed)
        demand = {
            group: permitted[group] and any(wants[room] for room in rooms)
            for group, rooms in self._group_demand_rooms.items()
        }
        self._actuators.control(self._seconds, demand, permitted)

    def _permitted_groups(self, allowed: dict[str, bool]) -> dict[str, bool]:
        return {group: all(allowed[room] for room in rooms) for group, rooms in self._group_rooms.items()}

    def _coasting(self, target: Target, air: float | None, moment: datetime, room_id: str) -> bool:
        if target.next_lower_at is None or self._configuration.coast_max_s == 0:
            return False
        if target.next_lower_at - moment > timedelta(seconds=self._configuration.coast_max_s):
            return False
        if air is not None and (
            air >= self._holding_minimum(target)
            or (target.nominal_since is not None and self._comfort_reached.get(room_id) == target.nominal_since)
        ):
            return True
        if target.active_override_id:
            override = next(item for item in self._configuration.overrides if item.id == target.active_override_id)
            return override.ends_at == target.next_lower_at and target.deadline is not None and target.deadline >= override.ends_at
        return False

    def _holding_minimum(self, target: Target) -> float:
        return max(target.minimum, target.nominal - self._configuration.nominal_tolerance_k)

    def _local(self, moment: datetime | None) -> str | None:
        return moment.astimezone(self._resolver.timezone).isoformat() if moment is not None else None

    def _time(self, seconds: int) -> str | None:
        return self._local(self._epoch + timedelta(seconds=seconds)) if seconds >= 0 else None

    def _target_readings(self, room_id: str, target: Target, moment: datetime) -> dict:
        air = self._plant[room_id].air if self._rooms[room_id].temperature_sensor is not None else None
        required = self._holding_minimum(target)
        coast = self._coasting(target, air, moment, room_id)
        past_deadline = target.deadline is not None and moment >= target.deadline
        return {
            "target_min": target.minimum,
            "target_nominal": target.nominal,
            "target_max": target.maximum,
            "target_deadline": self._local(target.deadline),
            "minimum_offset_k": target.lower_offset,
            "maximum_offset_k": target.upper_offset,
            "target_source": target.source,
            "target_source_id": self._rooms[room_id].program_id if target.source == "program" else target.source_id,
            "target_point_id": target.source_id if target.source == "program" else None,
            "target_starts_at": self._local(target.starts_at),
            "target_ends_at": self._local(target.ends_at),
            "start_minimum_at": self._local(target.minimum_required_at),
            "nominal_tolerance_k": self._configuration.nominal_tolerance_k,
            "nominal_holding_minimum": required,
            "comfort_episode_id": f"{room_id}/{target.nominal_since.isoformat()}" if target.nominal_since is not None else None,
            "active_override_id": target.active_override_id,
            "displaced_override_ids": list(target.displaced_override_ids),
            "coast_eligible": coast,
            "next_lower_at": self._local(target.next_lower_at),
            "transition_conflict": target.outgoing_conflict or (
                target.incoming_conflict and (air is None or air > target.maximum)
            ),
            "nominal_deadline_elapsed": past_deadline,
        }

    def preview(self, moment: datetime) -> list[dict]:
        """Resolve the target for each configured room at an offset-aware instant."""
        instant = utc_time(moment)
        return [self._preview_room(room_id, instant) for room_id in self._rooms]

    def _preview_room(self, room_id: str, instant: datetime) -> dict:
        room = self._rooms[room_id]
        return {
            "id": room.id, "name": room.name, "program_id": room.program_id,
            "zone_id": room.effective_zone, "temperature_sensor": room.temperature_sensor,
            **self._target_readings(room_id, self._target_at(room_id, instant), instant),
        }

    def preview_week(self, room_id: str, at: datetime) -> dict:
        """Resolve a local Monday–Sunday week including civil-time transitions."""
        if room_id not in self._rooms:
            raise ValueError("unknown room")
        local = utc_time(at).astimezone(self._resolver.timezone)
        if not 2 <= local.year <= 9998:
            raise ValueError("target preview is outside the supported calendar")
        monday = local.date() - timedelta(days=local.weekday())
        days = []
        for offset in range(7):
            day = monday + timedelta(days=offset)
            start = self._resolver.civil_day_start(day)
            end = self._resolver.civil_day_start(day + timedelta(days=1))
            times = (start, *self._resolver.changes(room_id, start, end)) if start < end else ()
            days.append({
                "date": day.isoformat(),
                "segments": [{"at": self._local(instant), **self._preview_room(room_id, instant)} for instant in times],
            })
        return {"timezone": self._configuration.timezone, "days": days}

    def _reason(self, room_id, target, wants, allowed, command, flow) -> str:
        node = self._plant[room_id]
        if self._rooms[room_id].temperature_sensor is None:
            return "temperature_unavailable"
        if self._windows[room_id].long:
            return "window_setback"
        if node.air >= target.maximum:
            return "upper_limit"
        if command:
            return "heating" if flow > 0 else "warming_up_valve"
        if self._has_episode():
            return "window_reference"
        if wants:
            return "waiting_for_period"
        if node.floor > node.air and (not allowed or node.air < target.nominal - 0.08):
            return "afterheat"
        return "target_reached"

    def snapshot(self) -> dict:
        """Return JSON-ready per-room and per-circuit readings plus M0 entity fields."""
        targets = self._targets()
        wants, permitted = self._demands(targets)
        commands = {key: valve.command for key, valve in self._actuators.valves.items()}
        openings = {key: valve.opening for key, valve in self._actuators.valves.items()}
        circuit_flows = self._actuators.flows(self._circuit_groups)
        room_flows = self._room_flows(circuit_flows)
        rooms = {}
        for room_id, room in self._rooms.items():
            node, window = self._plant[room_id], self._windows[room_id]
            groups = self._room_groups[room_id]
            command = any(commands[group] for group in groups)
            flow = room_flows[room_id]
            rooms[room_id] = {
                "id": room_id, "name": room.name, "program_id": room.program_id,
                "zone_id": room.effective_zone, "temperature_sensor": room.temperature_sensor,
                "room_temperature": node.air if room.temperature_sensor is not None and not (self._local_control and room_id in self._local_control.room_offline) else None,
                "floor_temperature": node.floor,
                "valve_command": command, "valve_opening": max((openings[group] for group in groups), default=0.0),
                "effective_flow": flow, "afterheat": _afterheat(node.air, node.floor, flow),
                "reason": self._reason(room_id, targets[room_id], wants[room_id], permitted[room_id], command, flow),
                "window_open": window.is_open, "window_mode": window.mode(self._seconds),
                "window_opened_at": self._time(window.opened_at),
                **self._target_readings(room_id, targets[room_id], self._now),
            }
        pulse = self._actuators.pulse
        controller=self._local_control.snapshot() if self._local_control else None
        pump_feedback=self._actuators.pump_on
        if controller:
            feedback=controller["pump"]["electrical_state"]
            pump_feedback=None if feedback is None or (
                self._actuators.profile.mode=="EXTERNAL_DUTY" and feedback!=0
            ) else bool(feedback)
        return {
            "model_lab": self._model_lab.snapshot() if self._model_lab else {"started": False, "revision": 0},
            "profile_id": DEMO_PROFILE.id,
            "time": self._local(self._now),
            "pump_on": pump_feedback,
            "pump_hold_reason": (
                "closing_blocked_valve" if self._actuators.active and self._actuators.interlocked_groups else None
            ),
            "pump_start_strategy": self._actuators.profile.pump_start_strategy if self._local_control else "immediate",
            "local_control": dict(controller, now=self._seconds) if self._local_control else {"started":False,"virtual_only":True},
            "total_effective_flow": sum(circuit_flows.values()),
            "pulse_id": pulse.pulse_id,
            "pulse_started_at": self._time(pulse.pulse_started_at),
            "pulse_finished_at": self._time(pulse.pulse_finished_at),
            "pulse_end_reason": pulse.pulse_end_reason or None,
            "pulse_requested_seconds": pulse.pulse_requested_seconds,
            "pulse_elapsed_seconds": None if controller and self._actuators.profile.mode=="EXTERNAL_DUTY" else pulse.pulse_elapsed_seconds,
            "rooms": list(rooms.values()),
            "circuits": [{
                **asdict(circuit),
                "zone_id": self._circuit_zones[circuit.id],
                "path_room_ids": list(circuit.path_room_ids),
                "valve_command": commands[circuit.valve_group],
                "valve_opening": openings[circuit.valve_group],
                "effective_flow": circuit_flows[circuit.id],
            } for circuit in self._circuits.values()],
            **_legacy_readings(rooms),
        }

    def fork(self):
        """Keep safety dispatch independent of the number and size of archived learning reports."""
        lab = self._model_lab
        if self._planning and (not lab or not lab.learning):
            from copy import deepcopy
            return deepcopy(self, {id(self._audit): self._audit})
        if not lab or not lab.learning:
            return Simulation.from_state(self.export_state(), restart=False)
        from copy import deepcopy
        learning = lab.learning
        # Stored fit evidence and model parameters are replaced as whole records.
        memo = learning.registry.immutable_evidence()
        memo[id(self._audit)] = self._audit
        for value in (learning.last_evaluation, lab.model, learning.base):
            if value is not None:
                memo[id(value)] = value
        memo[id(learning.pending_samples)] = []
        return deepcopy(self, memo)

    def export_state(self) -> dict:
        """Save the clock, configuration, comfort episodes and physical states."""
        return {
            "version": 3 if self._local_control else 2,
            **({"predictive_lease": list(self._predictive_lease)} if self._predictive_lease else {}),
            **({"operator_audit": list(self._audit)} if self._audit else {}),
            **({"planning": self._planning.export()} if self._planning else {}),
            **({"model_lab": self._model_lab.export()} if self._model_lab else {}),
            "seconds": self._seconds,
            "epoch_utc": self._epoch.isoformat(),
            "configuration": self.configuration(),
            "plant": {key: asdict(value) for key, value in self._plant.items()},
            "reference": {key: asdict(value) for key, value in self._reference.items()},
            **({"local_control":self._local_control.export()} if self._local_control else {
            "windows": {key: asdict(value) for key, value in self._windows.items()},
            "actuators": {
                **asdict(self._actuators.pulse),
                "interlocked_groups": sorted(self._actuators.interlocked_groups),
                "valves": {key: asdict(value) for key, value in self._actuators.valves.items()},
            },
            }),
            "anchors": {
                room_id: {
                    key: value.isoformat() if isinstance(value, datetime) else value
                    for key, value in asdict(anchor).items()
                }
                for room_id, anchor in self._anchors.items()
            },
            "comfort_reached": {room_id: when.isoformat() for room_id, when in self._comfort_reached.items()},
        }

    @classmethod
    def from_state(cls, state: dict, *, restart: bool = True) -> Simulation:
        """Restore checkpoints or replay them exactly with restart=False."""
        if type(restart) is not bool:
            raise ValueError("restart must be a boolean")
        if not isinstance(state, dict) or type(state.get("version")) is not int or state["version"] not in (1, 2, 3):
            raise ValueError("unsupported simulation state version")
        simulation = cls.__new__(cls)
        try:
            if state["version"] == 1:
                state = _migrate_checkpoint(state)
            simulation._seconds = state["seconds"]
            if type(simulation._seconds) is not int or simulation._seconds < 0:
                raise ValueError("invalid simulation time")
            simulation._epoch = _stored_time(state["epoch_utc"])
            simulation._now = simulation._epoch + timedelta(seconds=simulation._seconds)
            if not 2 <= simulation._epoch.year <= simulation._now.year <= 9998:
                raise ValueError("simulation time is outside the supported calendar")
            config = prepare_overrides(Configuration.from_dict(state["configuration"]), restore=True)
            simulation._install(config)
            rooms = simulation._rooms.keys()
            simulation._plant = _restore_map(_ThermalState, state["plant"], rooms)
            simulation._reference = _restore_map(_ThermalState, state["reference"], rooms)
            if state["version"] == 3:
                from .local_control import LocalControl
                controller=LocalControl.restore(state["local_control"], simulation._seconds,
                            restart=restart,rooms=rooms,groups=simulation._group_rooms.keys())
                simulation._local_control=controller
                simulation._windows={r:f.window for r,f in controller.fallback.items()}
                simulation._actuators=controller.sequence
            else:
                simulation._windows = _restore_map(_Window, state["windows"], rooms)
                for window in simulation._windows.values():
                    _validate_window(simulation._seconds, window)
                actuator_state = state["actuators"].copy()
                valves = actuator_state.pop("valves")
                actuators = simulation._actuators
                actuators.valves = _restore_map(_Valve, valves, actuators.valves.keys())
                groups = actuator_state.pop("interlocked_groups", [])
                if not isinstance(groups, list) or set(groups) - actuators.valves.keys():
                    raise ValueError("invalid virtual pump interlock groups")
                actuators.interlocked_groups = set(groups)
                actuators.pulse = _restore(_Pulse, actuator_state)
                _validate_actuators(simulation._seconds, actuators)
            simulation._anchors = _restore_anchors(state["anchors"], rooms, simulation._now)
            reached = state["comfort_reached"]
            if not isinstance(reached, dict) or not reached.keys() <= rooms:
                raise ValueError("invalid state comfort achievement")
            simulation._comfort_reached = {room_id: _stored_time(when) for room_id, when in reached.items()}
            if any(when > simulation._now for when in simulation._comfort_reached.values()):
                raise ValueError("invalid state comfort achievement time")
        except (AttributeError, KeyError, TypeError, OverflowError) as error:
            raise ValueError("invalid simulation state") from error
        if "model_lab" in state:
            from .model_lab import ModelLab
            simulation._model_lab = ModelLab.restore(simulation, state["model_lab"], restart=restart)
        if "predictive_lease" in state:
            lease = state["predictive_lease"]
            if not isinstance(lease, list) or len(lease) != 2 or not all(type(v) is int and v >= 0 for v in lease) or not simulation._local_control:
                raise ValueError("Invalid local predictive lease")
            if not restart:
                simulation._predictive_lease = tuple(lease)
        if "operator_audit" in state:
            rows = state["operator_audit"]
            if not isinstance(rows, list) or len(rows) > 64 or not all(
                isinstance(row, dict) and row.keys() == {"at", "action", "previous", "current"} for row in rows
            ):
                raise ValueError("Invalid operator history")
            simulation._audit = tuple(rows)
        if "planning" in state:
            from .planning_state import PlanningState
            simulation._planning = PlanningState.restore(simulation, state["planning"])
        if simulation._local_control:
            simulation._local_control.evaluate(simulation._seconds,simulation,dispatch=False)
            return simulation
        if restart and actuators.active:
            actuators.stop(simulation._seconds, "restart")
        else:
            _, allowed = simulation._demands(simulation._targets())
            actuators.update_hold(simulation._permitted_groups(allowed))
        return simulation


def _legacy_readings(rooms: dict) -> dict:
    main = rooms.get("main", {})
    neighbor = rooms.get("neighbor", {})
    neighbor_program = neighbor.get("program_id")
    return {
        "program": main.get("program_id"),
        "neighbor_program": "comfort" if neighbor_program == "comfort_neighbor" else neighbor_program,
        **{key: main.get(key) for key in (
            "room_temperature", "floor_temperature", "target_min", "target_nominal", "target_max",
            "target_deadline", "valve_command", "valve_opening", "effective_flow", "reason",
            "afterheat", "window_open", "window_mode", "window_opened_at",
        )},
        "neighbor_temperature": neighbor.get("room_temperature"),
        **{f"neighbor_{key}": neighbor.get(key) for key in (
            "floor_temperature", "target_nominal", "valve_command", "valve_opening", "effective_flow", "reason",
        )},
    }


def _target(program: str, now: datetime, room: str) -> Target:
    """Compatibility entry point for the original synthetic fixture tests."""
    configuration = demo_configuration("Europe/Berlin")
    if program == "reduced":
        configuration = replace(configuration, rooms=tuple(
            replace(item, program_id=program) if item.id == room else item for item in configuration.rooms
        ))
    resolver = TargetResolver(configuration)
    target = resolver.resolve(room, now)
    if target.deadline is None:
        return target
    return replace(target, deadline=target.deadline.astimezone(resolver.timezone))


def _afterheat(air: float, floor: float, flow: float) -> float:
    return _FLOOR_TO_AIR_PER_HOUR * max(0.0, floor - air) if flow == 0 else 0.0


def _restore(cls, data):
    if not isinstance(data, dict) or data.keys() != {field.name for field in fields(cls)}:
        raise ValueError("invalid simulation state fields")
    for field in fields(cls):
        value = data[field.name]
        if type(value) is not type(field.default) or (type(value) is float and not isfinite(value)):
            raise ValueError(f"invalid simulation state field: {field.name}")
    return cls(**data)


def _restore_map(cls, data, keys):
    if not isinstance(data, dict) or data.keys() != keys:
        raise ValueError("simulation state does not match configured IDs")
    return {key: _restore(cls, value) for key, value in data.items()}


def _stored_time(value: str) -> datetime:
    return utc_time(datetime.fromisoformat(value))


def _restore_anchors(data, rooms, now):
    if not isinstance(data, dict) or not data.keys() <= rooms:
        raise ValueError("invalid state comfort anchors")
    names = {field.name for field in fields(_Anchor)}
    result = {}
    for room_id, value in data.items():
        if not isinstance(value, dict) or value.keys() != names:
            raise ValueError("invalid state comfort anchor")
        anchor = _Anchor(**{
            key: _stored_time(item) if isinstance(item, str) else item
            for key, item in value.items()
        })
        if any(type(number) not in (int, float) or not isfinite(number) for number in (anchor.nominal, anchor.minimum)):
            raise ValueError("invalid comfort anchor temperature")
        if not isinstance(anchor.applied_at, datetime) or anchor.applied_at > now:
            raise ValueError("invalid comfort anchor time")
        if any(
            time is not None and (not isinstance(time, datetime) or time > anchor.applied_at)
            for time in (anchor.nominal_since, anchor.minimum_since, anchor.minimum_required_at)
        ):
            raise ValueError("invalid comfort anchor start")
        if anchor.deadline is not None and (
            not isinstance(anchor.deadline, datetime) or anchor.nominal_since is None or anchor.deadline <= anchor.nominal_since
        ):
            raise ValueError("invalid comfort anchor deadline")
        result[room_id] = anchor
    return result


def _validate_window(now: int, window: _Window) -> None:
    if not -1 <= window.opened_at <= window.changed_at <= now or window.changed_at < 0:
        raise ValueError("invalid window timestamps")
    if window.opened_at < 0 and (window.is_open or window.confirmed or window.long):
        raise ValueError("missing window edge")
    if window.long and not window.confirmed or not 0 <= window.recovery_until <= now + _RECOVERY_SECONDS:
        raise ValueError("invalid window episode")


def _validate_actuators(now: int, actuators: _Actuators) -> None:
    if any(not 0 <= valve.travel <= _VALVE_TRAVEL_SECONDS for valve in actuators.valves.values()):
        raise ValueError("invalid virtual valve travel")
    if any((valve := actuators.valves[group]).travel == 0 or valve.command for group in actuators.interlocked_groups):
        raise ValueError("invalid interlocked valve state")
    pulse = actuators.pulse
    started, finished = pulse.pulse_started_at, pulse.pulse_finished_at
    elapsed, requested = pulse.pulse_elapsed_seconds, pulse.pulse_requested_seconds
    if pulse.pulse_id == 0 and (started, finished, elapsed, requested) == (-1, -1, 0, 0):
        if not actuators.active and not pulse.pulse_end_reason:
            return
    if pulse.pulse_id < 1 or not 0 <= started <= now or not 0 < requested <= _PULSE_SECONDS:
        raise ValueError("invalid virtual pulse")
    if actuators.active:
        if finished != -1 or pulse.pulse_end_reason or not 0 <= elapsed == now - started < requested:
            raise ValueError("invalid active virtual pulse")
    elif not started <= finished <= now or not 0 <= elapsed == finished - started <= requested:
        raise ValueError("invalid finished virtual pulse")
    elif pulse.pulse_end_reason not in ("completed", "target_limit", "restart"):
        raise ValueError("invalid virtual pulse end reason")


def _migrate_checkpoint(state: dict) -> dict:
    """Convert the original fixed two-room runtime checkpoint into stable IDs."""
    config = demo_configuration("Europe/Berlin").to_dict()
    for room in config["rooms"]:
        key = "program" if room["id"] == "main" else "neighbor_program"
        program = state[key]
        if program not in ("comfort", "reduced"):
            raise ValueError("unknown stored program")
        if program == "reduced":
            room["program_id"] = "reduced"
    fixed = {"main": "main", "neighbor": "neighbor"}
    root = {key: state[key] for key in ("seconds", "plant", "reference", "actuators")}
    for section in ("plant", "reference"):
        values = root[section]
        expected = {f"{prefix}_{name}" for prefix in fixed.values() for name in ("air", "floor")}
        if not isinstance(values, dict) or values.keys() != expected:
            raise ValueError("invalid schema-1 plant fields")
        root[section] = {
            key: {"air": values[f"{prefix}_air"], "floor": values[f"{prefix}_floor"]}
            for key, prefix in fixed.items()
        }
    actuator_state = root["actuators"].copy()
    actuator_state["valves"] = {
        f"valve_{prefix}": {
            "travel": actuator_state.pop(f"{prefix}_travel"),
            "command": actuator_state.pop(f"{prefix}_command"),
        }
        for prefix in fixed.values()
    }
    root.update(
        version=2, epoch_utc="2026-01-05T06:00:00+00:00", configuration=config, actuators=actuator_state,
        windows={"main": state["window"], "neighbor": asdict(_Window())}, anchors={}, comfort_reached={},
    )
    return root
