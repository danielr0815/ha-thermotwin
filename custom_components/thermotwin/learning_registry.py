"""Model candidates, prospective qualification and rollback for virtual heating."""

from __future__ import annotations

from copy import deepcopy
from datetime import timedelta
from hashlib import sha256
from json import dumps

from .learning_registry_evidence import (
    HORIZONS, REQUIRED_DAYS, TARGET_TOLERANCE, PredictionBlock, binding, fit_evidence, keys, name, number,
    drift_failures,
)
from .observe_quality import utc, utc_text

_DAY = timedelta(days=1)
_WEEK = timedelta(days=7)
_MIN_NEW_SAMPLES = 24
_SHADOW_EXPIRY = timedelta(days=14)
_MAX_DAY_GAP = _DAY + timedelta(hours=1)
_JOURNAL_LIMIT = 128
_STATE_VERSION = 1


def _digest(prefix, data):
    return prefix + "-" + sha256(dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _binding_data(value):
    generation, profile, zones = value
    return {"generation": generation, "profile": profile, "critical_zones": list(zones)}


def _binding_from(data):
    keys(data, ("generation", "profile", "critical_zones"))
    return binding(data["generation"], data["profile"], data["critical_zones"])


def _ticket_id(ticket):
    return _digest("learning-fit", {key: value for key, value in ticket.items() if key != "ticket_id"})


def _candidate_id(ticket, fit_id):
    return _digest("learning-version", {"ticket": ticket["ticket_id"], "fit": fit_id})


def _base_id(bind):
    return _digest("learning-base", _binding_data(bind))


def _version_widths(version):
    return version["fit"]["calibration_k"] if version else {}


def _version_factors(version):
    return version["fit"]["multipliers"].copy() if version else {}


def _learned_parameters(version):
    if version is None:
        return ()  # The unmodified M4 model has no site-trained multipliers.
    fit = version["fit"]
    groups, count = fit.get("learned_parameter_groups"), fit.get("learned_parameter_count")
    if (not isinstance(groups, list) or type(count) is not int
            or any(not isinstance(group, str) or group not in fit["multipliers"] for group in groups)
            or len(set(groups)) != len(groups) or len(groups) != count):
        return None
    return tuple(sorted(groups))


def _check_comparison_complexity(fit, reports, active_version):
    before = _learned_parameters(active_version)
    after = _learned_parameters({"fit": fit})
    active_count = len(before) if before is not None else None
    candidate_count = len(after) if after is not None else None
    inherited = fit.get("previously_learned_parameters")
    if inherited is not None and (before is None or inherited != list(before)):
        raise ValueError("fit complexity differs from its active predecessor")
    for report in reports:
        if "active_comparison" not in report:  # Archived results without a complexity claim remain readable.
            continue
        comparison = report["active_comparison"]
        active = comparison["active_learned_parameters"]
        candidate = comparison["candidate_learned_parameters"]
        matches_candidate = type(candidate) is type(candidate_count) and candidate == candidate_count
        matches_active = active is None or (type(active) is int and active == active_count)
        claims_equivalence = comparison["decision"] == "equivalent_with_fewer_learned_parameters"
        verified_reduction = inherited is not None and active is not None and candidate is not None and candidate < active
        if not (matches_candidate and matches_active) or (claims_equivalence and not verified_reduction):
            raise ValueError("assessment complexity differs from its model provenance")


def _shadow_length(version):
    return max(REQUIRED_DAYS, version["fit"]["profile"]["minimum_shadow_days"])


def _version_limits(version):
    profile = version["fit"]["profile"]
    return dict(zip(HORIZONS, profile["mae_limits_k"], strict=True)), profile["bias_3h_limit_k"]


class LearningRegistry:
    """Own qualified parameters and reserve training away from the measurement loop."""

    def __init__(self, generation: str, profile: str, critical_zones: tuple[str, ...]):
        self._binding = binding(generation, profile, critical_zones)
        self._approved = {}
        self._retired = set()
        self._candidate = None
        self._candidate_days = []
        self._active = self.base_id
        self._pending = {}
        self._drift_days = []
        self._drift_bad = self._drift_good = 0
        self._diagnosis = []
        self._fallback = False
        self._fit_ticket = None
        self._last_run = self._last_full = self._data_end = None
        self._topology_change = None
        self._last_observed = None
        self._last_usable = False
        self._decisions = []

    @property
    def base_id(self):
        return _base_id(self._binding)

    @property
    def active_id(self):
        return self._active

    @property
    def candidate_id(self):
        return self._candidate["id"] if self._candidate else None

    @property
    def band_widths(self):
        return deepcopy(_version_widths(self._approved.get(self._active)))

    @property
    def candidate_band_widths(self):
        return deepcopy(_version_widths(self._candidate))

    @property
    def factors(self):
        return _version_factors(self._approved.get(self._active))

    @property
    def candidate_factors(self):
        return _version_factors(self._candidate)

    @property
    def active_learned_parameters(self):
        """Return proven site-trained parameter names, or None for unknown lineage."""
        return _learned_parameters(self._approved.get(self._active))

    @property
    def band_multiplier(self):
        return 2.0 if self._drift_bad >= 2 or self._fallback else 1.0

    @property
    def fallback_required(self):
        return self._fallback

    def _log(self, at, event, **details):
        self._decisions = (self._decisions + [{"at": utc_text(at), "event": event, **details}])[-_JOURNAL_LIMIT:]

    def _clear_monitor(self):
        self._pending.pop(self._active, None)
        self._drift_days = []
        self._drift_bad = self._drift_good = 0
        self._diagnosis = []

    def _clear_candidate(self):
        self._pending.pop(self.candidate_id, None)
        self._candidate = None
        self._candidate_days = []

    def rebind(self, generation, profile, critical_zones, *, now, topology_change=None):
        """Begin a new generation without losing earlier releases or their decisions."""
        bind, at = binding(generation, profile, critical_zones), utc(now)
        if bind == self._binding:
            if topology_change is not None:
                raise ValueError("a topology change requires a new configuration generation")
            return
        if topology_change is not None:
            topology_change = {"at": utc_text(at), "reason": name(topology_change)}
        if self._fit_ticket:
            self.cancel_fit(self._fit_ticket["ticket_id"], now=at, reason="configuration_changed")
        previous = self._active
        self._clear_monitor()
        self._clear_candidate()
        self._binding = bind
        self._active = self.base_id
        self._fallback = self._fallback or previous in self._approved
        self._data_end = self._last_observed = None
        self._last_usable = False
        self._topology_change = topology_change
        self._log(at, "generation_changed", binding=_binding_data(bind), previous=previous,
                  topology_change=topology_change)

    def reserve_fit(self, *, now, data_end, valid_new_samples, resources_available, control_busy, full=False):
        """Reserve an isolated fit attempt when new data, cadence and resources permit it."""
        at, cutoff = utc(now), utc(data_end)
        if (type(valid_new_samples) is not int or valid_new_samples < 0 or cutoff > at
                or any(type(v) is not bool for v in (resources_available, control_busy, full))):
            raise ValueError("invalid fit scheduler inputs")
        self._expire(at)
        if (not resources_available or control_busy or self._fit_ticket or self._candidate
                or not self._binding[2] or valid_new_samples < _MIN_NEW_SAMPLES):
            return None
        if self._data_end is not None and cutoff - self._data_end < _DAY:
            return None
        topology_bypass = full and self._topology_change is not None
        if not topology_bypass and ((self._last_run is not None and at - self._last_run < _DAY)
                                    or (full and self._last_full is not None and at - self._last_full < _WEEK)):
            return None
        ticket = {"binding": _binding_data(self._binding), "at": utc_text(at), "data_end": utc_text(cutoff),
                  "comparison_id": self._active, "job": "full" if full else "incremental",
                  "valid_new_samples": valid_new_samples,
                  "topology_change": self._topology_change if topology_bypass else None}
        ticket["ticket_id"] = _ticket_id(ticket)
        self._fit_ticket = ticket
        self._last_run = at
        if full:
            self._last_full = at
            self._topology_change = None
        self._data_end = cutoff
        self._log(at, "fit_reserved", ticket_id=ticket["ticket_id"], job=ticket["job"])
        return ticket["ticket_id"]

    def _reserved(self, ticket, now):
        reserved = self._fit_ticket
        if reserved is None or reserved["ticket_id"] != ticket:
            raise ValueError("fit does not match the reserved run")
        if utc(reserved["at"]) > now or self._active != reserved["comparison_id"]:
            raise ValueError("fit reservation is no longer applicable")
        return reserved

    def record_fit(self, report, *, ticket, now, evaluations, active_model_version):
        """Admit only internally generated, provenance-bound, held-out evidence to observation."""
        at = utc(now)
        reserved = self._reserved(ticket, at)
        if reserved["job"] != "full":
            raise ValueError("only a full evaluation can admit a model candidate")
        active_model_version = name(active_model_version)
        active = self._approved.get(self._active)
        if active and active["fit"]["candidate_model_version"] != active_model_version:
            raise ValueError("the comparison model differs from the active release")
        base_model_version = active["fit"]["base_model_version"] if active else active_model_version
        fit, reports = deepcopy(report), deepcopy(list(evaluations))
        try:
            qualified = fit_evidence(fit, reports, profile=self._binding[1], zones=self._binding[2],
                                     data_end=utc(reserved["data_end"]), active_model_version=active_model_version,
                                     base_model_version=base_model_version)
            _check_comparison_complexity(fit, reports, active)
        except (KeyError, TypeError, AttributeError) as error:
            raise ValueError("invalid learning fit evidence") from error
        version_id = _candidate_id(reserved, fit["candidate_id"])
        self._fit_ticket = None
        if not qualified:
            self._log(at, "fit_unqualified", id=version_id, fit_id=fit["candidate_id"],
                      reasons=fit["reasons"] + [reason for item in reports for reason in item["reasons"]])
            return None
        self._candidate = {"id": version_id, "registered_at": utc_text(at), "ticket": reserved,
                           "fit": fit, "evaluations": reports, "active_model_version": active_model_version}
        self._log(at, "shadow_started", id=version_id, fit_id=fit["candidate_id"])
        return version_id

    def finish_incremental(self, ticket, *, now, fit_id):
        """Close a daily fit without qualifying its parameters for observation or use."""
        at = utc(now)
        reserved = self._reserved(ticket, at)
        if reserved["job"] != "incremental":
            raise ValueError("the reserved fit requires a full evaluation")
        fit_id = name(fit_id)
        self._fit_ticket = None
        self._log(at, "incremental_fit_completed", ticket_id=ticket, fit_id=fit_id)

    def cancel_fit(self, ticket, *, now, reason):
        at, reason = utc(now), name(reason)
        if self._fit_ticket is None or self._fit_ticket["ticket_id"] != ticket:
            raise ValueError("fit does not match the reserved run")
        self._log(at, "fit_discarded", ticket_id=ticket, reason=reason)
        self._fit_ticket = None

    def _expire(self, at):
        # A newly reserved run must not erase the seven prospective days of a valid candidate.
        if self._candidate and at - utc(self._candidate["registered_at"]) >= max(
                _SHADOW_EXPIRY, timedelta(days=_shadow_length(self._candidate) + 7)):
            self._log(at, "shadow_expired", id=self.candidate_id)
            self._clear_candidate()
        for model_id, block in tuple(self._pending.items()):
            if at > block.end + TARGET_TOLERANCE:
                self._settle(model_id, block, at)

    def _last_block(self, model):
        days = self._candidate_days if model == self.candidate_id else self._drift_days
        return days[-1] if days else None

    def issue_prediction(self, *, origin, model_id, forecasts):
        """Capture a forecast generated now, before any of its outcome measurements."""
        at = utc(origin)
        if self._last_observed != at:
            raise ValueError("a prediction must use the current observation, before its outcome")
        self._expire(at)
        if not self.wants_prediction(origin=at, model_id=model_id):
            return False
        widths = self.candidate_band_widths if model_id == self.candidate_id else self.band_widths
        block = PredictionBlock.issue_at(model_id, at, forecasts, widths, widths)
        self._pending[model_id] = block
        return True

    def observe(self, *, at, air_c, usable, technical_issue=False):
        """Join due forecast targets to newly arrived server observations without fitting."""
        at = utc(at)
        if (type(usable) is not bool or type(technical_issue) is not bool or not isinstance(air_c, dict)):
            raise ValueError("invalid learning observation")
        if self._last_observed is not None and at < self._last_observed:
            return
        if technical_issue and self._candidate_days:
            self._candidate_days.clear()
            self._log(at, "shadow_interrupted", id=self.candidate_id)
        if at == self._last_observed:
            if technical_issue:
                self._last_usable = False
                for block in self._pending.values():
                    block.issue = True
            return
        self._last_observed = at
        self._last_usable = usable and not technical_issue and bool(air_c)
        self._expire(at)
        for model_id, block in tuple(self._pending.items()):
            if block.update(at, air_c, usable, technical_issue):
                self._settle(model_id, block, at)

    def _settle(self, model_id, block, at):
        self._pending.pop(model_id)
        if model_id == self.candidate_id:
            last = self._last_block(model_id)
            if last and block.origin - last.origin > _MAX_DAY_GAP:
                self._candidate_days.clear()
            if block.passed(*_version_limits(self._candidate)):
                self._candidate_days = (self._candidate_days + [block])[-_shadow_length(self._candidate):]
            else:
                self._candidate_days.clear()
                self._log(at, "shadow_day_unqualified", id=model_id, origin=utc_text(block.origin))
            return
        errors = block.errors()
        if errors is None:
            self._drift_days.clear()
            self._drift_good = 0
            if self._drift_bad < 2:
                self._drift_bad, self._diagnosis = 0, []
            return
        if self._drift_days and block.origin - self._drift_days[-1].origin > _MAX_DAY_GAP:
            self._drift_days.clear()
            self._drift_good = 0
            if self._drift_bad < 2:
                self._drift_bad, self._diagnosis = 0, []
        self._drift_days = (self._drift_days + [block])[-3:]
        if len(self._drift_days) < 3:
            return
        version = self._approved[model_id]
        reference = next(report for report in version["evaluations"] if report["role"] == "reference")
        thresholds = (*_version_limits(version), reference["metrics"]["regular_rooms"])
        rolling = drift_failures([day.errors() for day in self._drift_days], *thresholds)
        # A rolling window can retain an outlier for several days. Escalation
        # needs a new, independent breach each time it advances.
        fresh = {row["zone"] for row in drift_failures([errors], *thresholds)}
        failures = [row for row in rolling if row["zone"] in fresh]
        if failures:
            self._drift_bad = min(self._drift_bad + 1, 3)
            self._drift_good = 0
            self._diagnosis = failures
            if self._drift_bad >= 2:
                self._log(at, "drift_fallback" if self._drift_bad == 3 else "drift_uncertainty",
                          id=model_id, diagnosis=failures)
            if self._drift_bad == 3:
                self._fallback = True
                self._retired.add(model_id)
        elif not rolling:
            self._drift_good = min(self._drift_good + 1, 3)
            if self._drift_good == 3 or self._drift_bad < 2:
                self._drift_bad = 0
                self._diagnosis = []
        else:
            self._drift_good = 0

    def promote(self, candidate_id, *, now):
        at = utc(now)
        self._expire(at)
        candidate = self._candidate
        if (candidate is None or candidate_id != self.candidate_id
                or candidate["ticket"]["comparison_id"] != self._active
                or len(self._candidate_days) < _shadow_length(candidate)
                or not self._candidate_days[-1].end <= at <= self._candidate_days[-1].end + _MAX_DAY_GAP):
            raise ValueError("the candidate lacks seven independent prospective observation days")
        self._clear_monitor()
        self._approved[candidate_id] = candidate | {
            "promoted_at": utc_text(at), "release_reason": "held_out_and_seven_prospective_days",
            "shadow": [block.export() for block in self._candidate_days],
        }
        self._clear_candidate()
        self._active = candidate_id
        self._fallback = False
        self._log(at, "promoted", id=candidate_id)
        return candidate_id

    def rollback(self, *, now, reason):
        at, reason = utc(now), name(reason)
        previous = self._active
        if previous == self.base_id:
            return previous
        if utc(self._approved[previous]["promoted_at"]) > at:
            raise ValueError("rollback predates the active release")
        self._retired.add(previous)
        if self._fit_ticket:
            self.cancel_fit(self._fit_ticket["ticket_id"], now=at, reason="active_model_changed")
        self._clear_monitor()
        self._clear_candidate()
        self._active = next((version_id for version_id, version in reversed(self._approved.items())
                             if version_id not in self._retired
                             and _binding_from(version["ticket"]["binding"]) == self._binding
                             and utc(version["promoted_at"]) <= at), self.base_id)
        self._fallback = self._active == self.base_id
        self._log(at, "rolled_back", id=self._active, previous=previous, reason=reason)
        return self._active

    def snapshot(self):
        return {"binding": _binding_data(self._binding), "base_id": self.base_id, "active_id": self.active_id,
                "active_factors": self.factors, "active_band_widths": self.band_widths,
                "candidate_id": self.candidate_id, "candidate_factors": self.candidate_factors,
                "candidate_band_widths": self.candidate_band_widths, "shadow_days": len(self._candidate_days),
                "band_multiplier": self.band_multiplier, "fallback_required": self._fallback,
                "drift": {"consecutive_warnings": self._drift_bad, "consecutive_recoveries": self._drift_good,
                          "diagnosis": deepcopy(self._diagnosis)},
                "approved_ids": list(self._approved), "decision": deepcopy(self._decisions[-1]) if self._decisions else None}

    def decisions(self):
        return deepcopy(self._decisions)

    def schedule(self):
        return {key: utc_text(value) if value is not None else None
                for key, value in (("data_end", self._data_end), ("last_full", self._last_full))}

    def candidate_reference(self, candidate_id):
        if self._candidate is None or candidate_id != self.candidate_id:
            raise ValueError("Unknown thermal model candidate")
        return deepcopy(self._candidate["fit"]["manifest"]["blocks"]["reference"])

    def version_record(self, version_id):
        version = self._approved.get(version_id)
        if version is None:
            raise ValueError("Unknown released thermal model version")
        return deepcopy(version) | {"retired": version_id in self._retired, "active": version_id == self._active}

    def immutable_evidence(self):
        """Share sealed records across in-memory simulation forks. Export remains detached."""
        records = [*self._approved.values(), self._candidate]
        return {id(row): row for row in records if row is not None}

    def export(self):
        """Export the decisions, immutable provenance and in-flight prospective evidence."""
        def stamp(value):
            return utc_text(value) if value is not None else None

        return deepcopy({
            "version": _STATE_VERSION, "binding": _binding_data(self._binding), "active": self._active,
            "approved": list(self._approved.values()), "retired": sorted(self._retired),
            "candidate": self._candidate, "candidate_days": [block.export() for block in self._candidate_days],
            "pending": [block.export() for block in self._pending.values()],
            "drift_days": [block.export() for block in self._drift_days], "drift_bad": self._drift_bad,
            "drift_good": self._drift_good, "diagnosis": self._diagnosis, "fallback": self._fallback,
            "fit_ticket": self._fit_ticket, "last_run": stamp(self._last_run), "last_full": stamp(self._last_full),
            "data_end": stamp(self._data_end), "last_observed": stamp(self._last_observed),
            "last_usable": self._last_usable,
            "topology_change": self._topology_change, "decisions": self._decisions,
        })

    @property
    def pending_ticket(self):
        return self._fit_ticket["ticket_id"] if self._fit_ticket else None

    def wants_prediction(self, *, origin, model_id):
        """Check eligibility before spending resources to create a long forecast."""
        at = utc(origin)
        if self._last_observed != at or not self._last_usable or model_id in self._pending:
            return False
        if model_id == self.candidate_id and self._candidate:
            eligible_after = utc(self._candidate["registered_at"])
        elif model_id == self._active and model_id in self._approved and not self._fallback:
            eligible_after = utc(self._approved[model_id]["promoted_at"])
        else:
            return False
        last = self._last_block(model_id)
        return at > eligible_after and (last is None or at >= last.end)

    @classmethod
    def restore(cls, data, *, generation, profile, critical_zones, now):
        """Validate all graph links, holdout provenance and prospective outcomes."""
        self = cls(generation, profile, critical_zones)
        at = utc(now)
        try:
            self._restore(deepcopy(data), at)
        except (AttributeError, KeyError, TypeError, OverflowError) as error:
            raise ValueError("invalid learning registry checkpoint") from error
        return self

    def _restore(self, data, now):
        keys(data, self.export())
        if type(data["version"]) is not int or data["version"] != _STATE_VERSION:
            raise ValueError("unsupported learning registry checkpoint")
        if _binding_from(data["binding"]) != self._binding:
            raise ValueError("learning registry does not match the configuration and profile")
        if not isinstance(data["approved"], list):
            raise ValueError("invalid approved model history")
        for version in data["approved"]:
            promoted = utc(version["promoted_at"])
            bind, registered = self._check_version(version, max(now, promoted), approved=True)
            after = self._comparison_time(version, bind, registered)
            shadow_length = _shadow_length(version)
            shadow = self._restore_blocks(
                version["shadow"], widths=_version_widths(version), model=version["id"],
                after=after, now=promoted, size=shadow_length, limits=_version_limits(version),
            )
            if (version["id"] in self._approved or len(shadow) != shadow_length
                    or promoted > shadow[-1].end + _MAX_DAY_GAP):
                raise ValueError("invalid released model observation history")
            self._approved[version["id"]] = version

        if not isinstance(data["retired"], list) or set(data["retired"]) - self._approved.keys():
            raise ValueError("unknown retired model")
        self._retired = set(data["retired"])
        active = data["active"]
        if active != self.base_id:
            if active not in self._approved or _binding_from(self._approved[active]["ticket"]["binding"]) != self._binding:
                raise ValueError("checkpoint active model is incompatible")
            if utc(self._approved[active]["promoted_at"]) > now:
                raise ValueError("active model has a future release date")
        self._active = active
        self._fallback = data["fallback"]
        if type(self._fallback) is not bool or (active != self.base_id and (active in self._retired) != self._fallback):
            raise ValueError("inconsistent fallback checkpoint")
        self._restore_schedule(data, now)
        self._restore_monitoring(data, now)

    @staticmethod
    def _check_ticket(ticket):
        keys(ticket, ("binding", "at", "data_end", "comparison_id", "job", "valid_new_samples",
                      "topology_change", "ticket_id"))
        bind = _binding_from(ticket["binding"])
        at = utc(ticket["at"])
        if (utc(ticket["data_end"]) > at or ticket["job"] not in ("full", "incremental")
                or type(ticket["valid_new_samples"]) is not int or ticket["valid_new_samples"] < _MIN_NEW_SAMPLES
                or not bind[2] or ticket["ticket_id"] != _ticket_id(ticket)):
            raise ValueError("invalid fit reservation")
        name(ticket["comparison_id"])
        change = ticket["topology_change"]
        if change is not None and (ticket["job"] != "full" or not LearningRegistry._check_topology(change, at)):
            raise ValueError("invalid scheduled topology exception")
        return bind, at

    @staticmethod
    def _check_topology(change, now):
        keys(change, ("at", "reason"))
        return utc(change["at"]) <= now and bool(name(change["reason"]))

    def _check_version(self, version, now, *, approved=False):
        fields = {"id", "registered_at", "ticket", "fit", "evaluations", "active_model_version"}
        if approved:
            fields.update(("promoted_at", "release_reason", "shadow"))
        keys(version, fields)
        bind, reserved = self._check_ticket(version["ticket"])
        registered = utc(version["registered_at"])
        comparison = self._approved.get(version["ticket"]["comparison_id"])
        base_model_version = comparison["fit"]["base_model_version"] if comparison else version["active_model_version"]
        if (version["ticket"]["job"] != "full" or not reserved <= registered <= now
                or (approved and (version["release_reason"] != "held_out_and_seven_prospective_days"
                                  or not registered < utc(version["promoted_at"]) <= now))
                or version["id"] != _candidate_id(version["ticket"], version["fit"]["candidate_id"])
                or not fit_evidence(version["fit"], version["evaluations"], profile=bind[1], zones=bind[2],
                                    data_end=utc(version["ticket"]["data_end"]),
                                    active_model_version=name(version["active_model_version"]),
                                    base_model_version=base_model_version)):
            raise ValueError("invalid released model evidence")
        _check_comparison_complexity(version["fit"], version["evaluations"], comparison)
        return bind, registered

    def _comparison_time(self, version, bind, registered):
        comparison = version["ticket"]["comparison_id"]
        if comparison != _base_id(bind):
            previous = self._approved.get(comparison)
            if (previous is None or _binding_from(previous["ticket"]["binding"]) != bind
                    or utc(previous["promoted_at"]) > utc(version["ticket"]["at"])
                    or previous["fit"]["candidate_model_version"] != version["active_model_version"]):
                raise ValueError("invalid comparison against an earlier active model")
        return registered

    def _restore_schedule(self, data, now):
        for label in ("last_run", "last_full", "data_end", "last_observed"):
            value = data[label]
            setattr(self, "_" + label, utc(value) if value is not None else None)
        self._last_usable = data["last_usable"]
        if (type(self._last_usable) is not bool or (self._last_usable and self._last_observed is None)
                or self._last_full is not None and self._last_run is None
                or self._last_observed is not None and self._last_observed > now
                or self._data_end is not None
                and (self._last_run is None or self._data_end > min(self._last_run, now))):
            raise ValueError("invalid learning scheduler time")
        if data["topology_change"] is not None and not self._check_topology(data["topology_change"], now):
            raise ValueError("invalid pending topology change")
        self._topology_change = data["topology_change"]
        self._fit_ticket = data["fit_ticket"]
        if self._fit_ticket is not None:
            bind, reserved = self._check_ticket(self._fit_ticket)
            if (bind != self._binding or self._fit_ticket["comparison_id"] != self._active
                    or reserved != self._last_run or reserved > now
                    or utc(self._fit_ticket["data_end"]) != self._data_end
                    or (self._fit_ticket["job"] == "full" and self._last_full != reserved)):
                raise ValueError("inconsistent pending fit reservation")
        decisions = data["decisions"]
        if not isinstance(decisions, list) or len(decisions) > _JOURNAL_LIMIT:
            raise ValueError("invalid learning decisions")
        for decision in decisions:
            utc(decision["at"])
            name(decision["event"])
        self._decisions = decisions

    def _restore_monitoring(self, data, now):
        self._candidate = data["candidate"]
        if self._candidate:
            bind, registered = self._check_version(self._candidate, now)
            if (bind != self._binding or self._candidate["ticket"]["comparison_id"] != self._active
                    or self._fit_ticket is not None or self.candidate_id in self._approved
                    or utc(self._candidate["ticket"]["data_end"]) != self._data_end):
                raise ValueError("checkpoint candidate is incompatible")
            after = self._comparison_time(self._candidate, bind, registered)
            self._candidate_days = self._restore_blocks(
                data["candidate_days"], widths=self.candidate_band_widths, model=self.candidate_id,
                after=after, now=self._last_observed or now, size=_shadow_length(self._candidate),
                limits=_version_limits(self._candidate),
            )
        elif data["candidate_days"]:
            raise ValueError("shadow evidence has no registered candidate")
        if self._active != self.base_id:
            active_since = utc(self._approved[self._active]["promoted_at"])
            self._drift_days = self._restore_blocks(
                data["drift_days"], widths=self.band_widths, model=self._active,
                after=active_since, now=self._last_observed or now, size=3,
            )
        elif data["drift_days"]:
            raise ValueError("a prior model cannot claim learned drift evidence")
        self._restore_diagnosis(data)
        pending = data["pending"]
        if not isinstance(pending, list) or len(pending) > 2 or (pending and self._last_observed is None):
            raise ValueError("invalid prospective predictions")
        for row in pending:
            model_id = row["model_id"]
            if self._candidate and model_id == self.candidate_id:
                registered, widths = utc(self._candidate["registered_at"]), self.candidate_band_widths
            elif model_id == self._active and model_id in self._approved and not self._fallback:
                registered = utc(self._approved[self._active]["promoted_at"])
                widths = self.band_widths
            else:
                raise ValueError("prediction does not belong to an observed version")
            last = self._last_block(model_id)
            block = PredictionBlock.restore(row, zones=widths, widths=widths, model=model_id,
                                            after=max(registered, last.end) if last else registered,
                                            now=self._last_observed)
            if (block.complete or block.origin <= registered or model_id in self._pending
                    or block.end + TARGET_TOLERANCE < self._last_observed):
                raise ValueError("invalid pending prediction boundaries")
            self._pending[model_id] = block

    def _restore_diagnosis(self, data):
        bad, good = data["drift_bad"], data["drift_good"]
        diagnoses = data["diagnosis"]
        if (type(bad) is not int or not 0 <= bad <= 3 or type(good) is not int or not 0 <= good <= 3
                or (bad == 3 and (not self._fallback or self._active == self.base_id))
                or (self._active != self.base_id and self._fallback and bad != 3)
                or not isinstance(diagnoses, list) or bool(diagnoses) != bool(bad)
                or (self._active == self.base_id and (bad or good))):
            raise ValueError("invalid drift diagnosis")
        for row in diagnoses:
            keys(row, ("zone", "mae_hours", "bias_3h_k"))
            if row["zone"] not in self.band_widths or set(row["mae_hours"]) - set(HORIZONS):
                raise ValueError("drift diagnosis includes an unknown zone or horizon")
            number(row["bias_3h_k"])
        self._drift_bad, self._drift_good, self._diagnosis = bad, good, diagnoses

    @staticmethod
    def _restore_blocks(rows, *, widths, model, after, now, size, limits=None):
        if not isinstance(rows, list) or len(rows) > size:
            raise ValueError("invalid observation block history")
        blocks = []
        for row in rows:
            lower_bound = blocks[-1].end if blocks else after
            block = PredictionBlock.restore(row, zones=widths, widths=widths, model=model, after=lower_bound, now=now)
            if (block.origin <= after or (blocks and block.origin - blocks[-1].origin > _MAX_DAY_GAP)
                    or (limits is not None and not block.passed(*limits))
                    or (limits is None and block.errors() is None)):
                raise ValueError("observation block is not independent qualifying evidence")
            blocks.append(block)
        return blocks
