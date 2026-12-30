"""Cause, size and expiry of the optional SHADOW floor observation."""

from dataclasses import replace
from math import exp, log

import pytest

from custom_components.thermotwin import room_forecast as rf, room_slab as slab
from custom_components.thermotwin.room_shadow import stored_response
from custom_components.thermotwin.room_thermal import advance_storage, slab_balance
from test_room_hydronics import (
    HOUR, MIN, NOW, PUMP, RETURN, ROOM, SUPPLY, VALVE, WIN, ZONE,
    _activate, _database_contents, _events, _profile, _result, _span, _trace, event, journal,
)


def _candidate(capacity=300., offset=.25):
    raw = _profile()
    raw["shadow_joint"]["slab_feedback"] = {"loop": dict(capacity_wh_k=capacity, offset_k=offset)}
    return raw


def _inputs():
    return _trace() | {WIN: [_span(-60, 60, 0, None)]}


def _observe(spans, *, minutes=30, raw=None, bounds=None, watts=0.):
    raw = raw or _candidate()
    config = rf.validate_profile(raw)
    now = NOW + minutes * MIN
    hour = now.replace(minute=0)
    bounds = bounds or {k: [(NOW - 13 * HOUR, now)] for k in spans}
    fb = _result(spans, minutes, raw, bounds)
    history = {hour - i * HOUR: {"loop": (watts if hour - i * HOUR < NOW else 0., False, 0)}
               for i in range(1, 13)}
    return slab.estimate(config, config["zones"][ZONE], "loop", fb, history,
                         spans, spans, bounds, hour, now)


def test_opt_in_requires_return_feedback_and_explicit_group_calibration():
    candidate = rf.validate_profile(_candidate())
    assert rf.validate_profile(candidate) == candidate
    assert rf.required_entities(candidate) == rf.required_entities(rf.validate_profile(_profile()))
    for bad in [None, {}, True, {"unknown": dict(capacity_wh_k=200, offset_k=0)},
                {"loop": dict(capacity_wh_k=100)}, {"loop": dict(capacity_wh_k=0, offset_k=0)},
                {"loop": dict(capacity_wh_k=-10, offset_k=0)}, {"loop": dict(capacity_wh_k=True, offset_k=0)},
                {"loop": dict(capacity_wh_k=200, offset_k=float("inf"))}]:
        raw = _candidate()
        raw["shadow_joint"]["slab_feedback"] = bad
        with pytest.raises(ValueError):
            rf.validate_profile(raw)
    raw = _candidate()
    raw["shadow_joint"]["return_feedback"] = False
    with pytest.raises(ValueError):
        rf.validate_profile(raw)


def test_estimate_subtracts_the_existing_store_and_decays_only_its_difference():
    d = _observe(_inputs(), watts=10)
    prior = slab_balance([dict(own=.2)] * 12, "own")["slab_wh_m2"]
    assert d["offset_k"] == .5 and d["estimated_wh"] == 75
    assert d["prior_wh"] == pytest.approx(prior)
    assert d["residual_wh"] == pytest.approx((75 - prior) * 2 ** (-.5 / 4))
    assert _observe(_inputs(), watts=20)["residual_wh"] < 0
    assert _observe(_inputs(), raw=_candidate(offset=1))["estimated_wh"] == 0
    assert _observe(_inputs(), raw=_candidate(1e308)) == {"status": "unavailable"}
    # A previous observation outlives the valve request, not the history.
    off = _inputs() | {VALVE: [_span(-60, 0, 0, None), _span(0, 40, 1, None), _span(40, 800, 0, None)]}
    assert _observe(off, minutes=240)["residual_wh"] == pytest.approx(37.5)
    assert _observe(off, minutes=720) == {"status": "unavailable"}


def test_only_confirmed_minima_and_chronological_start_air_qualify():
    data = _inputs()
    assert _observe(data, minutes=15)["status"] == "unavailable"
    assert _observe(data, minutes=16)["status"] == "estimated"
    late = data[RETURN][:-1] + [_span(8, 16, 21.), replace(_span(16, 20, 19.8), measurement_at=NOW + 12 * MIN),
                                _span(20, 30, 20.2)]
    assert _observe(data | {RETURN: late})["status"] == "unavailable"
    late[-1] = _span(20, 30, 21.)
    assert _observe(data | {RETURN: late})["minimum_c"] == 19.8
    for air in ([], [_span(-5, 6, -127.), _span(6, 30, 20.)], [_span(1, 30, 20.)],
                [_span(-55, -5, 20.), replace(_span(-5, 30, 19.), measurement_at=NOW - 56 * MIN)]):
        assert _observe(data | {ROOM: air}) == {"status": "unavailable"}


def test_open_uncertain_or_replaced_window_blocks_a_false_warm_floor():
    data = _inputs()
    gap = replace(_span(-35, -34, 0, None, "shadow_reconstructed"), origin="estimated")
    closed = [_span(-60, -35, 0, None), gap, _span(-34, 40, 0, None)]
    assert _observe(data | {WIN: closed})["status"] == "estimated"
    for contact in ([], [closed[0], closed[2]], [closed[0], replace(gap, value=1), closed[2]],
                    [closed[0], replace(gap, quality="shadow_uncertain"), closed[2]],
                    [_span(-60, 5, 0, None), replace(gap, start=NOW + 5 * MIN, end=NOW + 6 * MIN),
                     _span(6, 30, 0, None)]):
        assert _observe(data | {WIN: contact}) == {"status": "unavailable"}
    bounds = {k: [(NOW - 13 * HOUR, NOW + HOUR)] for k in data}
    for key, minute in ((WIN, -10), (ROOM, 5), (RETURN, 22)):
        at = NOW + MIN * minute
        cut = bounds | {key: [(NOW - 13 * HOUR, at), (at, NOW + HOUR)]}
        assert _observe(data, bounds=cut) == {"status": "unavailable"}
    snapshot = replace(_span(-5, 30, 19.5), measurement_at=NOW - 20 * MIN)
    split = NOW - 10 * MIN
    bounds[ROOM] = [(NOW - HOUR, split), (split, NOW + HOUR)]
    assert _observe(data | {ROOM: [snapshot]}, bounds=bounds) == {"status": "unavailable"}


@pytest.mark.parametrize("spread", [8., 12., 18.])
def test_second_start_in_one_hour_replaces_exactly_the_remaining_first_pulse(spread):
    data = _inputs()
    data[VALVE] = [_span(-60, 0, 0, None), _span(0, 20, 1, None), _span(20, 25, 0, None),
                   _span(25, 60, 1, None)]
    data[RETURN] = data[RETURN][:-1] + [_span(8, 27, 21.), _span(27, 30, 20.5),
                                      _span(30, 33, 20.), _span(33, 60, 21.)]
    data[SUPPLY] = [_span(2, 27, 21 + spread), _span(27, 60, 33.)]
    rate = log(2) / 4
    first = 1.163 * 90 * (1 - exp(-rate * 10 / 60)) / rate
    remaining = first * (12 * exp(-rate * 15 / 60) + spread * exp(-rate * 5 / 60))
    result = _observe(data, minutes=45, raw=_candidate(2 * remaining, 0))
    assert result["age_minutes"] == 20
    assert result["prior_wh"] == pytest.approx(remaining)
    assert result["residual_wh"] == pytest.approx(0, abs=1e-9)


def test_two_serial_stores_and_room_response_respect_the_time_of_observation():
    initial = advance_storage(0, 0, 100, .25)
    assert advance_storage(*initial, 100, .75) == pytest.approx(advance_storage(0, 0, 100, 1))
    assert stored_response(1, 1) == 0
    for horizon in (1, 3, 6, 12, 24, 48):
        # Independent midpoint integration. No effect during the elapsed half-hour.
        times = [horizon - 1 + (i + .5) / 2000 - .5 for i in range(2000)]
        mean = sum(1.5 * (2 ** (-t / 12) - 2 ** (-t / 4)) for t in times if t > 0) / 2000
        assert stored_response(.5, horizon) == pytest.approx(mean, abs=1e-8)


def test_both_shadow_plans_use_one_signed_adjustment_without_writes_or_ordinary_forecast_changes(journal):
    store, bindings = journal
    _events(store, bindings, 12)
    reports = []
    for raw in (_profile(), _candidate()):
        _activate(store, bindings, raw)
        before = _database_contents(store)
        reports.append(rf.report(store, NOW + 30 * MIN))
        assert before == _database_contents(store)
    assert reports[0]["current"] == reports[1]["current"]
    assert reports[0]["shadow_joint"] == reports[1]["shadow_joint"]
    for name in ("shadow_rolling", "shadow_stable"):
        old, new = (r[name]["zones"][ZONE] for r in reports)
        assert "slab_feedback" not in old
        d = new["slab_feedback"]["loop"]
        assert d["estimated_wh"] == 0 and d["prior_wh"] > 0
        assert old["elapsed_delta_k"] == new["elapsed_delta_k"]
        for h in (1, 3, 6, 12, 24, 48):
            expected = 2 * d["residual_wh"] / (1.163 * 90 * 12) * stored_response(.5, h)
            assert new["baseline_c"][h - 1] - old["baseline_c"][h - 1] == pytest.approx(expected)
        assert reports[0][name]["intervals"] != reports[1][name]["intervals"]
    assert rf.report(store, NOW + HOUR + MIN)["shadow_rolling"] is None


@pytest.mark.parametrize("measured", [-10, -1])
def test_reconnected_command_cannot_date_a_solo_start_at_arrival(journal, measured):
    store, bindings = journal
    _activate(store, bindings, _candidate())
    for key, minute, value in ((VALVE, -3, 0), (PUMP, 0, 100), (ROOM, 0, 20), (WIN, 0, "off"),
                               (SUPPLY, 1, 37), (RETURN, 2, 20.5), (RETURN, 5, 20), (RETURN, 8, 21)):
        event(store, bindings[key], NOW + MIN * minute, value)
    store.append_event({
        **{k: bindings[VALVE][k] for k in ("entity_id", "signal_id", "source", "origin")},
        "event_at": NOW.isoformat(), "received_at": NOW.isoformat(), "boundary": True,
        "measurement_at": (NOW + MIN * measured).isoformat(), "state": 100, "unit": "%", "source_kind": "ha_live",
    })
    report = rf.report(store, NOW + 30 * MIN, history={})
    for name in ("shadow_rolling", "shadow_stable"):
        row = report[name]["zones"][ZONE]
        assert row["return_feedback"]["loop"]["observed_minutes"] == 0
        assert row["slab_feedback"]["loop"] == {"status": "unavailable"}
