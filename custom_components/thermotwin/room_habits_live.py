"""Low-priority, read-only survey. Never retain a second raw measurement store."""

import asyncio
import logging
from dataclasses import replace
from datetime import datetime, timedelta

from homeassistant.helpers.recorder import DATA_INSTANCE, session_scope

from . import room_air_wind, room_habits
from .installation_history import InstallationHistory
from .observe_quality import _Span
from .project_data import project_job
from .recorder_merge import _raw_samples, RECORDER_RAW

_LOGGER = logging.getLogger(__name__)
HOUR = timedelta(hours=1)


def _block(recorder, scope, start, end):
    from . import installation_history_db as db

    with session_scope(session=recorder.get_session(), read_only=True) as session:
        if start is None:
            rows = db.inventory(session, scope.targets, end)["signals"].values()
            return min(
                (
                    datetime.fromisoformat(r["raw_start"])
                    for r in rows
                    if r["kind"] == "window_contact" and r["raw_start"]
                ),
                default=end,
            )
        raw, _ = db.sources(session, scope.targets, end)
        runs = db.runs(session, start, end)
        spans = {}
        for target in scope.targets:
            if target.entity_id not in raw:
                continue
            events = db.events(session, raw[target.entity_id], target.identity_start, start, end, measured=True,
                               wind=target.alias == room_air_wind.WIND)
            samples = iter(_raw_samples(events, target.mapping))
            current = next(samples, None)
            values = spans[target.alias] = []
            index = 0
            while current:
                following = next(samples, None)
                while index < len(runs) and current.at >= runs[index][1]:
                    index += 1
                if current.value is not None and index < len(runs) and runs[index][0] <= current.at:
                    right = min(end, runs[index][1], following.at if following else end)
                    if target.age:
                        right = min(right, current.at + timedelta(seconds=target.age))
                    if max(start, current.at) < right:
                        values.append(
                            _Span(
                                max(current.at, start),
                                right,
                                current.value,
                                current.unit,
                                RECORDER_RAW,
                                "observed",
                                measurement_at=current.at if current.at < start else None,
                            )
                        )
                current = following
        for target, (source, until) in scope.proxies:
            # Merge the assumed state into the zone union only. Do not
            # manufacture a second independent pane for draft estimation.
            limit = until.replace(minute=0, second=0, microsecond=0)
            earlier = [replace(s, end=min(s.end, limit), origin="assumed", quality="window_proxy")
                       for s in spans.get(source, ()) if s.start < limit and s.value in (0, 1)]
            if earlier:
                spans[target] = earlier + spans.get(target, [])
        return spans


def _merge(previous, new, start, earliest):
    return {
        key: tuple(
            [
                item
                for item in old
                if earliest <= (item.start if isinstance(item, room_habits.Episode) else item[0]) < start
            ]
            + fresh
            for old, fresh in zip(previous.get(key, ([], [])), data, strict=True)
        )
        for key, data in new.items()
    }


class Habits:
    """Replace only the unfinalised tail. Rebuild on restart or scope change."""

    def __init__(self, observer):
        self.observer = observer
        self.reader = InstallationHistory(observer)
        self.task = self.scope = self.profile = self.zone = self.through = None
        self.examples = {}
        self.model = {}
        self.stopped = False
        self.failed = False

    def _identity(self, profile, now):
        scope = self.reader.scope(
            profile,
            self.observer.bindings.values(),
            now.replace(minute=0, second=0, microsecond=0),
            airing=True,
        )
        return scope, self.observer.hass.config.time_zone

    def schedule(self, profile, now, *, rebuild=False):
        if self.stopped or not profile or profile.get("schema_version") != 2 or profile.get("starter"):
            return None
        try:
            scope, zone = self._identity(profile, now)
        except (RuntimeError, ValueError, KeyError):
            return None
        cutoff = (now - timedelta(minutes=2)).replace(minute=0, second=0, microsecond=0)
        same = (scope, zone, profile) == (self.scope, self.zone, self.profile)
        if not same:
            self.model, self.examples, self.through = {}, {}, None
            self.scope, self.zone, self.profile = scope, zone, profile
        if (self.task is None or self.task.done()) and (rebuild or not self.through or cutoff > self.through):
            self.failed = False
            self.task = self.observer.hass.async_create_background_task(
                self._refresh(profile, scope, zone, cutoff, rebuild), "ThermoTwin passive airing history"
            )
        if not self.model:
            return None
        wind = room_air_wind.current(self.observer.hass, scope, now)
        if wind:
            return {k: dict(v, wind=wind) for k, v in self.model.items()}, zone
        return self.model, zone

    async def close(self):
        self.stopped = True
        if self.task and not self.task.done():
            self.task.cancel()
            await asyncio.gather(self.task, return_exceptions=True)

    async def _refresh(self, profile, scope, zone, cutoff, rebuild=False):
        hass = self.observer.hass
        try:
            recorder = hass.data[DATA_INSTANCE]
            earliest = await recorder.async_add_executor_job(_block, recorder, scope, None, cutoff)
            earliest = earliest.replace(minute=0, second=0, microsecond=0) if earliest != cutoff else cutoff
            cursor = max(earliest, self.through - 6 * HOUR) if self.through and not rebuild else earliest
            examples = {} if rebuild else self.examples
            while cursor < cutoff:
                if self.stopped or self.profile != profile or (scope, zone) != self._identity(profile, cutoff):
                    return
                end = min(cutoff, cursor + 7 * 24 * HOUR)
                spans = await recorder.async_add_executor_job(
                    _block, recorder, scope, cursor - 3 * HOUR, min(cutoff, end + 3 * HOUR)
                )
                rows = await hass.async_add_executor_job(room_habits.collect, profile, spans, cursor, end, zone)
                examples = await hass.async_add_executor_job(_merge, examples, rows, cursor, earliest)
                cursor = end
            model = (
                await hass.async_add_executor_job(room_habits.train, examples, cutoff)
                if earliest < cutoff
                else {}
            )
            active = await project_job(hass, self.observer.store.room_forecast_profile)
            if (
                not self.stopped
                and self.profile == profile
                and (scope, zone) == self._identity(profile, cutoff)
                and profile == active
                and (scope, zone) == (self.scope, self.zone)
            ):
                self.examples, self.model, self.through = examples, model, cutoff
        except Exception as error:
            self.failed = True
            _LOGGER.warning("Passive window learning deferred (%s)", type(error).__name__)
