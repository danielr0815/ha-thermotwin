"""Synthetic REST History exports, with overlaps, restarts and absent evidence."""

import hashlib
import json
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.history_import import import_history


class HistoryImportTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.manifest_path = self.directory / "manifest.json"
        self.pump = "switch.pump"
        self.window = "binary_sensor.window"
        self.unobserved = "switch.unobserved"
        self.late = "sensor.late"
        self.first = self._block(
            "first.json", "2025-02-09T23:59:00Z", "2025-02-11T00:01:00Z", [
                [self._row(self.pump, "2025-02-09T23:59:00Z", "off"),
                 self._row(self.pump, "2025-02-10T00:00:00Z", "on"),
                 self._row(self.pump, "2025-02-10T12:00:00Z", "on", {"friendly_name": "Pump"}),
                 self._row(self.pump, "2025-02-11T00:00:00Z", "off")],
                [self._row(self.window, "2025-02-09T23:59:00Z", "off")],
            ],
        )
        self.second = self._block(
            "second.json", "2025-02-10T23:59:00Z", "2025-02-12T00:01:00Z", [
                [self._row(self.pump, "2025-02-10T23:59:00Z", "on", {"friendly_name": "Pump"}),
                 self._row(self.pump, "2025-02-11T00:00:00Z", "off"),
                 self._row(self.pump, "2025-02-11T12:00:00Z", "unknown"),
                 self._row(self.pump, "2025-02-11T12:01:00Z", "unavailable"),
                 self._row(self.pump, "2025-02-11T12:02:00Z", "off"),
                 self._row(self.pump, "2025-02-12T00:00:00Z", "on")],
                [self._row(self.window, "2025-02-10T23:59:00Z", "off")],
                [self._row(self.late, "2025-02-11T12:00:00Z", "19.3", {"unit_of_measurement": "°C"})],
            ],
        )
        self.manifest = {
            "version": 1,
            "source": "virtual-recorder",
            "entities": [self.pump, self.window, self.unobserved, self.late],
            "from": "2025-02-10T00:00:00Z",
            "until": "2025-02-12T00:00:00Z",
            "blocks": [self.first, self.second],
        }
        self._write_manifest()

    def _row(self, entity: str, time: str, state: str, attributes: dict | None = None):
        return {"entity_id": entity, "last_updated": time, "state": state, "attributes": attributes or {}}

    def _block(self, path: str, query_from: str, query_until: str, rows: list):
        (self.directory / path).write_text(json.dumps(rows), encoding="utf-8")
        return {
            "path": path,
            "query_from": query_from,
            "query_until": query_until,
            "exported_at": "2026-01-16T15:00:00Z",
        }

    def _write_manifest(self):
        self.manifest_path.write_text(json.dumps(self.manifest), encoding="utf-8")

    def _cli(self, output: Path):
        script = Path(__file__).resolve().parents[1] / "scripts" / "history_import.py"
        return subprocess.run(
            [sys.executable, str(script), str(self.manifest_path), "--output", str(output)],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_midnight_flanks_are_unique_and_the_logical_interval_is_half_open(self):
        report = import_history(self.manifest_path)
        signal = report["entities"][self.pump]
        switches = [row for row in signal["events"] if row["kind"] == "state_change"]
        self.assertEqual([(row["time"], row["state"]) for row in switches], [
            ("2025-02-10T00:00:00Z", "on"), ("2025-02-11T00:00:00Z", "off"),
        ])
        self.assertEqual(len(switches[1]["source_sha256"]), 2)
        self.assertEqual(signal["recorded_after"], 1)
        self.assertEqual(signal["prior"]["origin"], "query_start_value")
        self.assertEqual(signal["prior"]["state"], "off")
        self.assertEqual(len(signal["query_start_values"]), 2)
        self.assertEqual(report["blocks"][0]["sha256"], hashlib.sha256((self.directory / "first.json").read_bytes()).hexdigest())

    def test_attributes_availability_missing_and_unchanged_contact_are_distinct(self):
        signals = import_history(self.manifest_path)["entities"]
        events = signals[self.pump]["events"]
        self.assertEqual(events[1]["kind"], "attribute_change")
        self.assertEqual(events[1]["attributes"], {"friendly_name": "Pump"})
        self.assertEqual([(row["availability"], row["kind"]) for row in events[3:]], [
            ("unknown", "availability_change"), ("unavailable", "availability_change"),
            ("available", "availability_change"),
        ])
        self.assertEqual(signals[self.window]["prior"]["state"], "off")
        self.assertEqual(signals[self.window]["events"], [])
        self.assertEqual(signals[self.unobserved]["prior_status"], "missing")
        self.assertIsNone(signals[self.late]["prior"])
        self.assertEqual(signals[self.late]["events"][0]["kind"], "first_observation")

    def test_raw_export_reordering_and_repeated_blocks_produce_identical_private_bytes(self):
        output = self.directory / "history.json"
        first = self._cli(output)
        self.assertEqual(first.returncode, 0, first.stderr)
        expected = output.read_bytes()
        self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o600)

        self.manifest["blocks"] = [self.second, self.first, self.second]
        self._write_manifest()
        retry = self._cli(output)
        self.assertEqual(retry.returncode, 0, retry.stderr)
        self.assertEqual(output.read_bytes(), expected)

    def test_inner_query_start_can_anchor_a_later_observed_state_change(self):
        path = self.directory / "second.json"
        rows = json.loads(path.read_bytes())
        rows.append([
            self._row(self.unobserved, self.second["query_from"], "off"),
            self._row(self.unobserved, "2025-02-11T00:00:00Z", "on"),
        ])
        rows[1][0]["state"] = "on"
        path.write_text(json.dumps(rows), encoding="utf-8")
        signals = import_history(self.manifest_path)["entities"]
        later = signals[self.unobserved]
        self.assertEqual(later["prior_status"], "missing")
        self.assertEqual([event["kind"] for event in later["events"]], ["state_change"])
        contact = signals[self.window]
        self.assertEqual(contact["events"], [])
        self.assertEqual(contact["boundary_state_conflicts"], [self.second["query_from"]])

    def test_exact_start_boundary_can_prove_the_state_before_a_real_flank(self):
        first_path = self.directory / "first.json"
        first_rows = json.loads(first_path.read_bytes())
        first_rows[0].pop(0)
        first_path.write_text(json.dumps(first_rows), encoding="utf-8")
        start = self.manifest["from"]
        exact = self._block(
            "exact-start.json", start, "2025-02-10T01:00:00Z",
            [[self._row(self.pump, start, "off")]],
        )
        inner = self._block(
            "exact-inner.json", "2025-02-11T00:00:00Z", "2025-02-11T00:30:00Z",
            [[self._row(self.pump, "2025-02-11T00:00:00Z", "on")]],
        )
        self.manifest["blocks"].extend([exact, inner])
        self._write_manifest()
        pump = import_history(self.manifest_path)["entities"][self.pump]
        self.assertEqual(pump["prior"]["state"], "off")
        self.assertEqual(pump["prior"]["time"], start)
        self.assertEqual([row["kind"] for row in pump["events"][:3]], ["state_change", "attribute_change", "state_change"])

    def test_partial_run_preserves_last_good_output_and_can_be_retried(self):
        output = self.directory / "history.json"
        self.assertEqual(self._cli(output).returncode, 0)
        expected = output.read_bytes()
        source = self.directory / "second.json"
        raw = source.read_bytes()
        source.write_bytes(raw[:len(raw) // 2])
        error = self._cli(output)
        self.assertEqual(error.returncode, 2)
        self.assertEqual(output.read_bytes(), expected)
        source.write_bytes(raw)
        self.assertEqual(self._cli(output).returncode, 0)
        self.assertEqual(output.read_bytes(), expected)

    def test_refuses_touching_blocks_and_non_utc_interval(self):
        self.first["query_until"] = self.second["query_from"]
        (self.directory / self.first["path"]).write_text("[]", encoding="utf-8")
        self._write_manifest()
        with self.assertRaisesRegex(ValueError, "must overlap"):
            import_history(self.manifest_path)
        self.manifest["from"] = "2025-02-10T01:00:00+01:00"
        self._write_manifest()
        with self.assertRaisesRegex(ValueError, "must specify UTC"):
            import_history(self.manifest_path)

    def test_refuses_to_replace_raw_input(self):
        source = self.directory / "first.json"
        original = source.read_bytes()
        self.assertEqual(self._cli(source).returncode, 2)
        self.assertEqual(source.read_bytes(), original)

    def test_refuses_conflicting_observations(self):
        path = self.directory / "second.json"
        rows = json.loads(path.read_bytes())
        rows[0][1]["state"] = "on"
        path.write_text(json.dumps(rows), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "conflicting observations"):
            import_history(self.manifest_path)

    def test_removed_entity_state_is_missing_and_never_a_physical_flank(self):
        path = self.directory / "second.json"
        rows = json.loads(path.read_bytes())
        rows[0][2:5] = [self._row(self.pump, "2025-02-11T12:00:00Z", ""),
                        self._row(self.pump, "2025-02-11T12:01:00Z", "on")]
        path.write_text(json.dumps(rows), encoding="utf-8")
        first_path = self.directory / "first.json"
        first = json.loads(first_path.read_bytes())
        first[1][0]["state"] = ""
        first_path.write_text(json.dumps(first), encoding="utf-8")
        entities = import_history(self.manifest_path)["entities"]
        self.assertEqual(entities[self.window]["prior_status"], "missing")
        events = entities[self.pump]["events"][-2:]
        self.assertEqual([row["kind"] for row in events], ["availability_change", "availability_change"])
        self.assertEqual(events[0]["availability"], "missing")
        self.assertEqual(events[0]["state"], "")


if __name__ == "__main__":
    unittest.main()
