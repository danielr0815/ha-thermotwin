"""Private calibration and forecast isolation."""
import asyncio
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from custom_components.thermotwin import room_calibration as cal, room_pipe_history as pipe
from custom_components.thermotwin import room_physics_opt as opt, room_physics_cycles as cycles
from custom_components.thermotwin import room_physics_trial as trial
from test_room_hydraulics import observations
from test_room_physics_live import survey
from test_room_physics_fit import _history
from test_room_physics_opt import _params, _series

NOW = datetime(2026, 1, 1, tzinfo=UTC)


def _profile():
    profile, _ = _history()
    profile.update(pressure_stage=1, supply="sensor.hot")
    profile["circuits"]["p"].update(flow_by_stage_lph={"1": 80}, return_sensor="sensor.cold")
    return profile


def _change(state, profile, op, value, key="p"):
    return cal.change(state, profile, dict(scope=cal.scope(profile), version=state["revision"],
                                          operation=op, circuit=key, value=value), NOW)


def test_locks_reset_and_cross_circuit_conflicts():
    profile = _profile()
    profile["circuits"]["other"] = dict(profile["circuits"]["p"], valve="number.other")
    first = observations()
    points = first + [dict(p, trial="next", ts=p["ts"]+86400) for p in first]
    a = _change(cal.empty(), profile, "balance", points)
    with pytest.raises(ValueError):
        _change(a, profile, "balance", points, "other")
    b = _change(a, profile, "lock", True)
    for op, value in (("balance", points), ("reset", True)):
        with pytest.raises(ValueError):
            _change(b, profile, op, value)
    other = dict(profile, pressure_stage=2)
    switched = _change(b, other, "lock", True, "other")
    assert cal.current(cal.validate(switched), profile)["inputs"] == b["inputs"]
    unlocked = _change(b, profile, "lock", False)
    assert not _change(unlocked, profile, "reset", True)["inputs"]["p"]["points"]
    assert points == b["inputs"]["p"]["points"]
    with pytest.raises(ValueError):
        _change(cal.empty(), other, "balance", points)
    with pytest.raises(ValueError):
        cal.change(a, profile, dict(scope=cal.scope(profile), version=0,
                                    operation="lock", circuit="p", value=True), NOW)


def test_future_meter_readings_and_locks_cannot_change_training_or_reference():
    profile = _profile()
    points = observations() + [dict(p, trial="next", ts=p["ts"]+86400) for p in observations()]
    state = _change(cal.empty(), profile, "balance", points)
    before = deepcopy(profile)
    def diag(date, state=state):
        return cal.survey(profile, state["inputs"], {"lab": {"split": {"selection_start": date}}})
    early = diag("1970-01-02T00:00:00Z")["circuits"]["p"]
    shifted = {"lab": {"split": {"selection_start": "1970-01-03T00:00:00Z"},
                       "trial": {"seasonal_selection": "1970-01-02"}}}
    assert cal.survey(profile, state["inputs"], shifted)["circuits"]["p"] == early
    assert early["excluded"] == 3 and "trial_lph" not in early
    locked = _change(state, profile, "lock", True)
    assert "trial_lph" not in diag("1970-01-03T00:00:00Z", locked)["circuits"]["p"]
    data = SimpleNamespace(run=[1], measured=[4.])
    cal.reproject(data, [{"path_w": {"p": 100}}], profile["zones"]["lab"], diag("1970-01-03T00:00:00Z"))
    assert data.measured == pytest.approx([5.])
    assert profile == before


def test_separate_meter_store_failure_does_not_change_live_profile(monkeypatch):
    async def check():
        job, _ = survey(monkeypatch)
        original = deepcopy(job.parent._active)
        job.parent.observer.entry_id = "virtual"
        job.parent.now = lambda: NOW
        store = SimpleNamespace(async_load=AsyncMock(return_value={"revision": 1}), async_save=AsyncMock())
        monkeypatch.setattr(cal, "storage", lambda *_: store)
        await job.load()
        assert job.view()["storage_error"] and not job.schedule()
        store.async_save.assert_not_called()
        job.store_failed = False
        store.async_load.return_value = None
        await job.load()
        with pytest.raises(ValueError, match="verify"):
            await job.configure(dict(scope=job.view()["calibration"]["scope"], version=0,
                                     circuit="p", operation="lock", value=True))
        assert job.view()["storage_error"] and not job.calibration["inputs"]
        assert job.parent._active == original
    asyncio.run(check())


def test_solo_pipe_evidence_requires_fresh_unique_sensors_and_separate_test():
    p = _profile()
    at = NOW
    end = at + timedelta(hours=1)
    raw = {"number.pump": [(at, end, 1)], "number.valve": [(at-timedelta(minutes=11), at, 0), (at, end, 1)]}
    for key, value in (("sensor.hot", 35.), ("sensor.cold", 24.)):
        raw[key] = [(at+timedelta(minutes=i), at+timedelta(minutes=i+1), value) for i in range(60)]
    events = pipe.extract(p, raw)
    assert set(events) == {"p"}
    result = dict(zones={"lab": {"split": {"selection_start": "2026-01-03T00:00:00Z"}}},
                  hydraulics=cal.survey(p, {}, {}))
    result["hydraulics"]["circuits"]["p"]["balance"] = {"status": "insufficient", "n": 0}
    pipe.diagnose(p, result, [events], None)
    replay = result["hydraulics"]["circuits"]["p"]["transport_trials"][0]
    assert replay["best"]["n_hold"] == 40 and not replay["identified"]
    assert not pipe.extract(p | {"physics": {"close_min": 15}}, raw)
    p["circuits"]["b"] = dict(p["circuits"]["p"], valve="number.other")
    raw["number.other"] = [(at-timedelta(hours=1), end, 0)]
    assert not pipe.extract(p, raw)
    del p["circuits"]["b"]
    raw["sensor.hot"] = [(at, end, 36.)]
    assert not pipe.extract(p, raw)


def test_facade_scenarios_replace_loss_and_daily_modes_remain_causal():
    data, p = _series(), _params()
    p.update(observer=0., cycles=["weather", "airing", "heat"])
    i = len(data.run)-28
    expected = opt.forecast(data, i, 26, p)
    clone = deepcopy(data)
    for j in range(i+1, len(data.run)):
        clone.frames[j] = None
        clone.measured[j] = None
    assert opt.forecast(clone, i, 26, p) == expected
    profile = _profile()
    state = _change(cal.empty(), profile, "facade", 12., "lab")
    assert cal.settings(state, profile)["facades"]["lab"] == 12.
    with pytest.raises(ValueError):
        _change(state, profile, "facade", -1, "lab")
    _, info = cycles.refine(data, p, 12., None)
    assert [r["conductance_w_k"] for r in info["envelope"]] == [3., 6., 12., 18., 24.]
    assert len(info["rounds"]) >= 5 and all(r["improvement_k"] < .005 for r in info["rounds"][-5:])
    metrics = trial.paired(data, {}, p)
    assert metrics["missing"] == 10 and metrics["met"] == 0


def test_seasonal_fit_reserves_winter_excitation_without_touching_final_days():
    data = _series()
    data.phases = [0]*360 + [1]*48 + [2]*72
    for i in range(360, 408):
        data.nominal[i] = 0.
    final = data.phases[408:]
    assert trial._seasonal_split(data)
    assert data.phases[408:] == final
    assert len({data.starts[i].date() for i, phase in enumerate(data.phases)
                if phase == 0 and data.nominal[i]}) >= 5
    assert trial._seasonal_split(data) is None
