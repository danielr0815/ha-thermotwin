"""Plan against immutable virtual publications and submit only the next local sequence."""

import asyncio
from copy import deepcopy
from datetime import datetime, timedelta
import logging
from threading import Event
import time
from uuid import uuid4

from homeassistant.exceptions import HomeAssistantError

from .compute import client
from .compute.snapshots import plan_snapshot
from .planning_state import ensure_state, fingerprint
from .runtime import RevisionConflict

_HINT_ACTIONS = {
    "consider_short_ventilation": "Kurz lüften",
    "check_conditions_before_ventilation": "Außenbedingungen vor dem Lüften prüfen",
    "consider_closing_windows": "Fenster wieder schließen",
    "check_particle_sources_and_outdoor_air": "Feinstaubquelle und Außenluft prüfen",
}

_LOGGER = logging.getLogger(__name__)


def _release(sim):
    lab = sim._model_lab
    if not lab or not lab.learning:
        return False
    registry = lab.learning.registry
    return registry.active_id != registry.base_id and not registry.fallback_required and not lab.trial.current


def _context(snapshot):
    local = snapshot["local_control"]
    model = snapshot.get("model_lab") or {}
    learning = model.get("learning") or {}
    return (
        tuple((r["id"], r["target_point_id"], r["target_source_id"], r["target_nominal"],
               r["target_min"], r["target_max"], r["window_mode"], r["room_temperature"] is None)
              for r in snapshot["rooms"]),
        local.get("safety_ready"), local.get("operating_state"), local.get("revision"),
        local.get("state") == "FAULT", model.get("supply_revision"), model.get("revision"),
        learning.get("active_id"), learning.get("fallback_required"),
    )


class PlanningService:
    def __init__(self, runtime):
        self.runtime = runtime
        self.session = uuid4().hex
        self.stopped = False
        self.last = self.ticket = self.worker = self.cancel = self.driver = None
        self.pending = None
        self.last_at = None
        self.runs = 0
        self.requested_at = None
        self.triggers = []
        self.jobs = {}
        self.job_requests = {}
        self.training = None
        self.imports = {}
        self._advance_lock = asyncio.Lock()

    @property
    def enabled(self):
        state = self.runtime._simulation._planning
        return bool(state and state.settings["enabled"])

    def settings_revision(self):
        state = self.runtime._simulation._planning
        return state.revision if state else 0

    async def change(self, action, payload, config_version, *, settings_revision=None):
        def mutate(sim):
            if type(config_version) is not int or config_version != self.runtime.revision:
                raise RevisionConflict("configuration_revision_conflict")
            state = ensure_state(sim)
            if action == "settings":
                if type(settings_revision) is not int or settings_revision != state.revision:
                    raise RevisionConflict("planning_revision_conflict")
                state.configure(sim, payload)
                return
            result.update(state.ingest(sim, payload))
            state.assistance.observe(sim)
        result = {}
        await self.runtime._async_submit(self.runtime._async_change(mutate))
        return result

    async def import_events(self, request_id, events, revision):
        runtime = self.runtime
        if request_id in self.imports or len(self.imports) >= 8:
            raise RevisionConflict("import_busy")
        state = self.imports[request_id] = {"cancelled": False, "committing": False}
        result = {}
        async def change():
            try:
                async with runtime._lock:
                    if state["cancelled"]:
                        raise ValueError("import_cancelled")
                    if runtime.revision != revision:
                        raise RevisionConflict("configuration_revision_conflict")
                    candidate = await runtime._async_candidate(lambda sim: result.update(ensure_state(sim).ingest(sim, events)))
                    if state["cancelled"]:
                        raise ValueError("import_cancelled")
                    if result["accepted"]:
                        state["committing"] = True
                        await runtime._async_commit(candidate, runtime.automatic)
            finally:
                self.imports.pop(request_id, None)
        await runtime._async_submit(change())
        return result

    def cancel_import(self, request_id):
        job = self.imports.get(request_id)
        if not job or job["committing"]:
            raise RevisionConflict("import_finished_or_committing")
        job["cancelled"] = True
        return {"status": "cancelling"}

    async def status(self):
        runtime = self.runtime
        sim = runtime._simulation
        def read():
            state = sim._planning
            if state is None:
                from .planning_state import PlanningState
                state = PlanningState(sim._configuration.timezone)
            observer = getattr(runtime, "observer", None)
            meters = observer.meters.report() if observer and hasattr(observer, "meters") else None
            assistance = deepcopy(state.assistance)
            assistance.observe(sim, refresh_air=True)
            return {"settings": state.settings, "settings_revision": state.revision, "audit": sorted([*sim._audit, *state.audit], key=lambda row: row["at"]),
                    "assistance": assistance.report(sim, meters=meters)}
        report = await runtime.hass.async_add_executor_job(read)
        if sim is not runtime._simulation:
            raise RevisionConflict("snapshot_superseded")
        return report | {"qualified": bool(_release(sim)), "last_plan": self.last, "runs": self.runs,
                         "virtual_only": True, "triggers": list(self.triggers), "publication": runtime.data["publication"]}

    def invalidate(self):
        self.ticket = None
        if self.cancel:
            self.cancel.set()

    def notify(self, old, sim):
        state = sim._planning
        if not state or not state.assistance.air.log:
            return
        before = {item["id"] for item in old._planning.assistance.air.log} if old._planning else set()
        from homeassistant.components.persistent_notification import async_create
        for hint in state.assistance.air.log:
            if (hint["id"] not in before and hint["notification_channel"] == "persistent_notification"
                and sim._now < datetime.fromisoformat(hint["valid_until"])):
                title = "Lüftungshinweis · " + sim._rooms[hint["room"]].name
                action = _HINT_ACTIONS.get(hint["action"], hint["action"].replace("_", " "))
                message = f'{action} · {hint["reason"]} · gültig bis {hint["valid_until"]}'
                async_create(self.runtime.hass, message, title, "thermotwin_" + hint["id"])

    def committed(self, previous, current, previous_revision, previous_settings):
        self.invalidate()
        if self.stopped or not self.enabled or self.runtime._retiring:
            self.pending = None
            return
        now = self.runtime._simulation._seconds
        if previous_settings != self.settings_revision() or previous_revision != self.runtime.revision:
            reason = "configuration_changed"
        elif _context(previous) != _context(current):
            reason = "inputs_changed"
        elif self.requested_at is None or now < self.requested_at or now - self.requested_at >= 300:
            reason = "periodic"
        else:
            return
        self.requested_at, self.pending = now, reason
        self.triggers = [*self.triggers[-63:], {"at_s": now, "reason": reason}]
        self.schedule()

    def schedule(self):
        if (self.pending and not self.stopped and self.enabled and not self.runtime._retiring and
            (self.driver is None or self.driver.done()) and (self.worker is None or self.worker.done())):
            self.driver = self.runtime.hass.async_create_task(self.automatic(), "virtual heat planning")

    async def automatic(self):
        while self.pending and self.enabled and not self.stopped and not self.runtime._retiring:
            if self.worker and not self.worker.done():
                return
            reason, self.pending = self.pending, None
            try:
                result = await self.preview(reason)
                if self.ticket and result["dispatchable"]:
                    await self.apply(result["plan_id"])
                elif self.runtime._simulation is self._planned_source and not result["dispatchable"]:
                    await self._fallback()
            except (ValueError, HomeAssistantError, ArithmeticError):
                _LOGGER.debug("Virtual planning was superseded or unavailable", exc_info=True)

    async def _fallback(self):
        runtime = self.runtime
        sim = runtime._simulation
        control = sim._local_control
        if (not self.enabled or control is None or control.sequence.operating_state != "CONTROL"
            or control.sequence.active or control.sequence.snapshot()["plan"] or sim._model_lab and sim._model_lab.trial.current):
            return
        async def change():
            async with runtime._lock:
                if runtime._simulation is not sim or runtime._retiring:
                    return
                candidate = await runtime._async_candidate(lambda copy: copy.control_action(
                    "mode", {"mode": "FALLBACK"}, installation=control.installation))
                if candidate.controller_outcome == "accepted":
                    await runtime._async_commit(candidate, runtime.automatic)
        await runtime._async_submit(change())

    async def advance(self, seconds):
        runtime = self.runtime
        if type(seconds) is not int or seconds < 0:
            raise ValueError("invalid_elapsed_time")
        async with self._advance_lock:
            while seconds and self.enabled:
                # The local actuator clock never waits for a planning worker or an outstanding result.
                sim = runtime._simulation
                remaining = min(seconds, max(1, 300 - (sim._seconds - (self.requested_at if self.requested_at is not None else sim._seconds))))
                end = sim._now + timedelta(seconds=remaining)
                for room in sim._rooms:
                    changes = sim._resolver.changes(room, sim._now, end)
                    if changes:
                        remaining = min(remaining, max(1, int((changes[0] - sim._now).total_seconds())))
                await runtime._async_change(lambda candidate: candidate.step(remaining))
                seconds -= remaining
            if seconds:
                await runtime._async_change(lambda candidate: candidate.step(seconds))

    async def _solve(self, sim, horizon, deadline, cancel):
        from .planner import planner_input

        def snapshot():
            detached = sim.fork()
            state = detached._planning
            anticipation = state.assistance.forecast_for_planner(detached) if state else None
            inputs = planner_input(detached, horizon_s=horizon, anticipation=anticipation)
            return plan_snapshot(inputs, detached._configuration)

        try:
            return await client.execute(self.runtime.hass, "plan", snapshot, deadline, cancel)
        except (ValueError, ArithmeticError, OSError) as error:
            return {"reason": str(error) if isinstance(error, ValueError) else "compute_unavailable"}

    async def preview(self, trigger="requested"):
        runtime = self.runtime
        if self.stopped or runtime._retiring or self.worker and not self.worker.done():
            raise ValueError("planning_service_busy")
        sim = runtime._simulation
        if runtime._trip_in_progress:
            raise ValueError("safety_trip")
        state = sim._planning
        settings = state.settings if state else {"budget_s": 10, "horizon_h": 48}
        publication = runtime.data["publication"]
        cancel = self.cancel = Event()
        deadline = time.monotonic() + settings["budget_s"]
        horizon = settings["horizon_h"] * 3600
        self.worker = runtime.hass.async_create_task(self._solve(sim, horizon, deadline, cancel), "Isolated heat planning")
        self.worker.add_done_callback(lambda _future: self.schedule())
        try:
            result = await asyncio.shield(self.worker)
        except asyncio.CancelledError:
            cancel.set()
            raise
        if self.stopped or runtime.planning is not self or runtime._simulation is not sim or runtime._retiring or runtime.data["publication"] != publication:
            raise RevisionConflict("snapshot_superseded")
        local = runtime.data["local_control"]
        plan = result.get("first_plan")
        self.ticket = None
        accept_s = min(10, (local.get("profile") or {}).get("acceptance_window_s", 10))
        if plan and (result.get("model_version") != (runtime.data.get("model_lab") or {}).get("model_version")
                     or result.get("horizon_s") != horizon):
            plan = None
            result = {"reason": "compute_invalid_result"}
        if plan:
            # Scope a reproducible solver intent to this particular publication and HA runtime.
            plan_id = "m6-" + fingerprint([self.session, publication, plan["plan_id"]])[:32]
            plan = {**plan, "plan_id": plan_id}
            result["first_plan"] = plan
        else:
            plan_id = uuid4().hex
        dispatchable = bool(plan and _release(sim) and local.get("safety_ready")
                            and local.get("operating_state") == "CONTROL" and local.get("authorized"))
        lead = (result.get("actuator_steps") or [{}])[0]
        self.last = {"actuator_steps": [], "predicted_room_temperatures": {}, "horizon_s": horizon,
                     "model_version": (runtime.data.get("model_lab") or {}).get("model_version"),
                     **result, "plan_id": plan_id, "input_watermark": publication,
                     "generated_at": sim._now.isoformat(),
                     "accepted_before": (sim._now + timedelta(seconds=accept_s)).isoformat(),
                     "cycle_anchor_utc": (sim._epoch + timedelta(seconds=local.get("period_start", sim._seconds))).isoformat(),
                     "config_version": runtime.revision, "trigger": trigger, "dispatchable": dispatchable,
                     "scope": "virtual", "model_qualified": bool(_release(sim)), "reasons": [result["reason"]],
                     "requested_duty": lead.get("requested_duty"), "feasible_duty": lead.get("feasible_duty")}
        if dispatchable:
            self.ticket = (sim, publication, plan, time.monotonic() + accept_s)
        self._planned_source, self.last_at = sim, sim._seconds
        self.runs += 1
        return self.last

    async def apply(self, plan_id):
        runtime = self.runtime
        async def adopt():
            async with runtime._lock:
                ticket = self.ticket
                if ticket is None or ticket[2]["plan_id"] != plan_id:
                    raise RevisionConflict("plan_unknown_or_superseded")
                source, watermark, plan, deadline = ticket
                self.ticket = None
                if (self.stopped or runtime.planning is not self or source is not runtime._simulation or watermark != runtime.data["publication"]
                    or time.monotonic() >= deadline or not _release(source)
                    or source._local_control.sequence.operating_state != "CONTROL"):
                    raise RevisionConflict("plan_expired_or_superseded")
                candidate = await runtime._async_candidate(lambda sim: sim.control_action(
                    "plan", {"plan": plan}, installation=source._local_control.installation))
                if candidate.controller_outcome != "accepted":
                    raise ValueError(candidate.controller_outcome)
                sequence = candidate._local_control.sequence
                candidate._predictive_lease = (sequence.snapshot()["plan"]["execution_until"], sequence.generation)
                await runtime._async_commit(candidate, runtime.automatic, deadline=deadline,
                                            guard=lambda: runtime.planning is self and not self.stopped)
        await runtime._async_submit(adopt())
        return {"plan_id": plan_id, "status": "accepted"}

    def stop(self):
        self.stopped = True
        self.pending = None
        for job in self.imports.values():
            job["cancelled"] = True
        self.invalidate()
