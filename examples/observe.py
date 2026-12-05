"""Generate two minutes of synthetic OBSERVE data and verify the exported values."""

import argparse
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from custom_components.thermotwin.observe_store import ObserveStore
from scripts.observe_report import export_report


def generate(output: Path) -> None:
    start = datetime(2026, 1, 5, 6, tzinfo=UTC)

    def at(seconds):
        return (start + timedelta(seconds=seconds)).isoformat()

    with TemporaryDirectory() as tmp:
        store = ObserveStore(Path(tmp) / "simulation.sqlite3")
        pump = dict(
            source="simulation",
            signal_id="pump",
            entity_id="binary_sensor.demo_pump",
            value_type="binary",
            kind="pump_command",
            confirmed=True,
            origin="synthetic",
        )
        room = dict(
            source="simulation",
            signal_id="room",
            entity_id="sensor.demo_room",
            room_id="demo",
            kind="room_temperature",
            unit="°C",
            max_age_seconds=300,
            confirmed=True,
            origin="synthetic",
        )
        store.put_mappings([pump, room])
        for binding, changes in (
            (pump, [(-1, "on"), (10, "off"), (40, "on"), (70, "off")]),
            (room, [(0, 20), (15, 24)]),
        ):
            signal = {k: binding[k] for k in ("source", "signal_id", "entity_id", "origin")}
            store.append_events(
                [
                    dict(
                        signal,
                        event_at=at(t),
                        received_at=at(t),
                        state=value,
                        source_kind="ha_live",
                        unit=binding.get("unit"),
                    )
                    for t, value in changes
                ]
            )
            store.put_coverage(
                [
                    dict(
                        signal,
                        start=at(-1),
                        end=at(120),
                        complete=True,
                        source_kind="ha_live",
                        reason="synthetic_fixture",
                        config_version=1,
                    )
                ]
            )
        export_report(store.path, "simulation", at(0), at(120), output)
    minutes = [
        json.loads(row)["signals"] for row in (output / "dataset.jsonl").read_text().splitlines()
    ]
    pump_seconds = [row["pump"]["confirmed_on_seconds"] for row in minutes]
    mean = minutes[0]["room"]["value"]
    if pump_seconds != [30, 10] or mean != 23:
        raise ValueError(f"Unexpected synthetic result: {pump_seconds}, {mean}")
    print(f"Virtueller Pumpenbefehl: {pump_seconds} s. Erste Minute: {mean} °C.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output", type=Path, help="new directory for dataset, quality report and mapping"
    )
    generate(parser.parse_args().output)
