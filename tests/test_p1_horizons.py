"""Passive per-zone forecasts for explicitly configured target hours."""

from copy import deepcopy
import sqlite3

import pytest

from custom_components.thermotwin import room_forecast as rf
from custom_components.thermotwin.observe_store import ObserveStore
from test_room_thermal import AIR, CONFIG, HOUR, MIN, NOW, OLD, ROOM, ZONE, event, issue, journal

EXTENDED = {"6": {"intercept": 1.5}, "12": {"intercept": -0.75}, "24": {"intercept": 0.25}}


def _activate(store, bindings, raw):
    profile = rf.validate_profile(raw)
    store.put_room_forecast_profile(rf.bind_profile(profile, bindings.values(), store.room_forecast_profile()))


def _extended_profile():
    raw = deepcopy(CONFIG)
    raw["zones"][ZONE]["models"].update(EXTENDED)
    return raw


def test_optional_horizons_are_per_zone_and_validate_explicit_models():
    raw = _extended_profile()
    raw["zones"]["other"] = deepcopy(CONFIG["zones"][ZONE])
    raw["zones"]["other"]["paths"]["loop"]["meters"] = 6
    before = rf.validate_profile(raw)
    assert before["zones"][ZONE]["models"] == CONFIG["zones"][ZONE]["models"] | EXTENDED
    assert before["zones"]["other"]["models"] == CONFIG["zones"][ZONE]["models"]
    assert rf.validate_profile(before) == before

    for bad in [{"2": {"intercept": 1}}, {"6": {}}, {"6": {"intercept": float("inf")}},
                {"6": {"unknown_feature": 1}}, {"3": None}]:
        invalid = deepcopy(raw)
        invalid["zones"][ZONE]["models"].update(bad)
        with pytest.raises(ValueError):
            rf.validate_profile(invalid)
    del raw["zones"][ZONE]["models"]["3"]
    with pytest.raises(ValueError, match="horizons 1 and 3"):
        rf.validate_profile(raw)

    legacy = deepcopy(OLD)
    legacy["zones"][ZONE]["models"]["6"] = {"offset": 1.5}
    with pytest.raises(ValueError):
        rf.validate_profile(legacy)


def test_target_hour_outcomes_freeze_extended_forecasts_after_legacy_migration(journal):
    store, bindings = journal
    legacy_time = NOW - HOUR
    _activate(store, bindings, OLD)
    rf.tick(store, bindings.values(), legacy_time, lambda: legacy_time)
    legacy = rf.report(store, legacy_time)
    assert [row["horizon"] for row in legacy["rows"]] == [1, 3]
    with sqlite3.connect(store.path) as db:
        db.execute("ALTER TABLE room_forecast_ledger DROP COLUMN actual_opened")
    store = ObserveStore(store.path)
    store.initialize_room_forecasts()
    assert rf.report(store, legacy_time) == legacy

    _activate(store, bindings, _extended_profile() | {"legacy": OLD})
    event(store, bindings[AIR], NOW - MIN, 1500)
    result = issue(store, bindings)
    rows = {r["horizon"]: r for r in result["rows"] if r["issued_at"] == rf.utc_text(NOW)}
    assert list(rows) == [1, 3, 6, 12, 24]
    assert len({(r["measurement_key"], r["revision"]) for r in rows.values()}) == 1
    assert set(result["current"][ZONE]["ventilation"]) == {"1", "3"}
    assert rows[1]["ventilation"]["status"] == "due"
    assert rows[3]["comparison"] is not None
    signal = bindings[ROOM]["signal_id"]
    history = {signal: {"events": [], "means": {}}}
    for offset, coefficients in EXTENDED.items():
        horizon = int(offset)
        row = rows[horizon]
        end = NOW + horizon * HOUR
        start = end - HOUR
        assert (row["target_start"], row["target_end"]) == (rf.utc_text(start), rf.utc_text(end))
        assert row["predicted"] == 20 + coefficients["intercept"]
        assert row["comparison"] is None
        assert "ventilation" not in row and "actual_opened" not in row
        history[signal]["events"].extend([
            (start - MIN, "18", "°C"), (start, str(horizon), "°C"),
            (start + 30 * MIN, str(horizon + 2), "°C"), (end, "30", "°C"),
        ])

    _activate(store, bindings, CONFIG)
    store = ObserveStore(store.path)
    store.initialize_room_forecasts()
    before_end = NOW + 23 * HOUR
    rf.tick(store, bindings.values(), before_end, lambda: before_end + 3 * MIN, history=history)
    pending = rf.report(store, before_end)["rows"][-1]
    assert pending == rows[24] and not pending["settled"]
    end = NOW + 24 * HOUR
    rf.tick(store, bindings.values(), end, lambda: end + 3 * MIN, history=history)
    settled = rf.report(store, end)["rows"]
    long_rows = {r["horizon"]: r for r in settled if r["horizon"] > 3}
    for horizon in (6, 12, 24):
        assert long_rows[horizon] == rows[horizon] | {"settled": True, "actual": horizon + 1}


def test_missing_features_only_use_short_horizon_reduced_persistence(journal):
    store, bindings = journal
    raw = _extended_profile()
    del raw["zones"][ZONE]["models"]["12"]
    _activate(store, bindings, raw)
    assert [row["horizon"] for row in issue(store, bindings)["rows"]] == [1, 3, 6, 24]

    anchor = NOW + HOUR
    event(store, bindings[ROOM], NOW, 21)
    for entity in (CONFIG["outdoor"], CONFIG["fallback_outdoor"]):
        event(store, bindings[entity], NOW, "unavailable")
    rf.tick(store, bindings.values(), anchor, lambda: anchor, history={})
    issued = [r for r in rf.report(store, anchor)["rows"] if r["issued_at"] == rf.utc_text(anchor)]
    assert [r["horizon"] for r in issued] == [1, 3]
    assert all(r["predicted"] == 21 and "reduced" in r["quality"] for r in issued)
