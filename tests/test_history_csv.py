"""Exercise the original three-column History export format offline."""

import csv
import json
import stat
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from scripts.history_csv import compare_manual, normalize


class HistoryCsvTest(unittest.TestCase):
    start = datetime.fromisoformat("2025-02-10T00:00:00Z")
    end = datetime.fromisoformat("2025-02-12T00:00:00Z")
    pump = "number.demo_pump"
    temperature = "sensor.temperature"
    missing = "binary_sensor.window"

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.first = self._write_csv("first.csv", [
            (self.pump, "0", "2025-02-09T23:00:00.000Z"),
            (self.pump, "100", "2025-02-10T00:00:00Z"),
            (self.pump, "0", "2025-02-11T00:00:00Z"),
            (self.temperature, "19.3", "2025-02-10T11:00:20Z"),
            ("sensor.private", "do-not-copy", "2025-02-11T00:00:00Z"),
        ])
        self.second = self._write_csv("second.csv", [
            (self.pump, "100", "2025-02-10T23:00:00Z"),
            (self.pump, "0", "2025-02-11T00:00:00Z"),
            (self.pump, "unknown", "2025-02-11T02:00:00Z"),
            (self.pump, "unavailable", "2025-02-11T03:00:00Z"),
            (self.pump, "100", "2025-02-12T00:00:00Z"),
            (self.missing, "unavailable", "2026-01-15T10:15:30.125Z"),
        ])
        self.inputs = [(datetime.fromisoformat("2025-02-09T23:00:00Z"), self.first),
                       (datetime.fromisoformat("2025-02-10T23:00:00Z"), self.second)]
        self.entities = {self.pump, self.temperature, self.missing}

    def _write_csv(self, name, rows, header=("entity_id", "state", "last_changed")):
        path = self.directory / name
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(header)
            writer.writerows(rows)
        return path

    def _normalize(self, inputs=None):
        return normalize("test-ha", self.inputs if inputs is None else inputs, self.entities, self.start, self.end)

    def test_explicit_interval_deduplication_and_availability(self):
        result = self._normalize()
        pump = result["entities"][self.pump]
        self.assertEqual(pump["prior"]["origin"], "query_start_value")
        self.assertEqual([row["kind"] for row in pump["timeline"]], ["state_change"] * 2 + ["availability_change"] * 2)
        self.assertEqual(pump["timeline"][1]["inputs"], [1, 2])
        self.assertEqual(pump["rows"]["after"]["available"], 1)
        self.assertEqual(pump["rows"]["in_interval"], {"available": 3, "unknown": 1, "unavailable": 1, "missing": 0})
        self.assertEqual(result["entities"][self.missing]["rows"]["after"]["unavailable"], 1)
        self.assertEqual(result["entities"][self.missing]["prior_status"], "missing")
        self.assertEqual(result["inputs"][0]["excluded_entity_rows"], 1)
        self.assertNotIn("do-not-copy", json.dumps(result))
        self.assertEqual(self._normalize(self.inputs[::-1] + [self.inputs[0]]), result)

    def test_start_value_coinciding_with_transition_does_not_replace_it(self):
        second = self._write_csv("coincident.csv", [(self.pump, "0", "2025-02-11T00:00:00Z")])
        result = self._normalize([self.inputs[0], (datetime.fromisoformat("2025-02-11T00:00:00Z"), second)])
        pump = result["entities"][self.pump]
        self.assertEqual(pump["timeline"][-1]["kind"], "state_change")
        self.assertEqual(pump["query_start_values"][-1]["origin"], "query_start_value")
        self.assertEqual(pump["query_start_values"][-1]["evidence"], "corroborated")
        self.assertEqual(pump["boundary_state_conflicts"], [])

    def test_exact_start_without_prior_is_uncertain_context(self):
        source = self._write_csv("boundary.csv", [
            (self.pump, "100", "2025-02-10T00:00:00Z"),
        ])
        result = self._normalize([(self.start, source)])
        pump = result["entities"][self.pump]
        self.assertEqual(pump["prior_status"], "missing")
        self.assertIsNone(pump["prior"])
        self.assertEqual(pump["interval_start_context"], pump["query_start_values"][0])
        self.assertEqual(pump["interval_start_context"]["evidence"], "boundary_only")
        self.assertEqual(pump["interval_start_context"]["state"], "100")
        self.assertEqual(pump["timeline"], [])
        self.assertIsNone(pump["first_observation"])
        self.assertEqual(result["sensor_row_provenance"], "recorder_state_or_frontend_statistic")

    def test_conflicting_coincident_boundary_is_indeterminate(self):
        boundary = self._write_csv("conflict.csv", [
            (self.pump, "20", "2025-02-10T00:00:00Z"),
        ])
        report = self._normalize([self.inputs[0], (self.start, boundary)])
        pump = report["entities"][self.pump]
        disputed, next_reading = pump["timeline"]
        self.assertEqual(pump["interval_start_context"]["evidence"], "conflict")
        self.assertEqual(pump["boundary_state_conflicts"], ["2025-02-10T00:00:00Z"])
        self.assertEqual(disputed["availability"], "indeterminate")
        self.assertEqual(disputed["kind"], "indeterminate")
        self.assertIsNone(disputed["state"])
        self.assertEqual(
            [(item["state"], item["inputs"]) for item in disputed["evidence"]],
            [("20", [2]), ("100", [1])],
        )
        self.assertEqual(next_reading["kind"], "first_observation")
        self.assertEqual(pump["changes"]["state_change"], 0)
        self.assertEqual(pump["changes"]["indeterminate"], 1)

        manual = self._write_csv("manual-conflict.csv", [
            ("2025-02-10T00:00:01Z", "1", "25"),
        ], header=("timestamp_local_assumed", "timestamp_precision_s", "command"))
        comparison = compare_manual(report, manual, {self.pump: "command"}, [self.pump], 60)
        self.assertEqual(comparison["rows"][0]["nearest_numeric"], {})
        self.assertEqual(comparison["rows"][0]["latest_state_context"][self.pump], disputed)
        self.assertEqual(comparison["context_states"][self.pump], {"indeterminate": 1})

    def test_empty_state_is_preserved_as_missing(self):
        source = self._write_csv("removal.csv", [
            (self.pump, "", "2025-02-09T23:00:00Z"),
            (self.pump, "100", "2025-02-10T00:00:00Z"),
            (self.pump, "", "2025-02-11T00:00:00Z"),
            (self.pump, "0", "2025-02-11T01:00:00Z"),
        ])
        pump = self._normalize([(self.inputs[0][0], source)])["entities"][self.pump]
        self.assertEqual(pump["prior_status"], "missing")
        self.assertEqual(pump["rows"]["in_interval"]["missing"], 1)
        self.assertEqual(pump["changes"]["state_change"], 0)
        self.assertEqual(pump["changes"]["availability_change"], 3)
        self.assertEqual(pump["timeline"][1]["state"], "")

    def test_manual_match_uses_offset_tolerance_and_only_prior_commands(self):
        manual = self._write_csv("manual.csv", [
            ("2025-02-10T12:00:10+01:00", "1", "19.0"),
            ("2025-02-11T12:00:00+01:00", "60", "21.5"),
        ], header=("timestamp_local_assumed", "timestamp_precision_s", "manual_temperature"))
        result = compare_manual(self._normalize(), manual, {self.temperature: "manual_temperature"}, [self.pump], 60)
        first, second = result["rows"]
        self.assertEqual(first["nearest_numeric"][self.temperature]["csv_minus_manual_s"], 10.0)
        self.assertEqual(first["latest_state_context"][self.pump]["state"], "100")
        self.assertEqual(second["latest_state_context"][self.pump]["state"], "unavailable")
        self.assertEqual(second["nearest_numeric"], {})
        self.assertEqual(result["numeric_summary"][self.temperature]["matched"], 1)

    def test_cli_writes_private_output_and_preserves_input(self):
        output = self.directory / "normalized.json"
        command = [sys.executable, "-m", "scripts.history_csv", "--source", "test-ha", "--from", self.start.isoformat(),
                   "--until", self.end.isoformat(), "--entity", self.pump,
                   "--input", self.inputs[0][0].isoformat(), str(self.first), "--output"]
        result = subprocess.run([*command, str(output)], capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o600)
        original = self.first.read_bytes()
        rejected = subprocess.run([*command, str(self.first)], capture_output=True, check=False)
        self.assertEqual(rejected.returncode, 2)
        self.assertEqual(original, self.first.read_bytes())


if __name__ == "__main__":
    unittest.main()
