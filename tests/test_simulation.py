"""Replay tests for the virtual clock, heating pulse, and window episode."""

import json
import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from custom_components.thermotwin.simulation import Simulation, _target


class SimulationTest(unittest.TestCase):
    def _round_trip(self, simulation: Simulation, *, restart: bool = True) -> Simulation:
        state = json.loads(json.dumps(simulation.export_state()))
        return Simulation.from_state(state, restart=restart)

    def _actuator_readings(self, simulation: Simulation) -> tuple:
        state = simulation.snapshot()
        return tuple(
            state[key]
            for key in (
                "valve_command",
                "neighbor_valve_command",
                "pump_on",
                "pulse_id",
                "pulse_elapsed_seconds",
            )
        )

    def test_synthetic_comfort_deadline_and_actuator_order(self):
        simulation = Simulation()
        state = simulation.snapshot()
        self.assertEqual(state["time"], "2026-01-05T07:00:00+01:00")
        self.assertEqual(state["target_deadline"], "2026-01-05T09:00:00+01:00")
        self.assertEqual((state["target_min"], state["target_nominal"], state["target_max"]), (19.5, 20.0, 20.3))
        self.assertEqual(state["room_temperature"], state["target_min"])
        self.assertTrue(state["pump_on"])
        self.assertTrue(state["valve_command"])
        self.assertEqual(state["pump_start_strategy"], "immediate")
        self.assertEqual(state["reason"], "warming_up_valve")
        self.assertEqual(state["valve_opening"], 0)
        self.assertEqual(state["pulse_requested_seconds"], 900)

        simulation.step(45)
        self.assertEqual(simulation.snapshot()["valve_opening"], 0.25)
        self.assertEqual(simulation.snapshot()["effective_flow"], 0)
        simulation.step(1)
        self.assertGreater(simulation.snapshot()["effective_flow"], 0)
        simulation.step(854)
        state = simulation.snapshot()
        self.assertFalse(state["pump_on"])
        self.assertFalse(state["valve_command"])
        self.assertEqual(state["valve_opening"], 1)
        self.assertEqual(state["pulse_elapsed_seconds"], 900)
        self.assertEqual(state["pulse_finished_at"], "2026-01-05T07:15:00+01:00")
        self.assertEqual(state["effective_flow"], 0)
        self.assertGreater(state["afterheat"], 0)
        simulation.step(180)
        self.assertEqual(simulation.snapshot()["valve_opening"], 0)
        self.assertGreater(simulation.snapshot()["room_temperature"], state["room_temperature"])

        simulation.step(3600 - 1080)
        simulation = self._round_trip(simulation)
        self.assertEqual(simulation.snapshot()["target_deadline"], "2026-01-05T09:00:00+01:00")
        simulation.step(3600)
        self.assertGreaterEqual(simulation.snapshot()["room_temperature"], 19.8)
        self.assertLessEqual(simulation.snapshot()["room_temperature"], 20.3)

    def _assert_window_closes_after(self, duration, expected):
        simulation = Simulation()
        simulation.step(100)
        simulation.set_window(True)
        self.assertEqual(simulation.snapshot()["window_mode"], "opening")
        simulation.step(9)
        self.assertEqual(simulation.snapshot()["window_mode"], "opening")
        simulation.step(1)
        self.assertEqual(simulation.snapshot()["window_mode"], "short")
        self.assertEqual(simulation.snapshot()["window_opened_at"], "2026-01-05T07:01:40+01:00")
        simulation.step(duration - 10)
        self.assertEqual(simulation.snapshot()["window_mode"], expected)
        target = simulation.snapshot()["target_nominal"]
        self.assertEqual(target, 18.0 if expected == "long" else 20.0)
        if expected == "long":
            state = simulation.snapshot()
            self.assertEqual((state["target_min"], state["target_max"]), (17.5, 18.3))
            self.assertEqual(state["neighbor_target_nominal"], 18.5)
        simulation.set_window(False)
        simulation.step(15)
        simulation = self._round_trip(simulation)
        simulation.step(14)
        self.assertEqual(simulation.snapshot()["window_mode"], expected)
        simulation.step(1)
        self.assertEqual(simulation.snapshot()["window_mode"], "recovery")
        self.assertEqual(simulation.snapshot()["target_nominal"], 20.0)

    def test_window_close_one_second_before_threshold(self):
        self._assert_window_closes_after(1199, "short")

    def test_window_close_at_exact_threshold(self):
        self._assert_window_closes_after(1200, "short")

    def test_window_close_one_second_after_threshold(self):
        self._assert_window_closes_after(1201, "long")

    def test_debounce_reopen_retains_the_original_confirmed_edge(self):
        simulation = Simulation()
        simulation.set_window(True)
        simulation.step(9)
        simulation.set_window(False)
        simulation.step(30)
        self.assertEqual(simulation.snapshot()["window_mode"], "closed")
        self.assertIsNone(simulation.snapshot()["window_opened_at"])

        simulation.set_window(True)
        simulation.step(1200)
        edge = simulation.snapshot()["window_opened_at"]
        simulation.set_window(False)
        simulation.step(2)
        self.assertEqual(simulation.snapshot()["window_mode"], "short")
        simulation = self._round_trip(simulation)
        simulation.set_window(True)
        self.assertEqual(simulation.snapshot()["window_mode"], "long")
        self.assertEqual(simulation.snapshot()["window_opened_at"], edge)

    def test_coupled_air_cools_without_heating_boost_and_independent_need_operates(self):
        ventilated = Simulation()
        closed = Simulation()
        for simulation in (ventilated, closed):
            simulation.step(600)
        ventilated.set_window(True)
        for _ in range(20):
            for simulation in (ventilated, closed):
                simulation.step(60)
            self.assertEqual(self._actuator_readings(ventilated), self._actuator_readings(closed))
        for key in ("room_temperature", "neighbor_temperature"):
            self.assertLess(ventilated.snapshot()[key], closed.snapshot()[key])
        self.assertEqual(ventilated.snapshot()["window_mode"], "short")
        self.assertTrue(ventilated.snapshot()["neighbor_valve_command"])
        ventilated.step(60)
        state = ventilated.snapshot()
        self.assertEqual(state["window_mode"], "long")
        self.assertEqual(state["target_nominal"], 18.0)
        self.assertEqual(state["neighbor_target_nominal"], 20.0)
        self.assertTrue(state["neighbor_valve_command"])
        self.assertGreater(state["neighbor_effective_flow"], 0)

    def test_short_ventilation_does_not_extend_neighbor_past_its_reference_upper_limit(self):
        ventilated, closed = Simulation(), Simulation()
        for simulation in (ventilated, closed):
            simulation.step(4500)
        ventilated.set_window(True)
        for simulation in (ventilated, closed):
            simulation.step(1113)
        self.assertTrue(closed.snapshot()["neighbor_valve_command"])
        self.assertEqual(self._actuator_readings(ventilated), self._actuator_readings(closed))

        for simulation in (ventilated, closed):
            simulation.step(1)
        self.assertEqual(ventilated.snapshot()["window_mode"], "short")
        self.assertEqual(self._actuator_readings(ventilated), self._actuator_readings(closed))
        for simulation in (ventilated, closed):
            self.assertFalse(simulation.snapshot()["pump_on"])
            self.assertEqual(simulation.snapshot()["pulse_end_reason"], "target_limit")

    def test_explicit_replay_restores_active_pulse_position_without_duplication(self):
        uninterrupted = Simulation()
        uninterrupted.step(300)
        uninterrupted.set_window(True)
        uninterrupted.step(200)
        restarted = self._round_trip(uninterrupted, restart=False)
        self.assertEqual(restarted.snapshot(), uninterrupted.snapshot())
        self.assertEqual(restarted.snapshot()["pulse_elapsed_seconds"], 500)
        for seconds, expected_id in ((400, 1), (100, 1), (800, 2)):
            for simulation in (uninterrupted, restarted):
                simulation.step(seconds)
            self.assertEqual(restarted.export_state(), uninterrupted.export_state())
            self.assertEqual(restarted.snapshot()["pulse_id"], expected_id)

    def test_restart_stops_an_active_pulse_without_repeating_the_spent_period(self):
        simulation = Simulation()
        simulation.step(300)
        simulation.set_window(True)
        simulation.step(200)
        before = simulation.snapshot()
        simulation = self._round_trip(simulation)
        after = simulation.snapshot()
        for key in (
            "time", "pulse_id", "pulse_elapsed_seconds", "target_deadline", "window_opened_at", "valve_opening"
        ):
            self.assertEqual(after[key], before[key])
        self.assertFalse(after["pump_on"])
        self.assertFalse(after["valve_command"])
        self.assertEqual(after["pulse_end_reason"], "restart")
        self.assertEqual(after["pulse_finished_at"], before["time"])
        simulation.step(1799 - 500)
        self.assertEqual(simulation.snapshot()["pulse_id"], 1)
        self.assertEqual(simulation.snapshot()["window_mode"], "long")
        simulation.step(1)
        self.assertEqual(simulation.snapshot()["pulse_id"], 2)
        self.assertTrue(simulation.snapshot()["neighbor_valve_command"])

    def test_shared_flow_and_results_are_independent_of_tick_size(self):
        long_step, short_steps = Simulation(), Simulation()
        for simulation in (long_step, short_steps):
            simulation.set_program("reduced")
            simulation.set_program("comfort")
        long_step.step(2100)
        for _ in range(35):
            short_steps.step(60)
        self.assertEqual(long_step.export_state(), short_steps.export_state())
        state = long_step.snapshot()
        self.assertEqual(state["effective_flow"], 0.5)
        self.assertEqual(state["neighbor_effective_flow"], 0.5)
        self.assertEqual(state["total_effective_flow"], 1.0)

    def test_program_can_be_selected_per_room(self):
        simulation = Simulation()
        simulation.set_program("reduced", room="neighbor")
        self.assertEqual(simulation.snapshot()["neighbor_program"], "reduced")
        simulation.step(1800)
        self.assertEqual(simulation.snapshot()["target_nominal"], 20.0)
        self.assertFalse(simulation.snapshot()["neighbor_valve_command"])
        simulation.set_program("comfort", room="neighbor")
        self.assertTrue(simulation.snapshot()["neighbor_valve_command"])

    def test_target_boundary_and_weekend_in_local_civil_time(self):
        berlin = ZoneInfo("Europe/Berlin")
        friday_evening = datetime(2026, 3, 27, 22, tzinfo=berlin)
        sunday_before = datetime(2026, 3, 29, 7, 59, 59, tzinfo=berlin)
        sunday_on_time = datetime(2026, 3, 29, 8, tzinfo=berlin)
        for now in (friday_evening, sunday_before):
            self.assertEqual(_target("comfort", now, "main").nominal, 18.5)
        target = _target("comfort", sunday_on_time, "main")
        self.assertEqual(target.nominal, 20.0)
        self.assertEqual(target.deadline.isoformat(), "2026-03-29T10:00:00+02:00")

    def test_rejects_malformed_persisted_actuators(self):
        state = Simulation().export_state()
        state["actuators"]["pulse_elapsed_seconds"] = 1
        with self.assertRaises(ValueError):
            Simulation.from_state(state)

    def test_rejects_null_persisted_state(self):
        with self.assertRaises(ValueError):
            Simulation.from_state(None)

    def test_rejects_empty_persisted_state(self):
        with self.assertRaises(ValueError):
            Simulation.from_state({})

    def test_rejects_boolean_persisted_state_version(self):
        with self.assertRaises(ValueError):
            Simulation.from_state({"version": True})

    def test_rejects_future_persisted_state_version(self):
        with self.assertRaises(ValueError):
            Simulation.from_state({"version": 2})


if __name__ == "__main__":
    unittest.main()
