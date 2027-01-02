"""Virtual fast sensor learns only on paired history, never on future primary values."""

from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
from math import sin

import pytest

from custom_components.thermotwin.observe_quality import _Span
from custom_components.thermotwin.room_sensor_physics import estimate

NOW = datetime(2026, 1, 21, 12, tzinfo=timezone.utc)
MIN = timedelta(minutes=1)


def _span(at, value):
    return _Span(NOW + at * MIN, NOW + (at + 5) * MIN, value, "°C", "recorded", "observed")


def _cycle():
    # Forward simulation in one-minute substeps, independent of the inverse solver.
    fast = slow = wall = 20.
    primary, backup = [], []
    for minute in range(-780, 0):
        air = 20 + 0.6 * sin((minute + 780) / 20)
        fast += (0.95 * air + 0.05 * wall - fast) / 2
        slow += (0.65 * air + 0.35 * wall - slow) / 10
        wall += (air - wall) / 150
        if minute % 5 == 0:
            primary.append(_span(minute, fast + 0.4))
            backup.append(_span(minute, slow))
    return primary, backup


def test_virtual_sensor_improves_on_holdout_and_corrects_only_missing_primary():
    primary, backup = _cycle()
    live = estimate(primary, backup, NOW, 0.4)
    assert live["status"] == "validated" and live["correction_k"] == 0
    assert live["individually_identifiable"] is False
    assert live["training_pairs"] == 107 and live["validation_pairs"] == 48
    assert live["validation_mae_k"] < live["static_mae_k"] / 2
    params = live["params"]
    assert params["primary_tau_min"] < params["backup_tau_min"] < params["wall_tau_min"]
    assert 0 < params["primary_wall_fraction"] < params["backup_wall_fraction"] < 1

    gap = estimate(primary[:-1], backup, NOW, 0.4)
    assert gap["status"] == "applied" and gap["params"] == params
    assert 0 < abs(gap["correction_k"]) <= 0.5
    error = primary[-1].value - (backup[-1].value + 0.4)
    assert abs(error - gap["correction_k"]) < abs(error)
    assert json.loads(json.dumps(gap, allow_nan=False)) == gap


def test_holdout_cannot_tune_params_and_bad_gain_keeps_static():
    primary, backup = _cycle()
    reference = estimate(primary[:-1], backup, NOW, 0.4)
    counterexample = primary[:-48] + [replace(s, value=s.value + 0.4) for s in backup[-48:-1]]
    rejected = estimate(counterexample, backup, NOW, 0.4)
    for name in ("params", "training_pairs", "training_offset_k"):
        assert rejected[name] == reference[name]
    assert rejected["status"] == "no_validation_gain" and rejected["correction_k"] == 0
    assert rejected["validation_mae_k"] > rejected["static_mae_k"]


def test_virtual_sensor_ignores_future_old_and_replayed_values():
    primary, backup = _cycle()
    reference = estimate(primary[:-1], backup, NOW, 0.4)
    side = [_span(-785, 34), _span(-790, 12)]
    future = [_span(0, 30), _span(5, 33)]
    assert estimate([*reversed(side), *primary[:-1], *future],
                    [*reversed(side), *backup, *future], NOW, 0.4) == reference
    for channel in (primary, backup):
        replay = [replace(s, measurement_at=channel[0].start, value=20.) for s in channel]
        result = estimate(replay if channel is primary else primary[:-1],
                          replay if channel is backup else backup, NOW, 0.4)
        assert result["status"] == "insufficient_history" and result["correction_k"] == 0


@pytest.mark.parametrize(("offset", "status"), [(None, "uncalibrated"), (float("nan"), "uncalibrated"),
                                                 (0., "offset_drift")])
def test_virtual_sensor_requires_consistent_quiet_offset(offset, status):
    primary, backup = _cycle()
    result = estimate(primary[:-1], backup, NOW, offset)
    assert result["status"] == status and result["correction_k"] == 0
    json.dumps(result, allow_nan=False)


def test_virtual_sensor_does_not_extrapolate_or_learn_without_excitation():
    primary, backup = _cycle()
    flat = [replace(s, value=20.) for s in backup]
    for history, status in [
        ([], "missing"), (backup[:-1], "missing"), (backup[:10] + backup[-1:], "insufficient_history"),
        (backup[:-9] + backup[-1:], "insufficient_history"), (flat, "insufficient_excitation"),
        (backup[:-1] + [_span(-5, 32.)], "insufficient_history"),
    ]:
        result = estimate(primary[:-1], history, NOW, 0.4)
        assert result["status"] == status and result["correction_k"] == 0


def test_actual_static_offset_can_veto_but_not_rescue_independent_validation():
    primary, backup = _cycle()
    tail = [_span(-240 + 5 * i, backup[-49].value + 0.005 * i) for i in range(48)]
    aligned = [replace(s, value=s.value + 0.5) for s in tail[:-1]]
    result = estimate(primary[:-48] + aligned, backup[:-48] + tail, NOW, 0.5)
    assert result["validation_mae_k"] < result["static_mae_k"]
    assert result["live_offset_static_mae_k"] == 0 < result["live_offset_dynamic_mae_k"]
    assert result["status"] == "no_offset_gain" and result["correction_k"] == 0


def test_pairs_straddling_split_are_excluded_and_room_bounds_still_apply():
    primary, backup = _cycle()
    primary[-48] = replace(primary[-48], measurement_at=primary[-48].start - MIN)
    evaluated = estimate(primary, backup, NOW, 0.4)
    assert evaluated["validation_pairs"] == 47 and evaluated["training_pairs"] == 107
    ending = [_span(-65 + i * 5, backup[-14].value + i * 1.2) for i in range(13)]
    result = estimate(primary[:-13], backup[:-13] + ending, NOW, 0.4)
    assert result["status"] == "out_of_range" and result["correction_k"] == 0
