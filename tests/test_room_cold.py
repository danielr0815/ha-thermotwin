"""Chronological and persistence checks for opt-in SHADOW reference learning."""

from contextlib import closing
from dataclasses import replace
from datetime import timedelta
import sqlite3

import pytest

from custom_components.thermotwin import room_cold as cold, room_forecast as rf, room_hydronics as hydro
from custom_components.thermotwin.observe_store import ObserveStore
from test_room_slab import (
    HOUR, MIN, NOW, PUMP, RETURN, ROOM, SUPPLY, VALVE, WIN, ZONE,
    _activate, _candidate, _database_contents, _events, _inputs, _profile, _span, journal,
)


def _learning():
    raw = _candidate()
    raw["shadow_joint"]["learn_cold_reference"] = True
    return raw


def _setup():
    cfg = rf.validate_profile(_learning())
    ids = {e: dict(signal_id=e, entity_id=e, kind=k) for e, k in rf.required_entities(cfg).items()}
    obs = _inputs()
    for signal in (VALVE, PUMP):
        obs[signal][0] = replace(obs[signal][0], start=NOW - 12 * HOUR)
    obs[cfg["outdoor"]] = [_span(-20, 40, 4.)]
    limits = {k: [(NOW - 23 * HOUR, NOW + HOUR)] for k in ids}
    return cfg, ids, obs, limits


def _sample():
    return cold.observations(*_setup(), NOW + HOUR)[0]


def _prior(sample, age=24, **changes):
    t = NOW - HOUR * age
    return sample | dict(start=cold.utc_text(t), learned_at=cold.utc_text(t + HOUR)) | changes


def test_learning_requires_explicit_slab_calibration_and_boolean():
    raw = _profile()
    raw["shadow_joint"]["learn_cold_reference"] = True
    with pytest.raises(ValueError):
        rf.validate_profile(raw)
    cfg = rf.validate_profile(_learning())
    assert rf.validate_profile(cfg) == cfg
    assert rf.required_entities(cfg) == rf.required_entities(rf.validate_profile(_candidate()))
    assert not cold.enabled(_candidate())
    for bad in (None, 1, "true", {}):
        raw = _learning()
        raw["shadow_joint"]["learn_cold_reference"] = bad
        with pytest.raises(ValueError):
            rf.validate_profile(raw)


def test_cold_edge_requires_quiet_transit_paths_fresh_air_closed_windows_and_confirmation():
    cfg, ids, obs, limits = _setup()

    def learn(spans=obs, minutes=60):
        return cold.observations(cfg, ids, spans, limits, NOW + minutes * MIN)

    assert not learn(minutes=44)
    row, = learn(minutes=45)
    assert row["offset_k"] == .5 and row["outdoor_c"] == 4 and cold.valid(row)
    for k in (PUMP, VALVE, WIN, SUPPLY, ROOM, RETURN):
        assert not learn(obs | {k: []})
    assert not learn(obs | {WIN: [_span(-60, -8, 0, None), _span(-8, 15, 1, None)]})
    limits[ROOM] = [(NOW - MIN, NOW + HOUR)]
    assert not learn()
    limits[ROOM] = limits[WIN]
    cfg["circuits"]["loop"]["flow_lph"] = None
    assert learn() and hydro.feedback(cfg, obs, NOW, NOW + HOUR)["loop"].landmark is None
    other = "number.other"
    cfg["circuits"]["crossing"] = dict(cfg["circuits"]["loop"], valve=other, return_sensor=None)
    cfg["zones"][ZONE]["paths"]["crossing"] = dict(meters=2., own=False)
    ids[other] = dict(signal_id=other)
    limits[other] = limits[WIN]
    obs[other] = [_span(-720, 60, 0, None)]
    assert learn()
    obs[PUMP] = [_span(-720, -600, 0, None), _span(-600, 60, 100, "%")]
    obs[other] = [_span(-720, -100, 1, None), _span(-100, 60, 0, None)]
    assert not learn()


def test_reference_is_frozen_before_start_and_follows_identity_retention_and_weather():
    cfg, ids, obs, limits = _setup()
    start = _sample()
    zone = cfg["zones"][ZONE]
    feedback = hydro.feedback(cfg, obs, NOW, NOW + HOUR)

    def evaluate(*samples):
        return cold.references(cfg, zone, ids, feedback, obs, limits, NOW + HOUR, samples)["loop"]

    fixed = evaluate()
    assert fixed == dict(status="fixed", count=0, bridged_count=0, reference_k=.25, last_at=None)
    prior = _prior(start, 90 * 24)
    assert evaluate(start, _prior(start, 1), _prior(start, 24 * 366),
                    prior | {"group": "other"}, prior | {"identity": "0" * 64}) == fixed
    learned = evaluate(prior, prior, start)
    assert learned["count"] == 1 and learned["last_at"] == prior["start"]
    assert learned["reference_k"] == pytest.approx((.25 + .5 * .5) / 1.5)
    assert evaluate(prior | {"outdoor_c": 9.})["reference_k"] == pytest.approx(.375 / 1.25)
    assert evaluate(_prior(start, 24 * 365 - 12))["count"] == 1
    assert evaluate(*(_prior(start, i * 24) for i in range(1, 41)))["count"] == cold.LIMIT
    assert evaluate(_prior(start, 72), _prior(start, 48), _prior(start, 24, offset_k=9.))["reference_k"] < .5
    ids[ROOM]["config_version"] = 2
    assert evaluate(prior) == fixed


def test_hourly_observation_survives_restart_without_training_on_display_or_itself(journal, tmp_path):
    _, bindings = journal
    store = ObserveStore(tmp_path / "learn.sqlite")
    store.initialize_room_forecasts()
    store.put_mappings(bindings.values())
    _activate(store, bindings, _learning())
    raw = {
        VALVE: [(-780, 0), (0, 100)], PUMP: [(-780, 0), (0, 100)],
        WIN: [(-780, "off")], ROOM: [(-5, 19.5)], RETURN: [(2, 20.5), (5, 20), (8, 21)],
        SUPPLY: [(2, 37)],
    }
    history = {bindings[e]["signal_id"]: {"events": [
        (NOW + m * MIN, str(v), "%" if e in (PUMP, VALVE) else None if e == WIN else "°C")
        for m, v in seq]} for e, seq in raw.items()}
    at = NOW + HOUR
    args = (store, list(bindings.values()), at)
    for _ in range(2):
        rf.tick(*args, clock=lambda: at + timedelta(seconds=30), history=history)
    store = ObserveStore(store.path)
    store.initialize_room_forecasts()
    row, = store.cold_samples(strict=True)
    assert row["learned_at"] == cold.utc_text(at + timedelta(seconds=30))
    assert row["offset_k"] == .5 and row["source"] is None
    profile = store.room_forecast_profile()
    chosen = rf._selected(profile, store.mappings())
    assert row["identity"] == cold.identity(profile, profile["zones"][ZONE], "loop", chosen)
    mounted = profile | {"history_rules": {"windows": {WIN: {"until": cold.utc_text(at)}}}}
    assert row["identity"] != cold.identity(mounted, profile["zones"][ZONE], "loop", chosen)
    assert rf.cold_candidates(store, profile, list(bindings.values()), at, history)
    assert not rf.cold_candidates(store, mounted, list(bindings.values()), at, history)
    before = _database_contents(store)
    rf.report(store, at + MIN, history=history)
    assert _database_contents(store) == before
    store.save_cold_samples(profile, [row | {"offset_k": 8}], at + MIN)
    assert store.cold_samples() == [row]
    _activate(store, bindings, _candidate())
    store.save_cold_samples(profile, [row], at + MIN)
    assert store.cold_samples() == []


def test_both_plans_apply_only_previous_evidence_and_leave_observe_unchanged(journal):
    store, bindings = journal
    _events(store, bindings, 12)
    _activate(store, bindings, _learning())
    cfg = store.room_forecast_profile()
    chosen = rf._selected(cfg, store.mappings())
    signature = cold.identity(cfg, cfg["zones"][ZONE], "loop", chosen)
    at = NOW + 30 * MIN
    original = rf.report(store, at)
    sample = _prior(_sample(), identity=signature, offset_k=-2.)
    store.save_cold_samples(cfg, [sample], NOW - 23 * HOUR)
    before = _database_contents(store)
    updated = rf.report(store, at)
    assert before == _database_contents(store)
    assert updated["current"] == original["current"] and updated["rows"] == original["rows"]
    assert updated["shadow_joint"] == original["shadow_joint"]
    for k in ("shadow_rolling", "shadow_stable"):
        a, b = [r[k]["zones"][ZONE] for r in (original, updated)]
        assert a["cold_reference"]["loop"]["status"] == "fixed"
        ref = b["cold_reference"]["loop"]
        assert ref["status"] == "learned" and ref["reference_k"] < 0
        assert b["slab_feedback"]["loop"]["estimated_wh"] == pytest.approx(-300 * ref["reference_k"])
        assert b["baseline_c"][2] > a["baseline_c"][2]
        assert a["return_feedback"] == b["return_feedback"]


def test_additive_schema_migration_strict_validation_and_retention(journal):
    store, bindings = journal
    _activate(store, bindings, _learning())
    cfg = store.room_forecast_profile()
    with closing(sqlite3.connect(store.path)) as db, db:
        db.execute("DROP TABLE room_cold_samples")
    store.initialize_room_forecasts()
    assert store.room_forecast_profile() == cfg and not store.cold_samples()
    for i in range(36, 0, -1):
        row = _prior(_sample(), 24 * i)
        store.save_cold_samples(cfg, [row], cold.utc(row["learned_at"]))
    assert len(store.cold_samples()) == cold.LIMIT + 1
    store.save_cold_samples(cfg, [], NOW + cold.RETENTION)
    assert not store.cold_samples()
    for invalid in ({"offset_k": float("nan")}, {"start": "yesterday"}, {"outdoor_c": None},
                    {"identity": "other"}, {"learned_at": cold.utc_text(NOW)}, {"offset_k": False}):
        assert not cold.valid(_sample() | invalid)
    with closing(sqlite3.connect(store.path)) as db, db:
        db.execute("INSERT INTO room_cold_samples VALUES ('loop', 'invalid', '{}')")
    assert store.cold_samples() == []
    with pytest.raises(ValueError, match="cold-start"):
        store.cold_samples(strict=True)


def test_only_confirmed_short_off_gaps_before_start_get_half_weight():
    cfg, ids, obs, limits = _setup()
    gap = replace(_span(-35, -34, 0, None, "shadow_reconstructed"), origin="estimated")
    left, right = _span(-720, -35, 0, None), _span(-34, 0, 0, None)
    data = obs | {VALVE: [left, right, obs[VALVE][1]]}

    def learn(parts):
        restored = obs | {VALVE: [*parts, obs[VALVE][1]]}
        return cold.observations(cfg, ids, data, limits, NOW + HOUR, quiet_spans=restored)

    assert not learn([left, right])
    for change in (dict(value=1), dict(quality="shadow_uncertain"), dict(end=NOW)):
        assert not learn([left, replace(gap, **change), right])
    assert not learn([replace(left, value=1), gap, right])
    assert not learn([replace(left, end=NOW - 40 * MIN), replace(gap, start=NOW - 40 * MIN), right])
    row, = learn([left, gap, right])
    assert row["bridged"]
    prior = _prior(row, 90 * 24)
    ref = cold.references(cfg, cfg["zones"][ZONE], ids, hydro.feedback(cfg, obs, NOW, NOW + HOUR),
                          obs, limits, NOW + HOUR, [prior])["loop"]
    assert ref["bridged_count"] == 1 and ref["reference_k"] == pytest.approx((.25 + .25 * .5) / 1.25)
    window = {WIN: [_span(-60, -35, 0, None), gap, _span(-34, 30, 0, None)]}
    row, = cold.observations(cfg, ids, obs, limits, NOW + HOUR, quiet_spans=obs | window)
    assert row["bridged"]
    window[WIN] = [_span(-60, 2, 0, None), replace(gap, start=NOW + 2 * MIN, end=NOW + 3 * MIN),
                   _span(3, 30, 0, None)]
    assert not cold.observations(cfg, ids, obs, limits, NOW + HOUR, quiet_spans=obs | window)


def test_late_binding_and_changed_or_old_outdoor_sensor_cannot_relabel_history():
    cfg, ids, obs, limits = _setup()
    sample = _sample()
    late = dict(config_version=2, effective_from=cold.utc_text(NOW + HOUR + timedelta(seconds=15)))
    assert not cold.observations(cfg, ids | {RETURN: ids[RETURN] | late}, obs, limits, NOW + HOUR)
    prior = _prior(sample, 90 * 24)
    outdoor = cfg["outdoor"]
    ids[outdoor]["config_version"] = 2
    new, = cold.observations(cfg, ids, obs, limits, NOW + HOUR)
    assert new["outdoor_id"] != sample["outdoor_id"] and new["identity"] == sample["identity"]
    feedback = hydro.feedback(cfg, obs, NOW, NOW + HOUR)
    ref = cold.references(cfg, cfg["zones"][ZONE], ids, feedback, obs, limits, NOW + HOUR, [prior])
    assert ref["loop"]["reference_k"] == pytest.approx((.25 + .25 * .5) / 1.25)
    obs[outdoor] = [_span(-150, 30, 4.)]
    old, = cold.observations(cfg, ids, obs, limits, NOW + HOUR)
    assert old["outdoor_id"] is None and old["outdoor_c"] is None
    obs[cfg["fallback_outdoor"]] = [_span(-5, 20, -1.)]
    alt, = cold.observations(cfg, ids, obs, limits, NOW + HOUR)
    assert alt["source"] == "fallback" and alt["outdoor_c"] == -1.


def test_shorter_private_retention_blocks_old_samples_before_and_after_expiry(journal):
    from custom_components.thermotwin.project_data import Retention

    original, bindings = journal
    store = ObserveStore(original.path, retention=lambda: Retention(raw_days=1))
    _activate(store, bindings, _learning())
    _events(store, bindings, 12)
    cfg = store.room_forecast_profile()
    chosen = rf._selected(cfg, store.mappings())
    signature = cold.identity(cfg, cfg["zones"][ZONE], "loop", chosen)
    sample = _prior(_sample(), age=21, identity=signature, offset_k=-2.)
    store.save_cold_samples(cfg, [sample], NOW - 20 * HOUR)
    assert store.cold_samples() == [sample]
    plan = rf.report(store, NOW + 30 * MIN)["shadow_stable"]
    assert plan["zones"][ZONE]["cold_reference"]["loop"]["status"] == "fixed"
    store.save_cold_samples(cfg, [], NOW + 4 * HOUR)
    assert not store.cold_samples()
    store.save_cold_samples(cfg, [sample], NOW - 20 * HOUR)
    store.prune(NOW + 4 * HOUR, raw_days=1, quality_days=7)
    assert not store.cold_samples()
