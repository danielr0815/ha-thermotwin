"""Model-version admission, shadow evidence, drift and rollback."""

from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json

import pytest

from custom_components.thermotwin.learning_data import LearningProfile, SCHEMA, evidence_id
from custom_components.thermotwin.learning_registry import LearningRegistry
from custom_components.thermotwin.observe_quality import utc_text


START = datetime(2026, 1, 25, tzinfo=UTC)
DAY = timedelta(days=1)
HOUR = timedelta(hours=1)
HOURS = ("1", "3", "6", "24")
PROFILE = LearningProfile(("office",))


def registry(generation="generation-1", profile=PROFILE):
    return LearningRegistry(generation, profile.profile_id, profile.critical_zones)


def reserved(reg, at, **changes):
    inputs = dict(now=at, data_end=at, valid_new_samples=72, resources_available=True, control_busy=False)
    return reg.reserve_fit(**(inputs | changes))


def sealed(kind, data):
    return data | {kind + "_id": evidence_id(kind, data)}


def evidence(at, revision, *, profile=PROFILE, active="thermal-base", eligible=True, passes=True):
    windows = (("reference", -24, -21), ("training", -20, -17), ("selection", -16, -15), ("end", -14, -1))
    blocks = {}
    for role, earlier, later in windows:
        block = {"role": role, "start": utc_text(at + earlier * DAY), "end": utc_text(at + later * DAY),
                 "source": "simulator", "origin": "synthetic", "samples": 144}
        blocks[role] = block | {"block_id": evidence_id("test-block", block)}
    manifest = {"profile_id": profile.profile_id, "blocks": blocks}
    fit = sealed("candidate", {
        "schema": SCHEMA, "profile": profile.as_dict(), "manifest": manifest,
        "manifest_id": evidence_id("manifest", manifest), "profile_id": profile.profile_id,
        "training": blocks["training"], "selection": blocks["selection"], "base_model_version": "thermal-base",
        "candidate_model_version": revision, "critical_zones": {"office": ["office"]},
        "multipliers": {"heat": 1.25, "loss": .9}, "eligible": eligible,
        "reasons": [] if eligible else ["training_insufficient_excitation"],
        "calibration_k": {"office": {hour: .4 for hour in HOURS}},
        "calibration_frozen_at": blocks["selection"]["end"],
    })
    evaluation = [{
        "schema": SCHEMA, "role": role, "block": blocks[role], "block_id": blocks[role]["block_id"],
        "profile_id": profile.profile_id, "manifest_id": fit["manifest_id"], "candidate_id": fit["candidate_id"],
        "candidate_model_version": revision, "active_model_version": active,
        "passed": passes, "reasons": [] if passes else ["baseline_gain"],
        "metrics": {"regular_rooms": {"office": {hour: {"candidate": {"mae_k": .1, "bias_k": .1}}
                                                 for hour in HOURS}}},
    } for role in ("end", "reference")]
    return fit, [sealed("evaluation", report) for report in evaluation]


def admit(reg, at, revision, *, profile=PROFILE, active="thermal-base", eligible=True, passes=True):
    ticket = reserved(reg, at, full=True)
    assert ticket
    fit, tests = evidence(at, revision, profile=profile, active=active, eligible=eligible, passes=passes)
    return reg.record_fit(fit, ticket=ticket, now=at, evaluations=tests, active_model_version=active)


def measurements(reg, at, version, *, fault=False, error=.1):
    reg.observe(at=at, air_c={"office": 20}, usable=True)
    band = {hour: (20, 19.6, 20.4) for hour in HOURS}
    assert reg.issue_prediction(origin=at, model_id=version, forecasts={"office": band})
    assert not reg.issue_prediction(origin=at, model_id=version, forecasts={"office": band})
    for hour in HOURS:
        reg.observe(at=at + int(hour) * HOUR, usable=True, air_c={"office": 20 + error},
                    technical_issue=fault and hour == "1")


def qualify(reg, at, revision, *, active="thermal-base", profile=PROFILE):
    candidate = admit(reg, at, revision, active=active, profile=profile)
    assert candidate
    for offset in range(7):
        measurements(reg, at + HOUR + offset * (DAY + HOUR), candidate)
    promoted_at = at + 7 * (DAY + HOUR)
    assert reg.promote(candidate, now=promoted_at) == candidate
    return candidate, promoted_at


def roundtrip(reg, now, generation="generation-1", profile=PROFILE):
    exported = json.loads(json.dumps(reg.export(), allow_nan=False))
    result = LearningRegistry.restore(exported, generation=generation, profile=profile.profile_id,
                                      critical_zones=profile.critical_zones, now=now)
    assert result.export() == exported
    return result


def test_scheduler_honors_control_new_data_daily_frequency_and_topology_exception():
    reg = registry()
    assert reserved(reg, START, control_busy=True) is None
    assert reserved(reg, START, resources_available=False) is None
    assert reserved(reg, START, valid_new_samples=23) is None
    ticket = reserved(reg, START, full=True)
    assert ticket
    assert reserved(reg, START + DAY, full=True) is None
    reg = roundtrip(reg, START)
    assert reg.pending_ticket == ticket
    reg.cancel_fit(ticket, now=START + HOUR, reason="control_requested")
    assert reserved(reg, START + HOUR) is None
    assert reserved(reg, START + DAY, data_end=START) is None
    assert reserved(reg, START + DAY, full=True) is None
    ticket = reserved(reg, START + DAY)
    assert ticket
    reg.rebind("new-generation", PROFILE.profile_id, PROFILE.critical_zones,
               now=START + DAY + HOUR, topology_change="circuit assignment")
    assert reg.pending_ticket is None
    assert reserved(reg, START + DAY + HOUR, full=True)
    reg = roundtrip(reg, START + DAY + HOUR, "new-generation")
    reg.cancel_fit(reg.pending_ticket, now=START + DAY + HOUR, reason="done")
    assert reserved(reg, START + 2 * DAY + HOUR, full=True) is None
    assert reserved(reg, START + 8 * DAY + HOUR, full=True)


@pytest.mark.parametrize("eligible,passes", [(False, True), (True, False)])
def test_bad_fits_do_not_change_active_factors_or_enter_shadow(eligible, passes):
    reg = registry()
    assert admit(reg, START, "rejected-fit", eligible=eligible, passes=passes) is None
    assert reg.active_id == reg.base_id
    assert reg.candidate_id is None
    assert reg.factors == {}
    assert reg.snapshot()["decision"]["event"] == "fit_unqualified"


def test_incremental_fit_closes_its_reservation_without_qualifying_a_candidate():
    reg = registry()
    ticket = reserved(reg, START)
    fit, reports = evidence(START, "version-one")
    with pytest.raises(ValueError, match="only a full evaluation"):
        reg.record_fit(fit, now=START, ticket=ticket, evaluations=reports, active_model_version="thermal-base")
    reg.finish_incremental(ticket, now=START, fit_id=fit["candidate_id"])
    reg = roundtrip(reg, START)
    assert reg.pending_ticket is None
    status = reg.snapshot()
    assert status["candidate_id"] is None
    assert status["active_id"] == reg.base_id
    assert status["decision"]["event"] == "incremental_fit_completed"
    assert status["decision"]["fit_id"] == fit["candidate_id"]
    with pytest.raises(ValueError, match="reserved run"):
        reg.finish_incremental(ticket, now=START, fit_id=fit["candidate_id"])
    ticket = reserved(reg, START + DAY, full=True)
    with pytest.raises(ValueError, match="requires a full evaluation"):
        reg.finish_incremental(ticket, now=START + DAY, fit_id=fit["candidate_id"])
    assert reg.pending_ticket == ticket


def test_rehashed_report_from_wrong_model_or_data_cutoff_cannot_enter_shadow():
    reg = registry()
    ticket = reserved(reg, START, data_end=START - 2 * DAY, full=True)
    fit, reports = evidence(START, "version-one")
    with pytest.raises(ValueError, match="cutoff"):
        reg.record_fit(fit, now=START, ticket=ticket, evaluations=reports, active_model_version="thermal-base")
    assert reg.pending_ticket == ticket

    reg = registry()
    ticket = reserved(reg, START, full=True)
    with pytest.raises(ValueError, match="held-out assessment"):
        reports[0] = sealed("evaluation", {k: v for k, v in reports[0].items() if k != "evaluation_id"}
                            | {"active_model_version": "another-model"})
        reg.record_fit(fit, now=START, ticket=ticket, evaluations=reports, active_model_version="thermal-base")
    assert reg.candidate_id is None


def test_shadow_requires_new_nonoverlapping_preissued_blocks_and_survives_checkpoint():
    reg = registry()
    candidate = admit(reg, START, "version-one")
    reg.observe(at=START, air_c={"office": 20}, usable=True)
    assert not reg.wants_prediction(origin=START, model_id=candidate)
    origin = START + HOUR
    reg.observe(at=origin, air_c={"office": 20}, usable=True)
    expected_band = {"office": {hour: (20, 19.6, 20.4) for hour in HOURS}}
    wrong_band = {"office": {hour: (20, 19, 21) for hour in HOURS}}
    with pytest.raises(ValueError, match="frozen band"):
        reg.issue_prediction(origin=origin, model_id=candidate, forecasts=wrong_band)
    assert reg.issue_prediction(origin=origin, model_id=candidate, forecasts=expected_band)
    reg.observe(at=origin + HOUR, air_c={"office": 20.1}, usable=True)
    reg = roundtrip(reg, origin + HOUR)
    for hour in HOURS[1:]:
        reg.observe(at=origin + int(hour) * HOUR, air_c={"office": 20.1}, usable=True)
    assert reg.snapshot()["shadow_days"] == 1

    with pytest.raises(ValueError, match="current observation"):
        reg.issue_prediction(origin=origin, model_id=candidate, forecasts=expected_band)
    with pytest.raises(ValueError, match="seven independent"):
        reg.promote(candidate, now=origin + 7 * DAY)

    # A clock jump skipped multiple prospective forecasts. There is no credit for those days.
    reg.observe(at=origin + 7 * DAY, air_c={"office": 20}, usable=True)
    measurements(reg, origin + 7 * DAY, candidate)
    assert reg.snapshot()["shadow_days"] == 1
    measurements(reg, origin + 8 * DAY + HOUR, candidate, fault=True)
    assert reg.snapshot()["shadow_days"] == 0


def test_drift_widens_before_fallback_then_rolls_back_to_last_valid_version():
    reg = registry()
    first, first_at = qualify(reg, START, "version-one")
    second, second_at = qualify(reg, first_at + DAY, "version-two", active="version-one")
    assert reg.factors == {"heat": 1.25, "loss": .9}
    for completed in range(1, 6):
        origin = second_at + HOUR + (completed - 1) * (DAY + HOUR)
        measurements(reg, origin, second, error=.9)
        reg = roundtrip(reg, origin + DAY)
        assert reg.band_multiplier == (1 if completed <= 3 else 2)
        assert reg.fallback_required == (completed >= 5)
    assert reg.snapshot()["drift"]["diagnosis"][0]["zone"] == "office"
    assert reg.rollback(now=origin + DAY, reason="reviewed deterioration") == first
    assert not reg.fallback_required and reg.band_multiplier == 1
    assert reg.rollback(now=origin + DAY, reason="rollback to the unqualified physical prior") == reg.base_id
    assert reg.fallback_required and reg.factors == {}
    assert set(reg.snapshot()["approved_ids"]) == {first, second}


def test_current_technical_fault_revokes_the_streak_even_after_seven_passed_days():
    reg = registry()
    candidate = admit(reg, START, "version-one")
    for offset in range(7):
        origin = START + HOUR + offset * (DAY + HOUR)
        measurements(reg, origin, candidate)
    completion = origin + DAY
    assert reg.snapshot()["shadow_days"] == 7
    # A fault can arrive as a second event at the same simulated instant.
    reg.observe(at=completion, air_c={}, usable=False, technical_issue=True)
    assert reg.snapshot()["shadow_days"] == 0
    assert not reg.wants_prediction(origin=completion, model_id=candidate)
    with pytest.raises(ValueError, match="seven independent"):
        reg.promote(candidate, now=completion)


def test_one_outlier_in_three_overlapping_drift_windows_is_counted_once():
    reg = registry()
    candidate, promoted = qualify(reg, START, "version-one")
    for offset, error in enumerate((.1, .1, 8, .1, .1)):
        origin = promoted + HOUR + offset * (DAY + HOUR)
        measurements(reg, origin, candidate, error=error)
        reg = roundtrip(reg, origin + DAY)
        assert reg.band_multiplier == 1
        assert not reg.fallback_required
    assert reg.snapshot()["drift"]["consecutive_warnings"] == 1


def test_history_preserves_eleven_approved_releases_and_incompatible_checkpoint_is_rejected():
    reg = registry()
    ids = []
    at, active = START, "thermal-base"
    for index in range(11):
        model = f"thermal-{index:d}"
        candidate, promoted_at = qualify(reg, at, model, active=active)
        ids.append(candidate)
        at, active = promoted_at + DAY, model
    reg = roundtrip(reg, at)
    assert reg.snapshot()["approved_ids"] == ids
    version = reg.version_record(ids[0])
    assert version["fit"]["candidate_model_version"] == "thermal-0"
    assert {row["role"] for row in version["evaluations"]} == {"end", "reference"}
    assert len(version["shadow"]) == 7
    assert not version["active"] and not version["retired"]
    version["fit"]["multipliers"]["heat"] = 2
    assert reg.version_record(ids[0])["fit"]["multipliers"]["heat"] == 1.25
    assert reg.version_record(ids[-1])["active"]
    state = reg.export()
    state["approved"][0]["shadow"][1]["origin"] = state["approved"][0]["shadow"][0]["origin"]
    with pytest.raises(ValueError, match="publication time"):
        LearningRegistry.restore(state, generation="generation-1", profile=PROFILE.profile_id,
                                 critical_zones=PROFILE.critical_zones, now=at)
    reg.rebind("generation-2", PROFILE.profile_id, PROFILE.critical_zones, now=at)
    assert reg.rollback(now=at, reason="old model cannot cross generations") == reg.base_id
    assert reg.snapshot()["approved_ids"] == ids
    reg = roundtrip(reg, at, "generation-2")
    tampered = deepcopy(reg.export())
    tampered["active"] = ids[-1]
    with pytest.raises(ValueError, match="incompatible"):
        LearningRegistry.restore(tampered, generation="generation-2", profile=PROFILE.profile_id,
                                 critical_zones=PROFILE.critical_zones, now=at)
