"""Run a passive M4 forecast and a separately authorized trial on the local M3 simulator."""
import json

from custom_components.thermotwin.simulation import Simulation


def run():
    sim = Simulation()
    sim.control_action("commission", {"preset": "flow_required"}, installation="local_example")
    sim.control_action("mode", {"mode": "OFF"}, installation="local_example")
    sim.model_action("enable", {}, 0)
    pulses_before = sim._actuators.pulse.pulse_id
    forecasts = sim._model_lab.forecast(sim)
    assert len(forecasts) == 6 and sim._actuators.pulse.pulse_id == pulses_before
    sim.model_action("authorize", {"policy": {"enabled": True, "rooms": ["main"]}}, 1)
    sim.model_action("start", {"group": "valve_main"}, 2)
    sim.step(600)
    active = sim.snapshot()
    assert active["pump_on"] and active["total_effective_flow"] > 0
    sim.model_action("cancel", {}, 0)
    assert not sim.snapshot()["pump_on"]
    restarted = Simulation.from_state(sim.export_state())
    assert restarted._model_lab.trial.current is None and not restarted._model_lab.trial.policy.enabled
    return {"scope": "virtual", "model": sim._model_lab.model.version,
            "forecast": [{"hours": item.horizon_seconds / 3600, "room": "main",
                          "air_c": item.air_c["main"], "low_c": item.lower_c["main"],
                          "high_c": item.upper_c["main"], "band": item.band_basis} for item in forecasts],
            "flow_during_trial": active["total_effective_flow"], "pump_after_cancel": sim.snapshot()["pump_on"],
            "trial_history": restarted._model_lab.trial.journal}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
