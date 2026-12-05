"""Replay a commissioned virtual heating cycle, an interlock and a reboot."""

import json

from custom_components.thermotwin.simulation import Simulation


def cycle(preset):
    sim = Simulation()
    sim.control_action("commission", {"preset": preset}, installation="example")
    rows = []

    def record():
        view = sim.snapshot()
        control = view["local_control"]
        rows.append(
            {
                "seconds": control["now"],
                "state": control["state"],
                "pump_on": view["pump_on"],
                "estimated_flow": round(view["total_effective_flow"], 3),
                "reason": control["reason_code"],
                "generation": control["generation"],
            }
        )

    record()
    sim.step(900)
    record()
    if not rows[-1]["pump_on"] or rows[-1]["estimated_flow"] <= 0:
        raise AssertionError("Expected useful simulated heat after 900 seconds")
    sim.control_action("instruments", {"signals": {"interlock": True}}, installation="example")
    record()
    sim = Simulation.from_state(sim.export_state(), restart=True)
    record()
    if any(row["state"] != "FAULT" or row["pump_on"] is not False for row in rows[-2:]):
        raise AssertionError("The interlock must stop the virtual pump and persist across restart")
    return rows


if __name__ == "__main__":
    print(
        json.dumps({preset: cycle(preset) for preset in ("reference", "flow_required")}, indent=2)
    )
