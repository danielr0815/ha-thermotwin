"""Bounded deterministic heat planning for the local synthetic plant."""
from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import replace
from itertools import combinations, product
from math import ceil, isfinite
from time import monotonic
from types import MappingProxyType

from .actuation import Sequencer
from .actuation_profiles import INTERNAL_PWM
from .planner_anticipation import choose_anticipation
from .planner_objective import display, evaluate, outlook, passive_upper_episodes, storage, unresolved_afterheat, upper_violations
from .planner_physics import Pulse, replay, simulate
from .planner_timeline import Timeline
from .planner_types import (
    DEFAULT_HORIZON_S,
    HOUR,
    MAX_BUDGET_S,
    SOLVER_VERSION,
    Budget,
    DisturbanceStep,
    PlannerInput,
    PlannerResult,
    PlanningInterrupted,
)
from .targets import TargetResolver
from .planner_ventilation import ventilation_inputs

__all__ = ["DisturbanceStep", "PlannerInput", "PlannerResult", "plan_heat", "planner_input"]

MAX_GROUP_CANDIDATES = 8
MAX_CANDIDATES = 32
SHORT_PERIODS = 3
SAFETY_COAST_S = 4 * HOUR


def planner_input(sim, *, horizon_s: int = DEFAULT_HORIZON_S, anticipation=None) -> PlannerInput:
    """Build a detached planning snapshot from the published M1–M5 simulation."""
    lab, ctrl = sim._model_lab, sim._local_control
    if lab is None or ctrl is None or lab.observer.estimate is None:
        raise ValueError("model_or_actuation_unavailable")
    estimate = lab.observer.estimate
    if estimate.state is None or estimate.quality in {"unavailable", "stale", "blocked"}:
        raise ValueError("thermal_estimate_unavailable")
    age = (sim._now - estimate.at).total_seconds()
    if not 0 <= age <= 300:
        raise ValueError("thermal_estimate_stale")
    _, disturbances = lab.inputs(sim)
    decisions = ctrl.decisions
    allowed = {room: room in decisions and decisions[room].permitted for room in lab.model.room_ids}
    configuration = sim._configuration
    seq = Sequencer.restore(ctrl.sequence.serialize(), restart=False)
    state = estimate.state
    if age:
        state = lab.model.advance(state, age, lab.observer._controls, lab.observer._disturbances).state
    contexts, demand_state, short_openings, protected_groups, caps = ventilation_inputs(sim, lab, ctrl, state)
    return PlannerInput(
        lab.model, state, TargetResolver(configuration), seq, sim._now, disturbances,
        dict(sim._circuit_groups), sim._permitted_groups(allowed), lab.model.version,
        horizon_s=horizon_s, nominal_tolerance_k=configuration.nominal_tolerance_k,
        coast_max_s=configuration.coast_max_s, nominal_achieved=dict(sim._comfort_reached),
        anticipation=anticipation,
        room_context=contexts, demand_state=demand_state, short_openings=short_openings,
        ventilation_protected_groups=protected_groups,
        ventilation_pulse_caps=caps,
        air_uncertainty_k=MappingProxyType(dict(estimate.air_uncertainty_k)),
        floor_uncertainty_k=MappingProxyType(dict(estimate.floor_uncertainty_k)),
        mass_uncertainty_k=MappingProxyType(dict(estimate.mass_uncertainty_k)),
    )


def _warm_storage(source, model, state):
    floors = {
        floor.id: state.floors_c[floor.id] + source.floor_uncertainty_k.get(floor.room_id, 0.0)
        for floor in model.floors
    }
    mass = {room: value + source.mass_uncertainty_k.get(room, 0.0) for room, value in state.mass_c.items()}
    return replace(state, floors_c=floors, floor_c=model._room_floor_means(floors), mass_c=mass)


def _input_error(source: PlannerInput, checkpoint: dict, exhaustive: bool) -> str | None:
    if source.active_model_version != source.model.version or source.state.model_version != source.model.version:
        return "stale_model_version"
    if source.state.topology_revision != source.model.topology_revision:
        return "stale_model_topology"
    if set(source.model.circuit_ids) != set(source.circuit_groups) or any(
        circuit.valve_group != source.circuit_groups[circuit.id] for circuit in source.model.circuits
    ) or not set(source.circuit_groups.values()) <= set(checkpoint["valves"]):
        return "invalid_hydraulic_topology"
    if exhaustive and len(checkpoint["valves"]) > 4:
        return "reference_search_requires_small_topology"
    if checkpoint["fault_latched"] or checkpoint["reconciling"] or checkpoint["pending_profile"] is not None:
        return "sequencer_transition_or_fault"
    if checkpoint["operating_state"] not in {"READY", "CONTROL"}:
        return "sequencer_not_available"
    if source.sequence.profile.mode != INTERNAL_PWM:
        return "external_pwm_phase_unknown"
    if source.sequence.profile.blocked_reason is not None:
        return source.sequence.profile.blocked_reason
    if source.state.supply_uncertain_remaining_s or (
        source.state.last_supply_c is not None and source.disturbances.supply_c is not None
        and abs(source.state.last_supply_c - source.disturbances.supply_c) >= 2.0
    ):
        return "supply_settling"
    return None


def _group_choices(source: PlannerInput, timeline: Timeline, checkpoint: dict, exhaustive: bool) -> tuple[tuple, ...]:
    seq = source.sequence
    eligible = {group for group, profile in seq.group_profiles.items()
                if source.permitted.get(group, False) and profile.command_qualified}
    floor_rooms = {floor.id: floor.room_id for floor in source.model.floors}
    demand_state = source.demand_state or source.state
    room_groups = {group: set() for group in eligible}
    for circuit in source.model.circuits:
        if circuit.valve_group in eligible:
            room_groups[circuit.valve_group].update(floor_rooms[floor] for floor, share in circuit.floor_shares if share > 0)

    def urgency(group: str) -> float:
        through = timeline.origin + 2 * HOUR
        return max((
            max(timeline.band(room, timeline.origin).holding, *(
                timeline.band(room, at).target.minimum for at in (*timeline.changes[room], through)
                if timeline.origin <= at <= through
            )) - demand_state.air_c[room]
            for room in room_groups[group]
        ), default=float("-inf"))

    if exhaustive:
        ranked = sorted(eligible)
        return tuple(sorted({groups for length in range(1, len(ranked) + 1)
                             for groups in combinations(ranked, length)}))
    priorities = {group: urgency(group) for group in eligible}
    ranked = sorted(eligible, key=lambda group: (-priorities[group], group))
    existing = checkpoint["request"] or checkpoint["plan"]
    previous = tuple(sorted(set(existing["groups"]) & eligible)) if existing else ()
    independent = next((group for group in ranked if group not in source.ventilation_protected_groups), None)
    early = ((independent,),) if independent is not None and source.ventilation_protected_groups else ()
    candidates = [
        previous, *early, *((group,) for group in ranked[:3]),
        tuple(sorted(ranked[:2])), tuple(sorted(set(previous) | set(ranked[:2]))),
        tuple(sorted(group for group in ranked if priorities[group] > 0)),
        tuple(sorted(ranked)),
    ]
    return tuple(dict.fromkeys(groups for groups in candidates if groups))[:MAX_GROUP_CANDIDATES]


def _pulses(
    source: PlannerInput, checkpoint: dict, groups: tuple[str, ...], period_at: int, *, exhaustive: bool,
) -> Iterator[Pulse]:
    seq = source.sequence
    profile = seq.profile
    now = seq.now
    earliest = max(period_at, now + 1)
    if checkpoint["off_confirmed_at"] is not None:
        earliest = max(earliest, checkpoint["off_confirmed_at"] + profile.minimum_off_s)
    if checkpoint["request"] and checkpoint["pump_stop_at"] is not None:
        earliest = max(earliest, checkpoint["pump_stop_at"] + profile.minimum_off_s)
    end = period_at + profile.period_s
    readiness = max(seq.valves[group].remaining_preparation(now) for group in groups)
    if profile.pump_start_strategy != "adaptive":
        styles = ((profile.pump_start_strategy, None, earliest, earliest),)
    else:
        styles = (
            ("fractional", 0.5, earliest, earliest),
            ("preopen", 0.0, earliest if earliest - now >= readiness else earliest + readiness,
             max(now + 1, earliest - readiness)),
            ("immediate", 0.0, earliest, earliest),
            ("late", 1.0, earliest, earliest),
        )
        if readiness == 0:
            styles = styles[:1]
    duty_duration = int(profile.period_s * profile.duty / 100)
    caps = [source.ventilation_pulse_caps[group] for group in groups if group in source.ventilation_pulse_caps]
    duration_cap = min(caps, default=profile.period_s)
    previous = checkpoint["plan"]
    if previous and tuple(previous["groups"]) == groups and previous["starts_at"] >= earliest:
        duration = int(profile.period_s * previous["duty"] / 100)
        if duration >= profile.minimum_on_s and previous["starts_at"] < end:
            preparation = previous["prepare_at"] if previous["prepare_at"] is not None else previous["starts_at"]
            yield Pulse(
                period_at, previous["starts_at"], max(now + 1, preparation), groups, duration,
                "previous_valid", previous.get("adaptive_start_fraction"),
            )

    minimum = profile.minimum_on_s
    for level in range(6 if exhaustive else 5):
        for strategy, fraction, starts, prep in styles:
            wait = ceil(readiness * (profile.fraction if fraction is None else fraction))
            latest_end = min(end, starts + profile.execution_lease_s)
            max_duration = min(duration_cap, latest_end - max(starts, prep + wait) - profile.electrical_delay_s)
            if max_duration < minimum:
                continue
            durations = (min(max_duration, max(minimum, duty_duration)), max(minimum, max_duration // 8),
                         max_duration, max(minimum, max_duration // 2), max(minimum, max_duration // 4), minimum)
            if durations[level] not in durations[:level]:
                yield Pulse(period_at, starts, prep, groups, durations[level], strategy, fraction)


def _plans(
    source: PlannerInput, timeline: Timeline, checkpoint: dict, first_period: int, *, exhaustive: bool,
) -> Iterator[tuple[Pulse, ...]]:
    period = source.sequence.profile.period_s
    first_at = max(first_period, source.sequence.now + 1)
    off = Pulse(first_period, first_at, first_at)
    later = tuple(Pulse(at, at, at) for at in (first_period + period, first_period + 2 * period))
    yield off, *later
    groups = _group_choices(source, timeline, checkpoint, exhaustive)
    generators = [_pulses(source, checkpoint, item, first_period, exhaustive=exhaustive) for item in groups]
    if exhaustive:
        choices = tuple(pulse for generator in generators for pulse in generator)
        grid = (
            choices,
            *(tuple(_following(pulse, slot) for pulse in choices
                    if pulse.strategy != "previous_valid") for slot in later),
        )
        for count in range(1, SHORT_PERIODS + 1):
            for enabled in combinations(range(SHORT_PERIODS), count):
                by_period = tuple(grid[index] if index in enabled else (idle,)
                                  for index, idle in enumerate((off, *later)))
                yield from product(*by_period)
        return
    followups: list[Pulse] = []
    while generators:
        active = []
        for generator in generators:
            first = next(generator, None)
            if first is None:
                continue
            if first.strategy == "fractional" and len(followups) < 3:
                followups.append(first)
            yield first, *later
            active.append(generator)
        generators = active
        if followups:
            for first in followups:
                second = _following(first, later[0])
                yield off, second, later[1]
                yield first, second, later[1]
            third = _following(followups[0], later[1])
            yield off, later[0], third
            yield followups[0], later[0], third
            followups.clear()


def _following(pulse: Pulse, slot: Pulse) -> Pulse:
    lead = pulse.starts_at - pulse.prepare_at
    return replace(pulse, period_at=slot.period_at, starts_at=slot.starts_at, prepare_at=slot.starts_at - lead)


def _protected_actions(source: PlannerInput, pulses: tuple[Pulse, ...]) -> tuple:
    """Keep the original timing and duration for each candidate shared with the shadow."""
    return tuple(
        (pulse.period_at, pulse.key) for pulse in pulses
        if pulse.seconds and source.ventilation_protected_groups.intersection(pulse.groups)
    )


def plan_heat(
    source: PlannerInput, *, budget_s: float = MAX_BUDGET_S, clock: Callable[[], float] = monotonic,
    exhaustive: bool = False, cancel=None,
) -> PlannerResult:
    """Retain only a validated executable candidate if the monotonic work budget expires."""
    if type(source.horizon_s) is not int or not 24 * HOUR <= source.horizon_s <= 72 * HOUR:
        raise ValueError("planning horizon must be from 24 to 72 hours")
    if (type(budget_s) not in (int, float) or not isfinite(budget_s) or budget_s < 0
            or type(source.coast_max_s) is not int or source.coast_max_s < 0
            or not isfinite(source.nominal_tolerance_k) or source.nominal_tolerance_k < 0):
        raise ValueError("invalid planning budget or comfort settings")
    start = clock()
    duration = min(float(budget_s), MAX_BUDGET_S)
    finalize_s = min(0.06, duration / 20)
    budget = Budget(start + duration - finalize_s, clock, cancel.is_set if cancel is not None else lambda: False)
    candidate_log = []
    reason = "no_validated_candidate"
    best = None
    alternatives = []
    finalists = []
    reference_best = None
    ventilation_options = []
    anticipation_report = None
    projected = None
    forecast_rows = {}
    solver = {"name": SOLVER_VERSION, "budget_s": duration, "search": "small_reference" if exhaustive else "bounded",
              "candidate_limit": None if exhaustive else MAX_CANDIDATES, "pump_off_first": True,
              "flow_integration_s": 30, "thermal_upper_check_s": 60}
    try:
        budget.check()
        sequence_snapshot = source.sequence.snapshot()
        if not sequence_snapshot["authorized"]:
            return PlannerResult("sequencer_not_authorized", source.active_model_version, source.horizon_s,
                                 solver=solver | {"ended_by": "sequencer_not_authorized"})
        checkpoint = source.sequence.serialize()
        error = _input_error(source, checkpoint, exhaustive)
        if error is not None:
            return PlannerResult(error, source.active_model_version, source.horizon_s, solver=solver | {"ended_by": error})
        seq = source.sequence
        accepted = sequence_snapshot["plan"]
        executing = checkpoint["request"]
        if (
            accepted and accepted["duty"] > 0 and accepted["execution_until"] > seq.now
            and (executing is None or executing["plan_id"] != accepted["plan_id"])
            and source.ventilation_protected_groups.intersection(accepted["groups"])
        ):
            ended = "committed_short_ventilation_sequence"
            return PlannerResult(ended, source.active_model_version, source.horizon_s, solver=solver | {"ended_by": ended})
        profile = seq.profile
        period = checkpoint["period"]["start_at"]
        if checkpoint["request"] or checkpoint["period_blocked"] or seq.now + profile.minimum_on_s >= period + profile.period_s:
            period += profile.period_s
        short_end = period + SHORT_PERIODS * profile.period_s
        hydraulic_end = short_end + profile.electrical_delay_s + profile.ack_delay_s + 2
        safety_end = hydraulic_end + SAFETY_COAST_S
        attach_end = short_end + profile.period_s
        horizon_end = seq.now + source.horizon_s
        timeline = Timeline(source, max(safety_end, horizon_end + max(profile.period_s, 60)), budget)
        tighter = timeline.tighter_successors(safety_end, horizon_end)
        if tighter:
            safety_end = tighter[-1] + 60
        solver["upper_scenarios"] = ["nominal", "warmer_no_opening"]
        solver["uncertainty_basis"] = ["m4_process", "observer_air", "warmer_floor_and_mass", "retained_route"]
        solver["thermal_validation_through"] = timeline.iso(safety_end)
        solver["afterheat_program_checks"] = [timeline.iso(edge) for edge in tighter]
        checkpoints = short_end, attach_end
        hot_model = source.model.with_multipliers(heat=1.15, loss=0.9)
        hot_seed = _warm_storage(source, source.model, source.demand_state or source.state)
        hot_state = hot_model.transfer_state(hot_seed, from_model=source.model)
        solver["short_ventilation_reference"] = sorted(source.short_openings)
        options = _plans(source, timeline, checkpoint, period, exhaustive=exhaustive)
        first = next(options)
        base_replay = replay(source, timeline, checkpoint, first, hydraulic_end, budget, passive=True)
        if not base_replay.spans:
            return PlannerResult(
                base_replay.reason or "no_heat_baseline_invalid", source.active_model_version, source.horizon_s,
                solver=solver | {"ended_by": "no_heat_baseline_invalid"},
            )
        upper_baseline = simulate(hot_model, hot_state, timeline, base_replay.spans, safety_end, checkpoints, budget, upper=True)
        nominal_baseline = simulate(source.model, source.state, timeline, base_replay.spans, safety_end, checkpoints, budget)
        shadow_baseline = None if source.demand_state is None else simulate(
            source.model, source.demand_state, timeline, base_replay.spans, safety_end, checkpoints, budget, demand=True,
        )
        hot_unavoidable = passive_upper_episodes(timeline, upper_baseline, budget, scenario="warmer_no_opening")
        nominal_unavoidable = passive_upper_episodes(timeline, nominal_baseline, budget, scenario="nominal")
        unavoidable = {}
        for room in hot_unavoidable.keys() | nominal_unavoidable.keys():
            episodes = sorted((*hot_unavoidable.get(room, ()), *nominal_unavoidable.get(room, ())),
                              key=lambda record: (record["started_at"], record["scenario"]))
            unavoidable[room] = max(episodes, key=lambda record: record["slack_k"]) | {"episodes": episodes}

        def rank_reference(pulses, hydraulic, path):
            nonlocal reference_best
            if shadow_baseline is None:
                return
            metrics = evaluate(source, timeline, path, hydraulic, short_end, attach_end, unavoidable, budget)
            rank = metrics.rank, tuple(pulse.key for pulse in pulses)
            if reference_best is None or rank < reference_best[0]:
                reference_best = rank, _protected_actions(source, pulses)

        def consider(pulses, hydraulic, hot_path, path, objective=None):
            nonlocal best
            metrics = evaluate(
                source, timeline, path, hydraulic, short_end, attach_end, unavoidable, budget, objective_path=objective,
            )
            rank = metrics.rank, tuple(pulse.key for pulse in pulses)
            option = rank, hydraulic, metrics, path, hot_path
            if best is None or rank < best[0]:
                best = option
            if source.anticipation is not None:
                alternatives.append(option)
            if shadow_baseline is not None:
                ventilation_options.append((_protected_actions(source, pulses), option))
            finalists.append(option)
            finalists.sort(key=lambda item: item[0])
            del finalists[2:]
            candidate_log.append({
                "groups": list(pulses[0].groups), "strategy": pulses[0].strategy,
                "requested_seconds": pulses[0].seconds, "validated": True,
                "actuator_steps": list(hydraulic.steps), "energy": metrics.energy, "score": list(metrics.rank),
            })

        if base_replay.first_plan is not None and base_replay.reason is None:
            if shadow_baseline is not None:
                rank_reference(first, base_replay, shadow_baseline)
            consider(first, base_replay, upper_baseline, nominal_baseline, shadow_baseline)
        reason = "search_complete"
        representative_cost = (0.65 + 0.095 * len(source.model.rooms)) * (source.horizon_s / 172_800)
        forecast_reserve = min(duration * 0.45, representative_cost)
        room_demand = any(context.demand for context in source.room_context.values())
        for index, pulses in enumerate(options):
            budget.check()
            if best is not None and clock() >= budget.deadline - forecast_reserve:
                # Retain time for the long forecast once a locally requested pulse is checked.
                # A checked passive baseline still leaves the remaining budget available for heat.
                checked = best if shadow_baseline is None else _ventilation_safe_choice(reference_best, ventilation_options)
                if not room_demand or (checked and checked[1].first_plan["duty"] > 0):
                    reason = "time_limit"
                    break
            if not exhaustive and index >= MAX_CANDIDATES - 1:
                reason = "candidate_limit"
                break
            first_pulse = pulses[0]
            key = {"groups": list(first_pulse.groups), "strategy": first_pulse.strategy,
                   "requested_seconds": first_pulse.seconds, "validated": False}
            if source.disturbances.supply_c is None:
                candidate_log.append(key | {"reason": "measured_supply_unavailable"})
                continue
            hydraulic = replay(source, timeline, checkpoint, pulses, hydraulic_end, budget)
            if hydraulic.reason is not None:
                candidate_log.append(key | {"reason": hydraulic.reason})
                continue
            upper_path = simulate(hot_model, hot_state, timeline, hydraulic.spans, safety_end, checkpoints, budget, upper=True)
            violations = upper_violations(timeline, upper_path, upper_baseline, budget)
            if violations:
                candidate_log.append(key | {"reason": "upper_limit", "scenario": "warmer_no_opening",
                                            "upper_violations": violations})
                continue
            shadow_path = None
            if shadow_baseline is not None:
                shadow_path = simulate(
                    source.model, source.demand_state, timeline, hydraulic.spans, safety_end, checkpoints,
                    budget, demand=True,
                )
                violations = upper_violations(timeline, shadow_path, shadow_baseline, budget)
                if violations or unresolved_afterheat(timeline, shadow_path, shadow_baseline):
                    candidate_log.append(key | {"reason": "shadow_upper_limit", "upper_violations": violations})
                    continue
                if not unresolved_afterheat(timeline, upper_path, upper_baseline):
                    rank_reference(pulses, hydraulic, shadow_path)
            path = simulate(source.model, source.state, timeline, hydraulic.spans, safety_end, checkpoints, budget)
            violations = upper_violations(timeline, path, nominal_baseline, budget)
            if violations:
                candidate_log.append(key | {"reason": "upper_limit", "scenario": "nominal",
                                            "upper_violations": violations})
                continue
            unresolved = (
                set(unresolved_afterheat(timeline, upper_path, upper_baseline))
                | set(unresolved_afterheat(timeline, path, nominal_baseline))
            )
            if unresolved:
                candidate_log.append(key | {"reason": "afterheat_peak_unresolved", "rooms": sorted(unresolved)})
                continue
            consider(pulses, hydraulic, upper_path, path, shadow_path)
        if source.demand_state is not None:
            best = _ventilation_safe_choice(reference_best, ventilation_options)
        if best is not None and source.anticipation is not None and not source.short_openings:
            anticipation_budget = Budget(budget.deadline - forecast_reserve / 2, clock, budget.cancelled)
            try:
                best, anticipation_report = choose_anticipation(
                    source, timeline, best, alternatives, short_end, anticipation_budget,
                )
            except PlanningInterrupted as exc:
                if exc.reason == "cancelled":
                    raise
                anticipation_report = {"reason": "time_limit", "added_heat": 0.0}
        if best is not None and horizon_end >= short_end:
            comparable = [
                candidate for candidate in finalists
                if candidate is not best and candidate[0][0][:6] == best[0][0][:6]
            ] if source.demand_state is None and (not anticipation_report or not anticipation_report.get("added_heat")) else []
            total = None
            for candidate in (best, *comparable):
                forecast_at, heat, rows = outlook(
                    source, timeline, candidate[3].point_at(short_end), horizon_end, budget,
                )
                successor, successor_heat, _ = outlook(
                    source, timeline, forecast_at, horizon_end + profile.period_s, budget,
                )
                terminal = storage(source, timeline, forecast_at, successor)
                cost = candidate[3].heat + heat + successor_heat + terminal["deferred_heat"]
                if total is None or cost < total - 1e-6:
                    best, total = candidate, cost
                    forecast_rows = rows
                    projected = terminal | {
                        "forecast_heat": heat, "attachment_heat": successor_heat,
                        "horizon_heat_and_storage": cost, "method": "M4_aggregate_demand",
                    }
    except PlanningInterrupted as exc:
        reason = exc.reason
        if reason == "cancelled":
            best = None
        elif source.demand_state is not None and not forecast_rows:
            best = _ventilation_safe_choice(reference_best, ventilation_options)
    solver.update(ended_by=reason, elapsed_s=max(0.0, clock() - start), candidate_count=len(candidate_log))
    if best is None:
        return PlannerResult(
            reason if reason in {"time_limit", "cancelled"} else "no_validated_candidate",
            source.active_model_version, source.horizon_s, candidates=tuple(candidate_log), solver=solver,
        )
    _, hydraulic, result, path, upper = best
    predictions = display(timeline, path, upper, short_end)
    for room, rows in forecast_rows.items():
        predictions[room].extend(rows)
    energy = result.energy | {"anticipation": anticipation_report} if anticipation_report is not None else result.energy
    return PlannerResult(
        reason, source.active_model_version, source.horizon_s, hydraulic.first_plan, hydraulic.steps,
        predictions, result.comfort, tuple(candidate_log), energy,
        result.terminal | {"horizon": projected, "complete": projected is not None}, solver,
    )


def _ventilation_safe_choice(reference_best, options):
    allowed = frozenset(reference_best[1]) if reference_best is not None else frozenset()
    return min((option for actions, option in options if allowed.issuperset(actions)),
               key=lambda option: option[0], default=None)
