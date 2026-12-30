"""Independent thermal balances and point-in-time limits of passive SHADOW feedback."""

from dataclasses import replace

import pytest

from custom_components.thermotwin import room_forecast as rf, room_hydronics as rh
from custom_components.thermotwin.observe_quality import _Span
from custom_components.thermotwin.room_shadow import response_hours
from test_room_stability import SETTINGS
from test_room_thermal import CONFIG, HOUR, MIN, NOW, ROOM, WIN, ZONE, event, journal
from test_shadow import PUMP, VALVE, _activate
from test_shadow_schedule import _database_contents, _scheduled_profile

SUPPLY = CONFIG["supply"]
RETURN = CONFIG["circuits"]["loop"]["return_sensor"]
OTHER = "number.other_valve"


def _profile(*, enabled=True):
    raw = _scheduled_profile()
    raw["circuits"].pop("shared")
    raw["shadow_joint"] = dict(rolling=True, stability=SETTINGS.copy())
    if enabled is not None:
        raw["shadow_joint"]["return_feedback"] = enabled
    raw["zones"][ZONE]["shadow"]["baseline"]["6"]["recent_own"] = 1.
    return raw


def _span(left, right, value, unit="°C", quality="recorder_raw"):
    return _Span(NOW + MIN * left, NOW + MIN * right, value, unit, quality, "observed")


def _trace(*, minimum=20., rise=1., spread=16.):
    return {
        PUMP: [_span(-60, 0, 0, "%"), _span(0, 120, 100, "%")],
        VALVE: [_span(-60, 0, 0, None), _span(0, 120, 1, None)],
        ROOM: [_span(-60, 90, 19.5)],
        SUPPLY: [_span(2, 120, minimum + rise + spread)],
        RETURN: [_span(-30, 2, 30.), _span(2, 5, minimum + .5),
                 _span(5, 8, minimum), _span(8, 120, minimum + rise)],
    }


def _result(spans, minute=30, raw=None, bounds=None):
    config = rf.validate_profile(raw or _profile())
    return rh.feedback(config, spans, NOW + (minute // 60) * HOUR, NOW + minute * MIN, bounds)["loop"]


def test_option_requires_rolling_boolean_and_preserves_signal_contract():
    raw = _profile()
    before = rf.validate_profile(_profile(enabled=None))
    normalized = rf.validate_profile(raw)
    assert rf.validate_profile(normalized) == normalized
    assert rf.required_entities(before) == rf.required_entities(normalized)
    assert "return_feedback" not in before["shadow_joint"]
    for value in (1, "true", None, {}, 0):
        raw["shadow_joint"]["return_feedback"] = value
        with pytest.raises(ValueError):
            rf.validate_profile(raw)
    raw["shadow_joint"].update(rolling=False, return_feedback=True)
    del raw["shadow_joint"]["stability"]
    with pytest.raises(ValueError):
        rf.validate_profile(raw)


@pytest.mark.parametrize("spread", [2, 8, 12, 16, 40])
def test_energy_uses_exact_overlaps_and_only_the_increment_over_reference(spread):
    spans = _trace(minimum=17., spread=spread)
    assert _result(spans, 7).report["minimum_c"] is None
    assert _result(spans, 10).report["estimated_wh"] == 0
    data = _result(spans, 30)
    r = data.report
    assert (r["status"], r["minimum_c"], r["start_offset_k"], r["rise_k"]) == ("active", 17., -2.5, 1.)
    assert r["spread_k"] == spread and r["observed_minutes"] == pytest.approx(20)
    assert r["estimated_wh"] == pytest.approx(1.163 * 90 * spread / 3)
    assert r["adjustment_wh"] == pytest.approx(1.163 * 90 * (spread - 12) / 3)
    assert data.elapsed[0] == pytest.approx((1 / 6, .5, (spread - 12) / 12))
    assert not data.completed
    # Shorter exposure at the higher of two known temperatures.
    spans[RETURN][-1:] = [_span(8, 25, 18.), _span(25, 40, 19.)]
    if spread > 2:
        assert _result(spans).report["estimated_wh"] == pytest.approx(
            1.163 * 90 * (15 * spread + 5 * (spread - 1)) / 60)


def test_return_minimum_recovery_must_precede_credit_and_cannot_use_the_future():
    traces = _trace(rise=.99)
    traces[RETURN][-1:] = [_span(8, 14, 20.99), _span(14, 30, 21.)]
    assert _result(traces, 14).report["observed_minutes"] == 0
    assert _result(traces, 15).report["observed_minutes"] == pytest.approx(1)
    for bad in ([_span(2, 5, 20.49), _span(5, 10, 20.), _span(10, 90, 21.)],
                [_span(2, 5, 22.), _span(6, 8, 20.), _span(8, 90, 21.)],
                [_span(2, 15, 23.), _span(15, 17, 20.), _span(17, 90, 21.)],
                [_span(2, 5, 23.), _span(5, 46, 20.), _span(46, 90, 21.)]):
        assert _result(traces | {RETURN: bad}, 55).report["estimated_wh"] == 0


def test_identical_repeats_preserve_the_low_and_a_deeper_low_needs_new_confirmation():
    spans = _trace()
    spans[RETURN] = [_span(0, 10, 27.), _span(10, 20, 22.), _span(20, 40, 24.)]
    reference = _result(spans, 25).report
    spans[RETURN][1:2] = [_span(10, 17, 22.), _span(17, 20, 22.)]
    assert _result(spans, 25).report == reference
    assert reference["observed_minutes"] == pytest.approx(5)
    spans[RETURN] = [_span(0, 3, 27.), _span(3, 5, 24.), _span(5, 12, 25.),
                     _span(12, 14, 21.), _span(14, 25, 24.5)]
    assert _result(spans, 13).report["observed_minutes"] == pytest.approx(2)
    row = _result(spans, 25).report
    assert (row["minimum_c"], row["rise_k"]) == (21., 3.5)
    assert row["observed_minutes"] == pytest.approx(13)
    # A connection boundary can replay an older sample with a later event timestamp.
    for old in (2, 5):
        spans = _trace()
        spans[RETURN][-1] = replace(spans[RETURN][-1], measurement_at=NOW + old * MIN)
        assert _result(spans).report["observed_minutes"] == 0
    spans = _trace()
    spans[RETURN][-1:] = [_span(8, 15, 21.), replace(_span(15, 30, 22.), measurement_at=NOW + 7 * MIN)]
    row = _result(spans).report
    assert row["observed_minutes"] == pytest.approx(5) and row["status"] == "missing_temperature"


def test_bad_temperature_or_binding_cannot_manufacture_flow():
    for entity in (RETURN, SUPPLY):
        for fault in (dict(quality="recorder_held"), dict(quality="recorder_mean"), dict(unit="°F"),
                      dict(origin="estimated"), dict(value=float("nan")), dict(end_value=25.)):
            spans = _trace()
            spans[entity][-1] = replace(spans[entity][-1], **fault)
            assert not _result(spans).elapsed
    for spread in (1.99, 40.01, -8):
        assert not _result(_trace(minimum=15., spread=spread)).elapsed
    assert not _result(_trace(minimum=9., spread=14)).elapsed
    assert not _result(_trace(minimum=30., spread=30)).elapsed
    bounds = {e: [(NOW - HOUR, NOW + HOUR)] for e in _trace()}
    bounds[RETURN] = [(NOW - HOUR, NOW + 13 * MIN), (NOW + 13 * MIN, NOW + HOUR)]
    r = _result(_trace(), bounds=bounds).report
    assert r["status"] == "uncertain" and r["observed_minutes"] == pytest.approx(3)
    spans = _trace()
    spans[SUPPLY] = [_span(2, 18, 37.), _span(21, 28, 37.)]
    r = _result(spans).report
    assert r["status"] == "missing_temperature" and r["observed_minutes"] == pytest.approx(15)
    assert r["spread_k"] is None


def test_modulation_parallelism_and_ambiguous_starts_do_not_extend_an_impulse():
    spans = _trace()
    for e in (PUMP, VALVE):
        assert not _result(spans | {e: spans[e][1:]}).elapsed
        assert not _result(spans | {e: [*spans[e][:1], _span(0, 60, 99., "%")]}).elapsed
        split = [_span(-30, 0, 0., "%"), _span(0, 16, 100., "%"), _span(17, 45, 100., "%")]
        r = _result(spans | {e: split}).report
        assert r["status"] == "uncertain" and r["observed_minutes"] == pytest.approx(6)
    raw = _profile()
    raw["circuits"]["other"] = dict(valve=OTHER, length_m=40)
    spans[OTHER] = [_span(-60, 20, 0, "%"), _span(20, 25, 100, "%"), _span(25, 60, 0, "%")]
    assert _result(spans, 22, raw).report["status"] == "parallel"
    assert _result(spans, 30, raw).report["observed_minutes"] == pytest.approx(10)
    raw["circuits"]["other"]["valve"] = VALVE
    assert _result(spans, 30, raw).report["status"] == "unsupported"
    raw["circuits"]["other"].update(valve=OTHER, return_sensor=RETURN)
    assert not _result(spans, 30, raw).elapsed
    raw = _profile()
    raw["circuits"]["loop"]["flow_lph"] = None
    assert _result(spans, 30, raw).report["status"] == "unsupported"


@pytest.mark.parametrize("setting", ["opening_minutes", "closing_minutes"])
def test_stroke_and_switch_off_bound_credit_even_at_hour_change(setting):
    raw = _profile()
    raw["shadow_joint"]["stability"][setting] = 15
    trace = _trace()
    trace[VALVE] = [_span(-45, 0, 0, "%"), _span(0, 65, 100, "%"), _span(65, 120, 0, "%")]
    observed = _result(trace, 80, raw)
    assert observed.report["observed_minutes"] == pytest.approx(50)
    assert observed.report["status"] == "inactive" and observed.report["spread_k"] is None
    assert observed.completed[NOW] == pytest.approx(.75 * 90 * 1.163 * 4)
    assert observed.elapsed[0] == pytest.approx((0, 5 / 60, 4 / 12))
    heat = {"loop": (300., True, 1.)}
    rh.replace_reference(heat, {"loop": observed}, NOW)
    assert heat["loop"] == (300., True, 1.)


def _events(store, bindings, spread):
    for entity, minute, value in ((CONFIG["outdoor"], 0, 5), (VALVE, -3, 0), (VALVE, 0, 100), (PUMP, 0, 100),
                                  (ROOM, 0, 20), (WIN, 0, "off"), (SUPPLY, 1, 21 + spread),
                                  (RETURN, 2, 24), (RETURN, 5, 20), (RETURN, 8, 21)):
        event(store, bindings[entity], NOW + minute * MIN, value)


@pytest.mark.parametrize("old", [SUPPLY, RETURN])
def test_reconnected_snapshot_from_before_the_start_is_not_new_water(journal, old):
    store, bindings = journal
    _activate(store, bindings, _profile())
    for e, minute, value in ((PUMP, -10, 0), (PUMP, 0, 100), (ROOM, 0, 20),
                             (RETURN, 4, 23), (RETURN, 7, 24)):
        event(store, bindings[e], NOW + minute * MIN, value)
    for e, value in ((SUPPLY, 40), (RETURN, 29)):
        store.append_event({
            **{k: bindings[e][k] for k in ("entity_id", "signal_id", "source", "origin")},
            "event_at": (NOW + MIN).isoformat(), "received_at": (NOW + MIN).isoformat(),
            "measurement_at": (NOW - 10 * MIN if e == old else NOW + MIN).isoformat(),
            "boundary": True, "state": value, "unit": "°C", "source_kind": "ha_live",
        })
    result = rf.report(store, NOW + 18 * MIN, history={})
    row = result["shadow_rolling"]["zones"][ZONE]["return_feedback"]["loop"]
    assert row["status"] != "active" and row["observed_minutes"] == row["adjustment_wh"] == 0.


def test_report_replaces_the_proxy_once_in_both_plans_without_touching_observe(journal):
    store, bindings = journal
    _events(store, bindings, 18)
    results = []
    for enabled in (None, False, True):
        raw = _profile(enabled=enabled)
        _activate(store, bindings, raw)
        before = _database_contents(store)
        results.append(rf.report(store, NOW + 30 * MIN))
        assert _database_contents(store) == before
    for key in ("current", "rows", "shadow_joint"):
        assert results[0][key] == results[1][key] == results[2][key]
    for name in ("shadow_rolling", "shadow_stable"):
        rows = [r[name]["zones"][ZONE] for r in results]
        assert rows[0] == rows[1] and "return_feedback" not in rows[0]
        feedback = rows[2]["return_feedback"]["loop"]
        assert feedback["status"] == "active" and feedback["start_offset_k"] == 0.
        assert feedback["estimated_wh"] == pytest.approx(1.163 * 90 * 18 / 3)
        for h in (1, 3, 6, 12, 24, 48):
            change = 2 * (18 / 12 - 1) * response_hours(10 / 60, .5, h)
            for field in ("elapsed_delta_k", "baseline_c"):
                assert rows[2][field][h-1] - rows[0][field][h-1] == pytest.approx(change)
    # Optional sensor data cannot bypass the actual indoor freshness gate.
    assert rf.report(store, NOW + HOUR + MIN)["shadow_rolling"] is None


def test_hour_change_moves_only_verified_energy_to_the_existing_slab_features(journal):
    store, bindings = journal
    _events(store, bindings, 18)
    for e, value in ((ROOM, 20), (PUMP, 0), (VALVE, 0), (WIN, "off")):
        event(store, bindings[e], NOW + HOUR, value)
    result = []
    for enabled in (None, True):
        _activate(store, bindings, _profile(enabled=enabled))
        result.append(rf.report(store, NOW + HOUR + MIN))
    assert result[0]["current"] == result[1]["current"]
    for name in ("shadow_rolling", "shadow_stable"):
        old, new = (r[name]["zones"][ZONE] for r in result)
        assert old["elapsed_delta_k"] == new["elapsed_delta_k"] == [0] * 48
        assert new["slab_wh_m2"] > old["slab_wh_m2"]
        # The return is fresh until minute 68, the supply until minute 61.
        gain = 1.163 * 90 * (18 - 12) * 50 / 60
        assert new["return_feedback"]["loop"]["adjustment_wh"] == pytest.approx(gain)
        assert new["baseline_c"][5] - old["baseline_c"][5] == pytest.approx(.6 * .9 * gain / (18 * 50))


def test_smaller_measured_spread_can_extend_both_passive_plans(journal):
    store, bindings = journal
    _events(store, bindings, 6)
    reports = []
    now = NOW + 50 * MIN
    for enabled in (False, True):
        _activate(store, bindings, _profile(enabled=enabled))
        reports.append(rf.report(store, now))
    for name in ("shadow_rolling", "shadow_stable"):
        old, new = (r[name] for r in reports)
        assert new["zones"][ZONE]["return_feedback"]["loop"]["adjustment_wh"] < 0
        assert (old["pump_minutes"], new["pump_minutes"]) == (120, 135)
        assert new["intervals"] != old["intervals"]
        assert new["next_start"] == (NOW + HOUR).isoformat().replace("+00:00", "Z")
