"""HA lifecycle and separation of the physical comparison."""
import asyncio
from copy import deepcopy
from datetime import datetime, UTC, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock


from custom_components.thermotwin import room_physics_live as live
from custom_components.thermotwin.observe_live import LiveObserver
from custom_components.thermotwin.project_data import Retention
from test_room_physics_fit import _history


def survey(monkeypatch):
    profile, hours = _history()
    profile["signal_ids"] = {"sensor.air": "x"}
    start = datetime.fromisoformat(hours[0]["start"])
    now = start + timedelta(hours=len(hours))
    hass = SimpleNamespace(async_add_executor_job=asyncio.to_thread,
                           async_create_background_task=lambda coro, name: asyncio.create_task(coro))
    parent = SimpleNamespace(_active=profile, observer=SimpleNamespace(pilot_mode=False), closing=False,
                             hass=hass, _bindings=lambda: [], cutoff=lambda: now, task=None)

    async def block(profile, bindings, left, right):
        assert left < right <= left + timedelta(days=7)
        return {"hours": [h for h in hours if left <= datetime.fromisoformat(h["start"]) < right]}

    reader = SimpleNamespace(scope=Mock(return_value=1), async_block=block,
                             async_inventory=AsyncMock(return_value={
                                 "start": "2010-01-01T00:00:00Z",
                                 "signals": {"number.pump": {"raw_start": start.isoformat()}}}))
    monkeypatch.setattr(live, "InstallationHistory", lambda observer: reader)
    monkeypatch.setattr(live, "YIELD", 0)
    return live.PhysicsSurvey(parent), reader


def test_passive_fit_rebuild_and_scope(monkeypatch):
    asyncio.run(_passive_fit_rebuild_and_scope(monkeypatch))


async def _passive_fit_rebuild_and_scope(monkeypatch):
    job, reader = survey(monkeypatch)
    original = deepcopy(job.parent._active)
    assert job.schedule() and not job.schedule(force=True)
    await job.task
    view = job.view()
    assert not view["failed"] and view["processed"] == view["total"] == 480
    zone = view["result"]["zones"]["lab"]
    assert zone["params"] and zone["comparison"] == "insufficient"
    assert job.parent._active == original and not job.schedule()
    assert job.schedule(force=True)
    reader.scope.side_effect = [1, 2]
    await job.task
    assert job.view()["failed"] and job.view()["result"] == view["result"]
    job.parent._active["pump"] = "number.other"
    assert job.view()["result"] is None
    job.parent.observer.pilot_mode = True
    assert job.view() is None and not job.schedule(force=True)
    await job.close()


def test_survey_close_source_change_and_empty_history(monkeypatch):
    asyncio.run(_survey_close_source_change_and_empty_history(monkeypatch))


async def _survey_close_source_change_and_empty_history(monkeypatch):
    job, reader = survey(monkeypatch)
    assert job.schedule()
    await job.close()
    assert not job.busy and not job.result and not job.failed
    reader.async_inventory.return_value = {"start": None, "signals": {}}
    assert job.schedule()
    await job.task
    assert job.result["zones"]["lab"]["status"] == "insufficient"
    assert job.schedule(force=True)
    job.parent._active["signal_ids"].clear()
    await job.task
    assert not job.failed and job.view() is None


def test_live_retention_uses_wall_time_and_retries(tmp_path, monkeypatch):
    asyncio.run(_live_retention_uses_wall_time_and_retries(tmp_path, monkeypatch))


async def _live_retention_uses_wall_time_and_retries(tmp_path, monkeypatch):
    obj = LiveObserver.__new__(LiveObserver)
    obj.hass = SimpleNamespace(async_add_executor_job=lambda f, *a: asyncio.create_task(asyncio.to_thread(f, *a)))
    obj.closed = obj.stop_at = obj.recorder_history = obj._next_retention = None
    obj.observe_only, obj.directory, obj._retention = True, tmp_path, Retention
    obj.lock, obj.async_flush = asyncio.Lock(), AsyncMock()
    wall = Mock(side_effect=[OSError(), None, None])
    monkeypatch.setattr("custom_components.thermotwin.project_maintenance.maintain_wall", wall)
    now = datetime.now(UTC)
    for minutes in (0, 1, 60, 61, 1499, 1500):
        await obj._checkpoint(now + timedelta(minutes=minutes))
    assert wall.call_count == 3
    wall.assert_called_with(tmp_path, Retention(), now + timedelta(minutes=1500))
    obj.closed = True
    await obj._checkpoint(now + timedelta(days=4))
    assert wall.call_count == 3
