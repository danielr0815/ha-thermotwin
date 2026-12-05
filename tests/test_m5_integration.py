"""Registry fallback at the existing virtual trial boundary."""

import pytest

from custom_components.thermotwin.model_observer import ModelObservation
from custom_components.thermotwin.simulation import Simulation


@pytest.fixture
def authorized_trial():
    sim = Simulation()
    sim.control_action("commission", {"preset": "reference"}, installation="test")
    sim.control_action("mode", {"mode": "OFF"}, installation="test")
    sim.model_action("enable", {}, 0)
    lab = sim._model_lab
    lab.enable_learning(sim, "test")
    sim.model_action("authorize", {"policy": {"enabled": True, "rooms": ["main", "neighbor"]}}, lab.revision)
    return sim, lab


def test_model_fallback_rejects_trial_before_dispatch(authorized_trial, monkeypatch):
    sim, lab = authorized_trial
    monkeypatch.setattr(lab.learning.registry, "_fallback", True)
    before = sim._actuators.serialize()
    with pytest.raises(ValueError, match="learned_model_fallback"):
        sim.model_action("start", {"group": "valve_main"}, lab.revision)
    assert lab.trial.current is None
    assert sim._actuators.serialize() == before


def test_observed_model_fallback_stops_already_running_trial(authorized_trial, monkeypatch):
    sim, lab = authorized_trial
    sim.model_action("start", {"group": "valve_main"}, lab.revision)
    sim.step(400)
    assert lab.trial.current["phase"] == "heating"
    assert sim.snapshot()["pump_on"]

    registry = lab.learning.registry
    original = registry.observe

    def detect_drift(**kwargs):
        original(**kwargs)
        registry._fallback = True

    # Drive just the registry's outcome here. Real forecast errors and escalation
    # are covered by the registry tests with independent prospective days.
    monkeypatch.setattr(registry, "observe", detect_drift)
    inputs, disturbances = lab.inputs(sim)
    observation = ModelObservation(sim._now, air_c={"main": sim._plant["main"].air})
    lab.learning.observe_outcomes(sim, observation, inputs, disturbances, qualified=True)

    assert lab.trial.current is None
    assert lab.trial.journal[-1]["event"] == "stopped"
    assert lab.trial.journal[-1]["reason"] == "learned_model_fallback"
    assert not sim.snapshot()["pump_on"]
