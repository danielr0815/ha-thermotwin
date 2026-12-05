"""Contract tests for the configurable synthetic controller and civil target clock."""

from copy import deepcopy
from datetime import datetime
import json

import pytest

from custom_components.thermotwin.simulation import Simulation


def _point(key, time, nominal, weekdays=None, low=0.5, high=0.3):
    return {
        "id": key, "weekdays": weekdays or [1, 2, 3, 4, 5, 6, 7], "local_time": time,
        "nominal_c": nominal, "minimum_offset_k": low, "maximum_offset_k": high,
    }


def _preview(simulation, text, room="main"):
    result = simulation.preview(datetime.fromisoformat(text))
    return next(row for row in result if row["id"] == room)


def _override(key, start, end, priority=0, **target):
    return {
        "id": key, "room_ids": ["main"], "starts_at": start, "ends_at": end, "timezone": "Europe/Berlin",
        "priority": priority, "reason": key, "kind": "party", "targets": {"main": target},
    }


def test_default_snapshots_preview_and_json_replay_agree():
    simulation = Simulation("UTC")
    simulation.step(150)
    snapshot = simulation.snapshot()
    assert snapshot["time"] == "2026-01-05T07:02:30+00:00"
    preview = simulation.preview(datetime.fromisoformat(snapshot["time"]))
    for expected, readings in zip(preview, snapshot["rooms"], strict=True):
        assert {key: readings[key] for key in expected} == expected
    assert Simulation.from_state(json.loads(json.dumps(simulation.export_state())), restart=False).snapshot() == snapshot


def test_configure_keeps_temperatures_and_group_travel_under_stable_ids():
    simulation = Simulation()
    simulation.step(120)
    before = simulation.snapshot()
    configuration = simulation.configuration()
    configuration["rooms"][0]["name"] = "New name"
    configuration["circuits"].append({
        "id": "loop_main_2", "name": "Second physical circuit", "room_id": "main", "valve_group": "valve_main",
    })
    simulation.configure(configuration)
    after = simulation.snapshot()
    assert after["rooms"][0]["name"] == "New name"
    assert after["room_temperature"] == before["room_temperature"]
    assert after["valve_opening"] == before["valve_opening"]
    first, second = [row for row in after["circuits"] if row["room_id"] == "main"]
    assert first["valve_command"] == second["valve_command"]
    assert first["valve_opening"] == second["valve_opening"]
    assert first["effective_flow"] == second["effective_flow"] > 0
    assert after["total_effective_flow"] <= 1


def test_shared_valve_is_blocked_by_every_served_room_upper_limit():
    simulation = Simulation()
    configuration = simulation.configuration()
    configuration["circuits"][1]["valve_group"] = "valve_main"
    simulation.configure(configuration)
    assert simulation.snapshot()["rooms"][0]["target_nominal"] == 20
    assert simulation.snapshot()["rooms"][1]["target_nominal"] == 18.5
    assert all(not row["valve_command"] for row in simulation.snapshot()["circuits"])
    assert not simulation.snapshot()["pump_on"]
    simulation.step(1846)
    assert all(row["valve_command"] for row in simulation.snapshot()["circuits"])
    assert all(row["effective_flow"] > 0 for row in simulation.snapshot()["circuits"])


def test_late_edit_and_copy_keep_nominal_deadline_through_restart():
    simulation = Simulation()
    simulation.step(3600)
    old = simulation.snapshot()["rooms"][0]
    configuration = simulation.configuration()
    configuration["programs"].append(deepcopy(configuration["programs"][0]))
    configuration["programs"][-1].update(id="copy", name="copy")
    configuration["programs"][-1]["points"][0]["minimum_offset_k"] = 0.1
    configuration["rooms"][0]["program_id"] = "copy"
    simulation.configure(configuration)
    edited = simulation.snapshot()["rooms"][0]
    assert edited["target_min"] == 19.9
    assert edited["start_minimum_at"] == "2026-01-05T08:00:00+01:00"
    assert edited["comfort_episode_id"] == old["comfort_episode_id"]
    assert edited["target_deadline"] == old["target_deadline"] == "2026-01-05T09:00:00+01:00"
    restarted = Simulation.from_state(json.loads(json.dumps(simulation.export_state())))
    assert restarted.snapshot()["target_deadline"] == "2026-01-05T09:00:00+01:00"
    configuration["programs"][-1]["points"][0]["nominal_c"] = 21
    restarted.configure(configuration)
    assert restarted.snapshot()["target_deadline"] == "2026-01-05T10:00:00+01:00"


def test_civil_gap_and_fold_follow_contiguous_week_points():
    simulation = Simulation()
    configuration = simulation.configuration()
    configuration["programs"][0]["points"] = [
        _point("prior", "22:00", 18, [6]),
        _point("gap1", "02:10", 20, [7]),
        _point("gap2", "02:45", 21, [7]),
        _point("day", "08:00", 19, [7]),
    ]
    simulation.configure(configuration)
    for moment, value in (
        ("2026-03-29T01:59:59+01:00", 18),
        ("2026-03-29T03:00:00+02:00", 21),
        ("2026-03-30T00:00:00+02:00", 19),
        ("2026-10-25T02:11:00+02:00", 20),
        ("2026-10-25T02:50:00+02:00", 21),
        ("2026-10-25T02:00:00+01:00", 18),
        ("2026-10-25T02:11:00+01:00", 20),
        ("2026-10-25T02:50:00+01:00", 21),
    ):
        assert _preview(simulation, moment)["target_nominal"] == value
    assert _preview(simulation, "2026-03-29T03:00:00+02:00")["target_deadline"] == "2026-03-29T05:00:00+02:00"
    assert _preview(simulation, "2026-10-25T02:11:00+02:00")["target_deadline"] == "2026-10-25T03:10:00+01:00"


def test_party_values_freeze_and_priority_and_revision_only_select_winner():
    simulation = Simulation()
    config = simulation.configuration()
    config["overrides"] = [
        _override("first", "2026-01-05T06:45:00+01:00", "2026-01-05T09:00:00+01:00", nominal_delta_k=0.5),
        _override("second", "2026-01-05T06:50:00+01:00", "2026-01-05T09:00:00+01:00", nominal_delta_k=1.5),
        _override("priority", "2026-01-05T07:20:00+01:00", "2026-01-05T07:30:00+01:00", priority=5, nominal_c=23),
    ]
    simulation.configure(config)
    assert simulation.snapshot()["rooms"][0]["active_override_id"] == "second"
    assert simulation.snapshot()["rooms"][0]["displaced_override_ids"] == ["first"]
    assert simulation.snapshot()["target_nominal"] == 20
    assert _preview(simulation, "2026-01-05T07:20:00+01:00")["target_nominal"] == 23
    assert _preview(simulation, "2026-01-05T07:30:00+01:00")["target_nominal"] == 20
    edited = simulation.configuration()
    edited["programs"][0]["points"][0]["nominal_c"] = 18
    edited["overrides"][1]["targets"]["main"]["resolved_nominal_c"] = 29
    simulation.configure(edited)
    assert simulation.configuration()["overrides"][1]["targets"]["main"]["resolved_nominal_c"] == 20
    assert simulation.configuration()["overrides"][1]["starts_at"] == "2026-01-05T05:50:00+00:00"
    assert _preview(simulation, "2026-01-05T09:00:00+01:00")["target_nominal"] == 18
    assert _preview(simulation, "2026-01-05T08:59:59+01:00")["transition_conflict"]
    restarted = Simulation.from_state(json.loads(json.dumps(simulation.export_state())), restart=False)
    assert restarted.snapshot() == simulation.snapshot()
    assert restarted.reset().configuration() == simulation.configuration()


def test_future_party_inherits_the_program_at_its_activation():
    simulation = Simulation()
    config = simulation.configuration()
    config["overrides"] = [
        _override("party", "2026-01-05T07:01:00+01:00", "2026-01-05T09:00:00+01:00", nominal_delta_k=1),
    ]
    simulation.configure(config)
    assert _preview(simulation, "2026-01-05T07:01:00+01:00")["target_nominal"] == 21
    config = simulation.configuration()
    config["programs"][0]["points"][0].update(nominal_c=21, minimum_offset_k=0.25)
    simulation.configure(config)
    expected = _preview(simulation, "2026-01-05T07:01:00+01:00")
    assert (expected["target_nominal"], expected["target_min"]) == (22, 21.75)
    simulation.step(60)
    config = simulation.configuration()
    config["overrides"][0]["reason"] = "reason edited while active"
    config["programs"][0]["points"][0].update(nominal_c=20, minimum_offset_k=0.5)
    simulation.configure(config)
    assert (simulation.snapshot()["target_nominal"], simulation.snapshot()["target_min"]) == (22, 21.75)


def test_hidden_override_changes_diagnostics_without_restarting_long_winner():
    simulation = Simulation()
    config = simulation.configuration()
    config["overrides"] = [
        _override("A", "2026-02-01T00:00:00+01:00", "2026-03-01T00:00:00+01:00", priority=2, nominal_c=22),
        _override("B", "2026-02-15T00:00:00+01:00", "2026-02-24T00:00:00+01:00", priority=1, nominal_c=21),
    ]
    simulation.configure(config)
    for day, displaced in (("2026-02-14", []), ("2026-02-16", ["B"]), ("2026-02-25", [])):
        target = _preview(simulation, f"{day}T08:30:00+01:00")
        assert target["active_override_id"] == "A"
        assert target["displaced_override_ids"] == displaced
        assert target["comfort_episode_id"] == "main/2026-01-31T23:00:00+00:00"
        assert target["target_starts_at"] == "2026-02-01T00:00:00+01:00"
        assert target["target_ends_at"] == "2026-03-01T00:00:00+01:00"
        assert target["target_deadline"] == "2026-02-01T02:00:00+01:00"


def test_next_lower_after_long_override_does_not_depend_on_preview_order():
    def configured():
        simulation = Simulation()
        config = simulation.configuration()
        override = _override(
            "same_band", "2026-02-01T10:00:00+01:00", "2026-02-28T21:40:00+01:00", nominal_c=20,
        )
        override["kind"] = "exception"
        config["overrides"] = [override]
        simulation.configure(config)
        return simulation

    start = "2026-02-01T10:00:00+01:00"
    near_end = "2026-02-28T21:30:00+01:00"
    chronological = configured()
    reversed_order = configured()
    first_early = _preview(chronological, start)
    last_late = _preview(chronological, near_end)
    first_late = _preview(reversed_order, near_end)
    last_early = _preview(reversed_order, start)
    assert first_early == last_early
    assert first_late == last_late
    assert first_late["next_lower_at"] == "2026-02-28T22:00:00+01:00"
    assert first_late["transition_conflict"]


def test_zones_separate_primary_room_regulated_members_and_physical_path():
    simulation = Simulation()
    config = simulation.configuration()
    config["zones"] = [{"id": "living", "name": "Wohnzone"}]
    config["rooms"][0].update(zone_id="living", temperature_sensor="virtual:healthy")
    config["rooms"][1].update(zone_id="living", program_id="comfort")
    config["rooms"].append({"id": "passage", "name": "Flur", "program_id": "comfort", "temperature_sensor": None})
    config["circuits"][0].update(zone_id="living", path_room_ids=["main", "passage"])
    simulation.configure(config)
    configuration = simulation.configuration()
    assert configuration["zones"] == [{"id": "living", "name": "Wohnzone"}]
    snapshot = simulation.snapshot()
    circuits = {row["id"]: row for row in snapshot["circuits"]}
    assert circuits["loop_main"]["room_id"] == "main"
    assert circuits["loop_main"]["zone_id"] == circuits["loop_neighbor"]["zone_id"] == "living"
    assert circuits["loop_main"]["path_room_ids"] == ["main", "passage"]
    assert snapshot["rooms"][2]["room_temperature"] is None
    assert snapshot["rooms"][2]["reason"] == "temperature_unavailable"
    simulation.step(1846)
    circuits = {row["id"]: row for row in simulation.snapshot()["circuits"]}
    assert not circuits["loop_main"]["valve_command"]
    assert circuits["loop_main"]["effective_flow"] == 0
    assert circuits["loop_neighbor"]["valve_command"]
    assert circuits["loop_neighbor"]["effective_flow"] > 0
    restored = Simulation.from_state(json.loads(json.dumps(simulation.export_state())), restart=False)
    assert restored.configuration() == configuration
    assert restored.snapshot() == simulation.snapshot()
    for section, field, value in (
        ("rooms", "zone_id", "missing"),
        ("circuits", "zone_id", "missing"),
        ("circuits", "path_room_ids", ["missing"]),
    ):
        invalid = deepcopy(configuration)
        invalid[section][0][field] = value
        with pytest.raises(ValueError):
            simulation.configure(invalid)
    assert simulation.configuration() == configuration


@pytest.mark.parametrize("reason", ["upper", "ungemessen"])
def test_pump_waits_for_a_blocked_physical_path_while_other_valve_remains_open(reason):
    simulation = Simulation()
    config = simulation.configuration()
    config["rooms"][1]["program_id"] = "comfort"
    config["programs"][0]["points"][0]["nominal_c"] = 24
    simulation.configure(config)
    simulation.step(1980)
    before = simulation.snapshot()
    assert before["pump_on"]
    assert [row["valve_opening"] for row in before["circuits"]] == [1, 1]
    assert [row["effective_flow"] for row in before["circuits"]] == [0.5, 0.5]
    if reason == "upper":
        simulation.set_program("reduced")
    else:
        config["rooms"][0]["temperature_sensor"] = None
        simulation.configure(config)
    paused = simulation.snapshot()
    assert not paused["pump_on"]
    assert paused["pump_hold_reason"] == "closing_blocked_valve"
    assert [row["valve_command"] for row in paused["circuits"]] == [False, True]
    assert [row["effective_flow"] for row in paused["circuits"]] == [0, 0]
    simulation.step(10)
    if reason == "upper":
        simulation.set_program("comfort")
    else:
        config["rooms"][0]["temperature_sensor"] = "virtual:main"
        simulation.configure(config)
    assert not simulation.snapshot()["pump_on"]
    simulation.step(169)
    replay = Simulation.from_state(simulation.export_state(), restart=False)
    assert replay.snapshot() == simulation.snapshot()
    assert not replay.snapshot()["pump_on"]
    assert replay.snapshot()["circuits"][0]["valve_opening"] > 0
    replay.step(1)
    after = replay.snapshot()
    assert after["pump_on"]
    assert after["pump_hold_reason"] is None
    assert after["circuits"][0]["valve_opening"] == 0
    assert [row["effective_flow"] for row in after["circuits"]] == [0, 1]
    assert after["pulse_id"] == before["pulse_id"]


def test_week_preview_returns_actual_dst_and_override_intervals():
    simulation = Simulation()
    config = simulation.configuration()
    config["programs"][0]["points"] = [
        _point("prior", "22:00", 18, [6]),
        _point("fold1", "02:10", 20, [7]),
        _point("fold2", "02:45", 21, [7]),
        _point("day", "08:00", 19, [7]),
    ]
    config["overrides"] = [
        _override("late", "2026-10-25T02:40:00+01:00", "2026-10-25T02:50:00+01:00", nominal_c=22),
    ]
    simulation.configure(config)
    week = simulation.preview_week("main", datetime.fromisoformat("2026-10-25T12:00:00Z"))
    assert week["timezone"] == "Europe/Berlin"
    assert len(week["days"]) == 7
    assert week["days"][0]["date"] == "2026-10-19"
    assert week["days"][-1]["date"] == "2026-10-25"
    sunday = week["days"][-1]["segments"]
    assert [(row["at"][11:], row["target_nominal"]) for row in sunday] == [
        ("00:00:00+02:00", 18), ("02:10:00+02:00", 20), ("02:45:00+02:00", 21),
        ("02:00:00+01:00", 18), ("02:10:00+01:00", 20), ("02:40:00+01:00", 22),
        ("02:50:00+01:00", 21), ("08:00:00+01:00", 19),
    ]
    spring = simulation.preview_week("main", datetime.fromisoformat("2026-03-29T12:00:00Z"))
    assert [(row["at"][11:], row["target_nominal"]) for row in spring["days"][-1]["segments"]] == [
        ("00:00:00+01:00", 18), ("03:00:00+02:00", 21), ("08:00:00+02:00", 19),
    ]


def test_migration_and_invalid_schemas_are_atomic():
    simulation = Simulation()
    previous = simulation.export_state()
    original = simulation.configuration()
    old = deepcopy(original)
    old["schema_version"] = 1
    for program in old["programs"]:
        for point in program["points"]:
            point["minimum_c"] = point["nominal_c"] - point.pop("minimum_offset_k")
            point["maximum_c"] = point["nominal_c"] + point.pop("maximum_offset_k")
    broken = deepcopy(old)
    broken["programs"][0]["points"][0]["minimum_c"] = 25
    with pytest.raises(ValueError, match="nonnegative"):
        simulation.configure(broken)
    assert simulation.export_state() == previous
    simulation.configure(old)
    assert simulation.configuration()["schema_version"] == 2
    assert simulation.snapshot()["target_min"] == 19.5
    assert simulation.snapshot()["target_max"] == 20.3

    invalid_configurations = [deepcopy(original) for _ in range(5)]
    invalid_configurations[0]["rooms"][0]["program_id"] = "missing"
    invalid_configurations[1]["programs"][0]["points"][0]["maximum_offset_k"] = float("nan")
    invalid_configurations[2]["programs"][0]["points"][0]["weekdays"] = [True]
    invalid_configurations[3]["circuits"][0]["room_id"] = "missing"
    invalid_configurations[4]["timezone"] = "No/Zone"
    previous = simulation.export_state()
    for invalid in invalid_configurations:
        with pytest.raises(ValueError):
            simulation.configure(invalid)
        assert simulation.export_state() == previous


def test_legacy_m0_checkpoint_migrates():
    simulation = Simulation()
    simulation.step(300)
    modern = simulation.export_state()
    old = {
        "version": 1, "seconds": modern["seconds"], "program": "comfort", "neighbor_program": "comfort",
        "window": modern["windows"]["main"],
        "actuators": {
            key: value for key, value in modern["actuators"].items() if key not in {"valves", "interlocked_groups"}
        },
    }
    for key in ("plant", "reference"):
        old[key] = {f"{room}_{field}": value for room, state in modern[key].items() for field, value in state.items()}
    for group, valve in modern["actuators"]["valves"].items():
        old["actuators"].update({f"{group[6:]}_{field}": value for field, value in valve.items()})
    restarted = Simulation.from_state(old, restart=False)
    assert restarted.export_state() == modern
    assert _preview(restarted, "2026-01-05T21:59:59+01:00", room="neighbor")["target_nominal"] == 20
    assert _preview(restarted, "2026-01-05T22:00:00+01:00", room="neighbor")["target_nominal"] == 18.5


def test_references_and_weekly_points_scale_beyond_fixture_size():
    simulation = Simulation()
    config = simulation.configuration()
    config["programs"][0]["points"] = [
        _point(f"point_{index}", f"{(index % 1440) // 60:02}:{index % 60:02}", 20 + index % 2, [1 + index // 1440])
        for index in range(10000)
    ]
    config["rooms"] += [
        {"id": f"room_{index}", "name": f"Room {index}", "program_id": "comfort"} for index in range(28)
    ]
    config["circuits"] += [
        {"id": f"loop_{index}", "name": f"Circuit {index}", "room_id": f"room_{index % 28}",
         "valve_group": f"valve_{index % 20}"}
        for index in range(58)
    ]
    simulation.configure(config)
    simulation.step(3600)
    assert len(simulation.configuration()["programs"][0]["points"]) == 10000
    assert len(simulation.snapshot()["rooms"]) == 30
    assert len(simulation.snapshot()["circuits"]) == 60
