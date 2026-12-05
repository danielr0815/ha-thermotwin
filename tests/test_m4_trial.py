"""Model lab and authorized learning experiments using the real M3 virtual actuator sequence."""
from copy import deepcopy

import pytest

from custom_components.thermotwin.simulation import Simulation


def ready():
    sim = Simulation()
    sim.control_action("commission", {"preset": "reference"}, installation="test")
    sim.control_action("mode", {"mode": "OFF"}, installation="test")
    sim.model_action("enable", {}, 0)
    return sim


def authorize(sim, **changes):
    policy = {"enabled": True, "rooms": ["main", "neighbor"], **changes}
    sim.model_action("authorize", {"policy": policy}, sim._model_lab.revision)


def start(sim):
    sim.model_action("start", {"group": "valve_main"}, sim._model_lab.revision)


def test_passive_model_and_forecasts_leave_the_m3_adapter_untouched():
    sim = ready()
    before = deepcopy(sim._actuators.serialize())
    with pytest.raises(ValueError, match="authorization"):
        start(sim)
    assert len(sim._model_lab.forecast(sim)) == 6
    assert sim._actuators.serialize() == before


@pytest.mark.parametrize("change,reason", [
    ({"rooms": ["neighbor"]}, "authorized_rooms"),
    ({"start_minute": 720, "end_minute": 1440}, "outside_local_window"),
    ({"minimum_c": 23}, "comfort_or_sensor_limit"),
    ({"max_pulse_s": 1}, "comfort or time"),
    ({"end_minute": 422}, "comfort or time"),
])
def test_trial_checks_permissions_prior_to_dispatch(change, reason):
    sim = ready()
    authorize(sim, **change)
    before = deepcopy(sim._actuators.serialize())
    with pytest.raises(ValueError, match=reason):
        start(sim)
    assert sim._actuators.serialize() == before
    assert not sim._model_lab.trial.counts


def test_repeated_start_cancel_day_limit_and_restart():
    sim = ready()
    authorize(sim)
    start(sim)
    with pytest.raises(ValueError):
        start(sim)
    sim.step(400)
    assert sim.snapshot()["pump_on"]
    state = sim.export_state()
    restored = Simulation.from_state(state)
    assert not restored.snapshot()["pump_on"]
    assert restored._model_lab.trial.current is None
    assert list(restored._model_lab.trial.counts.values()) == [1]
    sim.model_action("cancel", {}, 0)
    assert not sim.snapshot()["pump_on"]
    assert not sim._model_lab.trial.policy.enabled
    assert sim._model_lab.trial.journal[-1]["reason"] == "resident_cancelled"
    authorize(sim)
    with pytest.raises(ValueError, match="Daily"):
        start(sim)


def test_trial_supply_changes_terminate_heating_and_schedule_new_forecast():
    sim = ready()
    authorize(sim)
    start(sim)
    sim.step(400)
    sim.control_action("instruments", {"signals": {"supply_c": 34}}, installation="test")
    assert sim._model_lab.trial.current is None and not sim.snapshot()["pump_on"]
    assert sim._model_lab.trial.journal[-1]["reason"] == "supply_changed"
    assert sim._model_lab.supply_revision == 1
    sim.model_action("supply", {"setpoint_c": 37}, sim._model_lab.revision)
    assert sim._model_lab.supply_setpoint_c == 37 and sim._model_lab.last_supply == 34
    assert sim._model_lab.supply_revision == 2


def test_trial_complete_heat_and_observe_real_cooling():
    sim = ready()
    authorize(sim)
    start(sim)
    trial = sim._model_lab.trial.current.copy()
    assert 600 < trial["heat_end"] < sim._model_lab.trial.policy.max_pulse_s
    sim.step(trial["heat_end"])
    assert sim._model_lab.trial.current["phase"] == "cooling"
    assert not sim.snapshot()["pump_on"]
    sim.step(trial["cool_end"] - trial["heat_end"])
    assert sim._model_lab.trial.current is None
    assert sim._model_lab.trial.journal[-1]["event"] == "completed"


def test_committed_plan_heats_forecast_then_expires_without_mutating_the_adapter():
    from custom_components.thermotwin.model_projection import project_heat
    from custom_components.thermotwin.model_reports import target_timeline

    sim = ready()
    baseline = sim._model_lab.forecast(sim)
    sim.control_action("mode", {"mode": "CONTROL"}, installation="test")
    seq = sim._actuators
    plan = {"plan_id": "project-me", "instance_id": "test", "generation": seq.generation,
            "config_version": seq.config_version, "revision": 1, "issued_at": 0, "valid_until": 600,
            "starts_at": 0, "duty": 80, "groups": ["valve_main"]}
    sim.control_action("plan", {"plan": plan}, installation="test")
    assert sim.controller_outcome == "accepted"
    before = deepcopy(seq.serialize())
    after = sim._model_lab.forecast(sim)
    assert seq.serialize() == before
    assert after[0].air_c["main"] > baseline[0].air_c["main"]
    _, info, steps = project_heat(sim)
    assert info["assumption"] == "committed_virtual_actuation" and info["active_plan_id"] == "project-me"
    assert bool(steps) and info["first_heat_by_group"]["valve_main"] < info["expires_at"]
    assert all(step.valid_at.isoformat() < info["expires_at"] for step in steps)
    timeline = target_timeline(sim, [p.as_dict() for p in after])
    assert next(r for r in timeline if r["room"] == "main")["scheduled_preheat_at"]


def test_new_connected_rooms_share_one_ventilation_reference_without_losing_raw_cooling():
    sim = Simulation()
    config = sim.configuration()
    config["rooms"].append(dict(config["rooms"][0], id="studio", name="Studio"))
    config["circuits"].append(dict(config["circuits"][0], id="studio_loop", room_id="studio", valve_group="studio_valve"))
    sim.configure(config)
    sim.control_action("commission", {"preset": "reference"}, installation="test")
    sim.model_action("enable", {}, 0)
    site = {"schema_version": 1, "links": [{"room_a": "main", "room_b": "studio", "link_type": "open",
                                            "empirical_air_conductance_w_k": 12}]}
    sim.model_action("site", {"profile": site}, 1)
    def window(room, opened):
        sim.control_action("window", {"room": room, "contact": "w", "open": opened}, installation="test")
    window("main", True)
    sim.step(60)
    window("studio", True)
    sim.step(60)
    lab = sim._model_lab
    reference = lab.ventilation.summary()
    assert len(reference) == 1
    assert {"main", "studio"} <= set(reference[0]["rooms"])
    assert reference[0]["suppressed_openings"] == ["main", "studio"]
    restored = Simulation.from_state(sim.export_state(), restart=False)
    assert restored._model_lab.ventilation.summary() == reference
    assert lab.observer.estimate.regimes["studio"] == "window_open"
    assert restored._local_control.decisions["studio"].reference_source in {"held", "shadow"}
    window("main", False)
    sim.step(60)
    assert lab.ventilation.summary()[0]["suppressed_openings"] == ["studio"]

@pytest.mark.parametrize("supply_action", ["measured", "setpoint"])
def test_supply_must_settle_before_trial_even_across_a_site_change_and_restart(supply_action):
    sim = ready()
    if supply_action == "measured":
        sim.control_action("instruments", {"signals": {"supply_c": 34}}, installation="test")
    else:
        sim.model_action("supply", {"setpoint_c": 34}, sim._model_lab.revision)
    sim.model_action("site", {"profile": {"schema_version": 1}}, sim._model_lab.revision)
    sim = Simulation.from_state(sim.export_state())
    authorize(sim)
    until = sim._model_lab.supply_uncertain_until
    assert until == 1800
    sim.control_action("reset_fault", {}, installation="test")
    sim.step(until - 1)
    with pytest.raises(ValueError, match="supply_settling"):
        start(sim)
    assert not sim._model_lab.trial.counts
    sim.step(1)
    start(sim)
    assert sim._model_lab.trial.current["phase"] == "heating"


@pytest.mark.parametrize("action,payload,reason", [
    ("instruments", {"signals": {"supply_c": 34}}, "supply_changed"),
    ("instruments", {"signals": {"supply_online": False}}, "supply_measurement_missing"),
    ("window", {"room": "main", "contact": "window", "open": True}, "ventilation_disturbance"),
    ("room_sensor", {"room": "main", "online": False}, "comfort_or_sensor_limit"),
])
def test_disturbed_afterheat_is_invalidated_and_consumes_one_trial(action, payload, reason):
    sim = ready()
    authorize(sim)
    start(sim)
    sim.step(sim._model_lab.trial.current["heat_end"])
    assert sim._model_lab.trial.current["phase"] == "cooling"
    sim.control_action(action, payload, installation="test")
    trial = sim._model_lab.trial
    assert trial.current is None and trial.journal[-1]["reason"] == reason
    assert list(trial.counts.values()) == [1]
    restarted = Simulation.from_state(sim.export_state())
    assert restarted._model_lab.trial.counts == trial.counts
    assert all(row["event"] != "completed" for row in restarted._model_lab.trial.journal)


def test_connected_neighbor_requires_authorization_and_an_admissible_target():
    sim = ready()
    profile = {"schema_version": 1, "links": [
        {"room_a": "main", "room_b": "neighbor", "link_type": "open", "empirical_air_conductance_w_k": 100}
    ]}
    sim.model_action("site", {"profile": profile}, sim._model_lab.revision)
    authorize(sim, rooms=["main"])
    with pytest.raises(ValueError, match="group_outside_authorized_rooms"):
        start(sim)
    authorize(sim)
    with pytest.raises(ValueError, match="comfort_or_sensor_limit"):
        start(sim)
    assert not sim._model_lab.trial.counts


def test_future_target_drop_during_afterheat_blocks_trial_before_any_pulse():
    sim = ready()
    config = sim.configuration()
    program = next(p for p in config["programs"] if p["id"] == "comfort")
    morning = program["points"][0]
    program["points"].append(dict(morning, id="early_drop", local_time="07:10", nominal_c=18.5))
    sim.configure(config)
    authorize(sim)
    before = sim._actuators.serialize()
    with pytest.raises(ValueError, match="comfort or time"):
        start(sim)
    assert sim._actuators.serialize() == before and not sim._model_lab.trial.counts


def test_initial_thermal_state_changes_pulse_and_observation_durations():
    cold, settled = ready(), ready()
    settled.step(1800)
    durations = []
    for sim in (cold, settled):
        authorize(sim)
        start(sim)
        trial = sim._model_lab.trial.current
        durations.append((trial["heat_end"] - trial["started"], trial["cool_end"] - trial["heat_end"]))
    assert durations[0][0] != durations[1][0] and durations[0][1] != durations[1][1]


def test_elapsed_window_includes_the_european_clock_change():
    from datetime import UTC, datetime
    resolver = ready()._resolver
    # In Berlin the civil interval 01:00–04:00 lasts two hours in spring, four in autumn.
    for month, day, elapsed in [(3, 29, 7200), (10, 25, 14400)]:
        start = datetime(2026, month, day, 1, tzinfo=resolver.timezone).astimezone(UTC)
        assert (resolver.civil_window_end(start, 240) - start).total_seconds() == elapsed
