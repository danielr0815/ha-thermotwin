"""Verify conservative need detection and independent air heat loss estimates."""

from datetime import datetime, timedelta, timezone
from math import exp
import json

import pytest

from custom_components.thermotwin.room_ventilation import (
    predict_ventilation,
    validate_ventilation,
)

ANCHOR = datetime(2026, 12, 19, 17, tzinfo=timezone.utc)
PROFILE = {
    "source": "zone",
    "n_eff": 1,
    "n_eff_low": 0.6,
    "n_eff_high": 1.4,
    "duration_min": 12,
    "drop_k": 1.2,
    "recovery_k": 0.7,
    "opening": {"1": {"due": [0.4, 0.2, 0.6], "below": [0.1, 0, 0.2]},
                "3": {"expected": [0.5, 0.3, 0.7]}},
    "opening_source": {"3": {"expected": "pooled"}},
}


def predict(points, *, horizon=1, **overrides):
    args = {"anchor": ANCHOR, "horizon": horizon, "indoor": 20, "outdoor": 0,
            "volume": 30, "window_open": False}
    args.update(overrides)
    samples = [(ANCHOR + timedelta(minutes=minute), ppm) for minute, ppm in points]
    return predict_ventilation(validate_ventilation(PROFILE), samples=samples, **args)


def test_current_threshold_uses_heat_capacity_and_probability_independently():
    result = predict([(0, 1500)])
    assert result["status"] == "due"
    assert result["threshold_at"] == ANCHOR.isoformat()
    assert result["probability"] == 0.4
    assert result["drop_ppm"] == pytest.approx((1500 - 420) * (1 - exp(-1)))
    assert result["drop_k"] == 1.2 and result["duration_min"] == 12
    assert result["recovery_k"] == 0.7
    assert result["loss_wh"] == pytest.approx(0.336 * 30 * 20)
    assert result["expected_wh"] == pytest.approx(result["loss_wh"] * 0.4)
    assert result["low_wh"] == pytest.approx(result["loss_wh"] * 0.6 * 0.2)
    assert result["high_wh"] == pytest.approx(result["loss_wh"] * 1.4 * 0.6)
    json.dumps(result, allow_nan=False)


def test_supported_horizons_and_distinct_pooled_opening_source():
    points = [(-24, 1140), (-16, 1160), (-8, 1180), (0, 1200)]
    short = predict(points)
    assert (short["status"], short["probability"], short["loss_wh"]) == ("below", 0.1, None)
    long = predict(points, horizon=timedelta(hours=3))
    assert long["status"] == "expected"
    assert long["threshold_at"] == (ANCHOR + timedelta(hours=2)).isoformat()
    assert (long["probability"], long["source"], long["probability_source"]) == (0.5, "zone", "pooled")


def test_reversal_and_single_spike_do_not_project_crossing():
    assert predict([(-25, 1150), (-18, 1230), (-12, 1310), (-6, 1490), (0, 1260)])["status"] == "below"
    assert predict([(-21, 1000), (-14, 1000), (-7, 1000), (0, 1450)])["status"] == "below"
    assert predict([(-18, 1100), (0, 1400)])["status"] == "unknown"


def test_point_in_time_staleness_and_window_state():
    assert predict([(-11, 1550), (1, 1650)])["status"] == "unknown"
    assert predict([(-10, 1550)])["status"] == "due"
    opened = predict([(0, 1550)], window_open=True)
    assert opened["status"] == "open" and opened["ppm"] == 1550
    assert opened["threshold_at"] is None and opened["expected_wh"] is None
    assert predict([], window_open=True)["status"] == "open"
    assert predict([(0, 1550)], window_open=None)["status"] == "unknown"


def test_latest_measurement_time_drives_threshold_without_backdating():
    expected = predict([(-28, 1152), (-18, 1192), (-8, 1232)])
    assert expected["status"] == "expected" and expected["ppm"] == 1232
    assert expected["threshold_at"] == (ANCHOR + timedelta(minutes=59)).isoformat()

    already_projected = predict([(-22, 1260), (-15, 1365), (-8, 1470)])
    assert already_projected["status"] == "expected" and already_projected["ppm"] == 1470
    assert already_projected["threshold_at"] == ANCHOR.isoformat()


def test_growth_does_not_span_a_long_gap_in_raw_reports():
    assert predict([(-25, 1000), (-18, 1100), (-5, 1350), (0, 1450)])["status"] == "unknown"
    assert predict([(-29, 1000), (-18, 1120), (-9, 1210), (0, 1300)])["status"] == "expected"


def test_missing_or_warm_weather_keeps_need_available():
    cold_unknown = predict([(0, 1500)], outdoor=None)
    assert cold_unknown["status"] == "due" and cold_unknown["loss_wh"] is None
    assert cold_unknown["probability"] == 0.4
    assert predict([(0, 1500)], outdoor=22)["expected_wh"] == 0
    assert predict([(0, 1500)], volume=True)["expected_wh"] is None
    assert predict([(0, 1500)], volume=None)["expected_wh"] is None


@pytest.mark.parametrize("change", [
    {"n_eff": float("inf")}, {"duration_min": True}, {"n_eff_low": 1.3},
    {"opening": {"1": {"due": [0.4, 0.5, 0.6]}}},
    {"opening": {"2": {"due": [0.4, 0.2, 0.6]}}},
    {"opening_source": {"1": {"expected": "pooled"}}},
    {"source": "another"}, {"unrecognized": 5},
])
def test_bad_fitted_parameters_are_rejected(change):
    with pytest.raises(ValueError):
        validate_ventilation(PROFILE | change)


def test_empty_fitted_parameters_are_idempotent():
    config = validate_ventilation({})
    assert validate_ventilation(config) == config
    data = [(ANCHOR, 1700)]
    result = predict_ventilation(config, samples=data, anchor=ANCHOR,
                                 horizon=1, indoor=21, outdoor=-5, volume=28, window_open=False)
    assert result["status"] == "due" and result["source"] == "unknown"
    assert result["loss_wh"] is None and result["probability"] is None
