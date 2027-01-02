"""Atomic private checkpoints for a passive, restartable Recorder fit."""

from __future__ import annotations

import json
from datetime import timedelta

from . import installation_learning, room_forecast
from .installation_profile import MODEL_VERSION, fingerprint, merge_selected, validate_ages
from .observe_store import _json, _mapping, instant, utc_text

RUNNING = {"inventory", "reading", "fitting"}
STATES = RUNNING | {"paused", "failed", "review", "stale", "applied", "checked", "empty", "idle"}
HOUR = timedelta(hours=1)


def _profile(raw):
    if raw is None:
        return
    if not isinstance(raw, dict) or raw.get("schema_version") != 2:
        raise ValueError("Invalid scan profile")
    signal_ids = raw.get("signal_ids")
    normalized = room_forecast.validate_profile(raw)
    if not isinstance(signal_ids, dict) or raw != normalized | {"signal_ids": signal_ids}:
        raise ValueError("Invalid scan profile")
    if not signal_ids.keys() <= room_forecast.required_entities(raw).keys() or any(
        not isinstance(s, str) or not s for s in signal_ids.values()
    ) or len(set(signal_ids.values())) != len(signal_ids):
        raise ValueError("Invalid scan signal references")


def initial():
    return dict(model=MODEL_VERSION, revision=0, status="idle", run=None, previous=None, learning=None, evidence=None)


def _read(db):
    row = db.execute("SELECT data FROM room_installation WHERE singleton=1").fetchone()
    return json.loads(row["data"]) if row else initial()


def _evidence(outcome, cutoff):
    """Missing holdout evidence must not turn a placeholder into an approvable model."""
    from .installation_fit import _LIMITS
    from .room_shadow import HORIZONS
    from .room_thermal import FEATURES

    split = outcome["split"]
    if (outcome["reasons"] or not instant(split["selection_start"]) < instant(split["test_start"]) < cutoff
            or instant(split["end"]) != cutoff):
        raise ValueError("Invalid training split")
    models = [(outcome["models"], outcome["metrics"])]
    if shadow := outcome["shadow"]:
        if outcome["shadow_reasons"] or shadow.keys() != {"baseline", "groups"}:
            raise ValueError("Invalid SHADOW evidence")
        for key, group in shadow["groups"].items():
            data = outcome["groups"][key]
            if (data["reason"] or data["training_days"] != group["training_days"]
                    or data["gain_k_per_h"] != group["gain_k_per_h"]
                    or not group["gain_k_per_h"] > 2 * data["sensitivity_k_per_h"] >= 0
                    or data["training_days"] < 5 or not data["independent_rms_h"] >= 0.05
                    or data["test_days"] < 2):
                raise ValueError("Incomplete valve evidence")
        models.append((shadow["baseline"], outcome["shadow_metrics"]))
    for params, metrics in models:
        if params.keys() != set(HORIZONS) or metrics.keys() != set(HORIZONS):
            raise ValueError("Missing validation horizon")
        for h, row in metrics.items():
            if params[h].keys() != FEATURES:
                raise ValueError("Incomplete model features")
            for phase, (size, days) in zip(("train", "selection", "test"), _LIMITS, strict=True):
                count, observed_days = row[phase], row[phase + "_days"]
                if (type(count) is not int or type(observed_days) is not int or count < size
                        or not days <= observed_days <= count <= 24 * observed_days):
                    raise ValueError("Insufficient independent days")
            for key in ("mae_k", "bias_k", "p90_k", "persistence_mae_k", "selection_mae_k"):
                if type(row[key]) not in (int, float) or (key != "bias_k" and row[key] < 0):
                    raise ValueError("Invalid test evidence")


def _validate(state):
    if (not isinstance(state, dict) or state.keys() != initial().keys() or state["status"] not in STATES
            or type(state["revision"]) is not int or state["revision"] < 0 or not isinstance(state["model"], str)):
        raise ValueError("Invalid installation checkpoint")
    run = state["run"]
    installation_learning.validate(state["learning"], state["status"], run)
    if proof := state["evidence"]:
        if (proof.keys() != {"model", "applied", "sources", "scope", "zones", "gains"}
                or not isinstance(proof["gains"], dict) or not isinstance(proof["zones"], dict)):
            raise ValueError("Invalid pilot evidence")
        for item in [*proof["zones"].values(), *proof["gains"].values()]:
            if item["status"] != "tested":
                raise ValueError("Unverified pilot evidence")
            _evidence(item, instant(item["split"]["end"]))
    if state["previous"] is not None:
        previous = state["previous"]
        if not isinstance(previous, dict) or previous.keys() != {"profile", "applied", "at", "zones"}:
            raise ValueError("Invalid previous profile")
        if (not previous["profile"] or not isinstance(previous["zones"], list) or not previous["zones"]
                or not isinstance(previous["applied"], str)
                or not set(previous["zones"]) <= previous["profile"]["zones"].keys()):
            raise ValueError("Invalid rollback target")
        _profile(previous["profile"])
        instant(previous["at"])
    if run is None:
        if state["status"] != "idle":
            raise ValueError("Missing installation run")
        return
    if not isinstance(run, dict) or run.keys() != {
        "automatic", "profile", "base", "ages", "identities", "scope", "sources", "cutoff", "inventory", "cursor", "coverage", "fit", "reason",
    } or not run["profile"]:
        raise ValueError("Invalid scan configuration")
    if type(run["automatic"]) is not bool:
        raise ValueError("Invalid training mode")
    _profile(run["profile"])
    validate_ages(run["profile"], run["ages"])
    if run["identities"] is not None and (
        not isinstance(run["identities"], dict) or run["identities"].keys() != run["profile"]["signal_ids"].keys()
        or any(not isinstance(key, str) or not key for key in run["identities"].values())
    ):
        raise ValueError("Invalid proposal identities")
    if run["inventory"] is not None and not run["scope"]:
        raise ValueError("Missing Recorder scope")
    cutoff = instant(run["cutoff"])
    if cutoff.minute or cutoff.second or cutoff.microsecond:
        raise ValueError("Training cutoff is not an hourly boundary")
    if run["cursor"] and instant(run["cursor"]) > cutoff:
        raise ValueError("Training cursor exceeds cutoff")
    if state["status"] in {"review", "applied", "checked"}:
        outcomes = run["fit"]["zones"]
        if outcomes.keys() != run["profile"]["zones"].keys():
            raise ValueError("Inconsistent trained zones")
        for key, outcome in outcomes.items():
            if outcome["status"] == "tested":
                _evidence(outcome, cutoff)
                merge_selected(run["profile"], run["fit"], [key], fresh=False)
            elif outcome["status"] != "insufficient":
                raise ValueError("Invalid training evidence")
    _json(state)


def validate_archive(store):
    """Reject inconsistent checkpoints before the archive can become a project."""
    with store._connection() as db:
        state = _read(db)
        try:
            _validate(state)
            previous = state["previous"]
            if previous:
                row = db.execute("SELECT data FROM room_forecast_config WHERE singleton=1").fetchone()
                active = json.loads(row["data"]) if row else None
                if (fingerprint(active) == previous["applied"]
                        and (not active or previous["profile"]["zones"].keys() != active["zones"].keys())):
                    raise ValueError("Rollback targets another installation")
            cursor = None
            for key, value in db.execute("SELECT start, data FROM room_training_blocks ORDER BY start"):
                if state["status"] not in RUNNING | {"paused", "failed"}:
                    raise ValueError("Unexpected temporary training rows")
                rows = json.loads(value)
                if cursor is None:
                    cursor = instant(state["run"]["inventory"]["start"])
                if not rows or key != utc_text(cursor):
                    raise ValueError("Unordered training blocks")
                for row in rows:
                    keys = {"start", "zones", "duties"}
                    if state["run"]["profile"].get("history_rules"):
                        keys.add("comparison")
                        comparison = row["comparison"]
                        if (set(comparison) != {"zones", "duties"}
                                or comparison["zones"].keys() != row["zones"].keys()
                                or comparison["duties"].keys() != row["duties"].keys()):
                            raise ValueError("Invalid comparison data")
                    if (instant(row["start"]) != cursor or set(row) != keys
                            or row["zones"].keys() != state["run"]["profile"]["zones"].keys()):
                        raise ValueError("Inconsistent training data")
                    cursor += HOUR
            run = state["run"]
            if run and run["inventory"] and state["status"] in RUNNING | {"paused", "failed"}:
                if cursor is None:
                    cursor = instant(run["inventory"]["start"])
            if cursor is not None and cursor != instant(run["cursor"]):
                raise ValueError("Incomplete training checkpoint")
        except (KeyError, AttributeError, TypeError, OverflowError) as error:
            raise ValueError("Invalid installation snapshot") from error


def load(store):
    with store._connection() as db:
        state = _read(db)
        _validate(state)
        return state


def checkpoint(store, candidate, *, reset=False, hours=None, publish=False, profile=None, expected=None, created=()):
    """Commit cursor and features or the active and previous model in one transaction."""
    state = candidate | {"revision": candidate["revision"] + 1}
    _validate(state)
    with store._connection(write=True) as db:
        old = _read(db)
        if old["revision"] != candidate["revision"]:
            raise ValueError("Installation revision changed")
        if publish:
            row = db.execute("SELECT data FROM room_forecast_config WHERE singleton=1").fetchone()
            if fingerprint(json.loads(row["data"]) if row else None) != expected:
                raise ValueError("Active model changed")
            _profile(profile)
            for binding in created:
                item = _mapping(binding)
                item["effective_from"] = None
                if db.execute("SELECT 1 FROM mappings WHERE source=? AND signal_id=?",
                              (item["source"], item["signal_id"])).fetchone():
                    raise ValueError("Binding has changed")
                store._save_mapping(db, item)
            from .comfort import initial as align_programs

            saved = db.execute("SELECT data FROM room_comfort WHERE singleton=1").fetchone()
            if saved:
                programs = json.loads(saved["data"])
                aligned = align_programs(profile, programs["timezone"], programs)
                removed = programs["config"]["zones"].keys() - aligned["config"]["zones"].keys()
                current = json.loads(row["data"]) if row else {}
                removed |= {key for key, zone in current.get("zones", {}).items()
                            if "shadow" in zone and "shadow" not in profile["zones"].get(key, {})
                              and not profile.get("starter")}
                removed &= programs["config"]["zones"].keys()
                if any(programs["config"]["zones"][key]["points"] for key in removed):
                    raise ValueError("Rollback would remove personal schedules")
            store.replace_profile(db, profile)
        if reset:
            db.execute("DELETE FROM room_training_blocks")
        if hours is not None:
            start = instant(old["run"]["cursor"])
            if not hours or any(instant(h["start"]) != start + i * HOUR for i, h in enumerate(hours)):
                raise ValueError("Training hours must be consecutive")
            if start + len(hours) * HOUR != instant(state["run"]["cursor"]):
                raise ValueError("Training checkpoint has missing hours")
            frames = [{k: h[k] for k in ("start", "zones", "duties", "comparison") if k in h} for h in hours]
            db.execute("INSERT INTO room_training_blocks VALUES (?, ?)", (utc_text(start), _json(frames)))
        db.execute("INSERT OR REPLACE INTO room_installation VALUES (1, ?)", (_json(state),))
    return state


def fit_zone(store, run, key, cancelled, learning=None):
    """Page one zone at a time. Never hold a SQLite transaction while fitting."""
    from .installation_fit import fit

    profile = run["profile"]
    zone = profile["zones"][key]
    hours, comparisons = [], []
    cursor = instant(run["inventory"]["start"])
    with store._connection() as db:
        for record in db.execute("SELECT data FROM room_training_blocks ORDER BY start"):
            if cancelled():
                raise InterruptedError
            for hour in json.loads(record[0]):
                if instant(hour["start"]) != cursor:
                    raise ValueError("Training block missing")
                hour["zones"] = {key: hour["zones"][key]}
                if profile.get("history_rules"):
                    other = hour.pop("comparison")
                    comparisons.append(dict(start=hour["start"], duties=other["duties"],
                                            zones={key: other["zones"][key]}))
                hours.append(hour)
                cursor += HOUR
    if cursor != instant(run["cutoff"]):
        raise ValueError("Missing training tail")
    after = learning["evidence"].get(key) if learning else None
    result = fit(profile | {"zones": {key: zone}}, hours, cancelled=cancelled,
                 test_after=instant(after) if after else None)
    if comparisons:
        check = fit(profile | {"zones": {key: zone}}, comparisons, cancelled=cancelled,
                    test_after=instant(after) if after else None)
        diagnostic = check["zones"][key]
        result["zones"][key]["statistics_fit"] = {
            "split": check["split"],
            **{k: diagnostic[k] for k in ("hours", "heating_days", "metrics", "cooling", "status")
               if k in diagnostic},
        }
    if after:
        result["zones"][key]["rollback"] = installation_learning.previous_check(
            profile, learning, key, hours, cancelled)
    return result
