"""Replay M3 actuator commands and M4 temperatures on detached candidate states."""
from __future__ import annotations

from bisect import bisect_left
from collections.abc import Mapping
from dataclasses import dataclass, field
from hashlib import sha256
from math import fsum, nextafter, sqrt

from .actuation import Sequencer
from .actuation_adapter import valve_endpoint
from .planner_timeline import Timeline
from .planner_types import Budget, PlannerInput
from .thermal_model import ThermalModel, ThermalState
from .thermal_water import ThermalControls

FLOW_INTERVAL_S = 30
REST_INTERVAL_S = 60
DISPLAY_INTERVAL_S = 300
OFF = ThermalControls(source="no_additional_heat")


@dataclass(frozen=True)
class Pulse:
    period_at: int
    starts_at: int
    prepare_at: int
    groups: tuple[str, ...] = ()
    seconds: int = 0
    strategy: str = "pump_off"
    fraction: float | None = None

    @property
    def key(self) -> tuple:
        return self.groups, self.starts_at, self.prepare_at, self.seconds, self.strategy


@dataclass(frozen=True)
class ControlSpan:
    start: int
    end: int
    controls: ThermalControls


@dataclass(frozen=True)
class Replay:
    first_plan: dict | None
    steps: tuple[dict, ...]
    spans: tuple[ControlSpan, ...]
    pump_seconds: int
    valve_energized_seconds: int
    switches: int
    reason: str | None = None


@dataclass(frozen=True)
class ThermalPoint:
    at: int
    state: ThermalState
    uncertainty: float
    observation_uncertainty: Mapping[str, float] = field(default_factory=dict)
    heating_uncertainty: Mapping[str, float] = field(default_factory=dict)

    def margin(self, room: str) -> float:
        return max(self.uncertainty, self.observation_uncertainty.get(room, 0.0),
                   self.heating_uncertainty.get(room, 0.0))


@dataclass(frozen=True)
class Trajectory:
    points: tuple[ThermalPoint, ...]
    heat: float
    unit: str
    increments: tuple[tuple[int, int, float], ...]
    influenced_rooms: frozenset[str] | None = None

    def point_at(self, second: int) -> ThermalPoint:
        index = bisect_left(self.points, second, key=lambda point: point.at)
        return self.points[min(index, len(self.points) - 1)]

    def air_at(self, second: int, room: str) -> float:
        index = bisect_left(self.points, second, key=lambda point: point.at)
        right = self.points[min(index, len(self.points) - 1)]
        if right.at == second or index == 0:
            return right.state.air_c[room]
        left = self.points[index - 1]
        span = right.at - left.at
        factor = (second - left.at) / span if span > 0 else 0.0
        return left.state.air_c[room] + factor * (right.state.air_c[room] - left.state.air_c[room])

    def upper_at(self, second: int, room: str, *, matched_baseline: bool = False) -> float:
        index = bisect_left(self.points, second, key=lambda point: point.at)
        point = self.points[min(index, len(self.points) - 1)]
        if matched_baseline and index > 0 and point.at > second:
            point = self.points[index - 1]
        return self.air_at(second, room) + point.margin(room)


def pulse_duty(seconds: int, period: int) -> float:
    """Encode an integer duration that decodes identically in M3."""
    duty = seconds * 100.0 / period
    return nextafter(duty, 100.0) if int(period * duty / 100) < seconds else duty


def _wire_plan(seq: Sequencer, pulse: Pulse, issue: int, revision: int) -> dict:
    key = repr((seq.instance_id, seq.config_version, seq.generation, issue, revision, pulse.key))
    result = {
        "plan_id": "m6-" + sha256(key.encode()).hexdigest()[:20],
        "instance_id": seq.instance_id,
        "config_version": seq.config_version,
        "generation": seq.generation,
        "issued_at": issue,
        "valid_until": issue + min(300, seq.profile.acceptance_window_s + 1),
        "starts_at": pulse.starts_at,
        "prepare_at": pulse.prepare_at,
        "revision": revision,
        "duty": pulse_duty(pulse.seconds, seq.profile.period_s),
        "groups": list(pulse.groups),
    }
    if pulse.fraction is not None:
        result["adaptive_start_fraction"] = pulse.fraction
    return result


def _step_record(pulse, profile, timeline, wire, realized, first_heat, position, groups, pump_edges):
    if pulse.seconds == 0:
        reason = "pump_off"
    elif realized == pulse.seconds:
        reason = "validated_binary_pulse"
    else:
        reason = "pulse_not_realized"
    logical_targets = [
        {"actuator_id": valve_endpoint(group), "target_state": "open" if group in pulse.groups else "closed",
         "at": timeline.iso(pulse.prepare_at)}
        for group in groups
    ]
    logical_targets.extend(
        {"actuator_id": "pump", "target_state": "on" if on else "off", "at": timeline.iso(second)}
        for second, on in (pump_edges or ((pulse.starts_at, bool(pulse.seconds)),))
    )
    return {
        "period_at": timeline.iso(pulse.period_at),
        "earliest": timeline.iso(pulse.starts_at),
        "latest": timeline.iso(min(
            pulse.period_at + profile.period_s, pulse.starts_at + profile.execution_lease_s,
        ) - profile.electrical_delay_s - (profile.minimum_on_s if pulse.seconds else 0)),
        "prepared_at": timeline.iso(pulse.prepare_at),
        "first_heat_at": timeline.iso(first_heat) if first_heat is not None else None,
        "groups": list(pulse.groups),
        "requested_duty": wire["duty"],
        "feasible_duty": pulse_duty(realized, profile.period_s),
        "requested_seconds": pulse.seconds,
        "realized_seconds": realized,
        "strategy": pulse.strategy,
        "reason": reason,
        "logical_targets": logical_targets,
        "observed_virtual_pump_edges": [
            {"at": timeline.iso(second), "target_state": "on" if on else "off"} for second, on in pump_edges
        ],
        "prerequisites": [
            "local_m3_permission", "same_m3_configuration_and_generation",
            "local_minimum_times", "no_flow_limit" if profile.no_flow_operation_allowed else "verified_flow",
        ],
        "first_sequence": position == 0,
    }


def replay(
    source: PlannerInput, timeline: Timeline, checkpoint: dict, pulses: tuple[Pulse, ...],
    hydraulic_end: int, budget: Budget, *, passive: bool = False,
) -> Replay:
    """Realize the exact integer pump command and approximate moving-valve flow over short spans."""
    seq = Sequencer.restore(checkpoint, restart=False)
    initial = seq.now
    demand = dict.fromkeys(source.permitted, False)
    last_revision = checkpoint["last_revision"]
    revision = last_revision[1] + 1 if last_revision is not None and last_revision[0] == initial else 0
    scheduled = {initial: (0, pulses[0])} if pulses else {}
    for position, pulse in enumerate(pulses[1:], 1):
        issue = max(initial + 1, pulse.prepare_at)
        if issue in scheduled:
            return Replay(None, (), (), 0, 0, 0, "conflicting_issue_instants")
        scheduled[issue] = position, pulse
    wire_plans: list[dict] = []
    first_heat: dict[str, int] = {}
    pump_edges: dict[str, list[tuple[int, bool]]] = {}
    counts: dict[str, int] = {}
    spans: list[ControlSpan] = []
    start = initial
    pond = dict.fromkeys(source.circuit_groups, 0.0)
    previous_on = seq.pump_on
    previous_pump_plan = seq.pulse.plan_id
    pump_seconds = valve_seconds = switches = 0
    valves = tuple(seq.adapter.channels[valve_endpoint(group)] for group in seq.valves)
    previous_electric = tuple(channel.effect for channel in valves)
    reason = None
    first_plan = None
    next_edge = timeline.edge_after(initial, hydraulic_end)

    def append(until: int) -> None:
        nonlocal start
        if until > start:
            controls = ThermalControls(
                pump_on=previous_on,
                effective_flow={circuit: flow / (until - start) for circuit, flow in pond.items()} if previous_on else {},
                source="synthetic_m3_flow", uncertainty_fraction=0.1 if previous_on else 0.0,
            )
            spans.append(ControlSpan(start, until, controls))
            start = until
            for circuit in pond:
                pond[circuit] = 0.0

    second = initial
    while second < hydraulic_end:
        if (second - initial) % FLOW_INTERVAL_S == 0 or second in scheduled:
            budget.check()
        if second in scheduled:
            position, pulse = scheduled[second]
            wire = _wire_plan(seq, pulse, second, revision)
            status = seq.submit_plan(second, wire, source.permitted)
            if status != "accepted":
                if not passive:
                    return Replay(None, (), (), 0, 0, 0, status)
                reason = status
            elif position == 0:
                first_plan = wire
            wire_plans.append(wire)
        if second > initial:
            seq.step(second, source.permitted, demand)
        on = seq.pump_on
        if on != previous_on:
            owner_plan = seq.pulse.plan_id if on else previous_pump_plan
            if owner_plan:
                pump_edges.setdefault(owner_plan, []).append((second, on))
        if on:
            previous_pump_plan = seq.pulse.plan_id
        interval_s = FLOW_INTERVAL_S if previous_on else REST_INTERVAL_S
        if on != previous_on or second - start >= interval_s or second == next_edge:
            append(second)
        if second == next_edge:
            next_edge = timeline.edge_after(second, hydraulic_end)
        switches += on != previous_on
        previous_on = on
        electrical = tuple(channel.effect for channel in valves)
        switches += sum(value != old for value, old in zip(electrical, previous_electric, strict=True))
        valve_seconds += sum(value == 100 for value in electrical)
        previous_electric = electrical
        if on:
            pump_seconds += 1
            plan_id = seq.pulse.plan_id
            if plan_id:
                counts[plan_id] = 1 + counts.get(plan_id, 0)
            for circuit, flow in seq.flows(source.circuit_groups).items():
                pond[circuit] += flow
                if flow > 0 and plan_id:
                    first_heat.setdefault(plan_id, second)
        if seq.fault_active and not passive:
            return Replay(None, (), (), 0, 0, 0, "sequencer_fault")
        # A detached M3 clock may jump over standstill only after all issued effects
        # are settled and no preparation, period boundary or command is due.
        following = second + 1
        if not on and not seq.active and seq.confirmed_off and not seq._prepared_groups and all(
            channel.command_requested is None or channel.completed for channel in seq.adapter.channels.values()
        ):
            request = seq._plan
            prepare_at = request.prepare_at if request and request.prepare_at is not None else (
                request.starts_at if request else hydraulic_end
            )
            quiet_until = min(
                hydraulic_end, next_edge, seq._period_end,
                *(item for item in (*scheduled, prepare_at) if item > second),
            )
            if quiet_until > following:
                # Valve energization is constant across the skipped seconds.
                valve_seconds += sum(value == 100 for value in electrical) * (quiet_until - following)
                following = quiet_until
        second = following
    append(hydraulic_end)
    if seq.pump_on or not seq.confirmed_off:
        return Replay(None, (), (), 0, 0, 0, "pump_standstill_unconfirmed")
    result = tuple(
        _step_record(pulse, seq.profile, timeline, wire, counts.get(wire["plan_id"], 0),
                     first_heat.get(wire["plan_id"]), position, seq.valves, pump_edges.get(wire["plan_id"], ()))
        for position, (pulse, wire) in enumerate(zip(pulses, wire_plans, strict=True))
    )
    if not passive:
        for index, (pulse, step) in enumerate(zip(pulses, result, strict=True)):
            if not pulse.seconds:
                continue
            realized = step["realized_seconds"]
            if realized != pulse.seconds:
                next_on = index + 1 < len(pulses) and pulses[index + 1].groups == pulse.groups
                # A continuous 100% handoff preserves M3's pulse ID. Such a candidate must
                # be proved explicitly before assigning the elapsed seconds to another request.
                reason = "continuous_handoff_unresolved" if next_on and realized > pulse.seconds else "pulse_not_realized"
                return Replay(None, result, tuple(spans), pump_seconds, valve_seconds, switches, reason)
    return Replay(first_plan, result, tuple(spans), pump_seconds, valve_seconds, switches, reason)


def _heat_rooms(model: ThermalModel, inputs) -> dict[str, frozenset[str]]:
    links = [(link.room_a, link.room_b) for link in model.links if link.adjacency == "connected"]
    rooms = set(model.room_ids)
    links += [(flow.source, flow.target) for disturbance in inputs for flow in disturbance.air_flows
              if {flow.source, flow.target} <= rooms]
    floors = {floor.id: floor.room_id for floor in model.floors}
    result = {}
    for circuit in model.circuits:
        members = {floors[floor] for floor, share in circuit.floor_shares if share > 0}
        while True:
            expanded = members | {node for left, right in links if left in members or right in members
                                  for node in (left, right)}
            if expanded == members:
                break
            members = expanded
        result[circuit.id] = frozenset(members)
    return result


def simulate(
    model: ThermalModel, state: ThermalState, timeline: Timeline, spans: tuple[ControlSpan, ...],
    end: int, checkpoints: tuple[int, ...], budget: Budget, *, upper: bool = False, demand: bool = False,
) -> Trajectory:
    now = timeline.origin
    disturbance = timeline.inputs(now, upper=upper, demand=demand)
    initial_diagnostics = model.advance(state, 0, OFF, disturbance).diagnostics
    uncertainty = max(model.measurement_uncertainty_k, initial_diagnostics.process_uncertainty_k)
    points = [ThermalPoint(now, state, uncertainty, timeline.air_uncertainty_k)]
    increments = []
    heat = 0.0
    unit = "kWh_thermal_model" if model.energy_anchor else "K_floor_effect"
    control_index = event_index = 0
    heating_uncertainty: dict[str, float] = {}
    destinations = None
    while now < end:
        budget.check()
        while control_index < len(spans) and spans[control_index].end <= now:
            control_index += 1
        span = spans[control_index] if control_index < len(spans) else None
        while event_index < len(checkpoints) and checkpoints[event_index] <= now:
            event_index += 1
        event = checkpoints[event_index] if event_index < len(checkpoints) else end
        stop = timeline.edge_after(now, min(end, event, now + REST_INTERVAL_S, span.end if span else end))
        controls = span.controls if span is not None else OFF
        disturbance = timeline.inputs(now, upper=upper, demand=demand)
        result = model.advance(state, stop - now, controls, disturbance)
        state = result.state
        diagnostics = result.diagnostics
        raw_variance = diagnostics.process_uncertainty_k ** 2
        if controls.pump_on:
            active = [circuit for circuit in model.circuits if diagnostics.effective_flow[circuit.id] > 0]
            valve_variance = controls.uncertainty_fraction ** 2
            route_variance = {
                circuit.id: circuit.route_uncertainty_fraction ** 2 if circuit.route_source != "configured" else 0.0
                for circuit in active
            }
            raw_variance -= valve_variance + fsum(route_variance.values())
            if active:
                if destinations is None:
                    inputs = timeline.conservative if upper else timeline.demand if demand else timeline.nominal
                    destinations = _heat_rooms(model, inputs)
                heating_uncertainty = heating_uncertainty.copy()
                for room in model.room_ids:
                    influencing = [circuit.id for circuit in active if room in destinations[circuit.id]]
                    if influencing:
                        variance = max(0.0, raw_variance) + valve_variance + fsum(route_variance[c] for c in influencing)
                        heating_uncertainty[room] = max(heating_uncertainty.get(room, 0.0), sqrt(variance))
        uncertainty = max(uncertainty, sqrt(max(0.0, raw_variance)))
        points.append(ThermalPoint(stop, state, uncertainty, timeline.air_uncertainty_k, heating_uncertainty))
        if controls.pump_on:
            value = (fsum(diagnostics.heat_input_j.values()) / 3_600_000
                     if diagnostics.heat_input_j is not None else fsum(diagnostics.floor_heating_effect_k.values()))
            increments.append((now, stop, value))
            heat += value
        now = stop
    return Trajectory(tuple(points), heat, unit, tuple(increments), frozenset(heating_uncertainty))
