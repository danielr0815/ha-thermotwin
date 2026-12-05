"""Lifetimes of learning workers and admission through the coordinator service."""

import asyncio
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from custom_components.thermotwin import learning_evaluation, learning_service
from custom_components.thermotwin.learning_data import LearningSample, SCHEMA, evidence_id
from custom_components.thermotwin.learning_history import decode_outbox, encode_outbox
from custom_components.thermotwin.model_observer import ModelObservation
from custom_components.thermotwin.simulation import Simulation
from custom_components.thermotwin.thermal_model import ThermalControls, ThermalDisturbances


HOUR = timedelta(hours=1)
DAY = 24 * HOUR


class ServiceRuntime:
    """Expose the runtime's task boundary without a listening HA test server."""

    def __init__(self, path):
        self._checkpoint = SimpleNamespace(_path=path, entry_id="test")
        self._retiring = False
        self._safety_epoch = 0
        self._maintenance_lock = asyncio.Lock()
        self._simulation = Simulation()
        self._simulation.model_action("enable", {}, 0)
        self._simulation._model_lab.enable_learning(self._simulation, "test")
        loop = asyncio.get_running_loop()
        self.hass = SimpleNamespace(
            data={"thermotwin_compute_allow_local_worker": True},
            config=SimpleNamespace(path=lambda name: str(path.parent / name)),
            async_add_executor_job=lambda function, *args: loop.run_in_executor(None, function, *args),
            async_create_task=lambda coroutine, name: asyncio.create_task(coroutine, name=name),
        )

    @staticmethod
    async def _async_submit(transition):
        await transition

    async def _async_change(self, change):
        change(self._simulation)


def create_outcome(learning, active_model, manifest, *, full):
    """Keep the real frozen manifest and registry gates; replace only the expensive solve."""
    blocks = manifest.as_dict()["blocks"]
    fit = {
        "schema": SCHEMA, "profile": manifest.profile.as_dict(), "manifest": manifest.as_dict(),
        "profile_id": manifest.profile.profile_id, "manifest_id": manifest.manifest_id,
        "training": blocks["training"], "selection": blocks["selection"], "base_model_version": learning.base.version,
        "candidate_model_version": "test-version", "multipliers": {"heat": 1.0, "loss": 1.0},
        "eligible": not full, "reasons": ["training_insufficient_excitation"] if full else [],
        "calibration_frozen_at": blocks["selection"]["end"],
        "actuator_profile": learning.actuator_profile,
    }
    fit["candidate_id"] = evidence_id("candidate", fit)
    reports = []
    if full:
        for role in ("end", "reference"):
            report = {
                "schema": SCHEMA, "role": role, "block": blocks[role], "block_id": blocks[role]["block_id"],
                "profile_id": fit["profile_id"], "manifest_id": fit["manifest_id"], "candidate_id": fit["candidate_id"],
                "candidate_model_version": "test-version", "active_model_version": active_model.version,
                "passed": False, "reasons": ["fit_ineligible"],
            }
            report["evaluation_id"] = evidence_id("evaluation", report)
            reports.append(report)
    return fit, reports


class TestLearningService(unittest.IsolatedAsyncioTestCase):
    def _fit_transport(self, solver):
        async def transport(*args):
            return await self.service._worker(solver, *args)

        return patch.object(self.service, "_evaluate", side_effect=transport)

    async def asyncSetUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.runtime = ServiceRuntime(Path(directory.name) / "simulation")
        self.service = learning_service.LearningService(self.runtime)
        self.clock_origin = self.runtime._simulation._now
        self.loop = asyncio.get_running_loop()

    async def journal_samples(self, start, end):
        sim, _, learning = self.service.state()
        observations = (
            LearningSample(ModelObservation(start + offset * HOUR, air_c={zone: 20 for zone in learning.profile.critical_zones}),
                           ThermalControls(False, {}), ThermalDisturbances(outdoor_c=10, supply_c=33),
                           source_status="synthetic")
            for offset in range((end - start) // HOUR + 1)
        )
        await self.runtime.hass.async_add_executor_job(self.service.journal.append, learning.generation, observations)
        sim._now = end

    def test_outbox_capacity_keeps_oldest_unacknowledged_generation_and_reports_loss(self):
        sim, _, learning = self.service.state()

        def receipt(at):
            return LearningSample(ModelObservation(at, air_c={"main": 20}), ThermalControls(False, {}),
                                  ThermalDisturbances(outdoor_c=10, supply_c=33), source_status="synthetic")

        retained = receipt(sim._now - HOUR)
        old_key = "previous-generation", retained.at
        self.service.pending[old_key] = retained
        first, excess = receipt(sim._now), receipt(sim._now + HOUR)
        learning.pending_samples = [first, excess]
        with patch.object(learning_service, "OUTBOX_LIMIT", 2):
            prepared, inserted = self.service.prepare_checkpoint(sim)
        pending, dropped = decode_outbox(encode_outbox(prepared))
        self.assertEqual(list(pending), [old_key, (learning.generation, first.at)])
        self.assertEqual(dropped, 1)
        self.assertEqual(list(inserted), [(learning.generation, first.at)])
        self.assertEqual(list(self.service.pending), [old_key])

    async def test_server_supplies_base_archived_and_unknown_parameter_provenance(self):
        start = self.clock_origin
        await self.journal_samples(start - 26 * DAY, start)
        _, lab, learning = self.service.state()
        manifest = await self.runtime.hass.async_add_executor_job(
            self.service.journal.manifest, learning.generation, learning.profile, start
        )
        base_registry = learning.registry

        def verify(prior, count):
            proof = SimpleNamespace(as_dict=lambda: {})
            with (patch.object(learning_evaluation, "fit_candidate", return_value=proof) as fit,
                  patch.object(learning_evaluation, "evaluate_candidate", return_value={}) as evaluate):
                learning_service.evaluate_manifest(learning, lab.model, manifest, Event(), True)
            self.assertEqual(fit.call_args.kwargs["previously_learned_parameters"], prior)
            self.assertEqual([call.kwargs["active_complexity"] for call in evaluate.call_args_list], [count, count])

        verify((), 0)
        for learned in (("heat", "loss"), ("heat",), None):
            registry = type(base_registry)(learning.generation, learning.profile.profile_id,
                                           learning.profile.critical_zones)
            learning.registry = registry
            ticket = registry.reserve_fit(now=start, data_end=start, valid_new_samples=625,
                                          resources_available=True, control_busy=False, full=True)
            fit, reports = create_outcome(learning, lab.model, manifest, full=True)
            fit["eligible"], fit["reasons"] = True, []
            fit["critical_zones"] = {zone: [zone] for zone in learning.profile.critical_zones}
            widths = {zone: {hour: .4 for hour in ("1", "3", "6", "24")} for zone in fit["critical_zones"]}
            fit["calibration_k"] = widths
            if learned is not None:
                fit["learned_parameter_groups"], fit["learned_parameter_count"] = list(learned), len(learned)
            fit.pop("candidate_id")
            fit["candidate_id"] = evidence_id("candidate", fit)
            metrics = {zone: {hour: {"candidate": {"mae_k": .1, "bias_k": .1}} for hour in bands}
                       for zone, bands in widths.items()}
            for report in reports:
                report.update(candidate_id=fit["candidate_id"], passed=True, reasons=[],
                              metrics={"regular_rooms": metrics})
                report.pop("evaluation_id")
                report["evaluation_id"] = evidence_id("evaluation", report)
            forged = {key: value for key, value in reports[0].items() if key != "evaluation_id"}
            forged["active_comparison"] = {"decision": "improved", "active_learned_parameters": 2,
                                           "candidate_learned_parameters": len(learned) if learned else None}
            forged["evaluation_id"] = evidence_id("evaluation", forged)
            with self.assertRaisesRegex(ValueError, "assessment complexity"):
                registry.record_fit(fit, now=start, ticket=ticket, evaluations=[forged, reports[1]],
                                    active_model_version=lab.model.version)
            candidate = registry.record_fit(fit, now=start, ticket=ticket, evaluations=reports,
                                            active_model_version=lab.model.version)
            at = start + HOUR
            for _ in range(7):
                air = dict.fromkeys(widths, 20.0)
                registry.observe(at=at, air_c=air, usable=True)
                self.assertTrue(registry.issue_prediction(
                    origin=at, model_id=candidate, forecasts={
                        zone: {hour: (20, 20 - width, 20 + width) for hour, width in bands.items()}
                        for zone, bands in widths.items()
                    }))
                for hour in (1, 3, 6, 24):
                    registry.observe(at=at + hour * HOUR, air_c=air, usable=True)
                at += DAY + HOUR
            registry.promote(candidate, now=at)
            verify(learned, len(learned) if learned is not None else None)

    async def test_daily_fit_and_new_end_test_require_fresh_disjoint_data(self):
        origin = self.clock_origin
        await self.journal_samples(origin - 26 * DAY, origin)
        seen = []

        def solver(learning, active, manifest, cancel, full):
            seen.append((full, manifest.end.start, manifest.end.end, manifest.reference.block_id))
            return create_outcome(learning, active, manifest, full=full)

        with self._fit_transport(solver):
            first = await self.service.fit(None, full=True)
            self.assertEqual(first["status"], "evaluated")
            self.assertEqual([row["role"] for row in first["evaluation"]["comparisons"]], ["end", "reference"])
            self.assertFalse(any(row["passed"] for row in first["evaluation"]["comparisons"]))
            self.assertTrue(all((row["block"]["source"], row["block"]["origin"]) == ("virtual_plant", "synthetic")
                                for row in first["evaluation"]["comparisons"]))
            self.assertEqual(await self.service.fit(None, full=False), {"status": "deferred", "samples": 625})
            self.assertEqual((await self.service.fit(None, full=True))["status"], "awaiting_fresh_holdout")

            await self.journal_samples(origin + HOUR, origin + DAY)
            daily = await self.service.fit(None, full=None, automatic=True)
            self.assertEqual(daily["status"], "incremental_fit")
            self.assertTrue(daily["evaluation"]["fit"]["eligible"])
            self.assertEqual(daily["evaluation"]["comparisons"], [])
            learning = self.service.state()[2]
            self.assertEqual(learning.registry.snapshot()["decision"]["event"], "incremental_fit_completed")
            self.assertIsNone(learning.registry.candidate_id)
            self.assertEqual((await self.service.fit(None, full=False))["status"], "deferred")
            self.assertEqual((await self.service.fit(None, full=True))["status"], "awaiting_fresh_holdout")

            await self.journal_samples(origin + DAY + HOUR, origin + 14 * DAY - HOUR)
            self.assertEqual((await self.service.fit(None, full=True))["status"], "awaiting_fresh_holdout")
            self.assertEqual(len(seen), 2)
            await self.journal_samples(origin + 14 * DAY, origin + 14 * DAY)
            self.assertEqual((await self.service.fit(None, full=True))["status"], "evaluated")

        self.assertEqual([entry[0] for entry in seen], [True, False, True])
        self.assertGreater(seen[2][1], seen[0][2])
        self.assertEqual(len({entry[3] for entry in seen}), 1)

    async def test_retention_during_fit_discards_the_candidate_and_blocks_promotion(self):
        start = self.clock_origin - 26 * DAY
        await self.journal_samples(start, self.clock_origin)
        reached, release = asyncio.Event(), asyncio.Event()
        original = self.service.state()[2]
        block = {}

        async def hold_fit(learning, active, manifest, _cancel, full):
            block.update(manifest.reference.as_dict())
            reached.set()
            await release.wait()
            return create_outcome(learning, active, manifest, full=full)

        with patch.object(self.service, "_evaluate", hold_fit):
            work = asyncio.create_task(self.service.fit(None, full=True))
            try:
                await asyncio.wait_for(reached.wait(), 4)
                async with self.runtime._maintenance_lock:
                    await self.runtime.hass.async_add_executor_job(self.service.journal.prune, start + 2 * DAY)
                release.set()
                with self.assertRaisesRegex(ValueError, "learning_reference_expired_by_retention"):
                    await work
            finally:
                release.set()
                await asyncio.gather(work, return_exceptions=True)
        learning = self.service.state()[2]
        self.assertEqual(learning.generation, original.generation)
        self.assertIsNone(learning.registry.pending_ticket)
        self.assertIsNone(learning.last_evaluation)
        with (patch.object(type(learning.registry), "candidate_reference", return_value=block),
              patch.object(type(learning.registry), "promote") as promote):
            with self.assertRaisesRegex(ValueError, "learning_reference_expired_by_retention"):
                await self.service.action("learning_promote", {"candidate_id": "old-candidate"}, None)
            promote.assert_not_called()

    async def test_promotion_requires_original_reference_and_seals_intact_legacy_evidence(self):
        start = self.clock_origin - 26 * DAY
        await self.journal_samples(start, self.clock_origin)
        _, _, learning = self.service.state()
        journal = self.service.journal
        manifest = await self.runtime.hass.async_add_executor_job(
            journal.manifest, learning.generation, learning.profile, self.clock_origin,
        )
        reference = manifest.reference.as_dict()

        def simulate_legacy_anchor():
            from contextlib import closing
            with closing(journal._open()) as db, db:
                db.execute("UPDATE reference_anchors SET block_id = NULL WHERE generation = ?", (learning.generation,))

        await self.runtime.hass.async_add_executor_job(simulate_legacy_anchor)
        stats = await self.runtime.hass.async_add_executor_job(journal.stats, learning.generation, self.clock_origin)
        self.assertEqual(stats["reference_status"], "not_frozen")
        with (patch.object(type(learning.registry), "candidate_reference", return_value=reference | {"block_id": "0" * 64}),
              patch.object(type(learning.registry), "promote") as promote):
            with self.assertRaisesRegex(ValueError, "learning_reference_evidence_changed"):
                await self.service.action("learning_promote", {"candidate_id": "legacy-candidate"}, None)
            promote.assert_not_called()
        with (patch.object(type(learning.registry), "candidate_reference", return_value=reference),
              patch.object(type(learning.registry), "promote") as promote):
            await self.service.action("learning_promote", {"candidate_id": "legacy-candidate"}, None)
            promote.assert_called_once()
        stats = await self.runtime.hass.async_add_executor_job(journal.stats, learning.generation, self.clock_origin)
        self.assertEqual(stats["reference_status"], "frozen")
        self.assertEqual(await self.runtime.hass.async_add_executor_job(journal.require_reference, learning.generation,
                                                                        reference), reference["block_id"])

    async def test_reference_publication_serializes_a_late_live_receipt(self):
        start = self.clock_origin - 26 * DAY
        await self.journal_samples(start, self.clock_origin)
        _, _, learning = self.service.state()
        journal = self.service.journal
        manifest = await self.runtime.hass.async_add_executor_job(
            journal.manifest, learning.generation, learning.profile, self.clock_origin,
        )
        at = manifest.reference.start + timedelta(minutes=30)
        late = LearningSample(ModelObservation(at, air_c={zone: 20 for zone in learning.profile.critical_zones}),
                              ThermalControls(False, {}), ThermalDisturbances(outdoor_c=8, supply_c=32),
                              source_status="synthetic")
        key = learning.generation, at
        self.service.pending[key] = late
        committing, release = asyncio.Event(), asyncio.Event()

        async def hold_publication(_revision, _change):
            committing.set()
            await release.wait()

        with patch.object(self.service, "_mutate", hold_publication):
            publication = asyncio.create_task(self.service._reference_transition(
                learning.generation, None, manifest.reference.as_dict(), lambda *_: None,
            ))
            flush = None
            try:
                await asyncio.wait_for(committing.wait(), 4)
                flush = asyncio.create_task(self.service.flush())
                await asyncio.sleep(0)
                self.assertFalse(flush.done())
                self.assertIn(key, self.service.pending)
            finally:
                release.set()
                await publication
                if flush is not None:
                    await flush
        self.assertNotIn(key, self.service.pending)
        with self.assertRaisesRegex(ValueError, "learning_reference_evidence_changed"):
            await self.runtime.hass.async_add_executor_job(
                journal.require_reference, learning.generation, manifest.reference.as_dict(),
            )

    async def test_daily_fit_waits_for_data_and_rejects_foreign_manifest(self):
        origin = self.clock_origin
        await self.journal_samples(origin - 26 * DAY, origin)
        seen = []

        def foreign(learning, active, manifest, cancel, full):
            fit, reports = create_outcome(learning, active, manifest, full=full)
            fit["manifest"]["blocks"]["end"]["source"] = "another-installation"
            seen.append(fit["candidate_id"])
            return fit, reports

        with self._fit_transport(foreign):
            with self.assertRaisesRegex(ValueError, "reserved historical evidence"):
                await self.service.fit(None, full=False)
            await self.journal_samples(origin + DAY, origin + DAY)
            self.assertEqual((await self.service.fit(None, full=False))["status"], "deferred")
        self.assertEqual(len(seen), 1)
        learning = self.service.state()[2]
        self.assertIsNone(learning.last_evaluation)
        self.assertIsNone(learning.registry.pending_ticket)

    async def test_manual_fit_checks_empty_history_while_automatic_preflight_is_blocked(self):
        entered = asyncio.Event()
        release = Event()
        automatic_started = Event()
        original_stats = self.service.journal.stats

        def delayed(*args):
            if not automatic_started.is_set():
                automatic_started.set()
                self.loop.call_soon_threadsafe(entered.set)
                if not release.wait(5):
                    raise AssertionError("automatic eligibility check was not released")
            return original_stats(*args)

        with (patch.object(self.service.journal, "stats", delayed),
              patch.object(self.service, "_evaluate") as solve):
            automatic = asyncio.create_task(self.service._daily())
            try:
                await asyncio.wait_for(entered.wait(), 3)
                revision = self.service.state()[1].revision
                result = await asyncio.wait_for(self.service.action("learning_fit", {}, revision), 3)
                self.assertEqual(result["status"], "insufficient_history")
                self.assertFalse(automatic.done())
            finally:
                release.set()
                await automatic
            solve.assert_not_called()

    async def test_overlapping_eligible_probes_reserve_only_one_worker(self):
        await self.journal_samples(self.clock_origin - 26 * DAY, self.clock_origin)
        probe_entered, solver_entered = asyncio.Event(), asyncio.Event()
        first_probe, release_probe, release_solver = Event(), Event(), Event()
        original_stats = self.service.journal.stats

        def delayed(*args):
            if not first_probe.is_set():
                first_probe.set()
                self.loop.call_soon_threadsafe(probe_entered.set)
                if not release_probe.wait(5):
                    raise AssertionError("first eligibility check was not released")
            return original_stats(*args)

        def solver(learning, active, manifest, cancel, full):
            self.loop.call_soon_threadsafe(solver_entered.set)
            if not release_solver.wait(5):
                raise AssertionError("worker was not released")
            return create_outcome(learning, active, manifest, full=full)

        with (patch.object(self.service.journal, "stats", delayed),
              self._fit_transport(solver) as solve):
            first = asyncio.create_task(self.service.fit(None, full=False))
            second = None
            try:
                await asyncio.wait_for(probe_entered.wait(), 3)
                second = asyncio.create_task(self.service.fit(None, full=False))
                await asyncio.wait_for(solver_entered.wait(), 3)
                release_probe.set()
                with self.assertRaisesRegex(ValueError, "already running"):
                    await asyncio.wait_for(first, 3)
                self.assertFalse(second.done())
            finally:
                release_probe.set()
                release_solver.set()
                await asyncio.gather(*(task for task in (first, second) if task is not None),
                                     return_exceptions=True)
            self.assertEqual(second.result()["status"], "incremental_fit")
            solve.assert_called_once()

    async def test_cancelled_fit_keeps_worker_slot_until_transport_exits(self):
        await self.journal_samples(self.clock_origin - 26 * DAY, self.clock_origin)
        entered, observed_cancel = asyncio.Event(), asyncio.Event()
        release = Event()

        def held(_learning, _active, _manifest, cancel, _full):
            self.loop.call_soon_threadsafe(entered.set)
            if not cancel.wait(5):
                raise AssertionError("learning worker did not receive cancellation")
            self.loop.call_soon_threadsafe(observed_cancel.set)
            if not release.wait(5):
                raise AssertionError("learning worker was not released")
            return {}, []

        with self._fit_transport(held):
            work = asyncio.create_task(self.service.fit(None, full=False))
            try:
                await asyncio.wait_for(entered.wait(), 3)
                work.cancel()
                await asyncio.wait_for(observed_cancel.wait(), 3)
                work.cancel()
                self.assertFalse(work.done())
                with self.assertRaisesRegex(ValueError, "already running"):
                    await self.service.fit(None, full=False)
            finally:
                release.set()
            with self.assertRaises(asyncio.CancelledError):
                await work

        self.assertFalse(self.service.lock.locked())
        learning = self.service.state()[2]
        self.assertIsNone(learning.registry.pending_ticket)
        self.assertEqual(learning.registry.snapshot()["decision"]["event"], "fit_discarded")
        self.assertIsNone(learning.last_evaluation)

    async def test_cancelled_reference_keeps_slot_and_retires_cleanly(self):
        entered, observed_cancel = asyncio.Event(), asyncio.Event()
        release = Event()

        def held(cancel):
            self.loop.call_soon_threadsafe(entered.set)
            if not cancel.wait(5):
                raise AssertionError("reference did not receive cancellation")
            self.loop.call_soon_threadsafe(observed_cancel.set)
            if not release.wait(5):
                raise AssertionError("reference was not released")
            return {"status": "unexpected cached result"}

        with patch.object(self.service, "_run_reference", lambda *args: self.service._worker(held, *args)):
            work = asyncio.create_task(self.service.action("learning_reference", {}, 0))
            try:
                await asyncio.wait_for(entered.wait(), 3)
                work.cancel()
                await asyncio.wait_for(observed_cancel.wait(), 3)
                self.runtime._retiring = True
                stopped = asyncio.create_task(self.service.drain())
                await asyncio.sleep(0)
                self.assertFalse(stopped.done())
                self.assertTrue(self.service.lock.locked())
                with self.assertRaisesRegex(ValueError, "already running"):
                    await self.service.action("learning_reference", {}, 0)
            finally:
                release.set()
            with self.assertRaises(asyncio.CancelledError):
                await work
            await stopped

        self.assertIsNone(self.service.benchmark)
        self.assertFalse(self.service.lock.locked())
