"""Indoor fallback is bounded, causal and separate from measurement evidence."""

from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json

import pytest

from custom_components.thermotwin import room_forecast as rf
from custom_components.thermotwin.observe_quality import _Span
from custom_components.thermotwin.recorder_merge import RECORDER_HELD, RECORDER_RAW
from custom_components.thermotwin.room_indoor import fuse

NOW = datetime(2026, 1, 21, 12, tzinfo=timezone.utc)
MIN = timedelta(minutes=1)
P, B, W = "sensor.primary", "sensor.backup", "binary_sensor.window"
ZONE = dict(indoor=P, indoor_backup=B, windows=[W])
CONFIG = dict(schema_version=2, zones={"room": ZONE})


def _span(left, right, value, unit="°C", quality=RECORDER_RAW):
    return _Span(NOW + left * MIN, NOW + right * MIN, value, unit, quality, "observed")


def _history(deltas):
    starts = list(range(-20 * (len(deltas) + 1), -20, 20))
    return {
        P: [_span(a, a + 20, 20 + d) for a, d in zip(starts, deltas, strict=True)],
        B: [_span(a, a + 20, 20) for a in [*starts, -20]],
        W: [_span(starts[0], 0, 0, None)],
    }


def test_indoor_exact_gaps_recovery_and_immutable_single_zone():
    config = dict(CONFIG, zones={"room": ZONE, "other": {"indoor": "sensor.single"}})
    spans = {
        P: [_span(-45, -35, 20), _span(-35, -10, 20, quality=RECORDER_HELD), _span(-10, 0, 22)],
        B: [_span(-65, -30, 18), _span(-25, 0, 19)],
        "sensor.single": [_span(-10, 0, 17)],
    }
    before = deepcopy((config, spans))
    model, status = fuse(config, spans, NOW)
    assert (config, spans) == before and model is not spans
    assert model["sensor.single"] is spans["sensor.single"] and model[B] is spans[B]
    assert set(status) == {"room"}
    assert status["room"] == dict(source="primary", entity_id=P, offset_k=None, pairs=0,
                                  disagreement_k=3., uncertain=True, calibrated=False, used_backup=True)
    assert [(s.start, s.end, s.value) for s in model[P]] == [
        (NOW + a * MIN, NOW + b * MIN, value)
        for a, b, value in [(-65, -45, 18), (-45, -35, 20), (-35, -30, 18), (-25, -10, 19), (-10, 0, 22)]
    ]
    assert rf._temperature_reading(model, P, NOW) is spans[P][-1]
    assert rf._temperature_reading(model, P, NOW - 45 * MIN).value == 18
    assert rf._temperature_reading(model, P, NOW - 25 * MIN) is None
    assert model[P][2].measurement_at == NOW - 65 * MIN
    assert all(s.origin == "estimated" and s.quality == "indoor_backup_raw" for s in (model[P][0], *model[P][2:4]))
    assert fuse({"zones": {"only": {"indoor": P}}}, spans, NOW) == (spans, {})


def test_indoor_offset_robust_causal_and_historical_only():
    spans = _history([0.5, 0.5, 1.8, 0.5, 0.5])
    spans[B].insert(0, _span(-140, -120, 17))
    model, status = fuse(CONFIG, spans, NOW)
    assert status["room"] == dict(source="backup", entity_id=B, offset_k=0.5, pairs=5,
                                  disagreement_k=None, uncertain=True, calibrated=True, used_backup=True)
    early = rf._temperature_reading(model, P, NOW - 120 * MIN)
    assert early.value == 17 and early.quality == "indoor_backup_raw"
    assert fuse(CONFIG, spans, NOW - 120 * MIN)[0][P] == [early]
    latest = rf._temperature_reading(model, P, NOW)
    assert latest.value == 20.5 and latest.quality == "indoor_backup" and latest.origin == "estimated"
    assert rf._temperature(model, P, NOW - 60 * MIN) == pytest.approx(20.5)
    assert rf._temperature(spans, P, NOW - 60 * MIN) is None
    spans[P].extend([_span(0, 2, 99), _span(2, 20, 12)])
    assert fuse(CONFIG, spans, NOW) == (model, status)


def test_indoor_calibrated_disagreement_keeps_returning_primary():
    spans = _history([-0.5] * 4)
    spans[P].append(_span(-1, 0, 21))
    model, status = fuse(CONFIG, spans, NOW)
    assert rf._temperature_reading(model, P, NOW - MIN).value == 19.5
    assert rf._temperature_reading(model, P, NOW).value == 21
    assert status["room"] == dict(source="primary", entity_id=P, offset_k=-0.5, pairs=4,
                                  disagreement_k=1.5, uncertain=True, calibrated=True, used_backup=True)


@pytest.mark.parametrize("reason", ["open", "unknown", "no_windows", "replay", "rapid", "scatter", "extreme"])
def test_indoor_no_offset_without_quiet_independent_pairs(reason):
    config = deepcopy(CONFIG)
    spans = _history([0.5] * 4)
    if reason == "open":
        config["zones"]["room"]["windows"].append("binary_sensor.other")
        spans["binary_sensor.other"] = [_span(-100, 0, 1, None)]
    elif reason == "unknown":
        spans[W] = [_span(-100, -80, 0, None), _span(-80, 0, 0, None, "stale")]
    elif reason == "no_windows":
        config["zones"]["room"]["windows"] = []
    elif reason == "replay":
        for k in (P, B):
            spans[k] = [replace(s, measurement_at=NOW - 100 * MIN) for s in spans[k]]
    elif reason == "rapid":
        spans[P] = [_span(i, i + 2, 20 + i % 4) for i in range(-100, -20, 2)]
    elif reason == "scatter":
        spans = _history([-1., 1., -1., 1.])
    elif reason == "extreme":
        spans = _history([5.] * 4)
    model, status = fuse(config, spans, NOW)
    info = status["room"]
    assert info["uncertain"] and info["offset_k"] is None and not info["calibrated"]
    assert info["pairs"] == (4 if reason in {"scatter", "extreme"} else 1 if reason in {"unknown", "replay"} else 0)
    latest = rf._temperature_reading(model, P, NOW)
    assert latest.value == 20 and latest.quality == "indoor_backup_raw" and latest.origin == "estimated"


@pytest.mark.parametrize("change", [
    {"quality": RECORDER_HELD}, {"quality": "stale"}, {"value": None}, {"value": float("nan")},
    {"unit": "°F"}, {"measurement_at": NOW + MIN}, {"end_value": 21}, {"origin": "estimated"},
])
def test_indoor_missing_rejects_stale_synthetic_and_future(change):
    spans = {P: [_span(-10, 0, 20, quality=RECORDER_HELD)], B: [replace(_span(-10, 0, 21), **change)]}
    model, status = fuse(CONFIG, spans, NOW)
    assert model[P] == [] and rf._temperature_reading(model, P, NOW) is None
    assert status["room"] == dict(source="missing", entity_id=None, offset_k=None, pairs=0,
                                  disagreement_k=None, uncertain=True, calibrated=False, used_backup=False)
    json.dumps(status, allow_nan=False)


def test_indoor_history_is_bounded_and_never_uses_future_overlap():
    spans = _history([0.5] * 4)
    old = {key: [replace(s, start=s.start - 780 * MIN, end=s.end - 780 * MIN) for s in rows]
           for key, rows in spans.items()}
    old[B].append(_span(-780, 10, 21))
    old[P].append(_span(0, 10, 24))
    model, status = fuse(CONFIG, old, NOW)
    assert len(model[P]) == 1
    assert (model[P][0].start, model[P][0].end) == (NOW - 780 * MIN, NOW)
    assert status["room"]["pairs"] == 0 and status["room"]["uncertain"]
    assert rf._temperature_reading(model, P, NOW).value == 21


def test_indoor_startup_and_live_held_do_not_fake_measurements():
    spans = {
        P: [_span(-30, -20, 0, quality="held"), _span(-20, 0, 20, quality="held")],
        B: [_span(-30, 0, 20, quality="held")],
        W: [_span(-30, 0, 0, None, "confirmed")],
    }
    model, status = fuse(CONFIG, spans, NOW)
    assert rf._temperature_reading(model, P, NOW - 20 * MIN).origin == "estimated"
    assert rf._temperature_reading(model, P, NOW) is spans[P][-1]
    assert status["room"]["source"] == "primary" and not status["room"]["uncertain"]
    assert status["room"]["used_backup"] and status["room"]["disagreement_k"] == 0
    assert status["room"]["pairs"] == 0
    assert fuse(CONFIG, {B: [_span(-2, 0, 0, quality="held")]}, NOW)[1]["room"]["source"] == "backup"


@pytest.mark.parametrize("p,b,source", [(0, 21, "backup"), (21, 0, "primary"), (0, 5, "primary"),
                                         (0, None, "primary"), (-1, 21, "primary"), (36, 21, "primary")])
def test_indoor_zero_needs_simultaneous_contradiction(p, b, source):
    spans = {P: [_span(-10, 0, p)], B: [_span(-5, 0, b)]}
    model, status = fuse(CONFIG, spans, NOW)
    assert rf._temperature_reading(model, P, NOW - 5 * MIN).value == p
    assert rf._temperature_reading(model, P, NOW).value == (b if source == "backup" else p)
    assert status["room"]["source"] == source
    assert status["room"]["uncertain"] is (b is not None)
    assert status["room"]["disagreement_k"] == (abs(p - b) if b is not None else None)


@pytest.mark.parametrize("minutes", [10, 20])
def test_shadow_does_not_interpolate_over_backup(minutes):
    from custom_components.thermotwin.recorder_merge import RecorderEvidence

    config = dict(CONFIG, circuits={}, pump="switch.pump", contacts=[], outdoor=None,
                  fallback_outdoor=None, hall=None, supply=None, zones={"room": dict(ZONE, neighbor=None)})
    data = {P: [_span(-60, -40, 20), _span(-20, 0, 20)], B: [_span(-40, -40 + minutes, 23)]}
    model, _ = fuse(config, data, NOW)
    evidence = RecorderEvidence()
    evidence.blocked[P] = [_span(-40, -20, None, quality="unavailable")]
    evidence.gap_bounds[P] = [(NOW - 60 * MIN, NOW)]
    shadow, summary = rf.reconstruct(config, model, evidence, NOW - 60 * MIN, NOW)
    assert summary["count"] == 0 and shadow[P] == model[P]
    assert rf._temperature(shadow, P, NOW - 60 * MIN) == (21 if minutes == 20 else None)


def test_dynamic_estimate_only_at_passive_origin(monkeypatch):
    from custom_components.thermotwin import room_sensor_physics
    from custom_components.thermotwin.room_indoor import current_temperature

    samples = _history([0.5] * 4)
    model, sources = fuse(CONFIG, samples, NOW)
    reading = rf._temperature_reading(model, P, NOW)
    before = deepcopy((model, samples))

    def estimate(primary, backup, at, offset):
        assert at == NOW and offset == .5
        assert all(s.origin == "observed" for s in primary + backup)
        return dict(status="applied", correction_k=-.15)

    monkeypatch.setattr(room_sensor_physics, "estimate", estimate)
    source = sources["room"]
    assert current_temperature(ZONE, samples, NOW, reading, source) == pytest.approx(20.35)
    assert source["response"]["correction_k"] == -.15
    assert (model, samples) == before
    assert current_temperature(ZONE, samples, NOW, reading, None) == 20.5
    source["source"] = "primary"
    assert current_temperature(ZONE, samples, NOW, reading, source) == 20.5
