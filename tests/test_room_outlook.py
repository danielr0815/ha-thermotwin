"""Live estimates stay separate from the immutable hourly predictions."""

from datetime import datetime

import pytest

from custom_components.thermotwin import room_forecast as rf, room_outlook
from custom_components.thermotwin.observe_quality import _Span, utc_text
from custom_components.thermotwin.room_shadow import instantaneous_response
from test_room_thermal import HOUR, MIN, NOW, ROOM, WIN, ZONE, event, issue, journal
from test_shadow import PUMP, VALVE, _activate, _profile


def test_rolling_pulse_has_short_knots_residual_heat_and_no_archive_effect(journal):
    store, bindings = journal
    _activate(store, bindings, _profile())
    old = issue(store, bindings)
    data = rf.report(store, NOW, include_timeline=True)
    view = data["current"][ZONE].pop("timeline")
    assert old == data == rf.report(store, NOW)
    assert view["phase"] == "heating" and view["method"] == "thermal"
    curve = {round((datetime.fromisoformat(t) - NOW) / MIN): v for t, v in view["forecast"]}
    assert sorted(curve) == [*range(0, 61, 5), *range(75, 181, 15), *range(210, 361, 30), *range(420, 1441, 60)]
    assert curve[0] == 20
    assert curve[30] == pytest.approx(20.05 + 2 * instantaneous_response(0, 1, .5), abs=.0001)
    assert curve[150] == pytest.approx(20.25 + 2 * instantaneous_response(0, 1, 2.5), abs=.0001)
    assert len(view["events"]) == 1 and view["events"][0]["kind"] == "heating"


def test_update_after_stop_opening_and_closure_tracks_observed_anchor(journal):
    store, bindings = journal
    _activate(store, bindings, _profile())
    for entity, state in ((PUMP, 0), (VALVE, 100), (WIN, "off"), (ROOM, 20)):
        event(store, bindings[entity], NOW, state)

    def view(t):
        return rf.report(store, NOW + t * MIN, include_timeline=True)["current"][ZONE]["timeline"]

    assert view(1)["phase"] == "cooling"
    event(store, bindings[WIN], NOW + MIN, "on")
    assert view(2)["phase"] == "ventilating"
    event(store, bindings[WIN], NOW + 10 * MIN, "off")
    event(store, bindings[ROOM], NOW + 10 * MIN, 18)
    after = view(11)
    assert after["phase"] == "recovery"
    assert after["forecast"][0] == [utc_text(NOW + 11 * MIN), 18]
    assert after["events"][-1]["end"] == utc_text(NOW + 10 * MIN)
    assert view(80)["forecast"] == []


def test_steady_state_and_missing_features_do_not_fabricate_heat():
    partial = _Span(NOW - HOUR, NOW, 50, "%", "recorded")
    assert room_outlook._events({WIN: [partial]}, [(WIN,)], NOW - HOUR, NOW, contact=True) == []
    profile = _profile()
    zone = profile["zones"][ZONE]
    for features, horizon in (({"intercept": 0.}, 24), (None, 3)):
        result = room_outlook.timeline(profile, zone, {}, NOW, 19, features, False, 0, {VALVE: 1}, None)
        assert result["phase"] == "idle"
        assert {v for _, v in result["forecast"]} == {19}
        assert result["forecast"][-1][0] == utc_text(NOW + horizon * HOUR)
        assert result["measured"] == [[utc_text(NOW), None]]

    zone["shadow"]["groups"] = {key: {"gain_k_per_h": 1e308} for key in ("loop", "shared")}
    overflow = room_outlook.timeline(profile, zone, {}, NOW, 19, {"intercept": 0.}, False, 1, {VALVE: 1}, None)
    assert overflow["forecast"] == []
