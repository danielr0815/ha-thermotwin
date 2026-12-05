"""Detach local decisions and the causal M4 no-opening reference for M6."""
from dataclasses import replace
from types import MappingProxyType

from .planner_timeline import Timeline
from .planner_types import RoomPlanningContext

_SHORT = frozenset({"opening", "short", "unknown"})


def ventilation_inputs(sim, lab, ctrl, state):
    regimes = {room: decision.regime for room, decision in ctrl.decisions.items()}
    active = frozenset(room for room, regime in regimes.items() if regime in _SHORT)
    protected = {neighbor for room in active for neighbor in sim.window_component(room)}
    protected.difference_update(room for room, regime in regimes.items() if regime == "long")
    contexts = {
        room: RoomPlanningContext(
            decision.target, sim._anchored_target(room, sim._now), decision.regime, decision.demand,
            decision.reference_source, decision.max_pulse_s, sim._rooms[room].temperature_min_c,
            ctrl.settings["setback_k"], room in protected,
        )
        for room, decision in ctrl.decisions.items()
    }
    caps = {}
    protected_groups = set()
    demand_state = None
    if protected:
        ventilation = lab.ventilation
        estimated_reference = {}
        # Independent components may each have branched at different original edges.
        for members, (initial, suppressed) in ventilation.episodes.items():
            overlap = protected.intersection(members)
            if not overlap or initial.model_version != lab.model.version:
                continue
            elapsed = sim._seconds - ventilation.last_at if ventilation.last_at is not None else 0
            reference = initial
            if elapsed > 0:
                prior = Timeline._without_openings(ventilation.disturbances, suppressed)
                reference = lab.model.advance(initial, elapsed, ventilation.inputs, prior).state
            estimated_reference.update(dict.fromkeys(overlap, reference))
        air, floors, mass = dict(state.air_c), dict(state.floors_c), dict(state.mass_c)
        for room in protected:
            reference = estimated_reference.get(room)
            fallback = ctrl.fallback[room]._baseline or sim._reference[room]
            reference_air = fallback.air if fallback.air is not None else air[room]
            if reference is not None:
                air[room] = reference.air_c[room]
                mass[room] = reference.mass_c[room]
            else:
                air[room] = reference_air
                mass[room] = max(mass[room], reference_air)
            for floor in lab.model.floors:
                if floor.room_id == room:
                    if reference is not None:
                        floors[floor.id] = reference.floors_c[floor.id]
                    elif fallback.floor is not None:
                        floors[floor.id] = fallback.floor
        demand_state = replace(state, air_c=air, floors_c=floors,
                               floor_c=lab.model._room_floor_means(floors), mass_c=mass)
        for group, rooms in sim._group_rooms.items():
            impacted = protected.intersection(rooms)
            if not impacted:
                continue
            protected_groups.add(group)
            # A permission is an upper-limit interlock, not a local heat request.
            # An unaffected demand on a coupled valve also requires a proved reference.
            demand_rooms = sim._group_demand_rooms[group]
            supported = any(contexts[room].demand for room in impacted if room in contexts)
            independent = any(contexts[room].demand for room in demand_rooms - protected if room in contexts)
            reference_available = impacted <= estimated_reference.keys() and all(regimes[room] != "unknown" for room in impacted)
            if not (supported or (independent and reference_available)):
                caps[group] = 0
            elif not reference_available:
                caps[group] = min(
                    contexts[room].maximum_pulse_s for room in impacted if room in contexts
                )
    return MappingProxyType(contexts), demand_state, active, frozenset(protected_groups), MappingProxyType(caps)
