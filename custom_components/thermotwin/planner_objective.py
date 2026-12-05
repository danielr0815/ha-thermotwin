"""Lexicographic comfort and storage objectives for tested heat sequences."""
from __future__ import annotations

from dataclasses import dataclass
from math import fsum

from .planner_physics import DISPLAY_INTERVAL_S, OFF, Replay, ThermalPoint, Trajectory
from .planner_timeline import Timeline
from .planner_types import Budget, PlannerInput
from .thermal_water import ThermalControls


@dataclass(frozen=True)
class Evaluation:
    rank: tuple
    comfort: dict
    energy: dict
    terminal: dict


def upper_violations(
    timeline: Timeline, candidate: Trajectory, baseline: Trajectory, budget: Budget,
) -> dict:
    excess: dict[str, dict] = {}
    for point in candidate.points:
        budget.check()
        for room, temp in point.state.air_c.items():
            previous = timeline.band(room, max(timeline.origin, point.at - 1)).maximum
            limit = min(previous, timeline.band(room, point.at).maximum)
            upper = temp + point.margin(room)
            reference = baseline.upper_at(point.at, room, matched_baseline=True)
            extra = upper - max(limit, reference)
            affected = candidate.influenced_rooms is None or room in candidate.influenced_rooms
            if affected and extra > 0.0001 and extra > excess.get(room, {}).get("additional_k", 0):
                excess[room] = {
                    "at": timeline.iso(point.at), "predicted_upper_c": upper, "limit_c": limit,
                    "no_added_heat_upper_c": reference, "additional_k": extra,
                }
    return excess


def passive_upper_episodes(
    timeline: Timeline, baseline: Trajectory, budget: Budget, *, scenario: str,
) -> dict[str, list[dict]]:
    """Track uncontrollable upper breaches until a sampled return or a new limit."""
    episodes: dict[str, list[dict]] = {}
    active: dict[str, dict] = {}
    horizon = timeline.iso(baseline.points[-1].at)
    for point in baseline.points:
        budget.check()
        now = timeline.iso(point.at)
        for room, temp in point.state.air_c.items():
            limit = timeline.band(room, point.at).maximum
            slack = temp + point.margin(room) - limit
            current = active.get(room)
            if current is not None and (limit != current["limit_c"] or slack < 0):
                returned = limit == current["limit_c"]
                current.update(
                    passive_end="returned" if returned else "superseded",
                    passive_return_at=now if returned else None,
                    ended_at=now,
                )
                del active[room]
                current = None
            if slack <= 0:
                continue
            if current is None:
                current = {
                    "reason": "no_added_heat_baseline", "scenario": scenario,
                    "started_at": now, "limit_c": limit, "at": now,
                    "slack_k": round(slack, 6), "validated_through": horizon,
                    "passive_end": "open", "passive_return_at": None, "ended_at": None,
                }
                active[room] = current
                episodes.setdefault(room, []).append(current)
            elif slack > current["slack_k"]:
                current.update(at=now, slack_k=round(slack, 6))
    return episodes


def unresolved_afterheat(timeline: Timeline, candidate: Trajectory, baseline: Trajectory) -> tuple[str, ...]:
    """Flag still-rising additional afterheat where residual storage can consume the margin."""
    end = candidate.points[-1]
    reference = baseline.points[-1]
    remaining = max(
        (value - getattr(reference.state, name)[key]
         for name in ("air_c", "mass_c", "floors_c") for key, value in getattr(end.state, name).items()),
        default=0.0,
    )
    previous = max(timeline.origin, end.at - 300)
    return tuple(
        room for room in timeline.rooms
        if (candidate.influenced_rooms is None or room in candidate.influenced_rooms)
        and end.state.air_c[room] - reference.state.air_c[room] > 0.0001
        and end.state.air_c[room] - candidate.air_at(previous, room) > 0.0001
        and reference.state.air_c[room] + end.margin(room) + remaining >= timeline.band(room, end.at).maximum
    )


def _heating_available(source: PlannerInput, room: str) -> bool:
    supply = source.disturbances.supply_c
    if supply is None:
        return False
    floors = {floor.id for floor in source.model.floors if floor.room_id == room}
    return any(
        source.permitted.get(source.circuit_groups[circuit.id], False)
        and circuit.heat_transfer_w_k > 0
        and any(floor in floors and fraction > 0 and supply > source.state.floors_c[floor]
                for floor, fraction in circuit.floor_shares)
        for circuit in source.model.circuits
    )


def comfort_score(
    source: PlannerInput, timeline: Timeline, path: Trajectory, short_end: int, unavoidable: dict, budget: Budget,
) -> tuple[tuple, dict]:
    report = {}
    room_scores = []
    for room in timeline.rooms:
        peak_min = peak_nom = min_degree_h = nom_degree_h = over = recovery = 0.0
        previous = timeline.origin
        episode = deadline = reached = reachable = None
        coast_seen = False
        for point in path.points:
            if point.at > short_end:
                break
            budget.check()
            band = timeline.band(room, point.at)
            target = band.target
            air = point.state.air_c[room]
            if target.nominal_since != episode or point.at == timeline.origin:
                episode, deadline = target.nominal_since, target.deadline
                reached = source.nominal_achieved.get(room)
                reachable = None
            if air >= band.holding and reachable is None:
                reachable = timeline.iso(point.at)
                reached = episode
            coast = timeline.coasting(band, point.at, reached, at_nominal=reachable is not None)
            coast_seen |= coast
            elapsed_h = (point.at - previous) / 3600
            previous = point.at
            shortage = max(0.0, target.minimum - air)
            gap = max(0.0, band.holding - air)
            peak_min = max(peak_min, shortage)
            min_degree_h += shortage * elapsed_h
            if not coast and (deadline is None or deadline <= timeline.wall(point.at)):
                peak_nom = max(peak_nom, gap)
                nom_degree_h += gap * elapsed_h
            elif not coast:
                # Favor actual recovery progress upstream of the fixed deadline.
                recovery += gap * elapsed_h
            over += max(0.0, air - target.nominal) * elapsed_h
        unavailable = not _heating_available(source, room)
        missed = peak_min > 1e-5 or peak_nom > 1e-5
        reason = "satisfied"
        if missed:
            reason = "insufficient_supply_or_flow" if unavailable else "comfort_slack"
        elif coast_seen:
            reason = "scheduled_coasting"
        report[room] = {
            "minimum_slack_k": round(peak_min, 6),
            "minimum_degree_hours": round(min_degree_h, 6),
            "nominal_slack_k": round(peak_nom, 6),
            "nominal_degree_hours": round(nom_degree_h, 6),
            "nominal_deadline": deadline.isoformat() if deadline is not None else None,
            "reachable_at": reachable,
            "coast": coast_seen,
            "reason": reason,
            "unavoidable_upper": unavoidable.get(room),
        }
        context = source.room_context.get(room)
        if context is not None:
            report[room].update(
                ventilation_regime=context.regime,
                demand_reference=context.reference_source,
                local_demand=context.demand,
                short_reference_required=context.short_reference_required,
            )
        if reason == "insufficient_supply_or_flow":
            report[room]["manual_supply_hint"] = "check_supply_temperature_and_available_flow"
        room_scores.append((peak_min, min_degree_h, peak_nom, nom_degree_h, recovery, over))
    columns = tuple(zip(*room_scores, strict=True))
    return (
        max(columns[0]), fsum(columns[1]), max(columns[2]), fsum(columns[3]), fsum(columns[4]), fsum(columns[5]),
    ), report


def storage(
    source: PlannerInput, timeline: Timeline, point: ThermalPoint, through: ThermalPoint,
) -> dict:
    reserve = {
        floor.id: point.state.floors_c[floor.id] - timeline.band(floor.room_id, point.at).holding
        for floor in source.model.floors
    }
    # Estimate the heat deferred into the attachment from the room and floor RC state.
    # An already warm slab can cover the air deficit; credit is capped at the successor target.
    deficits: dict[str, float] = {}
    for room in source.model.rooms:
        band = timeline.band(room.id, through.at)
        coast = timeline.coasting(
            band, through.at, source.nominal_achieved.get(room.id),
            at_nominal=through.state.air_c[room.id] >= band.holding,
        )
        required = band.target.minimum if coast else band.holding
        floors = [floor for floor in source.model.floors if floor.room_id == room.id]
        store = (
            (through.state.air_c[room.id] - required) * room.air_capacity_j_k
            + (through.state.mass_c[room.id] - required) * room.mass_capacity_j_k
            + fsum((through.state.floors_c[floor.id] - required) * floor.capacity_j_k for floor in floors)
        )
        deficits[room.id] = max(0.0, -store)
    capacity = max((floor.capacity_j_k for floor in source.model.floors), default=1.0)
    anchored = source.model.energy_anchor is not None
    return {
        "at": timeline.iso(point.at),
        "continuation_at": timeline.iso(through.at),
        "floor_reserve_k": reserve,
        "terminal_air_c": dict(point.state.air_c),
        "terminal_mass_c": dict(point.state.mass_c),
        "terminal_floor_c": dict(point.state.floors_c),
        "deferred_heat": fsum(deficits.values()) / (3_600_000 if anchored else capacity),
        "unit": "kWh_thermal_model" if anchored else "K_floor_effect",
        "method": "air_mass_floor_storage_deficit_after_passive_continuation",
    }


def evaluate(
    source: PlannerInput, timeline: Timeline, path: Trajectory, replay: Replay, short_end: int,
    attach_end: int, unavoidable: dict, budget: Budget, *, objective_path: Trajectory | None = None,
) -> Evaluation:
    objective = objective_path or path
    priority, comfort = comfort_score(source, timeline, objective, short_end, unavoidable, budget)
    if objective_path is not None:
        for room, context in source.room_context.items():
            if context.short_reference_required:
                comfort[room]["actual_minimum_slack_k"] = round(max(
                    (max(0.0, timeline.band(room, point.at).target.minimum - point.state.air_c[room])
                     for point in path.points if point.at <= short_end), default=0.0,
                ), 6)
    terminal = storage(source, timeline, objective.point_at(short_end), objective.point_at(attach_end))
    estimate_source = "synthetic_nameplate_estimate"
    pump_estimate = 30.0 if source.pump_power_w is None else source.pump_power_w
    valve_estimate = 2.0 if source.valve_power_w is None else source.valve_power_w
    pump_kwh = pump_estimate * replay.pump_seconds / 3_600_000
    valve_kwh = valve_estimate * replay.valve_energized_seconds / 3_600_000
    energy = {
        "heat_input": path.heat,
        "heat_input_unit": path.unit,
        "heat_source": source.model.energy_anchor or "M4_sum_of_positive_floor_temperature_effect",
        "pump_seconds": replay.pump_seconds,
        "valve_energized_seconds": replay.valve_energized_seconds,
        "pump_electricity_kwh": pump_kwh,
        "valve_electricity_kwh": valve_kwh,
        "pump_power_w": pump_estimate,
        "valve_power_w": valve_estimate,
        "pump_power_source": estimate_source if source.pump_power_w is None else "configured_power_estimate",
        "valve_power_source": estimate_source if source.valve_power_w is None else "configured_power_estimate",
        "switches": replay.switches,
    }
    # Avoid an energy term or a floating-point tie deciding whether comfort deadlines are met.
    heat_and_storage = objective.heat + terminal["deferred_heat"]
    rank = (
        *(round(value, 6) for value in priority),
        round(heat_and_storage, 6), round(pump_kwh + valve_kwh, 8), replay.switches, replay.pump_seconds,
    )
    return Evaluation(rank, comfort, energy, terminal)


def display(
    timeline: Timeline, path: Trajectory, upper: Trajectory, short_end: int,
) -> dict[str, list[dict]]:
    rows: dict[str, list[dict]] = {room: [] for room in timeline.rooms}
    now = timeline.origin
    while now <= short_end:
        for room, series in rows.items():
            band = timeline.band(room, now)
            series.append({
                "at": timeline.iso(now), "nominal_c": band.target.nominal,
                "minimum_c": band.target.minimum, "maximum_c": band.maximum,
                "predicted_c": round(path.air_at(now, room), 4),
                "upper_c": round(max(path.upper_at(now, room), upper.upper_at(now, room)), 4),
            })
        if now == short_end:
            break
        now = timeline.edge_after(now, min(short_end, now + DISPLAY_INTERVAL_S))
    return rows


def outlook(
    source: PlannerInput, timeline: Timeline, point: ThermalPoint, end: int, budget: Budget,
) -> tuple[ThermalPoint, float, dict[str, list[dict]]]:
    """Coarse site-model continuation for demand and terminal planning, with no executable commands."""
    state = point.state
    now = point.at
    heat = 0.0
    rows: dict[str, list[dict]] = {room: [] for room in timeline.rooms}
    floors = {floor.id: floor.room_id for floor in source.model.floors}
    while now < end:
        budget.check()
        stop = timeline.edge_after(now, min(end, now + 900))
        rooms = set()
        for room in timeline.rooms:
            band = timeline.band(room, now)
            future = timeline.band(room, min(end, now + 3600))
            coast = timeline.coasting(
                band, now, source.nominal_achieved.get(room), at_nominal=state.air_c[room] >= band.holding,
            )
            required = band.target.minimum if coast else max(band.holding, future.target.minimum)
            if state.air_c[room] < min(required, band.maximum - 0.1):
                rooms.add(room)
        circuits = [
            circuit.id for circuit in source.model.circuits
            if source.permitted.get(source.circuit_groups[circuit.id], False)
            and any(floors[floor] in rooms and share > 0 for floor, share in circuit.floor_shares)
        ]
        controls = ThermalControls(
            pump_on=True, effective_flow=dict.fromkeys(circuits, 0.4 / len(circuits)),
            source="aggregate_m4_demand_outlook",
        ) if circuits else OFF
        result = source.model.advance(
            state, stop - now, controls, timeline.inputs(now), resolve_pipe_response=False,
        )
        state = result.state
        diagnostics = result.diagnostics
        delivered = (fsum(diagnostics.heat_input_j.values()) / 3_600_000 if diagnostics.heat_input_j is not None
                     else fsum(diagnostics.floor_heating_effect_k.values()))
        heat += delivered
        now = stop
        for room, series in rows.items():
            band = timeline.band(room, now)
            series.append({
                "at": timeline.iso(now), "nominal_c": band.target.nominal,
                "minimum_c": band.target.minimum, "maximum_c": band.maximum,
                "predicted_c": round(state.air_c[room], 4), "upper_c": None,
                "basis": "aggregate_demand",
            })
    return ThermalPoint(now, state, point.uncertainty), heat, rows
