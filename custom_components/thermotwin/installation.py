"""Asynchronous, read-only Recorder commissioning. No service is called here."""

from __future__ import annotations

import asyncio
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from functools import partial
import logging
from threading import Event

from homeassistant.core import callback

from . import installation_store as archive
from . import installation_learning as learning, room_forecast
from .installation_history import SurveyChanged
from .installation_profile import (
    MODEL_VERSION, candidates, fingerprint, merge_selected, prepare_sources, proposal, source_key,
)
from .observe_store import instant, utc_text
from .project_data import project_job

_LOGGER = logging.getLogger(__name__)
BLOCK = timedelta(days=3)
YIELD_SECONDS = 0.25


class SourceChanged(ValueError):
    """The selected training data no longer represent this observer."""


class Installation:
    """One bounded reader and at most one fit for this OBSERVE config entry."""

    def __init__(self, observer):
        self.observer = observer
        self.hass = observer.hass
        self.state = archive.initial()
        self.reader = None
        self.control = asyncio.Lock()
        self.task = None
        self.stop_requested = Event()
        self.closing = False
        from .starter_learning import StarterLearning
        self._active = None
        self.starter = StarterLearning(self)
        from .room_physics_live import PhysicsSurvey
        self.physics = PhysicsSurvey(self) if hasattr(observer, "entry_id") else None

    @staticmethod
    def now():
        return datetime.now(UTC)

    def cutoff(self):
        return self.now().replace(minute=0, second=0, microsecond=0)

    @property
    def store(self):
        return self.observer.store

    async def async_load(self):
        self.state = await project_job(self.hass, archive.load, self.store)
        await self.async_refresh_profile()
        if self.physics:
            await self.physics.load()

    async def async_refresh_profile(self):
        self._active = await project_job(self.hass, self.store.room_forecast_profile)

    @callback
    def started(self, _hass):
        self.starter.schedule()
        if self.state["status"] in archive.RUNNING and not self.closing:
            self._schedule()

    async def async_check_due(self):
        """Called outside the hourly forecast lock. Never displace an operator scan."""
        if getattr(self.observer, "pilot_mode", False):
            return
        if self.physics:
            self.physics.schedule()
        config = self.state["learning"]
        if (not config or self.closing or self.state["status"] not in {"applied", "checked"}
                or self.cutoff() < instant(config["next"])):
            return
        async with self.control:
            if (self.state["learning"] != config or self.closing or self.state["status"] not in {"applied", "checked"}
                    or self.task and not self.task.done()):
                return
            async with self.observer.lock:
                self._require_active()
                await self.async_refresh_profile()
                if (self.state["model"] != MODEL_VERSION or fingerprint(self._active) != config["applied"]
                        or source_key(self._active, self._bindings()) != config["sources"]):
                    await self._phase("stale", reset=True, reason="scope_changed")
                    return
                await self._begin({"confirmed": True}, automatic=True)

    def _schedule(self):
        if self.task and not self.task.done():
            raise ValueError("A Recorder scan is already running")
        if self.closing:
            return
        self.stop_requested.clear()
        self.task = self.hass.async_create_background_task(self._run(), "ThermoTwin Recorder fit")

    async def async_close(self):
        # Never wait for a fit under the observer lock.
        self.closing = True
        self.stop_requested.set()
        if self.physics:
            await self.physics.close()
        await self.starter.close()
        async with self.control:
            if self.task and not self.task.done():
                await asyncio.shield(self.task)

    def _require_active(self):
        if (self.closing or self.observer.closed or self.observer.stop_at
                or self.observer._shadow_diagnostic_paused):
            raise ValueError("Installation unavailable")

    def _bindings(self):
        return list(self.observer.bindings.values())

    def _inputs(self, run):
        if run["identities"] is None:
            return self._bindings(), []
        try:
            profile, created = prepare_sources(self.observer, run["profile"], run["identities"], run["ages"])
        except ValueError as error:
            raise SourceChanged("Signal identity changed") from error
        if profile != run["profile"]:
            raise SourceChanged("Binding changed")
        return [*self._bindings(), *created], created

    def _scope(self, run, bindings):
        if self.reader is None:
            from .installation_history import InstallationHistory

            self.reader = InstallationHistory(self.observer)
        scope = self.reader.scope(run["profile"], bindings, instant(run["cutoff"]))
        if run["scope"] and run["scope"] != fingerprint(scope.identity()):
            raise SourceChanged("Effective Recorder scope changed")
        return scope

    def _assert_current(self, run, active):
        bindings, _ = self._inputs(run)
        if (self.state["model"] != MODEL_VERSION or fingerprint(active) != run["base"]
                or source_key(run["profile"], bindings) != run["sources"]):
            raise SourceChanged("Profile or observation signals changed")
        for b in self.observer.bindings.values():
            if b["signal_id"] in run["profile"]["signal_ids"].values() and not self.observer._is_bound_entity(b):
                raise SourceChanged("Observation identity changed")

    async def _save(self, updated, **options):
        try:
            self.state = await project_job(
                self.hass, partial(archive.checkpoint, self.store, updated, **options),
            )
        except asyncio.CancelledError:
            self.state = await project_job(self.hass, archive.load, self.store)
            raise

    async def _phase(self, status, *, reset=False, hours=None, **changes):
        state = self.state | {"status": status, "run": self.state["run"] | changes}
        await self._save(state, reset=reset, hours=hours)

    async def _run(self):
        try:
            await self._process()
        except InterruptedError:
            if not self.closing:
                await self._phase("paused")
        except (SourceChanged, SurveyChanged):
            await self._phase("stale", reset=True, reason="scope_changed")
        except Exception as error:
            _LOGGER.warning("ThermoTwin commissioning interrupted (%s)", type(error).__name__)
            await self._phase("failed", reason=type(error).__name__)

    def _stopping(self):
        if self.stop_requested.is_set():
            raise InterruptedError

    async def _process(self):
        run = self.state["run"]
        profile, cutoff = run["profile"], instant(run["cutoff"])
        bindings, _ = self._inputs(run)
        self._stopping()
        self._assert_current(run, self._active)
        scope = self._scope(run, bindings)
        scope_id = fingerprint(scope.identity())
        config = self.state["learning"] if run["automatic"] else None
        if config and config["scope"] != scope_id:
            raise SourceChanged("Approved Recorder scope changed")

        def verify():
            self._stopping()
            self._assert_current(run, self._active)
            if self.reader.scope(profile, self._inputs(run)[0], cutoff) != scope:
                raise SourceChanged("Recorder changed")

        if run["inventory"] is None:
            inventory = await self.reader.async_inventory(profile, bindings, cutoff)
            verify()
            if not inventory["start"] or instant(inventory["start"]) >= cutoff:
                await self._phase("empty", inventory=inventory, scope=scope_id, reset=True, reason="no_recorder_hours")
                return
            await self._phase("reading", inventory=inventory, scope=scope_id, cursor=inventory["start"])
        cursor = instant(self.state["run"]["cursor"])
        while cursor < cutoff:
            verify()
            end = min(cutoff, cursor + BLOCK)
            block = await self.reader.async_block(profile, bindings, cursor, end)
            verify()
            totals = deepcopy(self.state["run"]["coverage"])
            for entity, counts in block["signals"].items():
                row = totals.setdefault(entity, {})
                for field, value in counts.items():
                    row[field] = row.get(field, 0) + value
            await self._phase("reading", hours=block["hours"], cursor=utc_text(end), coverage=totals)
            cursor = end
            await asyncio.sleep(YIELD_SECONDS)
        verify()
        # Automatic approvals always recompute from hours, never from imported decisions.
        await self._phase("fitting", **({"fit": {"zones": {}}} if config else {}))
        for key in sorted(profile["zones"]):
            if key in self.state["run"]["fit"]["zones"]:
                continue
            verify()
            result = await project_job(self.hass, archive.fit_zone, self.store, self.state["run"],
                                       key, self.stop_requested.is_set, config)
            verify()
            fit = self.state["run"]["fit"]
            fit = {"zones": fit["zones"] | {key: result["zones"][key] | {"split": result["split"]}}}
            await self._phase("fitting", fit=fit)
            await asyncio.sleep(YIELD_SECONDS)
        verify()
        # A candidate is never published in the background on first commissioning.
        if not config:
            await self._phase("review", reset=True)
            return
        async with self.observer.lock:
            verify()
            self._require_active()
            await self.async_refresh_profile()
            verify()
            now = self.now()
            profile, policy, changed = learning.decide(
                self._active, config, self.state["run"], self._bindings(), now)
            updated = self.state | dict(learning=policy, status="checked")
            if changed:
                proof = deepcopy(self.state["evidence"])
                if proof and proof["sources"] == config["sources"] and proof["applied"] == config["applied"]:
                    for key in changed:
                        outcome = updated["run"]["fit"]["zones"][key]
                        if outcome["models"] == profile["zones"][key]["models"]:
                            proof["zones"][key] = outcome
                        else:
                            # No evidence for this older temperature model in the current comparison.
                            proof["zones"].pop(key, None)
                    proof.update(applied=fingerprint(profile), sources=policy["sources"])
                    updated["evidence"] = proof
                else:
                    updated["evidence"] = None
                updated["previous"] = dict(profile=self._active, applied=fingerprint(profile),
                                           at=utc_text(now), zones=changed)
                await self._commit(updated, profile, [])
            else:
                await self._save(updated, reset=True)

    def assignment(self):
        if not self._active or self._active.get("schema_version") != 2:
            return None
        return source_key(self._active, self._bindings())

    def _view(self):
        run = self.state["run"]
        active = self._active
        previous = self.state["previous"]
        result = dict(revision=self.state["revision"], model=self.state["model"], status=self.state["status"],
                      configured=bool(active), can_scan=bool(active and active.get("schema_version") == 2),
                      can_revert=previous is not None and previous["applied"] == fingerprint(active),
                      busy=bool(self.task and not self.task.done()))
        config = self.state["learning"]
        if config:
            result["learning"] = {k: config[k] for k in ("next", "history", "evidence")}
        if active and active.get("starter"):
            result.update(can_scan=False, starter=self.starter.view())
        if self.physics and result["can_scan"]:
            result["physics"] = self.physics.view()
        if result["can_scan"] and (reader := getattr(self.observer, "habits", None)):
            result["air_learning"] = dict(limit_ppm=self.observer.air_limit() if hasattr(self.observer, "air_limit") else 1500,
                                          busy=bool(reader.task and not reader.task.done()),
                                          through=utc_text(reader.through) if reader.through else None,
                                          zones=len(reader.model), failed=reader.failed)
        if result["can_scan"] or "starter" in result:
            result["assignment"] = self.assignment()
            result["assignments"] = {k: active[k] for k in ("pump", "supply", "outdoor", "fallback_outdoor", "hall", "circuits")}
            if "outdoor_humidity" in active:
                result["assignments"]["outdoor_humidity"] = active["outdoor_humidity"]
            if "pressure_stage" in active:
                result["assignments"]["pressure_stage"] = active["pressure_stage"]
            result["assignments"]["zones"] = {key: {k: zone[k] for k in ("name", "indoor", "indoor_backup", "co2", "windows", "neighbor", "paths", "area_m2", "height_m", "humidity") if k in zone}
                                                 for key, zone in active["zones"].items()}
        if run:
            result.update({k: run[k] for k in ("reason", "cursor", "cutoff", "coverage", "inventory")})
            result["fresh"] = run["base"] == fingerprint(None) or "starter" in result
            result["zones"] = {k: z["name"] for k, z in run["profile"]["zones"].items()}
            result["fit"] = run["fit"]
            if result["status"] == "review":
                try:
                    self._assert_current(run, active)
                    self._scope(run, self._inputs(run)[0])
                except RuntimeError:
                    result.update(status="stale", reason="recorder_unavailable")
                except SourceChanged:
                    result.update(status="stale", reason="scope_changed")
        return deepcopy(result)

    async def _begin(self, payload, *, automatic=False, starter=False):
        if payload.get("confirmed") is not True:
            raise ValueError("Confirm the zone and signal assignments")
        upgrading = self._active and self._active.get("starter") and not starter
        if upgrading:
            if not self.assignment() or payload.get("assignment") != self.assignment() or automatic:
                raise SourceChanged("Review the existing starter assignments first")
            payload = {k: v for k, v in payload.items() if k != "assignment"}
        if self._active is None or upgrading:
            if payload.keys() - {"ages"} != {"proposal", "identities", "confirmed"}:
                raise ValueError("Select heating signals and zones")
            profile = proposal(payload["proposal"], starter=starter)
            offered = {c["entity_id"]: c for c in candidates(self.observer)}
            for entity, kind in room_forecast.required_entities(profile).items():
                if kind not in offered.get(entity, {}).get("roles", ()):
                    raise ValueError("Incompatible or unavailable signal")
            profile, created = prepare_sources(self.observer, profile, payload["identities"], payload.get("ages", {}))
            if upgrading:
                self._verify_upgrade(profile)
            if starter:
                await self._commit(archive.initial() | {"revision": self.state["revision"]}, profile, created)
                return
        else:
            if starter or self._active.get("starter"):
                raise ValueError("A starter profile cannot replace an existing model or be published as a full fit")
            if not automatic:
                if not self.assignment() or payload.get("assignment") != self.assignment():
                    raise SourceChanged("Review the current installation first")
                payload = {k: v for k, v in payload.items() if k != "assignment"}
            if payload.keys() != {"confirmed"} or self._active.get("schema_version") != 2:
                raise ValueError("Use the configured schema 2 profile")
            profile, created = self._active, []
        run = dict(scope=None, automatic=automatic, identities=payload.get("identities"), ages=payload.get("ages", {}),
                   base=fingerprint(self._active), profile=profile, cutoff=utc_text(self.cutoff()),
                   sources=source_key(profile, [*self._bindings(), *created]), inventory=None, cursor=None,
                   coverage={}, fit={"zones": {}}, reason=None)
        await self._save(self.state | dict(model=MODEL_VERSION, status="inventory", run=run), reset=True)
        self._schedule()

    def _verify_upgrade(self, profile):
        """Supplement the same rooms. Never silently move a schedule or valve."""
        previous = self._active

        def topology(p):
            signals = p["signal_ids"]
            return (signals[p["pump"]], {key: (signals[z["indoor"]], {
                k: signals[p["circuits"][k]["valve"]] for k, part in z["paths"].items() if part["own"]
            }) for key, z in p["zones"].items()})

        if topology(previous) != topology(profile):
            raise SourceChanged("Preserve the starter zones, sensors and valve ownership")

    async def _publish(self, action, payload):
        if payload.get("confirmed") is not True:
            raise ValueError("Confirm the passive profile change")
        bindings, created = self._bindings(), []
        if action == "apply":
            run = self.state["run"]
            if (self.state["status"] != "review" or payload.keys() - {"learn"} != {"confirmed", "zones"}
                    or type(payload.get("learn", False)) is not bool):
                raise ValueError("No current scan to review")
            self._assert_current(run, self._active)
            bindings, created = self._inputs(run)
            self._scope(run, bindings)
            selected = payload["zones"]
            upgrading = bool(self._active and self._active.get("starter"))
            if upgrading:
                self._verify_upgrade(run["profile"])
                if not isinstance(selected, list) or set(selected) != self._active["zones"].keys():
                    raise ValueError("A starter upgrade requires a tested model for every existing zone")
            profile = merge_selected(run["profile"], run["fit"], selected, fresh=self._active is None or upgrading)
            if self._active is None or upgrading:
                for key, zone in profile["zones"].items():
                    outcome = run["fit"]["zones"][key]
                    if outcome["shadow"] and all(
                        row["mae_k"] <= row["persistence_mae_k"] for row in outcome["metrics"].values()
                    ):
                        zone["provisional"] = False
            previous = dict(profile=self._active, applied=fingerprint(profile),
                            at=utc_text(self.now()), zones=selected)
            updated = self.state | {"status": "applied", "previous": previous if self._active else None}
            scope = self.reader.scope(profile, bindings, instant(run["cutoff"]))
            zones = {k: run["fit"]["zones"][k] for k in selected}
            updated["evidence"] = dict(
                model=MODEL_VERSION, applied=fingerprint(profile), sources=source_key(profile, bindings),
                scope=fingerprint(scope.identity()), zones=zones,
                gains={k: item for k, item in zones.items() if item["shadow"]})
            if payload.get("learn"):
                updated["learning"] = learning.initial(profile, bindings, fingerprint(scope.identity()),
                                                       selected, self.now())
        else:
            previous = self.state["previous"]
            if (not previous or not previous.get("profile") or payload.keys() != {"confirmed"}
                    or previous["applied"] != fingerprint(self._active)):
                raise SourceChanged("No matching rollback")
            profile = previous["profile"]
            updated = archive.initial() | {"revision": self.state["revision"]}
        await self._commit(updated, profile, created)

    async def _commit(self, updated, profile, created):
        bindings = [*self._bindings(), *created]
        if profile:
            bound = room_forecast.bind_profile(profile, bindings, previous=profile)
            if bound != profile:
                raise SourceChanged("Signal assignments changed")
        created = [b for b in created if b["signal_id"] in profile["signal_ids"].values()]
        try:
            await self._save(updated, publish=True, profile=profile, created=created,
                             expected=fingerprint(self._active), reset=True)
        finally:
            await self.async_refresh_profile()
            if created and profile == self._active:
                for binding in created:
                    self.observer.bindings[binding["signal_id"]] = binding
                    self.observer._attach(binding)
                self.observer.recorder_history.clear()
            self.observer.recorder_history.invalidate_snapshot()
            self.observer._previous_stable = self.observer._diagnostic_previous_stable = None
            await self.observer.comfort.async_load()
        if (profile or {}).get("starter") or self.starter.models:
            self.starter.schedule()
        self.observer._schedule_shadow_diagnostics()

    def pilot_evidence(self):
        """A new fit or an unapproved comparison cannot qualify an old SHADOW gain."""
        active, proof = self._active, self.state["evidence"]
        empty = {"zones": {}, "gains": {}}
        if (not active or active.get("history_rules") or not proof or proof["model"] != MODEL_VERSION
                or proof["applied"] != fingerprint(active)
                or proof["sources"] != source_key(active, self._bindings())):
            return empty
        try:
            self._scope({"profile": active, "cutoff": utc_text(self.cutoff()), "scope": proof["scope"]},
                        self._bindings())
        except (RuntimeError, ValueError):
            return empty
        return {name: {key: item for key, item in proof[name].items() if key in active["zones"]}
                for name in ("zones", "gains")}

    async def async_request(self, action, payload, revision=None):
        async with self.control:
            self._require_active()
            if action == "get":
                return self._view()
            if action == "suggest":
                return self._view() | {"candidates": candidates(self.observer)}
            if action == "pause":
                if self.task and not self.task.done():
                    self.stop_requested.set()
                    await asyncio.shield(self.task)
                return self._view()
            if self.task and not self.task.done():
                raise ValueError("A scan is running")
            if type(revision) is not int or revision != self.state["revision"]:
                raise ValueError("The scan changed. Refresh first.")
            if action == "rehearse":
                from . import room_pilot

                if (payload.keys() != {"limits", "zones", "assignment"} or not isinstance(payload["zones"], list)
                        or not payload["assignment"] or payload["assignment"] != self.assignment()):
                    raise ValueError("Choose zones and enter pilot limits")
                room_pilot.validate_limits(payload["limits"])
                return await self.observer.async_room_forecast(rehearsal=payload)
            async with self.observer.lock:
                self._require_active()
                self._active = await project_job(self.hass, self.store.room_forecast_profile)
                if action == "air_limit":
                    from .room_air_advice import limit
                    if (payload.keys() != {"previous", "ppm"} or self.observer.pilot_mode
                            or self.observer.air_limit() != payload["previous"] or payload["ppm"] is None):
                        raise ValueError("Refresh the passive airing settings")
                    entry = self.hass.config_entries.async_get_entry(self.observer.entry_id)
                    if entry is None:
                        raise ValueError("Missing installation")
                    self.hass.config_entries.async_update_entry(
                        entry, data=dict(entry.data, air_limit_ppm=limit(payload["ppm"])))
                    self.observer._schedule_shadow_diagnostics()
                elif action == "calibration" and self.physics:
                    await self.physics.configure(payload)
                elif action == "relearn_physics" and not payload:
                    if not self.physics or not self.physics.schedule(force=True):
                        raise ValueError("Room comparison unavailable or busy")
                elif action == "relearn_air" and not payload:
                    reader = self.observer.habits
                    before = reader.task
                    reader.schedule(self._active, datetime.now(UTC), rebuild=True)
                    if before is reader.task:
                        raise ValueError("Airing survey unavailable or busy")
                elif action in {"start", "enroll"} and self.state["status"] in {"idle", "applied", "empty"}:
                    if self.state["learning"]:
                        raise ValueError("Stop scheduled learning before a manual scan")
                    await self._begin(payload, starter=action == "enroll")
                elif action == "resume" and self.state["status"] in {"paused", "failed"}:
                    run = self.state["run"]
                    self._assert_current(run, self._active)
                    await self._phase("inventory" if run["inventory"] is None else "reading", reason=None)
                    self._schedule()
                elif action == "stop_learning" and self.state["learning"] and payload == {"confirmed": True}:
                    state = archive.initial() | {"revision": revision, "previous": self.state["previous"],
                                                 "evidence": self.state["evidence"]}
                    await self._save(state, reset=True)
                elif action == "discard":
                    state = archive.initial() | {"revision": revision, "previous": self.state["previous"],
                                                 "evidence": self.state["evidence"]}
                    await self._save(state, reset=True)
                elif action in {"apply", "revert"}:
                    await self._publish(action, payload)
                else:
                    raise ValueError("Unexpected installation action")
                return self._view()
