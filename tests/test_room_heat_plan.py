"""Numerical and timing checks for a passive day-ahead heat plan."""
from datetime import datetime, timedelta, timezone

import pytest

from custom_components.thermotwin.room_heat_plan import heat_plan, hourly_baseline
from custom_components.thermotwin.room_shadow import HORIZONS, response_hours

START = datetime(2026, 1, 1, tzinfo=timezone.utc)
QUARTER = timedelta(minutes=15)


def band(hour=0, minimum=19, nominal=20, maximum=21, grace=0):
    return dict(hour=hour, minimum_c=minimum, nominal_c=nominal, maximum_c=maximum, grace_hours=grace)


def plan(*periods, base=19, gain=.5, time=START, elapsed=0, air=None, tz="UTC", groups=None):
    return heat_plan(
        schedule=dict(timezone=tz, periods=periods or [band()]),
        baseline={h: base for h in HORIZONS}, groups=groups or {"one": {"gain_k_per_h": gain}},
        hour=time, now=time + timedelta(minutes=elapsed), ventilation=air or {"status": "unknown"},
    )


def test_plan_preserves_five_means_and_interpolates_only_between_them():
    values = hourly_baseline(dict(zip(HORIZONS, (21, 19, 22, 19, 19))))
    assert values == pytest.approx([21, 20, 19, 20, 21, 22, 21.5, 21, 20.5, 20, 19.5] + [19] * 13)
    assert plan(base=float("inf")) is None
    assert plan(elapsed=60) is None


def test_preheat_and_nominal_deadline_including_midnight():
    low = band(20, 17, 18, 22)
    result = plan(band(8, 19, 20, 22, 2), low, base=18, gain=1)
    rows = result["rows"]
    assert rows[0]["minimum_c"] == rows[19]["minimum_c"] == 17
    assert rows[7]["minimum_c"] == 19 and rows[7]["min_gap_k"] == 0
    assert not rows[7]["nominal_due"] and not rows[8]["nominal_due"]
    assert rows[9]["nominal_due"] and rows[9]["nominal_gap_k"] == 0
    assert datetime.fromisoformat(result["intervals"][0]["start"]) < START + timedelta(hours=8)
    cold = plan(band(8, 19, 20, 22, 2), low, base=18, gain=0)
    assert cold["intervals"] == []
    assert cold["rows"][7]["min_gap_k"] == 1
    assert cold["rows"][7]["nominal_gap_k"] == 0
    assert cold["rows"][9]["nominal_gap_k"] == 2


def test_tail_prevents_preheating_and_existing_excess_cannot_grow():
    # The stores still deliver heat into hour 12 even for a single early quarter.
    assert response_hours(0, .25, 12) > 0
    assert plan(band(0, 19, 20), band(12, 17, 18, 21), base=18)["intervals"]
    limited = plan(band(0, 19, 20), band(12, 17, 18, 18), base=18)
    assert all(datetime.fromisoformat(i["start"]) >= START + timedelta(hours=23) for i in limited["intervals"])
    assert limited["rows"][0]["min_gap_k"] == 1
    hot = plan(base=22)
    assert not hot["intervals"] and all(r["max_excess_k"] == 1 for r in hot["rows"])


def test_quarter_slots_and_full_tail_agree_with_integrated_plan():
    groups = {"a": {"gain_k_per_h": .3}, "b": {"gain_k_per_h": .7}}
    result = plan(elapsed=15.01, groups=groups)
    assert result["intervals"]
    last = START + 2 * QUARTER
    heat = [0.] * 24
    for interval in result["intervals"]:
        l, r = (datetime.fromisoformat(interval[k]) for k in ("start", "end"))
        assert last <= l < r <= START + 96 * QUARTER
        assert (r - l) % QUARTER == (l - START) % QUARTER == timedelta(0)
        last = r
        for i in range(24):
            heat[i] += groups[interval["group"]]["gain_k_per_h"] * response_hours(
                (l - START) / QUARTER / 4, (r - START) / QUARTER / 4, i + 1,
            )
    assert [r["dry_c"] for r in result["rows"]] == pytest.approx([19 + value for value in heat])
    assert max(heat) <= 2 and heat[-1] > 0
    assert result == plan(elapsed=15.01, groups=dict(reversed(groups.items())))


@pytest.mark.parametrize("delay", [0, 2])
def test_one_opening_recovery_and_dry_maximum(delay):
    start = START + timedelta(hours=delay)
    air = dict(status="expected" if delay else "due", threshold_at=start.isoformat(), duration_min=30,
               drop_k=2, recovery_k=1, loss_wh=400)
    result = plan(base=20, air=air)
    assert result["intervals"] and not plan(base=20)["intervals"]
    assert result["loss_wh"] == 400
    assert all(datetime.fromisoformat(r["end"]) <= start
               or datetime.fromisoformat(r["start"]) >= start + 2 * QUARTER for r in result["intervals"])
    losses = [r["dry_c"] - r["vented_c"] for r in result["rows"]]
    assert losses[:delay] == [0] * delay
    assert losses[delay] == pytest.approx(.5 + .875)
    assert 0 < losses[-1] < losses[delay + 1] < losses[delay]
    assert all(r["dry_c"] <= 21 for r in result["rows"])
    assert plan(base=20, air=air | {"loss_wh": 0})["rows"] == result["rows"]
    tight = plan(band(maximum=20), base=20, air=air)
    assert tight["intervals"] == [] and tight["rows"][delay]["min_gap_k"] == pytest.approx(.375)


def test_missing_air_observations_and_unusable_dip_are_explicit():
    result = plan()
    assert result["ventilation"] == "unknown" and result["loss_wh"] is None
    assert all(r["vented_c"] is None for r in result["rows"])
    partial = plan(air=dict(status="due", threshold_at=START.isoformat(), duration_min=30,
                            drop_k=None, recovery_k=1, loss_wh=250))
    assert partial["ventilation"] == "unquantified" and partial["loss_wh"] == 250
    assert all(r["vented_c"] is None for r in partial["rows"])
    assert datetime.fromisoformat(partial["intervals"][0]["start"]) >= START + 2 * QUARTER


@pytest.mark.parametrize("date,expected", [("2026-03-29", [19, 19]), ("2026-10-25", [19, 19, 19, 19])])
def test_wall_clock_dst_uses_24_distinct_utc_ends(date, expected):
    start = datetime.fromisoformat(date).replace(tzinfo=timezone.utc) - timedelta(hours=2 if date.endswith("25") else 1)
    rows = plan(band(0, 17), band(2, 19), band(5, 18), time=start, tz="Europe/Berlin")["rows"]
    assert len({r["end"] for r in rows}) == 24
    assert rows[0]["minimum_c"] == 17
    assert [r["minimum_c"] for r in rows[1:1 + len(expected)]] == expected
