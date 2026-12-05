"""Durable, installation-local settings and receipts for simulated planning."""

from copy import deepcopy
from datetime import datetime, timedelta
from hashlib import sha256
import json
import re


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,128}", value):
        raise ValueError("invalid_identifier")
    return value


def utc_timestamp(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|\+00:00)", value
    ):
        raise ValueError("explicit_utc_timestamp_required")
    instant = datetime.fromisoformat(value)
    if instant.utcoffset() != timedelta(0):
        raise ValueError("explicit_utc_timestamp_required")
    return instant


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


class PlanningState:
    def __init__(self, timezone):
        from .anticipation_runtime import PlanningAssistance
        self.assistance = PlanningAssistance(timezone)
        self.settings = {"enabled": False, "horizon_h": 48, "budget_s": 10}
        self.revision = 0
        self.receipts = {}
        self.audit = ()

    def __deepcopy__(self, memo):
        result = type(self).__new__(type(self))
        result.assistance = deepcopy(self.assistance, memo)
        # Replaced wholesale, including when a batch of observations is accepted.
        result.settings, result.receipts, result.audit = self.settings, self.receipts, self.audit
        result.revision = self.revision
        return result

    def record(self, at, action, previous, current):
        self.audit = (*self.audit[-99:], {"at": at.isoformat(), "action": action,
                                          "previous": previous, "current": current})

    def configure(self, sim, patch):
        if not isinstance(patch, dict) or not patch or patch.keys() - {*self.settings, "assistance"}:
            raise ValueError("invalid_planning_settings")
        settings = self.settings | {k: v for k, v in patch.items() if k != "assistance"}
        if (type(settings["enabled"]) is not bool or type(settings["horizon_h"]) is not int
            or settings["horizon_h"] not in (24, 48, 72) or type(settings["budget_s"]) is not int
            or not 1 <= settings["budget_s"] <= 20):
            raise ValueError("invalid_planning_settings")
        if "assistance" in patch:
            self.assistance.configure(patch["assistance"])
            self.assistance.observe(sim, refresh_air=True)
        self.record(sim._now, "planning_settings", self.settings, settings)
        self.settings = settings
        sim.arm_planning_fallback()
        self.revision += 1

    def ingest(self, sim, events):
        if not isinstance(events, list) or not 1 <= len(events) <= 256:
            raise ValueError("invalid_event_batch")
        added = {}
        for event in events:
            if not isinstance(event, dict) or event.keys() - {"device_id"} != {
                "event_id", "at", "room", "kind", "value", "unit", "origin"
            } or event["origin"] != "synthetic":
                raise ValueError("invalid_synthetic_event")
            key = identifier(event["event_id"])
            at = utc_timestamp(event["at"])
            if event["room"] not in (*sim._rooms, "outdoor") or at > sim._now:
                raise ValueError("unknown_room_or_future_event")
            normalized = {**event, "at": at.isoformat()}
            digest = fingerprint(normalized)
            previous = added.get(key, self.receipts.get(key))
            if previous is not None:
                if previous != digest:
                    raise ValueError("event_id_conflict")
                continue
            if at != sim._now:
                raise ValueError("observation_at_current_virtual_time_required")
            if len(self.receipts) + len(added) >= 65536:
                raise ValueError("observation_journal_full")
            self.assistance.event(normalized)
            added[key] = digest
        if added:
            self.receipts = self.receipts | added
            self.assistance.observe(sim, refresh_air=True)
        return {"accepted": len(added), "duplicates": len(events) - len(added),
                "accepted_ids": list(added), "rejected_ids": []}

    def export(self):
        return {"schema": 1, "revision": self.revision, "settings": self.settings,
                "receipts": self.receipts, "audit": list(self.audit), "assistance": self.assistance.export()}

    @classmethod
    def restore(cls, sim, data):
        if not isinstance(data, dict) or data.keys() != {
            "schema", "revision", "settings", "receipts", "audit", "assistance"
        } or data["schema"] != 1:
            raise ValueError("invalid_planning_checkpoint")
        self = cls(sim._configuration.timezone)
        self.configure(sim, data["settings"])
        if (type(data["revision"]) is not int or data["revision"] < 0 or not isinstance(data["receipts"], dict)
            or len(data["receipts"]) > 65536 or not isinstance(data["audit"], list) or len(data["audit"]) > 100):
            raise ValueError("invalid_planning_checkpoint")
        for key, digest in data["receipts"].items():
            identifier(key)
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError("invalid_observation_receipt")
        self.revision, self.receipts, self.audit = data["revision"], data["receipts"], tuple(data["audit"])
        self.assistance = type(self.assistance).restore(data["assistance"])
        return self


def ensure_state(sim):
    if sim._planning is None:
        sim._planning = PlanningState(sim._configuration.timezone)
        sim._planning.assistance.observe(sim)
    return sim._planning
