"""Export an OBSERVE report, mapping and minute dataset from a local store.

Example: python -m scripts.observe_report --store observe.sqlite3 --source demo
  --from 2026-01-01T00:00:00Z --until 2026-01-02T00:00:00Z --output output

Use --pseudonym-key-file and optionally --shift-days for a portable example.
Pseudonymization removes raw identifiers and attributes. Minute values remain
and can describe the occupancy and operation of a real building.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from custom_components.thermotwin.observe_forecast import ForecastArchive
from custom_components.thermotwin.observe_quality import (
    build_quality_report,
    iter_minutes,
    utc,
    utc_text,
)
from custom_components.thermotwin.observe_store import ObserveStore

_MAPPING_FIELDS = {
    "signal_id",
    "binding_id",
    "configuration_version",
    "config_version",
    "config_history_complete",
    "effective_from",
    "effective_from_basis",
    "source",
    "entity_id",
    "kind",
    "room_id",
    "unit",
    "confirmed",
    "critical",
    "role",
    "value_type",
    "dimensionless",
    "expected_interval_seconds",
    "max_age_seconds",
    "interpolation_max_gap_seconds",
    "fusion_weight",
}
_ID_FIELDS = {
    "signal_id": "signal",
    "binding_id": "binding",
    "source": "source",
    "entity_id": "entity",
    "from_entity": "entity",
    "to_entity": "entity",
    "room_id": "room",
}
_ID_LISTS = {"signals", "used", "excluded"}
_TIME_FIELDS = {"start", "end", "at", "observed_at", "from", "until", "effective_from"}


def _mapping_fields(item):
    filtered = {key: value for key, value in item.items() if key in _MAPPING_FIELDS}
    if "aliases" in item:
        filtered["aliases"] = [
            {key: alias.get(key) for key in ("entity_id", "from", "until")} for alias in item["aliases"]
        ]
    if item.get("config_history"):
        filtered["config_history"] = [_mapping_fields(version) for version in item["config_history"]]
    return filtered


class _Pseudonyms:
    def __init__(self, key: bytes | None, shift_days: int):
        if key is not None and len(key) < 16:
            raise ValueError("a pseudonym key must have at least 16 bytes")
        self.key = key
        self.shift = timedelta(days=shift_days)

    def _id(self, kind, value):
        if self.key is None or value is None:
            return value
        digest = hmac.new(self.key, f"{kind}\0{value}".encode(), hashlib.sha256).hexdigest()[:20]
        return f"{kind}.{digest}"

    def mapping(self, item):
        if self.key is None and not self.shift:
            return item
        return self.transform(_mapping_fields(item) if self.key is not None else item)

    def transform(self, value):
        if isinstance(value, list):
            return [self.transform(item) for item in value]
        if not isinstance(value, dict):
            return value
        transformed = {}
        for key, item in value.items():
            if key in _ID_FIELDS:
                item = self._id(_ID_FIELDS[key], item)
            elif key in _ID_LISTS and isinstance(item, list):
                item = [self._id("signal", signal) for signal in item]
            elif key in {"signals", "bindings", "weights"} and isinstance(item, dict):
                item = {self._id("signal", signal): self.transform(row) for signal, row in item.items()}
            elif key in {"room_temperatures", "phases"} and isinstance(item, dict):
                item = {self._id("room", room): self.transform(row) for room, row in item.items()}
            elif key in _TIME_FIELDS and item is not None and self.shift:
                item = utc_text(utc(item) + self.shift)
            else:
                item = self.transform(item)
            transformed[key] = item
        return transformed


def export_report(
    store_path,
    source,
    start,
    end,
    output,
    *,
    retention_days=None,
    forecast_path=None,
    pseudonym_key=None,
    shift_days=0,
):
    """Export JSON and JSON Lines files without altering source observations."""
    store_path, output = Path(store_path), Path(output)
    if not store_path.is_file() or (forecast_path is not None and not Path(forecast_path).is_file()):
        raise ValueError("the source store and any supplied forecast archive must already exist")
    if output.exists():
        raise ValueError("the output directory must be new")
    if retention_days is not None and retention_days <= 0:
        raise ValueError("configured retention must be positive")
    pseudonyms = _Pseudonyms(pseudonym_key, shift_days)
    store = ObserveStore(store_path)
    mappings, events, windows = store.report_inputs(start, end, source=source)
    if not mappings:
        raise ValueError("no mappings for the selected source")
    report = build_quality_report(mappings, events, start, end, coverage=windows, retention_days=retention_days)
    if forecast_path is not None:
        archive = ForecastArchive(forecast_path)
        weather_ids = [
            item["signal_id"]
            for item in mappings
            if any(version["kind"] == "weather_forecast" for version in [item, *item.get("config_history", [])])
        ]
        report["forecast_archive"] = archive.status(start, end, source=source, signal_ids=weather_ids)
    mapping_export = {"schema_version": 1, "mappings": [pseudonyms.mapping(item) for item in mappings]}
    with TemporaryDirectory(prefix="observe-export-", dir=output.parent) as temp:
        staging = Path(temp) / "results"
        staging.mkdir(mode=0o700)
        for name, value in (("report.json", pseudonyms.transform(report)), ("mapping.json", mapping_export)):
            (staging / name).write_text(
                json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
            )
        with (staging / "dataset.jsonl").open("w", encoding="utf-8") as file:
            for row in iter_minutes(mappings, events, start, end, coverage=windows):
                file.write(json.dumps(pseudonyms.transform(row), ensure_ascii=False, allow_nan=False) + "\n")
        staging.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", type=Path, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--from", dest="start", required=True)
    parser.add_argument("--until", dest="end", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--retention-days", type=int)
    parser.add_argument("--forecast-store", type=Path)
    parser.add_argument("--pseudonym-key-file", type=Path)
    parser.add_argument("--shift-days", type=int, default=0)
    options = parser.parse_args()
    try:
        key = options.pseudonym_key_file.read_bytes() if options.pseudonym_key_file else None
        export_report(
            options.store,
            options.source,
            options.start,
            options.end,
            options.output,
            retention_days=options.retention_days,
            forecast_path=options.forecast_store,
            pseudonym_key=key,
            shift_days=options.shift_days,
        )
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
