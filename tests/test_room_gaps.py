"""Bounded estimates for SHADOW and their separation from OBSERVE evidence."""

from datetime import timedelta

import pytest

from custom_components.thermotwin import room_forecast as rf
from custom_components.thermotwin.observe_quality import _Span
from custom_components.thermotwin.recorder_merge import RecorderEvidence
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


def _span(left, right, value, unit, quality="confirmed"):
    return _Span(NOW + left * MIN, NOW + right * MIN, value, unit, quality, "observed")


def _recover(entity, spans, *blocked, binding_bounds=None):
    from custom_components.thermotwin.room_gaps import reconstruct

    start, end = NOW - HOUR, NOW + HOUR
    evidence = RecorderEvidence(
        blocked={entity: list(blocked)}, gap_bounds={entity: binding_bounds or [(start, end)]},
    )
    return reconstruct(rf.validate_profile(_scheduled_profile()), spans, evidence, start, end)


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
