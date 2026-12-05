"""Directed air and tracer references for AT-30 and AT-31."""

from dataclasses import replace
import json
from math import exp, fsum

import pytest

from custom_components.thermotwin.thermal_air import OUTDOORS, AirFlow, RoomLink, RoomVolume
from custom_components.thermotwin.thermal_model import (
    FloorThermal, RoomThermal, ThermalControls, ThermalDisturbances, ThermalModel,
)
from custom_components.thermotwin.thermal_water import HeatingCircuit


def _room(room, volume=30, **overrides):
    geometry = RoomVolume.from_geometry(volume_m3=volume)
    return replace(RoomThermal(room, 12_000, 30_000, 0, 0, 30, geometry, empirical_solar_w=0), **overrides)


def test_at30_reciprocal_indoor_mixing_reuses_thermal_and_tracer_flows(record_property):
    # Reciprocal door exchange with no outside connection. Both tracers
    # preserve their volume-weighted mass except for explicitly added sources.
    model = ThermalModel(
        (_room("a"), _room("b")), (), links=(RoomLink("a", "b", "open", open_exchange_kg_s=.06),),
    )
    state = model.initial_state({"a": 25, "b": 15}, co2_ppm={"a": 1200, "b": 400},
                                humidity_g_m3={"a": 12, "b": 4})
    inputs = ThermalDisturbances(
        outdoor_c=5, co2_source_m3_s={"a": 0.000006, "b": 0}, humidity_source_g_s={"a": .006, "b": 0},
    )
    result = model.advance(state, 300, ThermalControls(), inputs, max_step_s=3)
    q = .06 / 1.204
    decay_t = 2 * 1005 * .06 / 12000
    decay_c = 2 * q / 30
    expected_a = 20 + 5 * exp(-decay_t * 300)
    co2_mean = 800 + 6 / 60 * 300
    co2_diff = 800 * exp(-decay_c * 300) + (6 / 30) * (1 - exp(-decay_c * 300)) / decay_c
    expected_co2 = co2_mean + co2_diff / 2
    assert result.state.air_c["a"] == pytest.approx(expected_a, abs=.015)
    assert fsum(result.state.air_c.values()) == pytest.approx(40, abs=1e-10)
    assert result.state.co2_ppm["a"] == pytest.approx(expected_co2, abs=1)
    assert fsum(result.state.co2_ppm.values()) == pytest.approx(co2_mean * 2, abs=1e-10)
    assert fsum(result.state.humidity_g_m3.values()) == pytest.approx(16 + .006 * 300 / 30)
    assert result.state.co2_ppm["a"] < state.co2_ppm["a"]
    assert result.diagnostics.quantitative_co2_rooms == ("a", "b")
    assert result.diagnostics.air_mass_residual_kg_s == {"a": 0.0, "b": 0.0, OUTDOORS: 0.0}
    assert not result.diagnostics.ventilation_paths
    record_property("air_reference_and_model_c", [expected_a, result.state.air_c["a"]])
    record_property("co2_reference_and_model_ppm", [expected_co2, result.state.co2_ppm["a"]])


def test_at30_directional_three_room_exterior_loop_and_invalid_balance(record_property):
    model = ThermalModel((_room("a"), _room("b"), _room("c")), (), links=(
        RoomLink("a", "b", "open"), RoomLink("b", "c", "open"),
    ))
    state = model.initial_state(
        {"a": 22, "b": 22, "c": 22}, co2_ppm=dict.fromkeys(("a", "b", "c"), 1100),
    )
    flows = (AirFlow(OUTDOORS, "a", .06), AirFlow("a", "b", .06), AirFlow("b", "c", .06),
             AirFlow("c", OUTDOORS, .06))
    inputs = ThermalDisturbances(
        outdoor_c=10, outdoor_co2_ppm=400, window_open={"a": True, "c": True},
        co2_source_m3_s=dict.fromkeys(("a", "b", "c"), 0), air_flows=flows, pressure_or_wind_known=True,
    )
    result = model.advance(state, 600, ThermalControls(), inputs, max_step_s=3)
    x = .06 / 1.204 / 30 * 600
    for i, key in enumerate(("a", "b", "c")):
        series = (1, 1 + x, 1 + x + x * x / 2)[i]
        expected = 400 + 700 * exp(-x) * series
        assert result.state.co2_ppm[key] == pytest.approx(expected, abs=1)
    assert result.state.air_c["a"] < result.state.air_c["b"] < result.state.air_c["c"]
    assert not {"empirical_shared_ventilation", "empirical_window_temperature"} & set(result.diagnostics.input_assumptions)
    assert result.diagnostics.ventilation_paths == (("a", "b", "c"),)
    assert max(map(abs, result.diagnostics.air_mass_residual_kg_s.values())) == 0
    record_property("directed_loop_air_c", result.state.air_c)
    record_property("directed_loop_co2_ppm", result.state.co2_ppm)
    record_property("directed_loop_mass_residual_kg_s_by_node", result.diagnostics.air_mass_residual_kg_s)

    with pytest.raises(ValueError, match="unbalanced airflow"):
        model.advance(state, 600, ThermalControls(), replace(inputs, air_flows=flows[:-1]))
    with pytest.raises(ValueError, match="outdoor airflow requires"):
        model.advance(state, 600, ThermalControls(), replace(inputs, window_open={"a": True}))
    with pytest.raises(ValueError):
        AirFlow("a", "b", -.1)
    with pytest.raises(ValueError, match="duplicate room link"):
        replace(model, links=(*model.links, RoomLink("b", "a", "wall", thermal_conductance_w_k=2)))
    assert ThermalDisturbances.from_dict(json.loads(json.dumps(inputs.to_dict()))) == inputs


def test_at30_wall_conduction_and_door_air_remain_distinct():
    rooms = (_room("a"), _room("b", air_capacity_j_k=32_000))
    wall = RoomLink("a", "b", "wall", thermal_conductance_w_k=10)
    model = ThermalModel(rooms, (), links=(wall,))
    door = replace(wall, link_type="door", open_exchange_kg_s=.06, open_probability=.8)
    with_door = replace(model, links=(door,))
    inputs = ThermalDisturbances(outdoor_c=0, co2_source_m3_s={"a": 0, "b": 0}, doors_open={("a", "b"): False})
    assert ThermalDisturbances.from_dict(json.loads(json.dumps(inputs.to_dict()))) == inputs
    initial = model.initial_state({"a": 30, "b": 20}, co2_ppm={"a": 1000, "b": 500})
    initial_door = with_door.initial_state(initial.air_c, co2_ppm=initial.co2_ppm)
    direct = model.advance(initial, 600, ThermalControls(), replace(inputs, doors_open={}))
    shut = with_door.advance(initial_door, 600, ThermalControls(), inputs)
    opened = with_door.advance(initial_door, 600, ThermalControls(), replace(inputs, doors_open={("a", "b"): True}))
    assert shut.state.air_c == direct.state.air_c
    assert direct.state.co2_ppm == initial.co2_ppm
    assert opened.state.co2_ppm["a"] < direct.state.co2_ppm["a"]
    assert opened.state.air_c["a"] < shut.state.air_c["a"] < initial.air_c["a"]
    for result in (direct, shut, opened):
        assert 12_000 * result.state.air_c["a"] + 32_000 * result.state.air_c["b"] == pytest.approx(1_000_000)


def test_at31_geometry_grouped_subroom_limits_and_unknown_door():
    zone_a = replace(_room("zone_a"), volume=RoomVolume.from_geometry(area_m2=18), sensor="zone_a-air", upper_c=24,
                     zone_id="combined")
    zone_b = replace(_room("zone_b"), volume=RoomVolume.from_geometry(area_m2=12), sensor="zone_b-air",
                     upper_c=21, zone_id="combined")
    zone_c = _room("zone_c", volume=None)
    model = ThermalModel((zone_a, zone_b, zone_c), (
        FloorThermal("floor-zone_a", "zone_a"), FloorThermal("floor-zone_b", "zone_b"),
    ), circuits=(
        HeatingCircuit("loop-zone_a", "a", (("floor-zone_a", 1.0),)),
        HeatingCircuit("loop-zone_b", "b", (("floor-zone_b", 1.0),)),
    ), links=(
        RoomLink("zone_a", "zone_b", "open", open_exchange_kg_s=.05),
        RoomLink("zone_c", "zone_b", "door", open_exchange_kg_s=.04, open_probability=.8,
                 empirical_air_conductance_w_k=5),
        RoomLink("zone_a", "zone_c", "wall", "unknown"),
    ))
    description = model.describe()
    separate = replace(model, rooms=tuple(replace(room, zone_id=room.id) for room in model.rooms))
    for variant in (description, separate.describe()):
        assert variant["rooms"]["zone_a"]["sensor"] == "zone_a-air"
        assert variant["rooms"]["zone_b"]["sensor"] == "zone_b-air"
        assert variant["rooms"]["zone_a"]["upper_c"] == 24
        assert variant["rooms"]["zone_b"]["upper_c"] == 21
        assert variant["circuits"]["loop-zone_b"]["room_id"] == "zone_b"
    volumes = [description["rooms"][room]["volume"] for room in ("zone_a", "zone_b")]
    assert fsum(item["m3"] for item in volumes) == pytest.approx(75)
    assert all(item["uncertainty_fraction"] >= .25 for item in volumes)
    assert all(item["source"] == "assumed_height_2.5_m" for item in volumes)
    assert RoomVolume.from_geometry(area_m2=12, height_m=3).source == "area_times_height"
    assert RoomVolume.from_geometry(volume_m3=36).source == "entered_volume"
    assert description["rooms"]["zone_c"]["volume"]["m3"] is None
    state = model.initial_state(
        {"zone_a": 22, "zone_b": 22, "zone_c": 19}, co2_ppm={"zone_a": 600, "zone_b": 900, "zone_c": 1100},
    )
    settings = ThermalDisturbances(outdoor_c=6, co2_source_m3_s=dict.fromkeys(model.room_ids, 0))
    unknown = model.advance(state, 60, ThermalControls(), settings)
    blocked = model.advance(state, 60, ThermalControls(), replace(settings, doors_open={("zone_b", "zone_c"): False}))
    assert not unknown.diagnostics.quantitative_co2_rooms
    assert set(blocked.diagnostics.quantitative_co2_rooms) == {"zone_a", "zone_b"}
    assert unknown.state.air_c["zone_c"] > blocked.state.air_c["zone_c"]
    assert {"door_open_probability", "unknown_room_adjacency", "missing_volume_empirical_temperature"} <= set(
        unknown.diagnostics.input_assumptions
    )
    assert unknown.diagnostics.process_uncertainty_k > blocked.diagnostics.process_uncertainty_k
    source_missing = replace(settings, doors_open={("zone_b", "zone_c"): False}, co2_source_m3_s={"zone_a": 0})
    assert not model.advance(state, 60, ThermalControls(), source_missing).diagnostics.quantitative_co2_rooms


def test_at31_empirical_connected_ventilation_counted_once_and_missing_forcing(record_property):
    base = (_room("a"), _room("b"), _room("c"))
    topology = (RoomLink("a", "b", "door", open_probability=.8), RoomLink("b", "c", "open"))
    model = ThermalModel(base, (), links=topology, cross_loss_w_k=20)
    initial = model.initial_state(dict.fromkeys(("a", "b", "c"), 20))
    controls = ThermalControls()
    inputs = ThermalDisturbances(outdoor_c=0, window_open={"a": True, "c": True})
    closed = model.advance(initial, 60, controls, replace(inputs, doors_open={("a", "b"): False}))
    possible = model.advance(initial, 60, controls, inputs)
    opened = model.advance(initial, 60, controls, replace(inputs, doors_open={("a", "b"): True}))
    assert closed.diagnostics.ventilation_paths == ()
    assert possible.diagnostics.ventilation_paths == opened.diagnostics.ventilation_paths == (("a", "b", "c"),)
    assert possible.diagnostics.confirmed_ventilation_paths == ()
    assert opened.diagnostics.confirmed_ventilation_paths == (("a", "b", "c"),)
    assert "empirical_shared_ventilation" in opened.diagnostics.input_assumptions
    assert "door_open_probability" in possible.diagnostics.input_assumptions
    assert opened.state.air_c["a"] == pytest.approx(20 * 200 / (200 + 30 + 10))
    assert opened.state.air_c["c"] == pytest.approx(opened.state.air_c["a"])
    assert opened.state.air_c["a"] < closed.state.air_c["a"]
    assert opened.state.air_c["b"] == pytest.approx(20)
    flows = (AirFlow(OUTDOORS, "a", .04), AirFlow("a", "b", .04), AirFlow("b", "c", .04),
             AirFlow("c", OUTDOORS, .04))
    unsupported = model.advance(initial, 60, controls, replace(inputs, air_flows=flows))
    assert unsupported.state == possible.state
    assert "exterior_airflow_unsubstantiated" in unsupported.diagnostics.input_assumptions
    with pytest.raises(ValueError, match="confirmed open air link"):
        model.advance(initial, 60, controls, replace(inputs, air_flows=flows, pressure_or_wind_known=True))
    record_property("temperatures_closed_possible_confirmed_c",
                    [result.state.air_c for result in (closed, possible, opened)])


def test_empirical_open_link_survives_geometry_until_actual_air_exchange_is_available():
    rooms = (_room("a", volume=None), _room("b", volume=None))
    link = RoomLink("a", "b", "open", empirical_air_conductance_w_k=20)
    empirical = ThermalModel(rooms, (), links=(link,))
    geometry = tuple(replace(room, volume=RoomVolume.from_geometry(volume_m3=30)) for room in rooms)
    with_geometry = replace(empirical, rooms=geometry)
    quantitative = replace(with_geometry, links=(replace(link, open_exchange_kg_s=.03),))
    only_exchange = replace(quantitative, links=(replace(quantitative.links[0], empirical_air_conductance_w_k=0),))
    inputs = ThermalDisturbances(
        outdoor_c=0, co2_source_m3_s={"a": 0, "b": 0}, humidity_source_g_s={"a": 0, "b": 0},
    )

    def advance(model):
        state = model.initial_state({"a": 30, "b": 10}, co2_ppm={"a": 900, "b": 400},
                                    humidity_g_m3={"a": 12, "b": 6})
        return model.advance(state, 300, ThermalControls(), inputs)

    no_volume = advance(empirical)
    known_volume = advance(with_geometry)
    assert no_volume.state.air_c == known_volume.state.air_c
    assert known_volume.state.air_c["a"] == pytest.approx(20 + 10 / (1 + 40 * 60 / 12_000) ** 5)
    assert known_volume.diagnostics.quantitative_co2_rooms == ()
    assert known_volume.diagnostics.quantitative_humidity_rooms == ()
    assert "unquantified_interroom_airflow" in known_volume.diagnostics.input_assumptions
    resolved = advance(quantitative)
    assert resolved.state.air_c == advance(only_exchange).state.air_c
    assert resolved.diagnostics.quantitative_co2_rooms == ("a", "b")
    assert resolved.diagnostics.quantitative_humidity_rooms == ("a", "b")
