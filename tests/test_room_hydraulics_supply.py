"""Independent primary supply trials, without any control or profile changes."""
from copy import deepcopy
import json

import pytest

from custom_components.thermotwin.room_hydraulics_supply import calibrate_supply


def run(number, gap=3, count=3):
    return [dict(trial=f"trial-{number}", ts=number * 10000 + 600 + i * 150, solo=True,
                 stable_s=600 + i * 150, knx_vl_total_c=50, knx_vl_total_age_s=120,
                 power_w=100, supply_c=50 + gap) for i in range(count)]


def test_primary_supply_has_equal_trial_weights_and_strictly_later_test():
    points = run(1, 1, 15) + run(2, 5) + run(3, 3) + run(4, 4, 6)
    saved = deepcopy(points)
    result = calibrate_supply(reversed(points))
    assert result["status"] == "improved" and not result["identified"] and not result["applied"]
    assert result["offset_k"] == 3 and result["n"] == 27
    assert result["fit_trials"] == result["test_trials"] == result["improved_trials"] == 2
    assert result["raw_mae_k"] == 3.5 and result["corrected_mae_k"] == .5
    assert [r["phase"] for r in result["trials"]] == ["fit", "fit", "test", "test"]
    assert points == saved and result == calibrate_supply(points)
    assert result == calibrate_supply([p | dict(knx_vl_fbh_c=90, knx_vl_age_s=999,
                                                knx_rl_total_c=20, knx_rl_c=None) for p in points])
    changed = calibrate_supply(points[:18] + run(3, -1) + run(4, 0))
    assert changed["offset_k"] == 3 and changed["status"] == "not_improved"
    assert changed["improved_trials"] == 0
    json.dumps(result, allow_nan=False)


@pytest.mark.parametrize("invalid", [
    {"knx_vl_total_c": None, "knx_vl_fbh_c": 50}, {"knx_vl_total_c": float("inf")},
    {"knx_vl_total_age_s": -1}, {"knx_vl_total_age_s": 120.01}, {"knx_vl_total_age_s": True},
    {"supply_c": False}, {"supply_c": float("nan")}, {"stable_s": 599}, {"power_w": 0},
    {"solo": 1}, {"pressure_stage": 2}, {"pressure_stage": True},
])
def test_primary_supply_requires_fresh_and_valid_same_side_points(invalid):
    result = calibrate_supply([p | invalid for p in run(1)])
    assert result["n"] == 0 and result["offset_k"] is None and result["status"] == "insufficient"


def test_repeated_knx_state_or_interleaved_trials_are_not_independent_evidence():
    points = run(1) + run(2) + run(3) + run(4)
    points[-1].update(ts=points[-2]["ts"] + 30, knx_vl_total_age_s=30)
    points[-2].update(knx_vl_total_age_s=0)
    report = calibrate_supply(points)
    assert report["n"] == 9 and report["offset_k"] is None
    overlapping = run(1) + run(2) + run(3) + run(4)
    overlapping[-1]["stable_s"] = 11000
    report = calibrate_supply(overlapping)
    assert report["status"] == "overlap" and report["offset_k"] is None
    for extra in [None, {}, points[0], points[0] | {"ts": True}]:
        with pytest.raises(ValueError):
            calibrate_supply(points + [extra])
