"""Read-only, indexed Recorder queries for the installation survey.

Loaded in Recorder's executor. Keep the actual timestamps of predecessors,
including all rows tied at the boundary, and stream only one signal at a time.
"""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

from homeassistant.components.recorder.const import DOMAIN as RECORDER
from homeassistant.components.recorder.db_schema import (
    SHARED_ATTR_OR_LEGACY_ATTRIBUTES, RecorderRuns, StateAttributes, States, StatesMeta, Statistics, StatisticsMeta,
)
from homeassistant.components.recorder.models import StatisticMeanType, process_timestamp
from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT
from homeassistant.util.json import json_loads_object
from homeassistant.util.unit_conversion import PowerConverter, TemperatureConverter
from sqlalchemy import BigInteger, cast, or_, select

HOUR = timedelta(hours=1)


def _time(stamp):
    return datetime.fromtimestamp(stamp, UTC)


def _supported(kind, unit_class, unit):
    if kind.endswith("_temperature"):
        return unit_class in (None, TemperatureConverter.UNIT_CLASS) and unit in TemperatureConverter.VALID_UNITS
    if kind == "power":
        return unit_class in (None, PowerConverter.UNIT_CLASS) and unit in ("W", "kW")
    return kind == "co2" and unit_class is None and unit == "ppm"


def sources(session, targets, end):
    """Resolve current metadata only for eligible identities and requested means."""
    eligible = {t.entity_id: t for t in targets if t.identity_start < end}
    if not eligible:
        return {}, {}
    raw = dict(session.execute(select(StatesMeta.entity_id, StatesMeta.metadata_id)
                               .where(StatesMeta.entity_id.in_(eligible))).all())
    meta = StatisticsMeta
    query = select(meta.statistic_id, meta.id, meta.unit_class, meta.unit_of_measurement).where(
        meta.statistic_id.in_([key for key, t in eligible.items() if not t.step]),
        meta.source == RECORDER, meta.mean_type == StatisticMeanType.ARITHMETIC,
    )
    means = {key: (row_id, unit) for key, row_id, unit_class, unit in session.execute(query)
             if _supported(eligible[key].kind, unit_class, unit)}
    return raw, means


def _statistics(metadata_id, lower, end):
    return select(Statistics.start_ts, Statistics.mean).where(
        Statistics.metadata_id == metadata_id,
        Statistics.start_ts >= lower.timestamp(), Statistics.start_ts <= (end - HOUR).timestamp(),
        # Keep the indexed range above, then reject partial or shifted bins.
        cast(Statistics.start_ts / 3600, BigInteger) * 3600 == Statistics.start_ts,
        Statistics.mean.is_not(None),
    )


def inventory(session, targets, end):
    """Two indexed edge lookups per source, independent of history length."""
    raw, means = sources(session, targets, end)
    starts, signals = [], {}
    for target in targets:
        key, lower = target.entity_id, target.identity_start
        stop = min(end, target.identity_end) if target.identity_end else end
        item = signals[target.alias] = dict(
            signal_id=target.signal_id, entity_id=key, kind=target.kind, identity_start=lower.isoformat(),
            raw_start=None, raw_end=None, statistics_start=None, statistics_end=None, status="empty",
        )
        if key in raw:
            at = States.last_updated_ts
            query = select(at).where(States.metadata_id == raw[key], at >= lower.timestamp(), at < stop.timestamp())
            first = session.scalar(query.order_by(at).limit(1))
            if first is not None:
                starts.append(_time(first))
                item.update(raw_start=starts[-1].isoformat(), status="available",
                            raw_end=_time(session.scalar(query.order_by(at.desc()).limit(1))).isoformat())
        if key in means:
            query = _statistics(means[key][0], lower, stop)
            first = session.scalar(query.order_by(Statistics.start_ts).limit(1))
            if first is not None:
                last = session.scalar(query.order_by(Statistics.start_ts.desc()).limit(1))
                starts.append(_time(first))
                item.update(statistics_start=starts[-1].isoformat(), status="available",
                            statistics_end=(_time(last) + HOUR).isoformat())
    start = min(starts).replace(minute=0, second=0, microsecond=0).isoformat() if starts else None
    return dict(start=start, signals=signals)


def means(session, metadata, lower, end):
    row_id, unit = metadata
    for stamp, value in session.execute(_statistics(row_id, lower, end)):
        yield _time(stamp), value, unit


def runs(session, start, end):
    """A state must not be carried over a stop, restart or unverified shutdown."""
    query = select(RecorderRuns.start, RecorderRuns.end).where(
        RecorderRuns.start < end, or_(RecorderRuns.end.is_(None), RecorderRuns.end > start),
        RecorderRuns.closed_incorrect.is_(False),
    ).order_by(RecorderRuns.start)
    return [(process_timestamp(a), process_timestamp(b) or end) for a, b in session.execute(query)]


def events(session, row_id, lower, start, end, *, measured=False, wind=False):
    """Read the real predecessor and range, including removals and attribute changes."""
    at = States.last_updated_ts
    floor = lower.timestamp()
    if lower < start:
        previous = session.scalar(select(at).where(
            States.metadata_id == row_id, at >= floor, at < start.timestamp(),
        ).order_by(at.desc()).limit(1))
        # HA stores sub-microsecond fractions. A datetime round trip here
        # could move the inclusive lower edge past the predecessor itself.
        floor = start.timestamp() if previous is None else previous
    query = (
        select(at, States.state, SHARED_ATTR_OR_LEGACY_ATTRIBUTES)
        .select_from(States).outerjoin(StateAttributes, StateAttributes.attributes_id == States.attributes_id)
        .where(States.metadata_id == row_id, at >= floor, at < end.timestamp())
        .order_by(at).execution_options(yield_per=512)
    )
    for stamp, state, encoded in session.execute(query):
        try:
            attributes = json_loads_object(encoded) if encoded else {}
        except ValueError:
            attributes = {"restored": True}
        unit = attributes.get(ATTR_UNIT_OF_MEASUREMENT)
        if (attributes.get("restored") or unit is not None and not isinstance(unit, str)
                or measured and (attributes.get("assumed_state") or attributes.get("optimistic"))):
            state, unit = None, None
        if wind:
            from .room_air_wind import speed
            state, unit = speed(state, attributes), "m/s"
        yield _time(stamp), state, unit
