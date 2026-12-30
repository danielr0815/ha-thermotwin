"""Causal detector and household status evidence for the two rolling SHADOW variants."""

from copy import deepcopy

import pytest

from custom_components.thermotwin import room_forecast as rf, room_presence as rp
from custom_components.thermotwin.observe_quality import _normalize
from custom_components.thermotwin.room_shadow import HORIZONS
from test_room_hydronics import MIN, NOW, WIN, ZONE, _activate, _database_contents, _events, _profile, _span, journal

LOCAL = "binary_sensor.local_activity"
HALL = "binary_sensor.common_activity"
STATE = "sensor.household_state"


def _options():
    return dict(sensors={ZONE: [LOCAL]}, shared=[HALL], state=STATE,
                gains_k={ZONE: dict(zip(HORIZONS, (.5, .25, 0., .1, .2), strict=True))})


def _configured(options):
    raw = _profile()
    raw["shadow_joint"]["presence"] = options
    return raw


def test_optional_roles_distinct_validated_and_pinned(journal):
    _, bindings = journal
    raw = _configured(_options())
    cfg = rf.validate_profile(raw)
    assert rf.validate_profile(cfg) == cfg
    assert rf.required_entities(cfg) == rf.required_entities(rf.validate_profile(_profile())) | {
        LOCAL: "presence_contact", HALL: "presence_contact", STATE: "presence_state",
    }
    assert LOCAL not in rf.bind_profile(cfg, bindings.values())["signal_ids"]
    binding = dict(bindings[WIN], signal_id="first", entity_id=LOCAL, kind="presence_contact")
    before = rf.bind_profile(cfg, [*bindings.values(), binding])
    after = rf.bind_profile(cfg, [*bindings.values(), binding | {"signal_id": "new"}], before)
    assert after["signal_ids"][LOCAL] == "first"
    for extra in (dict(shared=[LOCAL]), dict(shared=[WIN]), dict(shared=[STATE]), dict(state=LOCAL),
                  dict(sensors={ZONE: []}), dict(other=True), dict(gains_k={ZONE: {"1": .1}}),
                  dict(sensors={"absent": [LOCAL]})):
        with pytest.raises(ValueError):
            rf.validate_profile(_configured(_options() | extra))
    for bad in (True, None, -.1, 1.01, float("nan"), float("inf")):
        options = _options()
        options["gains_k"][ZONE]["1"] = bad
        with pytest.raises(ValueError):
            rf.validate_profile(_configured(options))
    raw["shadow_joint"] = dict(presence=_options())
    with pytest.raises(ValueError):
        rf.validate_profile(raw)


def test_overlaps_are_counted_once_and_future_changes_are_excluded():
    more = "binary_sensor.more"
    options = _options() | {"sensors": {ZONE: [LOCAL, more]}}
    spans = {
        LOCAL: [_span(-80, -55, 1), _span(-55, 0, 0), _span(0, 30, 1)],
        more: [_span(-60, -57, 0), _span(-57, -47, 1), _span(-47, 0, 0)],
        HALL: [_span(-60, -50, 0), _span(-50, -40, 1), _span(-40, 0, 0)],
        STATE: [_span(-10, 0, 1), _span(0, 30, 3)],
    }
    result = rp.observe(options, spans, NOW)[ZONE]
    assert result["active_minutes"] == 13 and result["shared_minutes"] == 20
    assert result["occupancy"] == "home"
    assert result["weight"] == pytest.approx(.7 * 9 / 26 + .3 * 16 / 41 - .2)
    assert result["delta_k"]["1"] == pytest.approx(.5 * result["weight"])


def test_household_status_is_not_a_room_count_and_vacation_conflict_is_neutral():
    assert rp.activity_weight(0, 0, "unknown") == rp.activity_weight(3, 4, "unclear") == -.2
    assert rp.activity_weight(0, 4, "home") == rp.activity_weight(0, 0, "visit") == 0
    assert rp.activity_weight(0, 0, "vacation") == rp.activity_weight(4, 4, "vacation") == -.4
    assert rp.activity_weight(30, 45, "home") == rp.activity_weight(60, 60, "visit") == .8
    spans = {LOCAL: [_span(-60, 0, 0)], HALL: [_span(-60, 0, 1)], STATE: [_span(-5, 0, 3)]}
    result = rp.observe(_options(), spans, NOW)[ZONE]
    assert result["status"] == "conflict" and not any(result["delta_k"].values())
    for bad in (None, "1", True, "away", "unavailable", "unknown", "invalid"):
        sample = _normalize({"state": bad, "event_at": NOW}, {"kind": "presence_state"})
        assert sample.reason and sample.value is None


def _prepare(journal, age=None):
    store, bindings = journal
    _events(store, bindings, 12)
    extra = {}
    for key in (LOCAL, HALL, STATE):
        extra[key] = dict(bindings[WIN], entity_id=key, signal_id="pin-" + key,
                          kind="presence_state" if key == STATE else "presence_contact",
                          value_type="continuous" if key == STATE else "binary",
                          max_age_seconds=age if key == STATE else None)
    store.put_mappings(extra.values())
    bindings.update(extra)
    _activate(store, bindings, _profile())
    at = NOW + 30 * MIN
    old = rf.report(store, at, history={})
    _activate(store, bindings, _configured(_options()))
    return store, bindings, old, at


def _history(bindings, **states):
    return {bindings[entity]["signal_id"]: {"events": [
        (NOW + minute * MIN, value, None) for minute, value in sequence
    ]} for entity, sequence in states.items()}


def test_recorder_status_and_motion_change_only_passive_replanning_once(journal):
    store, bindings, old, at = _prepare(journal)
    history = _history(bindings, **{LOCAL: [(-80, "on")], HALL: [(-80, "off")],
                                     STATE: [(-80, "visit"), (30, "vacation")]})
    initial = deepcopy(history)
    before = _database_contents(store)
    report = rf.report(store, at, history=history)
    assert history == initial and _database_contents(store) == before
    for name in ("rows", "current", "shadow_joint"):
        assert old[name] == report[name]
    for name in ("shadow_rolling", "shadow_stable"):
        a, b = [item[name]["zones"][ZONE] for item in (old, report)]
        assert "presence" not in a
        assert b["presence"]["occupancy"] == "visit"
        assert b["presence"]["active_minutes"] == 60
        assert a["elapsed_delta_k"] == b["elapsed_delta_k"]
        for h, delta in [(1, .4), (2, .3), (3, .2), (6, 0), (12, .08), (24, .16), (36, .08), (48, 0)]:
            assert b["baseline_c"][h - 1] - a["baseline_c"][h - 1] == pytest.approx(delta)


def test_missing_or_interrupted_contact_keeps_the_whole_plan_available(journal):
    store, bindings, old, at = _prepare(journal)
    for local in ([], [(-29, "off")], [(-60, "off"), (1, "unavailable"), (2, "off")]):
        history = _history(bindings, **{LOCAL: local, HALL: [(-60, "on")], STATE: [(-60, "home")]})
        result = rf.report(store, at, history=history)
        for name in ("shadow_rolling", "shadow_stable"):
            zone = result[name]["zones"][ZONE]
            assert zone["presence"]["status"] == "missing" and zone["presence"]["weight"] == 0
            assert zone["baseline_c"] == old[name]["zones"][ZONE]["baseline_c"]
            assert result[name]["intervals"] == old[name]["intervals"]


def test_recorded_status_expiry_and_outages_use_only_known_motion(journal):
    store, bindings, _, at = _prepare(journal, age=120)
    for states, expected, weight in (
        ([(27, "vacation")], "unknown", -.2), ([(29, "vacation")], "vacation", -.4),
        ([(29, "visit")], "visit", 0), ([(29, "home")], "home", 0), ([(29, "unclear")], "unclear", -.2),
        ([(28, "home"), (29, "unavailable")], "unknown", -.2),
    ):
        history = _history(bindings, **{LOCAL: [(-60, "off")], HALL: [(-60, "off")], STATE: states})
        result = rf.report(store, at, history=history)["shadow_rolling"]["zones"][ZONE]["presence"]
        assert result["occupancy"] == expected and result["weight"] == weight


@pytest.mark.parametrize("restored", [True, False])
def test_newer_recorder_beats_old_snapshot_even_after_restart(journal, restored):
    store, bindings, _, at = _prepare(journal, age=1e13)
    for e, value in ((LOCAL, "on"), (STATE, "home")):
        b = bindings[e]
        store.put_coverage([{**b, "start": (NOW - 90 * MIN).isoformat(), "end": at.isoformat(),
                             "complete": True, "source_kind": "ha_live"}])
        store.append_event({
            **{k: b[k] for k in ("entity_id", "signal_id", "source", "origin")},
            "boundary": True, "state": value, "source_kind": "ha_live", "attributes": {"restored": restored},
            "received_at": NOW.isoformat(), "event_at": NOW.isoformat(),
            "measurement_at": (NOW - (1 if restored else 95) * MIN).isoformat(),
        })
    history = _history(bindings, **{LOCAL: [(-65, "off")], HALL: [(-65, "off")], STATE: [(-65, "vacation")]})
    assert rf._issue(store, store.room_forecast_profile(), bindings.values(), NOW, history=history)
    result = rf.report(store, at, history=history)["shadow_rolling"]["zones"][ZONE]["presence"]
    assert result["occupancy"] == "vacation" and result["active_minutes"] == 0
    assert result["weight"] == -.4


def test_private_backup_rejects_mismatched_detector_and_state(journal):
    from custom_components.thermotwin import project_backup as backup

    store, bindings, _, _ = _prepare(journal)
    with store._connection(write=True) as db:
        profile = store.room_forecast_profile()
        expected = backup._validated_observe_bindings(db)
        backup._validate_observe_profile(profile, expected)
        for e, change in [(LOCAL, {"entity_id": "switch.incompatible"}), (STATE, {"value_type": "binary"}),
                          (STATE, {"aliases": [{"entity_id": "switch.incompatible"}]})]:
            signal = bindings[e]["signal_id"]
            with pytest.raises(ValueError, match="presence"):
                backup._validate_observe_profile(profile, expected | {signal: expected[signal] | change})
        db.execute("UPDATE mapping_versions SET data=json_set(data,'$.value_type','binary') WHERE signal_id=?",
                   (bindings[STATE]["signal_id"],))
        with pytest.raises(ValueError, match="Invalid persisted OBSERVE binding$"):
            backup._validated_observe_bindings(db)
