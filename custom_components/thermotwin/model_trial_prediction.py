"""Plan one virtual pulse against its issued M1 targets and remaining floor heat."""
from bisect import bisect_right
from datetime import timedelta

from .actuation import Sequencer
from .model_projection import project_heat
from .thermal_model import ThermalControls


def affected_rooms(sim, model, group):
    """Include circuit routes, comfort zones and all connected thermal paths."""
    rooms = set(sim._group_rooms[group])
    neighbors = {r: set() for r in model.room_ids}
    for edge in model.links:
        if edge.adjacency == "not_connected":
            continue
        if (edge.adjacency == "unknown" or edge.thermal_conductance_w_k
                or edge.link_type in {"open", "door"}):
            neighbors[edge.room_a].add(edge.room_b)
            neighbors[edge.room_b].add(edge.room_a)
    pending = list(rooms)
    while pending:
        for neighbor in neighbors[pending.pop()] - rooms:
            rooms.add(neighbor)
            pending.append(neighbor)
    return tuple(sorted(rooms))


def within_limits(sim, policy, room, temperature, at):
    settings = sim._rooms[room]
    target = sim._target_at(room, at)
    return (max(policy.minimum_c, settings.temperature_min_c, target.minimum) <= temperature
            < min(policy.maximum_c, settings.temperature_max_c, target.maximum))


def request_pulse(seq, now, group, seconds, permissions):
    result = seq.set_operating_state(now, "MANUAL", duration_s=seconds)
    if result == "accepted":
        result = seq.request_manual(now, [group], 100, seconds, permissions)
    return result


def plan_trial(sim, group, rooms, policy, state, window_left, permissions):
    lab = sim._model_lab
    now = sim._seconds
    sequence = sim._local_control.sequence
    limit = min(policy.max_pulse_s, sequence.profile.execution_lease_s, window_left, sequence._period_end - now)
    short = sequence.profile.electrical_delay_s + max(sequence.profile.minimum_on_s, 1)
    if limit < short:
        raise ValueError("Predicted trial would exceed its comfort or time limit")
    previous, disturbances = lab.inputs(sim)
    age = (sim._now - lab.observer.estimate.at).total_seconds()
    if age > 0:
        state = lab.model.advance(state, age, previous, disturbances).state
    end = sim._now + timedelta(seconds=window_left)
    changes = {int((t - sim._now).total_seconds()) for r in rooms for t in sim._resolver.changes(r, sim._now, end)}

    def evaluate(duration):
        trial = Sequencer.restore(sequence.serialize(), now=now, restart=False)
        outcome = request_pulse(trial, now, group, duration, permissions)
        if outcome == "below_minimum_on":
            return "too_short", 0
        if outcome != "accepted":
            raise ValueError(outcome)
        trial.step(now, permissions, dict.fromkeys(permissions, False))
        inputs, plan, steps = project_heat(sim, sequence=trial)
        if group not in plan.get("first_heat_by_group", {}):
            return "too_short", 0
        events = {int((s.valid_at - sim._now).total_seconds()): s.controls for s in steps}
        events[duration] = ThermalControls()
        edges = sorted(changes | events.keys() | {window_left})
        current, elapsed, declining = state, 0, 0
        while elapsed < window_left:
            inputs = events.get(elapsed, inputs)
            next_time = min(elapsed + 60, edges[bisect_right(edges, elapsed)])
            predicted = lab.model.advance(current, next_time - elapsed, inputs, disturbances).state
            at = sim._now + timedelta(seconds=next_time)
            limits_at = (at - timedelta(microseconds=1), at) if next_time in changes else (at,)
            if any(not within_limits(sim, policy, r, predicted.air_c[r], moment)
                   for r in rooms for moment in limits_at):
                return "comfort_limit", 0
            if elapsed >= duration:
                if all(predicted.air_c[r] <= current.air_c[r] for r in rooms):
                    declining += next_time - elapsed
                else:
                    declining = 0
                if declining >= 180 and next_time - duration >= duration:
                    return "feasible", next_time - duration
            current, elapsed = predicted, next_time
        return "window_limit", 0

    # Shorten an inadmissible pulse before trying it on the commissioned actuators.
    # A short lease with no verified heating is unusable even if its temperatures fit.
    duration = limit
    best = None
    while short <= limit:
        outcome, cooldown = evaluate(duration)
        if outcome == "feasible":
            best = (duration, cooldown)
            short = duration + 1
        elif outcome == "too_short":
            short = duration + 1
        else:
            limit = duration - 1
        if best and limit - best[0] < 15:
            break
        duration = (short + limit) // 2
    if best is None:
        raise ValueError("Predicted trial would exceed its comfort or time limit")
    return best
