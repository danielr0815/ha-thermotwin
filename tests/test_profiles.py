"""Validate the versioned topology independently of Home Assistant."""

import json
import unittest
from copy import deepcopy

from custom_components.thermotwin.profiles import Profile, synthetic_profile
from custom_components.thermotwin.simulation import Simulation


class ProfileTest(unittest.TestCase):
    def _assert_profile_round_trip(self, name, sizes):
        original = synthetic_profile(name)
        data = original.to_dict()
        self.assertEqual((len(data["rooms"]), len(data["circuits"]), len(data["valve_groups"])), sizes)
        self.assertEqual(Profile.from_dict(json.loads(json.dumps(data))), original)

    def test_single_loop_round_trip(self):
        self._assert_profile_round_trip("single_loop", (1, 1, 1))

    def test_open_rooms_round_trip(self):
        self._assert_profile_round_trip("open_rooms", (2, 2, 2))

    def test_shared_valve_round_trip(self):
        self._assert_profile_round_trip("shared_valve", (2, 2, 1))

    def test_shared_fixture_preserves_shared_bindings_unknowns_and_conflict(self):
        profile = synthetic_profile("shared_valve")
        main, neighbor = profile.circuits
        self.assertEqual(main.valve_group, neighbor.valve_group)
        self.assertEqual(main.supply_sensor, neighbor.supply_sensor)
        self.assertEqual({main.emitter, neighbor.emitter}, {"hydronic_floor", "hydronic_radiator"})
        self.assertIsNone(profile.rooms[1].temperature_sensor)
        self.assertIsNone(neighbor.path[0].length.value)
        self.assertIsNone(neighbor.path[0].length.upper)
        self.assertIsNone(neighbor.path[1].length)
        estimate = main.path[0].length
        self.assertEqual((estimate.status, estimate.unit, estimate.source), ("estimated", "m", "synthetic estimate"))
        self.assertLess(estimate.lower, estimate.value)
        self.assertLess(estimate.value, estimate.upper)
        self.assertIsNotNone(estimate.updated)
        limits = profile.zone_limits(("zone_main", "zone_neighbor"))
        self.assertTrue(limits.conflict)
        self.assertEqual(limits.requested_minimum, 21.5)
        self.assertEqual(limits.upper_limit, 20.3)

    def _assert_unsupported_type(self, key, field, kind):
        data = synthetic_profile("single_loop").to_dict()
        data[key][0][field] = kind
        with self.assertRaisesRegex(ValueError, "unsupported"):
            Profile.from_dict(data)

    def test_rejects_heat_source_as_pump(self):
        self._assert_unsupported_type("pumps", "actuator_type", "heat_source")

    def test_rejects_motorized_window_as_valve(self):
        self._assert_unsupported_type("valve_groups", "actuator_type", "motorized_window")

    def test_rejects_electric_heater_as_emitter(self):
        self._assert_unsupported_type("circuits", "emitter", "electric_heater")

    def test_rejects_duplicate_bindings_ids_and_zone_references(self):
        original = synthetic_profile("open_rooms").to_dict()
        invalid = deepcopy(original)
        invalid["valve_groups"][1]["output"] = invalid["valve_groups"][0]["output"]
        with self.assertRaisesRegex(ValueError, "duplicate actuator output"):
            Profile.from_dict(invalid)
        invalid = deepcopy(original)
        invalid["pumps"][0]["output"] = invalid["valve_groups"][0]["output"]
        with self.assertRaisesRegex(ValueError, "duplicate actuator output"):
            Profile.from_dict(invalid)
        invalid = deepcopy(original)
        invalid["circuits"][1]["id"] = invalid["circuits"][0]["id"]
        with self.assertRaisesRegex(ValueError, "duplicate logical ID"):
            Profile.from_dict(invalid)
        invalid = deepcopy(original)
        invalid["zones"][0]["rooms"].append("main")
        with self.assertRaisesRegex(ValueError, "duplicate zone room reference"):
            Profile.from_dict(invalid)

    def _assert_invalid_reference(self, section, key, value):
        data = synthetic_profile("open_rooms").to_dict()
        data[section][0][key] = value
        with self.assertRaises(ValueError):
            Profile.from_dict(data)

    def test_rejects_unknown_valve_group(self):
        self._assert_invalid_reference("circuits", "valve_group", "missing_valve")

    def test_rejects_window_sensor_as_room_temperature_sensor(self):
        self._assert_invalid_reference("rooms", "temperature_sensor", "window_main")

    def test_rejects_room_link_to_unknown_room(self):
        self._assert_invalid_reference("links", "b", "missing_room")

    def test_rejects_circuit_bound_to_a_different_pump_from_its_valve_group(self):
        original = synthetic_profile("open_rooms").to_dict()
        extra_pump = deepcopy(original["pumps"][0])
        extra_pump.update(id="second_pump", output="virtual:second-pump")
        original["pumps"].append(extra_pump)
        original["circuits"][0]["pump"] = "second_pump"
        with self.assertRaisesRegex(ValueError, "same pump"):
            Profile.from_dict(original)

    def test_known_parameter_must_fit_provenance_and_bounds(self):
        data = synthetic_profile("shared_valve").to_dict()
        data["circuits"][0]["path"][0]["length"]["value"] = 100
        with self.assertRaisesRegex(ValueError, "uncertainty bounds"):
            Profile.from_dict(data)
        data = synthetic_profile("shared_valve").to_dict()
        data["circuits"][1]["path"][0]["length"]["value"] = 0
        with self.assertRaisesRegex(ValueError, "status and change date"):
            Profile.from_dict(data)

    def test_simulation_uses_the_open_rooms_profile(self):
        profile = synthetic_profile("open_rooms")
        self.assertEqual(profile.links[0].state, "open")
        state = Simulation().snapshot()
        self.assertEqual(state["profile_id"], profile.id)
        self.assertEqual(state["room_temperature"], profile.rooms[0].initial_air.value)
        self.assertEqual(state["neighbor_temperature"], profile.rooms[1].initial_air.value)
        self.assertEqual(state["target_max"], profile.zones[0].maximum)
        self.assertEqual(state["pulse_requested_seconds"], profile.pumps[0].pulse_seconds.value)

    def test_useful_opening_uncertainty_accepts_bound_below_full_travel(self):
        data = synthetic_profile("single_loop").to_dict()
        parameter = data["valve_groups"][0]["useful_opening"]
        parameter["upper"] = 0.999
        self.assertEqual(Profile.from_dict(data).valve_groups[0].useful_opening.upper, 0.999)

    def _assert_useful_opening_bound_rejected(self, upper):
        data = synthetic_profile("single_loop").to_dict()
        data["valve_groups"][0]["useful_opening"]["upper"] = upper
        with self.assertRaisesRegex(ValueError, "bounds must be below full travel"):
            Profile.from_dict(data)

    def test_useful_opening_uncertainty_rejects_full_travel(self):
        self._assert_useful_opening_bound_rejected(1.0)

    def test_useful_opening_uncertainty_rejects_bound_above_full_travel(self):
        self._assert_useful_opening_bound_rejected(1.5)


if __name__ == "__main__":
    unittest.main()
