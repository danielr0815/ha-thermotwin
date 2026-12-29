"""Schema migration and point-in-time thermal, air and reference forecasts."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
from functools import lru_cache
import json
from pathlib import Path
from shutil import copyfile
import sqlite3

import pytest

from custom_components.thermotwin import room_forecast as rf, room_thermal as thermal
from custom_components.thermotwin.observe_store import ObserveStore

EXAMPLES = Path(__file__).parents[1] / "examples"
CONFIG = json.loads((EXAMPLES / "room_forecast_v2.json").read_text())
OLD = json.loads((EXAMPLES / "room_forecast_profile.json").read_text())
ZONE = "example_zone"
NOW = datetime(2026, 1, 21, 12, tzinfo=timezone.utc)
HOUR = timedelta(hours=1)
MIN = timedelta(minutes=1)
AIR = "sensor.example_air"
WIN = "binary_sensor.example_window"
ROOM = "sensor.example_zone_temperature"


def event(store, binding, time, value, *, received=None, unit=None):
    if unit is None:
        kind = binding["kind"]
        unit = {"co2": "ppm", "power": "W"}.get(kind)
        if kind.endswith("temperature"):
            unit = "°C"
        elif kind.endswith("command"):
            unit = "%"
    store.append_event({
        **{k: binding[k] for k in ("entity_id", "signal_id", "source", "origin")},
        "event_at": time.isoformat(), "received_at": (received or time).isoformat(),
        "state": value, "unit": unit, "source_kind": "ha_live",
    })


@lru_cache(maxsize=1)
def _journal_template(base_path):
    store = ObserveStore(base_path / "room-thermal-template.sqlite")
    store.initialize_room_forecasts()
    profile = rf.validate_profile(CONFIG | {"legacy": OLD})
    bindings = {
        e: dict(kind=kind, entity_id=e, signal_id="pin-" + e, enabled=True, origin="observed",
                source="ha-local", value_type="binary" if kind == "window_contact" else "continuous",
                max_age_seconds=600 if kind == "co2" else 3600)
        for e, kind in rf.required_entities(profile).items()
    }
    store.put_mappings(bindings.values())
    store.put_room_forecast_profile(rf.bind_profile(profile, bindings.values()))
    store.put_coverage([
        {**b, "start": (NOW - 13 * HOUR).isoformat(), "end": (NOW + 4 * HOUR).isoformat(),
         "complete": True, "source_kind": "ha_live"} for b in bindings.values()
    ])
    for age in range(13, 0, -1):
        for e, value in {
            ROOM: 20, OLD["outdoor"]: 0, CONFIG["fallback_outdoor"]: 8,
            "sensor.example_adjacent_temperature": 18, "number.example_pump": 100,
            "number.example_valve": 100, WIN: "off", CONFIG["supply"]: 36,
            "sensor.example_return": 28, "sensor.example_generation": 200,
        }.items():
            event(store, bindings[e], NOW - age * HOUR, value)
    return store.path, bindings


@pytest.fixture
def journal(tmp_path, tmp_path_factory):
    # Modules import this fixture directly. Cache the seed by session's temp
    # directory factory and open a separate database for every consumer.
    template, bindings = _journal_template(tmp_path_factory.getbasetemp())
    path = tmp_path / "v2.sqlite"
    path.touch(mode=0o600)
    copyfile(template, path)
    return ObserveStore(path), deepcopy(bindings)


def issue(store, bindings):
    rf.tick(store, bindings.values(), NOW, lambda: NOW)
    return rf.report(store, NOW)


def test_frozen_horizons_and_pinned_outcomes(journal):
    store, bindings = journal
    event(store, bindings[AIR], NOW - MIN, 1500)
    event(store, bindings[AIR], NOW - MIN / 2, 800, received=NOW)
    result = issue(store, bindings)
    current = result["current"][ZONE]
    assert current["provisional"] and current["mode"] == "heating"
    assert current["ppm"] == 1500 and current["quality"] == []
    first, third = result["rows"]
    assert first["measurement_key"] == current["measurement_key"]
    assert first["ventilation"]["status"] == "due"
    assert first["ventilation"]["loss_wh"] == pytest.approx(302.4)
    assert first["ventilation"]["expected_wh"] == pytest.approx(151.2)
    assert first["persistence"] == 20 and first["quiet"] is None
    assert first["comparison"] == pytest.approx(20.18)
    assert first["predicted"] == pytest.approx(20 + 0.02 - 0.08 + 0.13 * 1.163 * 90 * 8 * 0.9 / 900)
    assert first["revision"] == third["revision"]
    assert rf.validate_profile(result["profile"]) == result["profile"]
    assert "signal_ids" not in result["profile"]
    event(store, bindings[ROOM], NOW, 21)
    event(store, bindings[WIN], NOW + 80 * MIN, "on")
    event(store, bindings[WIN], NOW + 90 * MIN, "off")
    event(store, bindings[ROOM], NOW + 2 * HOUR, 22)
    store.put_room_forecast_profile(None)
    store = ObserveStore(store.path)
    store.initialize_room_forecasts()
    rf.tick(store, [], NOW + 3 * HOUR, lambda: NOW + 3 * HOUR)
    settled = rf.report(store, NOW + 3 * HOUR)["rows"]
    for row, original, measured, opened in zip(settled, [first, third], [21, 22], [False, True], strict=True):
        assert row == original | {"settled": True, "actual": measured, "actual_opened": opened}


def test_migration_of_legacy_ledger(journal):
    store, bindings = journal
    old = rf.bind_profile(rf.validate_profile(OLD), bindings.values())
    store.put_room_forecast_profile(old)
    before = issue(store, bindings)
    with sqlite3.connect(store.path) as db:
        db.execute("ALTER TABLE room_forecast_ledger DROP COLUMN actual_opened")
    store.initialize_room_forecasts()
    assert before == rf.report(store, NOW)
    store.put_room_forecast_profile(rf.bind_profile(rf.validate_profile(CONFIG), bindings.values(), old))
    result = issue(store, bindings)
    assert result["rows"] == before["rows"]
    assert "actual_opened" not in result["rows"][0]


def test_co2_samples_after_gap_and_contact(journal):
    store, b = journal
    for minutes, value in [(29, 1100), (23, 1200), (2, 1400)]:
        event(store, b[AIR], NOW - minutes * MIN, value)
    current = rf.report(store, NOW)["current"][ZONE]
    assert current["ppm"] == 1400
    assert current["ventilation"]["3"]["status"] == "unknown"
    event(store, b[WIN], NOW - 1.5 * MIN, "on")
    event(store, b[WIN], NOW - MIN, "off")
    current = rf.report(store, NOW)["current"][ZONE]
    assert current["mode"] == "recovery" and current["ppm"] is None


def test_optional_source_failure_keeps_forecast_and_pin(journal):
    store, bindings = journal
    profile = rf.validate_profile(CONFIG)
    required = [bindings[k] for k in (WIN, ROOM, CONFIG["outdoor"], CONFIG["pump"], "number.example_valve")]
    assert len(rf.bind_profile(profile, required)["signal_ids"]) == 5
    previous = store.room_forecast_profile()
    rebound = rf.bind_profile(profile, required + [dict(bindings[AIR], signal_id="new")], previous)
    assert rebound["signal_ids"][AIR] == previous["signal_ids"][AIR]
    store.put_room_forecast_profile(rebound)
    event(store, bindings[CONFIG["outdoor"]], NOW - 40 * MIN, "unavailable")
    event(store, bindings[AIR], NOW - MIN, 1800, unit="ppb")
    event(store, bindings[CONFIG["supply"]], NOW - 59 * MIN, "unavailable")
    result = issue(store, bindings)
    assert len(result["rows"]) == 2
    state = result["current"][ZONE]
    assert state["outside_source"] == "fallback"
    assert set(state["quality"]) == {"index_heat", "no_co2", "fallback_outside", "no_pipes"}
    assert state["ventilation"]["3"]["expected_wh"] is None
    with pytest.raises(ValueError):
        rf.bind_profile(profile, required[1:])


def test_quiet_is_parallel_only(journal):
    store, b = journal
    for age in range(7, 0, -1):
        for e in ("number.example_pump", "number.example_valve"):
            event(store, b[e], NOW - age * HOUR + MIN, 0)
    # Consecutive reports with brief intervening demand rule out quiet mode.
    assert issue(store, b)["rows"][0]["quiet"] is None


def test_passive_quiet_companion(journal):
    store, b = journal
    for e in ("number.example_pump", "number.example_valve"):
        with sqlite3.connect(store.path) as db:
            db.execute("DELETE FROM events WHERE signal_id=?", (b[e]["signal_id"],))
        event(store, b[e], NOW - 10 * HOUR, 0)
    result = issue(store, b)
    assert result["current"][ZONE]["mode"] == "idle"
    for row in result["rows"]:
        assert row["quiet"] == 20 and row["predicted"] != 20


def test_fractional_pump_shared_valves_and_settling():
    circuits = rf.validate_profile(CONFIG)["circuits"]
    back = {"loop": 27}
    for joint, steady, delta in [(0.4, False, 12), (1, False, 12), (1, True, 8)]:
        watts, used, _ = thermal.heat_inputs(circuits, {"number.example_valve": (joint, steady)}, 35, back)["loop"]
        assert used is steady and watts == pytest.approx(1.163 * 90 * joint * delta)
    circuits["loop"]["shared"] = True
    assert not thermal.heat_inputs(circuits, {"number.example_valve": (1, True)}, 35, back)["loop"][1]
    assert thermal.DECAY[4] == 0.5 and len(thermal.DECAY) == 12


def test_percent_window_contact_and_bounds():
    from types import SimpleNamespace
    spans = {"x": [SimpleNamespace(unit="%", value=100, start=NOW-HOUR, end=NOW)]}
    assert rf._windows(spans, ["x"], NOW-HOUR) == 1
    assert rf._window_at(spans, "x", NOW) == 1
    spans["x"][0].value = 50
    assert rf._windows(spans, ["x"], NOW-HOUR) is None
    for bad in [{"height_m": False}, {"models": {"1": {}, "3": {}}}, {"co2": ROOM},
                {"paths": {"loop": {"meters": 61, "own": True}}}]:
        invalid = deepcopy(CONFIG)
        invalid["zones"][ZONE].update(bad)
        with pytest.raises(ValueError):
            rf.validate_profile(invalid)


def test_optional_power_preserves_unit_conflicts_and_converts_uniform_kw():
    from types import SimpleNamespace
    left = SimpleNamespace(unit="kW", value=0.25, start=NOW-HOUR, end=NOW-HOUR/2)
    right = SimpleNamespace(unit="kW", value=0.35, start=NOW-HOUR/2, end=NOW)
    spans = {"meter": [left, right]}
    assert rf._mean(spans, "meter", NOW-HOUR, "W") == pytest.approx(300)
    right.unit = "W"
    assert rf._mean(spans, "meter", NOW-HOUR, "W") is None
    left.unit = right.unit = "kWh"
    assert rf._mean(spans, "meter", NOW-HOUR, "W") is None
