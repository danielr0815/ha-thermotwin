"""EST-07 timing from committed heat, the issue-time targets and explicit uncertainty."""

from copy import deepcopy
from datetime import timedelta
from types import SimpleNamespace

import pytest

from custom_components.thermotwin.model_reports import (
    _TimelineSample,
    _afterheat,
    _arrival,
    model_report,
    target_timeline,
)
from custom_components.thermotwin.observe_store import instant
from custom_components.thermotwin.simulation import Simulation


def _report(sim):
    forecasts = sim._model_lab.forecast(sim)
    return target_timeline(sim, [row.as_dict() for row in forecasts])


def _main(projection):
    return next(row for row in projection if row["room"] == "main")


def test_future_target_lift_setback_and_preheat_use_only_known_plan(tmp_path):
    sim = Simulation()
    config = sim.configuration()
    program = next(item for item in config["programs"] if item["id"] == "comfort")
    program["points"][0].update(nominal_c=19.0, maximum_offset_k=1.0)
    week = [1, 2, 3, 4, 5]
    program["points"].extend([
        dict(id="planned_lift", local_time="07:12", weekdays=week, nominal_c=20., minimum_offset_k=.5, maximum_offset_k=.6),
        dict(id="planned_setback", local_time="08:25", weekdays=week, nominal_c=18.5, minimum_offset_k=.5, maximum_offset_k=.4),
    ])
    sim.configure(config)
    sim.control_action("commission", {"preset": "reference"}, installation="test")
    sim.model_action("enable", {}, 0)
    sim.control_action("mode", {"mode": "CONTROL"}, installation="test")
    seq = sim._actuators
    plan = {"plan_id": "issued-heat", "instance_id": "test", "generation": seq.generation,
            "config_version": seq.config_version, "revision": 1, "issued_at": 0, "valid_until": 600,
            "starts_at": 0, "duty": 80, "groups": ["valve_main"]}
    sim.control_action("plan", {"plan": plan}, installation="test")
    before = deepcopy(seq.serialize())
    observer = SimpleNamespace(directory=tmp_path)
    issued = model_report(sim, observer, "issue", {})
    assert seq.serialize() == before
    main = _main(issued["timeline"])
    assert main["sample_resolution_seconds"] == 300
    first, lift, setback = main["target_sections"][:3]
    assert first["ends_at"] == lift["starts_at"]
    assert lift["source_id"] == "planned_lift"
    assert lift["transition"] == "increase" and setback["transition"] == "decrease"
    assert lift["minimum_c"] == 19.5 and lift["nominal_c"] == 20.0
    assert instant(lift["nominal_deadline"]) == instant(lift["starts_at"]) + timedelta(hours=2)
    assert instant(lift["scheduled_preheat_at"]) < instant(lift["starts_at"])
    assert lift["preheat_reason"] == "committed_m3_heat"
    assert lift["coasting_projection"]["ends_at"] == setback["starts_at"]
    assert setback["scheduled_preheat_at"] is None
    assert setback["preheat_reason"] == "target_transition_conflict"
    assert main["afterheat"]["peak"]["from"] is not None
    assert instant(main["afterheat"]["peak"]["starts_at"]) > instant(lift["scheduled_preheat_at"])
    assert lift["end_air_half_band_k"] >= lift["start_air_half_band_k"] > 0
    assert all(row["plan"]["comfort"] == issued["timeline"] for row in issued["forecasts"])
    assert model_report(sim, observer, "report", {})["timeline"] == issued["timeline"]


def test_open_window_recovery_needs_confirmed_closure_and_retains_uncertainty():
    sim = Simulation()
    sim.model_action("enable", {}, 0)
    sim.set_window(True, room="main")
    sim.step(90)
    opened = _main(_report(sim))["ventilation_recovery"]
    assert opened == {"status": "open", "reason": "window_close_unknown", "from": None, "to": None}
    original_forecasts = sim._model_lab.forecast(sim)
    sim.set_window(False, room="main")
    sim.step(60)
    with pytest.raises(ValueError, match="this simulation snapshot"):
        target_timeline(sim, [row.as_dict() for row in original_forecasts])
    main = _main(_report(sim))
    recovery = main["ventilation_recovery"]
    assert main["window_mode"] == "recovery"
    assert recovery["reference"] == "m1_minimum_after_confirmed_close"
    assert recovery["threshold_c"] == main["minimum_c"]
    assert instant(recovery["controller_recovery_until"]) > sim._now
    assert recovery["status"] in {"bounded", "open"}
    if recovery["to"]:
        assert instant(recovery["to"]) >= sim._now


def test_delayed_peak_and_passive_phase_end_are_bracketed_on_grid():
    sim = Simulation()
    issue = sim._now
    grid = [issue + timedelta(minutes=5 * n) for n in range(6)]
    samples = [_TimelineSample(at, {"main": 20.0}, {"main": floor}, {"main": .03}, {"main": .03})
               for at, floor in zip(grid, (21.5, 22.0, 22.4, 21.3, 20.2, 20.05), strict=True)]
    phase = _afterheat(sim, samples, "main", [(grid[0], grid[1])])
    assert phase["peak"]["status"] == "bounded"
    assert instant(phase["peak"]["from"]) == grid[1]
    assert instant(phase["peak"]["to"]) == grid[3]
    assert instant(phase["end"]["from"]) == grid[3]
    assert instant(phase["end"]["to"]) == grid[4]


def test_temperature_crossings_use_band_and_respect_exclusive_target_end():
    sim = Simulation()
    issue = sim._now
    grid = [issue + timedelta(minutes=5 * n) for n in range(4)]
    samples = [_TimelineSample(at, {"main": air}, {}, {"main": .2}, {})
               for at, air in zip(grid, (18.7, 19.9, 20.12, 21.0), strict=True)]
    stop_at_boundary = _arrival(sim, samples[:-1], "main", 20.)
    assert stop_at_boundary == {"status": "open", "reason": "lower_band_below_target", "from": sim._local(grid[0]), "to": None}
    across_entire_window = _arrival(sim, samples, "main", 20.)
    assert across_entire_window["status"] == "bounded"
    assert instant(across_entire_window["to"]) == grid[3]
