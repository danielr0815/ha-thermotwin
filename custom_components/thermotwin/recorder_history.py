"""Verify live Recorder storage and read scoped room forecast history."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from math import isfinite

from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT, EVENT_STATE_CHANGED, UnitOfTemperature
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import DATA_INSTANCE
from homeassistant.util.unit_conversion import TemperatureConverter

from . import room_forecast
from .observe_store import instant

_LOGGER = logging.getLogger(__name__)
_WINDOW = timedelta(hours=24)
_HOUR = timedelta(hours=1)
_CACHE_AGE = timedelta(seconds=30)
_QUERY_TIMEOUT = 5
_PREDECESSOR_BATCH = 100
_TEMPERATURES = {"room_temperature", "outdoor_temperature", "supply_temperature", "return_temperature"}


@dataclass(frozen=True)
class _Target:
    signal_id: str
    entity_id: str
    registry_id: str
    identity_start: datetime
    temperature: bool
    config_version: int = 1


def _hour(at):
    return at.replace(minute=0, second=0, microsecond=0)


class RecorderHistory:
    """Keep live storage proof independent of the recent model snapshot."""

    def __init__(self, hass, entry_id):
        self.hass = hass
        self.entry_id = entry_id
        self._snapshot = None
        self._job = None
        self._proof = None

    def clear(self):
        self.invalidate_snapshot()
        self.invalidate_proof()

    def invalidate_snapshot(self):
        self._snapshot = None

    def invalidate_proof(self):
        self._proof = None

    def supports_live(self, binding):
        recorder = self.hass.data.get(DATA_INSTANCE)
        proof = self._proof
        target = proof[1].get(binding["signal_id"]) if proof and proof[0] is recorder else None
        return bool(
            target is not None and self._recording(recorder) and target == self._target(recorder, binding)
        )

    def forget_live(self, signal_id):
        if self._proof:
            self._proof[1].pop(signal_id, None)

    def _target(self, recorder, binding):
        if not (
            binding.get("enabled") and binding.get("live")
            and binding["source"] == "ha-local" and binding["origin"] == "observed"
            and binding["kind"] != "weather_forecast"
        ):
            return None
        entity_id = binding["entity_id"]
        registered = er.async_get(self.hass).async_get(entity_id)
        if (
            registered is None or registered.id != binding.get("registry_id")
            or registered.config_entry_id == self.entry_id or registered.disabled
            or (recorder.entity_filter is not None and not recorder.entity_filter(entity_id))
        ):
            return None
        # A matching name is insufficient for rows recorded by a previous owner.
        # Recorder may migrate names on rename but can encounter name collisions.
        lower = instant(registered.created_at)
        if aliases := binding.get("aliases"):
            lower = max(lower, instant(aliases[-1]["until"]))
        return _Target(
            binding["signal_id"], entity_id, registered.id, lower, binding["kind"] in _TEMPERATURES,
            binding.get("config_version", 1),
        )

    def _live_targets(self, recorder, bindings, end):
        return tuple(
            target for binding in bindings.values()
            if (target := self._target(recorder, binding)) is not None and target.identity_start < end
        )

    def _forecast_targets(self, recorder, profile, bindings, end):
        expected = room_forecast.required_entities(profile)
        targets = []
        for entity, signal in sorted(profile["signal_ids"].items()):
            binding = bindings.get(signal)
            if not binding or binding["kind"] != expected.get(entity):
                continue
            target = self._target(recorder, binding)
            if target is not None and target.identity_start < end:
                targets.append(target)
        return tuple(targets)

    async def async_probe(self, bindings, end):
        """Verify an actual Recorder row for each eligible live measurement."""
        recorder = self.hass.data.get(DATA_INSTANCE)
        if not self._recording(recorder):
            self.invalidate_proof()
            return
        targets = self._live_targets(recorder, bindings, end)
        if not targets:
            self.invalidate_proof()
            return
        if self._job is not None and not self._job.done():
            # A previous query has timed out and is still occupying the executor job.
            self.invalidate_proof()
            return
        entities = await self._async_query(recorder, _read_proof, recorder, targets, end)
        if entities is None or not self._recording(recorder):
            self.invalidate_proof()
            return
        proven = {target for target in targets if target.entity_id in entities}
        self._proof = recorder, {
            target.signal_id: target
            for target in self._live_targets(recorder, bindings, end) if target in proven
        }

    async def async_read(self, profile, bindings, end, *, exact=False):
        recorder = self.hass.data.get(DATA_INSTANCE)
        if profile is None or profile.get("schema_version") != 2 or not self._current(recorder):
            self.invalidate_snapshot()
            return {}
        targets = self._forecast_targets(recorder, profile, bindings, end)
        if not targets:
            self.invalidate_snapshot()
            return {}
        if self._snapshot:
            saved_recorder, saved_targets, saved_end, history = self._snapshot
            if saved_recorder is recorder and saved_targets == targets and (
                saved_end == end
                or not exact and _hour(saved_end) == _hour(end) and timedelta(0) < end - saved_end <= _CACHE_AGE
            ):
                return history
        self.invalidate_snapshot()
        if self._job is not None and not self._job.done():
            # A timed-out job may still be running in Recorder's thread pool.
            return {}
        history = await self._async_query(recorder, _read, self.hass, targets, end)
        if (
            history is None or not self._current(recorder)
            or targets != self._forecast_targets(recorder, profile, bindings, end)
        ):
            return {}
        self._snapshot = recorder, targets, end, history
        return history

    def _current(self, recorder):
        return recorder is self.hass.data.get(DATA_INSTANCE) and self._ready(recorder)

    def _recording(self, recorder):
        return (
            self._current(recorder) and recorder.recording and EVENT_STATE_CHANGED not in recorder.exclude_event_types
        )

    async def _async_query(self, recorder, query, *args):
        try:
            self._job = job = recorder.async_add_executor_job(query, *args)
            job.add_done_callback(_consume_error)
            done, _ = await asyncio.wait((job,), timeout=_QUERY_TIMEOUT)
            return job.result() if done and not job.cancelled() else None
        except Exception:
            _LOGGER.debug("Recorder history query unavailable")
            return None

    @staticmethod
    def _ready(recorder):
        if recorder is None or not recorder.enabled:
            return False
        ready = recorder.async_db_ready
        return ready.done() and not ready.cancelled() and ready.exception() is None and ready.result()


def _consume_error(future):
    if not future.cancelled():
        future.exception()


def _read(hass, targets, end):
    """Run on Recorder's executor. Keep only the values needed by the model."""
    start = end - _WINDOW
    result = {}
    try:
        _read_events(hass, targets, start, end, result)
    except Exception:
        result.clear()
        _LOGGER.debug("Recorder state history unavailable for room forecasts")
    try:
        _read_means(hass, targets, start, end, result)
    except Exception:
        _LOGGER.debug("Recorder hourly statistics unavailable for room forecasts")
    return result


def _read_events(hass, targets, start, end, result):
    from homeassistant.components.recorder.history import get_significant_states

    states = get_significant_states(
        hass,
        start - timedelta(microseconds=1),
        end,
        entity_ids=sorted({target.entity_id for target in targets}),
        include_start_time_state=False,
        significant_changes_only=False,
    )
    for target in targets:
        events = []
        for row in states.get(target.entity_id, ()):
            if row.entity_id != target.entity_id or not isinstance(row.state, str):
                continue
            at = instant(row.last_updated)
            if not max(start, target.identity_start) <= at < end:
                continue
            unit = row.attributes.get(ATTR_UNIT_OF_MEASUREMENT)
            events.append((at, row.state, unit if isinstance(unit, str) else None))
        if events:
            signal = result.setdefault(target.signal_id, {"events": [], "means": {}})
            signal["events"] = sorted(events, key=lambda event: event[0])

    try:
        predecessors = _read_predecessors(hass, targets, start)
    except Exception:
        _LOGGER.debug("Recorder forecast predecessors unavailable")
        return
    for target in targets:
        previous = [
            event for event in predecessors.get(target.entity_id, ())
            if target.identity_start <= event[0] < start
        ]
        if previous:
            signal = result.setdefault(target.signal_id, {"events": [], "means": {}})
            signal["events"][:0] = previous


def _predecessor_batches(targets, end):
    lower_bounds = {
        target.entity_id: target.identity_start.timestamp()
        for target in targets if target.identity_start < end
    }
    entity_ids = sorted(lower_bounds)
    for index in range(0, len(entity_ids), _PREDECESSOR_BATCH):
        yield {entity: lower_bounds[entity] for entity in entity_ids[index:index + _PREDECESSOR_BATCH]}


def _read_proof(recorder, targets, end):
    """Return only entity IDs backed by a real row within their identity interval."""
    from homeassistant.components.recorder.db_schema import States, StatesMeta
    from homeassistant.helpers.recorder import session_scope
    from sqlalchemy import case, select

    end_ts = end.timestamp()
    proven = set()
    # Bind this query to the same Recorder instance that the observer verified.
    with session_scope(session=recorder.get_session(), read_only=True) as session:
        for batch in _predecessor_batches(targets, end):
            last_state = (
                select(States.state)
                .where(
                    States.metadata_id == StatesMeta.metadata_id,
                    States.last_updated_ts < end_ts,
                    States.last_updated_ts >= case(batch, value=StatesMeta.entity_id),
                )
                .order_by(States.last_updated_ts.desc(), States.state_id.desc())
                .limit(1)
                .correlate(StatesMeta)
                .scalar_subquery()
            )
            statement = select(StatesMeta.entity_id).where(StatesMeta.entity_id.in_(batch), last_state.is_not(None))
            proven.update(session.scalars(statement))
    return proven


def _read_predecessors(hass, targets, start):
    """Read the actual last row before the window, bounded by the current identity."""
    from homeassistant.components.recorder.db_schema import (
        SHARED_ATTR_OR_LEGACY_ATTRIBUTES,
        StateAttributes,
        States,
        StatesMeta,
    )
    from homeassistant.helpers.recorder import session_scope
    from homeassistant.util.json import json_loads_object
    from sqlalchemy import case, select

    # HA's include_start_time_state creates an artificial timestamp at the
    # query boundary. Use the same indexed lookup but retain the row timestamp.
    batches = tuple(_predecessor_batches(targets, start))
    if not batches:
        return {}
    before = start.timestamp()
    result = {}
    with session_scope(hass=hass, read_only=True) as session:
        for batch in batches:
            last_update = (
                select(States.last_updated_ts)
                .where(
                    States.metadata_id == StatesMeta.metadata_id,
                    States.last_updated_ts < before,
                    States.last_updated_ts >= case(batch, value=StatesMeta.entity_id),
                )
                .order_by(States.last_updated_ts.desc())
                .limit(1)
                .correlate(StatesMeta)
                .scalar_subquery()
            )
            statement = (
                select(StatesMeta.entity_id, States.last_updated_ts, States.state, SHARED_ATTR_OR_LEGACY_ATTRIBUTES)
                .select_from(StatesMeta)
                .join(States, (States.metadata_id == StatesMeta.metadata_id) & (States.last_updated_ts == last_update))
                .outerjoin(StateAttributes, StateAttributes.attributes_id == States.attributes_id)
                .where(StatesMeta.entity_id.in_(batch))
            )
            for entity, at, state, attributes in session.execute(statement):
                if not isinstance(state, str):
                    continue
                try:
                    unit = json_loads_object(attributes).get(ATTR_UNIT_OF_MEASUREMENT) if attributes else None
                except ValueError:
                    unit = None
                result.setdefault(entity, []).append(
                    (datetime.fromtimestamp(at, timezone.utc), state, unit if isinstance(unit, str) else None)
                )
    return result


def _read_means(hass, targets, start, end, result):
    from homeassistant.components.recorder.const import DOMAIN as RECORDER_DOMAIN
    from homeassistant.components.recorder.models import StatisticMeanType
    from homeassistant.components.recorder.statistics import get_metadata, statistics_during_period

    temperatures = {target.entity_id: target for target in targets if target.temperature}
    if not temperatures:
        return
    metadata = get_metadata(hass, statistic_ids=set(temperatures))
    selected = {
        entity: temperatures[entity] for entity, (_, meta) in metadata.items()
        if entity in temperatures
        and meta.get("source") == RECORDER_DOMAIN
        and meta.get("mean_type") == StatisticMeanType.ARITHMETIC
        and meta.get("unit_class") in (None, TemperatureConverter.UNIT_CLASS)
        and meta.get("unit_of_measurement") in TemperatureConverter.VALID_UNITS
    }
    if not selected:
        return
    means = statistics_during_period(
        hass, _hour(start), _hour(end), set(selected), "hour",
        {TemperatureConverter.UNIT_CLASS: UnitOfTemperature.CELSIUS}, {"mean"},
    )
    for entity, target in selected.items():
        buckets = {}
        for row in means.get(entity, ()):
            mean = row.get("mean")
            left = row.get("start")
            if type(mean) not in (int, float) or not isfinite(mean) or type(left) not in (int, float):
                continue
            # Reject an incomplete hour, including one straddling a registry identity boundary.
            if not max(start, target.identity_start).timestamp() <= left <= (end - _HOUR).timestamp():
                continue
            at = datetime.fromtimestamp(left, timezone.utc)
            if at == _hour(at) and row.get("end") == left + _HOUR.total_seconds():
                buckets[at] = float(mean)
        if buckets:
            signal = result.setdefault(target.signal_id, {"events": [], "means": {}})
            signal["means"] = buckets
