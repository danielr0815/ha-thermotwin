"""Independent thermal and hydraulic acceptance references for AT-13 and AT-14."""

from dataclasses import replace
from math import exp, fsum

import pytest

from custom_components.thermotwin.actuation import ValveProfile, _Valve
from custom_components.thermotwin.configuration import demo_configuration
from custom_components.thermotwin.thermal_model import (
    EnergyCalibration,
    FloorThermal,
    RoomThermal,
    SolarGain,
    ThermalBoundary,
    ThermalControls,
    ThermalDisturbances,
    ThermalEvent,
    ThermalModel,
    ThermalState,
    default_model,
)
from custom_components.thermotwin.thermal_water import HeatingCircuit, PipeSensor, fit_sensor_offset


def _calibration(*circuits):
    source = "calibrated laboratory reference"
    return {"energy_anchor": source, "energy_calibration": EnergyCalibration(
        source, "hydronic_input" if circuits else "space_thermal_balance", 10, tuple(circuits),
    )}


def test_at13_two_mass_analytic_reference_and_convergence(record_property):
    room = RoomThermal("r", 6000, 9000, 15, 0, 0, empirical_solar_w=0)
    model = ThermalModel((room,), (), **_calibration())
    initial = model.initial_state({"r": 30}, mass_c={"r": 10})
    reference = 18 + 12 * exp(-15 * (1 / 6000 + 1 / 9000) * 600)
    errors = []
    for step in (60, 30, 15):
        result = model.advance(initial, 600, ThermalControls(), ThermalDisturbances(outdoor_c=0), max_step_s=step)
        errors.append(abs(result.state.air_c["r"] - reference))
        assert result.diagnostics.max_step_s == step
        assert result.diagnostics.thermal_balance_residual_w < 1e-8
        values = (result.state.air_c["r"], result.state.mass_c["r"])
        assert min(values) >= 10 and max(values) <= 30
        assert fsum(a * b for a, b in zip(values, (6000, 9000), strict=True)) == pytest.approx(270_000, abs=1e-8)
    assert errors[0] < 0.35
    assert errors[2] < errors[1] < errors[0]
    assert 1.8 < errors[0] / errors[1] < 2.2
    record_property("air_exact_c", reference)
    record_property("absolute_errors_k_at_60_30_15_seconds", errors)
    assert ThermalState.from_dict(initial.to_dict()) == initial


def _rk4(initial, duration, derivative):
    """Independent fixed-grid reference, with no production balance assembly."""
    dt = 0.25
    values = tuple(initial)
    for _ in range(round(duration / dt)):
        k1 = derivative(values)
        k2 = derivative(tuple(y + dt * k / 2 for y, k in zip(values, k1, strict=True)))
        k3 = derivative(tuple(y + dt * k / 2 for y, k in zip(values, k2, strict=True)))
        k4 = derivative(tuple(y + dt * k for y, k in zip(values, k3, strict=True)))
        values = tuple(y + dt * (a + 2 * b + 2 * c + d) / 6 for y, a, b, c, d in
                       zip(values, k1, k2, k3, k4, strict=True))
    return values


def test_at13_at14_independent_hydronic_plant_with_heat_window_solar_and_pipe(record_property):
    room = RoomThermal("r", 10_000, 30_000, 18, 6, 55, empirical_solar_w=0)
    slab = FloorThermal("slab", "r", 50_000, 25)
    sensor = PipeSensor(1.3, 21, .22, 38, 250)
    circuit = HeatingCircuit("loop", "g", (("slab", .83),), .17, 47, sensor=sensor)
    model = ThermalModel((room,), (slab,), (circuit,), **_calibration("loop"))
    initial = model.initial_state({"r": 20.0}, {"r": 21.0})
    common = ThermalDisturbances(outdoor_c=8, supply_c=38, ambient_c=15, internal_gain_w={"r": 50})
    active = ThermalControls(True, {"loop": .65})
    paused = ThermalControls(False, {"loop": .65})
    vent = replace(common, window_open={"r": True})
    result = model.advance(initial, 400, active, common, events=(
        ThermalEvent(123.25, disturbances=vent),
        ThermalEvent(210.75, controls=paused),
        ThermalEvent(272.50, disturbances=common),
    ))

    def estate(on, window):
        def derivative(values):
            air, mass, floor, pipe, clamp, _ = values
            water = 47 * .65 * (38 - floor) if on else 0
            return (
                (18 * (mass - air) + 25 * (floor - air) + (6 + 55 * window) * (8 - air) + 50) / 10_000,
                18 * (air - mass) / 30_000,
                (.83 * water - 25 * (floor - air)) / 50_000,
                ((38 - .45 * (38 - floor) if on else 15) - pipe) / (38 if on else 250),
                (.78 * pipe + .22 * 15 + 1.3 - clamp) / 21,
                water,
            )
        return derivative

    expected = (20.0, 20.0, 21.0, 21.0, 21.0, 0.0)
    for duration, on, window in ((123.25, True, False), (87.5, True, True),
                                 (61.75, False, True), (127.5, False, False)):
        expected = _rk4(expected, duration, estate(on, window))

    actual = (result.state.air_c["r"], result.state.mass_c["r"], result.state.floors_c["slab"],
              result.state.pipe_c["loop"], result.state.return_c["loop"], result.diagnostics.heat_input_j["loop"])
    for value, reference in zip(actual[:-1], expected[:-1], strict=True):
        assert value == pytest.approx(reference, abs=.08)
    assert actual[-1] == pytest.approx(expected[-1], rel=.005)
    assert result.diagnostics.event_offsets_s == (123.25, 210.75, 272.50)
    assert result.diagnostics.max_step_s <= 21 / 4
    assert result.diagnostics.floor_heat_j["slab"] == pytest.approx(actual[-1] * .83)
    assert result.diagnostics.other_heat_j["loop"] == pytest.approx(actual[-1] * .17)
    net_storage = (10_000 * (actual[0] - 20) + 30_000 * (actual[1] - 20) + 50_000 * (actual[2] - 21))
    assert net_storage == pytest.approx(
        result.diagnostics.net_boundary_heat_j + result.diagnostics.floor_heat_j["slab"] + 50 * 400,
    )
    assert initial.floors_c == {"slab": 21.0}
    assert "empirical_window_temperature" in result.diagnostics.input_assumptions
    record_property("rk4_reference_state_and_input_j", expected)
    record_property("model_state_and_input_j", actual)
    record_property("model_steps", result.diagnostics.steps)
    record_property("model_max_step_s", result.diagnostics.max_step_s)
    record_property("model_thermal_balance_residual_w", result.diagnostics.thermal_balance_residual_w)
    record_property("model_thermal_balance_residual_w_by_node", result.diagnostics.thermal_balance_residual_by_node)
    record_property("model_net_boundary_heat_j", result.diagnostics.net_boundary_heat_j)


def test_at13_separate_floors_joint_circuits_missing_scale_and_uncertainty():
    model = ThermalModel(
        (RoomThermal("r"),), (FloorThermal("left", "r"), FloorThermal("right", "r")),
        (HeatingCircuit("a", "joint", (("left", 1.0),)), HeatingCircuit("b", "joint", (("left", 1.0),)),
         HeatingCircuit("c", "separate", (("right", 1.0),))),
    )
    state = model.initial_state({"r": 20.0})
    control = ThermalControls(True, {"a": .5, "b": .5})
    inputs = ThermalDisturbances(outdoor_c=20, supply_c=32, ambient_c=20)
    heated = model.advance(state, 60, control, inputs)
    assert heated.state.floors_c["left"] > heated.state.floors_c["right"] > 20
    assert model.heated_rooms(control) == {"r"}
    measured = model.with_observations(heated.state, floor_c={"r": 24.0})
    assert measured.floor_c["r"] == pytest.approx(24.0)
    assert measured.floors_c["left"] - measured.floors_c["right"] == pytest.approx(
        heated.state.floors_c["left"] - heated.state.floors_c["right"])
    assert "heat_input_j" in heated.diagnostics.to_dict() and heated.diagnostics.heat_input_j is None
    assert heated.diagnostics.thermal_balance_residual_w is None
    factor = 4
    scaled = replace(
        model, rooms=tuple(replace(room, air_capacity_j_k=room.air_capacity_j_k * factor,
                                   mass_capacity_j_k=room.mass_capacity_j_k * factor,
                                   mass_conductance_w_k=room.mass_conductance_w_k * factor,
                                   outdoor_conductance_w_k=room.outdoor_conductance_w_k * factor,
                                   window_conductance_w_k=room.window_conductance_w_k * factor)
                           for room in model.rooms),
        floors=tuple(replace(floor, capacity_j_k=floor.capacity_j_k * factor,
                            conductance_w_k=floor.conductance_w_k * factor) for floor in model.floors),
        circuits=tuple(replace(circuit, heat_transfer_w_k=circuit.heat_transfer_w_k * factor)
                       for circuit in model.circuits),
    )
    scaled_state = scaled.transfer_state(state, from_model=model)
    assert scaled.advance(scaled_state, 60, control, inputs).state == replace(heated.state, model_version=scaled.version)
    higher_gain = model.with_multipliers(heat=2)
    hotter = higher_gain.advance(higher_gain.transfer_state(state, from_model=model), 60, control, inputs)
    assert hotter.state.floors_c["left"] > heated.state.floors_c["left"]
    uncertain = model.advance(state, 60, control, replace(inputs, input_uncertainty_k=2))
    assert uncertain.state == heated.state
    assert uncertain.diagnostics.process_uncertainty_k > heated.diagnostics.process_uncertainty_k
    assert model.observation(uncertain.state).measurement_uncertainty_k == model.measurement_uncertainty_k


def test_at13_boundary_trajectories_solar_fallback_and_invalid_parameters():
    room = RoomThermal("r", solar=SolarGain("south", 4, .25, .6))
    model = ThermalModel(
        (room,), (FloorThermal("f", "r"),), boundaries=(
            ThermalBoundary("r", "ground", 3, 12, 2, "f"),
            ThermalBoundary("r", "adjacent", 5, 17, 3),
            ThermalBoundary("r", "unheated", 5, 15, 2),
        ),
    )
    state = model.initial_state({"r": 20})
    measured = ThermalDisturbances(outdoor_c=0, boundary_c={"ground": 4, "adjacent": 18, "unheated": 10},
                                   irradiance_w_m2={"south": 500}, solar_phase=.5)
    hot = model.advance(state, 1200, ThermalControls(), measured)
    estimated = model.advance(state, 1200, ThermalControls(),
                              replace(measured, boundary_c={"ground": 4, "unheated": 10}, irradiance_w_m2={}))
    warmer_ground = model.advance(state, 1200, ThermalControls(),
                                  replace(measured, boundary_c={"ground": 16, "adjacent": 18, "unheated": 10}))
    assert hot.state.air_c["r"] > estimated.state.air_c["r"]
    assert warmer_ground.state.floor_c["r"] > hot.state.floor_c["r"]
    assert {"adjacent_temperature_prior", "solar_daytime_weather_prior"} <= set(estimated.diagnostics.input_assumptions)
    assert estimated.diagnostics.process_uncertainty_k > hot.diagnostics.process_uncertainty_k
    with pytest.raises(ValueError):
        replace(room, air_capacity_j_k=0)
    with pytest.raises(ValueError):
        replace(room, mass_conductance_w_k=-1)
    with pytest.raises(ValueError):
        model.advance(state, 60, ThermalControls(), measured, max_step_s=61)
    with pytest.raises(ValueError):
        model.advance(state, 60, ThermalControls(), measured,
                      events=(ThermalEvent(45, disturbances=measured), ThermalEvent(10, disturbances=measured)))


def test_at14_m3_mechanical_curve_heat_allocation_and_pump_stop(record_property):
    profile = ValveProfile(open_delay_s=18, close_delay_s=11, open_time_constant_s=20,
                           close_time_constant_s=27, useful_opening=.2)
    valve = _Valve(profile)
    # Electrical edges at 0, 58, and 89 seconds, with reversals before either travel completes.
    opening_at_close = 1 - exp(-40 / 20)
    opening_at_reopen = opening_at_close * exp(-20 / 27)
    expected_openings, observed_openings = [], []
    start_opening, last = 0.0, 0
    for start, end, opening, delay, tau in ((0, 58, True, 18, 20), (58, 89, False, 11, 27),
                                            (89, 150, True, 18, 20)):
        valve.motion_at, valve.moving_to_open = start, opening
        start_opening = {0: 0.0, 58: opening_at_close, 89: opening_at_reopen}[start]
        for now in range(start + 1, end + 1):
            valve.advance(now, now - last)
            last = now
            expected_openings.append(int(opening) + (start_opening - int(opening)) * exp(-max(0, now - start - delay) / tau))
            observed_openings.append(valve.opening)
    assert observed_openings == pytest.approx(expected_openings, abs=1e-14)
    assert observed_openings[17] == 0
    assert observed_openings[57] == pytest.approx(observed_openings[68])
    assert observed_openings[88] == pytest.approx(observed_openings[106])

    model = ThermalModel(
        (RoomThermal("a"), RoomThermal("b")), (FloorThermal("a", "a"), FloorThermal("b", "b")),
        (HeatingCircuit("first", "g1", (("a", .3), ("b", .55)), .15),
         HeatingCircuit("second", "g2", (("b", 1.0),))),
        **_calibration("first", "second"),
    )
    initial = model.initial_state({"a": 20, "b": 20}, {"a": 24, "b": 24},
                                  return_c={"first": 35, "second": 36})
    disturbances = ThermalDisturbances(supply_c=35, outdoor_c=18, ambient_c=15)
    alone = model.advance(initial, 120, ThermalControls(True, {"first": valve.capacity}), disturbances)
    both = model.advance(initial, 120, ThermalControls(True, {"first": valve.capacity, "second": 1.0}), disturbances)
    hotter = model.advance(initial, 120, ThermalControls(True, {"first": valve.capacity}),
                           replace(disturbances, supply_c=40))
    assert fsum(both.diagnostics.effective_flow.values()) <= 1
    assert both.diagnostics.heat_input_j["first"] < alone.diagnostics.heat_input_j["first"]
    assert hotter.diagnostics.heat_input_j["first"] > alone.diagnostics.heat_input_j["first"]
    assert alone.diagnostics.floor_heat_j["a"] == pytest.approx(.3 * alone.diagnostics.heat_input_j["first"])
    assert alone.diagnostics.floor_heat_j["b"] == pytest.approx(.55 * alone.diagnostics.heat_input_j["first"])
    assert alone.diagnostics.other_heat_j["first"] == pytest.approx(.15 * alone.diagnostics.heat_input_j["first"])
    off = model.advance(initial, 300, ThermalControls(False, {"first": valve.capacity}), disturbances)
    assert off.diagnostics.heat_input_j == {"first": 0.0, "second": 0.0}
    assert off.state.return_c["first"] < initial.return_c["first"]
    assert off.state.air_c["a"] > initial.air_c["a"]
    record_property("valve_max_abs_error", max(abs(a - b) for a, b in zip(observed_openings, expected_openings, strict=True)))
    record_property("valve_positions_at_edges", [observed_openings[i] for i in (57, 88, 149)])
    record_property("first_circuit_j_alone_and_loaded", [alone.diagnostics.heat_input_j["first"],
                                                         both.diagnostics.heat_input_j["first"]])
    with pytest.raises(ValueError):
        HeatingCircuit("invalid", "g", (("a", .4),), .5)


def test_at14_sensor_reference_supply_flags_and_ha_topology_restore():
    sensor = PipeSensor(offset_k=0, ambient_fraction=.25)
    reference = tuple((pipe, ambient, .75 * pipe + .25 * ambient + 1.25)
                      for pipe, ambient in ((30, 15), (35, 18), (45, 16)))
    fitted = fit_sensor_offset(sensor, reference, lower_k=-2, upper_k=2)
    assert fitted == replace(sensor, offset_k=1.25)
    assert fit_sensor_offset(sensor, reference, lower_k=-1, upper_k=1).offset_k == 1
    with pytest.raises(ValueError):
        fit_sensor_offset(sensor, reference[:2], lower_k=-2, upper_k=2)

    model = default_model(demo_configuration("Europe/Berlin").to_dict())
    assert model.circuit_rooms == {"loop_main": "main", "loop_neighbor": "neighbor"}
    start = model.initial_state({"main": 20, "neighbor": 20})
    controls = ThermalControls(True, {"loop_main": .5})
    steady = ThermalDisturbances(outdoor_c=11, supply_c=34, supply_setpoint_c=36, ambient_c=18)
    prior = model.advance(start, 60, controls, steady)
    setpoint = model.advance(prior.state, 30, controls, replace(steady, supply_setpoint_c=38))
    measured = model.advance(prior.state, 30, controls, replace(steady, supply_c=37))
    fallback = model.advance(prior.state, 30, controls, replace(steady, supply_c=None))
    assert prior.diagnostics.supply_source == "measured" and not prior.diagnostics.replanning_required
    assert setpoint.diagnostics.replanning_required and measured.diagnostics.replanning_required
    assert "manual_supply_setpoint_changed" in setpoint.diagnostics.input_assumptions
    assert "unannounced_measured_supply_jump" in measured.diagnostics.input_assumptions
    assert fallback.diagnostics.supply_source == "setpoint_estimate"
    assert fallback.diagnostics.process_uncertainty_k > prior.diagnostics.process_uncertainty_k
    assert setpoint.diagnostics.supply_uncertain_remaining_s == 570
    settling = model.advance(setpoint.state, 570, controls, replace(steady, supply_setpoint_c=38))
    assert not settling.diagnostics.replanning_required
    assert "supply_settling" in settling.diagnostics.input_assumptions
    assert settling.diagnostics.supply_uncertain_remaining_s == 0
    with pytest.raises(ValueError, match="absolute energy"):
        replace(model, energy_anchor="aggregate meter with no proven assignment")
    changed = replace(model, rooms=tuple(replace(room, zone_id="new-zone") for room in model.rooms))
    with pytest.raises(ValueError, match="topology has changed"):
        changed.advance(start, 60, controls, steady)


def test_at14_combined_circuits_remain_bounded_at_a_fast_floor():
    model = ThermalModel(
        (RoomThermal("r", empirical_solar_w=0),), (FloorThermal("slab", "r", 100, 0),),
        tuple(HeatingCircuit(loop, "shared", (("slab", 1.0),), heat_transfer_w_k=100_000)
              for loop in ("a", "b")),
    )
    initial = model.initial_state({"r": 30})
    result = model.advance(initial, 120, ThermalControls(True, {"a": 1.0, "b": 1.0}),
                           ThermalDisturbances(supply_c=35, outdoor_c=30))
    assert result.state.floor_c["r"] == pytest.approx(35, abs=1e-8)
    assert result.diagnostics.floor_heating_effect_k["slab"] == pytest.approx(5, abs=1e-8)


def test_at17_observer_open_loop_against_two_independent_plants(record_property):
    from datetime import UTC, datetime

    from custom_components.thermotwin.model_observer import ModelObservation, ThermalObserver

    origin = datetime(2026, 12, 4, 12, tzinfo=UTC)
    room = RoomThermal("r", 15_000, 30_000, 5, 0, 0, empirical_solar_w=0)
    # Keep the effective third state decoupled so the fast plant is a closed two-node system.
    fast = ThermalObserver(ThermalModel((replace(room, mass_conductance_w_k=0),),
                                       (FloorThermal("floor", "r", 5000, 75),)),
                           source="analytic_floor_plant", origin="synthetic")
    fast.update(ModelObservation(origin, {"r": 19}, {"r": 27}), ThermalControls(), ThermalDisturbances(outdoor_c=8))
    air_equilibrium = (19 * 15_000 + 27 * 5000) / 20_000
    fast_truth = air_equilibrium + (19 - air_equilibrium) * exp(-75 * (1 / 15_000 + 1 / 5000) * 1800)

    slow = ThermalObserver(ThermalModel(
        (replace(room, outdoor_conductance_w_k=8, window_conductance_w_k=10),),
        (FloorThermal("floor", "r", 130_000, 35),),
        (HeatingCircuit("loop", "g", (("floor", 1.0),), heat_transfer_w_k=61),),
    ), source="rk4_hydronic_plant", origin="synthetic")
    slow.update(
        ModelObservation(origin, {"r": 20}, {"r": 22}, {"loop": 22}),
        ThermalControls(True, {"loop": .4}),
        ThermalDisturbances(outdoor_c=6, supply_c=37, ambient_c=16,
                            window_open={"r": True}, internal_gain_w={"r": 45}),
    )

    def hydronic_truth(values):
        air, floor, mass = values
        # The independent plant also has a known 7 W omitted internal load.
        return (
            (35 * (floor - air) + 5 * (mass - air) + 18 * (6 - air) + 52) / 15_000,
            (24.4 * (37 - floor) - 35 * (floor - air)) / 130_000,
            (5 * (air - mass)) / 30_000,
        )

    slow_truth = _rk4((20, 22, 20), 1800, hydronic_truth)[0]
    for observer, truth, tolerance in ((fast, fast_truth, .04), (slow, slow_truth, .20)):
        prediction = observer.predict(origin)[0]
        assert prediction.horizon_seconds == 1800
        assert prediction.air_c["r"] == pytest.approx(truth, abs=tolerance)
        assert prediction.lower_c["r"] < truth < prediction.upper_c["r"]
        record_property(f"{observer.source}_forecast_actual_and_error_k",
                        [prediction.air_c["r"], truth, prediction.air_c["r"] - truth])
