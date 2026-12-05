"""AT-15 constrained fit, independent test truths and identifiable groups."""
from datetime import UTC, datetime, timedelta

import pytest

from custom_components.thermotwin.model_identification import (
    ExcitationSample,
    ParameterPrior,
    fit_group_effects,
    resolve_priors,
    synthetic_identification_report,
)


def test_m4_identification_two_separate_virtual_plants_and_structure():
    report = synthetic_identification_report()
    assert report["origin"] == "synthetic"
    assert set(report["plants"]) == {"single_room", "coupled_rooms"}
    for plant in report["plants"].values():
        fit = plant["fit"]
        assert fit["candidate_model_version"] != fit["model_version"]
        assert fit["relative_multipliers"] == pytest.approx(plant["truth"], abs=1e-5)
        assert fit["training_end"] < fit["validation_start"]
        assert fit["validation"]["mae_k"] < .00001
        independent = plant["independent_dynamics"]["fit"]
        assert 0.02 < independent["validation"]["mae_k"] < .2
        assert independent["validation"]["mae_k"] < independent["reference_validation"]["mae_k"]
        assert independent["candidate_kind"] == "offline_restricted_multipliers"
    uncoupled = report["independent_groups"]["groups"]
    assert uncoupled["circuit_a"]["class"] == "identifiable"
    assert uncoupled["circuit_a"]["candidate"] == pytest.approx(.17)
    assert uncoupled["circuit_b"]["candidate"] == pytest.approx(.22)
    coupled = report["coupled_groups"]["groups"]
    assert coupled["circuit_a"]["class"] == coupled["circuit_b"]["class"] == "not_identifiable"
    assert coupled["circuit_a"]["candidate"] is coupled["circuit_b"]["candidate"] is None
    assert coupled["circuit_a"]["correlations"]["circuit_b"] == 1
    assert coupled["joint:circuit_a+circuit_b"]["class"] == "weakly_identifiable"
    assert coupled["joint:circuit_a+circuit_b"]["candidate"] == pytest.approx(.39)
    assert report["coupled_groups"]["energy_scale"] == "relative_temperature_effect_only"
    assert report["structure"]["beneficial"]["decision"] == "proposal"
    assert report["structure"]["unnecessary"]["decision"] == "retain_reference"


def test_m4_identification_prior_preserved_at_fit_against_conflicting_data():
    generic = {"alpha": ParameterPrior(.1, 0, 3)}
    measured = {"alpha": ParameterPrior(.5, .3, .7, "measured")}
    configured = {"alpha": ParameterPrior(.2, .2, .2, "user-fixed", fixed=True)}
    assert resolve_priors(generic, measured)["alpha"] == measured["alpha"]
    resolved = resolve_priors(generic, measured, configured)
    assert resolved["alpha"] == configured["alpha"]
    start = datetime(2026, 1, 1, tzinfo=UTC)
    series = [ExcitationSample(start + timedelta(minutes=i), float(i % 2), {"alpha": float(i % 2)}, {"alpha": 10.})
              for i in range(10)]
    result = fit_group_effects(series, priors=resolved)
    assert result["groups"]["alpha"]["candidate"] == .2
    assert result["groups"]["alpha"]["prior"]["source"] == "user-fixed"
    assert result["groups"]["alpha"]["fixed_or_fitted"] == "fixed"
    assert result["training_rmse_k"] > .5


def test_m4_additive_aliases_have_no_individual_candidate_and_spare_axis_is_identified():
    start = datetime(2026, 1, 1, tzinfo=UTC)
    rows = []
    for i in range(32):
        a = .05 + .3 * bool(i & 1)
        b = .1 + .2 * bool(i & 2)
        c = a + b
        d = .1 + .4 * bool(i & 4) + .25 * a
        flows = {"a": a, "b": b, "c": c, "d": d}
        response = .13 * a + .27 * b + .55 * c + .7 * d
        rows.append(ExcitationSample(start + timedelta(minutes=i), response, flows, dict.fromkeys(flows, 10.)))
    aliased = fit_group_effects(rows)
    assert aliased["rank"] == 3
    assert aliased["residual_basis"] == "orthogonal_to_unresolved_regressors"
    for key in ("a", "b", "c"):
        alias = aliased["groups"][key]
        assert alias["class"] == "not_identifiable"
        assert not alias["independent_excitation"]
        assert alias["independent_rank_contribution"] == 0
        assert alias["candidate"] is None
    d = aliased["groups"]["d"]
    assert d["independent_rank_contribution"] == 1
    assert d["class"] == "identifiable"
    assert d["candidate"] == pytest.approx(.7, abs=1e-6)

    fixed = fit_group_effects(rows, priors={"c": ParameterPrior(.55, .55, .55, "reference", fixed=True)})
    assert fixed["rank"] == 3
    assert fixed["residual_basis"] == "full_response"
    assert fixed["groups"]["c"]["fixed_or_fitted"] == "fixed"
    for key, expected in (("a", .13), ("b", .27), ("d", .7)):
        assert fixed["groups"][key]["class"] == "identifiable"
        assert fixed["groups"][key]["candidate"] == pytest.approx(expected, abs=1e-6)
