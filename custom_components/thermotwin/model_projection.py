"""Project already authorized M3 heat on a detached virtual sequence for an M4 forecast."""
from datetime import timedelta

from .actuation import Sequencer
from .model_observer import ForecastPlanStep
from .thermal_model import ThermalControls


def project_heat(sim, *, sequence=None):
    off = ThermalControls(source="no_future_heat_authorized")
    controller = sim._local_control
    info = {"assumption": "pump_off", "active_plan_id": None, "actuator_commands": 0}
    if not controller:
        return off, info, ()
    seq = controller.sequence if sequence is None else sequence
    snapshot = seq.snapshot()
    plan = snapshot["plan"]
    info["active_plan_id"] = plan["plan_id"] if plan else None
    if seq.fault_active or not snapshot["authorized"] or seq.operating_state in {"OFF", "OBSERVE"}:
        return off, info, ()
    now = sim._seconds
    end = now
    if plan:
        end = max(end, plan["execution_until"])
    if snapshot["manual_request"]:
        end = max(end, snapshot["manual_request"]["deadline"])
    if seq.active:
        end = max(end, snapshot["period_end"])
    end = min(end, now + 86400)
    if end <= now:
        return off, info, ()

    projected = Sequencer.restore(seq.serialize(), now=now, restart=False)
    permitted = sim._permitted_groups({r: d.permitted for r, d in controller.decisions.items()})
    demand = dict.fromkeys(permitted, False)
    circuits = sim._circuit_groups
    external = seq.profile.mode == "EXTERNAL_DUTY"
    def clock(second):
        return sim._epoch + timedelta(seconds=second)
    issue = plan["issued_at"] if plan else now
    receipt = plan["accepted_at"] if plan else now
    info.update(assumption="committed_virtual_actuation", issued_at=clock(issue).isoformat(),
                received_at=clock(receipt).isoformat(), expires_at=clock(end).isoformat(),
                permissions="frozen_at_issue", thermal_input="simulated_flow",
                external_phase="unknown" if external else "internal", first_heat_by_group={})

    steps = []
    initial = None
    last = None
    start = now
    summed = dict.fromkeys(circuits, 0.0)
    on = projected.pump_on
    # Preserve the M3 command/stop edges. Integrate moving valves over at most a minute.
    def emit(until):
        nonlocal start, initial, last, summed
        value = ThermalControls(pump_on=bool(on), effective_flow={c: round(v / (until - start), 4) for c, v in summed.items()},
                                source="projected_external_duty" if external else "projected_m3_flows",
                                uncertainty_fraction=.5 if external else .15)
        if initial is None:
            initial = value
        elif value != last:
            steps.append(ForecastPlanStep(clock(start), value))
        last = value
        start = until
        summed = dict.fromkeys(circuits, 0.0)

    for t in range(now, end):
        if t > now:
            projected.step(t, permitted, demand)
        if t > start and (projected.pump_on != on or t - start >= 60):
            emit(t)
        on = projected.pump_on
        for circuit, flow in projected.flows(circuits).items():
            summed[circuit] += flow
            if on and flow > 0:
                info["first_heat_by_group"].setdefault(circuits[circuit], clock(t).isoformat())
    emit(end)
    return initial, info, tuple(steps)
