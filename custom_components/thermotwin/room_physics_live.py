"""Local read-only room identification, independent of plan and pilot authority."""

import asyncio
from copy import deepcopy
from datetime import timedelta
from functools import partial
import logging
from threading import Event

from . import installation_policy, room_physics_fit
from .installation_history import InstallationHistory
from .installation_profile import fingerprint, source_key
from .observe_store import instant, utc_text

_LOGGER = logging.getLogger(__name__)
BLOCK = timedelta(days=7)
YIELD = 0.25


def evaluate(profile, hours, stop):
    """Only compare. Never convert an RC model to regression coefficients."""
    result = room_physics_fit.fit(profile, hours, cancelled=stop.is_set)
    for zone in result["zones"].values():
        zone["comparison"] = (installation_policy._compare(zone["metrics"], installation_policy.DEFAULT)
                              if zone["status"] == "tested" else "insufficient")
    return result


class PhysicsSurvey:
    """Keep only the latest comparison in memory. Rebuild from source at startup."""

    def __init__(self, installation):
        self.parent = installation
        self.task = None
        self.stop = Event()
        self.result = None
        self.identity = None
        self.retry = None
        self.failed = False
        self.processed = self.total = 0

    @property
    def busy(self):
        return bool(self.task and not self.task.done())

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
        return dict(busy=self.busy, processed=self.processed, total=self.total, failed=self.failed,
                    result=self.result if key == self.identity else None)

    def schedule(self, *, force=False):
        p = self.parent
        key = self._key()
        cutoff = p.cutoff()
        if (not key or self.busy or p.task and not p.task.done()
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
        if self.busy:
            await asyncio.shield(self.task)

    async def _run(self, key, cutoff):
        p = self.parent
        try:
            profile, bindings = deepcopy(p._active), deepcopy(p._bindings())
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
            hours = []
            while cursor < cutoff:
                await asyncio.sleep(YIELD)
                verify()
                end = min(cutoff, cursor + BLOCK)
                rows = await reader.async_block(profile, bindings, cursor, end)
                hours.extend({"start": row["start"], "zones": row["zones"], "duties": row["duties"]}
                             for row in rows["hours"])
                self.processed = len(hours)
                cursor = end
            verify()
            result = await p.hass.async_add_executor_job(partial(evaluate, profile, hours, self.stop))
            verify()
            self.result = dict(result, through=utc_text(cutoff), model="room-rc-1")
            self.retry = cutoff + timedelta(days=9 if hours else 1)
        except InterruptedError:
            self.retry = None
        except Exception:
            self.failed = True
            _LOGGER.exception("Passive room comparison failed. Keeping existing forecasts")
