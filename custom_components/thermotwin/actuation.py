"""One local sequencer for virtual heating in CONTROL and FALLBACK."""

from __future__ import annotations

from collections import deque
from collections.abc import Mapping
from copy import deepcopy
from dataclasses import asdict, dataclass
from math import ceil, exp
from typing import Any

from .actuation_adapter import PUMP, Command, VirtualActuatorAdapter, valve_endpoint
from .actuation_profiles import EXTERNAL_DUTY, INTERNAL_PWM, ActuationProfile, FlowMeasurement, ValveProfile, number, seconds

__all__ = ["EXTERNAL_DUTY", "INTERNAL_PWM", "ActuationProfile", "Sequencer", "ValveProfile"]


@dataclass
class _Valve:
    profile: ValveProfile
    opening: float = 0.0
    opening_lower_bound: float = 0.0
    opening_upper_bound: float = 0.0
    command: bool = False
    moving_to_open: bool = False
    motion_at: int = 0
    commanded_at: int | None = None

    @property
    def travel(self) -> float:
        return self.opening * (self.profile.travel_seconds or self.profile.upper_readiness_s)

    @property
    def capacity(self) -> float:
        return self._capacity(self.opening)

    @property
    def capacity_lower_bound(self) -> float:
        return self._capacity(self.opening_lower_bound)

    @property
    def capacity_upper_bound(self) -> float:
        return self._capacity(self.opening_upper_bound)

    def _capacity(self, opening: float) -> float:
        threshold = self.profile.useful_opening
        return self.profile.weight * max(0.0, (opening - threshold) / (1 - threshold))

    def _motion(self, opening: float, now: int, elapsed: int, delay: float, constant: float) -> float:
        until = max(0, now - self.motion_at - delay)
        since = max(0, now - elapsed - self.motion_at - delay)
        if until == since:
            return opening
        target = int(self.moving_to_open)
        return target + (opening - target) * exp(-(until - since) / constant)

    def advance(self, now: int, elapsed: int) -> None:
        travel = self.profile.travel_seconds
        if travel is not None:
            progress = elapsed if self.moving_to_open else -elapsed
            self.opening = min(travel, max(0.0, round(self.opening * travel + progress, 12))) / travel
            self.opening_lower_bound = min(
                travel, max(0.0, round(self.opening_lower_bound * travel + progress, 12)),
            ) / travel
            self.opening_upper_bound = min(
                travel, max(0.0, round(self.opening_upper_bound * travel + progress, 12)),
            ) / travel
            return
        direction = "open" if self.moving_to_open else "close"
        delay, constant = f"{direction}_delay_s", f"{direction}_time_constant_s"
        self.opening = self._motion(
            self.opening, now, elapsed, self.profile.model_time(delay), self.profile.model_time(constant),
        )
        bound = 1 if self.moving_to_open else 0
        self.opening_lower_bound = self._motion(
            self.opening_lower_bound, now, elapsed,
            self.profile.time_bounds(delay)[bound], self.profile.time_bounds(constant)[bound],
        )
        self.opening_upper_bound = self._motion(
            self.opening_upper_bound, now, elapsed,
            self.profile.time_bounds(delay)[1 - bound], self.profile.time_bounds(constant)[1 - bound],
        )

    def remaining_preparation(self, now: int) -> int:
        if self.opening_lower_bound >= 0.95:
            return 0
        if self.profile.travel_seconds is not None:
            return ceil(self.profile.travel_seconds * (1 - self.opening_lower_bound))
        prepared = now - self.motion_at if self.moving_to_open else 0
        return max(0, self.profile.upper_readiness_s - prepared)

    def dwell_elapsed(self, now: int) -> bool:
        return self.commanded_at is None or now - self.commanded_at >= self.profile.minimum_dwell_s


@dataclass
class _Pulse:
    pulse_id: int = 0
    pulse_started_at: int = -1
    pulse_finished_at: int = -1
    pulse_requested_seconds: int = 0
    pulse_elapsed_seconds: int = 0
    pulse_end_reason: str = ""
    useful_flow_seconds: int = 0
    source: str = ""
    plan_id: str | None = None
    requested_duty: float = 0
    flow_weighted_seconds: float = 0
    mode: str = INTERNAL_PWM
    flow_duty_seconds: float = 0


@dataclass(frozen=True)
class _Plan:
    plan_id: str
    instance_id: str
    config_version: str
    generation: int
    issued_at: int
    valid_until: int
    starts_at: int
    duty: float
    groups: tuple[str, ...]
    revision: int = 0
    prepare_at: int | None = None
    adaptive_start_fraction: float | None = None

    @classmethod
    def parse(cls, raw: Mapping[str, Any]) -> _Plan:
        values = dict(raw)
        groups = values["groups"]
        if not isinstance(groups, (tuple, list)) or any(not isinstance(group, str) or not group for group in groups):
            raise ValueError("invalid plan groups")
        if len(set(groups)) != len(groups):
            raise ValueError("duplicate plan group")
        values["groups"] = tuple(sorted(groups))
        plan = cls(**values)
        for field in ("plan_id", "instance_id", "config_version"):
            if not isinstance(getattr(plan, field), str) or not getattr(plan, field):
                raise ValueError(f"{field} is required")
        for field in ("generation", "issued_at", "valid_until", "starts_at", "revision"):
            seconds(getattr(plan, field), field)
        if plan.prepare_at is not None:
            seconds(plan.prepare_at, "prepare_at")
            if plan.prepare_at > plan.starts_at:
                raise ValueError("prepare_at is after starts_at")
        number(plan.duty, "duty", 0, 100)
        if plan.adaptive_start_fraction is not None:
            number(plan.adaptive_start_fraction, "adaptive start fraction", 0, 1)
        return plan


@dataclass
class _Request:
    groups: tuple[str, ...]
    duty: float
    source: str
    plan_id: str | None
    start_at: int
    deadline: int
    requested_seconds: int
    adaptive_start_fraction: float | None = None


@dataclass
class _Period:
    start_at: int
    duration: int
    actual_pump_seconds: int = 0
    useful_flow_seconds: int = 0
    flow_duty_seconds: float = 0
    requested_duty: float = 0
    started: bool = False
    reason_code: str = "no_demand"


@dataclass
class _PendingProfile:
    profile: ActuationProfile
    groups: dict[str, ValveProfile]
    version: str
    effective_at: int


class Sequencer:
    """Apply validated virtual commands against monotonic simulated seconds."""

    def __init__(
        self, profile: ActuationProfile, groups: Mapping[str, ValveProfile], *,
        instance_id: str = "simulation", config_version: str = "1", now: int = 0,
        adapter: VirtualActuatorAdapter | None = None,
    ) -> None:
        seconds(now, "now")
        if not isinstance(instance_id, str) or not instance_id:
            raise ValueError("instance_id is required")
        if not isinstance(config_version, str) or not config_version:
            raise ValueError("config_version is required")
        self._validate_groups(groups)
        self.profile = profile
        self.instance_id = instance_id
        self.config_version = config_version
        self.now = now
        self.adapter = adapter or VirtualActuatorAdapter()
        self._owner = object()
        self._authorized = self.adapter.claim(self._owner)
        self.valves = {group: _Valve(groups[group], motion_at=now) for group in sorted(groups)}
        self._register_channels()
        self._period = _Period(now, profile.period_s)
        self._period_blocked = False
        self._pending_profile: _PendingProfile | None = None
        self.pulse = _Pulse()
        self._plan: _Plan | None = None
        self._plan_accepted_at: int | None = None
        self._last_revision: tuple[int, int] | None = None
        self._plan_ids: dict[str, int] = {}
        self._request: _Request | None = None
        self._prepared_groups: tuple[str, ...] = ()
        self._prepared_start_fraction: float | None = None
        self._start_not_before: int | None = None
        self._pump_stop_at: int | None = None
        self._pending_pulse_end: str | None = None
        self._off_confirmed_at: int | None = None
        self._stopping_groups: tuple[str, ...] = ()
        self._no_flow_since: int | None = None
        self._flow_measurement: FlowMeasurement | None = None
        self._flow_measured_after = -1
        self._flow_guaranteed_until: int | None = None
        self._permitted: dict[str, bool] = {}
        self._fault_sources: set[str] = set()
        self._fault_latched: str | None = None
        self._reconciling = False
        self._operating_state = "OBSERVE" if profile.observe else "READY"
        self._manual_until: int | None = None
        self._manual_request: _Request | None = None
        self._active_state = "SETUP"
        self._reason = "initializing"
        self._transition_at = now
        self._state_groups: tuple[str, ...] = ()
        self._command_serial = 0
        self._seeded = False
        self._conflicts: deque[int] = deque(maxlen=3)
        self._qualification: dict[str, Any] | None = None
        self._frost_warning: str | None = None
        self.interlocked_groups: set[str] = set()
        self._change_state(*self._idle_state())

    @staticmethod
    def _validate_groups(groups: Mapping[str, ValveProfile]) -> None:
        if any(not isinstance(group, str) or not group or not isinstance(profile, ValveProfile)
               for group, profile in groups.items()):
            raise ValueError("invalid valve groups")

    @property
    def group_profiles(self) -> dict[str, ValveProfile]:
        return {group: valve.profile for group, valve in self.valves.items()}

    @property
    def generation(self) -> int:
        return self.adapter.generation

    @property
    def active(self) -> bool:
        return self.pulse.pulse_started_at >= 0 and self.pulse.pulse_finished_at < 0

    @property
    def pump_on(self) -> bool:
        return self._authorized and bool(self._pump.effect)

    @property
    def fault_active(self) -> bool:
        return self._fault_latched is not None

    @property
    def confirmed_off(self) -> bool:
        return self._authorized and self._confirmed_off

    @property
    def operating_state(self) -> str:
        return self._operating_state

    @property
    def _pump(self):
        return self.adapter.channels[PUMP]

    @property
    def _period_end(self) -> int:
        return self._period.start_at + self._period.duration

    @property
    def _confirmed_off(self) -> bool:
        command = self._pump.command_requested
        return self._pump.electrical_state == 0 and (
            command is None or command.target_state == 0 and self._pump.command_acknowledged == command
            and self._pump.electrical_observed_for == command.command_id
        )

    @property
    def _can_write(self) -> bool:
        return self._authorized and self._operating_state != "OBSERVE" and self.profile.blocked_reason is None

    @property
    def _qualification_failed(self) -> bool:
        return self._qualification is not None and not self._qualification["all_passed"]

    def _register_channels(self) -> None:
        if not self._authorized:
            return
        profile = self.profile
        self.adapter.add(PUMP, 0, profile.ack_delay_s, profile.electrical_delay_s, self.now)
        for group, valve in self.valves.items():
            settings = valve.profile
            self.adapter.add(
                valve_endpoint(group), settings.electrical(False),
                settings.ack_delay_s, settings.electrical_delay_s, self.now,
            )

    def _affected_groups(self) -> tuple[str, ...]:
        groups = set(self._prepared_groups) | set(self._stopping_groups)
        if self._request is not None:
            groups.update(self._request.groups)
        if self._plan is not None:
            groups.update(self._plan.groups)
        if self._manual_request is not None:
            groups.update(self._manual_request.groups)
        return tuple(sorted(groups))

    @staticmethod
    def _affected_objects(groups: tuple[str, ...]) -> list[str]:
        return [PUMP, *(valve_endpoint(group) for group in groups)]

    def _change_state(self, state: str, reason: str, *, groups: tuple[str, ...] | None = None) -> None:
        if groups is None:
            groups = self._state_groups if state == self._active_state == "FAULT" else self._affected_groups()
        if (state, reason, groups) != (self._active_state, self._reason, self._state_groups):
            self._active_state = state
            self._reason = reason
            self._transition_at = self.now
            self._state_groups = groups
            if self._authorized:
                self.adapter.log(
                    self.now, "state", state=state, reason_code=reason, groups=list(groups),
                    objects=self._affected_objects(groups),
                )

    def _idle_state(self) -> tuple[str, str]:
        if not self._authorized:
            return "OBSERVE", "owner_conflict"
        if self._fault_latched is not None:
            return "FAULT", self._fault_latched
        if self._operating_state == "OBSERVE" or self.profile.observe:
            return "OBSERVE", "observe_only"
        if self._reconciling:
            return "READY", "reconcile_required"
        if self._operating_state == "OFF":
            return "OFF", "operator_off"
        if self.profile.blocked_reason is not None:
            return "SETUP", self.profile.blocked_reason
        if self._qualification_failed:
            return "SETUP", "qualification_failed"
        if self._operating_state == "MANUAL":
            return "MANUAL", "operator_manual"
        return "READY", "waiting_for_plan" if self._operating_state == "CONTROL" else "ready"

    def _issue(self, endpoint: str, target: float, *, force: bool = False, deadline: int | None = None) -> None:
        if not self._can_write:
            return
        pending = self.adapter.channels[endpoint].command_requested
        if not force and (
            pending is not None and pending.target_state == target and pending.generation == self.generation
            or pending is None and self.adapter.channels[endpoint].electrical_state == target
        ):
            return
        valid_until = self.now + self.profile.latency_s
        if deadline is not None:
            valid_until = min(valid_until, deadline)
        self._command_serial += 1
        self.adapter.request(self.now, self._owner, endpoint, Command(
            f"{self.instance_id}:{self.generation}:{self._command_serial}", self.generation, valid_until, target
        ))

    def _advance_generation(self) -> None:
        self.adapter.advance_generation(self.now, self._owner)
        self._plan = None
        self._plan_accepted_at = None
        self._last_revision = None
        self._plan_ids.clear()
        self._manual_request = None

    def _valve(self, group: str, desired: bool, *, force: bool = False, deadline: int | None = None) -> None:
        if not self._can_write:
            return
        valve = self.valves[group]
        if valve.command == desired and not force:
            return
        if not force and not valve.dwell_elapsed(self.now):
            return
        target = valve.profile.electrical(desired)
        self._issue(valve_endpoint(group), target, force=force, deadline=deadline)
        if desired != valve.command:
            valve.command = desired
            valve.commanded_at = self.now

    def _close_valves(self, *, force: bool = False) -> None:
        if self._confirmed_off or self.profile.no_flow_operation_allowed:
            for group in self.valves:
                channel = self.adapter.channels[valve_endpoint(group)]
                command = channel.command_requested
                retry_closed = not self._valve_confirmed_closed(group) and (
                    command is None or command.generation != self.generation
                )
                self._valve(group, False, force=force or retry_closed)
            if not any(valve.command for valve in self.valves.values()):
                self._prepared_groups = ()
                self._prepared_start_fraction = None
                self._start_not_before = None

    def _advance_time(self, now: int, *, detect_gap: bool = True, flow_path_lost: bool = False) -> None:
        seconds(now, "now")
        if now < self.now:
            raise ValueError("sequencer clock cannot move backwards")
        if not self._authorized:
            self.now = now
            return
        if detect_gap and now > self.now + 1 and (self.active or self.pump_on or self._prepared_groups):
            # A missed scheduling interval is a different condition from a deterministic step.
            self._stop("clock_gap", invalidate=True)
            self._reconciling = True
        elapsed = now - self.now
        if elapsed and self.pump_on:
            if self.active:
                self.pulse.pulse_elapsed_seconds += elapsed
            self._period.actual_pump_seconds += min(elapsed, max(0, self._period_end - self.now))
            flow = self._estimated_flow
            if flow > 0:
                physical_fraction = float(self._pump.effect or 0) / 100
                if self.active:
                    self.pulse.useful_flow_seconds += elapsed
                    self.pulse.flow_weighted_seconds += elapsed * min(flow, 1) * physical_fraction
                    self.pulse.flow_duty_seconds += elapsed * physical_fraction
                in_period = min(elapsed, max(0, self._period_end - self.now))
                self._period.useful_flow_seconds += in_period
                self._period.flow_duty_seconds += in_period * physical_fraction
        for group, valve in self.valves.items():
            channel = self.adapter.channels[valve_endpoint(group)]
            if channel.effect is not None:
                open_effect = valve.profile.logical(channel.effect)
                if open_effect != valve.moving_to_open:
                    valve.moving_to_open = open_effect
                    valve.motion_at = channel.effect_changed_at
            valve.advance(now, elapsed)
        previously_off = self._confirmed_off
        self.now = now
        if flow_path_lost and self._request is not None:
            self._stop("flow_path_lost", invalidate=True)
        self.adapter.tick(now)
        if not previously_off and self._confirmed_off:
            self._record_confirmed_off()
        if self._pending_pulse_end is not None and not self.pump_on:
            self._finish_pulse(self._pending_pulse_end)

    def _potential_flow(self, groups: tuple[str, ...]) -> float:
        return self.profile.bypass_flow + sum(
            self.valves[group].profile.weight for group in groups if self.valves[group].profile.flow_qualified
        )

    def _verified_passive_flow(self, groups: tuple[str, ...]) -> float:
        return self.profile.bypass_flow + sum(
            self.valves[group].capacity_lower_bound for group in groups
            if self.valves[group].profile.flow_qualified and self._valve_confirmed_open(group)
        )

    def _measured_flow(self, measurement: FlowMeasurement | None, now: int, *, required_until: int) -> float:
        return 0 if measurement is None else measurement.lower_bound(self.profile, now, required_until=required_until)

    def _flow_sample_update(
        self, measurement: FlowMeasurement | None, now: int,
    ) -> tuple[bool, FlowMeasurement | None]:
        if measurement is None:
            return True, None
        if measurement.observed_at > now:
            raise ValueError("virtual flow measurement is in the future")
        if measurement.source != self.profile.flow_measurement_source:
            return False, None
        if measurement.observed_at > self._flow_measured_after:
            return True, measurement
        conflict = (
            self._flow_measurement is not None
            and measurement.observed_at == self._flow_measured_after
            and measurement != self._flow_measurement
        )
        return conflict, None

    def loses_measured_flow(self, now: int, measurement: FlowMeasurement | None) -> bool:
        update, sample = self._flow_sample_update(measurement, now)
        return update and self._flow_update_loses_path(now, sample)

    def _flow_update_loses_path(self, now: int, sample: FlowMeasurement | None) -> bool:
        if self._request is None or self.profile.no_flow_operation_allowed and self._flow_guaranteed_until is None:
            return False
        return not self._enough_flow(max(
            self._verified_passive_flow(self._request.groups),
            self._measured_flow(sample, now, required_until=now + self.profile.latency_s),
        ))

    def report_flow_measurement(self, now: int, measurement: FlowMeasurement | None) -> None:
        """Ingest a timestamped sample from the configured synthetic instrument."""
        seconds(now, "flow measurement receipt", minimum=self.now)
        update, sample = self._flow_sample_update(measurement, now)
        if not self._authorized or not update:
            return
        flow_path_lost = self._flow_update_loses_path(now, sample)
        if sample is None:
            self._invalidate_flow_measurement(now)
        else:
            self._flow_measurement = sample
            self._flow_measured_after = sample.observed_at
        self._advance_time(now, flow_path_lost=flow_path_lost)

    def _invalidate_flow_measurement(self, now: int) -> None:
        self._flow_measurement = None
        self._flow_measured_after = now

    def _valve_confirmed_open(self, group: str) -> bool:
        valve = self.valves[group]
        channel = self.adapter.channels[valve_endpoint(group)]
        command = channel.command_requested
        return (
            valve.command and command is not None and channel.command_acknowledged == command
            and channel.electrical_state == valve.profile.electrical(True)
            and channel.electrical_observed_for == command.command_id
        )

    def _valve_confirmed_closed(self, group: str) -> bool:
        valve = self.valves[group]
        channel = self.adapter.channels[valve_endpoint(group)]
        command = channel.command_requested
        target = valve.profile.electrical(False)
        return not valve.command and channel.electrical_state == target and (
            command is None or command.target_state == target and channel.command_acknowledged == command
            and channel.electrical_observed_for == command.command_id
        )

    @property
    def _estimated_flow(self) -> float:
        return sum(valve.capacity for valve in self.valves.values())

    def _enough_flow(self, flow: float) -> bool:
        return flow > 0 and flow >= self.profile.minimum_flow

    def _finish_pulse(self, reason: str) -> None:
        if self.active:
            self.pulse.pulse_finished_at = self.now
            self.pulse.pulse_end_reason = reason
            self.adapter.log(self.now, "pulse_finished", **self._pulse_summary())
        self._pending_pulse_end = None

    def _record_confirmed_off(self) -> None:
        self._off_confirmed_at = self.now
        self._stopping_groups = ()
        self._flow_guaranteed_until = None

    def _stop(
        self, reason: str, *, invalidate: bool = False, force: bool = False, reissue_off: bool = True,
    ) -> None:
        stopping_pump = not self._confirmed_off
        groups = self._affected_groups()
        if invalidate:
            self._advance_generation()
        if reissue_off and (force or stopping_pump):
            deadline = self._flow_guaranteed_until
            if deadline is not None and deadline < self.now:
                # Recovery must still request a stop if the original deadline was missed.
                deadline = None
            self._issue(PUMP, 0, force=force or invalidate, deadline=deadline)
        if self._confirmed_off:
            if stopping_pump:
                self._record_confirmed_off()
        else:
            self._stopping_groups = groups
        if not self.pump_on:
            self._finish_pulse(reason)
        elif self.active:
            self._pending_pulse_end = self._pending_pulse_end or reason
        self._period.reason_code = reason
        self._request = None
        self._pump_stop_at = None
        self._no_flow_since = None
        self._close_valves(force=force and self._confirmed_off)

    def set_fault(
        self, now: int, reason: str | None, *, active: bool = True, groups: tuple[str, ...] = (),
    ) -> None:
        """Latch a local fault, or clear only the trigger for an explicit reset."""
        if reason is not None and (not isinstance(reason, str) or not reason):
            raise ValueError("fault reason must be a nonempty string")
        previous_groups = self._affected_groups()
        self._advance_time(now)
        if not self._authorized:
            return
        if not active or reason is None:
            if reason is not None:
                self._fault_sources.discard(reason)
            self.adapter.log(now, "fault_source_cleared", reason_code=reason)
            return
        if reason in self._fault_sources:
            return
        self._fault_sources.add(reason)
        self.adapter.log(now, "fault_source", reason_code=reason)
        if self._fault_latched is None:
            groups = tuple(sorted(set(groups) | set(previous_groups) | set(self._affected_groups())))
            self._fault_latched = reason
            self._period_blocked = True
            self._stop(
                reason, invalidate=True, force=not self._qualification_failed or self.active or not self._confirmed_off,
            )
            self._change_state("FAULT", self._fault_latched, groups=groups)

    def _record_reconcile(self, reason: str, groups: tuple[str, ...], *, passed: bool = False) -> bool:
        self.adapter.log(
            self.now, "reconcile_check", passed=passed, reason_code=reason,
            groups=list(groups), objects=self._affected_objects(groups),
        )
        return passed

    def reconcile(self, now: int) -> bool:
        """Check safe evidence and cleared interlocks before allowing a fresh sequence."""
        self._advance_time(now)
        if not self._authorized:
            return False
        groups = tuple(sorted(set(self._state_groups) | set(self._affected_groups())))
        if self._fault_sources:
            return self._record_reconcile("active_faults", groups)
        if not self._can_write:
            return self._record_reconcile("actuation_blocked", groups)
        if not self._confirmed_off:
            if (
                self._pump.failure or self._pump.command_requested is None
                or self._pump.command_requested.generation != self.generation
            ):
                self._issue(PUMP, 0, force=True)
                if self._confirmed_off:
                    self._record_confirmed_off()
            if not self._confirmed_off:
                return self._record_reconcile("pump_off_unconfirmed", groups)
        self._close_valves()
        for group, valve in self.valves.items():
            channel = self.adapter.channels[valve_endpoint(group)]
            if channel.failure or (
                channel.electrical_state != valve.profile.electrical(False) and (
                    channel.command_requested is None or channel.command_requested.generation != self.generation
                )
            ):
                self._valve(group, False, force=True)
        unconfirmed = {group for group in self.valves if not self._valve_confirmed_closed(group)}
        if unconfirmed:
            return self._record_reconcile(
                "valve_closed_unconfirmed", tuple(sorted(set(groups) | unconfirmed))
            )
        self._fault_latched = None
        self._reconciling = False
        self._conflicts.clear()
        self.adapter.log(now, "reconciled")
        self._change_state(*self._idle_state(), groups=groups)
        checked = tuple(sorted(set(groups) | self.valves.keys()))
        return self._record_reconcile("safe_state_confirmed", checked, passed=True)

    def set_operating_state(self, now: int, mode: str, *, duration_s: int | None = None) -> str:
        """Select local authority. READY automatically selects plan or fallback."""
        if mode not in ("OFF", "OBSERVE", "READY", "FALLBACK", "CONTROL", "MANUAL"):
            raise ValueError("invalid operating state")
        if duration_s is not None:
            seconds(duration_s, "duration_s", minimum=1)
            if mode != "MANUAL":
                raise ValueError("only MANUAL accepts a duration")
            if duration_s > self.profile.execution_lease_s:
                raise ValueError("manual duration exceeds execution lease")
        self._advance_time(now)
        if not self._authorized:
            return "owner_conflict"
        if mode == self._operating_state:
            return "accepted"
        if mode in ("READY", "CONTROL", "FALLBACK", "MANUAL") and self.profile.blocked_reason is not None:
            return self.profile.blocked_reason
        if mode in ("READY", "CONTROL", "FALLBACK", "MANUAL") and self._qualification_failed:
            return "qualification_failed"
        if mode == "OBSERVE" and not self._confirmed_off:
            self._stop("operator_observe", invalidate=True)
            return "awaiting_pump_off"
        groups = self._affected_groups()
        self._stop("operator_" + mode.lower(), invalidate=True)
        self._operating_state = mode
        self._manual_until = now + (duration_s or min(300, self.profile.execution_lease_s)) if mode == "MANUAL" else None
        self._change_state(*self._idle_state(), groups=groups if not self.fault_active else self._state_groups)
        return "accepted"

    def request_standstill(self, now: int) -> bool:
        """Stop for unload or explicitly retry a failed off request, preserving fault latches."""
        self._advance_time(now)
        if not self._authorized:
            return False
        if self._operating_state != "OFF":
            self.set_operating_state(now, "OFF")
        command = self._pump.command_requested
        if not self._confirmed_off and (
            command is None or command.generation != self.generation or self._pump.failure
            or now >= command.valid_until
        ):
            self._stop("operator_off_retry", force=True)
        return self._confirmed_off

    def request_manual(
        self, now: int, groups: list[str] | tuple[str, ...], duty: float,
        duration_s: int, permitted: Mapping[str, bool],
    ) -> str:
        """Bound a local manual demand by the selected mode, the period and current interlocks."""
        seconds(duration_s, "duration_s", minimum=1)
        number(duty, "duty", 0, 100)
        if not isinstance(groups, (tuple, list)) or any(not isinstance(group, str) or not group for group in groups):
            return "invalid_groups"
        if len(set(groups)) != len(groups):
            return "invalid_groups"
        self._advance_time(now)
        if (
            self._idle_state()[0] != "MANUAL" or self._manual_until is None or now >= self._manual_until
            or not self._can_write or self._reconciling or self._qualification_failed
        ):
            return "manual_unavailable"
        if duty == 0:
            self._stop("manual_stop")
            self._manual_request = None
            return "accepted"
        if self.active or self._period_blocked or not self._confirmed_off:
            return "manual_waiting_for_new_slot"
        if any(group not in self.valves or not permitted.get(group, False) for group in groups):
            return "group_not_permitted"
        selected = tuple(sorted(groups))
        unavailable = self._unavailable(selected)
        if unavailable is not None:
            return unavailable
        requested = min(self._requested(duty), duration_s)
        deadline = min(self._manual_until, self._period_end, now + duration_s)
        if min(requested, deadline - now - self.profile.electrical_delay_s) < self.profile.minimum_on_s:
            return "below_minimum_on"
        self._manual_request = _Request(selected, duty, "MANUAL", None, now, deadline, requested)
        self.adapter.log(now, "manual_accepted", groups=list(selected), duty=duty, execution_until=deadline)
        return "accepted"

    def seed_openings(self, openings: Mapping[str, float], now: int) -> None:
        """Transfer simulated residual opening at the point of virtual commissioning."""
        if not self._authorized or self._seeded or self._command_serial or not self._confirmed_off:
            raise ValueError("residual openings can only be seeded before virtual actuation")
        for group, opening in openings.items():
            if group not in self.valves:
                raise ValueError("unknown valve group")
            number(opening, "opening", 0, 1)
        self._advance_time(now)
        self._seeded = True
        for group, opening in openings.items():
            self.valves[group].opening = opening
            self.valves[group].opening_upper_bound = opening
            self.valves[group].motion_at = now

    def inject_transport(
        self, now: int, endpoint: str, *, drop_ack: bool | None = None,
        drop_electrical: bool | None = None, reject_attempts: int | None = None,
    ) -> None:
        self._advance_time(now)
        if self._authorized:
            normalized = endpoint if endpoint == PUMP or endpoint in self.adapter.channels else valve_endpoint(endpoint)
            self.adapter.inject(
                normalized, drop_ack=drop_ack, drop_electrical=drop_electrical, reject_attempts=reject_attempts
            )

    def report_external_change(self, now: int, endpoint: str, electrical_state: float) -> None:
        """Record a foreign change and limit corrections to conflicts before the latch."""
        self._advance_time(now)
        if not self._authorized:
            return
        normalized = endpoint if endpoint == PUMP or endpoint in self.adapter.channels else valve_endpoint(endpoint)
        conflict = self.adapter.observe(now, normalized, electrical_state)
        if not conflict:
            return
        while self._conflicts and now - self._conflicts[0] > 60:
            self._conflicts.popleft()
        self._conflicts.append(now)
        self.adapter.log(now, "actuator_conflict", endpoint=normalized, conflicts=len(self._conflicts))
        if len(self._conflicts) == 3:
            groups = () if normalized == PUMP else (normalized.removeprefix("valve:"),)
            self.set_fault(now, "external_conflict", groups=groups)
        elif not self._can_write:
            return
        elif normalized == PUMP and electrical_state != 0:
            self._stop("external_conflict", force=True)
        elif normalized == PUMP:
            self._stop("external_conflict")
        elif normalized.startswith("valve:"):
            self._period_blocked = True
            self._stop("external_conflict", force=True)

    def clock_jump(self, now: int, delta: int | float) -> None:
        """Discard wall-clock authorizations while retaining the monotonic period."""
        if type(delta) not in (int, float):
            raise ValueError("clock jump must be numeric")
        number(abs(delta), "clock jump", 0)
        self._advance_time(now)
        if abs(delta) > 30 and self._authorized:
            self._invalidate_flow_measurement(now)
            self._period_blocked = self._period_blocked or self.active or bool(self._prepared_groups)
            self._stop("clock_jump", invalidate=True)
            self.adapter.log(now, "clock_jump", delta_s=delta)

    def simulate_controller_outage(self, now: int) -> bool:
        """Simulate an outage from the last local tick to now against a configured cut-out."""
        seconds(now, "now", minimum=self.now)
        timeout = self.profile.watchdog_timeout_s
        if not self._authorized or not self.profile.watchdog_qualified or timeout is None:
            return False
        deadline = self.now + timeout
        if now < deadline:
            return False
        self._advance_time(deadline, detect_gap=False)
        self._invalidate_flow_measurement(deadline)
        self._advance_generation()
        self.adapter.watchdog_cut(deadline, self._owner)
        if self._confirmed_off:
            self._record_confirmed_off()
        self._finish_pulse("virtual_watchdog")
        self._pump_stop_at = None
        self._request = None
        self._period_blocked = True
        self._period.reason_code = "virtual_watchdog"
        self._reconciling = True
        self._advance_time(now, detect_gap=False)
        self._roll_period()
        self._change_state(*self._idle_state())
        return True

    def configure(
        self, now: int, profile: ActuationProfile, *, groups: Mapping[str, ValveProfile] | None = None,
        config_version: str | None = None,
    ) -> str:
        """Validate a full revision and stage it until its safe application point."""
        if not isinstance(profile, ActuationProfile):
            raise ValueError("invalid actuation profile")
        desired_groups = self.group_profiles if groups is None else dict(groups)
        self._validate_groups(desired_groups)
        version = self.config_version if config_version is None else config_version
        if not isinstance(version, str) or not version:
            raise ValueError("config_version is required")
        self._advance_time(now)
        if not self._authorized:
            return "owner_conflict"
        if profile == self.profile and desired_groups == self.group_profiles and version == self.config_version:
            self._pending_profile = None
            return "applied"
        changes_polarity = any(
            group in self.valves and valve.polarity != self.valves[group].profile.polarity
            for group, valve in desired_groups.items()
        )
        if profile.blocked_reason is None and (profile.mode != self.profile.mode or changes_polarity):
            trial = self._qualification_trace(profile, desired_groups)
            if not trial["all_passed"]:
                self.adapter.log(now, "profile_rejected", config_version=version, reason_code="qualification_failed")
                return "qualification_failed"
        structural = (
            profile.mode != self.profile.mode or desired_groups != self.group_profiles
            or profile.blocked_reason is not None or profile.no_flow_operation_allowed != self.profile.no_flow_operation_allowed
            or profile.minimum_flow != self.profile.minimum_flow or profile.bypass_flow != self.profile.bypass_flow
        )
        still_running = self.active or not self._confirmed_off
        previous_minimum = self._off_confirmed_at
        stop_eligible = now
        if structural and still_running and self.active and profile.blocked_reason is None:
            stop_eligible = max(now, self.pulse.pulse_started_at + self.profile.electrical_delay_s + self.profile.minimum_on_s)
        effective_at = stop_eligible if structural else self._period_end if still_running else now
        if previous_minimum is not None:
            effective_at = max(effective_at, previous_minimum + self.profile.minimum_off_s)
        self._pending_profile = _PendingProfile(profile, desired_groups, version, effective_at)
        self.adapter.log(now, "profile_staged", config_version=version, mode=profile.mode, effective_at=effective_at)
        return "applied" if self._apply_pending() else "pending"

    def _apply_pending(self) -> bool:
        pending = self._pending_profile
        if pending is None or self.now < pending.effective_at:
            return False
        if not self._confirmed_off or self.active:
            if self.active or self._pump.command_requested is None or self._pump.command_requested.target_state != 0:
                self._stop("profile_change", invalidate=True)
            if not self._confirmed_off:
                return False
        self._close_valves()
        if any(
            not self._valve_confirmed_closed(group)
            or valve.profile != pending.groups.get(group) and valve.capacity_upper_bound > 0
            for group, valve in self.valves.items()
        ):
            return False
        if self._off_confirmed_at is not None and self.now < self._off_confirmed_at + self.profile.minimum_off_s:
            return False
        old_profile = self.profile
        old_groups = self.group_profiles
        qualification = self._qualification_trace(pending.profile, pending.groups)
        if pending.profile.blocked_reason is None and (
            old_profile.mode != pending.profile.mode or any(
                group in old_groups and valve.polarity != old_groups[group].polarity
                for group, valve in pending.groups.items()
            )
        ) and not qualification["all_passed"]:
            self.adapter.log(self.now, "profile_rejected", config_version=pending.version, reason_code="qualification_failed")
            self._pending_profile = None
            return False
        self._advance_generation()
        timebase_changed = old_profile.mode != pending.profile.mode or old_profile.period_s != pending.profile.period_s
        if timebase_changed:
            self._report_period()
            self._period = _Period(self.now, pending.profile.period_s)
            self._period_blocked = False
        self.profile = pending.profile
        self._invalidate_flow_measurement(self.now)
        self._qualification = qualification
        self.config_version = pending.version
        for group in old_groups.keys() - pending.groups.keys():
            del self.adapter.channels[valve_endpoint(group)]
        self.valves = {
            group: _Valve(
                profile,
                opening=self.valves[group].opening if group in self.valves else 0,
                opening_lower_bound=self.valves[group].opening_lower_bound if old_groups.get(group) == profile else 0,
                opening_upper_bound=self.valves[group].opening_upper_bound if group in self.valves else 0,
                motion_at=self.valves[group].motion_at if group in self.valves else self.now,
                commanded_at=self.valves[group].commanded_at if group in self.valves else None,
            )
            for group, profile in pending.groups.items()
        }
        self._register_channels()
        for group, profile in pending.groups.items():
            previous = old_groups.get(group)
            if previous is not None and profile.polarity != previous.polarity:
                self._valve(group, False, force=True)
        self._pending_profile = None
        self.adapter.log(self.now, "profile_applied", config_version=self.config_version, mode=self.profile.mode)
        self._change_state(*self._idle_state())
        return True

    def _plan_rejected(self, reason: str) -> str:
        if self._authorized:
            self.adapter.log(self.now, "plan_rejected", reason_code=reason)
        return reason

    def submit_plan(self, now: int, plan: Mapping[str, Any], permitted: Mapping[str, bool]) -> str:
        """Accept only plans for this revision, clock, lease and allowed equipment."""
        self._advance_time(now)
        try:
            candidate = _Plan.parse(plan)
        except (KeyError, TypeError, ValueError):
            return self._plan_rejected("invalid_plan")
        if candidate.instance_id != self.instance_id:
            return self._plan_rejected("wrong_instance")
        if candidate.config_version != self.config_version:
            return self._plan_rejected("wrong_config_version")
        if candidate.generation != self.generation:
            return self._plan_rejected("stale_generation")
        if candidate.adaptive_start_fraction is not None and (
            self.profile.pump_start_strategy != "adaptive" or self.profile.mode != INTERNAL_PWM
        ):
            return self._plan_rejected("adaptive_strategy_unavailable")
        if not self._authorized or self._idle_state()[0] != "READY" or self._reconciling:
            return self._plan_rejected("actuation_blocked")
        if self._operating_state == "FALLBACK":
            return self._plan_rejected("fallback_only")
        self._plan_ids = {key: expiry for key, expiry in self._plan_ids.items() if expiry >= now}
        if candidate.plan_id in self._plan_ids:
            return self._plan_rejected("duplicate_plan")
        age = now - candidate.issued_at
        window = self.profile.acceptance_window_s
        if age < 0 or age > window or now >= candidate.valid_until or candidate.valid_until <= candidate.issued_at:
            return self._plan_rejected("plan_expired")
        if candidate.starts_at >= self._period_end + self.profile.period_s or (
            candidate.starts_at < self._period.start_at or candidate.starts_at + self.profile.execution_lease_s <= now
        ):
            return self._plan_rejected("invalid_plan_window")
        stamp = candidate.issued_at, candidate.revision
        if self._last_revision is not None and stamp <= self._last_revision:
            return self._plan_rejected("stale_revision")
        if len(self._plan_ids) >= 1024:
            return self._plan_rejected("plan_limit")
        if any(group not in self.valves or not permitted.get(group, False) for group in candidate.groups):
            return self._plan_rejected("group_not_permitted")
        if candidate.duty > 0:
            unavailable = self._unavailable(candidate.groups)
            if unavailable is not None:
                return self._plan_rejected(unavailable)
            if self._requested(candidate.duty) < self.profile.minimum_on_s:
                return self._plan_rejected("below_minimum_on")
            latest_start = self._plan_deadline(candidate) - self.profile.electrical_delay_s - self.profile.minimum_on_s
            if max(now, candidate.starts_at) > latest_start:
                return self._plan_rejected("insufficient_time")
        # A normal revision cannot revoke a committed handoff after its safe
        # electrical stopping point. Local safety events still stop at once.
        boundary = self._period_end
        if (
            self._request is not None and now >= boundary - self.profile.electrical_delay_s
            and self._control_handoff(self._request, self._plan, boundary)
            and not self._control_handoff(self._request, candidate, boundary)
        ):
            return self._plan_rejected("transition_committed")
        self._plan = candidate
        self._plan_accepted_at = now
        self._last_revision = stamp
        self._plan_ids[candidate.plan_id] = candidate.issued_at + window
        accepted = asdict(candidate) | {"groups": list(candidate.groups), "execution_until": self._plan_deadline(candidate)}
        self.adapter.log(now, "plan_accepted", **accepted)
        return "accepted"

    def _plan_deadline(self, plan: _Plan) -> int:
        start = self._period.start_at
        duration = self._period.duration
        period_end = start + ((plan.starts_at - start) // duration + 1) * duration
        return min(period_end, plan.starts_at + self.profile.execution_lease_s)

    def _unavailable(self, groups: tuple[str, ...]) -> str | None:
        if not groups:
            return "no_groups"
        if any(not self.valves[group].profile.command_qualified for group in groups):
            return "valve_unqualified"
        if not self.profile.no_flow_operation_allowed and not self._enough_flow(
            max(self._potential_flow(groups), self.profile.measured_flow_capacity)
        ):
            return "minimum_flow_unavailable"
        return None

    def _requested(self, duty: float) -> int:
        realized_period = self.profile.external_period_s if self.profile.mode == EXTERNAL_DUTY else None
        return int((realized_period or self.profile.period_s) * duty / 100)

    def _choose(self, permitted: Mapping[str, bool], demand: Mapping[str, bool]) -> _Request | None:
        if self._operating_state == "MANUAL":
            manual = self._manual_request
            if manual is not None and (self.now >= manual.deadline or
                any(not permitted.get(group, False) for group in manual.groups)
            ):
                self._manual_request = None
                return None
            return manual
        plan = self._plan
        if plan is not None and self.now >= self._plan_deadline(plan):
            self.adapter.log(self.now, "plan_ended", plan_id=plan.plan_id, reason_code="lease_or_period_end")
            self._plan = None
            self._plan_accepted_at = None
            plan = None
        if plan is not None:
            prepare = plan.starts_at if plan.prepare_at is None else plan.prepare_at
            if prepare <= self.now:
                if any(not permitted.get(group, False) for group in plan.groups):
                    self._period.reason_code = "group_not_permitted"
                    return None
                return _Request(
                    plan.groups, plan.duty, "CONTROL", plan.plan_id, plan.starts_at,
                    self._plan_deadline(plan), self._requested(plan.duty),
                    plan.adaptive_start_fraction,
                )
        if self._operating_state == "CONTROL":
            return None
        groups = tuple(group for group in self.valves if permitted.get(group, False) and demand.get(group, False))
        requested = self._requested(self.profile.duty)
        fallback_limit = self.profile.fallback_max_pulse_s
        if fallback_limit is not None and self.profile.mode == INTERNAL_PWM:
            requested = min(requested, fallback_limit)
        deadline = self._period_end if self.profile.mode == INTERNAL_PWM else 2**63 - 1
        return _Request(
            groups, self.profile.duty, "FALLBACK", None, self._period.start_at, deadline, requested,
        )

    def _report_period(self) -> None:
        if self._period.start_at < self.now:
            period = self._period
            self.adapter.log(
                self.now, "period_completed",
                start_at=period.start_at, end_at=min(self.now, period.start_at + period.duration),
                requested_duty=period.requested_duty,
                **self._period_measurements(period), reason_code=period.reason_code,
            )

    def _roll_period(self) -> bool:
        if self.now < self._period_end:
            return False
        self._report_period()
        elapsed = (self.now - self._period.start_at) // self._period.duration
        self._period = _Period(self._period.start_at + elapsed * self._period.duration, self._period.duration)
        self._period_blocked = False
        return True

    def _control_handoff(self, current: _Request, plan: _Plan | None, boundary: int) -> bool:
        return (
            self.profile.mode == INTERNAL_PWM and self._pending_profile is None
            and current.source == "CONTROL" and current.duty == 100
            and current.deadline == self._pump_stop_at == boundary
            and plan is not None and plan.plan_id != current.plan_id
            and plan.starts_at == boundary and plan.duty == 100 and plan.groups == current.groups
            and self._plan_deadline(plan) > boundary
        )

    def _continue_at_boundary(self, current: _Request, chosen: _Request | None) -> bool:
        return (
            chosen is not None
            and current.source == chosen.source and current.groups == chosen.groups
            and chosen.duty == 100 and current.duty == 100
            and self._pending_profile is None
            and (
                chosen.source == "FALLBACK" and chosen.requested_seconds == self.profile.period_s
                or chosen.source == "CONTROL" and self._control_handoff(current, self._plan, self._period.start_at)
            )
        )

    def _tick_running(self, chosen: _Request | None, boundary: bool) -> None:
        current = self._request
        if current is None:
            return
        if any(not self._permitted.get(group, False) for group in current.groups) or self.interlocked_groups:
            self._stop("target_limit")
            return
        passive = self._verified_passive_flow(current.groups)
        sample = self._flow_measurement
        # Reserve the full command window at the next tick, including transport retries.
        measured = self._measured_flow(sample, self.now, required_until=self.now + self.profile.latency_s + 1)
        if self._enough_flow(passive):
            self._flow_guaranteed_until = None
        elif not self.profile.no_flow_operation_allowed or self._flow_guaranteed_until is not None:
            if sample is None or not self._enough_flow(measured):
                self._stop("flow_path_lost", invalidate=True)
                return
            self._flow_guaranteed_until = sample.observed_at + self.profile.flow_measurement_max_age_s
        # The instrument can measure flow already included in passive capacity.
        verified = max(passive, measured)
        if self.profile.max_no_flow_s is not None and self.pump_on:
            if verified > 0:
                self._no_flow_since = None
            elif self._no_flow_since is None:
                self._no_flow_since = self._pump.effect_changed_at
            if self._no_flow_since is not None and (
                self.now + self.profile.electrical_delay_s >= self._no_flow_since + self.profile.max_no_flow_s
            ):
                self._stop("maximum_no_flow")
                return
        if self.profile.mode == EXTERNAL_DUTY and current.source == "FALLBACK" and (
            chosen is None or current.groups != chosen.groups or current.duty != chosen.duty
            or boundary and chosen.source != current.source
        ):
            self._stop("external_group_or_duty_changed")
            if chosen is not None and chosen.source == "FALLBACK":
                self._period_blocked = False
            return
        if boundary and chosen is not None and self._continue_at_boundary(current, chosen):
            self._request = chosen
            self._pump_stop_at = min(self._period_end, chosen.deadline)
            self._period.started = self._period_blocked = True
            self._period.requested_duty = chosen.duty
            self._period.reason_code = "continuous"
            if chosen.source == "CONTROL":
                self.adapter.log(
                    self.now, "pulse_continued", pulse_id=self.pulse.pulse_id, previous_plan_id=current.plan_id,
                    plan_id=chosen.plan_id, execution_until=chosen.deadline, groups=list(chosen.groups),
                )
            return
        deadline = min(current.deadline, self._pump_stop_at or current.deadline)
        continuous_candidate = (
            current.source == "FALLBACK" and current.duty == 100
            and current.requested_seconds == self.profile.period_s and self._pending_profile is None
        ) or self._control_handoff(current, self._plan, self._period_end)
        lead = 0 if continuous_candidate else self.profile.electrical_delay_s
        eligible = deadline - lead
        if self.now >= eligible:
            reason = "completed"
            if deadline == current.deadline:
                if current.source == "CONTROL":
                    reason = "lease_or_period_end"
                elif current.source == "MANUAL":
                    reason = "manual_limit"
                elif deadline - self.pulse.pulse_started_at - lead < current.requested_seconds:
                    reason = "period_limit"
            self._stop(reason)
        elif boundary:
            self._period.started = self._period_blocked = True
            self._period.requested_duty = current.duty
            self._period.reason_code = "continuous"

    def _prepare(self, chosen: _Request) -> bool:
        if not self._confirmed_off:
            self._period.reason_code = "awaiting_pump_off"
            return False
        if chosen.groups != self._prepared_groups or chosen.adaptive_start_fraction != self._prepared_start_fraction:
            remaining = max((self.valves[group].remaining_preparation(self.now) for group in chosen.groups), default=0)
            fraction = self.profile.fraction if chosen.adaptive_start_fraction is None else chosen.adaptive_start_fraction
            self._start_not_before = self.now + ceil(remaining * fraction)
            self._prepared_groups = chosen.groups
            self._prepared_start_fraction = chosen.adaptive_start_fraction
            self.adapter.log(
                self.now, "valves_prepared", groups=list(chosen.groups), strategy=self.profile.pump_start_strategy,
                remaining_readiness_s=remaining, start_not_before=self._start_not_before, start_fraction=fraction,
            )
        for group in self.valves:
            self._valve(group, group in chosen.groups, deadline=chosen.deadline)
        if any(
            valve.command != (group in chosen.groups)
            or (
                group not in chosen.groups and (
                    valve.capacity_upper_bound > 0 or not self._valve_confirmed_closed(group)
                )
            )
            for group, valve in self.valves.items()
        ):
            self._period.reason_code = "valve_transition_pending"
            return False
        return True

    def _start(self, chosen: _Request) -> None:
        self._period.requested_duty = chosen.duty
        self._change_state(chosen.source, {"CONTROL": "plan", "FALLBACK": "local_fallback", "MANUAL": "manual_request"}[
            chosen.source
        ], groups=chosen.groups)
        if chosen.duty == 0:
            self._stop("zero_duty")
            return
        external = self.profile.mode == EXTERNAL_DUTY
        cap = self.profile.fallback_max_pulse_s if chosen.source == "FALLBACK" else None
        if external and cap is not None:
            real_period = self.profile.external_period_s
            if real_period is None or real_period * chosen.duty / 100 > cap:
                self._stop("external_fallback_limit_unverified")
                return
        unavailable = self._unavailable(chosen.groups)
        if unavailable is not None or chosen.requested_seconds < self.profile.minimum_on_s:
            self._stop(unavailable or "below_minimum_on")
            return
        if chosen.source == "CONTROL" and chosen.start_at >= self._period_end:
            self._prepare(chosen)
            return
        if self._period_blocked:
            return
        if self._off_confirmed_at is not None and self.now < self._off_confirmed_at + self.profile.minimum_off_s:
            if self.profile.mode == INTERNAL_PWM and self._off_confirmed_at + self.profile.minimum_off_s > max(
                chosen.start_at, self._period.start_at
            ):
                self._period.reason_code = "minimum_off"
                self._period_blocked = True
                self._close_valves()
            return
        end = min(chosen.deadline, self._period_end) if self.profile.mode == INTERNAL_PWM else chosen.deadline
        if self.now + self.profile.electrical_delay_s + self.profile.minimum_on_s > end:
            self._stop("insufficient_time")
            return
        if not self._prepare(chosen):
            return
        if self.now < max(chosen.start_at, self._start_not_before or self.now):
            self._period.reason_code = "valve_preparation"
            return
        require_flow = not self.profile.no_flow_operation_allowed or (
            self.profile.max_no_flow_s is not None and self.profile.max_no_flow_s < max(
                self.profile.minimum_on_s, self.profile.electrical_delay_s + 1,
            )
        )
        start_deadline = end
        flow_guaranteed_until = None
        if require_flow and not self._enough_flow(self._verified_passive_flow(chosen.groups)):
            required_until = self.now + self.profile.measured_flow_start_window_s
            sample = self._flow_measurement
            if sample is None or not self._enough_flow(self._measured_flow(
                sample, self.now, required_until=required_until,
            )):
                self._period.reason_code = "awaiting_flow"
                return
            flow_guaranteed_until = sample.observed_at + self.profile.flow_measurement_max_age_s
            latest_start = flow_guaranteed_until - self.profile.latency_s - self.profile.minimum_on_s
            start_deadline = min(start_deadline, latest_start)
        if self.interlocked_groups:
            self._period.reason_code = "closing_blocked_valve"
            return

        if external:
            self._pump_stop_at = end
        else:
            self._pump_stop_at = min(end, self.now + self.profile.electrical_delay_s + chosen.requested_seconds)
        self._request = chosen
        self._flow_guaranteed_until = flow_guaranteed_until
        self.pulse = _Pulse(
            pulse_id=self.pulse.pulse_id + 1, pulse_started_at=self.now,
            pulse_requested_seconds=chosen.requested_seconds, source=chosen.source,
            plan_id=chosen.plan_id, requested_duty=chosen.duty, mode=self.profile.mode,
        )
        self.adapter.log(
            self.now, "pulse_started", pulse_id=self.pulse.pulse_id, requested_duty=chosen.duty,
            requested_seconds=chosen.requested_seconds, groups=list(chosen.groups), source=chosen.source,
            plan_id=chosen.plan_id, planned_stop_at=self._pump_stop_at if self._pump_stop_at < 2**63 - 1 else None,
        )
        self._period.started = self._period_blocked = True
        self._period.reason_code = "running"
        self._issue(PUMP, chosen.duty if external else 100, deadline=start_deadline)

    def _check_evidence(self) -> None:
        failed = [endpoint for endpoint, channel in self.adapter.channels.items() if channel.failure]
        if not failed or self._fault_latched is not None:
            return
        if PUMP in failed and self._pump.command_requested and self._pump.command_requested.target_state == 0:
            groups = self._affected_groups()
            self._fault_latched = "pump_off_unconfirmed"
            self._period_blocked = True
            self._stop(self._fault_latched, invalidate=True, reissue_off=False)
            self._change_state("FAULT", self._fault_latched, groups=groups)
            return
        groups = tuple(endpoint.removeprefix("valve:") for endpoint in failed if endpoint != PUMP)
        self.set_fault(self.now, "actuator_evidence_missing", groups=groups)
        self._fault_sources.discard("actuator_evidence_missing")

    def _warn_frost(self, frost: bool, reason: str | None = None) -> None:
        current = reason if frost else None
        if current is not None and current != self._frost_warning:
            self.adapter.log(self.now, "frost_unavailable", reason_code=current)
        self._frost_warning = current

    def step(
        self, now: int, permitted: Mapping[str, bool], demand: Mapping[str, bool], *, frost: bool = False,
    ) -> None:
        """Advance the virtual plant and apply one local scheduling decision."""
        self._advance_time(now)
        if not self._authorized:
            return
        if self._manual_until is not None and now >= self._manual_until:
            self._stop("manual_lease_ended")
            self._manual_until = None
            self._manual_request = None
            self._operating_state = "OFF"
            self.adapter.log(now, "manual_lease_ended")
        self._permitted = dict(permitted)
        self.interlocked_groups = {
            group for group, valve in self.valves.items()
            if valve.capacity_upper_bound > 0 and not permitted.get(group, False)
        }
        self._check_evidence()
        waiting_change = self._pending_profile is not None and now >= self._pending_profile.effective_at
        if waiting_change:
            self._apply_pending()
        boundary = self._roll_period()
        state, reason = self._idle_state()
        if state not in ("READY", "MANUAL") or self._reconciling or self._qualification_failed:
            if self._can_write and self.profile.commissioned:
                self._close_valves()
            if (state, reason) != (self._active_state, self._reason):
                self._change_state(state, reason)
            self._warn_frost(frost, reason)
            return
        if waiting_change and self._pending_profile is not None:
            self._change_state("READY", "profile_change_pending")
            return
        chosen = self._choose(permitted, demand)
        if self.active:
            self._tick_running(chosen, boundary)
            if self.active or not boundary:
                self._warn_frost(frost, None if self.pump_on else self._period.reason_code)
                return
        if chosen is None:
            self._close_valves()
            self._change_state(state, reason)
            return
        if self._period_blocked and self._request is None and not (
            chosen.source == "CONTROL" and chosen.start_at >= self._period_end
        ):
            self._close_valves()
            return
        self._start(chosen)
        self._warn_frost(frost, None if self.active else self._period.reason_code)

    def flows(
        self, circuit_groups: Mapping[str, str], circuit_weights: Mapping[str, float] | None = None,
    ) -> dict[str, float]:
        """Return synthetic flow shares. An unknown external PWM phase is averaged."""
        if not self.pump_on:
            return dict.fromkeys(circuit_groups, 0.0)
        capacities = {group: valve.capacity for group, valve in self.valves.items()}
        totals: dict[str, float] = {}
        weights = circuit_weights or {}
        for circuit, group in circuit_groups.items():
            weight = weights.get(circuit, 1)
            if circuit_weights is not None:
                number(weight, "circuit flow weight", 0)
            totals[group] = totals.get(group, 0) + weight
        circuit_flows = {
            circuit: capacities.get(group, 0.0) * weights.get(circuit, 1) / totals[group] if totals[group] else 0
            for circuit, group in circuit_groups.items()
        }
        total = max(1.0, sum(circuit_flows.values()))
        duty_factor = float(self._pump.effect or 0) / 100
        return {key: value * duty_factor / total for key, value in circuit_flows.items()}

    @property
    def is_controlled(self) -> bool:
        return bool(
            self._active_state == "CONTROL" and self._idle_state()[0] == "READY" and self._plan is not None
            and self._plan.starts_at <= self.now < self._plan_deadline(self._plan)
            and all(self._permitted.get(group, False) for group in self._plan.groups)
        )

    def qualify(
        self, now: int, *, profile: ActuationProfile | None = None, groups: Mapping[str, ValveProfile] | None = None,
    ) -> dict[str, Any]:
        """Run a dry commissioning trace using a separate copy of the active virtual transport."""
        self._advance_time(now)
        candidate = self.profile if profile is None else profile
        valves = self.group_profiles if groups is None else dict(groups)
        self._validate_groups(valves)
        report = self._qualification_trace(candidate, valves)
        if candidate == self.profile and valves == self.group_profiles:
            failed_before = self._qualification_failed
            if not report["all_passed"] and (self.active or not self._confirmed_off or self._prepared_groups):
                self._stop("qualification_failed", invalidate=True)
                self._period_blocked = True
            self._qualification = report
            if failed_before or not report["all_passed"]:
                self._change_state(*self._idle_state())
        return deepcopy(report)

    def _qualification_trace(
        self, candidate: ActuationProfile, valves: Mapping[str, ValveProfile],
    ) -> dict[str, Any]:
        exercise = VirtualActuatorAdapter()
        owner = object()
        exercise.claim(owner)
        checks: list[dict[str, Any]] = []
        cursor = 0

        def add_check(check: str, passed: bool, **observed: Any) -> None:
            checks.append({"id": check, "passed": passed, **observed})

        def register(endpoint: str, initial: float, ack_delay: int, electrical_delay: int) -> None:
            exercise.add(endpoint, initial, ack_delay, electrical_delay, cursor)
            if endpoint in self.adapter.channels:
                original = self.adapter.channels[endpoint]
                exercise.inject(
                    endpoint, drop_ack=original.drop_ack, drop_electrical=original.drop_electrical,
                    reject_attempts=original.reject_attempts,
                )

        def verify(check: str, endpoint: str, state: float, **observed: Any) -> None:
            nonlocal cursor
            deadline = cursor + candidate.latency_s
            command = Command(f"qualify:{cursor}", exercise.generation, deadline, state)
            exercise.request(cursor, owner, endpoint, command)
            channel = exercise.channels[endpoint]
            initial = cursor
            while not channel.completed and cursor < deadline:
                cursor = min([
                    deadline, *(at for at in (
                        channel.next_attempt_at, channel.acknowledge_at, channel.electrical_at
                    ) if at is not None and at > cursor),
                ])
                exercise.tick(cursor)
            passed = channel.completed and channel.electrical_state == state
            add_check(check, passed, endpoint=endpoint, target_state=state, electrical_state=channel.electrical_state,
                      latency_s=cursor - initial, **observed)
            cursor += 1

        register(PUMP, 0, candidate.ack_delay_s, candidate.electrical_delay_s)
        verify("pump_off", PUMP, 0)
        duty = 100 if candidate.mode == INTERNAL_PWM else 40
        verify("pump_on" if duty == 100 else "pump_external_duty", PUMP, duty)
        verify("pump_stop", PUMP, 0)
        for group, valve in valves.items():
            endpoint = valve_endpoint(group)
            register(endpoint, valve.electrical(False), valve.ack_delay_s, valve.electrical_delay_s)
            verify("valve_logical_100", endpoint, valve.electrical(True), polarity=valve.polarity, logical_state=100)
            verify("valve_logical_0", endpoint, valve.electrical(False), polarity=valve.polarity, logical_state=0)
            add_check("valve_profile", valve.command_qualified, endpoint=endpoint, polarity=valve.polarity,
                      fallback_fields=valve.default_times, upper_readiness_s=valve.upper_readiness_s,
                      upper_closing_s=valve.upper_closing_s)
        capacity = candidate.bypass_flow + sum(v.weight for v in valves.values() if v.flow_qualified)
        available = max(capacity, candidate.measured_flow_capacity)
        add_check("hydraulic_path", candidate.no_flow_operation_allowed or (
            available > 0 and available >= candidate.minimum_flow
        ), qualified_path_capacity=capacity, qualified_measurement_capacity=candidate.measured_flow_capacity,
                  no_flow_operation_allowed=candidate.no_flow_operation_allowed)
        add_check("pump_shutdown_behavior", candidate.shutdown_behavior == "confirmed_stop",
                  behavior=candidate.shutdown_behavior)
        add_check("period_minimum_times", candidate.period_s >= candidate.minimum_on_s + candidate.minimum_off_s,
                  period_s=candidate.period_s, minimum_on_s=candidate.minimum_on_s, minimum_off_s=candidate.minimum_off_s)
        for check, evidence in (
            ("safety_profile", candidate.safety_qualified),
            ("rest_pwm_excluded", candidate.mode != INTERNAL_PWM or candidate.rest_pwm_excluded),
            ("legacy_controller_inactive", not candidate.legacy_controller_active),
            ("mode_endpoint_qualified", candidate.internal_endpoints_qualified if candidate.mode == INTERNAL_PWM
             else candidate.external_off_qualified),
        ):
            add_check(check, evidence)
        add_check("watchdog", candidate.mode != INTERNAL_PWM or (
            candidate.watchdog_qualified and candidate.watchdog_timeout_s is not None
        ),
                  watchdog_timeout_s=candidate.watchdog_timeout_s)
        return {
            "scope": "virtual", "at": self.now, "all_passed": bool(checks) and all(check["passed"] for check in checks),
            "checks": checks,
        }

    def _channel_status(self, endpoint: str) -> dict[str, Any]:
        channel = self.adapter.channels[endpoint]
        return {
            f"command_{name}": None if (command := getattr(channel, f"command_{name}")) is None else asdict(command)
            for name in ("requested", "acknowledged")
        } | {
            "electrical_state": channel.electrical_state,
            "electrical_observed_for": channel.electrical_observed_for,
            "failure": channel.failure,
            "attempts": channel.attempts,
        }

    def _pulse_summary(self) -> dict[str, Any]:
        pulse = self.pulse
        external = pulse.mode == EXTERNAL_DUTY
        return asdict(pulse) | {
            "active_plan_id": self._request.plan_id if self._request is not None else None,
            "pulse_elapsed_seconds": None if external else pulse.pulse_elapsed_seconds,
            "release_elapsed_seconds": pulse.pulse_elapsed_seconds if external else None,
            "useful_flow_seconds": None if external else pulse.useful_flow_seconds,
            "flow_path_available_seconds": pulse.useful_flow_seconds,
            "estimated_useful_flow_seconds": pulse.flow_duty_seconds,
        }

    def _period_measurements(self, period: _Period) -> dict[str, Any]:
        external = self.profile.mode == EXTERNAL_DUTY
        return {
            "actual_pump_seconds": None if external else period.actual_pump_seconds,
            "actual_duty": None if external else period.actual_pump_seconds * 100 / period.duration,
            "release_elapsed_seconds": period.actual_pump_seconds if external else None,
            "useful_flow_seconds": None if external else period.useful_flow_seconds,
            "flow_path_available_seconds": period.useful_flow_seconds,
            "estimated_useful_flow_seconds": period.flow_duty_seconds,
            "useful_flow_estimated": True,
        }

    def snapshot(self) -> dict[str, Any]:
        """Expose current evidence and the bounded journal in JSON-ready form."""
        external = self.profile.mode == EXTERNAL_DUTY
        return {
            "state": self._active_state, "reason_code": self._reason, "transition_at": self._transition_at,
            "state_groups": list(self._state_groups), "state_objects": self._affected_objects(self._state_groups),
            "operating_state": self._operating_state, "generation": self.generation, "instance_id": self.instance_id,
            "manual_until": self._manual_until,
            "manual_request": None if self._manual_request is None else asdict(self._manual_request) | {
                "groups": list(self._manual_request.groups),
            },
            "config_version": self.config_version, "authorized": self._can_write and not self._qualification_failed,
            "profile": asdict(self.profile),
            "flow_measurement": None if self._flow_measurement is None else asdict(self._flow_measurement) | {
                "lower_bound": self._measured_flow(self._flow_measurement, self.now, required_until=self.now),
            },
            "pending_profile": asdict(self._pending_profile.profile) if self._pending_profile is not None else None,
            "period_start": self._period.start_at, "period_end": self._period_end,
            "period": asdict(self._period) | self._period_measurements(self._period),
            "external_phase": "unknown" if external else None,
            "external_period_s": self.profile.external_period_s if external else None,
            "external_period_confirmed": external and self.profile.external_period_s == self.profile.period_s,
            "external_period_status": (
                "unknown" if self.profile.external_period_s is None else
                "confirmed" if self.profile.external_period_s == self.profile.period_s else "observed_mismatch"
            ) if external else None,
            "plan": None if self._plan is None else asdict(self._plan) | {
                "groups": list(self._plan.groups), "accepted_at": self._plan_accepted_at,
                "execution_until": self._plan_deadline(self._plan),
            },
            "pump": self._channel_status(PUMP) | {
                "hydraulic_state_estimated": {
                    "running": None if external else bool(self._pump.electrical_state)
                    if self._pump.electrical_state is not None else None,
                    "flow": sum(self.flows({group: group for group in self.valves}).values()),
                    "mode": "duty_average" if external else "simulated",
                },
                "off_confirmed": self._confirmed_off,
            },
            "valves": {
                group: self._channel_status(valve_endpoint(group)) | {
                    "logical_command": 100 if valve.command else 0,
                    "mechanical_feedback": (
                        {"source": "virtual_position_sensor", "opening": valve.opening, "observed_at": self.now}
                        if valve.profile.mechanical_feedback == "position" else None
                    ),
                    "hydraulic_state_estimated": {
                        "opening": valve.opening, "capacity": valve.capacity,
                        "opening_lower_bound": valve.opening_lower_bound,
                        "capacity_lower_bound": valve.capacity_lower_bound,
                        "opening_upper_bound": valve.opening_upper_bound,
                        "capacity_upper_bound": valve.capacity_upper_bound,
                        "flow_path_qualified": valve.profile.flow_qualified and self._valve_confirmed_open(group),
                    },
                    "profile": asdict(valve.profile), "fallback_fields": valve.profile.default_times,
                    "upper_readiness_s": valve.profile.upper_readiness_s,
                    "upper_closing_s": valve.profile.upper_closing_s,
                    "remaining_readiness_s": valve.remaining_preparation(self.now),
                }
                for group, valve in self.valves.items() if valve_endpoint(group) in self.adapter.channels
            },
            "pulse": self._pulse_summary(), "interlocked_groups": sorted(self.interlocked_groups),
            "reconcile_required": self._reconciling, "active_faults": sorted(self._fault_sources),
            "frost_warning": self._frost_warning,
            "qualification": deepcopy(self._qualification),
            "journal": deepcopy(list(self.adapter.journal)) if self._authorized else [],
        }

    def serialize(self) -> dict[str, Any]:
        """Checkpoint the bounded evidence, deadlines, sequence and virtual state."""
        if not self._authorized:
            raise ValueError("unowned adapter state cannot be checkpointed by this instance")
        return {
            "version": 1, "now": self.now, "instance_id": self.instance_id, "config_version": self.config_version,
            "profile": asdict(self.profile), "valves": {group: asdict(valve) for group, valve in self.valves.items()},
            "adapter": self.adapter.serialize(), "pulse": asdict(self.pulse), "period": asdict(self._period),
            "pending_profile": None if self._pending_profile is None else asdict(self._pending_profile),
            "plan": None if self._plan is None else asdict(self._plan) | {"groups": list(self._plan.groups)},
            "request": None if self._request is None else asdict(self._request) | {"groups": list(self._request.groups)},
            "manual_request": None if self._manual_request is None else asdict(self._manual_request) | {
                "groups": list(self._manual_request.groups)
            },
            "operating_state": self._operating_state, "active_state": self._active_state, "reason": self._reason,
            "transition_at": self._transition_at, "state_groups": list(self._state_groups),
            "qualify": deepcopy(self._qualification),
            "plan_ids": dict(self._plan_ids), "fault_sources": sorted(self._fault_sources),
            "interlocked_groups": sorted(self.interlocked_groups), "conflicts": list(self._conflicts),
            "prepared_groups": list(self._prepared_groups),
            "stopping_groups": list(self._stopping_groups),
            "prepared_start_fraction": self._prepared_start_fraction,
            "flow_measurement": None if self._flow_measurement is None else asdict(self._flow_measurement),
            "flow_measured_after": self._flow_measured_after,
            "flow_guaranteed_until": self._flow_guaranteed_until,
            "last_revision": None if self._last_revision is None else list(self._last_revision),
            "permitted": dict(self._permitted), **{
                field: getattr(self, f"_{field}") for field in (
                    "plan_accepted_at", "period_blocked", "start_not_before", "pump_stop_at", "off_confirmed_at",
                    "no_flow_since", "fault_latched", "reconciling", "command_serial", "pending_pulse_end",
                    "seeded", "frost_warning", "manual_until",
                )
            },
        }

    @classmethod
    def restore(cls, payload: dict[str, Any], *, now: int | None = None, restart: bool = True) -> Sequencer:
        """Replay a checkpoint exactly or enter safe reconciliation after restart."""
        if not isinstance(payload, dict) or type(payload.get("version")) is not int or payload["version"] != 1:
            raise ValueError("unsupported actuation checkpoint")
        try:
            now = payload["now"] if now is None else now
            seconds(now, "restore time", minimum=payload["now"])
            if not restart and now != payload["now"]:
                raise ValueError("exact replay requires the checkpoint's time")
            profile = ActuationProfile(**payload["profile"])
            valves = {}
            for group, record in payload["valves"].items():
                previously_moved = record["commanded_at"] is not None or record["opening"] > 0 or record["moving_to_open"]
                restored = {"opening_upper_bound": float(previously_moved)} | record
                restored["profile"] = ValveProfile(**record["profile"])
                valves[group] = _Valve(**restored)
            restored_adapter = VirtualActuatorAdapter.restore(payload["adapter"])
            original_journal = restored_adapter.journal.copy()
            result = cls(
                profile, {group: valve.profile for group, valve in valves.items()}, instance_id=payload["instance_id"],
                config_version=payload["config_version"], now=payload["now"],
                adapter=restored_adapter,
            )
            restored_adapter.journal = original_journal
            result.valves = valves
            result.pulse = _Pulse(**payload["pulse"])
            result._period = _Period(**payload["period"])
            if result._period.duration != profile.period_s or result._period.start_at > result.now:
                raise ValueError("invalid actuation period")
            result._plan = None if payload["plan"] is None else _Plan.parse(payload["plan"])
            request = payload["request"]
            result._request = None if request is None else _Request(**(request | {"groups": tuple(request["groups"])}))
            manual = payload["manual_request"]
            result._manual_request = None if manual is None else _Request(**(manual | {"groups": tuple(manual["groups"])}))
            pending = payload["pending_profile"]
            if pending is not None:
                result._pending_profile = _PendingProfile(
                    ActuationProfile(**pending["profile"]),
                    {group: ValveProfile(**valve) for group, valve in pending["groups"].items()},
                    pending["version"], pending["effective_at"],
                )
            for field in (
                "operating_state", "active_state", "reason", "transition_at", "plan_accepted_at", "period_blocked",
                "start_not_before", "pump_stop_at", "off_confirmed_at", "no_flow_since", "fault_latched",
                "reconciling", "command_serial", "pending_pulse_end", "seeded", "frost_warning", "manual_until",
            ):
                setattr(result, f"_{field}", payload[field])
            result._qualification = payload["qualify"]
            result._plan_ids = dict(payload["plan_ids"])
            result._fault_sources = set(payload["fault_sources"])
            result.interlocked_groups = set(payload["interlocked_groups"])
            result._conflicts = deque(payload["conflicts"], maxlen=3)
            result._prepared_groups = tuple(payload["prepared_groups"])
            result._state_groups = tuple(payload.get("state_groups", result._prepared_groups))
            result._stopping_groups = tuple(payload.get(
                "stopping_groups", () if result._confirmed_off else result._state_groups,
            ))
            result._prepared_start_fraction = payload.get("prepared_start_fraction")
            sample = payload.get("flow_measurement")
            result._flow_measurement = None if sample is None else FlowMeasurement(**sample)
            result._flow_measured_after = payload.get("flow_measured_after", -1)
            result._flow_guaranteed_until = payload.get("flow_guaranteed_until")
            if result._flow_guaranteed_until is not None:
                seconds(result._flow_guaranteed_until, "flow guarantee deadline")
            if (
                type(result._flow_measured_after) is not int or not -1 <= result._flow_measured_after <= result.now
                or result._flow_measurement is not None and (
                    result._flow_measurement.observed_at != result._flow_measured_after
                    or result._flow_measurement.source != result.profile.flow_measurement_source
                )
            ):
                raise ValueError("invalid virtual flow checkpoint")
            result._last_revision = None if payload["last_revision"] is None else tuple(payload["last_revision"])
            result._permitted = dict(payload["permitted"])
        except (KeyError, AttributeError, TypeError) as error:
            raise ValueError("invalid actuation checkpoint") from error
        if restart:
            groups = tuple(sorted(set(result._state_groups) | set(result._affected_groups())))
            result.now = now
            result._invalidate_flow_measurement(now)
            result._reconciling = result._can_write and (
                not result._qualification_failed or not result._confirmed_off
            )
            result._period_blocked = result._period_blocked or result.active or bool(result._prepared_groups)
            result._stop("restart", invalidate=True, force=result._reconciling)
            result._roll_period()
            result._change_state(*result._idle_state(), groups=groups)
        return result
