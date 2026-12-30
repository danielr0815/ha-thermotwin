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


def test_archive_reconciles_old_settled_and_open_rows_without_current_profile(journal):
    store, bindings = journal
    cutoff = forecasts.utc_text(ANCHOR - 24 * HOUR)
    now = ANCHOR + 48 * HOUR
    target_end = forecasts.utc_text(ANCHOR + HOUR)
    binding = bindings["sensor.study"]
    row = {
        "zone": "study", "horizon": 1, "anchor": forecasts.utc_text(ANCHOR),
        "issued_at": forecasts.utc_text(ANCHOR + timedelta(seconds=30)), "predicted": 20,
        "target_start": forecasts.utc_text(ANCHOR), "target_end": target_end,
        "measured_entity": binding["entity_id"], "signal_id": binding["signal_id"], "persistence": 19,
    }
    store.save_room_forecast_tick([row, row | {"zone": "other"}], [("study", 1, row["anchor"], None, False)], cutoff)
    store.put_room_forecast_profile(None)
    opened = ObserveStore(store.path)

    def due(at):
        return opened.room_forecast_rows(cutoff, pending_before=target_end, recover_at=forecasts.utc_text(at))

    forecasts.settle_room_forecasts(
        opened, bindings.values(), due(now), cutoff, defer_missing=True,
        retry_at=forecasts.utc_text(now + timedelta(minutes=5)),
    )
    assert not due(now)
    assert not opened.room_forecast_rows(cutoff, pending_before=target_end, retry_before=forecasts.utc_text(now))
    before = due(now + timedelta(minutes=5))
    assert [(r["zone"], r["settled"], r["actual"]) for r in before] == [("other", False, None), ("study", True, None)]

    # A much newer binding at the same entity name cannot fill the original signal.
    replacement = binding | {"signal_id": "new-owner"}
    history = {replacement["signal_id"]: {"events": [(ANCHOR, "90", "°C")]}}
    forecasts.settle_room_forecasts(opened, [replacement], before, cutoff, history=history, defer_missing=True)
    assert due(now + timedelta(minutes=5)) == before

    history = {binding["signal_id"]: {"events": [(ANCHOR, "22", "°C")]}}
    forecasts.settle_room_forecasts(opened, bindings.values(), before, cutoff, history=history)
    other, study = opened.room_forecast_rows(cutoff)
    assert other == row | {"zone": "other", "actual": 22, "settled": True, "actual_opened": None}
    assert study == row | {"actual": 22, "settled": True, "actual_opened": False}
    assert not due(now + HOUR)

    # Repeating a stale reconciliation cannot replace an already confirmed result.
    corrected = {binding["signal_id"]: {"events": [(ANCHOR, "25", "°C")]}}
    forecasts.settle_room_forecasts(opened, bindings.values(), before, cutoff, history=corrected)
    assert opened.room_forecast_rows(cutoff) == [other, study]


@pytest.mark.parametrize("before_commit", [False, True])
def test_recorder_capable_hour_stays_open_until_complete_data_even_with_live_mean(journal, before_commit):
    store, bindings = journal
    binding = bindings["sensor.study"]
    zone = "study"
    end = ANCHOR + HOUR
    cutoff = forecasts.utc_text(ANCHOR - HOUR)
    room = binding["signal_id"]
    sample(store, binding, ANCHOR, 20)
    row = {
        "zone": zone, "horizon": 1, "anchor": forecasts.utc_text(ANCHOR), "predicted": 19,
        "target_start": forecasts.utc_text(ANCHOR), "target_end": forecasts.utc_text(end),
        "measured_entity": binding["entity_id"], "signal_id": room, "persistence": 19,
    }
    store.save_room_forecast_tick([row, row | {"zone": "journal"}], [], cutoff)
    store.put_room_forecast_profile(None)
    # A journal-only row with the same observations can settle during Recorder failure.
    forecasts.settle_room_forecasts(store, bindings.values(), [row | {"zone": "journal"}], cutoff,
                                    defer_missing=True, recorder_expected=set())
    assert store.room_forecast_rows(cutoff)[0]["actual"] == 20
    forecasts.tick(store, bindings.values(), end, lambda: end, history={}, recorder_expected={room},
                   recorder_complete=before_commit,
                   recorder_through=end - timedelta(seconds=90) if before_commit else end)
    pending = store.room_forecast_rows(cutoff)[1]
    assert pending["actual"] is None and not pending["settled"]

    history = {room: {"events": [(ANCHOR, "20", "°C"), (ANCHOR + timedelta(minutes=10), "unavailable", None)]}}
    forecasts.tick(store, bindings.values(), end, lambda: end + timedelta(minutes=2), history=history,
                   recorder_through=end, recorder_expected={room}, recorder_queried={room})
    settled = store.room_forecast_rows(cutoff)[1]
    assert settled["actual"] is None and settled["settled"]


@pytest.mark.parametrize("flag", ["restored", "assumed_state", "optimistic"])
def test_unmeasured_journal_report_does_not_confirm_recorder_interruption(journal, flag):
    store, bindings = journal
    binding = bindings["sensor.study"]
    measured = ANCHOR + timedelta(seconds=30)
    store.append_event({
        **{key: binding[key] for key in ("entity_id", "signal_id", "source", "origin")},
        "event_at": measured.isoformat(), "received_at": measured.isoformat(), "measurement_at": measured.isoformat(),
        "state": "22", "unit": "°C", "source_kind": "ha_live", "event_role": "report", "attributes": {flag: True},
    })
    room = binding["signal_id"]
    cutoff = forecasts.utc_text(ANCHOR - HOUR)
    row = {
        "zone": "study", "horizon": 1, "anchor": forecasts.utc_text(ANCHOR), "predicted": 20,
        "target_start": forecasts.utc_text(ANCHOR), "target_end": forecasts.utc_text(ANCHOR + HOUR),
        "measured_entity": binding["entity_id"], "signal_id": room, "persistence": 19,
    }
    store.save_room_forecast_tick([row], [], cutoff)
    forecasts.settle_room_forecasts(
        store, bindings.values(), [row], cutoff, history={room: {"events": [(ANCHOR, "unknown", "°C")]}},
    )
    assert store.room_forecast_rows(cutoff)[0]["actual"] is None
