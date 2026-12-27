"""Passive contracts for room coupling, state noise, hydraulics and tracers."""

from dataclasses import replace
from math import fsum

import pytest

from custom_components.thermotwin.energy import energy_report
from custom_components.thermotwin.observe_meter import MeterJournal
from custom_components.thermotwin.thermal_air import OUTDOORS, AirFlow, RoomLink, RoomVolume, resolve_network
from custom_components.thermotwin.thermal_model import (
    EnergyCalibration, FloorThermal, RoomThermal, ThermalControls, ThermalDisturbances, ThermalModel, default_model,
)
from custom_components.thermotwin.thermal_water import HeatingCircuit, NaturalCirculation


def _room(room, volume=30):
    return RoomThermal(
        room, air_capacity_j_k=12_000, mass_conductance_w_k=0, outdoor_conductance_w_k=0,
        volume=RoomVolume.from_geometry(volume_m3=volume), empirical_solar_w=0,
    )


def _hydronic_model():
    return ThermalModel(
        (_room("r"),), (FloorThermal("slab", "r"),), (HeatingCircuit("loop", "g", (("slab", 1.0),)),),
        energy_anchor="bench", energy_calibration=EnergyCalibration("bench", "hydronic_input", 60, ("loop",)),
    )


def test_mod02_wall_door_and_passage_have_distinct_coupling_and_paths():
    rooms = tuple(_room(room) for room in "abcde")
    links = (
        RoomLink("a", "b", "door", thermal_conductance_w_k=2, open_probability=.6),
        RoomLink("b", "c", "open", thermal_conductance_w_k=3),
        RoomLink("c", "d", "wall", thermal_conductance_w_k=8),
        RoomLink("d", "e", "open", thermal_conductance_w_k=4),
    )
    model = ThermalModel(rooms, (), links=links)
    windows = {"a": True, "c": True, "e": True}
    inputs = ThermalDisturbances(outdoor_c=10, window_open=windows)
    possible = model.advance(model.initial_state(dict.fromkeys("abcde", 20)), 60, ThermalControls(), inputs)
    assert possible.diagnostics.ventilation_paths == (("a", "b", "c"),)
    assert not possible.diagnostics.confirmed_ventilation_paths
    assert possible.diagnostics.unsensed_door_probabilities == (("a", "b", .6),)
    doors = {("a", "b"): True}
    flows = (AirFlow(OUTDOORS, "a", .04), AirFlow("a", "b", .04),
             AirFlow("b", "c", .04), AirFlow("c", OUTDOORS, .04))
    confirmed = resolve_network(links, doors, windows, flows)
    assert confirmed.confirmed_paths == (("a", "b", "c"),)
    assert confirmed.flows == flows
    with pytest.raises(ValueError, match="confirmed open air link"):
        resolve_network(links, doors, windows, (AirFlow("c", "d", .01),))
    with pytest.raises(ValueError, match="thermal conductance"):
        RoomLink("c", "d", thermal_conductance_w_k=-1)
    left = model.advance(model.initial_state(dict.fromkeys("abcde", 20) | {"c": 30}), 60, ThermalControls(),
                         ThermalDisturbances(outdoor_c=20))
    reverse = replace(model, links=tuple(replace(link, room_a=link.room_b, room_b=link.room_a) for link in links))
    right = reverse.advance(reverse.initial_state(dict.fromkeys("abcde", 20) | {"c": 30}), 60, ThermalControls(),
                            ThermalDisturbances(outdoor_c=20))
    assert left.state.air_c == right.state.air_c
    assert left.state.air_c["d"] > 20
    assert fsum(left.state.air_c.values()) == pytest.approx(110)


def test_mod04_default_coupled_loops_share_only_one_room_floor_state():
    loops = [{"id": loop, "valve_group": "g", "room_id": "r"} for loop in ("a", "b")]
    model = default_model({"rooms": [{"id": "r"}], "circuits": loops})
    same_slab = model.advance(
        model.initial_state({"r": 20}), 60, ThermalControls(True, {"a": .5, "b": .5}),
        ThermalDisturbances(outdoor_c=20, supply_c=35),
    )
    assert set(same_slab.state.floors_c) == {"r"}
    assert model.describe()["circuits"]["a"]["floor_shares"] == model.describe()["circuits"]["b"]["floor_shares"]
    assert same_slab.state.floors_c["r"] > 20
    resolved = replace(model, floors=(FloorThermal("left", "r"), FloorThermal("right", "r")), circuits=(
        HeatingCircuit("a", "g", (("left", 1.0),)), HeatingCircuit("b", "independent", (("right", 1.0),)),
    ))
    individual = resolved.advance(
        resolved.initial_state({"r": 20}), 60, ThermalControls(True, {"b": .5}),
        ThermalDisturbances(outdoor_c=20, supply_c=35),
    )
    assert individual.state.floors_c["right"] > individual.state.floors_c["left"]


def test_phy03_process_and_measurement_noise_have_separate_effects():
    theta = _hydronic_model()
    x = theta.initial_state({"r": 22})
    u = ThermalControls(True, {"loop": .5})
    d = ThermalDisturbances(outdoor_c=12, supply_c=36)
    baseline = theta.advance(x, 60, u, d)
    noisy = theta.advance(x, 60, u, d, process_noise_k={"air:r": .7, "floor:slab": -.3})
    assert noisy.state.air_c["r"] == pytest.approx(baseline.state.air_c["r"] + .7)
    assert noisy.state.floor_c["r"] == pytest.approx(baseline.state.floor_c["r"] - .3)
    assert noisy.state.return_c == baseline.state.return_c
    measured = theta.observation(noisy.state, measurement_noise_k={"air:r": -1, "return:loop": .4})
    assert measured.air_c["r"] == pytest.approx(baseline.state.air_c["r"] - .3)
    assert measured.return_c["loop"] == pytest.approx(baseline.state.return_c["loop"] + .4)
    assert theta.observation(noisy.state).air_c == noisy.state.air_c
    assert x.air_c == {"r": 22}
    assert noisy.diagnostics.process_uncertainty_k == baseline.diagnostics.process_uncertainty_k
    assert measured.measurement_uncertainty_k == theta.measurement_uncertainty_k
    with pytest.raises(ValueError, match="unknown node"):
        theta.advance(x, 60, u, d, process_noise_k={"floor:r": .5})
    with pytest.raises(ValueError, match="temperature noise"):
        theta.observation(x, measurement_noise_k={"air:r": float("inf")})


def test_wat04_warm_idle_return_only_heats_with_separate_secondary_flow_evidence():
    model = _hydronic_model()
    state = model.initial_state({"r": 20}, return_c={"loop": 35})
    inputs = ThermalDisturbances(outdoor_c=20, supply_c=36, ambient_c=18)
    off = ThermalControls(False, {"loop": 1})
    idle = model.advance(state, 60, off, inputs)
    assert idle.state.return_c["loop"] < 35
    assert idle.diagnostics.heat_input_j == {"loop": 0.0}
    assert idle.diagnostics.effective_flow == {"loop": 0.0}
    with pytest.raises(ValueError, match="separate secondary flow observation"):
        NaturalCirculation({"loop": .1}, " ", .2)
    circulation = NaturalCirculation({"loop": .1}, "bench flow-1", .2)
    active = model.advance(state, 60, off, inputs, observed_circulation=circulation)
    following = model.advance(active.state, 60, off, inputs)
    assert following.diagnostics.heat_input_j == {"loop": 0.0}
    assert following.diagnostics.circulation_evidence is None
    assert active.diagnostics.heat_input_j["loop"] > 0
    assert active.diagnostics.circulation_evidence == "bench flow-1"
    assert active.diagnostics.flow_source == "observed_natural_circulation"
    assert active.diagnostics.flow_boundary == "measured_secondary"
    assert active.diagnostics.flow_uncertainty_fraction == .2
    no_supply = model.advance(state, 60, off, replace(inputs, supply_c=None, supply_setpoint_c=36),
                              observed_circulation=circulation)
    assert no_supply.diagnostics.heat_input_j == idle.diagnostics.heat_input_j
    assert "natural_circulation_missing_measured_supply" in no_supply.diagnostics.input_assumptions
    with pytest.raises(ValueError, match="pump-off interval"):
        model.advance(state, 60, ThermalControls(True, {"loop": .3}), inputs, observed_circulation=circulation)
    with pytest.raises(ValueError, match="unknown heating circuit"):
        model.advance(state, 60, off, inputs, observed_circulation=NaturalCirculation(
            {"other": .1}, "bench flow-2", .2))


def test_wat06_manual_change_and_unannounced_jump_keep_supply_provenance_separate():
    model = _hydronic_model()
    state = model.initial_state({"r": 20})
    controls = ThermalControls(True, {"loop": .3})
    inputs = ThermalDisturbances(outdoor_c=20, supply_c=34, ambient_c=18)
    baseline = model.advance(state, 60, controls, inputs)
    manual = model.advance(baseline.state, 60, controls, replace(inputs, supply_setpoint_c=40))
    assert manual.diagnostics.replanning_required
    assert manual.diagnostics.supply_uncertain_remaining_s == 540
    assert manual.diagnostics.process_uncertainty_k > baseline.diagnostics.process_uncertainty_k
    assert manual.diagnostics.manual_supply_setpoint_c == 40
    assert manual.diagnostics.modeled_supply_c == manual.diagnostics.measured_supply_c == 34
    estimate = model.advance(manual.state, 60, controls, replace(inputs, supply_c=None, supply_setpoint_c=40))
    assert estimate.diagnostics.supply_source == "setpoint_estimate"
    assert estimate.diagnostics.measured_supply_c is None
    assert estimate.diagnostics.modeled_supply_c == 40
    assert estimate.state.last_supply_c == 34
    jump = model.advance(estimate.state, 60, controls, replace(inputs, supply_c=39, supply_setpoint_c=40))
    assert jump.diagnostics.replanning_required
    assert "unannounced_measured_supply_jump" in jump.diagnostics.input_assumptions


def test_ene04_primary_measurement_cannot_supply_secondary_flow_and_flags_other_consumers(tmp_path):
    model = _hydronic_model()
    inputs = ThermalDisturbances(outdoor_c=20, supply_c=36)
    with pytest.raises(ValueError, match="secondary measurement or model"):
        ThermalControls.from_dict({"pump_on": True, "effective_flow": {"loop": .75},
                                   "flow_boundary": "primary_before_mixer"})
    measured = ThermalControls(True, {"loop": .2}, "dedicated circuit flow sensor", flow_boundary="measured_secondary")
    assert ThermalControls.from_dict(measured.to_dict()) == measured
    result = model.advance(model.initial_state({"r": 20}), 60, measured, inputs)
    assert result.diagnostics.flow_boundary == "measured_secondary"
    assert result.diagnostics.effective_flow == {"loop": .2}
    limited = replace(model, pump_capacity=.1)
    with pytest.raises(ValueError, match="contradicts"):
        limited.advance(limited.initial_state({"r": 20}), 60, measured, inputs)
    with pytest.raises(ValueError, match="contradicts"):
        replace(measured, pump_on=False)
    assert ThermalControls.from_dict({"pump_on": True, "effective_flow": {"loop": .2}}).flow_boundary == "modeled_secondary"
    consumer = {"name": "bathroom radiator", "included": True, "accounted_for": False}
    report = energy_report(MeterJournal(tmp_path / "heat.sqlite3").report(), meter_installation={
        "location": "primary_before_mixer", "meter_id": "main", "source": "bench piping diagram",
        "other_consumers": [consumer],
    })["thermal"]["meter_installation"]
    assert report["other_consumers"] == [consumer]
    assert set(report["issues"]) == {"primary_flow_does_not_measure_circuit_flow", "unaccounted_other_consumers"}
    assert report["uses_primary_flow_as_secondary"] is False


def test_air07_quantitative_tracers_require_volume_and_bounded_sources():
    rooms = (_room("a"), _room("b"))
    link = RoomLink("a", "b", "open", open_exchange_kg_s=.06, empirical_air_conductance_w_k=15)
    model = ThermalModel(rooms, (), links=(link,))
    inputs = ThermalDisturbances(outdoor_c=20, co2_source_m3_s={"a": .000006, "b": 0},
                                  humidity_source_g_s={"a": .006, "b": 0})

    def run(plant, disturbances):
        x = plant.initial_state({"a": 25, "b": 15}, co2_ppm={"a": 1200, "b": 400}, humidity_g_m3={"a": 12, "b": 4})
        return plant.advance(x, 60, ThermalControls(), disturbances)

    quantitative = run(model, inputs)
    assert quantitative.state.co2_ppm["a"] < 1200
    assert quantitative.state.co2_ppm["b"] > 400
    assert fsum(quantitative.state.co2_ppm.values()) == pytest.approx(1600 + 60 * 6 / 30)
    assert fsum(quantitative.state.humidity_g_m3.values()) == pytest.approx(16 + .006 * 60 / 30)
    assert quantitative.diagnostics.quantitative_exterior_air_rooms == ()
    assert quantitative.diagnostics.quantitative_co2_rooms == quantitative.diagnostics.quantitative_humidity_rooms == ("a", "b")
    no_geometry = run(replace(model, rooms=(_room("a", None), rooms[1])), inputs)
    assert no_geometry.state.air_c["a"] < 25
    assert "empirical_interroom_air_temperature" in no_geometry.diagnostics.input_assumptions
    no_source = run(model, replace(inputs, co2_source_m3_s={"a": 0}, humidity_source_g_s={"a": 0}))
    for fallback in (no_geometry, no_source):
        assert not fallback.diagnostics.quantitative_co2_rooms
        assert not fallback.diagnostics.quantitative_humidity_rooms
        assert fallback.state.co2_ppm == {"a": 1200, "b": 400}
    with pytest.raises(ValueError, match="tracer source"):
        replace(inputs, humidity_source_g_s={"a": 1.01})
