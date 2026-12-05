"""Resolve civil-time programs and UTC exceptions without Home Assistant state."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from dataclasses import dataclass, replace
from datetime import date, datetime, time, timedelta, timezone
from functools import lru_cache

from .configuration import Configuration, Override, Program, ProgramPoint, utc_time, validate_band, zone

_UTC = timezone.utc
_SECOND = timedelta(seconds=1)
_MICROSECOND = timedelta(microseconds=1)


@dataclass(frozen=True)
class _ProgramTimeline:
    times: tuple[datetime, ...]
    points: tuple[ProgramPoint, ...]
    nominal_changes: tuple[datetime, ...]
    minimum_changes: tuple[datetime, ...]


@dataclass(frozen=True)
class Band:
    nominal: float
    lower_offset: float
    upper_offset: float

    @property
    def minimum(self) -> float:
        return self.nominal - self.lower_offset

    @property
    def maximum(self) -> float:
        return self.nominal + self.upper_offset


@dataclass(frozen=True)
class Target(Band):
    deadline: datetime | None
    starts_at: datetime
    ends_at: datetime | None
    source: str
    source_id: str
    next_minimum: float | None = None
    next_maximum: float | None = None
    next_nominal: float | None = None
    next_lower_at: datetime | None = None
    incoming_conflict: bool = False
    outgoing_conflict: bool = False
    active_override_id: str | None = None
    displaced_override_ids: tuple[str, ...] = ()
    nominal_since: datetime | None = None
    minimum_since: datetime | None = None
    minimum_required_at: datetime | None = None


def _band(point: ProgramPoint) -> Band:
    return Band(point.nominal_c, point.minimum_offset_k, point.maximum_offset_k)


def _civil_instant(wall: datetime, tz) -> tuple[datetime, ...]:
    first = wall.replace(tzinfo=tz, fold=0).astimezone(_UTC)
    second = wall.replace(tzinfo=tz, fold=1).astimezone(_UTC)
    if first == second:
        return (first,)
    if first.astimezone(tz).replace(tzinfo=None) == wall:
        return first, second
    # In a spring gap all skipped points collapse to the first valid instant.
    return (_offset_transition(min(first, second), max(first, second), tz),)


def _offset_transition(left: datetime, right: datetime, tz) -> datetime:
    offset = left.astimezone(tz).utcoffset()
    while right - left > _SECOND:
        midpoint = left + timedelta(seconds=int((right - left).total_seconds()) // 2)
        if midpoint.astimezone(tz).utcoffset() == offset:
            left = midpoint
        else:
            right = midpoint
    return right


class _WeeklyClock:
    def __init__(self, program: Program, tz) -> None:
        self._tz = tz
        self._days = tuple(
            tuple(sorted(
                ((point.minute, point) for point in program.points if weekday in point.weekdays),
                key=lambda pair: pair[0],
            ))
            for weekday in range(1, 8)
        )
        self.week = lru_cache(maxsize=4)(self._week)

    def _wall_point(self, local: datetime) -> ProgramPoint:
        for index in range(8):
            weekday = (local.weekday() - index) % 7
            minute = local.hour * 60 + local.minute if index == 0 else 1439
            points = self._days[weekday]
            position = bisect_right(points, minute, key=lambda pair: pair[0])
            if position:
                return points[position - 1][1]
        raise ValueError("weekly program requires at least one point")

    def _week(self, monday: date) -> _ProgramTimeline:
        events = {}
        for days in range(-7, 15):
            day = monday + timedelta(days=days)
            midnight = datetime.combine(day, time())
            beginning = _civil_instant(midnight, self._tz)[0]
            ending = _civil_instant(midnight + timedelta(days=1), self._tz)[0]
            if ending > beginning and beginning.astimezone(self._tz).utcoffset() > (
                (ending - _SECOND).astimezone(self._tz).utcoffset()
            ):
                setback = _offset_transition(beginning, ending - _SECOND, self._tz)
                events[setback] = self._wall_point(setback.astimezone(self._tz))
            for minute, point in self._days[day.weekday()]:
                wall = midnight + timedelta(minutes=minute)
                for instant in _civil_instant(wall, self._tz):
                    events[instant] = point

        ordered = tuple(sorted(events.items()))
        nominal_changes, minimum_changes = [], []
        prior = _band(ordered[0][1])
        for instant, point in ordered[1:]:
            band = _band(point)
            if band.nominal != prior.nominal:
                nominal_changes.append(instant)
            if band.minimum != prior.minimum:
                minimum_changes.append(instant)
            prior = band
        return _ProgramTimeline(
            tuple(instant for instant, _ in ordered), tuple(point for _, point in ordered),
            tuple(nominal_changes), tuple(minimum_changes),
        )

    def at(self, instant: datetime) -> tuple[datetime, ProgramPoint]:
        timeline = self.timeline(instant)
        index = bisect_right(timeline.times, instant) - 1
        return timeline.times[index], timeline.points[index]

    def timeline(self, instant: datetime) -> _ProgramTimeline:
        local = instant.astimezone(self._tz)
        return self.week(local.date() - timedelta(days=local.weekday()))


def prepare_overrides(
    configuration: Configuration, previous: Configuration | None = None,
    *, now: datetime | None = None, restore: bool = False,
) -> Configuration:
    """Resolve immutable per-room override values on the basis at its start."""
    if not configuration.overrides:
        return configuration
    resolver = TargetResolver(configuration)
    rooms = {room.id: room for room in configuration.rooms}
    old = {entry.id: entry for entry in previous.overrides} if previous else {}
    revision = max((entry.revision for entry in old.values()), default=0)
    overrides = []
    restored_revisions = set()
    for entry in configuration.overrides:
        previous_entry = old.get(entry.id)
        unchanged = previous_entry is not None and entry.request() == previous_entry.request()
        started = previous_entry is not None and now is not None and previous_entry.starts_at <= now
        if unchanged and started:
            entry = previous_entry
        elif restore:
            if entry.revision < 1 or entry.revision in restored_revisions:
                raise ValueError("invalid stored override revision")
            restored_revisions.add(entry.revision)
        else:
            if not unchanged:
                revision += 1
            targets = {}
            for room_id, request in entry.targets.items():
                frozen = (
                    previous_entry.targets.get(room_id)
                    if started and entry.starts_at == previous_entry.starts_at else None
                )
                if frozen is not None and frozen.request() == request.request():
                    targets[room_id] = frozen
                    continue
                base = resolver.base(room_id, entry.starts_at)[1]
                nominal = request.nominal_c
                if nominal is None:
                    nominal = base.nominal + request.nominal_delta_k
                if entry.kind == "party" and nominal <= base.nominal:
                    raise ValueError("party target must exceed the base nominal temperature")
                targets[room_id] = replace(
                    request, resolved_nominal_c=nominal,
                    resolved_minimum_offset_k=base.lower_offset if request.minimum_offset_k is None else request.minimum_offset_k,
                    resolved_maximum_offset_k=base.upper_offset if request.maximum_offset_k is None else request.maximum_offset_k,
                )
            entry = replace(entry, revision=previous_entry.revision if unchanged else revision, targets=targets)
        for room_id, target in entry.targets.items():
            _validate_resolved(room_id, target, entry, rooms[room_id])
        overrides.append(entry)
    return replace(configuration, overrides=tuple(overrides))


def _validate_resolved(room_id, target, entry, room) -> None:
    nominal = target.resolved_nominal_c
    lower = target.resolved_minimum_offset_k
    upper = target.resolved_maximum_offset_k
    if nominal is None or lower is None or upper is None:
        raise ValueError(f"override {entry.id} has no resolved band for {room_id}")
    if (target.nominal_c is not None and nominal != target.nominal_c
        or target.minimum_offset_k is not None and lower != target.minimum_offset_k
        or target.maximum_offset_k is not None and upper != target.maximum_offset_k):
        raise ValueError(f"override {entry.id} resolved band contradicts its request")
    validate_band(room, nominal, lower, upper)


class TargetResolver:
    def __init__(self, configuration: Configuration) -> None:
        self.timezone = zone(configuration.timezone)
        self._recovery = timedelta(seconds=configuration.nominal_recovery_time_s)
        self._coast = timedelta(seconds=configuration.coast_max_s)
        self._programs = {program.id: _WeeklyClock(program, self.timezone) for program in configuration.programs}
        self._rooms = {room.id: room for room in configuration.rooms}
        self._overrides = {room.id: [] for room in configuration.rooms}
        for entry in configuration.overrides:
            for room_id in entry.room_ids:
                self._overrides[room_id].append(entry)
        self._override_events = {
            room_id: tuple(sorted({instant for entry in entries for instant in (entry.starts_at, entry.ends_at)}))
            for room_id, entries in self._overrides.items()
        }
        self._cache = {}

    def base(self, room_id: str, instant: datetime) -> tuple[datetime, Band]:
        start, point = self._programs[self._rooms[room_id].program_id].at(instant)
        return start, _band(point)

    def civil_day_start(self, day: date) -> datetime:
        return _civil_instant(datetime.combine(day, time()), self.timezone)[0]

    def civil_window_end(self, moment: datetime, end_minute: int) -> datetime:
        local_day = moment.astimezone(self.timezone).date()
        end = datetime.combine(local_day, time()) + timedelta(minutes=end_minute)
        return next(t for t in _civil_instant(end, self.timezone) if t > moment)

    def changes(self, room_id: str, start: datetime, end: datetime) -> tuple[datetime, ...]:
        """Return program and override timeline events within a single local week."""
        clock = self._programs[self._rooms[room_id].program_id]
        weekly_events = clock.timeline(start).times
        overrides = self._override_events[room_id]
        return tuple(sorted({
            instant for instant in weekly_events[bisect_right(weekly_events, start):bisect_left(weekly_events, end)]
            if not self._active(room_id, instant)
        } | set(overrides[bisect_right(overrides, start):bisect_left(overrides, end)])))

    def _active(self, room_id: str, instant: datetime) -> tuple[Override, ...]:
        return tuple(sorted(
            (entry for entry in self._overrides[room_id] if entry.starts_at <= instant < entry.ends_at),
            key=lambda entry: (entry.priority, entry.revision),
            reverse=True,
        ))

    def _override_span(self, room_id: str, instant: datetime, winner_id: str) -> tuple[datetime, datetime]:
        """Find the effective winner interval across changes to displaced overrides."""
        events = self._override_events[room_id]
        position = bisect_right(events, instant)
        first, last = position - 1, position
        while first > 0:
            preceding = self._active(room_id, events[first] - _MICROSECOND)
            if not preceding or preceding[0].id != winner_id:
                break
            first -= 1
        while last < len(events) - 1:
            following = self._active(room_id, events[last])
            if not following or following[0].id != winner_id:
                break
            last += 1
        return events[first], events[last]

    def _effective(self, room_id: str, instant: datetime) -> tuple[Band, str, str, tuple[Override, ...]]:
        entries = self._active(room_id, instant)
        if entries:
            override = entries[0]
            target = override.targets[room_id]
            return Band(target.resolved_nominal_c, target.resolved_minimum_offset_k, target.resolved_maximum_offset_k), (
                "override"
            ), override.id, entries
        _, point = self._programs[self._rooms[room_id].program_id].at(instant)
        return _band(point), "program", point.id, ()

    def resolve(self, room_id: str, moment: datetime) -> Target:
        """Return the effective band, the current nominal episode and the next lower band."""
        instant = utc_time(moment)
        if not 2 <= instant.year <= 9998:
            raise ValueError("target preview is outside the supported calendar")
        program_id = self._rooms[room_id].program_id
        override_times = self._override_events[room_id]
        key = ("room", room_id) if override_times else ("program", program_id)
        cached = self._cache.get(key)
        if cached is not None and cached[0] <= instant < cached[1]:
            return cached[2]

        timeline = self._programs[program_id].timeline(instant)
        program_times = timeline.times
        previous = bisect_right(program_times, instant)
        override_previous = bisect_right(override_times, instant)
        starts_at = max(program_times[previous - 1], override_times[override_previous - 1] if override_previous else program_times[0])
        ends_at = min(program_times[previous], override_times[override_previous] if override_previous < len(override_times) else program_times[-1])
        band, source, source_id, active = self._effective(room_id, instant)
        cache_start, cache_end = starts_at, ends_at
        if active:
            starts_at, ends_at = self._override_span(room_id, instant, source_id)
            # Displaced overrides change diagnostics inside an effective winner interval.
            cache_start, cache_end = override_times[override_previous - 1], override_times[override_previous]
        nominal_since, minimum_since, deadline, incoming = self._previous_changes(
            room_id, starts_at, band, timeline, override_times,
        )
        next_lower_at, following, outgoing = self._next_lower(
            room_id, ends_at, band, override_times,
        )
        target = Target(
            band.nominal, band.lower_offset, band.upper_offset, deadline,
            starts_at, ends_at, source, source_id,
            following.minimum if following else None,
            following.maximum if following else None,
            following.nominal if following else None,
            next_lower_at, incoming, outgoing,
            active[0].id if active else None, tuple(entry.id for entry in active[1:]),
            nominal_since, minimum_since, minimum_since,
        )
        self._cache[key] = cache_start, cache_end, target
        return target

    def _previous_changes(self, room_id, start, band, timeline, override_times):
        if not override_times:
            nominal_index = bisect_right(timeline.nominal_changes, start) - 1
            minimum_index = bisect_right(timeline.minimum_changes, start) - 1
            nominal_since = timeline.nominal_changes[nominal_index] if nominal_index >= 0 else None
            minimum_since = timeline.minimum_changes[minimum_index] if minimum_index >= 0 else None
            if nominal_since is None:
                return None, minimum_since, None, False
            previous = _band(timeline.points[bisect_left(timeline.times, nominal_since) - 1])
            deadline = nominal_since + self._recovery if previous.nominal < band.nominal else None
            return nominal_since, minimum_since, deadline, previous.minimum > band.maximum

        clock = self._programs[self._rooms[room_id].program_id]
        nominal_since = minimum_since = deadline = None
        incoming = False
        instant = start
        while instant is not None:
            before = instant - _MICROSECOND
            previous, source, source_id, _ = self._effective(room_id, before)
            if minimum_since is None and previous.minimum != band.minimum:
                minimum_since = instant
            if nominal_since is None and previous.nominal != band.nominal:
                nominal_since = instant
                if previous.nominal < band.nominal:
                    deadline = instant + self._recovery
                incoming = previous.minimum > band.maximum
            if nominal_since is not None and minimum_since is not None:
                break
            if source == "override":
                instant = self._override_span(room_id, before, source_id)[0]
                continue
            prior_timeline = clock.timeline(before)
            candidates = [override_times]
            if nominal_since is None:
                candidates.append(prior_timeline.nominal_changes)
            if minimum_since is None:
                candidates.append(prior_timeline.minimum_changes)
            instant = max(
                (events[index] for events in candidates if (index := bisect_right(events, before) - 1) >= 0),
                default=None,
            )
        return nominal_since, minimum_since, deadline, incoming

    def _next_lower(self, room_id, start, band, override_times):
        limit = start + self._coast
        # A long override can end beyond the timeline used for the current instant.
        # The end's timeline covers at least the maximum seven-day coasting window.
        program_id = self._rooms[room_id].program_id
        program_times = self._programs[program_id].timeline(start).times
        candidates = set(program_times[bisect_left(program_times, start):bisect_right(program_times, limit)])
        candidates.update(override_times[bisect_left(override_times, start):bisect_right(override_times, limit)])
        candidates.add(start)
        for instant in sorted(candidates):
            following = self._effective(room_id, instant)[0]
            if following.nominal != band.nominal or (following.minimum, following.maximum) != (band.minimum, band.maximum):
                if following.nominal < band.nominal or following.maximum < band.maximum:
                    return instant, following, band.minimum > following.maximum
                break
        return None, None, False
