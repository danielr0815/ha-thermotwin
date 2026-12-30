"""Commission a synthetic installation over authenticated HA WebSockets."""

import asyncio
from datetime import UTC, datetime, timedelta
from math import isfinite
import socket

from aiohttp import ClientSession
from homeassistant.auth.const import GROUP_ID_ADMIN, GROUP_ID_READ_ONLY
from homeassistant.components.recorder import statistics
from homeassistant.components.recorder.models import StatisticMeanType
from homeassistant.components.recorder.tasks import SynchronizeTask
from homeassistant.const import EVENT_CALL_SERVICE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import DATA_INSTANCE

from custom_components.thermotwin import installation, observe_live, room_forecast
from scripts import ha_demo
from test_installation_fit import _history
from test_shadow_diagnostics import _create_observe_entry

HOUR = timedelta(hours=1)
ROOM, OUTDOOR = "sensor.air", "sensor.outdoor"
PUMP, VALVE, WINDOW = "number.pump", "number.valve", "binary_sensor.window"
PROPOSAL = dict(
    pump=PUMP, outdoor=OUTDOOR, circuits={"a": dict(valve=VALVE, length_m=50)},
    zones={"lab": dict(name="Lab", indoor=ROOM, windows=[WINDOW], area_m2=22, height_m=2.4,
                       paths={"a": dict(meters=50, own=True)})},
)
TEMPERATURE = {"unit_of_measurement": "°C"}
PERCENT = {"unit_of_measurement": "%"}


async def _committed(recorder):
    """Wait for a commit even if the worker has just dequeued the last event."""
    done = asyncio.get_running_loop().create_future()
    recorder.queue_task(SynchronizeTask(done))
    await done


async def _seed(hass, start):
    """Send real HA state events and import only the older outdoor means."""
    registry = er.async_get(hass)
    for entity in (ROOM, OUTDOOR, PUMP, VALVE, WINDOW):
        domain, name = entity.split(".")
        assert registry.async_get_or_create(domain, "test", name, suggested_object_id=name).entity_id == entity
    hass.states.async_set(WINDOW, "off", {"device_class": "window"}, timestamp=start.timestamp())
    hass.states.async_set(PUMP, "100", PERCENT, timestamp=start.timestamp())
    _, samples = _history(days=20)
    means = []
    for index, row in enumerate(samples):
        at = start + HOUR * index
        values = row["zones"]["lab"]
        hass.states.async_set(VALVE, "100" if row["duties"]["a"] else "0", PERCENT, timestamp=at.timestamp())
        hass.states.async_set(ROOM, str(values["indoor"]), TEMPERATURE, timestamp=at.timestamp())
        if index < 48:
            means.append({"start": at, "mean": values["outdoor"]})
        else:
            hass.states.async_set(OUTDOOR, str(values["outdoor"]), TEMPERATURE, timestamp=at.timestamp())
    recorder = hass.data[DATA_INSTANCE]
    await _committed(recorder)
    statistics.async_import_statistics(hass, dict(
        statistic_id=OUTDOOR, source="recorder", mean_type=StatisticMeanType.ARITHMETIC,
        unit_class="temperature", unit_of_measurement="°C", has_sum=False, name=None,
    ), means)
    await _committed(recorder)


async def _connect(hass, client, url, group):
    user = await hass.auth.async_create_user(group, group_ids=[group])
    token = await hass.auth.async_create_refresh_token(user, client_id=url)
    ws = await client.ws_connect(url + "/api/websocket")
    assert (await ws.receive_json())["type"] == "auth_required"
    await ws.send_json(dict(type="auth", access_token=hass.auth.async_create_access_token(token)))
    assert (await ws.receive_json())["type"] == "auth_ok"
    count = 0

    async def request(action=None, *, command="installation", error=None, **data):
        nonlocal count
        count += 1
        if action is not None:
            data["action"] = action
        await ws.send_json(dict(id=count, type="thermotwin/" + command, **data))
        reply = await ws.receive_json()
        assert reply["id"] == count
        if error:
            assert not reply["success"] and reply["error"]["code"] == error, reply
            return None
        assert reply["success"], reply
        return reply["result"]

    return ws, request


def test_recorder_commissioning_over_authenticated_websocket(tmp_path, monkeypatch):
    # All fixture states follow registry creation and belong to this Recorder
    # run. Advance only ThermoTwin's clock, preserving HA's real scheduling.
    start = (datetime.now(UTC) + 24 * HOUR).replace(hour=0, minute=0, second=0, microsecond=0)
    cutoff = start + 20 * 24 * HOUR
    now = cutoff + timedelta(seconds=30)

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return now.astimezone(tz) if tz else now.replace(tzinfo=None)

    for module in (installation, observe_live, room_forecast):
        monkeypatch.setattr(module, "datetime", Clock)
    monkeypatch.setattr(installation, "YIELD_SECONDS", 0)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    monkeypatch.setattr(ha_demo, "PORT", port)
    url = f"http://127.0.0.1:{port}"

    async def exercise():
        nonlocal now
        hass = HomeAssistant(str(tmp_path))
        try:
            await ha_demo.setup_core(hass, ha_demo.prepare(tmp_path, serve=True), serve=True)
            entry = await _create_observe_entry(hass)
            await _seed(hass, start)
            calls = []
            hass.bus.async_listen(EVENT_CALL_SERVICE, lambda event: calls.append(event.data))
            async with ClientSession() as client:
                admin_ws, admin = await _connect(hass, client, url, GROUP_ID_ADMIN)
                guest_ws, guest = await _connect(hass, client, url, GROUP_ID_READ_ONLY)
                try:
                    await guest("suggest", error="unauthorized")
                    view = await admin("suggest")
                    identities = {c["entity_id"]: c["identity"] for c in view["candidates"]
                                  if c["entity_id"] in {ROOM, OUTDOOR, PUMP, VALVE, WINDOW}}
                    assert len(identities) == 5 and not view["configured"]
                    payload = dict(proposal=PROPOSAL, identities=identities, confirmed=True,
                                   ages={ROOM: 3600, OUTDOOR: 3600})
                    await guest("start", payload=payload, revision=view["revision"], error="unauthorized")
                    await admin("start", payload=payload, revision=view["revision"])
                    await entry.runtime_data.installation.task
                    result = await admin("get")
                    assert result["status"] == "review" and not result["configured"], result
                    assert not entry.runtime_data.bindings
                    assert result["coverage"][ROOM]["raw_hours"] == 480
                    assert result["coverage"][OUTDOOR] == dict(raw_hours=432, statistics_hours=48, missing_hours=0)
                    fit = result["fit"]["zones"]["lab"]
                    assert fit["status"] == "tested" and fit["metrics"]["24"]["test_days"] >= 2
                    assert not (await admin(command="room_forecast"))["configured"]
                    apply = dict(revision=result["revision"], payload=dict(zones=["lab"], confirmed=True, learn=True))
                    await guest("apply", **apply, error="unauthorized")
                    await admin("apply", revision=result["revision"], payload={"zones": ["lab"]}, error="invalid_input")
                    assert not entry.runtime_data.bindings
                    applied = await admin("apply", **apply)
                    assert applied["configured"] and applied["status"] == "applied"
                    assert len(entry.runtime_data.bindings) == 5
                    await entry.runtime_data._room_forecast_hour(now)
                    now += timedelta(minutes=1)
                    hass.states.async_set(ROOM, "20.25", TEMPERATURE, timestamp=(now - timedelta(seconds=1)).timestamp())
                    await _committed(hass.data[DATA_INSTANCE])
                    forecast = await admin(command="room_forecast")
                    assert forecast["profile"]["zones"]["lab"]["models"] == fit["models"]
                    assert forecast["current"]["lab"]["indoor"] == 20.25
                    assert {row["horizon"] for row in forecast["rows"]} == {1, 3, 6, 12, 24}
                    assert all(isfinite(row["predicted"]) and "reduced" not in row["quality"] for row in forecast["rows"])
                    assert await hass.config_entries.async_reload(entry.entry_id)
                    restarted = await admin("get")
                    assert restarted["status"] == "applied" and restarted["learning"]["evidence"].keys() == {"lab"}
                    from custom_components.thermotwin.installation_profile import source_key
                    manager = entry.runtime_data.installation
                    assert manager.state["learning"]["sources"] == source_key(manager._active, manager._bindings())
                    limits = dict(minimum_flow_lph=10, maximum_flow_lph=90, maximum_groups=1,
                                  opening_s=180, closing_s=180, minimum_run_s=120, minimum_pause_s=120,
                                  watchdog_s=60, stop_s=10)
                    trial = dict(revision=restarted["revision"], payload={"zones": ["lab"], "limits": limits, "assignment": restarted["assignment"]})
                    await guest("rehearse", **trial, error="unauthorized")
                    await admin("rehearse", revision=restarted["revision"],
                                payload=trial["payload"] | {"approved": True}, error="invalid_input")
                    result = await admin("rehearse", **trial)
                    assert result["scope"] == "synthetic" and not result["site_takeover_authorized"]
                    assert result["status"] == "blocked" and result["simulation"] is None
                    assert (await admin("get"))["revision"] == restarted["revision"]
                    await admin("stop_learning", revision=restarted["revision"], payload={"confirmed": True})
                    reloaded = await admin(command="room_forecast")
                    assert reloaded["profile"] == forecast["profile"]
                    assert reloaded["current"]["lab"]["measurement_key"] == forecast["current"]["lab"]["measurement_key"]
                    # A new binding revision begins after the training cutoff.
                    # Its age policy must never be applied retroactively.
                    await admin(command="observe_bind", binding=dict(
                        entity_id=ROOM, kind="room_temperature", max_age_seconds=300,
                    ))
                    revision = (await admin("get"))["revision"]
                    assert manager.pilot_evidence()["zones"] == {}
                    await admin("start", revision=revision, payload={"confirmed": True,
                                "assignment": restarted["assignment"]}, error="invalid_input")
                    await admin("start", revision=revision, payload={"confirmed": True,
                                "assignment": (await admin("get"))["assignment"]})
                    await entry.runtime_data.installation.task
                    retry = await admin("get")
                    assert retry["status"] == "review" and retry["configured"]
                    assert retry["coverage"][ROOM]["missing_hours"] == 480
                    assert retry["fit"]["zones"]["lab"]["status"] == "insufficient"
                    await admin("apply", revision=retry["revision"], payload=apply["payload"], error="invalid_input")
                    assert (await admin(command="room_forecast"))["profile"] == forecast["profile"]
                    assert not calls
                finally:
                    await guest_ws.close()
                    await admin_ws.close()
        finally:
            await hass.async_stop(force=True)

    asyncio.run(asyncio.wait_for(exercise(), timeout=60))
