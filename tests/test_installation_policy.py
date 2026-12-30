"""Commissioning updates and post-approval replays, using synthetic hours only."""

from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json

import pytest

from custom_components.thermotwin import installation_fit, installation_policy as policy
from custom_components.thermotwin.installation_profile import fingerprint
from custom_components.thermotwin.room_shadow import HORIZONS
from test_installation_fit import _FIRST, _HOUR, _history


def _case(days):
    profile, hours = _history(days)
    for i, row in enumerate(hours):
        row["zones"]["lab"]["indoor"] = 18.0 + 0.01 * i
    zone = profile["zones"]["lab"]
    zone["models"] = {h: {"intercept": 1.5} for h in HORIZONS}
    zone["shadow"] = dict(baseline=deepcopy(zone["models"]), groups={"a": dict(training_days=12, gain_k_per_h=0.5)})
    return profile, hours


def _pin(active, outcome):
    outcome["comparison"] = fingerprint([active["zones"]["lab"], outcome["models"],
                                         outcome["split"], outcome["metrics"]])


@pytest.fixture(scope="module")
def observed():
    active, hours = _case(40)
    report = installation_fit.fit(active, hours, test_after=_FIRST)
    return active, report


def test_new_test_block_starts_strictly_after_last_evidence_even_at_midnight():
    active, hours = _case(40)
    # Day 32 is the beginning of the usual final fifth. A non-UTC offset
    # maps this instant to exactly midnight UTC.
    after = (_FIRST + 32 * 24 * _HOUR).astimezone(timezone(-5 * _HOUR))
    report = installation_fit.fit(active, hours, test_after=after)
    zone = report["zones"]["lab"]
    assert zone["split"] == dict(selection_start="2026-01-25T00:00:00Z", test_start="2026-02-03T00:00:00Z",
                                  end="2026-02-10T00:00:00Z")
    assert zone["metrics"]["24"]["test"] == 7 * 24 - 23
    assert zone["metrics"]["24"]["selection"] == 9 * 24 - 23
    assert policy.consider(active, report, {"lab": after})["selected"] == ["lab"]
    blocked = installation_fit.fit(active, hours, test_after=_FIRST + timedelta(days=40))
    assert blocked["zones"]["lab"]["status"] == "insufficient"
    assert blocked["zones"]["lab"]["metrics"]["1"]["test"] == 0
    with pytest.raises(ValueError):
        installation_fit.fit(active, hours, test_after=datetime(2026, 1, 1))


def test_automatic_selection_requires_a_fresh_bound_comparison_and_never_copies_shadow(observed):
    active, report = deepcopy(observed)
    evidence = {"lab": _FIRST.isoformat()}
    decision = policy.consider(active, report, evidence)
    assert decision == dict(selected=["lab"], zones={"lab": dict(reason="selected", end="2026-02-10T00:00:00Z")})
    report["zones"]["lab"]["shadow"] = {"untrusted": True}
    result = policy.replace_models(active, report, decision["selected"])
    assert result["zones"]["lab"]["models"] == report["zones"]["lab"]["models"]
    result["zones"]["lab"]["models"] = active["zones"]["lab"]["models"]
    assert result == active
    assert policy.consider(active, report, {})["zones"]["lab"]["reason"] == "missing_evidence"
    repeated = policy.consider(active, report, {"lab": report["zones"]["lab"]["split"]["test_start"]})
    assert repeated["zones"]["lab"] == dict(reason="stale_test", end=None)
    active["zones"]["lab"]["models"]["6"]["intercept"] = 1.1
    assert policy.consider(active, report, evidence)["zones"]["lab"]["reason"] == "changed_comparison"
    with pytest.raises(ValueError):
        policy.replace_models(active, report, ["lab", "lab"])
    report["zones"]["lab"]["models"].pop("24")
    with pytest.raises(ValueError):
        policy.replace_models(active, report, ["lab"])


@pytest.mark.parametrize("name", ["previous_mae_k", "previous_bias_k", "previous_p90_k",
                                  "persistence_mae_k", "persistence_bias_k", "persistence_p90_k"])
def test_missing_or_unpaired_errors_never_allow_selection(observed, name):
    active, report = deepcopy(observed)
    outcome = report["zones"]["lab"]
    outcome["metrics"]["3"][name] = None
    _pin(active, outcome)
    decision = policy.consider(active, report, {"lab": _FIRST})
    assert decision["selected"] == [] and decision["zones"]["lab"]["end"] is None


def test_activity_drift_and_each_horizon_guard_are_independent(observed):
    active, report = deepcopy(observed)
    evidence = {"lab": _FIRST}
    for path, change, reason in [
        (("24",), {"p90_k": 2.5}, "regression"),
        (("1", "heating"), {"test": 0, "test_days": 0}, "insufficient"),
        (("12", "heating"), {"test": 40}, "insufficient"),
        (("6",), {"train_days": 1}, "insufficient"),
    ]:
        candidate = deepcopy(report)
        outcome = candidate["zones"]["lab"]
        row = outcome["metrics"]
        for key in path:
            row = row[key]
        row.update(change)
        _pin(active, outcome)
        assert policy.consider(active, candidate, evidence)["zones"]["lab"]["reason"] == reason
    strict = replace(policy.DEFAULT, improvement_k=2.)
    assert policy.consider(active, report, evidence, limits=strict)["zones"]["lab"]["reason"] == "small_improvement"
    with pytest.raises(ValueError):
        replace(policy.DEFAULT, test_days=False)
    report["zones"]["lab"]["metrics"]["1"]["mae_k"] = float("nan")
    assert policy.consider(active, report, evidence)["selected"] == []


def _rollback_case():
    active, hours = _case(20)
    old = deepcopy(active)
    old["zones"]["lab"]["models"] = {h: {"intercept": int(h) * 0.01} for h in HORIZONS}
    previous = dict(profile=old, applied=fingerprint(active), at="2026-01-10T12:15:00Z", zones=["lab"])
    return active, previous, hours


def test_rollback_uses_only_complete_post_release_history_and_paired_real_targets():
    active, previous, hours = _rollback_case()
    result = policy.rollback(active, previous, "lab", iter(hours))
    assert result["revert"] and result["reason"] == "revert"
    json.dumps(result, allow_nan=False)
    start = 9 * 24 + 13
    for h, row in result["metrics"].items():
        assert row["test"] == len(hours) - start - 11 - int(h)
        assert row["mae_k"] == pytest.approx(0, abs=1e-12)
        assert row["previous_mae_k"] == pytest.approx(1.5 - int(h) * 0.01)
        assert row["persistence_mae_k"] == pytest.approx(int(h) * 0.01)
    for row in hours[:start]:
        row["zones"]["lab"]["indoor"] += 12.
    assert policy.rollback(active, previous, "lab", hours) == result
    assert policy.replace_models(active, previous["profile"], ["lab"]) == previous["profile"]
    del hours[-60]
    missing = policy.rollback(active, previous, "lab", hours)
    assert missing["metrics"]["24"]["test"] == result["metrics"]["24"]["test"] - 36
    hours[-2]["duties"]["a"] = None
    assert policy.rollback(active, previous, "lab", hours)["reason"] == "insufficient"


def test_replay_rejects_stale_profiles_missing_activity_and_insufficient_or_worse_evidence():
    active, previous, hours = _rollback_case()
    assert not policy.rollback(active, previous, "lab", hours[:-200])["revert"]
    changed = deepcopy(previous)
    changed["profile"]["zones"]["lab"]["shadow"]["groups"]["a"]["gain_k_per_h"] = 3.
    assert policy.rollback(active, changed, "lab", hours)["reason"] == "changed_profile"
    assert policy.rollback(active, previous | {"applied": "stale"}, "lab", hours)["reason"] == "changed_profile"
    assert policy.rollback(active, previous, "missing", hours)["reason"] == "changed_profile"
    assert policy.rollback(active, previous, "lab", hours[::-1])["reason"] == "invalid"
    with pytest.raises(InterruptedError):
        policy.rollback(active, previous, "lab", hours, cancelled=lambda: True)
    worse = deepcopy(previous)
    worse["profile"]["zones"]["lab"]["models"]["6"]["intercept"] = 1.6
    assert policy.rollback(active, worse, "lab", hours)["reason"] == "regression"
    worse["profile"]["zones"]["lab"]["models"]["6"]["intercept"] = 0.3
    assert policy.rollback(active, worse, "lab", hours)["reason"] == "persistence"
    for row in hours:
        row["duties"]["a"] = 0.
    assert policy.rollback(active, previous, "lab", hours)["reason"] == "insufficient"


def test_new_round_reserves_later_targets_and_does_not_accept_missing_selection_or_false_day_counts(observed):
    active, report = deepcopy(observed)
    for field, value in (("selection_mae_k", None), ("test_days", 20), ("selection_days", 22)):
        candidate = deepcopy(report)
        outcome = candidate["zones"]["lab"]
        outcome["metrics"]["6"][field] = value
        _pin(active, outcome)
        assert policy.consider(active, candidate, {"lab": _FIRST})["selected"] == []
    outcome = report["zones"]["lab"]
    del outcome["metrics"]["12"]
    _pin(active, outcome)
    assert policy.consider(active, report, {"lab": _FIRST})["selected"] == []
