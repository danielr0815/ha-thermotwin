"""Weekly comparison of passive forecasts. No schedule, gain or actuator edits."""

from copy import deepcopy
from datetime import timedelta

from . import installation_policy as policy
from .installation_profile import fingerprint, source_key
from .observe_store import instant, utc_text

# Leave a complete week of scored target days after the UTC day of release.
INTERVAL = timedelta(days=9)


def initial(profile, bindings, scope, keys, now):
    return dict(applied=fingerprint(profile), sources=source_key(profile, bindings), scope=scope,
                evidence={key: utc_text(now) for key in keys}, next=utc_text(now + INTERVAL),
                alternatives={}, history=[])


def validate(config, status, run):
    if config is None:
        if status == "checked" or (run and run.get("automatic")):
            raise ValueError("Missing learning approval")
        return
    if config.keys() != {"applied", "sources", "scope", "evidence", "next", "alternatives", "history"}:
        raise ValueError("Unknown learning options")
    if (not config["evidence"] or not set(config["evidence"]) <= run["profile"]["zones"].keys()
            or not config["alternatives"].keys() <= config["evidence"].keys()
            or not all(isinstance(config[k], str) and len(config[k]) == 64 for k in ("applied", "sources", "scope"))
            or len(config["history"]) > 32):
        raise ValueError("Invalid training approval")
    due = instant(config["next"])
    if any(instant(end) >= due for end in config["evidence"].values()):
        raise ValueError("Training deadline precedes evidence")
    for key, old in config["alternatives"].items():
        if instant(old["at"]) >= due or old.keys() != {"at", "models"}:
            raise ValueError("Invalid predecessor")
        policy.replace_models(run["profile"], {"zones": {key: old}}, [key])
    if status == "checked" and not run["automatic"]:
        raise ValueError("Missing automatic evaluation")


def previous_check(active, config, key, hours, cancelled):
    if not (old := config["alternatives"].get(key)):
        return None
    original = policy.replace_models(active, {"zones": {key: old}}, [key])
    return policy.rollback(active, dict(profile=original, applied=config["applied"], at=old["at"], zones=[key]),
                           key, hours, cancelled=cancelled)


def decide(active, config, run, bindings, now):
    """Rollback takes precedence over a competing new fit in the same round."""
    report = run["fit"]
    if (fingerprint(active) != config["applied"] or run["base"] != config["applied"]
            or source_key(active, bindings) != config["sources"] or run["scope"] != config["scope"]):
        raise ValueError("The approved scope changed")
    result = policy.consider(active, report, config["evidence"])
    updated = deepcopy(config)
    profile = active
    decisions = {}
    changed = []
    for key in config["evidence"]:
        row = result["zones"][key]
        decisions[key] = row["reason"]
        if row["end"]:
            updated["evidence"][key] = row["end"]
        comparison = report["zones"][key].get("rollback")
        if comparison and comparison["revert"]:
            old = updated["alternatives"].pop(key)
            profile = policy.replace_models(profile, {"zones": {key: old}}, [key])
            decisions[key] = "reverted"
        elif key in result["selected"]:
            profile = policy.replace_models(profile, report, [key])
            updated["alternatives"][key] = dict(models=active["zones"][key]["models"], at=utc_text(now))
        else:
            continue
        changed.append(key)
        updated["evidence"][key] = utc_text(now)
    updated.update(applied=fingerprint(profile), sources=source_key(profile, bindings), next=utc_text(now + INTERVAL))
    entry = dict(at=utc_text(now), cutoff=run["cutoff"], before=config["applied"],
                 after=updated["applied"], decisions=decisions)
    updated["history"] = [*config["history"][-31:], entry]
    return profile, updated, changed
