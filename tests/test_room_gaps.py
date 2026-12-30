"""Bounded estimates for SHADOW and their separation from OBSERVE evidence."""

from datetime import timedelta, timezone

import pytest

from homeassistant.components.recorder import history as ha_history
from homeassistant.core import State

from custom_components.thermotwin import recorder_history, room_forecast as rf
from custom_components.thermotwin.observe_quality import _Span
from custom_components.thermotwin.recorder_merge import RECORDER_HELD, RecorderEvidence
from test_room_thermal import CONFIG, HOUR, MIN, NOW, ROOM, WIN, ZONE, event, journal
from test_shadow import PUMP, VALVE, _activate
from test_shadow_schedule import _database_contents, _scheduled_profile
from test_stable_profile import STABILITY


def _show_shadow(store, bindings, profile=None):
    event(store, bindings[PUMP], NOW - MIN, 0)
    event(store, bindings[ROOM], NOW, 20)
    _activate(store, bindings, profile or _scheduled_profile())
    return NOW + 2 * MIN


@pytest.mark.parametrize("entity", [PUMP, VALVE, WIN])
@pytest.mark.parametrize("seconds,uncertain", [(300, 0), (301, 1), (1800, 1), (1801, None)])
def test_shadow_reconstructs_bounded_explicit_state_outages(journal, entity, seconds, uncertain):
    store, bindings = journal
    now = _show_shadow(store, bindings)
    before = rf.report(store, now)
    assert before["current"][ZONE]["shadow_plan"] is not None
    assert "shadow_gaps" not in before
    assert "shadow_diagnostics" not in before

    left = NOW - HOUR + 10 * MIN
    event(store, bindings[entity], left, "unavailable")
    event(store, bindings[entity], left + timedelta(seconds=seconds), "off" if entity == WIN else 100)
    report = rf.report(store, now)
    zone = report["current"][ZONE]
    assert {"entity_id": entity, "start": rf.utc_text(now - HOUR), "reason": "explicit_outage"} in zone["gaps"]
    if uncertain is None:
        assert "shadow_gaps" not in report
        assert zone["shadow"] is None and zone["shadow_plan"] is None
    else:
        assert report["shadow_gaps"] == dict(count=1, uncertain=uncertain, max_seconds=seconds)
        assert "shadow_diagnostics" not in report
        assert isinstance(report["shadow_gaps"]["max_seconds"], float)
        assert zone["shadow"] == before["current"][ZONE]["shadow"]
        assert zone["shadow_plan"] == before["current"][ZONE]["shadow_plan"]


def test_shadow_gap_estimates_stay_out_of_observed_report_and_journal(journal):
    store, bindings = journal
    no_shadow = _scheduled_profile()
    del no_shadow["zones"][ZONE]["shadow"]
    _activate(store, bindings, no_shadow)
    rf.tick(store, bindings.values(), NOW - HOUR, lambda: NOW - HOUR)
    left = NOW - 30 * MIN
    event(store, bindings[ROOM], left, "unknown")
    event(store, bindings[ROOM], left + 4 * MIN, 20)
    event(store, bindings[PUMP], NOW - MIN, 0)
    event(store, bindings[ROOM], NOW, 21)
    rf.tick(store, bindings.values(), NOW, lambda: NOW)
    now = NOW + 2 * MIN
    before = rf.report(store, now)
    forecast, = [row for row in before["rows"] if row["horizon"] == 1]
    assert forecast["settled"] and forecast["actual"] is None
    assert "shadow_diagnostics" not in before

    _activate(store, bindings, _scheduled_profile())
    database = _database_contents(store)
    with_shadow = rf.report(store, now)
    assert with_shadow["shadow_gaps"]["count"] == 1
    assert with_shadow["current"][ZONE]["shadow_plan"] is not None
    raw = {key: value for key, value in with_shadow["current"][ZONE].items() if key not in {"shadow", "shadow_plan"}}
    assert raw == before["current"][ZONE]
    assert raw["indoor"] == 21
    assert with_shadow["rows"] == before["rows"]
    assert _database_contents(store) == database


def test_closed_short_outages_restore_rolling_and_stable_shadow_in_real_report(journal):
    store, bindings = journal
    now = _show_shadow(store, bindings, _scheduled_profile() | {
        "shadow_joint": {"rolling": True, "stability": STABILITY},
    })
    baseline = rf.report(store, now)
    assert baseline["shadow_rolling"] is not None
    assert baseline["shadow_stable"] is not None

    for entity, state, seconds in [(PUMP, 100, 301), (VALVE, 100, 300), (WIN, "off", 45)]:
        left = NOW - 2 * HOUR + 20 * MIN
        event(store, bindings[entity], left, "unavailable")
        event(store, bindings[entity], left + timedelta(seconds=seconds), state)

    report = rf.report(store, now)
    assert report["shadow_gaps"] == dict(count=3, uncertain=1, max_seconds=301)
    assert report["shadow_rolling"] is not None
    assert report["shadow_stable"] is not None


@pytest.mark.parametrize("entity", [PUMP, VALVE], ids=["pump", "valve"])
def test_missing_rolling_command_frame_names_only_the_signal_with_an_outage(journal, entity):
    store, bindings = journal
    now = _show_shadow(store, bindings, _scheduled_profile() | {"shadow_joint": {"rolling": True}})
    assert rf.report(store, now)["shadow_rolling"] is not None

    left = NOW - 2 * HOUR + 10 * MIN
    right = left + 31 * MIN
    event(store, bindings[entity], left, "unavailable")
    event(store, bindings[entity], right, 100)
    report = rf.report(store, now)

    assert report["shadow_rolling"] is None
    diagnostics = report["shadow_diagnostics"]
    assert {row["entity_id"] for row in diagnostics} == {entity}
    assert dict(
        entity_id=entity, reason="missing_frame", start=rf.utc_text(NOW - 2 * HOUR),
        end=rf.utc_text(NOW - HOUR), detail="frame_commands",
    ) in diagnostics
    assert dict(
        entity_id=entity, reason="reconstruction_blocked", start=rf.utc_text(left),
        end=rf.utc_text(right), detail="gap_too_long;before;after",
    ) in diagnostics


def test_recorder_contact_outage_does_not_create_an_observed_opening(journal):
    store, bindings = journal
    now = _show_shadow(store, bindings)
    rf.tick(store, bindings.values(), NOW - HOUR, lambda: NOW - HOUR)
    left = NOW - 30 * MIN
    event(store, bindings[WIN], left, "unavailable")
    event(store, bindings[WIN], left + 4 * MIN, "on")
    event(store, bindings[WIN], left + 5 * MIN, "off")
    history = {bindings[WIN]["signal_id"]: {"events": [
        (left - MIN, "off", None),
        (left, "unavailable", None),
        (left + 2 * MIN, "unknown", None),
        (left + 4 * MIN, "on", None),
        (left + 5 * MIN, "off", None),
    ]}}
    rf.tick(store, bindings.values(), NOW, lambda: NOW, history=history)
    report = rf.report(store, now, history=history)
    assert report["shadow_gaps"] == dict(count=1, uncertain=1, max_seconds=240)
    assert report["current"][ZONE]["shadow_plan"] is not None
    outcome, = [row for row in report["rows"] if row["horizon"] == 1 and row["settled"]]
    assert outcome["actual_opened"] is None


def _restart_history(
    store, binding, left, snapshot, right, *, outage="unavailable", recorder_recovered=True,
    conflicting_recovery=None,
):
    state, unit = ("off", None) if binding["entity_id"] == WIN else ("100", "%")
    identity = {key: binding[key] for key in ("entity_id", "signal_id", "source", "origin")}
    received = timedelta(microseconds=553)
    if snapshot is not None:
        store.append_event(identity | dict(
            state=None, unit=None, measurement_at=None, boundary=True, source_kind="ha_live",
            event_at=rf.utc_text(snapshot), received_at=rf.utc_text(snapshot + received),
        ))
    events = [(left - MIN, state, unit), (left, outage, None)]
    if right is not None:
        journal_recovery = right if conflicting_recovery else right + timedelta(milliseconds=217)
        event(store, binding, journal_recovery, conflicting_recovery or state, received=journal_recovery + received)
        if recorder_recovered:
            events.append((right, state, unit))
    return {binding["signal_id"]: {"events": events}}


@pytest.mark.parametrize("entity,outage,removed,snapshot", [
    (PUMP, "unavailable", False, True), (VALVE, "unknown", False, True), (WIN, "unavailable", False, True),
    (PUMP, "unavailable", True, True), (VALVE, "unknown", True, True),
    (PUMP, "unavailable", True, False),
])
def test_recorder_outage_covers_empty_restart_snapshot_only_in_shadow(journal, entity, outage, removed, snapshot):
    store, bindings = journal
    shadow = _scheduled_profile() | {"shadow_joint": {"rolling": True, "stability": STABILITY}}
    now = _show_shadow(store, bindings, shadow)
    rf.tick(store, bindings.values(), NOW - HOUR, lambda: NOW - HOUR)
    left = NOW - 40 * MIN + timedelta(milliseconds=176)
    duration = 432.361 if removed else 52.361
    right = left + timedelta(seconds=duration)
    history = _restart_history(
        store, bindings[entity], left, right - timedelta(seconds=8) if snapshot else None, right, outage=outage,
    )
    if removed:
        history[bindings[entity]["signal_id"]]["events"].insert(2, (left + timedelta(seconds=29), "", None))
    if entity == WIN:
        history[bindings[entity]["signal_id"]]["events"].insert(2, (right - timedelta(seconds=4), "unknown", None))
    rf.tick(store, bindings.values(), NOW, lambda: NOW, history=history)

    no_shadow = _scheduled_profile()
    del no_shadow["zones"][ZONE]["shadow"]
    _activate(store, bindings, no_shadow)
    observed = rf.report(store, now, history=history)

    _activate(store, bindings, shadow)
    database = _database_contents(store)
    report = rf.report(store, now, history=history)
    zone = report["current"][ZONE]
    assert report["shadow_gaps"] == dict(count=1, uncertain=int(removed), max_seconds=duration)
    assert "shadow_diagnostics" not in report
    assert zone["shadow_plan"] is not None
    assert report["shadow_rolling"] is not None
    assert report["shadow_stable"] is not None
    raw = {key: value for key, value in zone.items() if key not in {"shadow", "shadow_plan"}}
    assert raw == observed["current"][ZONE]
    assert report["rows"] == observed["rows"]
    if entity == WIN:
        outcome, = [row for row in report["rows"] if row["horizon"] == 1 and row["settled"]]
        assert outcome["actual_opened"] is None
    assert _database_contents(store) == database


@pytest.mark.parametrize("snapshot_offset,duration,outage,recorder_recovered", [
    pytest.param(-8, 52, "unavailable", True, id="partially-covered"),
    pytest.param(44, 52, "", True, id="unconfirmed"),
    pytest.param(1793, 1801, "unavailable", True, id="too-long"),
    pytest.param(44, None, "unavailable", False, id="still-open"),
    pytest.param(44, 52, "unavailable", False, id="journal-only-recovery"),
    pytest.param(44, 52, "removed-only", True, id="no-explicit-outage-before-removal"),
    pytest.param(44, 52, "changed-after-removal", True, id="commands-differ-across-removal"),
    pytest.param(44, 52, "live-before-removal", True, id="live-command-disagrees-with-left-recorder-bound"),
    pytest.param(44, 52, "ambiguous-removal", True, id="valid-command-at-same-time-as-removal"),
])
def test_restart_snapshot_cannot_extend_or_replace_recorder_outage_evidence(
    journal, snapshot_offset, duration, outage, recorder_recovered,
):
    store, bindings = journal
    now = _show_shadow(store, bindings, _scheduled_profile() | {"shadow_joint": {"rolling": True}})
    assert rf.report(store, now)["shadow_rolling"] is not None
    left = NOW - 40 * MIN
    right = None if duration is None else left + timedelta(seconds=duration)
    removed = outage.endswith("-removal") or outage == "removed-only"
    snapshot = left + timedelta(seconds=29 if outage == "ambiguous-removal" else snapshot_offset)
    history = _restart_history(
        store, bindings[VALVE], left, snapshot, right,
        outage="" if outage == "removed-only" else "unavailable" if removed else outage,
        recorder_recovered=recorder_recovered,
    )
    if removed:
        events = history[bindings[VALVE]["signal_id"]]["events"]
        events.insert(2, (left + timedelta(seconds=29), "", None))
        if outage == "changed-after-removal":
            events[-1] = (right, "0", "%")
        elif outage == "live-before-removal":
            event(store, bindings[VALVE], left - timedelta(seconds=10), 0)
        elif outage == "ambiguous-removal":
            events.insert(3, (left + timedelta(seconds=29), "0", "%"))

    report = rf.report(store, now, history=history)
    assert "shadow_gaps" not in report
    assert report["current"][ZONE]["shadow_plan"] is None
    assert report["shadow_rolling"] is None
    assert any(row["entity_id"] == VALVE for row in report["shadow_diagnostics"])


@pytest.mark.parametrize("recorder_recovered,conflicting_recovery", [
    pytest.param(False, None, id="outage-continuation-with-journal-only-recovery"),
    pytest.param(True, "on", id="conflicting-live-recovery"),
])
def test_restart_snapshot_needs_uncontested_recorder_recovery(journal, recorder_recovered, conflicting_recovery):
    store, bindings = journal
    now = _show_shadow(store, bindings, _scheduled_profile() | {"shadow_joint": {"rolling": True}})
    left = NOW - 40 * MIN
    right = left + timedelta(seconds=52)
    history = _restart_history(
        store, bindings[WIN], left, right - timedelta(seconds=8), right,
        recorder_recovered=recorder_recovered, conflicting_recovery=conflicting_recovery,
    )
    if not recorder_recovered:
        history[bindings[WIN]["signal_id"]]["events"].append((right - timedelta(seconds=4), "unknown", None))

    report = rf.report(store, now, history=history)
    assert "shadow_gaps" not in report


def _fragmented_restart_history(store, binding, left, right, now, value, unit, other, obstacle):
    # Successive startup reports can carry the original state without
    # establishing a certified capture window.
    with store._connection(write=True) as db:
        db.execute("DELETE FROM coverage WHERE signal_id = ?", (binding["signal_id"],))
    before = left - (2 * HOUR if obstacle == "held-temperature" else MIN)
    capture_end = before if obstacle == "held-temperature" else left
    for lower, upper in [(NOW - 13 * HOUR, capture_end), (right, now)]:
        store.put_coverage([binding | dict(start=rf.utc_text(lower), end=rf.utc_text(upper),
                                           complete=True, source_kind="ha_live")])
    for index, (missing, reported) in enumerate([(29, 29.5), (86, 87), (150, 151), (225, 227),
                                                   (352, 368), (425, 431.5)]):
        missing_at, reported_at = (left + timedelta(seconds=offset) for offset in (missing, reported))
        store.append_event({key: binding[key] for key in ("entity_id", "signal_id", "source", "origin")} | dict(
            state=None, unit=None, measurement_at=None, boundary=True, source_kind="ha_live",
            event_at=rf.utc_text(missing_at), received_at=rf.utc_text(missing_at),
        ))
        event(store, binding, reported_at, other if index == 2 and obstacle == "changed-live" else value, unit=unit)
        if index == 2 and obstacle == "covered-live":
            store.put_coverage([binding | dict(start=rf.utc_text(reported_at), end=rf.utc_text(reported_at + MIN),
                                               complete=True, source_kind="ha_live")])
    return {binding["signal_id"]: {"events": [
        (before, str(value), unit), (left, "unavailable", None),
        (right, str(other if obstacle == "changed-recovery" else value), unit),
    ]}}


@pytest.mark.parametrize("entity", [PUMP, VALVE])
@pytest.mark.parametrize("obstacle", [None, "changed-live", "covered-live", "changed-recovery"])
def test_shadow_recovers_command_history_across_fragmented_restarts(journal, entity, obstacle):
    store, bindings = journal
    shadow = _scheduled_profile() | {"shadow_joint": {"rolling": True, "stability": STABILITY}}
    now = _show_shadow(store, bindings, shadow)
    left = NOW - 40 * MIN + timedelta(milliseconds=176)
    duration = 431.86
    right = left + timedelta(seconds=duration)
    rf.tick(store, bindings.values(), NOW - HOUR, lambda: NOW - HOUR)
    history = _fragmented_restart_history(store, bindings[entity], left, right, now, 100, "%", 0, obstacle)
    rf.tick(store, bindings.values(), NOW, lambda: NOW, history=history)

    evidence = RecorderEvidence()
    selected = rf._selected(store.room_forecast_profile(), bindings.values())
    raw_spans = rf._spans(store, selected.values(), NOW - 12 * HOUR, now, history=history, evidence=evidence)
    assert len([span for span in evidence.blocked[entity] if span.quality == "missing"]) == 6
    assert rf._demand(raw_spans, entity, left + 2 * MIN) is None
    no_shadow = _scheduled_profile()
    del no_shadow["zones"][ZONE]["shadow"]
    _activate(store, bindings, no_shadow)
    observed = rf.report(store, now, history=history)

    _activate(store, bindings, shadow)
    database = _database_contents(store)
    report = rf.report(store, now, history=history)
    zone = report["current"][ZONE]
    if obstacle is None:
        assert report["shadow_gaps"] == dict(count=1, uncertain=1, max_seconds=duration)
        assert "shadow_diagnostics" not in report
        assert zone["shadow_plan"] is not None
        assert report["shadow_rolling"] is not None
        assert report["shadow_stable"] is not None
    else:
        assert "shadow_gaps" not in report
        assert zone["shadow_plan"] is None
        assert report["shadow_rolling"] is None
        assert report["shadow_stable"] is None
    raw = {key: value for key, value in zone.items() if key not in {"shadow", "shadow_plan"}}
    assert raw == observed["current"][ZONE]
    assert report["rows"] == observed["rows"]
    assert _database_contents(store) == database


@pytest.mark.parametrize("entity,value,unit,other,obstacle", [
    pytest.param(WIN, "off", None, "on", None, id="closed-window"),
    pytest.param(WIN, "on", None, "off", None, id="open-window"),
    pytest.param(ROOM, 20, "°C", 21, None, id="room-temperature"),
    pytest.param(WIN, "off", None, "on", "changed-live", id="window-changed-live"),
    pytest.param(WIN, "off", None, "on", "changed-recovery", id="window-changed-recovery"),
    pytest.param(WIN, "off", None, "on", "covered-live", id="window-covered-live"),
    pytest.param(ROOM, 20, "°C", 21, "changed-live", id="temperature-changed-live"),
    pytest.param(ROOM, 20, "°C", 21, "changed-recovery", id="temperature-changed-recovery"),
    pytest.param(ROOM, 20, "°C", 21, "covered-live", id="temperature-covered-live"),
    pytest.param(ROOM, 20, "°C", 21, "held-temperature", id="overage-temperature"),
    pytest.param(CONFIG["supply"], 36, "°C", 37, "pipe-temperature", id="pipe-temperature"),
])
def test_shadow_recovers_air_and_window_history_across_fragmented_restarts(journal, entity, value, unit, other, obstacle):
    store, bindings = journal
    profile = _scheduled_profile() | {"shadow_joint": {"rolling": True, "stability": STABILITY}}
    now = _show_shadow(store, bindings, profile)
    left = NOW - 40 * MIN + timedelta(milliseconds=176)
    duration = 431.86
    right = left + timedelta(seconds=duration)
    history = _fragmented_restart_history(store, bindings[entity], left, right, now, value, unit, other, obstacle)
    evidence = RecorderEvidence()
    start = NOW - 12 * HOUR
    selected = rf._selected(store.room_forecast_profile(), bindings.values())
    observed = rf._spans(store, selected.values(), start, now, history=history, evidence=evidence)
    assert len([span for span in evidence.blocked[entity] if span.quality == "missing"]) == 6
    assert not any(span.start <= left + 2 * MIN < span.end for span in observed[entity])
    if obstacle == "held-temperature":
        assert any(span.end == left and span.quality == RECORDER_HELD for span in observed[entity])

    database = _database_contents(store)
    reconstructed, summary = rf.reconstruct(rf.validate_profile(profile), observed, evidence, start, now)
    report = rf.report(store, now, history=history)
    if obstacle is None:
        assert summary == dict(count=1, uncertain=1, max_seconds=duration)
        assert report["shadow_gaps"] == summary
        estimated, = [span for span in reconstructed[entity] if span.origin == "estimated"]
        assert (estimated.start, estimated.end) == (left, right)
        assert estimated.quality == "shadow_uncertain"
        if entity == WIN:
            assert rf._window_at(reconstructed, entity, left + 2 * MIN) == (value == "on")
        else:
            assert (estimated.value, estimated.end_value, estimated.unit) == (value, value, "°C")
        if value != "on":
            assert report["current"][ZONE]["shadow_plan"] is not None
            assert report["shadow_rolling"] is not None
            assert report["shadow_stable"] is not None
    else:
        assert reconstructed == observed and summary["count"] == 0
        assert "shadow_gaps" not in report
    assert _database_contents(store) == database


@pytest.mark.parametrize("entity", [PUMP, VALVE, WIN, ROOM])
def test_current_unavailable_state_still_blocks_shadow(journal, entity):
    store, bindings = journal
    now = _show_shadow(store, bindings)
    assert rf.report(store, now)["current"][ZONE]["shadow_plan"] is not None
    event(store, bindings[entity], NOW + MIN, "unavailable")
    # A recovery received after this report cannot become a historical bound.
    recovery = {WIN: "off", PUMP: 0, VALVE: 100, ROOM: 20}[entity]
    event(store, bindings[entity], NOW + 1.5 * MIN, recovery, received=NOW + 3 * MIN)
    report = rf.report(store, now)
    assert "shadow_gaps" not in report
    assert report["current"][ZONE]["shadow"] is None
    assert report["current"][ZONE]["shadow_plan"] is None
    assert bindings[entity]["signal_id"] != entity
    assert dict(
        entity_id=entity, reason="reconstruction_blocked", start=rf.utc_text(NOW + MIN),
        end=rf.utc_text(now), detail="gap_open;before;no_after",
    ) in report["shadow_diagnostics"]


@pytest.mark.parametrize("seconds", [300, 1801], ids=["reconstructed", "blocked"])
def test_shadow_uses_recorder_update_times_and_row_units_for_pinned_signal(journal, monkeypatch, seconds):
    store, bindings = journal
    now = _show_shadow(store, bindings, _scheduled_profile() | {
        "shadow_joint": {"rolling": True, "stability": STABILITY},
    })
    signal = bindings[ROOM]["signal_id"]
    assert signal != ROOM
    rf.tick(store, bindings.values(), NOW - HOUR, lambda: NOW - HOUR)

    left = NOW - 45 * MIN + timedelta(microseconds=451)
    recovery = left + timedelta(seconds=seconds)
    zone = timezone(HOUR)
    rows = [
        State(ROOM, "68", {"unit_of_measurement": "°F"}, last_updated=(left - MIN).astimezone(zone)),
        State(ROOM, "unavailable", last_updated=left.astimezone(zone)),
        State(ROOM, "unavailable", {"unit_of_measurement": "°C"},
              last_changed=left.astimezone(zone), last_updated=(left + MIN).astimezone(zone)),
        State(ROOM, "293.15", {"unit_of_measurement": "K"}, last_updated=recovery.astimezone(zone)),
        State(ROOM, "distinctive private state", last_updated=now),
    ]
    monkeypatch.setattr(ha_history, "get_significant_states", lambda *a, **k: {ROOM: rows})
    monkeypatch.setattr(recorder_history, "_read_predecessors", lambda *a: {})
    target = recorder_history._Target(signal, ROOM, "test-registry-id", NOW - 48 * HOUR, True)
    history = {}
    recorder_history._read_events(None, [target], now - 24 * HOUR, now, history)
    assert history == {signal: {"means": {}, "events": [
        (left - MIN, "68", "°F"), (left, "unavailable", None),
        (left + MIN, "unavailable", "°C"), (recovery, "293.15", "K"),
    ]}}

    rf.tick(store, bindings.values(), NOW, lambda: NOW, history=history)
    before = _database_contents(store)
    report = rf.report(store, now, history=history)
    assert _database_contents(store) == before
    outcome, = [row for row in report["rows"] if row["horizon"] == 1 and row["settled"]]
    assert outcome["actual"] is None
    if seconds == 300:
        assert report["shadow_gaps"] == dict(count=1, uncertain=0, max_seconds=300)
        assert "shadow_diagnostics" not in report
        assert report["current"][ZONE]["shadow_plan"] is not None
        assert report["shadow_rolling"] is not None
        assert report["shadow_stable"] is not None
    else:
        assert dict(
            entity_id=ROOM, reason="reconstruction_blocked", start=rf.utc_text(left),
            end=rf.utc_text(recovery), detail="gap_too_long;before;after",
        ) in report["shadow_diagnostics"]
        assert all(signal != row["entity_id"] for row in report["shadow_diagnostics"])
        assert "293.15" not in str(report["shadow_diagnostics"])
        assert "distinctive private state" not in str(report["shadow_diagnostics"])
        assert report["current"][ZONE]["shadow_plan"] is None
        assert report["shadow_rolling"] is None
        assert report["shadow_stable"] is None


def _span(left, right, value, unit, quality="confirmed"):
    return _Span(NOW + left * MIN, NOW + right * MIN, value, unit, quality, "observed")


def _recover(entity, spans, *blocked, binding_bounds=None, fragmented_outages=()):
    from custom_components.thermotwin.room_gaps import reconstruct

    start, end = NOW - HOUR, NOW + HOUR
    evidence = RecorderEvidence(
        blocked={entity: list(blocked)}, gap_bounds={entity: binding_bounds or [(start, end)]},
        shadow_fragmented_outages={entity: fragmented_outages},
    )
    return reconstruct(rf.validate_profile(_scheduled_profile()), spans, evidence, start, end)


@pytest.mark.parametrize("obstacle", [
    None, "binding-boundary", "ambiguous-order", "overlapping-fragments", "observed-overlap", "no-proof",
])
def test_shadow_reconstructs_only_uncontested_fragmented_command_evidence(obstacle):
    before, after = _span(-60, -8, 100, "%"), _span(-1, 60, 100, "%")
    spans = {PUMP: [before, after]}
    blocked = [_span(-8, -7, None, "%", "unavailable"), _span(-6, -5, None, None, "missing"),
               _span(-3, -2, None, None, "missing")]
    bounds = None
    if obstacle == "binding-boundary":
        bounds = [(NOW - HOUR, NOW - 4 * MIN), (NOW - 4 * MIN, NOW + HOUR)]
    elif obstacle == "ambiguous-order":
        blocked.append(_span(-4, -3, None, None, "ambiguous_order"))
    elif obstacle == "overlapping-fragments":
        blocked.append(_span(-4, -2.5, None, None, "missing"))
    elif obstacle == "observed-overlap":
        spans[PUMP].insert(1, _span(-4, -3, 100, "%"))
    proof = [] if obstacle == "no-proof" else [(before.end, after.start)]

    result, summary = _recover(PUMP, spans, *blocked, binding_bounds=bounds, fragmented_outages=proof)
    if obstacle is None:
        assert summary == dict(count=1, uncertain=1, max_seconds=420)
        assert result[PUMP] == [before, _Span(
            before.end, after.start, 1, None, "shadow_uncertain", "estimated",
        ), after]
    else:
        assert summary["count"] == 0
        assert result == spans


@pytest.mark.parametrize("entity", [PUMP, VALVE])
def test_differing_shadow_command_endpoints_transition_at_the_midpoint(entity):
    left = _span(-60, -8, 20, "%")
    right = _span(-3, 60, 80, "%")
    raw = {entity: [left, right]}
    shadow, summary = _recover(entity, raw, _span(-8, -3, None, "%", "unavailable"))
    middle = NOW - 5.5 * MIN
    fragments = [(s.start, s.end) for s in shadow[entity] if left.end <= s.start < right.start]
    assert fragments == [(left.end, middle), (middle, right.start)]
    assert rf._demand(shadow, entity, NOW - 7 * MIN) == 0.2
    assert rf._demand(shadow, entity, NOW - 4 * MIN) == 0.8
    assert summary == dict(count=1, uncertain=1, max_seconds=300)
    assert raw == {entity: [left, right]}


@pytest.mark.parametrize("before,after", [(0, 1), (1, 0)])
def test_differing_shadow_contact_endpoints_keep_the_whole_gap_open(before, after):
    raw = {WIN: [_span(-60, -8, before, None), _span(-3, 60, after, None)]}
    shadow, summary = _recover(WIN, raw, _span(-8, -3, None, None, "unknown"))
    assert rf._window_at(shadow, WIN, NOW - 7 * MIN) == 1
    assert rf._window_at(shadow, WIN, NOW - 4 * MIN) == 1
    assert summary == dict(count=1, uncertain=1, max_seconds=300)


def test_shadow_temperature_interpolates_in_time_across_the_hour_boundary():
    left = _span(-60, -2, 20, "°C")
    right = _span(2, 60, 24, "°C")
    raw = {ROOM: [left, right]}
    shadow, summary = _recover(ROOM, raw, _span(-2, 2, None, "°C", "unavailable"))
    assert summary["count"] == 1
    assert rf._temperature(shadow, ROOM, NOW - HOUR) == pytest.approx((58 * 20 + 2 * 21) / 60)
    assert rf._temperature(shadow, ROOM, NOW) == pytest.approx((2 * 23 + 58 * 24) / 60)
    assert raw == {ROOM: [left, right]}


@pytest.mark.parametrize("entity", [CONFIG["supply"], CONFIG["circuits"]["loop"]["return_sensor"]])
@pytest.mark.parametrize("flow", ["stable", "idle", "changed", "missing", "late"])
def test_shadow_pipe_temperature_requires_proven_stable_flow(entity, flow):
    pump = {
        "stable": [_span(-60, 60, 100, "%")],
        "idle": [_span(-60, 60, 0, "%")],
        "changed": [_span(-60, -6, 100, "%"), _span(-6, 60, 50, "%")],
        "missing": [_span(-60, -6, 100, "%"), _span(-5, 60, 100, "%")],
        "late": [_span(-17, 60, 100, "%")],
    }[flow]
    raw = {
        PUMP: pump, VALVE: [_span(-60, 60, 100, "%")],
        entity: [_span(-60, -8, 30, "°C"), _span(-4, 60, 34, "°C")],
    }
    shadow, summary = _recover(entity, raw, _span(-8, -4, None, "°C", "unavailable"))
    if flow == "stable":
        assert summary["count"] == 1
        assert rf._temperature(shadow, entity, NOW - HOUR) == pytest.approx((52 * 30 + 4 * 32 + 4 * 34) / 60)
    else:
        assert shadow == raw
        assert summary["count"] == 0


@pytest.mark.parametrize("reason", ["stale", "missing", "indeterminate", "unverified_availability", "ambiguous_order"])
def test_shadow_rejects_gaps_without_an_explicit_unavailable_or_unknown_state(reason):
    spans = {PUMP: [_span(-60, -8, 100, "%"), _span(-3, 60, 100, "%")]}
    result, summary = _recover(PUMP, spans, _span(-8, -3, None, "%", reason))
    assert result == spans
    assert summary["count"] == 0


def test_shadow_rejects_gaps_that_cross_a_binding_boundary():
    spans = {PUMP: [_span(-60, -8, 100, "%"), _span(-3, 60, 100, "%")]}
    result, summary = _recover(
        PUMP, spans, _span(-8, -3, None, "%", "unavailable"),
        binding_bounds=[(NOW - HOUR, NOW - 5 * MIN), (NOW - 5 * MIN, NOW + HOUR)],
    )
    assert result == spans
    assert summary["count"] == 0
