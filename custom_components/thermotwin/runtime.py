"""Drive the simulation with Home Assistant's event loop and local storage."""

import asyncio
import json
import logging
import sqlite3
import time
from collections.abc import Callable, Coroutine
from copy import deepcopy
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

from homeassistant.core import CALLBACK_TYPE, CoreState, Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, Unauthorized
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util.file import WriteError, write_utf8_file_atomic

from .const import DOMAIN, MINUTE
from .project_checkpoint import decode_checkpoint, envelope, read_checkpoint
from .project_data import ProjectData, Retention, project_job, trim_decisions, trim_live_decisions
from .project_maintenance import diagnostics, maintain
from .simulation import Simulation

_LOGGER = logging.getLogger(__name__)
AUTO_INTERVAL = timedelta(seconds=1)
# Fixed cadence leaves room for a bounded M6 solve and never waits on its executor.
PLANNING_AUTO_INTERVAL = timedelta(seconds=25)
PLAN_TIMEOUT_S = 10


class RevisionConflict(ValueError):
    """Another editor has already saved a newer revision."""


def _installation_fields(config: dict) -> dict:
    """Only program definitions, assignments and exceptions are resident settings."""
    if not isinstance(config.get("rooms"), list) or not all(
        isinstance(r, dict) for r in config["rooms"]
    ):
        raise ValueError("Invalid rooms")
    fixed = {k: v for k, v in config.items() if k not in ("programs", "overrides", "rooms")}
    fixed["rooms"] = [
        {k: v for k, v in room.items() if k != "program_id"} for room in config["rooms"]
    ]
    return fixed


class SimulationCheckpoint:
    """Keep write failures visible to the caller before publishing new states."""

    def __init__(self, hass: HomeAssistant, entry_id: str, *, project: ProjectData | None = None) -> None:
        self._hass = hass
        self.entry_id = entry_id
        self._key = f"{DOMAIN}.{entry_id}"
        self.project = project or ProjectData(Path(hass.config.path(".storage")), entry_id)
        self._path = project.checkpoint if project else self.project.legacy_checkpoint
        self._trip_path = self._path.with_suffix(".trip-" + entry_id)
        self.policy = Retention()

    def _load(self) -> dict[str, Any] | None:
        try:
            self.policy = self.project.policy()
        except (OSError, ValueError, TypeError):
            _LOGGER.warning("The heating retention policy could not be read")
        try:
            path = self._trip_path if self._trip_path.exists() else self._path
            return read_checkpoint(path, self._key)
        except FileNotFoundError:
            return None

    async def async_load(self) -> dict[str, Any] | None:
        return await self._hass.async_add_executor_job(self._load)

    def _save(self, data: dict[str, Any]) -> None:
        self._write_file(self._path, data)

    def _write_file(self, path, data, *, policy=None):
        # Preserve the envelope of existing HA Store checkpoints.
        trim_decisions(data["simulation"], policy or self.policy)
        checkpoint = envelope(self._key, data)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        write_utf8_file_atomic(str(path), json.dumps(checkpoint, allow_nan=False), private=True)

    def _trim_stored_decisions(self, policy):
        # A pending trip owns the restart state. Preserve each file's own
        # safety data and outbox, changing only its expired decision records.
        for path in (self._trip_path, self._path):
            try:
                saved = read_checkpoint(path, self._key)
            except FileNotFoundError:
                continue
            self._write_file(path, saved, policy=policy)

    @staticmethod
    def _data(simulation, automatic, revision, assignments, learning_outbox):
        state = simulation.export_state()
        data = {"simulation": state, "automatic": automatic, "revision": revision, "reset_programs": assignments}
        if learning_outbox is not None:
            from .learning_history import encode_outbox

            model = state.get("model_lab")
            if model and model.get("learning"):
                model["learning"].pop("outbox", None)
            data["learning_outbox"] = encode_outbox(learning_outbox)
        return data

    async def async_save(
        self,
        simulation: Simulation,
        automatic: bool,
        revision: int,
        reset_programs: dict,
        *,
        deadline=None,
        guard=None,
        learning_outbox=None,
    ) -> None:
        def write_checkpoint() -> None:
            data = self._data(simulation, automatic, revision, reset_programs, learning_outbox)
            if deadline is None:
                self._save(data)
                return
            # Keep the old control checkpoint authoritative until the new plan is durable and timely.
            staged = self._path.with_name(self._path.name + ".plan-pending")
            try:
                self._write_file(staged, data)
                if time.monotonic() >= deadline or (guard is not None and not guard()):
                    raise TimeoutError("The local plan expired before it could be committed")
                staged.replace(self._path)
            finally:
                staged.unlink(missing_ok=True)

        try:
            await project_job(self._hass, write_checkpoint)
        except (OSError, ValueError, WriteError) as error:
            raise HomeAssistantError("Could not save the heating simulation checkpoint") from error

    async def async_mark_trip(self, simulation, automatic, revision, assignments, *, learning_outbox=None):
        def write():
            self._write_file(self._trip_path, self._data(simulation, automatic, revision, assignments, learning_outbox))
        await project_job(self._hass, write)

    async def async_clear_trip(self):
        await project_job(self._hass, lambda: self._trip_path.unlink(missing_ok=True))

    async def async_remove(self) -> None:
        await self.async_clear_trip()
        await project_job(self._hass, lambda: self._path.unlink(missing_ok=True))


class SimulationRuntime(DataUpdateCoordinator[dict[str, Any]]):
    """Publish coherent snapshots and keep all mutations on the event loop."""

    def __init__(
        self,
        hass: HomeAssistant,
        checkpoint: SimulationCheckpoint,
        simulation: Simulation,
        automatic: bool,
        revision: int,
        reset_programs: dict,
        *, instance_key: str | None = None,
    ) -> None:
        super().__init__(hass, _LOGGER, name=DOMAIN)
        self._checkpoint = checkpoint
        self._simulation = simulation
        self.automatic = automatic
        self.revision = revision
        self._reset_programs = reset_programs
        self._config = simulation.configuration()
        self._timer: CALLBACK_TYPE | None = None
        self._timer_interval = None
        self._lock = asyncio.Lock()
        self._priority_lock = asyncio.Lock()
        self._model_report_lock = asyncio.Lock()
        self._maintenance_lock = asyncio.Lock()
        self._maintenance_timer = None
        self._maintenance_task = None
        self._maintenance_error = False
        self._learning_service = None
        from .planner_service import PlanningService
        self.planning = PlanningService(self)
        self._safety_epoch = 0
        self._trip_in_progress = False
        self._retiring = False
        self._tick_failed = False
        self._publication_id = instance_key or uuid4().hex
        self._publication_sequence = 0
        self.data = simulation.snapshot() | {"publication": self._publication()}
        self._index_rows(self.data)

    def _publication(self) -> dict:
        return {"runtime_id": self._publication_id, "sequence": self._publication_sequence}

    @callback
    def _publish_snapshot(self, snapshot: dict) -> None:
        self._publication_sequence += 1
        published = snapshot | {"publication": self._publication()}
        self._index_rows(published)
        self.async_set_updated_data(published)

    def _index_rows(self, snapshot: dict) -> None:
        self.rows = {kind: {r["id"]: r for r in snapshot[kind]} for kind in ("rooms", "circuits")}

    @classmethod
    async def async_restore(
        cls, hass: HomeAssistant, checkpoint: SimulationCheckpoint, *, prepare_storage=None, instance_key=None
    ) -> "SimulationRuntime":
        """Preserve invalid checkpoints and start fresh only when none exists."""

        def decode(saved: dict | None):
            if saved is None:
                return Simulation(time_zone=hass.config.time_zone), False, 0, {}, ({}, 0)
            return decode_checkpoint(saved)

        try:
            stored = await checkpoint.async_load()
            simulation, automatic, revision, reset_programs, outbox = await hass.async_add_executor_job(
                decode, stored
            )
        except (KeyError, OSError, TypeError, ValueError, OverflowError) as error:
            raise HomeAssistantError("Could not read the heating simulation checkpoint") from error
        if prepare_storage is not None:
            await prepare_storage()
        # Checkpoint both a new entry and any restart-induced pump stop before
        # Home Assistant creates entities from this state.
        runtime = cls(hass, checkpoint, simulation, automatic, revision, reset_programs, instance_key=instance_key)
        prepared = runtime._prepare_learning(simulation, restored=outbox)
        await checkpoint.async_save(simulation, automatic, revision, reset_programs,
                                    learning_outbox=prepared[0] if prepared else None)
        await checkpoint.async_clear_trip()
        runtime._commit_learning(simulation, prepared)
        return runtime

    def configuration(self) -> dict:
        """Return a detached draft that a client may change."""
        return deepcopy(self._config)

    @property
    def program_ids(self) -> list[str]:
        return [program["id"] for program in self._config["programs"]]

    async def async_preview(self, at: datetime) -> list:
        # Published simulations are immutable. Subsequent control steps work on a copy.
        return await self.hass.async_add_executor_job(self._simulation.preview, at)

    async def async_preview_week(self, room_id: str, at: datetime) -> dict:
        return await self.hass.async_add_executor_job(self._simulation.preview_week, room_id, at)

    async def async_configure(self, config: dict, revision: int, *, admin: bool) -> None:
        await self._async_submit(self._async_configure(config, revision, admin))

    async def _async_configure(self, config: dict, revision: int, admin: bool) -> None:
        async with self._lock:
            if type(revision) is not int or revision != self.revision:
                raise RevisionConflict("Die Konfiguration wurde inzwischen geändert.")
            if not admin and _installation_fields(config) != _installation_fields(self._config):
                raise Unauthorized
            candidate = await self._async_candidate(lambda sim: sim.configure(config))
            await self._async_commit(candidate, self.automatic, reset_programs={})

    @callback
    def async_on_started(self, _hass: HomeAssistant) -> None:
        """Resume automatic mode once Home Assistant has completed startup."""
        self.async_start_timer()
        if not self._retiring and self._maintenance_timer is None:
            self._maintenance_timer = async_track_time_interval(
                self.hass, self._async_maintain, timedelta(hours=24)
            )
            self._maintenance_task = self.hass.async_create_task(
                self._async_maintain(), "Maintain heating project storage"
            )

    async def _async_maintain(self, _now=None) -> None:
        async with self._maintenance_lock:
            if not self._retiring:
                await self._async_prune_locked()

    async def _async_prune_locked(self) -> None:
        try:
            await project_job(self.hass, maintain, self._checkpoint.project, self._simulation._now)
        except (OSError, ValueError, sqlite3.Error):
            if not self._maintenance_error:
                _LOGGER.warning("Heating project storage maintenance failed")
            self._maintenance_error = True
        else:
            self._maintenance_error = False

    async def async_project_data(self, action, payload) -> dict:
        """Return the administration projection or store an explicit retention policy."""
        if self._retiring:
            raise HomeAssistantError("The virtual controller is stopping")
        project = self._checkpoint.project
        if action == "diagnostics" and not payload:
            return await self.hass.async_add_executor_job(diagnostics, project, self._simulation, self.revision)
        if action == "retention" and isinstance(payload, dict):
            task = self.hass.async_create_task(
                self._async_configure_retention(payload), "Commit heating project retention"
            )
            return await asyncio.shield(task)
        elif action != "status" or payload:
            raise ValueError("Invalid heating storage request")
        result = await self.hass.async_add_executor_job(project.status)
        return result | {"maintenance_error": self._maintenance_error}

    async def _async_configure_retention(self, payload):
        checkpoint = self._checkpoint
        project = checkpoint.project

        def persist():
            return project.set_policy(payload, trim_checkpoints=checkpoint._trim_stored_decisions)

        async with self._maintenance_lock:
            # Same ordering as trip persistence. A safety trip still issues
            # OFF immediately and can publish its newer state while I/O runs.
            async with self._priority_lock, self._lock:
                if self._retiring:
                    raise HomeAssistantError("The virtual controller is stopping")
                checkpoint.policy = await project_job(self.hass, persist)
                if trim_live_decisions(self._simulation, checkpoint.policy):
                    self._publish_snapshot(self._simulation.snapshot())
            await self._async_prune_locked()
            status = await self.hass.async_add_executor_job(project.status)
            return status | {"maintenance_error": self._maintenance_error}

    @callback
    def async_start_timer(self) -> None:
        """Start the single accelerated clock when automatic mode is enabled."""
        interval = PLANNING_AUTO_INTERVAL if self.planning.enabled else AUTO_INTERVAL
        if self._timer is not None and interval != self._timer_interval:
            self.async_stop_timer()
        if self.automatic and self._timer is None and self.hass.state is CoreState.running:
            self._timer_interval = interval
            self._timer = async_track_time_interval(self.hass, self._async_tick, interval)

    @callback
    def async_stop_timer(self) -> None:
        """Remove the Home Assistant clock without changing the saved mode."""
        if self._timer is not None:
            self._timer()
            self._timer = None

    async def async_on_stop(self, _event: Event) -> None:
        """Stop the clock and let any in-flight checkpoint finish."""
        self.async_stop_timer()
        await self.async_quiesce(retire=True)
        await self.async_drain()

    async def _async_tick(self, _now: datetime) -> None:
        """Advance at most once per wall second without building a queue."""
        if self._timer is None or self._lock.locked() or self.planning._advance_lock.locked():
            return
        try:
            await self.async_advance(MINUTE)
        except HomeAssistantError:
            if not self._tick_failed:
                _LOGGER.exception(
                    "Automatic heating simulation is waiting for a writable checkpoint"
                )
                self._tick_failed = True
        else:
            self._tick_failed = False

    async def async_advance(self, seconds: int) -> None:
        if self.planning.enabled:
            await self._async_submit(self.planning.advance(seconds))
        else:
            await self._async_submit(self._async_change(lambda simulation: simulation.step(seconds)))

    async def async_controller(self, action, payload, expected_revision, installation):
        await self._async_submit(
            self._change_controller(action, payload, expected_revision, installation)
        )

    async def _change_controller(self, action, payload, expected_revision, installation):
        if self._simulation.is_emergency(action, payload):
            await self._priority_trip(payload, installation)
            return
        await self._persist_trip_if_needed()
        timeout_at = time.monotonic() + PLAN_TIMEOUT_S
        async with self._lock:
            controller = self.data["local_control"]
            if type(expected_revision) is not int or expected_revision != controller.get(
                "revision", 0
            ):
                raise RevisionConflict("Das Steuerprofil wurde inzwischen geändert.")
            candidate = await self._async_candidate(
                lambda sim: sim.control_action(action, payload, installation=installation)
            )
            if action == "plan" and time.monotonic() >= timeout_at:
                raise ValueError("The local plan request timed out")
            repair = action in {"instruments", "external_change", "transport"}
            await self._async_commit(
                candidate,
                self.automatic,
                retiring_safe=repair,
                deadline=timeout_at if action == "plan" else None,
            )
            outcome = getattr(candidate, "controller_outcome", "accepted")
            if outcome != "accepted":
                raise ValueError(outcome)

    async def async_model(self, action, payload, revision):
        if self._retiring:
            raise HomeAssistantError("The virtual controller is stopping")
        if action.startswith("learning_"):
            if self._learning_service is None:
                from .learning_service import LearningService
                self._learning_service = LearningService(self)
            publication = self._publication_sequence
            report = await self._learning_service.action(action, payload, revision)
            if self._retiring:
                raise HomeAssistantError("The virtual controller is stopping")
            if action == "learning_info" and publication != self._publication_sequence:
                return self._model_response(None, "superseded")
            return self._model_response(report, "learning")
        if action in {"issue", "report", "replay", "identify"}:
            from .model_reports import model_report
            async with self._model_report_lock:
                if self._retiring:
                    raise HomeAssistantError("The virtual controller is stopping")
                sequence = self._publication_sequence
                report = await project_job(
                    self.hass, model_report, self._simulation, self.observer, action, payload,
                )
                if self._retiring:
                    raise HomeAssistantError("The virtual controller is stopping")
                if sequence != self._publication_sequence:
                    return self._model_response(None, "superseded")
                return self._model_response(report, "archived" if action == "report" else "current")

        async def change():
            if action == "cancel":
                await self._priority_trip(payload, None, model_revision=revision)
                return
            await self._persist_trip_if_needed()
            async with self._lock:
                candidate = await self._async_candidate(lambda sim: sim.model_action(action, payload, revision))
                await self._async_commit(candidate, self.automatic)
        await self._async_submit(change())
        return self._model_response(None, "changed")

    @callback
    def _model_response(self, report, status: str) -> dict:
        """Bundle one publication with its result before yielding to the caller."""
        snapshot = self.data
        return {
            "publication": snapshot["publication"], "snapshot": snapshot,
            "revision": self.revision, "automatic": self.automatic, "config": self.configuration(),
            "model_lab": snapshot["model_lab"], "report": report, "report_status": status,
        }

    async def _priority_trip(self, payload, installation, *, model_revision=None):
        # The adapter is virtual and the fork is bounded by the installation topology.
        # Issue OFF before waiting for a slow checkpoint or an obsolete UI revision.
        candidate = self._simulation.fork()
        if model_revision is None:
            candidate.control_action("instruments", payload, installation=installation)
        else:
            candidate.model_action("cancel", payload, model_revision)
        if self._learning_service and self._learning_service.cancel:
            self._learning_service.cancel.set()
        self.planning.invalidate()
        self._safety_epoch += 1
        epoch = self._safety_epoch
        candidate._runtime_epoch = epoch
        self._trip_in_progress = True
        previous = self.data
        self._simulation = candidate
        self._publish_snapshot(candidate.snapshot())
        await self._persist_trip_if_needed()
        if self._simulation is candidate and self.planning.enabled:
            self.planning.committed(previous, self.data, self.revision, self.planning.settings_revision())

    async def _persist_trip_if_needed(self):
        if not self._trip_in_progress:
            return
        async with self._priority_lock:
            if not self._trip_in_progress:
                return
            epoch = self._safety_epoch
            candidate = self._simulation
            prepared = self._prepare_learning(candidate)
            outbox = prepared[0] if prepared else None
            try:
                await self._checkpoint.async_mark_trip(
                    candidate, self.automatic, self.revision, self._reset_programs, learning_outbox=outbox
                )
                # The marker is already authoritative on restart. Preserve
                # these receipts even if a newer trip replaces this candidate.
                self._commit_learning(candidate, prepared, schedule=False)
                async with self._lock:
                    if epoch != self._safety_epoch:
                        return
                    await self._checkpoint.async_save(
                        candidate, self.automatic, self.revision, self._reset_programs, learning_outbox=outbox
                    )
                    if epoch == self._safety_epoch:
                        await self._checkpoint.async_clear_trip()
                        if epoch == self._safety_epoch:
                            self._trip_in_progress = False
            except (WriteError, OSError) as exc:
                raise HomeAssistantError("Could not save the latched safety event") from exc

    async def async_quiesce(self, *, retire=False):
        self._retiring = self._retiring or retire
        if retire:
            self.planning.stop()
            if self._maintenance_timer is not None:
                self._maintenance_timer()
                self._maintenance_timer = None
        if retire and self._learning_service and self._learning_service.cancel:
            self._learning_service.cancel.set()
        await self._persist_trip_if_needed()
        async with self._lock:
            if not self.data["local_control"]["started"]:
                return True
            candidate = await self._async_candidate(lambda sim: sim.quiesce())
            await self._async_commit(candidate, self.automatic, retiring_safe=True)
            return candidate.confirmed_standstill()

    async def async_set_window(self, is_open: bool) -> None:
        await self._async_submit(
            self._async_change(lambda simulation: simulation.set_window(is_open))
        )

    async def async_set_program(self, program: str, *, room: str) -> None:
        await self._async_submit(self._async_select(program, room))

    async def _async_select(self, program: str, room: str) -> None:
        async with self._lock:
            original = next((r for r in self._config["rooms"] if r["id"] == room), None)
            if original is None:
                raise HomeAssistantError("Unknown room")
            initial = self._reset_programs.copy()
            initial.setdefault(room, original["program_id"])
            config = self.configuration()
            selected = next(item for item in config["rooms"] if item["id"] == room)
            selected["program_id"] = program
            candidate = await self._async_candidate(lambda sim: sim.configure(config))
            await self._async_commit(candidate, self.automatic, reset_programs=initial)

    async def async_set_automatic(self, enabled: bool) -> None:
        await self._async_submit(self._async_change_automatic(enabled))

    async def _async_change_automatic(self, enabled: bool) -> None:
        async with self._lock:
            if enabled != self.automatic:
                await self._async_commit(self._simulation, enabled)

    async def async_reset(self) -> None:
        await self._async_submit(self._async_reset())

    async def _async_reset(self) -> None:
        async with self._lock:
            epoch = self._safety_epoch
            source = self._simulation
            candidate = await self.hass.async_add_executor_job(
                lambda: source.reset(program_assignments=self._reset_programs)
            )
            candidate._runtime_epoch = epoch
            await self._async_commit(candidate, False, reset_programs={})

    async def _async_submit(self, transition: Coroutine[Any, Any, None]) -> None:
        # A cancelled service or timer must not release the checkpoint lock
        # while the executor thread can still write the candidate.
        task = self.hass.async_create_task(
            transition, f"{DOMAIN} checkpoint transition", eager_start=True
        )
        await asyncio.shield(task)

    async def _async_change(self, mutate: Callable[[Simulation], None]) -> None:
        await self._persist_trip_if_needed()
        async with self._lock:
            candidate = await self._async_candidate(mutate)
            await self._async_commit(candidate, self.automatic)

    async def _async_candidate(self, mutate: Callable[[Simulation], None]) -> Simulation:
        source = self._simulation
        epoch = self._safety_epoch

        def transition() -> Simulation:
            candidate = source.fork()
            candidate._runtime_epoch = epoch
            mutate(candidate)
            if candidate._planning:
                candidate._planning.assistance.observe(candidate)
            return candidate

        return await self.hass.async_add_executor_job(transition)

    async def _async_commit(
        self,
        candidate: Simulation,
        automatic: bool,
        *,
        reset_programs: dict | None = None,
        retiring_safe=False,
        deadline=None,
        guard=None,
    ) -> None:
        def current():
            if guard and not guard():
                raise RevisionConflict("plan_session_superseded")
            if self._retiring and not retiring_safe:
                raise HomeAssistantError("The virtual controller is stopping")
            if (
                self._trip_in_progress
                or getattr(candidate, "_runtime_epoch", 0) != self._safety_epoch
            ):
                raise HomeAssistantError("A safety trip superseded this operation")

        current()
        def snapshot_with_retention():
            trim_live_decisions(candidate, self._checkpoint.policy)
            return candidate.snapshot()

        snapshot = await self.hass.async_add_executor_job(snapshot_with_retention)
        current()
        config = (
            self._config
            if reset_programs is None
            else await self.hass.async_add_executor_job(candidate.configuration)
        )
        revision = self.revision + (config != self._config)
        assignments = self._reset_programs if reset_programs is None else reset_programs
        prepared = self._prepare_learning(candidate)
        outbox = prepared[0] if prepared else None
        if deadline is None:
            await self._checkpoint.async_save(candidate, automatic, revision, assignments, learning_outbox=outbox)
        else:
            await self._checkpoint.async_save(
                candidate, automatic, revision, assignments, deadline=deadline, learning_outbox=outbox,
                **({"guard": guard} if guard is not None else {})
            )
            if time.monotonic() >= deadline or (guard is not None and not guard()):
                # A busy event loop can resume after the worker completed the atomic rename.
                previous = self._prepare_learning(self._simulation)
                await self._checkpoint.async_save(self._simulation, self.automatic, self.revision, self._reset_programs,
                                                  learning_outbox=previous[0] if previous else None)
                raise ValueError("The local plan expired before publication")
        current()
        previous = self.data
        previous_revision, previous_settings = self.revision, self.planning.settings_revision()
        self.revision, self._reset_programs, self._config = revision, assignments, config
        previous_model = self.data.get("model_lab", {})
        model = snapshot.get("model_lab", {})
        learning = model.get("learning") or {}
        previous_learning = previous_model.get("learning") or {}
        reissue = model.get("started") and (
            any(learning.get(key) != previous_learning.get(key)
                for key in ("active_id", "band_multiplier", "fallback_required")) or
            model.get("supply_revision") != previous_model.get("supply_revision")
            or model.get("model_version") != previous_model.get("model_version")
            or model.get("topology_revision") != previous_model.get("topology_revision")
        )
        prior_simulation = self._simulation
        self._simulation = candidate
        if self.automatic != automatic:
            self.automatic = automatic
            if automatic:
                self.async_start_timer()
            else:
                self.async_stop_timer()
        if self.automatic:
            self.async_start_timer()
        self._publish_snapshot(snapshot)
        self.planning.committed(previous, self.data, previous_revision, previous_settings)
        self.planning.notify(prior_simulation, candidate)
        self._commit_learning(candidate, prepared)
        if reissue and hasattr(self, "observer"):
            self.hass.async_create_task(self._issue_after_change(candidate), "M4 virtual supply forecast")

    def _prepare_learning(self, candidate, *, restored=None):
        if self._learning_service is None and (restored and (restored[0] or restored[1])
                or candidate._model_lab and candidate._model_lab.learning):
            from .learning_service import LearningService

            self._learning_service = LearningService(self, outbox=restored)
        return self._learning_service.prepare_checkpoint(candidate) if self._learning_service else None

    def _commit_learning(self, candidate, prepared, *, schedule=True):
        if prepared is not None:
            self._learning_service.committed(candidate, prepared, schedule=schedule)

    async def _issue_after_change(self, candidate):
        from .model_reports import model_report
        try:
            async with self._model_report_lock:
                latest = self._simulation
                requested = candidate._model_lab
                current = latest._model_lab
                if self._retiring or current is None or (
                    current.model.version != requested.model.version
                    or current.supply_revision != requested.supply_revision
                ):
                    return
                await project_job(self.hass, model_report, latest, self.observer, "issue", {})
        except (ValueError, OSError, ArithmeticError):
            _LOGGER.exception("Could not archive the new virtual supply forecast")

    async def async_drain(self) -> None:
        """Wait for an in-flight transition before discarding the runtime."""
        async with self._lock:
            pass
        async with self._model_report_lock:
            pass
        async with self._maintenance_lock:
            pass
        if self._maintenance_task:
            await asyncio.shield(self._maintenance_task)
        if self._learning_service:
            await self._learning_service.drain()
