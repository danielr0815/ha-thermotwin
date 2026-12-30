"""Synthetic request/temperature histories only. No HA or site data needed."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from math import log

import pytest

from custom_components.thermotwin.starter_model import fit, initial, predict

PROFILE = {
    "pump": "switch.pump", "outdoor": None,
    "zones": {"room": dict(indoor="sensor.room", windows=[], paths={"own": {"own": True}})},
    "circuits": {"own": {"valve": "switch.valve"}, "other": {"valve": "switch.other"}},
}
START = datetime(2026, 9, 1, tzinfo=UTC)


def history(*gains, split=(1,), drift=-0.05):
    """Numerical reference with minute steps independent of the analytic fit."""
    rows = []
    for gain in gains:
        slab = room = 0
        start = 2 + (1 - split[0] if len(split) == 2 else (1 - split[0]) / 2)
        for index, duty in enumerate([0, 0, *split, 0, 0, 0]):
            mean = 0
            for minute in range(60):
                request = start <= index + (minute + 0.5) / 60 < start + sum(split)
                release = log(2) / 4 * slab
                slab += (request - release) / 60
                room += (release - log(2) / 12 * room) / 60
                mean += room / 60
            rows.append(dict(
                start=(START + len(rows) * timedelta(hours=1)).isoformat(),
                values={"sensor.room": 21 + drift * index + gain * mean, "switch.pump": duty,
                        "switch.valve": duty, "switch.other": 0},
                duties={"own": duty, "other": 0},
            ))
    return rows


def test_empty_and_quiet_history_make_the_assumptions_explicit():
    prior = fit(PROFILE, "room", [])
    assert prior == initial() == json.loads(json.dumps(prior, allow_nan=False))
    assert prior["status"] == "prior" and prior["uncertainty"] == "high"
    assert prior["samples"] == 0 and prior["gain_k_per_h"] > 0
    assert prior["source"] == prior["drift_source"] == "assumption"
    assert prior["missing"] == ["quiet_drift", "isolated_pulse"]
    quiet = fit(PROFILE, "room", history(1, drift=-0.15)[:2])
    assert quiet["drift_k_per_h"] == pytest.approx(-0.15)
    assert quiet["drift_samples"] == 1 and quiet["drift_source"] == "quiet_hours"
    assert quiet["missing"] == ["isolated_pulse"] and quiet["source"] == "assumption"


@pytest.mark.parametrize("split", [(1,), (0.25, 0.75), (0.5, 0.5), (0.5,)])
def test_one_hour_updates_weakly_then_is_counted_once_after_the_tail(split):
    rows = history(1.3, split=split)
    before = deepcopy(rows)
    for remaining in (3, 2, 1):
        fresh = fit(PROFILE, "room", rows[:-remaining])
        assert fresh["samples"] == 0 and fresh["source"] == "provisional_trend"
        assert fresh["pending"]["tail_hours"] == 3 - remaining
        assert fresh["pending"]["heat_minutes"] == sum(split) * 60
        assert "complete_tail" in fresh["missing"]
        assert initial()["gain_k_per_h"] < fresh["gain_k_per_h"] < 1.3
    model = fit(PROFILE, "room", rows)
    assert model["status"] == "learning" and model["uncertainty"] == "high"
    assert model["samples"] == model["drift_samples"] == 1
    assert model["pending"] is None and model["source"] == "isolated_joint_duty"
    assert model["missing"] == ["repeat_pulses"]
    assert model["gain_k_per_h"] == pytest.approx((0.6 + 1.3) / 2, abs=0.01)
    assert rows == before and fit(PROFILE, "room", rows) == model


def test_just_one_quiet_hour_before_heating_only_supports_a_trend():
    rows = history(1)[1:]
    early = fit(PROFILE, "room", rows[:2])
    assert early["pending"]["tail_hours"] == early["samples"] == 0
    assert early["pending"]["trend_k"] == rows[1]["values"]["sensor.room"] - 20.95
    model = fit(PROFILE, "room", rows)
    assert model["source"] == "provisional_trend" and model["samples"] == 0
    assert "quiet_lead" in model["missing"] and "quiet_drift" in model["missing"]
    later = fit(PROFILE, "room", history(1, 1)[1:])
    assert later["samples"] == 1 and later["pending"] is None


def test_repeated_trials_improve_a_separate_synthetic_prediction_despite_one_outlier():
    rows = history(1.2, 1.2, 2.8, 1.2)
    models = [fit(PROFILE, "room", rows[:end]) for end in (0, 6, 24)]
    model = models[-1]
    assert model["samples"] == 4 and model["status"] == "measured"
    assert model["uncertainty"] == "moderate" and model["missing"] == []
    assert model["gain_mad_k_per_h"] == pytest.approx(0)
    # Independent holdout: a shorter request, the air reading after six hours.
    slab = expected = 0
    for minute in range(6 * 60):
        release = log(2) / 4 * slab
        slab += ((minute < 45) - release) / 60
        expected += (1.2 * release - log(2) / 12 * expected) / 60
    errors = [abs(predict(m, 21, 6, heat_minutes=45) - predict(m, 21, 6) - expected) for m in models]
    assert errors[0] > errors[1] > errors[2] and errors[2] < 0.005


@pytest.mark.parametrize("gains", [(0, 0, 0), (-0.8, -0.5, -0.4), (0.2, 1.1, 2.6)])
def test_absent_negative_or_inconsistent_responses_do_not_demonstrate_gain(gains):
    model = fit(PROFILE, "room", history(*gains))
    assert model["samples"] == 3 and model["status"] == "learning"
    assert "consistent_response" in model["missing"]
    assert model["source"] == "assumption" and model["gain_k_per_h"] == initial()["gain_k_per_h"]


@pytest.mark.parametrize("index", range(6))
@pytest.mark.parametrize("damage", ["unknown", "bad_duty", "missing", "parallel", "gap", "air", "window", "weather"])
def test_any_interruption_invalidates_the_entire_comparison(index, damage):
    profile = deepcopy(PROFILE)
    profile["zones"]["room"]["windows"] = ["binary_sensor.window"]
    profile["outdoor"] = "sensor.out"
    rows = history(1)
    for row in rows:
        row["values"].update({"binary_sensor.window": 0, "sensor.out": 5})
    assert fit(profile, "room", rows)["samples"] == 1
    row = rows[index]
    if damage == "unknown":
        row["duties"]["own"] = None
    elif damage == "bad_duty":
        row["duties"]["own"] = True
    elif damage == "missing":
        del row["duties"]["other"]
    elif damage == "parallel":
        row["duties"]["other"] = 0.01
    elif damage == "gap":
        # A missing edge is a shorter history, not an internal outage.
        del rows[index]
    elif damage == "air":
        row["values"]["sensor.room"] = float("nan")
    elif damage == "window":
        row["values"]["binary_sensor.window"] = 0.01 if index % 2 else None
    else:
        row["values"]["sensor.out"] = -5 if index % 2 else None
    model = fit(profile, "room", rows)
    assert model["samples"] == 0
    if damage != "gap" or index not in (0, 5):
        assert model["pending"] is None
    json.dumps(model, allow_nan=False)


def test_durations_timing_multiple_circuits_and_sensor_jumps():
    for split in ((0.1,), (1, 1), (0.2, 0.4, 0.4)):
        assert fit(PROFILE, "room", history(1, split=split))["samples"] == 0
    rows = history(1)
    for index in (0, 3):
        jumped = deepcopy(rows)
        jumped[index]["values"]["sensor.room"] += 0.8 if index == 0 else 2
        assert fit(PROFILE, "room", jumped)["samples"] == 0
    profile = deepcopy(PROFILE)
    profile["zones"]["room"]["paths"]["other"] = {"own": True}
    assert fit(profile, "room", rows)["samples"] == 0
    for row in rows:
        row["duties"]["other"] = row["duties"]["own"]
    assert fit(profile, "room", rows)["samples"] == 1
    for stamp in (rows[0]["start"], "2026-09-01T01:30:00+00:00", "2026-09-01T01:00:00"):
        rows[1]["start"] = stamp
        with pytest.raises(ValueError):
            fit(profile, "room", rows)


def test_delayed_response_for_fractional_deadlines_and_known_residual_heat():
    model = initial()
    assert predict(model, 20, 0, heat_minutes=60) == 20
    assert predict(model, 20, 0.5, heat_minutes=60) == predict(model, 20, 0.5, heat_minutes=30)

    def delta(hours):
        return predict(model, 20, hours, heat_minutes=60) - predict(model, 20, hours)

    assert 0 < delta(0.5) < delta(1) < delta(6)
    assert 0 < delta(24) < delta(12)
    rows = history(1)
    fitted = fit(PROFILE, "room", rows)
    assert predict(fitted, 20, 0) == 20
    assert predict(fitted, 20, 2) > predict(fitted | {"stored_request_h": 0}, 20, 2)
    rows[-1]["duties"]["own"] = None
    assert fit(PROFILE, "room", rows)["stored_request_h"] is None
    for indoor, hours, minutes in ((float("inf"), 1, 0), (20, -1, 0), (20, 25, 0), (20, 1, -1)):
        with pytest.raises(ValueError):
            predict(model, indoor, hours, heat_minutes=minutes)
