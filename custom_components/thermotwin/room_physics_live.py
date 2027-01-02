"""Local read-only room identification, independent of plan and pilot authority."""

import asyncio
from copy import deepcopy
from datetime import timedelta
from functools import partial
import logging
from threading import Event

from . import installation_policy, room_calibration, room_physics_fit, room_physics_trial
from .installation_history import InstallationHistory
from .installation_profile import fingerprint, source_key
from .observe_store import instant, utc_text

_LOGGER = logging.getLogger(__name__)
BLOCK = timedelta(days=7)
YIELD = 0.25


def evaluate(profile, hours, stop, inputs=None, events=None, facades=None, statistics=None):
    """Only compare. Never convert an RC model to regression coefficients."""
    result = room_physics_fit.fit(profile, hours, cancelled=stop.is_set)
    for zone in result["zones"].values():
        zone["comparison"] = (installation_policy._compare(zone["metrics"], installation_policy.DEFAULT)
                              if zone["status"] == "tested" else "insufficient")
    room_physics_trial.compare(profile, hours, result, stop.is_set, inputs=inputs, facades=facades)
    from .room_pipe_history import diagnose
    diagnose(profile, result, events, stop.is_set)
    if statistics and any(not zone["trial"].get("params") for zone in result["zones"].values()):
        if [r["start"] for r in statistics] != [r["start"] for r in hours]:
            raise ValueError("Mismatched statistical history")
        # Never populate trial.params from a coarser source. This second
        # comparison cannot enter the calibration store or the pulse planner.
        candidate = room_physics_fit.fit(profile, statistics, cancelled=stop.is_set)
        room_physics_trial.compare(profile, statistics, candidate, stop.is_set, inputs=inputs, facades=facades)
        for key, zone in result["zones"].items():
            zone["statistics_trial"] = candidate["zones"][key]["trial"]
    return result


class PhysicsSurvey:
    """Rebuild from Recorder. Keep private parameter snapshots outside the active model."""

    def __init__(self, installation):
        self.parent = installation
        self.calibration = room_calibration.empty()
        self.store = None
        self.saving = self.store_failed = False
        self.task = None
        self.stop = Event()
        self.result = None
        self.identity = None
        self.retry = None
        self.failed = False
        self.processed = self.total = 0

    async def load(self):
        p = self.parent
        try:
            self.store = room_calibration.storage(p.hass, p.observer.entry_id)
            value = await self.store.async_load()
            if value is not None:
                self.calibration = room_calibration.validate(value)
        except Exception:
            self.store_failed = True
            _LOGGER.error("Private calibration unavailable. Active profile unchanged")

    def _profile(self):
        p = self.parent
        pins = dict(signal_ids=p._active["signal_ids"])
        return p._active | {"_binding_scope": source_key(pins, p._bindings())}

    async def _save(self, proposed):
        try:
            await self.store.async_save(proposed)
            if await self.store.async_load() != proposed:
                raise ValueError("Calibration did not persist")
        except Exception as err:
            self.store_failed = True
            raise ValueError("Cannot verify calibration storage") from err
        self.calibration = proposed

    async def configure(self, payload):
        if not self.store or self.store_failed or self.busy or not self._key():
            raise ValueError("Calibration unavailable")
        proposed = room_calibration.change(self.calibration, self._profile(), payload, self.parent.now())
        self.saving = True
        try:
            await self._save(proposed)
            self.identity = self.result = self.retry = None
        finally:
            self.saving = False

    @property
    def busy(self):
        return self.saving or bool(self.task and not self.task.done())

    def _key(self):
        p = self.parent
        active = p._active
        if (p.closing or getattr(p.observer, "pilot_mode", False) or not active
                or active.get("schema_version") != 2 or active.get("starter") or not active.get("signal_ids")):
            return None
        return fingerprint([active, source_key(active, p._bindings())])

    def view(self):
        key = self._key()
        if not key:
            return None
        if self.store_failed:
            return dict(busy=False, failed=True, storage_error=True, result=None)
        return dict(calibration=room_calibration.settings(self.calibration, self._profile()),
                    busy=self.busy, processed=self.processed, total=self.total, failed=self.failed,
                    result=self.result if key == self.identity else None)

    def schedule(self, *, force=False):
        p = self.parent
        key = self._key()
        cutoff = p.cutoff()
        if (not key or self.store_failed or self.busy or p.task and not p.task.done()
                or not force and key == self.identity and self.retry and cutoff < self.retry):
            return False
        if key != self.identity:
            self.result = None
        self.identity = key
        self.retry = cutoff + timedelta(hours=6)
        self.processed = self.total = 0
        self.failed = False
        self.stop.clear()
        self.task = p.hass.async_create_background_task(self._run(key, cutoff), "ThermoTwin passive room fit")
        return True

    async def close(self):
        self.stop.set()
        if self.task and not self.task.done():
            await asyncio.shield(self.task)

    async def _run(self, key, cutoff):
        p = self.parent
        try:
            profile, bindings = deepcopy(p._active), deepcopy(p._bindings())
            identity = self._profile()
            settings = room_calibration.current(self.calibration, identity)
            inputs = settings["inputs"]
            scan_profile = profile | {"_passive_path_power": True}
            reader = InstallationHistory(p.observer)
            scope = reader.scope(profile, bindings, cutoff)

            def verify():
                if self.stop.is_set() or key != self._key() or p.task and not p.task.done():
                    raise InterruptedError
                if scope != reader.scope(profile, p._bindings(), cutoff):
                    raise RuntimeError("Recorder identity changed")

            inventory = await reader.async_inventory(profile, bindings, cutoff)
            verify()
            # A temperature statistic alone cannot establish pump operation.
            # Don't materialise years preceding the first observed command.
            first = inventory["signals"].get(profile["pump"], {}).get("raw_start")
            cursor = (instant(first).replace(minute=0, second=0, microsecond=0) if first else cutoff)
            cursor = max(cursor, cutoff - timedelta(days=366))
            self.total = (cutoff - cursor) // timedelta(hours=1)
            hours, events, statistics = [], [], []
            while cursor < cutoff:
                await asyncio.sleep(YIELD)
                verify()
                end = min(cutoff, cursor + BLOCK)
                rows = await reader.async_block(scan_profile, bindings, cursor, end)
                if rows.get("pipe_events"):
                    events.append(rows["pipe_events"])
                hours.extend({"start": row["start"], "zones": row["zones"], "duties": row["duties"], "path_w": row.get("path_w", {})}
                             for row in rows["hours"])
                statistics.extend({k: row[k] for k in ("start", "zones", "duties", "path_w")}
                                  for row in rows.get("hours_statistics", ()))
                self.processed = len(hours)
                cursor = end
            verify()
            result = await p.hass.async_add_executor_job(partial(evaluate, profile, hours, self.stop, inputs, events, settings["facades"], statistics))
            verify()
            result.update(source=key, through=utc_text(cutoff), model=room_physics_trial.MODEL)
            if self.store:
                updated = room_calibration.record(self.calibration, identity, result)
                await self._save(updated)
                verify()
            self.result = result
            self.retry = cutoff + timedelta(days=9 if hours else 1)
        except InterruptedError:
            self.retry = None
        except Exception:
            self.failed = True
            _LOGGER.exception("Passive room comparison failed. Keeping existing forecasts")
