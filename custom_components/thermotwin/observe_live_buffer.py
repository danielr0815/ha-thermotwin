"""Bounded live evidence for signals whose raw history is already in Recorder."""

from collections import defaultdict, deque
from datetime import timedelta
from threading import Lock

from .observe_store import _event, _event_identity, instant, utc_now, utc_text

_RETENTION = timedelta(hours=14)
_MAX_EVENTS = 32_768
_MAX_SIGNAL_EVENTS = 8_192
_MAX_COVERAGE = 2_048


def _stream(event):
    return event["source"], event["signal_id"], event["origin"], event["source_kind"] == "ha_csv"


class LiveBuffer:
    """Keep enough subscribed evidence for the live report and recent settlement."""

    def __init__(self):
        self._events = defaultdict(deque)
        self._coverage = defaultdict(deque)
        self._event_count = 0
        self._coverage_count = 0
        self._order = 1 << 62
        self._lock = Lock()

    def append(self, sample, mapping):
        sample = {key: value for key, value in sample.items() if key != "raw"}
        unit = sample.get("unit", sample.get("attributes", {}).get("unit_of_measurement"))
        sample.update(attributes={}, unit=unit if isinstance(unit, str) else None)
        event = _event(sample, sample["received_at"], mapping)
        with self._lock:
            event.update(source_order=self._order, event_id=_event_identity(event), source_sha256=[])
            self._order += 1
            signal = event["signal_id"]
            rows = self._events[signal]
            rows.append(event)
            self._event_count += 1
            if len(rows) > _MAX_SIGNAL_EVENTS:
                self._evict(signal)
            if self._event_count > _MAX_EVENTS:
                populated = (key for key, events in self._events.items() if len(events) > 1)
                oldest = min(populated, key=lambda key: self._events[key][0]["event_at"], default=signal)
                self._evict(oldest)

    def _evict(self, signal):
        rows = self._events[signal]
        lost = rows.popleft()
        self._event_count -= 1
        floor = utc_text(instant(lost["event_at"]) + timedelta(microseconds=1))
        if not rows:
            del self._events[signal]
        self._trim_coverage(signal, floor, None)

    def put_coverage(self, record):
        with self._lock:
            signal = record["signal_id"]
            events = self._events.get(signal)
            if not events:
                return
            # A hard event limit can discard the start of the still-open capture interval.
            start = max(record["start"], events[0]["event_at"])
            if start >= record["end"]:
                return
            record = record | {"start": start, "received_at": record.get("received_at") or utc_now()}
            rows = self._coverage[signal]
            if rows:
                last = rows[-1]
                identity = ("source", "entity_id", "origin", "config_version")
                if last["end"] == start and all(last[key] == record[key] for key in identity):
                    rows[-1] = last | {"end": record["end"], "received_at": record["received_at"]}
                    return
            rows.append(record)
            self._coverage_count += 1
            if self._coverage_count > _MAX_COVERAGE:
                oldest = min(self._coverage, key=lambda key: self._coverage[key][0]["end"])
                self._coverage[oldest].popleft()
                self._coverage_count -= 1
                if not self._coverage[oldest]:
                    del self._coverage[oldest]

    def _trim_coverage(self, signal, cutoff, prior):
        rows = self._coverage.get(signal)
        if not rows:
            return
        while rows and rows[0]["end"] <= cutoff:
            rows.popleft()
            self._coverage_count -= 1
        if rows and rows[0]["start"] < cutoff:
            row = rows[0]
            clipped = {key: value for key, value in row.items() if key != "prior_at"} | {"start": cutoff}
            if (
                prior and row.get("prior_at", row["start"]) <= prior["event_at"] < cutoff
                and row["entity_id"] == prior["entity_id"]
                and row["config_version"] == prior["config_version"]
            ):
                clipped["prior_at"] = prior["event_at"]
            rows[0] = clipped
        if not rows:
            del self._coverage[signal]

    def prune(self, now):
        cutoff = utc_text(instant(now) - _RETENTION)
        with self._lock:
            for signal, rows in list(self._events.items()):
                recent = deque(event for event in rows if event["event_at"] >= cutoff)
                prior = max((event for event in rows if event["event_at"] < cutoff),
                            key=lambda event: (event["event_at"], event["source_order"]), default=None)
                if recent or any(row["end"] > cutoff for row in self._coverage.get(signal, ())):
                    if prior is not None:
                        recent.appendleft(prior)
                    self._events[signal] = recent
                else:
                    del self._events[signal]
                self._event_count += len(self._events.get(signal, ())) - len(rows)
            for signal in list(self._coverage):
                events = self._events.get(signal)
                prior = events[0] if events and events[0]["event_at"] < cutoff else None
                self._trim_coverage(signal, cutoff, prior)

    def snapshot(self, source, signal_ids):
        with self._lock:
            selected = self._events.keys() | self._coverage.keys() if signal_ids is None else signal_ids
            return (
                [event for key in selected for event in self._events.get(key, ())
                 if source is None or event["source"] == source],
                [row for key in selected for row in self._coverage.get(key, ())
                 if source is None or row["source"] == source],
            )


def _priors(events, start, end, point_in_time):
    streams = defaultdict(list)
    for event in events:
        if not point_in_time or event["received_at"] < end and event["source_kind"] != "ha_csv":
            streams[_stream(event)].append(event)
    for stream in streams.values():
        known = [event["event_at"] for event in stream if not point_in_time or event["received_at"] <= start]
        earliest = max(known, default="")
        yield from (event | {"prior": True} for event in stream if event["event_at"] >= earliest)


class LiveReportStore:
    """Present the committed journal and recent live-only evidence as one read view."""

    def __init__(self, store, buffer):
        self._store = store
        self._buffer = buffer

    def __getattr__(self, name):
        return getattr(self._store, name)

    def report_inputs(self, start, end, *, source=None, signal_ids=None, point_in_time=False):
        start, end = utc_text(start), utc_text(end)
        signals = tuple(signal_ids) if signal_ids is not None else None
        live, coverage = self._buffer.snapshot(source, signals)
        mappings, events, disk_coverage = self._store.report_inputs(
            start, end, source=source, signal_ids=signals, point_in_time=point_in_time,
        )
        if not live and not coverage:
            return mappings, events, disk_coverage
        known_versions = {
            (mapping["source"], mapping["signal_id"], version["config_version"])
            for mapping in mappings for version in mapping["config_history"]
        }
        live = [
            event | {"binding_version_unverified": True}
            if (event["source"], event["signal_id"], event["config_version"]) not in known_versions else event
            for event in live
        ]
        priors = list(_priors(
            [event for event in live if event["event_at"] < start]
            + [event for event in events if event["prior"]],
            start, end, point_in_time,
        ))
        current = [event for event in events if not event["prior"]]
        current.extend(event | {"prior": False} for event in live if start <= event["event_at"] < end)
        combined = sorted(priors + current, key=lambda event: (
            event["event_at"], event["source"], event["signal_id"], not event["boundary"],
            event["source_order"], event["received_at"], event["event_id"],
        ))
        bounds = {}
        for event in priors:
            if event["source_kind"] != "ha_csv":
                key = event["source"], event["signal_id"]
                bounds[key] = min(bounds.get(key, start), event["event_at"])
        disk_coverage.extend(
            row for row in coverage
            if row["start"] < end and row["end"] > bounds.get((row["source"], row["signal_id"]), start)
        )
        disk_coverage.sort(key=lambda row: (row["start"], row["source"], row["signal_id"], row["end"]))
        return mappings, combined, disk_coverage
