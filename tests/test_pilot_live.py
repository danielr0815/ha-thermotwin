"""Supervised pilot tested on an isolated HA with local synthetic services only."""
import asyncio
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
import socket
from types import SimpleNamespace
from unittest.mock import patch

from aiohttp import ClientSession
import pytest
from homeassistant.auth.const import GROUP_ID_ADMIN, GROUP_ID_READ_ONLY
from homeassistant.config_entries import SOURCE_RECONFIGURE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.config_validation import make_entity_service_schema
from homeassistant.helpers.recorder import DATA_INSTANCE

from custom_components.thermotwin import (
    comfort, installation, observe_live, pilot_live, pilot_site, room_forecast, starter_learning, starter_model,
)
from custom_components.thermotwin.installation_profile import proposal
from scripts import ha_demo
from test_installation_end_to_end import _connect
from test_shadow_diagnostics import _create_observe_entry
from test_starter_model import history

ROOM, PUMP, VALVE, LOCAL = "sensor.room", "switch.pump", "switch.valve", "binary_sensor.local"
RAW = dict(pump=PUMP, circuits={"a": dict(valve=VALVE)},
           zones={"lab": dict(name="Lab", indoor=ROOM, paths={"a": dict(meters=None, own=True)})})
C = {"unit_of_measurement": "°C"}
ARM = dict(command="pilot", confirmed=True, zone="lab", duration_s=3600)
POINT = dict(id="one", weekdays=list(range(1, 8)), local_time="00:00", nominal_c=23,
             minimum_offset_k=1, maximum_offset_k=2, grace_minutes=0)


def test_nullable_geometry_is_separate_from_full_validation():
    with pytest.raises(ValueError):
        proposal(RAW)
    starter = proposal(RAW, starter=True)
    assert starter["starter"] and starter["outdoor"] is None
    assert starter["zones"]["lab"]["windows"] == []
    assert starter["zones"]["lab"]["paths"]["a"]["fraction"] is None
    assert starter["circuits"]["a"]["length_m"] is None
    assert room_forecast.validate_profile(starter) == starter
    for changes in ({"starter": 1}, {"shadow_joint": {}}, {"legacy": {}},
                    {"circuits": {"a": None}}, {"circuits": {}}, {"pump": VALVE}):
        with pytest.raises(ValueError):
            room_forecast.validate_profile(starter | changes)
    for changes in ({"shadow": {}}, {"provisional": False}, {"area_m2": -1},
                    {"paths": {"a": {"meters": 1, "own": True}}}):
        with pytest.raises(ValueError):
            room_forecast.validate_profile(starter | {"zones": {"lab": starter["zones"]["lab"] | changes}})


def test_pulse_size_requires_measurement_and_respects_band_changes():
    profile = proposal(RAW, starter=True)
    state = comfort.initial(profile, "UTC")
    now = datetime(2026, 1, 1, 10, tzinfo=UTC)
    model = starter_model.initial()
    def trial(value, closed=True):
        return starter_learning.demand(model, value, closed, comfort.WeeklyPeriods(state, "lab"), now)
    assert trial(19) == (0, "no_schedule")
    assert trial(None) == (0, "sensor")
    assert trial(19, False) == (0, "window")
    state["config"]["zones"]["lab"]["points"] = [POINT]
    assert trial(19) == (60, "demand")
    assert trial(23) == (0, "satisfied")
    assert trial(25) == (0, "limit")
    state["config"]["zones"]["lab"]["points"].append(
        POINT | dict(id="night", nominal_c=16, local_time="12:01"))
    assert trial(19) == (0, "limit")
    assert trial(16) == (60, "demand")


def _site(raw):
    doc = deepcopy(raw)
    doc.update(checked=dict.fromkeys(pilot_site.CHECKS, True), approved_zones=["lab"], site_id="synthetic",
               test_s=3600, minimum_run_s=120, opening_s=5, stop_s=4, max_run_s=3600, session_s=4000,
               minimum_pause_s=2, max_age_s=180, enable=LOCAL,
               valid_until=(datetime.now(UTC) + timedelta(days=1)).isoformat())
    doc["rooms"]["lab"].update(minimum_c=5, maximum_c=26)
    return doc


def _states(hass, *, populate):
    for name in (ROOM, PUMP, VALVE, LOCAL):
        domain, key = name.split(".")
        reg = er.async_get(hass).async_get_or_create(domain, "test", key, suggested_object_id=key)
        assert reg.entity_id == name
        if not populate:
            continue
        stamp = (datetime.now(UTC) - timedelta(seconds=3)).timestamp() if name == PUMP else None
        hass.states.async_set(name, "19" if name == ROOM else "off", C if name == ROOM else {}, timestamp=stamp)


async def _register(admin):
    menu = await admin("suggest")
    identities = {c["entity_id"]: c["identity"] for c in menu["candidates"] if c["entity_id"] in {PUMP, VALVE, ROOM}}
    payload = dict(proposal=RAW, identities=identities, confirmed=True, ages={ROOM: 5400})
    await admin("enroll", revision=menu["revision"], payload=payload | {"confirmed": False}, error="invalid_input")
    view = await admin("enroll", revision=menu["revision"], payload=payload)
    assert view["configured"] and not view["can_scan"]
    assert view["starter"]["zones"]["lab"]["model"]["status"] == "prior"
    await admin("enroll", revision=view["revision"], payload=payload, error="invalid_input")
    return view


def _web(tmp_path, monkeypatch, exercise, *, populate=True):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    monkeypatch.setattr(ha_demo, "PORT", port)
    url = f"http://127.0.0.1:{port}"

    async def run():
        hass = HomeAssistant(str(tmp_path))
        try:
            await ha_demo.setup_core(hass, ha_demo.prepare(tmp_path, serve=True), serve=True)
            entry = await _create_observe_entry(hass)
            _states(hass, populate=populate)
            async with ClientSession() as client:
                admin_ws, admin = await _connect(hass, client, url, GROUP_ID_ADMIN)
                guest_ws, guest = await _connect(hass, client, url, GROUP_ID_READ_ONLY)
                try:
                    await exercise(hass, entry, admin, guest)
                finally:
                    await guest_ws.close()
                    await admin_ws.close()
        finally:
            await hass.async_stop(force=True)
    asyncio.run(asyncio.wait_for(run(), timeout=45))


def test_minimal_recorder_enrollment_and_learning_with_hourly_forecasts(tmp_path, monkeypatch):
    start = (datetime.now(UTC) + timedelta(hours=2)).replace(minute=0, second=0, microsecond=0)
    now = start + timedelta(hours=6, seconds=30)

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return now.astimezone(tz) if tz else now.replace(tzinfo=None)

    for module in (installation, observe_live, room_forecast):
        monkeypatch.setattr(module, "datetime", Clock)

    async def exercise(hass, entry, admin, guest):
        nonlocal now
        await guest("enroll", revision=0, payload={}, error="unauthorized")
        rows = history(1.2, 1.15, 1.22)
        async def send(first, last):
            for i in range(first, last):
                for key in (PUMP, VALVE, ROOM):
                    value = rows[i]["values"][key]
                    hass.states.async_set(key, str(value) if key == ROOM else "on" if value else "off",
                                          C if key == ROOM else {}, force_update=True,
                                          timestamp=(start + timedelta(hours=i)).timestamp())
            await hass.data[DATA_INSTANCE].async_block_till_done()
        await send(0, 6)
        await _register(admin)
        observer = entry.runtime_data
        learning = observer.installation.starter
        await learning.task
        result = (await admin("get"))["starter"]
        assert result["status"] == "ready", result
        assert result["zones"]["lab"]["model"]["samples"] == 1, result
        assert result["zones"]["lab"]["model"]["gain_k_per_h"] == pytest.approx(.9, abs=.01)
        await observer._room_forecast_hour(now)
        report = await admin(command="room_forecast")
        assert report["current"]["lab"]["provisional"] and report["current"]["lab"]["quality"] == ["starter"]
        assert {r["horizon"] for r in report["rows"]} == {1, 3, 6, 12, 24}
        first = next(r for r in report["rows"] if r["horizon"] == 1)
        await send(6, 18)
        now += timedelta(hours=12)
        await observer._room_forecast_hour(now)
        after = await admin(command="room_forecast")
        settled = next(r for r in after["rows"] if r["target_end"] == first["target_end"])
        assert settled["settled"] and settled["predicted"] == first["predicted"]
        assert settled["actual"] == pytest.approx(rows[6]["values"][ROOM])
        learned = (await admin("get"))["starter"]["zones"]["lab"]
        assert learned["model"]["samples"] == 3 and learned["model"]["status"] == "measured"
        assert learned["model"]["gain_k_per_h"] == pytest.approx(1.2, abs=.01)
        assert len(learning.rows) == 18
        with patch.object(starter_learning.InstallationHistory, "async_inventory", side_effect=RuntimeError):
            await learning._run()
        assert learning.status == "unavailable" and not pilot_live._model(observer.installation, "lab", now)
        await learning._run()
        assert learning.snapshot()["lab"]["samples"] == 3
        assert await hass.config_entries.async_reload(entry.entry_id)
        await entry.runtime_data.installation.starter.task
        assert (await admin("get"))["starter"]["zones"]["lab"]["model"] == learned["model"]
    # Start Recorder at the first fixture hour, without a wall-clock dependent warm-up.
    _web(tmp_path, monkeypatch, exercise, populate=False)


def test_physical_pilot_requires_local_file_explicit_mode_and_each_new_edge(tmp_path, monkeypatch):
    async def exercise(hass, entry, admin, guest):
        calls = []
        async def service(call):
            key, = call.data["entity_id"]
            assert key in (PUMP, VALVE)
            target = "on" if call.service == "turn_on" else "off"
            calls.append((key, target))
            hass.states.async_set(key, target, context=call.context)
        for action in ("turn_on", "turn_off"):
            hass.services.async_register("switch", action, service, make_entity_service_schema({}))
        await _register(admin)
        await entry.runtime_data.installation.starter.task
        await guest("template", command="pilot", error="unauthorized")
        await guest("arm_test", **ARM, error="unauthorized")
        await admin("arm_test", **ARM, error="invalid_input")
        raw = (await admin("template", command="pilot"))["template"]
        assert all(not v for v in raw["checked"].values()) and not raw["approved_zones"]
        doc = _site(raw)
        for change in ({"assignment": "old"}, {"entry_id": "foreign"}, {"pump": doc["zones"]["lab"][0]},
                       {"valid_until": "2021-01-01"}, {"approved_zones": ["other"]}, {"approved_zones": []},
                       {"test_s": True}, {"enable": "switch.fake"}, {"minimum_run_s": 0}):
            with pytest.raises(ValueError):
                pilot_site.commission(entry.runtime_data, doc | change)
        for check in doc["checked"]:
            with pytest.raises(ValueError):
                pilot_site.commission(entry.runtime_data, doc | {"checked": doc["checked"] | {check: False}})
        path = tmp_path / pilot_site.FILE
        async def write(data):
            await hass.async_add_executor_job(path.write_text, json.dumps(data))
        flow = hass.config_entries.flow
        async def configure():
            return await flow.async_init("thermotwin", context={"source": SOURCE_RECONFIGURE, "entry_id": entry.entry_id})
        assert (await configure())["reason"] == "already_observing"
        await write(doc)
        step = await configure()
        assert step["step_id"] == "pilot", step
        assert (await flow.async_configure(step["flow_id"], {"confirm": False}))["reason"] == "observe_unavailable"
        step = await configure()
        await write(doc | {"site_id": "changed"})
        assert (await flow.async_configure(step["flow_id"], {"confirm": True}))["reason"] == "observe_unavailable"
        await write(doc)
        step = await configure()
        assert (await flow.async_configure(step["flow_id"], {"confirm": True}))["reason"] == "reconfigure_successful"
        await hass.async_block_till_done()
        assert entry.data["mode"] == "pilot" and (await admin(command="get"))["mode"] == "pilot"
        from custom_components.thermotwin.diagnostics import async_get_config_entry_diagnostics

        assert (await async_get_config_entry_diagnostics(hass, entry))["mode"] == "pilot"
        observe = await admin(command="observe")
        assert observe["mode"] == "PILOT" and observe["physical_control_enabled"] is True
        forecast = await admin(command="room_forecast")
        assert forecast["mode"] == "PILOT"
        await admin(command="room_forecast", profile=None, expected_profile=forecast["profile"],
                    confirm_program_loss=True, error="invalid_input")
        assert not calls
        pilot = entry.runtime_data.pilot
        assert pilot is not None
        await guest("stop", command="pilot", error="unauthorized")
        await admin("discard", revision=1, error="invalid_input")
        await admin("arm_test", **ARM, error="invalid_input")
        for key in (PUMP, VALVE):
            hass.states.async_set(key, "unavailable")
            await hass.async_block_till_done()
            hass.states.async_set(key, "off")
            await hass.async_block_till_done()
        assert not pilot.status()["manual_zones"]
        await hass.services.async_call("switch", "turn_on", {"entity_id": PUMP}, blocking=True)
        await hass.async_block_till_done()
        assert calls == [(PUMP, "on")] and not pilot.status()["manual_zones"]
        await hass.services.async_call("switch", "turn_off", {"entity_id": PUMP}, blocking=True)
        await hass.async_block_till_done()
        assert calls == [(PUMP, "on"), (PUMP, "off")]
        calls.clear()
        hass.states.async_set(VALVE, "on")
        await hass.async_block_till_done()
        hass.states.async_set(VALVE, "off")
        await hass.async_block_till_done()
        assert (await admin("status", command="pilot"))["manual_zones"] == {"lab": "Lab"}
        assert await hass.config_entries.async_reload(entry.entry_id)
        pilot = entry.runtime_data.pilot
        assert (await admin("status", command="pilot"))["manual_zones"] == {"lab": "Lab"}
        t = [pilot.adapter._time() + 3]
        pilot.adapter._time = lambda: t[0]
        await admin("arm_test", **ARM, error="invalid_input")
        await guest("resume_automatic", command="pilot", zone="lab", error="unauthorized")
        assert not (await admin("resume_automatic", command="pilot", zone="lab"))["manual_zones"]
        await admin("arm_test", **(ARM | {"confirmed": False}), error="invalid_input")
        await admin("arm_test", **(ARM | {"duration_s": 30}), error="invalid_input")
        await admin("arm_heat", **ARM, error="invalid_input")
        assert not calls
        assert (await admin("arm_test", **ARM))["phase"] == "armed"
        await admin("stop", command="pilot")
        assert not calls and not pilot.intent
        assert (await admin("arm_test", **ARM))["phase"] == "armed"
        hass.states.async_set(LOCAL, "on")
        await hass.async_block_till_done()
        assert pilot.intent and calls == [(VALVE, "on")], (pilot.status(), calls)
        t[0] += 5
        await pilot.tick()
        assert (await admin("status", command="pilot"))["phase"] == "running"
        assert calls[-1] == (PUMP, "on")
        deadline = pilot.deadline
        assert deadline is not None and 3599 < deadline.when() - hass.loop.time() <= 3600
        saved = await hass.async_add_executor_job(pilot_live._unfinished, pilot.path)
        assert saved["doc"] == doc
        hass.states.async_set(LOCAL, "off")
        await hass.async_block_till_done()
        assert calls[-1] == (PUMP, "off")
        assert deadline.cancelled() and pilot.deadline is None
        assert not await pilot.retire()
        t[0] += 4
        await pilot.tick()
        assert calls[-1] == (VALVE, "off") and await pilot.retire()
        assert not pilot.status()["manual_zones"]
        assert not await hass.async_add_executor_job(pilot.path.exists)
        # A crash marker must only stop pinned outputs, even if the file disappears.
        await hass.async_add_executor_job(path.unlink)
        await hass.async_add_executor_job(pilot_live._marker, pilot.path, saved)
        calls.clear()
        assert await hass.config_entries.async_reload(entry.entry_id)
        recovered = entry.runtime_data.pilot
        assert recovered.closed and calls == [(PUMP, "off")], calls
        recovered.adapter._time = lambda: t[0] + 30
        await recovered.tick()
        assert all(value == "off" for _, value in calls) and recovered.adapter.safe
        await admin("arm_test", **ARM, error="invalid_input")
        step = await configure()
        assert (await flow.async_configure(step["flow_id"], {}))["reason"] == "reconfigure_successful"
        assert (await admin(command="get"))["mode"] == "observe"
        await admin("arm_test", **ARM, error="invalid_input")
    _web(tmp_path, monkeypatch, exercise)


def test_no_virtual_outputs_software_enable_or_group_attributes():
    states = {}
    observer = SimpleNamespace(entry_id="local", hass=SimpleNamespace(states=states))
    for entity, kind in ((PUMP, "group"), (VALVE, "group"), (LOCAL, "template"), (LOCAL, "threshold")):
        row = SimpleNamespace(entity_id=entity, disabled=False, config_entry_id="remote", platform=kind)
        assert not pilot_site._direct(observer, row)
        row.platform = "knx"
        assert pilot_site._direct(observer, row)
        states[entity] = SimpleNamespace(attributes={"entity_id": ["switch.uncommissioned"]})
        assert not pilot_site._direct(observer, row)
        states.clear()


def test_planned_pulse_respects_site_ceiling_and_residual_heat():
    profile = proposal(RAW, starter=True)
    state = comfort.initial(profile, "UTC")
    now = datetime(2026, 1, 1, 10, 5, tzinfo=UTC)
    model = starter_model.initial() | {"gain_k_per_h": 2, "drift_k_per_h": 0}
    point = POINT | dict(nominal_c=22, maximum_offset_k=1)
    state["config"]["zones"]["lab"]["points"] = [point]
    weekly = comfort.WeeklyPeriods(state, "lab")
    assert starter_learning.demand(model, 19.9, True, weekly, now)[0] == 60
    assert starter_learning.demand(model, 19.9, True, weekly, now, ceiling=20)[0] == 0
    point.update(maximum_offset_k=None)
    weekly = comfort.WeeklyPeriods(state, "lab")
    assert starter_learning.demand(model, 19.9, True, weekly, now, ceiling=20)[0] == 0
    assert starter_learning.demand(model, 20, True, weekly, now, ceiling=20) == (0, "limit")
    point.update(nominal_c=20.15, maximum_offset_k=.3)
    weekly = comfort.WeeklyPeriods(state, "lab")
    assert starter_learning.demand(model, 20, True, weekly, now)[0] == 15
    model["stored_request_h"] = .24
    assert starter_learning.demand(model, 20, True, weekly, now)[0] == 0


def test_planned_pulse_is_rechecked_before_start_and_after_schedule_edit(tmp_path, monkeypatch):
    async def exercise(hass, entry, admin, guest):
        await _register(admin)
        observer = entry.runtime_data
        owner = observer.installation
        learning = owner.starter
        await learning.task
        config = deepcopy(observer.comfort.state["config"])
        config["zones"]["lab"]["points"].append(POINT)
        await observer.comfort.async_request("save", config, 0)
        doc = _site(pilot_site.template(observer))
        approval, _ = pilot_site.commission(observer, doc)
        observer.pilot_mode = True
        pilot = observer.pilot = pilot_live.Pilot(observer, approval, doc)
        pilot.listen(entry)
        calls = []

        async def service(call):
            key, = call.data["entity_id"]
            target = "on" if call.service == "turn_on" else "off"
            calls.append((key, target))
            hass.states.async_set(key, target, context=call.context)
        for action in ("turn_on", "turn_off"):
            hass.services.async_register("switch", action, service, make_entity_service_schema({}))
        t = [pilot.adapter._time() + 3]
        pilot.adapter._time = lambda: t[0]
        anchor = datetime.now(UTC)
        owner.cutoff = lambda: anchor
        learning.status, learning.cutoff, learning.assignment = "ready", anchor, owner.assignment()
        learning.rows = [{"duties": {"a": 0}} for _ in range(6)]
        learning.models = {"lab": starter_model.initial()}
        assert pilot.status()["zones"]["lab"]["minutes"] == 0
        learning.models = {"lab": starter_model.fit(
            {"zones": {"lab": dict(indoor=ROOM, windows=[], paths={"own": {"own": True}})},
             "circuits": {"own": {}, "other": {}}}, "lab", history(1.2))}
        assert pilot.status()["zones"]["lab"]["minutes"] == 60
        await admin("arm_heat", **ARM)
        hass.states.async_set(LOCAL, "on")
        await hass.async_block_till_done()
        assert calls == [(VALVE, "on")]
        # Arm was correct, but before the pump start heat is no longer needed.
        hass.states.async_set(ROOM, "23", C)
        await hass.async_block_till_done()
        t[0] += 5
        await pilot.tick()
        assert (PUMP, "on") not in calls
        t[0] += 5
        await pilot.tick()
        hass.states.async_set(LOCAL, "off")
        hass.states.async_set(ROOM, "19", C)
        await hass.async_block_till_done()
        assert pilot.adapter.safe
        t[0] += 10
        await admin("arm_heat", **ARM)
        hass.states.async_set(LOCAL, "on")
        await hass.async_block_till_done()
        t[0] += 5
        await pilot.tick()
        assert calls[-1] == (PUMP, "on"), pilot.status()
        assert pilot.status()["zones"]["lab"]["minutes"] == 0
        config["zones"]["lab"]["points"][0]["nominal_c"] = 18
        await observer.comfort.async_request("save", config, 1)
        await pilot.tick()
        assert calls[-1] == (PUMP, "off")
        t[0] += 5
        await pilot.tick()
        assert calls[-1] == (VALVE, "off") and not pilot.intent
    _web(tmp_path, monkeypatch, exercise)


def test_pilot_file_and_crash_marker_are_fail_closed(tmp_path):
    path = tmp_path / "pilot"
    assert pilot_site.read_file(path) is None
    for data in ('{"enable":"a", "enable":"b"}', '{', '[]', '1' * 262145):
        path.write_text(data)
        with pytest.raises(ValueError):
            pilot_live._unfinished(path)
    path.write_text('{"occupied":true}')
    with pytest.raises(FileExistsError):
        pilot_live._marker(path, {"replacement": True})
    assert pilot_live._unfinished(path) == {"occupied": True}


def test_complete_model_needs_both_fit_proofs_and_recent_slab_history():
    now = datetime.now(UTC)
    groups = {"a": {"gain_k_per_h": 1.7}}
    owner = SimpleNamespace(_active={"zones": {"lab": {"provisional": False, "shadow": {"groups": groups},
                                                       "paths": {"a": {"own": True}}}},
                                    "circuits": {"a": {"valve": VALVE}}},
                            cutoff=lambda: now, pilot_evidence=lambda: {"zones": {}, "gains": {}})
    model = starter_model.initial()
    owner.starter = SimpleNamespace(status="ready", cutoff=now, snapshot=lambda: {"lab": model},
                                    rows=[{"duties": {"a": 0}} for _ in range(6)])
    with patch("custom_components.thermotwin.room_pilot._matched", return_value=True) as matches:
        assert pilot_live._model(owner, "lab", now) is None
        model["stored_request_h"] = 1.5
        assert pilot_live._model(owner, "lab", now) == model | {"gain_k_per_h": 1.7}
        assert matches.call_count == 2
        owner.starter.rows[-1]["duties"]["a"] = None
        assert pilot_live._model(owner, "lab", now) is None
        owner.starter.rows[-1]["duties"]["a"] = 1
        model["stored_request_h"] = .1
        assert pilot_live._model(owner, "lab", now)["stored_request_h"] == 1
        owner._active["zones"]["lab"]["shadow"]["groups"] = {}
        assert pilot_live._model(owner, "lab", now) is None
    assert pilot_live._model(owner, "lab", now) is None


def test_marker_write_failure_disarms_and_latches_before_first_output(tmp_path, monkeypatch):
    async def exercise(hass, entry, admin, guest):
        await _register(admin)
        observer = entry.runtime_data
        await observer.installation.starter.task
        doc = _site(pilot_site.template(observer))
        approval, _ = pilot_site.commission(observer, doc)
        observer.pilot_mode = True
        pilot = observer.pilot = pilot_live.Pilot(observer, approval, doc)
        pilot.listen(entry)
        calls = []

        async def service(call):
            calls.append(call)
        for action in ("turn_on", "turn_off"):
            hass.services.async_register("switch", action, service, make_entity_service_schema({}))
        t = pilot.adapter._time() + 3
        pilot.adapter._time = lambda: t
        await admin("arm_test", **ARM)
        with patch.object(pilot_live, "_marker", side_effect=OSError):
            hass.states.async_set(LOCAL, "on")
            await hass.async_block_till_done()
        assert not calls and pilot.adapter.safe and not pilot.intent
        assert pilot.fault and not pilot.status()["test_s"]
        await admin("arm_test", **ARM, error="invalid_input")
    _web(tmp_path, monkeypatch, exercise)


def test_pilot_pins_window_and_latches_transient_opening(tmp_path, monkeypatch):
    async def exercise(hass, entry, admin, guest):
        window = "binary_sensor.window"
        er.async_get(hass).async_get_or_create("binary_sensor", "test", "window", suggested_object_id="window")
        hass.states.async_set(window, "off", {"device_class": "window"})
        raw = deepcopy(RAW)
        raw["zones"]["lab"]["windows"] = [window]
        menu = await admin("suggest")
        ids = {c["entity_id"]: c["identity"] for c in menu["candidates"] if c["entity_id"] != LOCAL}
        await admin("enroll", revision=menu["revision"],
                    payload=dict(proposal=raw, identities=ids, confirmed=True, ages={ROOM: 5400}))
        observer = entry.runtime_data
        await observer.installation.starter.task
        doc = _site(pilot_site.template(observer))
        assert doc["windows"] == {"lab": [window]}
        with pytest.raises(ValueError):
            pilot_site.commission(observer, doc | {"windows": {"lab": []}})
        approval, _ = pilot_site.commission(observer, doc)
        assert window in approval.pins
        with pytest.raises(ValueError):
            pilot_site.commission(observer, doc | {"pump": doc["pump"] | {"feedback": window}})
        observer.pilot_mode = True
        pilot = observer.pilot = pilot_live.Pilot(observer, approval, doc)
        pilot.listen(entry)
        calls = []
        async def service(call):
            calls.append(call)
        for action in ("turn_on", "turn_off"):
            hass.services.async_register("switch", action, service, make_entity_service_schema({}))
        t = pilot.adapter._time() + 3
        pilot.adapter._time = lambda: t
        await admin("arm_test", **ARM)
        hass.states.async_set(window, "on")
        hass.states.async_set(window, "off")
        hass.states.async_set(LOCAL, "on")
        await hass.async_block_till_done()
        assert not calls and pilot.adapter.safe and not pilot.intent
        assert pilot.status()["reason"] == "qualification_missing"
    _web(tmp_path, monkeypatch, exercise)


def test_starter_upgrade_preserves_bindings_programs_and_refuses_placeholder(tmp_path, monkeypatch):
    from test_installation_end_to_end import PROPOSAL, OUTDOOR, WINDOW, _seed
    from test_installation_end_to_end import ROOM as AIR, PUMP as DRIVE, VALVE as LOOP
    start = (datetime.now(UTC) + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=20)
    monkeypatch.setattr(installation, "YIELD_SECONDS", 0)

    async def exercise(hass, entry, admin, guest):
        await _seed(hass, start)
        observer = entry.runtime_data
        owner = observer.installation
        owner.cutoff = lambda: end
        menu = await admin("suggest")
        ids = {c["entity_id"]: c["identity"] for c in menu["candidates"]}
        initial = deepcopy(RAW)
        initial["pump"] = DRIVE
        initial["circuits"]["a"]["valve"] = LOOP
        initial["zones"]["lab"]["indoor"] = AIR
        await admin("enroll", revision=menu["revision"], payload=dict(proposal=initial, confirmed=True,
                    identities={k: ids[k] for k in (DRIVE, LOOP, AIR)}, ages={AIR: 3600}))
        await owner.starter.task
        view = await admin("get")
        assert view["assignments"]["zones"]["lab"]["area_m2"] is None
        config = deepcopy(observer.comfort.state["config"])
        config["zones"]["lab"]["points"].append(POINT)
        await observer.comfort.async_request("save", config, 0)
        baseline = owner._active
        payload = dict(confirmed=True, assignment=view["assignment"], proposal=PROPOSAL,
                       identities={k: ids[k] for k in (AIR, DRIVE, LOOP, OUTDOOR, WINDOW)}, ages={OUTDOOR: 3600})
        wrong = deepcopy(payload)
        wrong["proposal"]["zones"]["lab"]["indoor"] = ROOM
        wrong["identities"].pop(AIR)
        wrong["identities"][ROOM] = ids[ROOM]
        for invalid in (wrong, payload | {"assignment": "stale"}):
            await admin("start", revision=view["revision"], payload=invalid, error="invalid_input")
        await admin("start", revision=view["revision"], payload=payload)
        await owner.task
        review = await admin("get")
        assert review["status"] == "review" and "starter" in review
        assert owner._active == baseline and len(observer.bindings) == 3
        await admin("apply", revision=review["revision"], payload=dict(confirmed=True, zones=[]), error="invalid_input")
        applied = await admin("apply", revision=review["revision"], payload=dict(confirmed=True, zones=["lab"]))
        assert applied["status"] == "applied" and "starter" not in applied
        assert applied["can_revert"] and observer.comfort.state["config"] == config
        assert owner._active["zones"]["lab"]["models"] == review["fit"]["zones"]["lab"]["models"]
        assert owner._active["signal_ids"][AIR] == baseline["signal_ids"][AIR]
        restored = await admin("revert", revision=applied["revision"], payload=dict(confirmed=True))
        assert restored["status"] == "idle" and "starter" in restored
        assert owner._active == baseline and observer.comfort.state["config"] == config
    _web(tmp_path, monkeypatch, exercise)
