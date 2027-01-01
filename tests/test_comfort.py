"""Local schedule, signal ownership and real HA lifecycle with synthetic zones."""

import asyncio
from unittest.mock import Mock
from copy import deepcopy
from datetime import UTC, datetime, timedelta

import pytest
from homeassistant.const import EVENT_CALL_SERVICE
from homeassistant.core import HomeAssistant, callback

from custom_components.thermotwin import comfort, comfort_live, panel, room_forecast
from scripts import ha_demo
from test_room_thermal import MIN, NOW, ROOM, ZONE, event, journal
from test_shadow import PUMP, _activate
from test_shadow_diagnostics import _create_observe_entry
from test_shadow_schedule import _scheduled_profile
from test_stable_profile import _profile


def _preset(**extra):
    return dict(id="party", name="Party", mode="absolute", nominal_c=21, minimum_offset_k=1,
                maximum_offset_k=1.5, delta_k=1, duration_minutes=120, end_time=None) | extra


def _state(program=None):
    state = comfort.initial(_scheduled_profile(), "UTC")
    config = deepcopy(state["config"])
    config["zones"][ZONE]["presets"] = [program or _preset(), _preset(id="quiet", name="Quiet", mode="delta")]
    return comfort.change(state, "save", config, NOW)


def _start(state, time=NOW, preset="party"):
    return comfort.change(state, "start", dict(zone=ZONE, preset=preset), time, signal=True)


def test_offset_snapshot_week_boundary_and_grace():
    state = _state()
    config = deepcopy(state["config"])
    config["zones"][ZONE]["points"] = [
        dict(id="one", weekdays=[3], local_time="13:05", nominal_c=20, minimum_offset_k=1,
             maximum_offset_k=1.5, grace_minutes=35),
        dict(id="two", weekdays=[5, 6], local_time="20:02", nominal_c=19, minimum_offset_k=2,
             maximum_offset_k=1, grace_minutes=0),
    ]
    state = comfort.change(state, "save", config, NOW)
    config["defaults"] = dict(minimum_offset_k=0, maximum_offset_k=0)
    config["zones"][ZONE]["points"][0]["nominal_c"] = 21
    updated = comfort.change(state, "save", config, NOW)
    clock = comfort.WeeklyPeriods(updated, ZONE)
    assert clock.at(NOW)[0]["nominal_c"] == 19
    assert clock.at(NOW + 5 * MIN) == (dict(minimum_c=20, nominal_c=21, maximum_c=22.5), False)
    assert clock.at(NOW + 40 * MIN)[1]
    assert comfort.WeeklyPeriods(state, ZONE).at(NOW + 5 * MIN)[0]["nominal_c"] == 20
    assert comfort.WeeklyPeriods(_start(updated, NOW + MIN, "quiet"), ZONE).at(NOW + 5 * MIN)[0]["nominal_c"] == 20


def test_repeated_on_stale_off_and_manual_replacement_are_exclusive():
    state = _start(_state())
    assert _start(state, NOW + MIN) is state
    end = NOW + 120 * MIN
    assert comfort.running(state, ZONE, end - MIN)
    assert comfort.running(state, ZONE, end) is None
    newer = _start(state, NOW + MIN, "quiet")
    assert comfort.change(newer, "stop", dict(zone=ZONE, preset="party"), NOW + MIN, signal=True) is newer
    manual = comfort.change(newer, "override", dict(zone=ZONE, nominal_c=20, minimum_offset_k=0,
                            maximum_offset_k=1, end=end.isoformat()), NOW + MIN)
    assert manual["active"][ZONE]["preset"] is None
    assert comfort.change(manual, "expire", {}, end)["active"] == {}
    assert comfort.WeeklyPeriods(manual, ZONE).at(end)[0]["nominal_c"] == 22


def test_local_end_handles_summer_gap_and_both_autumn_occurrences():
    state = _state(_preset(duration_minutes=None, end_time="02:30"))
    for start, expected in (("2026-03-29T00:58", "2026-03-29T01:00"),
                            ("2026-10-25T00:20", "2026-10-25T00:30"),
                            ("2026-10-25T00:35", "2026-10-25T01:30"),
                            ("2026-10-25T01:30", "2026-10-26T01:30")):
        run = _start(state, datetime.fromisoformat(start).replace(tzinfo=UTC))["active"][ZONE]
        assert comfort.instant(run["end"]) == datetime.fromisoformat(expected).replace(tzinfo=UTC)


def test_reject_foreign_targets_unbounded_and_ambiguous_programs():
    for extra in (dict(entity_id="switch.relay"), dict(duration_minutes=None), dict(end_time="18:00"),
                  dict(duration_minutes=True), dict(mode="delta", delta_k=20), dict(nominal_c=float("nan")),
                  dict(nominal_c=35), dict(id="quiet"), dict(mode="binary")):
        with pytest.raises(ValueError):
            _state(_preset(**extra))
    state = _state()
    config = deepcopy(state["config"])
    points = config["zones"][ZONE]["points"]
    points.append(points[0] | {"id": "copy"})
    with pytest.raises(ValueError):
        comfort.change(state, "save", config, NOW)


def test_report_uses_only_active_band_without_mutating_forecasts_or_profile(journal):
    store, bindings = journal
    event(store, bindings[PUMP], NOW - MIN, 0)
    event(store, bindings[ROOM], NOW, 20)
    _activate(store, bindings, _profile())
    raw = store.room_forecast_profile()
    state = _start(_state())
    result = room_forecast.report(store, NOW + MIN, comfort_state=state)
    rows = result["current"][ZONE]["shadow_plan"]["rows"]
    assert rows[0]["nominal_c"] == 21 and rows[1]["nominal_c"] == 22
    assert result["profile"]["zones"] == raw["zones"]
    assert store.room_forecast_profile() == raw and store.comfort_state() is None
    assert result["shadow_stable"] is not None

    import json
    unbounded = _state(_preset(maximum_offset_k=None))
    config = deepcopy(unbounded["config"])
    for point in config["zones"][ZONE]["points"]:
        point["maximum_offset_k"] = None
    saved = comfort.change(unbounded, "save", config, NOW)
    restored = comfort.validate(json.loads(json.dumps(saved, allow_nan=False)))
    for candidate in (restored, _start(restored), _start(restored, NOW, "quiet")):
        report = room_forecast.report(store, NOW + MIN, comfort_state=candidate)
        assert report["shadow_stable"] is not None
        assert all(r["maximum_c"] is None and r["max_excess_k"] == 0
                   for r in report["current"][ZONE]["shadow_plan"]["rows"])
        json.dumps(report, allow_nan=False)


def test_ha_program_switch_restores_expires_and_never_relays(tmp_path, monkeypatch):
    clock = datetime.now(UTC)
    monkeypatch.setattr(comfort_live.ComfortPrograms, "now", staticmethod(lambda: clock))
    deadlines = []

    def timer(hass, handler, at):
        pair = handler, at
        deadlines.append(pair)
        return lambda: deadlines.remove(pair)

    monkeypatch.setattr(comfort_live, "async_track_point_in_utc_time", timer)

    async def exercise():
        nonlocal clock
        hass = HomeAssistant(str(tmp_path))
        config = ha_demo.prepare(tmp_path, serve=False)
        calls = []

        @callback
        def record_service(call):
            calls.append((call.data["domain"], call.data["service"]))

        async def flip(entity_id, value):
            await hass.services.async_call("switch", f"turn_{value}", {"entity_id": entity_id}, blocking=True)
            await hass.async_block_till_done()

        try:
            await ha_demo.setup_core(hass, config, serve=False)
            entry = await _create_observe_entry(hass)
            observer = entry.runtime_data
            await hass.async_add_executor_job(observer.store.put_room_forecast_profile, _scheduled_profile())
            await observer.comfort.async_load()
            programs = observer.comfort
            connection = Mock()
            message = dict(id=1, type="thermotwin/comfort", action="save", payload=_state()["config"], revision=0)
            connection.user.is_admin = False
            await panel.handle_message(hass, connection, message)
            connection.send_error.assert_called_once_with(1, "unauthorized", "Insufficient permissions")
            assert programs.state["revision"] == 0
            connection.user.is_admin = True
            await panel.handle_message(hass, connection, message)
            assert connection.send_result.call_args.args[1]["revision"] == 1
            await hass.async_block_till_done()
            with pytest.raises(ValueError):
                await programs.async_request("save", _state()["config"], 0)
            view = await programs.async_request("get", {})
            ids = view["zones"][ZONE]["switches"]
            party, quiet = ids["party"], ids["quiet"]
            assert party != quiet and hass.states.get(party).state == "off"
            hass.bus.async_listen(EVENT_CALL_SERVICE, record_service)
            await flip(party, "on")
            assert hass.states.get(party).state == "on"
            assert len(deadlines) == 1
            original_end = deadlines[0][1]
            clock += MIN
            await flip(party, "on")
            assert deadlines[0][1] == original_end
            assert await hass.config_entries.async_reload(entry.entry_id)
            await hass.async_block_till_done()
            programs = entry.runtime_data.comfort
            assert len(deadlines) == 1 and deadlines[0][1] == original_end
            assert hass.states.get(party).state == "on"
            await flip(quiet, "on")
            await flip(party, "off")
            assert hass.states.get(party).state == "off" and hass.states.get(quiet).state == "on"
            (fire, clock), = deadlines
            fire(clock)
            await hass.async_block_till_done()
            assert hass.states.get(quiet).state == "off" and not deadlines
            assert not (await hass.async_add_executor_job(entry.runtime_data.store.comfort_state))["active"]
            await programs.async_request("start", dict(zone=ZONE, preset="party"), programs.state["revision"])
            assert hass.states.get(party).state == "on"
            await flip(party, "off")
            assert not programs.state["active"]
            await flip(party, "on")
            modified = deepcopy(programs.state["config"])
            modified["zones"][ZONE]["presets"].pop(0)
            await programs.async_request("save", modified, programs.state["revision"])
            await hass.async_block_till_done()
            assert hass.states.get(party) is None and not deadlines
            assert calls == [("switch", "turn_" + v) for v in ("on", "on", "on", "off", "off", "on")]
        finally:
            await hass.async_stop(force=True)

    asyncio.run(asyncio.wait_for(exercise(), timeout=30))


def test_simultaneous_zones_keep_distinct_ends_and_restart_off():
    profile = _scheduled_profile()
    profile["zones"]["other"] = deepcopy(profile["zones"][ZONE])
    state = comfort.initial(profile, "UTC")
    config = deepcopy(state["config"])
    for key, duration in ((ZONE, 20), ("other", 120)):
        config["zones"][key]["presets"] = [_preset(duration_minutes=duration)]
    state = _start(comfort.change(state, "save", config, NOW))
    state = comfort.change(state, "start", dict(zone="other", preset="party"), NOW)
    config["zones"]["other"]["presets"][0]["duration_minutes"] = 1
    edited = comfort.change(state, "save", config, NOW)
    restored = comfort.initial(profile, "UTC", edited)
    later = comfort.change(restored, "expire", {}, NOW + 21 * MIN)
    assert later["active"].keys() == {"other"}
    assert comfort.instant(later["active"]["other"]["end"]) == NOW + 120 * MIN
    assert comfort.change(later, "expire", {}, NOW + 120 * MIN)["active"] == {}


def test_empty_zone_requires_explicit_baseline_and_forecast_only_is_unchanged():
    profile = _scheduled_profile()
    del profile["zones"][ZONE]["shadow"]["schedule"]
    state = comfort.initial(profile, "UTC")
    assert comfort.WeeklyPeriods(state, ZONE).at(NOW) == (None, False)
    config = deepcopy(state["config"])
    config["zones"][ZONE]["presets"] = [_preset()]
    with pytest.raises(ValueError):
        comfort.change(state, "save", config, NOW)
    del profile["zones"][ZONE]["shadow"]
    prepared = comfort.initial(profile, "UTC")
    assert prepared["config"]["zones"][ZONE] == {"points": [], "presets": []}
    edited = comfort.change(prepared, "save", _state()["config"], NOW)
    assert edited["config"]["zones"][ZONE]["points"]
    assert comfort.apply(profile, edited) == profile


def test_profile_change_imports_new_baseline_and_preserves_personal_points(journal):
    store, bindings = journal
    raw = _scheduled_profile()
    schedule = raw["zones"][ZONE]["shadow"].pop("schedule")
    _activate(store, bindings, raw)
    state = comfort.initial(raw, "UTC")
    config = deepcopy(state["config"])
    config["defaults"]["minimum_offset_k"] = 2
    store.save_comfort(comfort.change(state, "save", config, NOW))
    raw["zones"][ZONE]["shadow"]["schedule"] = schedule
    _activate(store, bindings, raw)
    migrated = store.comfort_state()
    assert migrated["config"]["defaults"]["minimum_offset_k"] == 2
    assert migrated["config"]["zones"][ZONE]["points"] == _state()["config"]["zones"][ZONE]["points"]
    assert comfort.apply(store.room_forecast_profile(), migrated)["zones"][ZONE]["shadow"]["schedule"]
    modified = deepcopy(migrated["config"])
    modified["zones"][ZONE]["points"][0]["nominal_c"] = 21
    store.save_comfort(comfort.change(migrated, "save", modified, NOW))
    _activate(store, bindings, raw)
    assert store.comfort_state()["config"] == modified
    store.put_room_forecast_profile(None)
    assert store.comfort_state()["config"]["zones"] == {}


def test_deadlines_publish_while_another_report_holds_the_lock(monkeypatch):
    from types import SimpleNamespace
    from custom_components.thermotwin.comfort_switch import ProgramSwitch

    clock = NOW
    pending, tasks, published = [], [], {}

    def arm(hass, handler, at):
        item = handler, at
        pending.append(item)
        return lambda: pending.remove(item)

    monkeypatch.setattr(comfort_live, "async_track_point_in_utc_time", arm)

    async def exercise():
        nonlocal clock
        hass = SimpleNamespace(async_create_task=lambda coro: tasks.append(asyncio.create_task(coro)),
                               async_add_executor_job=lambda fn, *args: asyncio.create_task(asyncio.to_thread(fn, *args)))
        observer = SimpleNamespace(hass=hass, entry_id="test", lock=asyncio.Lock(), closed=False, stop_at=None,
                                   store=SimpleNamespace(save_comfort=lambda state: None), _shadow_diagnostic_task=None)
        programs = comfort_live.ComfortPrograms(observer)
        programs.now = lambda: clock
        state = _state(_preset(duration_minutes=1))
        second = deepcopy(state["config"]["zones"][ZONE])
        second["presets"][0]["duration_minutes"] = 2
        state["config"]["zones"]["other"] = second
        state = comfort.change(_start(state), "start", dict(zone="other", preset="party"), clock)
        switches = [ProgramSwitch(programs, key, "party", key) for key in (ZONE, "other")]
        programs.listeners.add(lambda: published.update({s.zone: s.is_on for s in switches}))
        programs._commit(state)
        assert published == {ZONE: True, "other": True}
        async with observer.lock:
            for i in (1, 2):
                (fire, clock), = pending
                assert clock == NOW + i * MIN
                fire(clock)
                assert published == {ZONE: False, "other": i == 1}
        await asyncio.gather(*tasks)
        assert not pending and not programs.state["active"]

    asyncio.run(exercise())
