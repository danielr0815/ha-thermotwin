"""HA coordinator boundary for virtual learning, history writes and isolated model jobs."""
from __future__ import annotations

import asyncio
from datetime import timedelta
from itertools import islice
import logging
import shutil
import sqlite3
from threading import Event
from time import monotonic

from homeassistant.exceptions import HomeAssistantError

from .compute import client
from .compute.operations import evaluate_fit, evaluation_summary
from .compute.protocol import ComputeError, LIMITS
from .compute.snapshots import fit_snapshot
from .learning_history import CHANGED_REFERENCE, EXPIRED_REFERENCE, OUTBOX_LIMIT, LearningJournal
from .learning_lab import settings_for
from .observe_quality import utc, utc_text
from .project_data import project_job

_LOGGER = logging.getLogger(__name__)
_WRITE_BATCH = 128
_RETRY_SECONDS = 5
_FIT_MIN_FREE_BYTES = 16 * 1024 * 1024
_FIT_RESOURCE_POLL_S = 1


def _learning(sim):
    return sim._model_lab.learning if sim._model_lab else None


def evaluate_manifest(learning, active_model, manifest, cancel, full):
    return evaluate_fit(learning.base, active_model, manifest, priors=learning.priors(),
                        active_parameters=learning.registry.active_learned_parameters,
                        actuator_profile=learning.actuator_profile, full=full, cancel=cancel)


class LearningService:
    def __init__(self, runtime, *, outbox=None):
        self.runtime = runtime
        self.journal = LearningJournal(runtime._checkpoint._path.with_suffix(".learning-" + runtime._checkpoint.entry_id + ".sqlite3"))
        self.lock = asyncio.Lock()
        self.writer = None
        self.pending, self.lost_rows = outbox if outbox is not None else ({}, 0)
        self.failure = None
        self.retry_after = 0
        self.scheduled = None
        self.last_checked = None
        self.benchmark = None
        self.cancel = None
        self.job_generation = None
    def prepare_checkpoint(self, sim):
        """Snapshot outstanding receipts and a proposed transition without enqueuing it."""
        learning = _learning(sim)
        rows, inserted, dropped = self.pending.copy(), {}, self.lost_rows
        if learning:
            for sample in learning.pending_samples:
                key = learning.generation, sample.at
                if key in rows:
                    continue
                if len(rows) == OUTBOX_LIMIT:
                    dropped += 1
                else:
                    rows[key] = inserted[key] = sample
        return (rows, dropped), inserted

    def committed(self, sim, prepared, *, schedule=True):
        learning = _learning(sim)
        if self.cancel and self.job_generation != "reference" and (not learning or self.job_generation != learning.generation):
            self.cancel.set()
        (_, dropped), inserted = prepared
        if dropped > self.lost_rows and self.lost_rows == 0:
            _LOGGER.warning("Virtual learning outbox is full; some new observations were not retained")
        self.lost_rows = dropped
        self.pending.update(inserted)
        if learning:
            learning.pending_samples = []
        self.start_writer()
        if not schedule or not learning or not inserted or self.runtime._retiring:
            return
        day = sim._now.date()
        if self.last_checked != day and (self.scheduled is None or self.scheduled.done()):
            self.last_checked = day
            self.scheduled = self.runtime.hass.async_create_task(self._daily(), "Check thermal learning schedule")

    def start_writer(self):
        if (self.pending and monotonic() >= self.retry_after
                and (self.writer is None or self.writer.done())):
            self.writer = self.runtime.hass.async_create_task(self.flush(), "Persist virtual learning history")

    def _storage_failed(self, error):
        failure = str(error) or type(error).__name__
        if failure != self.failure:
            _LOGGER.error("Virtual learning history unavailable: %s", failure)
        self.failure = failure
        self.retry_after = monotonic() + _RETRY_SECONDS

    async def flush(self):
        while self.pending:
            batch = tuple(islice(self.pending.items(), _WRITE_BATCH))
            try:
                async with self.runtime._maintenance_lock:
                    await project_job(self.runtime.hass, self.journal.append_rows, batch)
            except (OSError, ValueError, sqlite3.Error) as error:
                self._storage_failed(error)
                return
            self.failure = None
            for key, _ in batch:
                self.pending.pop(key)

    async def drain(self):
        """On retirement, let any journal write and cancelled job finish."""
        if self.writer is not None:
            await asyncio.shield(self.writer)
        if self.runtime._retiring:
            if self.scheduled is not None:
                await asyncio.shield(self.scheduled)
            async with self.lock:
                pass

    async def _shield_job(self, future):
        try:
            return await asyncio.shield(future)
        except asyncio.CancelledError:
            self.cancel.set()
            # A second caller cancellation must still leave the slot occupied
            # until the numeric or I/O thread acknowledges the cancellation.
            while not future.done():
                try:
                    await asyncio.shield(future)
                except asyncio.CancelledError:
                    continue
                except Exception:
                    break
            if not future.cancelled():
                future.exception()
            raise

    async def _worker(self, function, *args):
        future = self.runtime.hass.async_add_executor_job(function, *args)
        return await self._shield_job(future)

    def _fit_resources_available(self):
        try:
            return shutil.disk_usage(self.journal.path.parent).free >= _FIT_MIN_FREE_BYTES
        except OSError:
            return False

    async def _watch_fit_resources(self, cancel):
        while not cancel.is_set():
            if not await self.runtime.hass.async_add_executor_job(self._fit_resources_available):
                cancel.set()
                return True
            await asyncio.sleep(_FIT_RESOURCE_POLL_S)
        return False

    async def _compute(self, operation, make_snapshot, cancel):
        hass = self.runtime.hass
        watcher = (hass.async_create_task(self._watch_fit_resources(cancel), "Watch thermal fit disk space")
                   if operation == "fit" else None)
        task = hass.async_create_task(
            client.execute(hass, operation, make_snapshot, monotonic() + LIMITS[operation], cancel),
            "Isolated thermal computation",
        )
        try:
            return await self._shield_job(task)
        except ComputeError as error:
            if watcher and watcher.done() and not watcher.cancelled() and watcher.result():
                raise ComputeError("resources_unavailable") from error
            raise
        finally:
            if watcher:
                watcher.cancel()

    async def _evaluate(self, learning, active_model, manifest, cancel, full):
        result = await self._compute("fit", lambda: fit_snapshot(learning, active_model, manifest, full), cancel)
        return result["evidence"], result["comparisons"]

    async def _run_reference(self, cancel):
        return await self._compute("reference", dict, cancel)

    async def _daily(self):
        try:
            if self.writer is not None:
                await asyncio.shield(self.writer)
            if not self.runtime._retiring and not self.lock.locked():
                await self.fit(revision=None, full=None, automatic=True)
        except (ValueError, RuntimeError, OSError, sqlite3.Error, HomeAssistantError) as error:
            _LOGGER.debug("Automatic thermal learning deferred: %s", error)

    def state(self):
        sim = self.runtime._simulation
        if not sim._model_lab or not sim._model_lab.learning:
            raise ValueError("Enable virtual thermal learning first")
        return sim, sim._model_lab, sim._model_lab.learning

    async def _mutate(self, revision, change):
        runtime = self.runtime
        def apply(sim):
            lab = sim._model_lab
            if not lab or (revision is not None and (type(revision) is not int or lab.revision != revision)):
                raise ValueError("The model settings have changed")
            change(sim, lab)
            lab.revision += 1
        await runtime._async_submit(runtime._async_change(apply))

    async def _reference_transition(self, generation, revision, reference, change):
        """Keep retention from expiring the evidence between its check and publication."""
        runtime = self.runtime
        async with runtime._maintenance_lock:
            _, _, learning = self.state()
            if learning.generation != generation:
                raise ValueError("The learning configuration has changed")
            verified = await project_job(runtime.hass, self.journal.require_reference, generation, reference)
            if verified != reference["block_id"]:
                raise ValueError(CHANGED_REFERENCE)

            def publish(current, lab):
                if not lab.learning or lab.learning.generation != generation:
                    raise ValueError("The learning configuration has changed")
                change(current, lab)

            await self._mutate(revision, publish)

    async def info(self):
        sim, lab, learning = self.state()
        self.start_writer()
        if self.writer is not None:
            await asyncio.shield(self.writer)
        try:
            stats = await self.runtime.hass.async_add_executor_job(self.journal.stats, learning.generation, sim._now)
        except (OSError, sqlite3.Error, ValueError) as error:
            self._storage_failed(error)
            stats = None
        else:
            if not self.pending:
                self.failure = None
        if self.state()[2].generation != learning.generation:
            raise ValueError("The learning configuration has changed")
        status = learning.registry.snapshot()
        return {"source": "virtual_plant", "origin": "synthetic", "status": status,
                "settings": learning.settings, "profile": learning.profile.as_dict(), "counts": stats,
                "actuator_profile": learning.actuator_profile,
                "generation": learning.generation, "active_model_version": lab.model.version,
                "job_running": self.lock.locked(), "storage_error": self.failure, "dropped_history_rows": self.lost_rows,
                "pending_history_rows": len(self.pending), "decisions": learning.registry.decisions(),
                "versions": status["approved_ids"], "last_evaluation": learning.last_evaluation}

    def version(self, version_id):
        _, _, learning = self.state()
        return learning.registry.version_record(version_id)

    async def fit(self, revision, *, full, automatic=False):
        if self.lock.locked():
            raise ValueError("A learning job is already running")
        sim, lab, learning = self.state()
        if revision is not None and revision != lab.revision:
            raise ValueError("The model settings have changed")
        binding, safety_epoch = learning.generation, self.runtime._safety_epoch
        last_end_test = learning.last_end_test

        def check_current():
            _, current_lab, current_learning = self.state()
            if (self.runtime._retiring or self.runtime._safety_epoch != safety_epoch
                    or current_learning.generation != binding
                    or (revision is not None and revision != current_lab.revision)):
                raise ValueError("The model settings have changed")
            return current_learning

        # History and disk probes can overlap. Reserve the worker slot only
        # after they establish that this request could actually start a fit.
        self.start_writer()
        if self.writer is not None:
            await asyncio.shield(self.writer)
        if self.failure and self.pending:
            return {"status": "storage_unavailable"}
        reg = learning.registry.schedule()
        try:
            stats = await self.runtime.hass.async_add_executor_job(
                self.journal.stats, binding, sim._now, reg["data_end"])
        except (OSError, sqlite3.Error, ValueError) as error:
            self._storage_failed(error)
            return {"status": "storage_unavailable"}
        self.failure = None
        check_current()
        if stats["reference_status"] == EXPIRED_REFERENCE:
            return {"status": EXPIRED_REFERENCE}
        if not stats["first"] or utc(stats["last"]) - utc(stats["first"]) < timedelta(days=25) - timedelta(hours=1):
            return {"status": "insufficient_history", "samples": stats["samples"], "required_days": 25}
        cutoff = utc(stats["last"])
        fresh_end = (not last_end_test or
                     cutoff.replace(minute=0, second=0, microsecond=0) - utc(last_end_test) >= timedelta(days=14))
        if full is True and not fresh_end:
            return {"status": "awaiting_fresh_holdout", "last_end_test": last_end_test, "required_days": 14}
        if full is None:
            last_full = reg["last_full"]
            full = fresh_end and (not last_full or sim._now - utc(last_full) >= timedelta(days=7))
        available = await self.runtime.hass.async_add_executor_job(self._fit_resources_available)
        if not available:
            return {"status": "resources_unavailable"}
        if self.lock.locked():
            raise ValueError("A learning job is already running")
        # Fail before copying any historical samples when no worker is provisioned.
        await client.ensure_available(self.runtime.hass)
        if self.lock.locked():
            raise ValueError("A learning job is already running")
        async with self.lock:
            current_learning = check_current()
            if current_learning.registry.schedule() != reg or current_learning.last_end_test != last_end_test:
                return {"status": "deferred", "samples": stats["samples"]}
            reserved = []
            def reserve(current, lab):
                if self.runtime._safety_epoch != safety_epoch or not lab.learning or lab.learning.generation != binding:
                    raise ValueError("The learning configuration has changed")
                busy = bool(lab.trial.current or (current._local_control and current._local_control.sequence.fault_active))
                ticket = lab.learning.registry.reserve_fit(now=current._now, data_end=cutoff,
                    valid_new_samples=stats["new_valid_samples"], resources_available=available, control_busy=busy, full=full)
                if ticket:
                    if full:
                        lab.learning.last_end_test = utc_text(cutoff.replace(minute=0, second=0, microsecond=0))
                    reserved.append((ticket, lab.learning, lab.model))
            self.cancel = Event()
            self.job_generation = binding
            try:
                # Reservation uses a shielded checkpoint transition. If the
                # requester disappears, collect the ticket before discarding it.
                mutation = self.runtime.hass.async_create_task(
                    self._mutate(revision, reserve), "Reserve virtual thermal fit")
                await self._shield_job(mutation)
                if not reserved:
                    return {"status": "deferred", "samples": stats["samples"]}
                ticket, fit_learning, active_model = reserved[0]
                # The worker reads a frozen generation. Neither its disk scan nor numeric fit holds the actuator lock.
                manifest = await self._worker(self.journal.manifest, binding, fit_learning.profile, cutoff)
                if self.cancel.is_set():
                    raise ValueError("learning_job_cancelled")
                result = await self._evaluate(fit_learning, active_model, manifest, self.cancel, full)
                if self.cancel.is_set():
                    raise ValueError("learning_job_cancelled")
                evidence, comparisons = result
                if (evidence["manifest_id"] != manifest.manifest_id or evidence["manifest"] != manifest.as_dict()
                        or (not full and comparisons)):
                    raise ValueError("The fit differs from its reserved historical evidence")
                def publish(current, current_lab):
                    current_learning = current_lab.learning
                    if (self.cancel.is_set() or self.runtime._safety_epoch != safety_epoch or not current_learning or current_learning.generation != binding or
                            current_lab.model.version != active_model.version
                            or current_learning.registry.active_id != fit_learning.registry.active_id
                            or current_learning.registry.pending_ticket != ticket):
                        raise ValueError("Superseded thermal fit")
                    blocks = evidence["manifest"]["blocks"].values()
                    if any((row["source"], row["origin"]) != ("virtual_plant", "synthetic") for row in blocks):
                        raise ValueError("The fit belongs to another data source")
                    if full:
                        current_learning.registry.record_fit(evidence, ticket=ticket, now=current._now,
                            evaluations=comparisons, active_model_version=current_lab.model.version)
                    else:
                        current_learning.registry.finish_incremental(ticket, now=current._now, fit_id=evidence["candidate_id"])
                    current_learning.last_evaluation = evaluation_summary(evidence, comparisons)
                    current_learning.synchronize(current, current_lab)
                publication = self.runtime.hass.async_create_task(
                    self._reference_transition(binding, None, manifest.reference.as_dict(), publish),
                    "Publish verified thermal fit",
                )
                await self._shield_job(publication)
            except (Exception, asyncio.CancelledError):
                if reserved and not self.runtime._retiring:
                    ticket = reserved[0][0]
                    def discard(current, current_lab):
                        ongoing = current_lab.learning
                        if ongoing and ongoing.registry.pending_ticket == ticket:
                            ongoing.registry.cancel_fit(ticket, now=current._now, reason="job_interrupted")
                    cleanup = self.runtime.hass.async_create_task(
                        self._mutate(None, discard), "Discard interrupted virtual thermal fit")
                    await self._shield_job(cleanup)
                raise
            finally:
                self.cancel = self.job_generation = None
            return {"status": "evaluated" if full else "incremental_fit", "evaluation": evaluation_summary(evidence, comparisons)}

    async def action(self, action, payload, revision):
        runtime = self.runtime
        if not isinstance(payload, dict):
            raise ValueError("Invalid thermal learning request")
        if action == "learning_cancel_fit" and not payload:
            if self.cancel:
                self.cancel.set()
            return {"status": "cancelling" if self.cancel else "idle"}
        if action == "learning_info" and not payload:
            return await self.info()
        if action == "learning_version" and payload.keys() == {"version_id"} and isinstance(payload["version_id"], str):
            return self.version(payload["version_id"])
        if action == "learning_reference" and not payload:
            if not self.lock.locked() and self.benchmark is None:
                async with self.lock:
                    self.cancel, self.job_generation = Event(), "reference"
                    try:
                        result = await self._run_reference(self.cancel)
                        if self.cancel.is_set():
                            raise ValueError("learning_job_cancelled")
                        self.benchmark = result
                    finally:
                        self.cancel = self.job_generation = None
            if self.benchmark is None:
                raise ValueError("A learning job is already running")
            return self.benchmark
        if action in {"learning_fit", "learning_full"} and not payload:
            return await self.fit(revision, full=action == "learning_full")

        reference = None
        if action == "learning_promote" and payload.keys() == {"candidate_id"}:
            learning = self.state()[2]
            generation = learning.generation
            reference = learning.registry.candidate_reference(payload["candidate_id"])

        def change(sim, lab):
            if action == "learning_enable" and not payload:
                lab.enable_learning(sim, runtime._checkpoint.entry_id)
                return
            learning = lab.learning
            if not learning:
                raise ValueError("Enable virtual thermal learning first")
            if action == "learning_settings" and payload.keys() == {"settings"}:
                settings = settings_for(learning.base, payload["settings"])
                if settings != learning.settings:
                    if lab.trial.current:
                        raise ValueError("Finish the virtual learning trial before changing sensor calibration")
                    learning.change_generation(sim, learning.base, settings=settings, reason="learning_settings_changed")
                    learning.synchronize(sim, lab)
                    # Sensor-offset changes begin with newly corrected measurements and a cold latent prior.
                    from .model_observer import ThermalObserver
                    from .model_ventilation import VentilationReference
                    lab.observer = ThermalObserver(lab.model, source="virtual_plant", origin="synthetic")
                    lab.ventilation = VentilationReference()
                    lab.last_sample = -60
                    lab.observe(sim)
            elif reference is not None:
                if learning.registry.candidate_reference(payload["candidate_id"]) != reference:
                    raise ValueError(CHANGED_REFERENCE)
                learning.registry.promote(payload["candidate_id"], now=sim._now)
                learning.synchronize(sim, lab)
            elif action == "learning_rollback" and (not payload or payload.keys() == {"active_id"}):
                if payload and payload["active_id"] != learning.registry.active_id:
                    raise ValueError("model_identity_conflict")
                learning.registry.rollback(now=sim._now, reason="operator_rollback")
                learning.synchronize(sim, lab)
            else:
                raise ValueError("Unknown thermal learning operation")
        if reference is not None:
            await runtime._async_submit(self._reference_transition(generation, revision, reference, change))
        else:
            await self._mutate(revision, change)
        return None
