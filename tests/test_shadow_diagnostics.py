"""Exercise the background SHADOW diagnostics without a panel or control services."""

import asyncio
from datetime import datetime, timedelta, timezone
from inspect import isawaitable
from threading import Event

from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.const import EVENT_CALL_SERVICE
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er

from custom_components.thermotwin import observe_live, room_forecast
from custom_components.thermotwin.const import DOMAIN, MODE, MODE_OBSERVE
from custom_components.thermotwin.project_data import ProjectData
from scripts import ha_demo
from test_room_thermal import CONFIG, MIN, NOW, ROOM, WIN, ZONE, event, journal
from test_shadow import PUMP, VALVE, _activate
from test_shadow_schedule import _database_contents
from test_stable_profile import _profile

PLAN_KEYS = (f"zone_{ZONE}", "joint", "rolling", "stable")


def _timestamp(value):
    if isinstance(value, datetime):
        return value
    return datetime.fromisoformat(value)


async def _create_observe_entry(hass):
    flow = hass.config_entries.flow
    setup = await flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    created = await flow.async_configure(setup["flow_id"], {MODE: MODE_OBSERVE})
    await hass.async_block_till_done()
    return created["result"]


def test_background_diagnostics_run_each_configured_plan_and_show_window_pause(
    tmp_path, journal, monkeypatch,
):
    store, bindings = journal
    _activate(store, bindings, _profile())
    event(store, bindings[ROOM], NOW, 20)
    event(store, bindings[PUMP], NOW - MIN, 0)
    event(store, bindings[VALVE], NOW - MIN, 0)
    now = NOW + MIN

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return now.astimezone(tz)

    monkeypatch.setattr(observe_live, "datetime", Clock)
    (tmp_path / ".storage").mkdir()

    async def exercise():
        nonlocal now
        hass = HomeAssistant(str(tmp_path))
        observer = observe_live.LiveObserver(hass, "shadow_diags", observe_only=True)
        await observer.async_prepare_storage()
        observer.store = observer.report_store = store
        observer.bindings = {binding["signal_id"]: binding for binding in bindings.values()}

        @callback
        def record_service(call):
            service_calls.append(call.data)

        service_calls = []
        hass.bus.async_listen(EVENT_CALL_SERVICE, record_service)
        try:
            before = _database_contents(store)
            await observer._refresh_shadow_diagnostics()
            rows = observer.shadow_diagnostics.rows
            assert all(rows[key].value == "ready" for key in PLAN_KEYS)
            mpc = rows[f"mpc_{ZONE}"]
            assert mpc.value in ("ok", "limited") and len(mpc.attributes["trajectory"]) == 8
            assert observer._mpc["minute_verified"]
            cached = observer._mpc
            observer._mpc = None
            ticks = []
            with monkeypatch.context() as tick_patch:
                tick_patch.setattr(observer, "_schedule_shadow_diagnostics", ticks.append)
                observer._shadow_tick(now)
            assert ticks == [now]
            observer._mpc = cached
            preview = dict(zone=ZONE, start=(NOW + 65 * MIN).isoformat(), end=(NOW + 125 * MIN).isoformat(),
                           minimum_c=18., nominal_c=19., maximum_c=22., grace_minutes=10)
            hypothetical = await observer.async_room_forecast(preview=preview)
            assert hypothetical["mpc"]["preview"] and hypothetical["mpc"]["minute_verified"]
            assert observer._mpc is cached and observer.shadow_diagnostics.rows is rows
            assert (await observer.async_room_forecast())["mpc"] == cached
            assert all(rows[key].attributes["blockers"] == [] for key in PLAN_KEYS)
            assert _timestamp(rows["last_run"].value) == now
            assert _timestamp(rows["last_run"].attributes["valid_until"]) > now
            assert _database_contents(store) == before

            event(store, bindings[WIN], NOW + 2 * MIN, "on")
            hass.states.async_set(WIN, "on")
            now = NOW + 3 * MIN
            before = _database_contents(store)
            await observer._refresh_shadow_diagnostics()
            rows = observer.shadow_diagnostics.rows
            zone = rows[f"zone_{ZONE}"]
            assert zone.value == "window_paused"
            assert zone.attributes["window_paused"] is True
            assert any(row["entity_id"] == WIN for row in zone.attributes["blockers"])
            assert rows["joint"].value == "window_paused"
            assert rows["rolling"].attributes["window_paused"] is True
            assert rows["stable"].attributes["window_paused"] is True
            assert _timestamp(rows["last_run"].value) == now
            assert _database_contents(store) == before
            assert service_calls == []
        finally:
            await observer.async_stop()

    asyncio.run(asyncio.wait_for(exercise(), timeout=20))


def test_home_assistant_schedules_diagnostics_and_exports_real_report_and_expiry(tmp_path, monkeypatch):
    scheduled = []
    removed = []
    track = observe_live.async_track_time_interval

    def track_interval(hass, action, interval, **options):
        cancel = track(hass, action, interval, **options)
        if interval != MIN or action.__name__ != "_shadow_tick":
            return cancel
        scheduled.append(action)

        @callback
        def unsubscribe():
            removed.append(action)
            cancel()

        return unsubscribe

    monkeypatch.setattr(observe_live, "async_track_time_interval", track_interval)

    async def exercise():
        hass = HomeAssistant(str(tmp_path))
        config = ha_demo.prepare(tmp_path, serve=False)
        service_calls = []

        @callback
        def record_service(call):
            service_calls.append(call.data)

        try:
            await ha_demo.setup_core(hass, config, serve=False)
            hass.bus.async_listen(EVENT_CALL_SERVICE, record_service)
            entry = await _create_observe_entry(hass)
            assert entry.state is ConfigEntryState.LOADED
            attributes = {"unit_of_measurement": "°C"}
            percent_window = "number.window_contact"
            observer = entry.runtime_data
            for entity, kind, value, unit in (
                (ROOM, "room_temperature", "20.0", "°C"),
                (CONFIG["outdoor"], "outdoor_temperature", "3.0", "°C"),
                (PUMP, "pump_command", "0", "%"),
                (VALVE, "valve_command", "0", "%"),
                (percent_window, "window_contact", "0", "%"),
                ("binary_sensor.local_activity", "presence_contact", "off", None),
                ("sensor.household_state", "presence_state", "home", None),
            ):
                hass.states.async_set(entity, value, {"unit_of_measurement": unit} if unit else {})
                await observer.async_bind({
                    "entity_id": entity,
                    "kind": kind,
                    "max_age_seconds": 600 if entity == ROOM else None,
                })
            bindings = {binding["entity_id"]: binding for binding in observer.bindings.values()}
            profile = _profile()
            profile["zones"][ZONE]["windows"] = [percent_window]
            profile["shadow_joint"]["presence"] = {
                "sensors": {ZONE: ["binary_sensor.local_activity"]}, "state": "sensor.household_state",
                "gains_k": {ZONE: {h: .1 for h in ("1", "3", "6", "12", "24")}},
            }
            await hass.async_add_executor_job(_activate, observer.store, bindings, profile)
            (first_timer,) = scheduled
            assert await hass.config_entries.async_reload(entry.entry_id)
            await hass.async_block_till_done(wait_background_tasks=True)
            assert entry.state is ConfigEntryState.LOADED
            assert removed == [first_timer]
            _, timer = scheduled
            registry = er.async_get(hass)

            def sensor_id(key):
                entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_shadow_{key}")
                assert entity_id is not None, key
                return entity_id

            async def tick(now):
                result = timer(now)
                if isawaitable(result):
                    await result
                await hass.async_block_till_done(wait_background_tasks=True)

            initial_run = hass.states.get(sensor_id("last_run"))
            assert initial_run is not None
            assert datetime.now(timezone.utc) - _timestamp(initial_run.state) < MIN
            plan_key = f"zone_{ZONE}"
            plan = hass.states.get(sensor_id(plan_key))
            assert plan.state == "blocked"
            assert plan.attributes["blockers"]
            primary = plan.attributes["blockers"][0]
            expected = ":".join(part for part in (primary["reason"], primary["entity_id"]) if part)
            assert hass.states.get(sensor_id(f"blocker_{plan_key}")).state == expected

            key = bindings[ROOM]["signal_id"]
            first = hass.states.get(ROOM)
            changed_at, first_reported_at = first.last_changed, first.last_reported
            hass.states.async_set(ROOM, first.state, attributes)
            reported = hass.states.get(ROOM)
            assert reported.last_changed == changed_at
            assert reported.last_reported > first_reported_at
            await tick(datetime.now(timezone.utc))

            quality_id = sensor_id(key)
            reported_id = sensor_id(f"{key}_last_reported")
            expiry = reported.last_reported + timedelta(seconds=600)
            assert hass.states.get(quality_id).state == "fresh"
            # HA timestamp sensors encode their native datetime at second precision.
            assert _timestamp(hass.states.get(reported_id).state) == reported.last_reported.replace(microsecond=0)
            assert _timestamp(hass.states.get(quality_id).attributes["last_reported_at"]) == reported.last_reported
            assert _timestamp(hass.states.get(quality_id).attributes["expires_at"]) == expiry
            assert hass.states.get(quality_id).attributes["max_age_seconds"] == 600

            for e in ("binary_sensor.local_activity", "sensor.household_state"):
                signal = bindings[e]["signal_id"]
                for key in (signal, f"{signal}_last_reported"):
                    assert registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_shadow_{key}") is None
                assert observer.bindings[signal]["kind"] == bindings[e]["kind"]
            window_id = sensor_id(bindings[percent_window]["signal_id"])
            hass.states.async_set(percent_window, "100", {"unit_of_measurement": "%"})
            await tick(datetime.now(timezone.utc))
            assert hass.states.get(window_id).state == "reported"
            paused = hass.states.get(sensor_id(plan_key))
            assert paused.state == "blocked_window_paused"
            assert paused.attributes["window_paused"] is True
            assert any(row == {"reason": "window_open", "entity_id": percent_window}
                       for row in paused.attributes["blockers"])
            assert not hass.states.get(sensor_id(f"blocker_{plan_key}")).state.startswith("window_open")

            hass.states.async_set(percent_window, "1", {"unit_of_measurement": "%"})
            await tick(datetime.now(timezone.utc))
            assert hass.states.get(window_id).state == "invalid"
            assert hass.states.get(sensor_id(plan_key)).attributes["window_paused"] is False

            outdoor = CONFIG["outdoor"]
            automatic_id = sensor_id(bindings[outdoor]["signal_id"])
            automatic = hass.states.get(automatic_id)
            automatic_expiry = hass.states.get(outdoor).last_reported + timedelta(seconds=300)
            assert automatic.state == "fresh"
            assert automatic.attributes["max_age_seconds"] == 300
            assert _timestamp(automatic.attributes["expires_at"]) == automatic_expiry
            check_time = automatic_expiry

            class Clock(datetime):
                @classmethod
                def now(cls, tz=None):
                    return check_time.astimezone(tz)

            monkeypatch.setattr(observe_live, "datetime", Clock)
            await tick(Clock.now(timezone.utc))
            assert hass.states.get(automatic_id).state == "stale"
            assert hass.states.get(quality_id).state == "fresh"
            check_time = expiry
            await tick(Clock.now(timezone.utc))
            assert hass.states.get(quality_id).state == "stale"
            assert _timestamp(hass.states.get(reported_id).state) == reported.last_reported.replace(microsecond=0)
            assert _timestamp(hass.states.get(quality_id).attributes["expires_at"]) == expiry
            assert all(
                row.domain == "sensor"
                for row in er.async_entries_for_config_entry(registry, entry.entry_id)
            )
            assert await hass.config_entries.async_unload(entry.entry_id)
            assert removed == [first_timer, timer]
            await tick(Clock.now(timezone.utc))
            for entity_id in (quality_id, reported_id):
                unloaded = hass.states.get(entity_id)
                assert unloaded is None or (
                    unloaded.state == "unavailable" and unloaded.attributes.get("restored") is True
                )
            assert hass.states.get(ROOM).state == "20.0"
            assert service_calls == []
        finally:
            await hass.async_stop(force=True)

    asyncio.run(asyncio.wait_for(exercise(), timeout=25))


def test_observe_forward_failure_leaves_no_diagnostics_or_project_lease(tmp_path, monkeypatch):
    async def exercise():
        hass = HomeAssistant(str(tmp_path))
        config = ha_demo.prepare(tmp_path, serve=False)
        forwarded = []

        async def fail_forward(manager, entry, platforms):
            assert manager is hass.config_entries
            assert tuple(platforms) == ("sensor", "switch")
            forwarded.append(entry.runtime_data)
            raise RuntimeError("Injected OBSERVE platform failure")

        try:
            await ha_demo.setup_core(hass, config, serve=False)
            monkeypatch.setattr(type(hass.config_entries), "async_forward_entry_setups", fail_forward)
            entry = await _create_observe_entry(hass)
            assert entry.state is ConfigEntryState.SETUP_ERROR
            (observer,) = forwarded
            assert not observer.cancel_observers
            assert not observer.listeners
            assert observer._shadow_diagnostic_task is None
            assert not observer.shadow_diagnostics.rows
            assert not er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)

            def acquire_project_again():
                project = ProjectData(tmp_path / ".storage", entry.entry_id)
                with project.acquire(active=True, observe_only=True):
                    pass

            await hass.async_add_executor_job(acquire_project_again)
        finally:
            await hass.async_stop(force=True)

    asyncio.run(asyncio.wait_for(exercise(), timeout=20))


def test_observe_unloads_without_publishing_an_inflight_calculation(tmp_path, monkeypatch):
    async def exercise():
        hass = HomeAssistant(str(tmp_path))
        config = ha_demo.prepare(tmp_path, serve=False)
        calculation_started = asyncio.Event()
        unloading_platform = asyncio.Event()
        release = Event()
        refresh = unload = None
        published = []

        def report(*args, **kwargs):
            hass.loop.call_soon_threadsafe(calculation_started.set)
            assert release.wait(timeout=10)
            return {}

        def capture(rows):
            if rows:
                published.append(rows)
            publish(rows)

        try:
            await ha_demo.setup_core(hass, config, serve=False)
            entry = await _create_observe_entry(hass)
            assert entry.state is ConfigEntryState.LOADED
            observer = entry.runtime_data
            await hass.async_block_till_done(wait_background_tasks=True)
            profile = room_forecast.validate_profile(_profile()) | {"signal_ids": {}}
            await hass.async_add_executor_job(observer.store.put_room_forecast_profile, profile)
            publish = observer.shadow_diagnostics.async_publish
            monkeypatch.setattr(observer.shadow_diagnostics, "async_publish", capture)
            monkeypatch.setattr(room_forecast, "report", report)
            unload_platforms = type(hass.config_entries).async_unload_platforms

            async def track_unload(manager, config_entry, platforms):
                if config_entry is entry:
                    unloading_platform.set()
                return await unload_platforms(manager, config_entry, platforms)

            monkeypatch.setattr(type(hass.config_entries), "async_unload_platforms", track_unload)
            refresh = asyncio.create_task(observer._refresh_shadow_diagnostics())
            await asyncio.wait_for(calculation_started.wait(), timeout=5)
            unload = asyncio.create_task(hass.config_entries.async_unload(entry.entry_id))
            await asyncio.wait_for(unloading_platform.wait(), timeout=5)
            assert not unload.done()
            assert not refresh.done()
            release.set()
            assert await unload
            await refresh
            assert observer.closed
            assert published == []
        finally:
            release.set()
            await asyncio.gather(*(task for task in (refresh, unload) if task is not None), return_exceptions=True)
            await hass.async_stop(force=True)

    asyncio.run(asyncio.wait_for(exercise(), timeout=25))


def test_night_reference_is_independent_of_cached_plan(tmp_path, journal, monkeypatch):
    from test_room_adaptive import _night_model

    store, bindings = journal
    profile = _profile()
    profile["zones"][ZONE]["shadow"].update(_night_model())
    _activate(store, bindings, profile)
    for sensor, value in ((ROOM, 19), (PUMP, 0), (VALVE, 0)):
        event(store, bindings[sensor], NOW, value)

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return (NOW + MIN).astimezone(tz)

    monkeypatch.setattr(observe_live, "datetime", Clock)
    (tmp_path / ".storage").mkdir()

    async def exercise():
        hass = HomeAssistant(str(tmp_path))
        observer = observe_live.LiveObserver(hass, "night", observe_only=True)
        await observer.async_prepare_storage()
        observer.store = observer.report_store = store
        observer.bindings = {b["signal_id"]: b for b in bindings.values()}
        try:
            await observer._refresh_shadow_diagnostics()
            frozen = store.night_caps()
            assert frozen[ZONE] and observer._mpc["night_caps"] == frozen
            observer._mpc = None
            context = observer._mpc_options(profile)["mpc_context"]
            assert context["previous"] is None and context["night_caps"] == frozen
            await observer._refresh_shadow_diagnostics()
            assert store.night_caps() == frozen
        finally:
            await observer.async_stop()

    asyncio.run(asyncio.wait_for(exercise(), timeout=30))
