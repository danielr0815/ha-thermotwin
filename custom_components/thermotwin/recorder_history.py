"""Verify live Recorder storage and read scoped room forecast history."""

from __future__ import annotations

import asyncio
import logging
from bisect import bisect_left
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from math import isfinite
from time import monotonic

from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT, EVENT_STATE_CHANGED, UnitOfTemperature
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import DATA_INSTANCE
from homeassistant.util.unit_conversion import TemperatureConverter

from . import room_forecast
from .observe_quality import PRESENCE_KINDS
from .observe_store import instant

_LOGGER = logging.getLogger(__name__)
_WINDOW = timedelta(hours=24)
_HOUR = timedelta(hours=1)
_CACHE_AGE = timedelta(seconds=30)
_FULL_REFRESH = timedelta(minutes=30)
_COMMIT_OVERLAP = timedelta(minutes=2)
_PROOF_LEASE = timedelta(seconds=90)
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
    presence: bool = False


@dataclass(frozen=True)
class _Query:
    recorder: object
    targets: dict[str, _Target]
    end: datetime
    revision: int
    started: float
    future: asyncio.Future
    forecast_kinds: dict[str, str] | None = None

    def matches(self, recorder, targets, revision, forecast_kinds=None):
        return (
            self.recorder is recorder and self.targets == targets and self.revision == revision
            and self.forecast_kinds == forecast_kinds
        )


@dataclass(frozen=True)
class _Snapshot:
    query: _Query
    history: dict
    raw_complete: bool
    full_started: float


@dataclass(frozen=True)
class _Proof:
    query: _Query
    proven: set[str]


def _hour(at):
    return at.replace(minute=0, second=0, microsecond=0)


class RecorderHistory:
    """Keep live storage proof independent of the recent model snapshot."""

    def __init__(self, hass, entry_id):
        self.hass = hass
        self.entry_id = entry_id
        self._snapshot = None
        self._history_job = None
        self._history_revision = 0
        self._proof_job = None
        self._proof_revision = 0
        self._proof = None
        self.status = "unavailable"

    def clear(self):
        self.invalidate_snapshot()
        self.invalidate_proof()

    def invalidate_snapshot(self):
        self._snapshot = None
        self._history_revision += 1
        self.status = "unavailable"

    def invalidate_proof(self):
        self._proof = None
        self._proof_revision += 1

    def supports_live(self, binding):
        recorder = self.hass.data.get(DATA_INSTANCE)
        if self._proof or self._proof_job or self._snapshot or self._history_job:
            self._invalidate_changed_scopes(recorder, {binding["signal_id"]: binding}, single=True)
        proof = self._proof
        return bool(
            proof and binding["signal_id"] in proof.proven
            and monotonic() - proof.query.started <= _PROOF_LEASE.total_seconds()
        )

    def forget_live(self, signal_id):
        if self._proof and signal_id in self._proof.proven:
            self._proof.proven.discard(signal_id)
            self._proof_revision += 1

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
            binding.get("config_version", 1), presence=binding["kind"] in PRESENCE_KINDS,
        )

    @staticmethod
    def _forecast_kinds(profile):
        expected = room_forecast.required_entities(profile)
        return {signal: expected[entity] for entity, signal in profile["signal_ids"].items() if entity in expected}

    def _targets(self, recorder, bindings, end, forecast_kinds=None):
        return {
            signal: target for signal, binding in bindings.items()
            if (forecast_kinds is None or forecast_kinds.get(signal) == binding["kind"])
            and (target := self._target(recorder, binding)) is not None and target.identity_start < end
        }

    def _scope_changed(self, query, recorder, bindings, *, single):
        if query.recorder is not recorder or not self._current(recorder):
            return True
        if query.forecast_kinds is None and not self._recording(recorder):
            return True
        actual = self._targets(recorder, bindings, query.end, query.forecast_kinds)
        if single:
            return any(actual.get(signal) != query.targets.get(signal) for signal in bindings)
        return actual != query.targets

    def _invalidate_changed_scopes(self, recorder, bindings, *, single=False):
        # Every observation can disqualify an older query, even if its scope later returns.
        history = self._history_job[0] if self._history_job else None
        proof = self._proof_job
        if (
            self._snapshot and self._scope_changed(self._snapshot.query, recorder, bindings, single=single)
            or history and history.revision == self._history_revision
            and self._scope_changed(history, recorder, bindings, single=single)
        ):
            self.invalidate_snapshot()
        if (
            self._proof and self._scope_changed(self._proof.query, recorder, bindings, single=single)
            or proof and proof.revision == self._proof_revision
            and self._scope_changed(proof, recorder, bindings, single=single)
        ):
            self.invalidate_proof()

    async def async_probe(self, bindings, end):
        """Verify an actual Recorder row for each eligible live measurement."""
        recorder = self.hass.data.get(DATA_INSTANCE)
        self._invalidate_changed_scopes(recorder, bindings)
        if not self._recording(recorder):
            self.invalidate_proof()
            return
        targets = self._targets(recorder, bindings, end)
        if not targets:
            self.invalidate_proof()
            return
        job = self._proof_job
        if job is not None:
            if (
                job.revision == self._proof_revision and not job.matches(recorder, targets, self._proof_revision)
            ):
                # Returning to the original scope cannot validate a job that crossed a scope change.
                self.invalidate_proof()
            if not job.future.done():
                return
            self._proof_job = None
            if (
                job.matches(recorder, targets, self._proof_revision)
                and timedelta(0) <= end - job.end <= _PROOF_LEASE
                and monotonic() - job.started <= _PROOF_LEASE.total_seconds()
                and self._store_proof(job)
            ):
                return
        job = self._proof_job = self._submit(
            recorder, targets, end, self._proof_revision, _read_proof, recorder, tuple(targets.values()), end
        )
        if job is None:
            self._proof = None
            return
        await asyncio.wait((job.future,), timeout=_QUERY_TIMEOUT)
        if self._proof_job is job and job.future.done():
            self._invalidate_changed_scopes(self.hass.data.get(DATA_INSTANCE), bindings)
            self._proof_job = None
            self._store_proof(job)

    def _store_proof(self, job):
        if job.revision != self._proof_revision or not self._recording(job.recorder):
            return False
        entities = self._result(job)
        if entities is None:
            self._proof = None
            return False
        self._proof = _Proof(job, {signal for signal, target in job.targets.items() if target.entity_id in entities})
        return True

    async def async_read(self, profile, bindings, end, *, exact=False):
        recorder = self.hass.data.get(DATA_INSTANCE)
        self._invalidate_changed_scopes(recorder, bindings)
        if profile is None or profile.get("schema_version") != 2 or not self._current(recorder):
            self.invalidate_snapshot()
            return {}
        forecast_kinds = self._forecast_kinds(profile)
        targets = self._targets(recorder, bindings, end, forecast_kinds)
        if not targets:
            self.invalidate_snapshot()
            return {}
        pending = self._history_job
        if pending is not None:
            job, _ = pending
            if (
                job.revision == self._history_revision
                and not job.matches(recorder, targets, self._history_revision, forecast_kinds)
            ):
                self.invalidate_snapshot()
        revision = self._history_revision
        snapshot = self._snapshot
        if snapshot and not snapshot.query.matches(recorder, targets, revision, forecast_kinds):
            snapshot = self._snapshot = None
        if snapshot and self._fresh(snapshot, end, exact=exact):
            self.status = "ready"
            return snapshot.history
        if pending is not None:
            job, full_started = pending
            if not job.future.done():
                self.status = "loading"
                return {}
            self._history_job = None
            if job.matches(recorder, targets, revision, forecast_kinds) and job.end <= end:
                recovered = self._store_snapshot(job, full_started)
                if recovered is not None:
                    snapshot = recovered
                    if self._fresh(snapshot, end, exact=True):
                        self.status = "ready"
                        return snapshot.history

        seed, overlap = self._seed(snapshot, recorder, end)
        job = self._submit(
            recorder, targets, end, revision, _read, self.hass, tuple(targets.values()), end, seed, overlap,
            forecast_kinds=forecast_kinds,
        )
        if job is None:
            self.status = "error"
            return {}
        full_started = seed.full_started if seed is not None else job.started
        pending = self._history_job = (job, full_started)
        self.status = "loading"
        await asyncio.wait((job.future,), timeout=_QUERY_TIMEOUT)
        if self._history_job is not pending:
            return {}
        if not job.future.done():
            if revision == self._history_revision:
                self.status = "timeout"
            return {}
        self._invalidate_changed_scopes(self.hass.data.get(DATA_INSTANCE), bindings)
        self._history_job = None
        if (
            revision != self._history_revision or not self._current(recorder)
            or forecast_kinds != self._forecast_kinds(profile)
        ):
            if revision == self._history_revision:
                self.invalidate_snapshot()
            return {}
        snapshot = self._store_snapshot(job, full_started)
        self.status = "ready" if snapshot and snapshot.raw_complete else "error"
        return snapshot.history if snapshot is not None else {}

    @staticmethod
    def _fresh(snapshot, end, *, exact):
        saved = snapshot.query
        return snapshot.raw_complete and monotonic() - saved.started <= _CACHE_AGE.total_seconds() and (
            saved.end == end
            or not exact and _hour(saved.end) == _hour(end)
            and timedelta(0) < end - saved.end <= _CACHE_AGE
        )

    @staticmethod
    def _seed(snapshot, recorder, end):
        overlap = max(_COMMIT_OVERLAP, timedelta(seconds=2 * getattr(recorder, "commit_interval", 0)))
        if (
            snapshot is not None and snapshot.raw_complete
            and end - _WINDOW < snapshot.query.end - overlap <= end - overlap
            and monotonic() - snapshot.full_started <= _FULL_REFRESH.total_seconds()
        ):
            return snapshot, overlap
        return None, overlap

    def _store_snapshot(self, job, full_started):
        result = self._result(job)
        if result is None:
            return None
        history, raw_complete = result
        snapshot = _Snapshot(job, history, raw_complete, full_started)
        if raw_complete:
            self._snapshot = snapshot
        return snapshot

    def _current(self, recorder):
        return recorder is self.hass.data.get(DATA_INSTANCE) and self._ready(recorder)

    def _recording(self, recorder):
        return (
            self._current(recorder) and recorder.recording and EVENT_STATE_CHANGED not in recorder.exclude_event_types
        )

    @staticmethod
    def _submit(recorder, targets, end, revision, query, *args, forecast_kinds=None):
        try:
            started = monotonic()
            future = recorder.async_add_executor_job(query, *args)
            future.add_done_callback(_consume_error)
            return _Query(recorder, targets, end, revision, started, future, forecast_kinds)
        except Exception:
            _LOGGER.debug("Recorder history query unavailable")
            return None

    @staticmethod
    def _result(job):
        try:
            return None if job.future.cancelled() else job.future.result()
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


def _read(hass, targets, end, seed=None, overlap=_COMMIT_OVERLAP):
    """Run on Recorder's executor. Keep only the values needed by the model."""
    start = end - _WINDOW
    result = {}
    raw_complete = False
    try:
        if seed is None:
            raw_complete = _read_events(hass, targets, start, end, result)
        else:
            refresh = seed.query.end - overlap
            _read_events(hass, targets, refresh, end, result, include_predecessor=False)
            _prepend_cached_events(seed.history, start, refresh, result)
            raw_complete = True
    except Exception:
        result.clear()
        _LOGGER.debug("Recorder state history unavailable for room forecasts")
    try:
        _read_means(hass, targets, start, end, result)
    except Exception:
        _LOGGER.debug("Recorder hourly statistics unavailable for room forecasts")
    return result, raw_complete


def _read_events(hass, targets, start, end, result, *, include_predecessor=True):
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
            state = "unknown" if target.presence and row.attributes.get("restored") else row.state
            events.append((at, state, unit if isinstance(unit, str) else None))
        if events:
            signal = result.setdefault(target.signal_id, {"events": [], "means": {}})
            signal["events"] = sorted(events, key=lambda event: event[0])

    if not include_predecessor:
        return True
    try:
        predecessors = _read_predecessors(hass, targets, start)
    except Exception:
        _LOGGER.debug("Recorder forecast predecessors unavailable")
        return False
    for target in targets:
        previous = [
            event for event in predecessors.get(target.entity_id, ())
            if target.identity_start <= event[0] < start
        ]
        if previous:
            signal = result.setdefault(target.signal_id, {"events": [], "means": {}})
            signal["events"][:0] = previous
    return True


def _prepend_cached_events(history, start, refresh, result):
    """Keep retained raw rows and their true predecessor before the moving window."""
    for signal_id, signal in history.items():
        events = signal["events"]
        first = bisect_left(events, start, key=lambda event: event[0])
        last = bisect_left(events, refresh, lo=first, key=lambda event: event[0])
        if first:
            first = bisect_left(events, events[first - 1][0], hi=first, key=lambda event: event[0])
        if first < last:
            combined = result.setdefault(signal_id, {"events": [], "means": {}})
            combined["events"][:0] = events[first:last]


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
    presence = {t.entity_id for t in targets if t.presence}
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
                    attrs = json_loads_object(attributes) if attributes else {}
                    unit = attrs.get(ATTR_UNIT_OF_MEASUREMENT)
                    if entity in presence and attrs.get("restored"):
                        state = "unknown"
                except ValueError:
                    unit = None
                    if entity in presence:
                        state = "unknown"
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
