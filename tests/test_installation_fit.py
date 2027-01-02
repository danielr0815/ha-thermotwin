"""Synthetic local thermal histories with a known delayed pulse response."""

from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from math import ceil, expm1, sin, sumprod
from random import Random

import pytest

from custom_components.thermotwin import installation_fit, room_forecast, room_shadow, room_thermal

_FIRST = datetime(2026, 1, 1, tzinfo=UTC)
_HOUR = timedelta(hours=1)


def _history(days=20, *, second=False, shared=False, coupled=False, quiet=False):
    circuits = {"a": dict(valve="number.valve", length_m=50)}
    if second:
        circuits["b"] = dict(valve="number.valve" if shared else "number.second", length_m=40)
    zone = dict(name="Lab", indoor="sensor.air", windows=["binary_sensor.window"], area_m2=22, height_m=2.4,
                paths={k: dict(meters=c["length_m"], own=True) for k, c in circuits.items()},
                models={"1": {"intercept": 0.1}, "3": {"intercept": 0.0}})
    profile = room_forecast.validate_profile(dict(schema_version=2, pump="number.pump", outdoor="sensor.outdoor",
                                                  circuits=circuits, zones={"lab": zone}))
    profile["signal_ids"] = {}
    zone = profile["zones"]["lab"]
    rows, pulses = [], []
    rng = Random(2471)
    kernel = [room_shadow.response_hours(0, 1, h) for h in range(1, 181)]
    for i in range(-180, days * 24):
        a = float(not quiet and rng.random() < 0.3)
        b = a if shared or coupled else float(not quiet and rng.random() < 0.4)
        duties = {"a": a}
        if second:
            duties["b"] = b
        pulses.append(0.35 * a + (0.65 * b if second else 0))
        if i < 0:
            continue
        indoor = 18 + 0.1 * sin(i / 3.8) + sumprod(kernel, pulses[-180:][::-1])
        heat = {key: (650. * duty, False, duty) for key, duty in duties.items()}
        frame = room_thermal.frame(zone, heat, indoor=indoor, outdoor=4 + sin(i / 12),
                                   neighbor=None, hall=None, opened=0, end_open=0)
        rows.append(dict(start=(_FIRST + i * _HOUR).isoformat(), zones={"lab": frame}, duties=duties))
    return profile, rows


def _fit(profile, rows):
    result = installation_fit.fit(profile, rows)
    json.dumps(result, allow_nan=False)
    return result["zones"]["lab"]


def test_fit_recovers_distinct_valve_responses_and_valid_v2_without_modification():
    profile, hours = _history(second=True)
    before = deepcopy((profile, hours))
    result = _fit(profile, hours)
    assert (profile, hours) == before
    assert result["status"] == "tested" and not result["reasons"] and not result["shadow_reasons"]
    assert result["groups"]["a"]["gain_k_per_h"] == pytest.approx(0.35, abs=0.07)
    assert result["groups"]["b"]["gain_k_per_h"] == pytest.approx(0.65, abs=0.07)
    assert result["shadow"]["groups"].keys() == {"a", "b"}
    assert tuple(result["models"]) == tuple(result["shadow"]["baseline"]) == room_shadow.HORIZONS
    assert result["shadow_metrics"]["6"]["mae_k"] < result["shadow_metrics"]["6"]["persistence_mae_k"]
    assert result["shadow_metrics"]["6"]["previous_mae_k"] is None
    profile["zones"]["lab"].update(models=result["models"], shadow=result["shadow"])
    room_forecast.validate_profile(profile)
    repeat = _fit(profile, hours)
    for branch in ("metrics", "shadow_metrics"):
        for value in repeat[branch].values():
            assert value["mae_k"] == pytest.approx(value["previous_mae_k"])
            assert value["bias_k"] == pytest.approx(value["previous_bias_k"])
            assert value["p90_k"] == pytest.approx(value["previous_p90_k"])


def test_chronological_selection_never_sees_test_targets_or_bridges_target_boundaries():
    profile, rows = _history()
    before = _fit(profile, rows)
    assert before["split"] == dict(selection_start="2026-01-13T00:00:00Z", test_start="2026-01-17T00:00:00Z",
                                   end="2026-01-21T00:00:00Z")
    for h, metrics in before["metrics"].items():
        assert metrics["train"] == 12 * 24 - 11 - int(h)
        assert metrics["selection"] == metrics["test"] == 4 * 24 + 1 - int(h)
    for j, row in enumerate(rows[16*24:]):
        row["zones"]["lab"]["indoor"] += 4 * (-1) ** j
    after = _fit(profile, rows)
    assert before["models"] == after["models"] and before["shadow"] == after["shadow"]
    assert before["groups"] == after["groups"]
    assert before["metrics"]["1"]["mae_k"] < after["metrics"]["1"]["mae_k"]
    assert before["shadow_metrics"]["24"]["mae_k"] < after["shadow_metrics"]["24"]["mae_k"]


def test_paired_errors_use_exactly_the_same_hours_and_known_activity():
    profile, rows = _history()
    rows[-4]["duties"]["a"] = None
    result = _fit(profile, rows)
    assert result["missing_duty_hours"] == 1
    assert result["metrics"]["3"]["previous_mae_k"] is None
    assert result["metrics"]["24"]["previous_mae_k"] is None
    m = result["metrics"]["1"]
    for name in (None, "heating", "inactive"):
        subset = m if name is None else m[name]
        deltas = [row["zones"]["lab"]["indoor"] - rows[i-1]["zones"]["lab"]["indoor"]
                  for i, row in enumerate(rows) if i >= 16*24 and (name is None or
                  row["duties"]["a"] is not None and bool(row["duties"]["a"]) == (name == "heating"))]
        old = [0.1 - value for value in deltas]
        n = len(deltas)
        assert subset["test"] == n > 0
        assert subset["previous_mae_k"] == pytest.approx(sum(map(abs, old)) / n)
        assert subset["previous_bias_k"] == pytest.approx(sum(old) / n)
        assert subset["previous_p90_k"] == pytest.approx(sorted(map(abs, old))[ceil(n * 0.9) - 1])
        assert subset["persistence_mae_k"] == pytest.approx(sum(map(abs, deltas)) / n)
    assert m["heating"]["test"] + m["inactive"]["test"] + 1 == m["test"]
    assert result["shadow_metrics"]["1"]["test"] == m["test"] - 4


def test_shared_valve_is_one_group_and_coupled_distinct_valves_are_not_identifiable():
    profile, rows = _history(second=True, shared=True)
    report = _fit(profile, rows)
    assert list(report["shadow"]["groups"]) == ["a"]
    assert report["groups"]["a"]["gain_k_per_h"] == pytest.approx(1, abs=0.12)
    model = deepcopy(report["shadow"])
    model["groups"]["b"] = model["groups"].pop("a")
    profile["zones"]["lab"]["shadow"] = model
    assert list(_fit(profile, rows)["shadow"]["groups"]) == ["b"]
    profile, rows = _history(second=True, coupled=True)
    report = _fit(profile, rows)
    assert report["status"] == "tested" and report["shadow"] is None
    assert {g["reason"] for g in report["groups"].values()} == {"confounded_demand"}


def test_missing_days_and_unknown_window_fraction_cannot_silently_bridge_history():
    profile, rows = _history()
    prefix = [dict(start=(_FIRST - _HOUR * i).isoformat(), zones={"lab": None}, duties={})
              for i in range(24 * 750, 0, -1)]
    reference = _fit(profile, rows)
    report = _fit(profile, prefix + rows)
    assert report["split"] == reference["split"] and report["models"] == reference["models"]
    assert report["missing_hours"] == len(prefix)
    rows[-50]["zones"]["lab"]["opened"] = None
    unknown = _fit(profile, rows)
    del rows[-50]
    absent = _fit(profile, rows)
    assert absent["metrics"] == unknown["metrics"] and absent["shadow_metrics"] == unknown["shadow_metrics"]
    assert absent["missing_hours"] == 1 and absent["hours"] == 479
    assert absent["metrics"]["1"]["test"] == 96 - 13
    assert absent["metrics"]["24"]["test"] == 73 - 36

    # A held input preserves the history, but excludes precisely the forecasts
    # whose final target is that input, including a conditional reconstruction.
    held = deepcopy(rows)
    held[-5]["zones"]["lab"]["indoor_held"] = True
    report = _fit(profile, held)
    for branch in ("metrics", "shadow_metrics"):
        for h, row in report[branch].items():
            assert row["test"] == absent[branch][h]["test"] - 1


def test_short_flat_unheated_and_ventilated_histories_keep_evidence_without_a_fabricated_gain():
    profile, rows = _history(quiet=True)
    empty = _fit(profile, [])
    assert empty["status"] == "insufficient" and not empty["models"] and empty["shadow"] is None
    assert empty["metrics"]["1"]["test"] == 0 and empty["metrics"]["1"]["mae_k"] is None
    quiet = _fit(profile, rows)
    assert quiet["shadow"] is None and quiet["heating_days"] == 0
    assert quiet["groups"]["a"]["reason"] == "few_heating_days"
    for row in rows:
        row["zones"]["lab"]["indoor"] = 20.
    flat = _fit(profile, rows)
    assert flat["status"] == "insufficient" and "no_temperature_variation" in flat["reasons"]
    profile, rows = _history()
    for row in rows[::24]:
        row["zones"]["lab"]["opened"] = 0.01
    report = _fit(profile, rows)
    assert report["status"] == "tested" and report["shadow"] is None
    assert report["shadow_metrics"]["24"]["test"] == 0 and "train_24h" in report["shadow_reasons"]
    assert report["shadow_metrics"]["6"]["mae_k"] is not None
    assert "24" not in report["groups"]["a"]["horizons"]

    # Five training days suffice for the idle balance, but not for all
    # forecast horizons. Never turn this separate result into a profile.
    profile, rows = _history(9, quiet=True)
    indoor = 22.
    for i, row in enumerate(rows):
        outside = 8 + 5 * sin(i / 12)
        row["zones"]["lab"].update(indoor=indoor, outdoor=outside)
        indoor += -expm1(-1 / 72) * (outside - indoor) + 0.02
    report = _fit(profile, rows)
    assert report["status"] == "insufficient" and not report["models"] and report["shadow"] is None
    assert report["metrics"]["1"]["mae_k"] is not None and report["metrics"]["24"]["mae_k"] is None
    idle = report["cooling"]
    assert idle["train"] == 108 and idle["train_days"] == 5
    assert idle["params"]["cooling_tau_h"] == pytest.approx(72)
    assert idle["params"]["background_k_per_h"] == pytest.approx(0.02)
    assert idle["metrics"]["1"]["mae_k"] == pytest.approx(0, abs=1e-12)
    assert idle["metrics"]["1"]["previous_mae_k"] == report["metrics"]["1"]["previous_mae_k"]
    assert idle["metrics"]["24"]["test"] == 25
    rows[-4]["zones"]["lab"].update(indoor_held=True, indoor=30.)
    changed = _fit(profile, rows)["cooling"]
    assert changed["params"] == idle["params"]
    for h, score in changed["metrics"].items():
        assert score["test"] == idle["metrics"][h]["test"] - 1
    for defect in ("duty", "window", "gap", "cross"):
        broken = deepcopy(rows)
        if defect == "duty":
            broken[50]["duties"]["a"] = None
        elif defect == "window":
            broken[50]["zones"]["lab"]["opened"] = 0.1
        elif defect == "cross":
            broken[50]["zones"]["lab"]["cross"] = 0.01
        else:
            del broken[50]
        evidence = _fit(profile, broken)["cooling"]
        assert evidence["train"] == 95 and evidence["params"] is None
        assert evidence["metrics"]["1"]["mae_k"] is None


def test_alignment_cancellation_and_offset_changes():
    profile, rows = _history(2)
    for bad in [rows[1]["start"], "2026-01-01T00:00:00", "2026-01-01T00:15:00Z"]:
        with pytest.raises(ValueError):
            _fit(profile, [rows[0] | {"start": bad}, *rows[1:]])
    rows[0]["start"] = "2026-01-01T01:00:00+01:00"
    assert _fit(profile, rows)["hours"] == 48
    with pytest.raises(InterruptedError):
        installation_fit.fit(profile, rows, cancelled=lambda: True)
    calls = iter([False] * 4 + [True])
    with pytest.raises(InterruptedError):
        installation_fit.fit(profile, rows, cancelled=lambda: next(calls))


def test_unexcited_valve_does_not_hide_an_independent_gain_or_create_a_partial_profile():
    profile, rows = _history()
    profile["circuits"]["b"] = profile["circuits"]["a"] | {"valve": "number.second"}
    profile["zones"]["lab"]["paths"]["b"] = profile["zones"]["lab"]["paths"]["a"].copy()
    for row in rows:
        row["duties"]["b"] = 0.
    rows[100]["duties"]["b"] = 1.
    result = _fit(profile, rows)
    assert result["shadow"] is None and result["groups"]["b"]["reason"] == "few_heating_days"
    assert result["groups"]["a"]["gain_k_per_h"] == pytest.approx(0.35, abs=0.07)
    assert result["shadow_metrics"]["3"]["excluded_active_groups"] == ["b"]
    assert result["shadow_metrics"]["3"]["train"] == result["metrics"]["3"]["train"] - 3


def test_bad_sensor_spikes_and_unbounded_old_gains_cannot_corrupt_evidence():
    profile, rows = _history()
    rows[130]["zones"]["lab"]["indoor"] = 1e307
    rows[153]["zones"]["lab"]["opened"] = float("nan")
    profile["zones"]["lab"]["shadow"] = dict(
        baseline={h: {"intercept": 0.} for h in room_shadow.HORIZONS},
        groups={"a": dict(training_days=6, gain_k_per_h=1.79e308)})
    report = _fit(profile, rows)
    assert report["missing_hours"] == 2 and report["status"] == "tested"
    assert report["shadow_metrics"]["24"]["previous_mae_k"] is None


def test_unphysical_gain_or_missing_holdout_heating_does_not_yield_a_shadow_profile():
    profile, rows = _history()
    cold = deepcopy(rows)
    for row in cold:
        frame = row["zones"]["lab"]
        frame["indoor"] = 40 - frame["indoor"]
    result = _fit(profile, cold)
    assert result["groups"]["a"]["gain_k_per_h"] < 0
    assert result["groups"]["a"]["reason"] == "uncertain_gain"
    assert result["shadow"] is None
    for row in rows[16*24:]:
        row["duties"]["a"] = 0.
        row["zones"]["lab"].update(own=0., duty=0., parallel=0.)
    result = _fit(profile, rows)
    assert result["groups"]["a"]["test_days"] == 0
    assert result["groups"]["a"]["reason"] == "few_test_heating_days"
    assert result["status"] == "tested" and result["shadow"] is None
    assert result["shadow_metrics"]["6"]["heating"]["mae_k"] is None
