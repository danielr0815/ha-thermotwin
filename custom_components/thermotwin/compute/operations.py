"""Pure operations exposed to compute workers."""
from ..model_identification import ParameterPrior
from .protocol import ComputeError
from .snapshots import restore_manifest, restore_model, restore_plan


def evaluate_fit(base, active_model, manifest, *, priors, active_parameters, actuator_profile, full, cancel=None):
    from ..learning_evaluation import evaluate_candidate, fit_candidate

    active_complexity = len(active_parameters) if active_parameters is not None else None
    fit = fit_candidate(base, manifest.profile, manifest.training, manifest.selection,
                        manifest=manifest, priors=priors, previously_learned_parameters=active_parameters,
                        actuator_profile=actuator_profile, cancel=cancel)
    return fit.as_dict(), [evaluate_candidate(fit, active_model, manifest.profile, block, cancel=cancel,
                                              active_complexity=active_complexity)
                           for block in ((manifest.end, manifest.reference) if full else ())]


def execute(operation, data, remaining):
    if operation == "plan":
        from ..planner import plan_heat

        source = restore_plan(data)
        # Reserve time for serialization and transport. Only the planner can
        # publish a fully checked result from a search interrupted by its budget.
        budget = remaining() - 0.125
        if budget <= 0:
            raise ComputeError("time_limit")
        return plan_heat(source, budget_s=budget).to_dict()
    if operation == "reference":
        from ..learning_reference import run_reference

        if data:
            raise ComputeError("compute_invalid_job")
        return run_reference()
    if type(data["full"]) is not bool:
        raise ComputeError("compute_invalid_job")
    evidence, comparisons = evaluate_fit(
        restore_model(data["base"]), restore_model(data["active_model"]), restore_manifest(data),
        priors={key: ParameterPrior(**prior) for key, prior in data["priors"].items()},
        active_parameters=data["active_parameters"], actuator_profile=data["actuator_profile"], full=data["full"],
    )
    return {"evidence": evidence, "comparisons": comparisons}


def evaluation_summary(fit, comparisons):
    keys = ("candidate_id", "manifest_id", "profile_id", "multipliers", "eligible", "reasons", "parameter_groups",
            "learned_parameter_groups", "learned_parameter_count", "selection_simplification")
    return {"fit": {k: fit[k] for k in keys if k in fit},
            "comparisons": [{k: report[k] for k in ("role", "passed", "reasons", "weighted_excited_mae_k", "relative_baseline_improvement",
                        "metrics", "band_goal_status", "band_coverage_basis", "block", "block_id", "independent_24h_blocks", "source_status",
                        "usable_days", "active_comparison", "active_improvement_k") if k in report}
                            for report in comparisons]}
