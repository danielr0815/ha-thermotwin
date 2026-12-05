"""Regression cases for virtual evidence and the issued M4 forecast envelope."""

from datetime import timedelta

from custom_components.thermotwin.learning_lab import apply_bands
from custom_components.thermotwin.simulation import Simulation


def ready():
    sim = Simulation()
    sim.control_action("commission", {"preset": "flow_required"}, installation="fixture")
    sim.control_action("mode", {"mode": "OFF"}, installation="fixture")
    sim.model_action("enable", {}, 0)
    sim._model_lab.enable_learning(sim, "fixture")
    return sim


def test_second_same_time_sensor_change_retains_issue_and_records_actual_next_tick():
    sim = ready()
    learning = sim._model_lab.learning
    first = learning.pending_samples[-1]
    assert first.source_status == "synthetic"
    sim.control_action("room_sensor", {"room": "main", "online": False}, installation="fixture")
    assert learning.pending_samples == [first]
    sim.step(1)
    second = learning.pending_samples[-1]
    assert second.at == first.at + timedelta(seconds=1)
    assert first.source_status == "synthetic" and second.source_status == "missing"
    assert "main" in first.observation.air_c and "main" not in second.observation.air_c


def test_actuator_profile_change_rebinds_generation_and_explicit_zero_survives_reload():
    sim = ready()
    old = sim._model_lab.learning.generation
    sim.control_action("configure", {"settings": {"valves": {"valve_main": {"open_delay_s": 0}}}},
                       installation="fixture")
    learning = Simulation.from_state(sim.export_state())._model_lab.learning
    assert old != learning.generation == sim._model_lab.learning.generation
    valve = learning.actuator_profile["valves"]["valve_main"]
    assert valve["configured"]["open_delay_s"] == 0
    assert "open_delay_s" not in valve["default_fields"]


def test_empirical_band_and_drift_preserve_physical_uncertainty():
    sim = ready()
    rows = sim._model_lab.forecast(sim)
    widths = {room: {"1": .001, "3": 30} for room in sim._rooms}
    baseline = apply_bands(rows, widths, 1, "approved", allow_empirical=True)
    warning = apply_bands(rows, widths, 2, "approved", allow_empirical=True)
    for original, revised, warned in zip(rows, baseline, warning, strict=True):
        assert original.model_version == revised.model_version
        for room, central in original.air_c.items():
            assert revised.lower_c[room] <= original.lower_c[room] + 1e-8
            assert revised.upper_c[room] >= original.upper_c[room] - 1e-8
            assert abs((warned.upper_c[room] - central) - 2 * (revised.upper_c[room] - central)) < 1e-8
            if original.horizon_seconds == 10800:
                assert revised.upper_c[room] >= central + 30
