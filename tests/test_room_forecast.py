"""Verify issuance, evidence boundaries and later outcomes using a private SQLite journal."""

from datetime import datetime, timedelta, timezone

import pytest

from custom_components.thermotwin import room_forecast as forecasts
from custom_components.thermotwin.observe_store import ObserveStore

ANCHOR = datetime(2026, 1, 10, 12, tzinfo=timezone.utc)
HOUR = timedelta(hours=1)
START = ANCHOR - 3 * HOUR
PROFILE = {
    "schema_version": 1, "pump": "number.pump", "outdoor": "sensor.outdoor",
    "zones": {
        "study": {
            "name": "Study", "indoor": "sensor.study", "neighbor": "sensor.neighbor",
            "windows": ["binary_sensor.window"], "valves": {"number.valve": 1},
            "models": {"1": {"slope": 1, "heatingRecent": 1}, "3": {"offset": 0.5}},
        },
    },
}


def sample(store, binding, time, value, *, received=None):
    kind = binding["kind"]
    unit = "°C" if kind.endswith("temperature") else "%" if kind.endswith("command") else None
    store.append_event({
        **{k: binding[k] for k in ("entity_id", "signal_id", "source", "origin")},
        "event_at": time.isoformat(), "received_at": (received or time).isoformat(),
        "state": value, "unit": unit, "source_kind": "ha_live",
    })


@pytest.fixture
def journal(tmp_path):
    store = ObserveStore(tmp_path / "observe.sqlite3")
    store.initialize_room_forecasts()
    profile = forecasts.validate_profile(PROFILE)
    bindings = {
        entity: {"kind": kind, "entity_id": entity, "signal_id": entity, "enabled": True,
                 "origin": "observed", "source": "ha-local",
                 "value_type": "binary" if kind == "window_contact" else "continuous",
                 "max_age_seconds": 3600}
        for entity, kind in forecasts.required_entities(profile).items()
    }
    store.put_mappings(bindings.values())
    store.put_room_forecast_profile(forecasts.bind_profile(profile, bindings.values()))
    store.put_coverage([
        {**b, "start": START.isoformat(), "end": (ANCHOR + 3 * HOUR).isoformat(),
         "complete": True, "source_kind": "ha_live"}
        for b in bindings.values()
    ])
    for index in range(3):
        at = START + index * HOUR
        for entity, value in {
            "sensor.study": 19 + index, "sensor.neighbor": 18, "sensor.outdoor": 10,
            "number.pump": 40, "number.valve": 100, "binary_sensor.window": "off",
        }.items():
            sample(store, bindings[entity], at, value)
    return store, bindings


def test_forecast_saves_once_and_pairs_exact_target_hour_after_restart(journal):
    store, bindings = journal
    sample(store, bindings["sensor.study"], ANCHOR, 23)
    sample(store, bindings["sensor.study"], ANCHOR - timedelta(minutes=5), 99, received=ANCHOR)
    forecasts.tick(store, bindings.values(), ANCHOR, lambda: ANCHOR)
    first, third = forecasts.report(store, ANCHOR)["rows"]
    assert first["predicted"] == pytest.approx(22.4)
    assert third["predicted"] == pytest.approx(21.5)
    assert first["target_start"] == forecasts.utc_text(ANCHOR)
    assert third["target_start"] == forecasts.utc_text(ANCHOR + 2 * HOUR)
    assert first["actual"] is None and not first["settled"]

    reopened = ObserveStore(store.path)
    reopened.put_room_forecast_profile(None)
    forecasts.tick(reopened, bindings.values(), ANCHOR, lambda: ANCHOR + timedelta(seconds=25))
    sample(reopened, bindings["sensor.study"], ANCHOR + HOUR, 77)
    forecasts.tick(reopened, bindings.values(), ANCHOR + HOUR, lambda: ANCHOR + HOUR)
    first, third = forecasts.report(reopened, ANCHOR + HOUR)["rows"]
    assert first["predicted"] == pytest.approx(22.4)
    assert first["actual"] == pytest.approx(23)
    assert first["settled"] and not third["settled"]

    forecasts.tick(reopened, bindings.values(), ANCHOR + 3 * HOUR, lambda: ANCHOR + 3 * HOUR)
    first, third = forecasts.report(reopened, ANCHOR + 3 * HOUR)["rows"]
    assert third["settled"] and third["actual"] is None
    assert first["actual"] == pytest.approx(23)


def test_downtime_or_unknown_missing_hour_never_creates_backdated_forecast(journal):
    store, bindings = journal
    forecasts.tick(store, bindings.values(), ANCHOR, lambda: ANCHOR + timedelta(minutes=8))
    assert forecasts.report(store, ANCHOR)["rows"] == []
    sample(store, bindings["number.valve"], ANCHOR - timedelta(minutes=10), "unavailable")
    forecasts.tick(store, bindings.values(), ANCHOR, lambda: ANCHOR)
    assert forecasts.report(store, ANCHOR)["rows"] == []


def test_joint_heat_does_not_multiply_separate_hour_means(journal):
    store, bindings = journal
    mid = ANCHOR - timedelta(minutes=30)
    sample(store, bindings["number.pump"], mid, 0)
    # Replace the most recent hour by a pump / valve pattern with zero overlap.
    sample(store, bindings["number.valve"], ANCHOR - HOUR + timedelta(seconds=1), 0)
    sample(store, bindings["number.valve"], mid, 100)
    forecasts.tick(store, bindings.values(), ANCHOR, lambda: ANCHOR)
    first = forecasts.report(store, ANCHOR)["rows"][0]
    assert first["predicted"] == pytest.approx(22.16 + 0.6 * 0.4 / 3600)


def test_profile_rejects_nonfinite_coefficients_and_wrong_roles():
    from copy import deepcopy

    profile = deepcopy(PROFILE)
    profile["zones"]["study"]["models"]["1"]["slope"] = float("nan")
    with pytest.raises(ValueError):
        forecasts.validate_profile(profile)
    profile = deepcopy(PROFILE)
    profile["pump"] = "sensor.study"
    with pytest.raises(ValueError, match="incompatible roles"):
        forecasts.validate_profile(profile)


def test_expired_during_calculation_cannot_be_published(journal):
    store, bindings = journal
    moments = iter([ANCHOR, ANCHOR + timedelta(minutes=3)])
    forecasts.tick(store, bindings.values(), ANCHOR, lambda: next(moments))
    assert forecasts.report(store, ANCHOR)["rows"] == []


def test_profile_pins_signal_across_entity_rename_and_rejects_rebinding(journal):
    store, bindings = journal
    previous = bindings["sensor.study"]
    renamed = dict(previous, entity_id="sensor.study_new", config_version=2,
                   effective_from=ANCHOR.isoformat())
    replacement = dict(previous, signal_id="replacement")
    store.put_mappings([renamed, replacement])
    runtime_bindings = [*bindings.values(), renamed, replacement]
    forecasts.tick(store, runtime_bindings, ANCHOR, lambda: ANCHOR)
    row = forecasts.report(store, ANCHOR)["rows"][0]
    assert row["predicted"] == pytest.approx(22.4)
    original_profile = store.room_forecast_profile()
    edited = forecasts.bind_profile(
        forecasts.validate_profile(PROFILE), [renamed, replacement, *bindings.values()], original_profile,
    )
    assert edited["signal_ids"]["sensor.study"] == previous["signal_id"]

    with pytest.raises(ValueError, match="ambiguous"):
        forecasts.bind_profile(forecasts.validate_profile(PROFILE), [*bindings.values(), replacement])


def test_late_recovery_preserves_a_known_hour_mean(journal):
    store, bindings = journal
    sample(store, bindings["sensor.study"], ANCHOR, 23)
    forecasts.tick(store, bindings.values(), ANCHOR, lambda: ANCHOR)
    later = ANCHOR + 48 * HOUR
    forecasts.tick(store, bindings.values(), later - timedelta(minutes=1), lambda: later)
    first, third = forecasts.report(store, later - HOUR)["rows"]
    assert first["actual"] == pytest.approx(23)
    assert third["actual"] is None and third["settled"]
