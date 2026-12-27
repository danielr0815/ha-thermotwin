"""Verify short journal snapshots and predecessor coverage for live OBSERVE reads."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from threading import Event

import pytest

from custom_components.thermotwin.observe_store import ObserveStore, utc_text

SOURCE = "ha-local"
ZERO = datetime(2026, 1, 1, tzinfo=timezone.utc)


def _at(minute):
    return utc_text(ZERO + timedelta(minutes=minute))


def _event(signal, minute, *, receipt=None, state="on", **fields):
    return dict(source=SOURCE, signal_id=signal, entity_id=f"binary_sensor.{signal}",
                source_kind="ha_live", event_at=_at(minute),
                received_at=_at(minute if receipt is None else receipt), state=state) | fields


def _coverage(signal, start, end):
    return {
        "source": SOURCE, "signal_id": signal, "entity_id": f"binary_sensor.{signal}",
        "start": _at(start), "end": _at(end), "source_kind": "ha_live",
        "complete": True, "origin": "observed",
    }


class TracedStore(ObserveStore):
    def __init__(self, path):
        self.statements = []
        super().__init__(path)

    @contextmanager
    def _connection(self, *, write=False):
        with super()._connection(write=write) as db:
            db.set_trace_callback(self.statements.append)
            # A writer blocked by a read should fail promptly in the test.
            db.execute("PRAGMA busy_timeout = 500")
            yield db


@pytest.mark.parametrize("point_in_time", [False, True])
def test_short_report_uses_time_index_and_reads_coverage_once(tmp_path, point_in_time):
    store = TracedStore(tmp_path / "journal.db")
    store.append_events([_event("window", 0), _event("other", 20), _event("window", 61)])
    store.put_coverage([
        _coverage("window", 0, 60), _coverage("window", 60, 120), _coverage("other", 0, 120),
    ])
    store.statements.clear()
    _, events, coverage = store.report_inputs(_at(60), _at(120), source=SOURCE,
                                              signal_ids=["window"], point_in_time=point_in_time)
    window_sql = [sql for sql in store.statements if "WHERE event_at >=" in sql]
    assert len(window_sql) == 1 and "INDEXED BY events_by_window" in window_sql[0]
    assert sum("FROM coverage" in sql for sql in store.statements) == 1
    assert [(row["event_at"], row["prior"]) for row in events] == [(_at(0), True), (_at(61), False)]
    assert [row["start"] for row in coverage] == [_at(0), _at(60)]


def test_forecast_prior_preserves_cutoff_receipts_ties_and_per_signal_coverage(tmp_path):
    store = ObserveStore(tmp_path / "journal.db")
    older, tied, late, _, later, current = store.append_events([
        _event("first", 10), _event("first", 10, receipt=61, state="off"),
        _event("first", 25, receipt=62), _event("first", 40, receipt=120),
        _event("second", 50), _event("second", 60, receipt=121),
    ])
    store.put_coverage([
        _coverage("first", -1, 10), _coverage("first", 0, 20), _coverage("first", 20, 70),
        _coverage("second", 0, 20), _coverage("second", 45, 50), _coverage("second", 45, 55),
        _coverage("second", 55, 60), _coverage("third", 20, 45), _coverage("third", 55, 70),
    ])
    _, events, coverage = store.report_inputs(_at(60), _at(120), source=SOURCE, point_in_time=True)
    # Receipt before the report end matters for priors only. Current rows
    # retain the receipt for the caller's own point-in-time selection.
    by_id = {row["event_id"]: row for row in events}
    assert by_id.keys() == {older, tied, late, later, current}
    assert all(by_id[event_id]["prior"] for event_id in (older, tied, late, later))
    assert not by_id[current]["prior"]
    assert [(row["signal_id"], row["start"], row["end"]) for row in coverage] == [
        ("first", _at(0), _at(20)), ("first", _at(20), _at(70)),
        ("second", _at(45), _at(55)), ("second", _at(55), _at(60)),
        ("third", _at(55), _at(70)),
    ]


@pytest.mark.parametrize("point_in_time", [False, True])
def test_append_can_commit_while_report_decodes_its_snapshot(tmp_path, point_in_time):
    store = TracedStore(tmp_path / "journal.db")
    initial = store.append_event(_event("window", 61))
    decoding = Event()
    resume = Event()

    class PausedReader(TracedStore):
        def _decode_event(self, row, *, prior=False):
            decoding.set()
            if not resume.wait(5):
                raise TimeoutError("test writer did not resume event decoding")
            return super()._decode_event(row, prior=prior)

    reader = PausedReader(store.path)
    with ThreadPoolExecutor(max_workers=1) as pool:
        reading = pool.submit(reader.report_inputs, _at(60), _at(120),
                              source=SOURCE, point_in_time=point_in_time)
        try:
            assert decoding.wait(5)
            concurrent = store.append_event(_event("window", 62, state="off"))
        finally:
            resume.set()
        _, events, _ = reading.result(timeout=5)

    assert [row["event_id"] for row in events] == [initial]
    assert [row["event_id"] for row in store.events(_at(60), _at(120))] == [initial, concurrent]
