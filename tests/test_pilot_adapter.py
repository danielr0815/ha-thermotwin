"""Synthetic HA outputs, deterministic local contact, clocks and failure injection."""

import asyncio
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from functools import wraps
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from homeassistant.const import EVENT_CALL_SERVICE
from homeassistant.core import Context, HomeAssistant, State, callback
from homeassistant.helpers.config_validation import make_entity_service_schema
from homeassistant.helpers.event import async_track_state_change_event

from custom_components.thermotwin.pilot_adapter import PilotAdapter, PilotLimit, PilotOutput, PilotSite

PUMP, A, B, OTHER = "switch.pump", "number.first", "switch.second", "switch.other"
ROOM, LIMIT, CONTACT = "sensor.room", "sensor.supply", "binary_sensor.local"
FEEDBACK, VALVE_FB = "binary_sensor.pump", "sensor.first"
PERCENT = {"unit_of_measurement": "%", "min": 0, "max": 100, "step": 0.1}


def site():
    return PilotSite(
        "synthetic", PilotOutput(PUMP, FEEDBACK),
        {"here": (PilotOutput(A, VALVE_FB), PilotOutput(B)), "elsewhere": (PilotOutput(OTHER),)},
        {"here": PilotLimit(ROOM, 5, 25), "elsewhere": PilotLimit("sensor.other", 5, 26)},
        CONTACT, (PilotLimit(LIMIT, 5, 43),),
        opening_s=10, stop_s=4, max_run_s=20, session_s=60, max_age_s=120, minimum_pause_s=3,
    )


def asynchronous(test):
    @wraps(test)
    def run(*args, **kwargs):
        return asyncio.run(test(*args, **kwargs))
    return run


class Plant:
    def __init__(self, config=None):
        self.now = 0
        self.microseconds = 0
        self.states = {}
        self.commands = []
        self.ready = True
        self.changed = set()
        self.fail = set()
        self.drop = set()
        self.hook = None
        self.services = SimpleNamespace(async_call=self.dispatch, has_service=lambda domain, service: True)
        self.config = config or site()
        self.adapter = PilotAdapter(
            self, self.config, qualified=lambda: self.ready, same_identity=lambda k: k not in self.changed,
            monotonic=lambda: self.now, utcnow=self.utc,
        )
        for key in (PUMP, FEEDBACK, A, B, VALVE_FB, OTHER, CONTACT, ROOM, "sensor.other", LIMIT):
            self.put(key, "20" if key in (ROOM, LIMIT, "sensor.other") else
                     "0" if key in (A, VALVE_FB) else "off")
        self.now = self.config.minimum_pause_s

    def utc(self):
        return datetime(2026, 12, 1, tzinfo=timezone.utc) + timedelta(seconds=self.now, microseconds=self.microseconds)

    def put(self, key, value, *, emit=True, age=0, attrs=None, context=None):
        previous = self.states.get(key)
        if attrs is None:
            if key in (ROOM, "sensor.other", LIMIT):
                attrs = {"unit_of_measurement": "°C"}
            elif key in (A, VALVE_FB):
                attrs = PERCENT
        if value is None:
            self.states.pop(key, None)
            state = None
        else:
            state = self.states[key] = State(key, value, attrs, last_reported=self.utc() - timedelta(seconds=age),
                                             context=context)
        if emit:
            self.adapter.state_changed(SimpleNamespace(data=dict(entity_id=key, old_state=previous, new_state=state)))

    def service(self, domain="switch", service="turn_on", context=None, **data):
        self.adapter.service_called(SimpleNamespace(
            context=context or Context(), data=dict(domain=domain, service=service, service_data=data)))

    async def dispatch(self, domain, service, data, *, blocking, context):
        assert blocking is True and isinstance(context, Context)
        key = data["entity_id"]
        assert key in (PUMP, A, B, OTHER)
        if key == A:
            assert (domain, service) == ("number", "set_value")
            assert set(data) == {"entity_id", "value"} and data["value"] in (0, 100)
            value = data["value"]
        else:
            assert domain == "switch" and service in ("turn_on", "turn_off")
            assert set(data) == {"entity_id"}
            value = 100 if service == "turn_on" else 0
        self.commands.append((key, value))
        self.service(domain, service, context, **data)
        if self.hook:
            await self.hook(key, value)
        if (key, value) in self.fail:
            raise RuntimeError("PRIVATE ADDRESS")
        self.microseconds += 1
        for signal in {PUMP: (PUMP, FEEDBACK), A: (A, VALVE_FB)}.get(key, (key,)):
            if (signal, value) not in self.drop:
                self.put(signal, str(value) if key == A else "on" if value else "off", context=context)

    async def tick(self, dt=0):
        self.now += dt
        await self.adapter.async_tick()
        return self.phase

    @property
    def phase(self):
        return self.adapter.status()["phase"]

    async def release(self, duration=12):
        await self.adapter.async_arm("here", duration)
        self.now += 1
        self.put(CONTACT, "on")
        return await self.tick()

    async def run(self):
        assert await self.release() == "opening"
        assert await self.tick(10) == "running"


@pytest.mark.parametrize("changes", [
    {"opening_s": True}, {"opening_s": 0}, {"stop_s": -1}, {"minimum_pause_s": 901},
    {"max_run_s": 3601}, {"session_s": 7201}, {"session_s": 34}, {"max_age_s": 301},
    {"site_id": ""}, {"enable": "switch.enable"}, {"enable": FEEDBACK},
    {"pump": PilotOutput(A)}, {"rooms": {}}, {"zones": {"here": ()}},
    {"rooms": {"here": PilotLimit(ROOM, 1, 36), "elsewhere": PilotLimit("sensor.b", 1, 24)}},
    {"protection": (PilotLimit(ROOM, 5, 23),)}, {"protection": [PilotLimit(LIMIT, 5, 43)]},
])
def test_configuration_is_complete_bounded_and_non_overlapping(changes):
    with pytest.raises(ValueError):
        replace(site(), **changes)


@pytest.mark.parametrize("create", [
    lambda: PilotOutput("light.unknown"), lambda: PilotOutput("switch.*"),
    lambda: PilotOutput("switch.valid", "input_boolean.feedback"),
    lambda: PilotLimit("sensor.room", float("nan"), 25),
    lambda: PilotLimit("sensor.room", True, 25),
    lambda: PilotLimit("sensor.room", 25, 25), lambda: PilotLimit("switch.room", 5, 22),
])
def test_invalid_bindings(create):
    with pytest.raises(ValueError):
        create()


@asynchronous
async def test_exact_pulse_one_zone_two_valves_no_automatic_restart():
    p = Plant()
    assert p.adapter.safe and not p.commands
    assert await p.release() == "opening"
    assert p.commands == [(A, 100), (B, 100)]
    assert await p.tick(9) == "opening"
    assert await p.tick(1) == "running"
    assert p.commands[-1] == (PUMP, 100)
    assert p.adapter.status()["remaining_s"] == 12
    with pytest.raises(ValueError, match="busy"):
        await p.adapter.async_arm("elsewhere", 3)
    assert await p.tick(11) == "running"
    assert await p.tick(1) == "coasting"
    assert p.commands[-1] == (PUMP, 0)
    await p.adapter.async_stop()
    assert await p.tick(3) == "coasting"
    assert await p.tick(1) == "idle"
    assert p.adapter.safe and p.adapter.status()["reason"] == "completed"
    assert p.commands == [(A, 100), (B, 100), (PUMP, 100), (PUMP, 0), (A, 0), (B, 0)]
    with pytest.raises(ValueError, match="minimum_pause"):
        await p.adapter.async_arm("here", 12)
    await p.tick(3)
    with pytest.raises(ValueError, match="release_missing"):
        await p.adapter.async_arm("here", 12)
    p.put(CONTACT, "off")
    await p.adapter.async_arm("elsewhere", 1)
    assert await p.tick(60) == "idle"
    assert p.adapter.status()["reason"] == "session_expired"
    assert (OTHER, 100) not in p.commands


@pytest.mark.parametrize("key, value, attrs, age", [
    (CONTACT, "on", None, 0), (CONTACT, "unknown", None, 0), (CONTACT, "off", None, 120),
    (CONTACT, "off", {"restored": True}, 0), (CONTACT, "off", None, -1),
    (A, "0", PERCENT | {"min": -1}, 0), (A, "0", PERCENT | {"max": 101}, 0),
    (A, "0", PERCENT | {"step": 3}, 0), (A, "0", PERCENT | {"step": False}, 0),
    (A, "0", PERCENT | {"unit_of_measurement": "V"}, 0), (A, "50", None, 0),
    (VALVE_FB, "100", None, 0), (B, "off", {"assumed_state": True}, 0),
    (OTHER, "on", None, 0), (PUMP, "off", {"optimistic": True}, 0),
    (FEEDBACK, "on", None, 0), (FEEDBACK, "unavailable", None, 0),
    (LIMIT, "43", None, 0), (LIMIT, "5", None, 0), (LIMIT, "nan", None, 0),
    (ROOM, None, None, 0), (ROOM, "unknown", None, 0), (ROOM, "25", None, 0),
    (ROOM, "21", {"unit_of_measurement": "°F"}, 0), (ROOM, "21", None, 121),
])
@asynchronous
async def test_missing_stale_uncertain_and_out_of_bound_states_never_arm(key, value, attrs, age):
    p = Plant()
    p.put(key, value, attrs=attrs, age=age)
    with pytest.raises(ValueError):
        await p.adapter.async_arm("here", 10)
    await p.adapter.async_stop()
    assert not p.commands and p.adapter.safe


@pytest.mark.parametrize("zone, duration", [("missing", 2), ("here", True), ("here", 0), ("here", 21)])
@asynchronous
async def test_bad_request(zone, duration):
    p = Plant()
    with pytest.raises(ValueError):
        await p.adapter.async_arm(zone, duration)
    assert p.adapter.safe and not p.commands


@asynchronous
async def test_initial_pause_and_qualification_are_mandatory():
    p = Plant()
    p.now = 2
    with pytest.raises(ValueError, match="minimum_pause"):
        await p.adapter.async_arm("here", 10)
    p.now, p.ready = 3, 1
    with pytest.raises(ValueError, match="qualification_missing"):
        await p.adapter.async_arm("here", 10)
    p.ready = True
    p.changed.add(A)
    with pytest.raises(ValueError, match="identity_changed"):
        await p.adapter.async_arm("here", 10)
    assert not p.commands


@pytest.mark.parametrize("trigger", ["same_time", "user", "automation", "missed", "too_late", "brief"])
@asynchronous
async def test_new_physical_edge_required(trigger):
    p = Plant()
    await p.adapter.async_arm("here", 20)
    if trigger != "same_time":
        p.now += 32 if trigger == "too_late" else 1
    context = Context(user_id="api") if trigger == "user" else (
        Context(parent_id="automation") if trigger == "automation" else None)
    p.put(CONTACT, "on", emit=trigger != "missed", context=context)
    if trigger == "brief":
        p.put(CONTACT, "off")
    assert await p.tick() == "idle"
    assert not p.commands


@pytest.mark.parametrize("phase", ["armed", "opening", "starting", "running", "coasting", "closing"])
@pytest.mark.parametrize("trigger", ["contact", "hot", "missing", "foreign", "qualification"])
@asynchronous
async def test_shutdown_in_every_phase_preserves_flow_path(phase, trigger):
    p = Plant()
    if phase == "armed":
        await p.adapter.async_arm("here", 12)
        p.now += 1
        p.put(CONTACT, "on")
    else:
        if phase == "starting":
            p.drop.add((FEEDBACK, 100))
        await p.release()
        if phase != "opening":
            await p.tick(10)
        if phase in ("coasting", "closing"):
            await p.adapter.async_stop()
        if phase == "closing":
            p.fail.add((B, 0))
            await p.tick(4)
    assert p.phase == phase
    before = len(p.commands)
    if trigger == "contact":
        p.put(CONTACT, "off")
        p.put(CONTACT, "on")
    elif trigger == "hot":
        p.put(LIMIT, "44")
        p.put(LIMIT, "20")
    elif trigger == "missing":
        p.put(ROOM, None)
        p.put(ROOM, "21")
    elif trigger == "foreign":
        p.service(entity_id=[A])
    else:
        p.ready = False
    await p.tick()
    p.fail.clear()
    await p.tick(4)
    await p.tick(4)
    assert p.adapter.safe
    assert not any(value for _, value in p.commands[before:])
    if phase == "armed":
        assert not p.commands
    if (PUMP, 100) in p.commands:
        assert p.commands.index((PUMP, 0)) < p.commands.index((A, 0))


@pytest.mark.parametrize("trigger", ["stop", "contact", "overheat", "restart_command"])
@pytest.mark.parametrize("blocked", [A, PUMP])
@asynchronous
async def test_abort_during_ha_call_never_starts_another_output(trigger, blocked):
    p = Plant()
    pending, proceed = asyncio.Event(), asyncio.Event()

    async def pause(key, value):
        if (key, value) == (blocked, 100):
            pending.set()
            await proceed.wait()

    p.hook = pause
    if blocked == PUMP:
        assert await p.release() == "opening"
        active = asyncio.create_task(p.tick(10))
    else:
        active = asyncio.create_task(p.release())
    await pending.wait()
    stopper = None
    if trigger == "stop":
        stopper = asyncio.create_task(p.adapter.async_stop())
        await asyncio.sleep(0)
    elif trigger == "contact":
        p.put(CONTACT, "off")
    elif trigger == "overheat":
        p.put(ROOM, "25")
    else:
        p.service(domain="homeassistant", service="toggle", area_id=["boiler"])
    before = len(p.commands)
    assert p.phase == "stopping"
    await p.tick()
    proceed.set()
    await active
    if stopper:
        await stopper
    await p.tick(4)
    assert p.adapter.safe and not any(value for _, value in p.commands[before:])
    assert (blocked, 0) in p.commands


@pytest.mark.parametrize("kind", ["valve", "pump", "absent_service", "late_confirmation"])
@asynchronous
async def test_missing_ack_never_authorizes_pump_or_extends_pulse(kind):
    p = Plant()
    if kind == "absent_service":
        p.fail.add((A, 100))
    else:
        p.drop.add((FEEDBACK if kind == "pump" else VALVE_FB, 100))
    await p.release()
    if kind == "pump":
        assert await p.tick(10) == "starting"
    if kind == "late_confirmation":
        p.now += 6
        p.put(VALVE_FB, "100")
    await p.tick(5)
    assert not p.adapter.status()["armed"]
    assert "PRIVATE" not in str(p.adapter.status())
    if kind == "pump":
        assert p.commands[-1] == (PUMP, 0)
    else:
        assert (PUMP, 100) not in p.commands
    await p.tick(4)
    assert p.adapter.safe


@asynchronous
async def test_bad_pump_feedback_preserves_flow_and_retries_until_confirmed():
    p = Plant()
    await p.run()
    p.drop.add((FEEDBACK, 0))
    p.ready = False
    assert await p.tick() == "stopping"
    for _ in range(3):
        assert await p.tick(5) == "stopping"
    assert p.commands[-4:] == [(PUMP, 0)] * 4
    p.put(FEEDBACK, "off")
    assert await p.tick() == "coasting"
    p.put(PUMP, "on")
    p.put(PUMP, "off")
    assert await p.tick(3) == "stopping"  # The prior feedback predates this new stop.
    p.drop.clear()
    assert await p.tick(1) == "coasting"
    assert await p.tick(3) == "coasting"
    assert await p.tick(1) == "idle"


@asynchronous
async def test_changed_identity_blocks_dispatch_until_original_returns():
    p = Plant()
    await p.run()
    p.changed.add(PUMP)
    assert await p.tick() == "stopping"
    assert await p.tick(10) == "stopping"
    assert p.commands[-1] == (PUMP, 100)
    p.changed.clear()
    assert await p.tick() == "coasting"
    p.changed.add(A)
    assert await p.tick(4) == "closing"
    assert (A, 0) not in p.commands
    p.changed.clear()
    assert await p.tick() == "idle"
    assert p.commands[-1] == (A, 0)


@asynchronous
async def test_recovery_is_off_only_and_ignores_lost_authorization():
    p = Plant()
    p.ready = False
    for key in (PUMP, FEEDBACK, B):
        p.put(key, "on")
    assert await p.tick(10) == "idle" and not p.commands
    await p.adapter.async_recover()
    assert p.phase == "coasting" and p.commands == [(PUMP, 0)]
    await p.tick(4)
    assert p.adapter.safe and p.commands == [(PUMP, 0), (A, 0), (B, 0), (OTHER, 0)]
    assert p.adapter.status()["reason"] == "restart"


@asynchronous
async def test_pending_late_pump_on_does_not_allow_closing_or_rearming():
    p = Plant()
    delayed, released = asyncio.Event(), asyncio.Event()

    async def pause(key, value):
        if (key, value) == (PUMP, 100):
            await delayed.wait()
            released.set()

    p.hook = pause
    await p.release()
    with patch("custom_components.thermotwin.pilot_adapter._CALL_TIMEOUT", 0.01):
        assert await p.tick(10) == "stopping"
    assert p.commands[-1] == (PUMP, 0)
    assert await p.tick(8) == "stopping"
    with pytest.raises(ValueError, match="busy"):
        await p.adapter.async_arm("here", 2)
    delayed.set()
    await released.wait()
    await asyncio.sleep(0)
    assert await p.tick() == "coasting" and p.commands[-1] == (PUMP, 0)
    assert await p.tick(4) == "idle"


@asynchronous
async def test_cancelled_tick_cannot_forget_a_service_or_authorize_next_valve():
    p = Plant()
    started, release = asyncio.Event(), asyncio.Event()

    async def pause(key, value):
        if (key, value) == (A, 100):
            started.set()
            await release.wait()

    p.hook = pause
    task = asyncio.create_task(p.release())
    await started.wait()
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    await p.tick()
    assert await p.tick(4) == "closing" and not p.adapter.safe
    release.set()
    await asyncio.sleep(0)
    await asyncio.sleep(0)
    assert await p.tick() == "idle"
    assert p.commands == [(A, 100), (A, 0), (A, 0)]


@asynchronous
async def test_optional_feedback_and_technical_sensors_and_binding_snapshot():
    config = replace(site(), pump=PilotOutput(PUMP), zones={"here": (PilotOutput(A),)},
                     rooms={"here": PilotLimit(ROOM, 5, 25)}, protection=())
    p = Plant(config)
    config.zones["here"] = (PilotOutput(OTHER),)
    p.put(LIMIT, None)
    p.put(VALVE_FB, None)
    p.put(FEEDBACK, None)
    await p.run()
    p.service(entity_id="switch.unrelated")
    p.service(domain="light", entity_id="light.other")
    assert await p.tick(1) == "running"
    p.put(A, "0")
    assert await p.tick() == "coasting"
    assert await p.tick(4) == "idle"
    assert p.commands == [(A, 100), (PUMP, 100), (PUMP, 0), (A, 0)]


@pytest.mark.parametrize("pump_key", [PUMP, "number.pump"])
@asynchronous
async def test_real_ha_event_bus_and_services_are_confined_to_synthetic_entities(tmp_path, pump_key):
    hass = HomeAssistant(str(tmp_path))
    config = replace(site(), pump=PilotOutput(pump_key), zones={"here": (PilotOutput(A),)},
                     rooms={"here": PilotLimit(ROOM, 5, 25)}, protection=())
    elapsed = [0]
    adapter = PilotAdapter(hass, config, qualified=lambda: True, same_identity=lambda k: True,
                           monotonic=lambda: elapsed[0])
    calls = []
    manual = []
    valve_contexts = []
    numeric = pump_key.startswith("number.")

    async def service(call):
        key, = call.data["entity_id"]
        value = call.data.get("value", 100 if call.service == "turn_on" else 0)
        assert value in (0, 100)
        calls.append((key, value))
        if call.domain == "number":
            # The valve reports through a synthetic fieldbus without HA context.
            if key == A:
                valve_contexts.append(call.context)
            hass.states.async_set(key, str(value), PERCENT, context=None if key == A else call.context)
        else:
            hass.states.async_set(key, "on" if call.service == "turn_on" else "off", context=call.context)

    hass.services.async_register("number", "set_value", service, make_entity_service_schema({"value": int}))
    hass.services.async_register("switch", "turn_on", service, make_entity_service_schema({}))
    hass.services.async_register("switch", "turn_off", service, make_entity_service_schema({}))
    hass.states.async_set(A, "0", PERCENT)
    hass.states.async_set(pump_key, "0" if numeric else "off", PERCENT if numeric else {},
                          timestamp=(datetime.now(timezone.utc) - timedelta(seconds=3)).timestamp())
    hass.states.async_set(CONTACT, "off")
    hass.states.async_set(ROOM, "20", {"unit_of_measurement": "°C"})
    stop_changes = async_track_state_change_event(hass, adapter.entities, adapter.state_changed)
    @callback
    def observe_override(event):
        if zone := adapter.manual_zone(event):
            manual.append(zone)

    stop_overrides = async_track_state_change_event(hass, adapter.entities, observe_override)
    stop_services = hass.bus.async_listen(EVENT_CALL_SERVICE, adapter.service_called)
    try:
        elapsed[0] += 3
        await adapter.async_arm("here", 12)
        hass.states.async_set(CONTACT, "on")
        await hass.async_block_till_done()
        await adapter.async_tick()
        assert adapter.status()["phase"] == "opening"
        elapsed[0] += 10
        await adapter.async_tick()
        assert adapter.status()["phase"] == "running"
        if numeric:
            await hass.services.async_call("number", "set_value", {"entity_id": pump_key, "value": 100}, blocking=True)
        else:
            await hass.services.async_call("switch", "turn_on", {"entity_id": pump_key}, blocking=True)
        await hass.async_block_till_done()
        await adapter.async_tick()
        assert adapter.status()["phase"] == "coasting"
        elapsed[0] += 4
        await adapter.async_tick()
        assert adapter.safe and adapter.status()["reason"] == "foreign_command"
        await hass.async_block_till_done()
        assert calls == [(A, 100), (pump_key, 100), (pump_key, 100), (pump_key, 0), (A, 0)]
        assert manual == []
        hass.states.async_set(A, "unavailable", PERCENT)
        hass.states.async_set(A, "0", PERCENT)
        await hass.async_block_till_done()
        assert manual == []
        # A foreign change may reuse the spent HA call context.
        hass.states.async_set(A, "40", PERCENT, context=valve_contexts[-1])
        await hass.async_block_till_done()
        assert manual == ["here"]
    finally:
        stop_changes()
        stop_overrides()
        stop_services()
        await hass.async_stop()


@asynchronous
async def test_missing_off_service_blocks_before_first_command_and_loss_aborts():
    p = Plant()
    p.services.has_service = lambda domain, service: service != "turn_off"
    with pytest.raises(ValueError, match="missing_service"):
        await p.adapter.async_arm("here", 12)
    assert not p.commands
    p.services.has_service = lambda domain, service: True
    await p.run()
    p.services.has_service = lambda domain, service: False
    assert await p.tick() == "coasting"
    assert p.commands[-1] == (PUMP, 0)
    assert await p.tick(4) == "idle"


@asynchronous
async def test_no_ack_before_fresh_poll_after_recovery_and_split_reports_survive_retries():
    p = Plant()
    p.drop.update(((PUMP, 0), (FEEDBACK, 0), (OTHER, 0)))
    await p.adapter.async_recover()
    assert p.phase == "stopping" and not p.adapter.safe
    p.now += 1
    p.put(PUMP, "off")
    assert await p.tick(1) == "stopping"
    p.now += 1
    p.put(FEEDBACK, "off")
    assert await p.tick() == "coasting"
    assert await p.tick(4) == "closing" and not p.adapter.safe
    assert p.commands[-3:] == [(A, 0), (B, 0), (OTHER, 0)]
    p.now += 1
    p.put(OTHER, "off")
    assert await p.tick() == "idle"


@asynchronous
async def test_pump_wakes_while_first_valve_closes_halts_bank_and_restarts_coast():
    p = Plant()
    await p.run()
    await p.adapter.async_stop()
    assert p.phase == "coasting"

    async def interrupted(key, value):
        if (key, value) == (A, 0):
            p.put(FEEDBACK, "on")

    p.hook = interrupted
    assert await p.tick(4) == "stopping"
    assert p.commands[-2:] == [(A, 0), (PUMP, 0)] and (B, 0) not in p.commands
    p.hook = None
    assert await p.tick() == "coasting" and p.commands[-1] == (PUMP, 0)
    assert await p.tick(3) == "coasting" and (B, 0) not in p.commands
    assert await p.tick(1) == "idle" and p.commands[-1] == (B, 0)


@asynchronous
async def test_timeout_does_not_stack_stalled_off_services_and_requires_eventual_stop():
    p = Plant()
    await p.run()
    release = asyncio.Event()

    async def stall(key, value):
        if (key, value) == (PUMP, 0):
            await release.wait()

    p.hook = stall
    with patch("custom_components.thermotwin.pilot_adapter._CALL_TIMEOUT", 0.01):
        await p.adapter.async_stop()
    assert p.phase == "stopping"
    for _ in range(3):
        assert await p.tick(5) == "stopping"
    assert p.commands.count((PUMP, 0)) == 1
    release.set()
    await asyncio.sleep(0)
    await asyncio.sleep(0)
    assert await p.tick() == "coasting"
    assert p.commands.count((PUMP, 0)) == 2
    assert await p.tick(4) == "idle"


@asynchronous
async def test_local_edge_alone_cannot_bypass_missing_durable_intent():
    p = Plant()
    p.adapter._qualified = lambda: not p.adapter.released
    await p.adapter.async_arm("here", 12)
    assert not p.adapter.released
    p.now += 1
    p.put(CONTACT, "on")
    assert p.adapter.released
    assert await p.tick() == "idle"
    assert not p.adapter.released and not p.commands


@asynchronous
async def test_elapsed_monotonic_time_expires_a_report_even_if_utc_was_corrected():
    p = Plant(replace(site(), max_age_s=20))
    await p.run()
    fixed = p.utc()
    p.adapter._utcnow = lambda: fixed
    assert await p.tick(6) == "stopping"
    assert p.adapter.status()["reason"] == "stale_state"
    assert p.commands[-1] == (PUMP, 0)
    p.adapter._utcnow = p.utc
    p.put(OTHER, "off")
    assert await p.tick() == "coasting"
    assert await p.tick(4) == "idle"


@asynchronous
async def test_bad_qualification_or_identity_callback_is_opaque_and_fail_closed():
    def unavailable(*_args):
        raise ValueError("private site information")

    p = Plant()
    p.adapter._qualified = unavailable
    with pytest.raises(ValueError, match="^qualification_missing$"):
        await p.adapter.async_arm("here", 5)
    p.adapter._qualified = lambda: True
    await p.run()
    p.adapter._same_identity = unavailable
    assert await p.tick() == "stopping"
    assert p.adapter.status()["reason"] == "identity_changed"
    p.adapter._same_identity = lambda key: True
    assert await p.tick() == "coasting"
    assert await p.tick(4) == "idle"


@asynchronous
async def test_timestamp_without_timezone_is_rejected():
    p = Plant()
    p.states[CONTACT].last_reported = p.utc().replace(tzinfo=None)
    with pytest.raises(ValueError, match="invalid_time"):
        await p.adapter.async_arm("here", 5)


@pytest.mark.parametrize("entity, value", [(ROOM, "20"), (PUMP, "off"), (FEEDBACK, "off"), (A, "0")])
@asynchronous
async def test_user_written_ha_states_cannot_substitute_for_device_reports(entity, value):
    p = Plant()
    p.put(entity, value, context=Context(user_id="api"))
    with pytest.raises(ValueError, match="untrusted_state"):
        await p.adapter.async_arm("here", 12)
    assert not p.commands


@asynchronous
async def test_forged_valve_confirmation_stops_before_pump():
    p = Plant()
    p.drop.add((VALVE_FB, 100))
    assert await p.release() == "opening"
    p.now += 1
    p.put(VALVE_FB, "100", context=Context(user_id="api"))
    assert await p.tick() == "coasting"
    assert await p.tick(4) == "idle"
    assert (PUMP, 100) not in p.commands


@pytest.mark.parametrize("arm_first", [False, True])
@asynchronous
async def test_external_pump_cycle_observes_full_minimum_pause_even_before_takeover(arm_first):
    p = Plant(replace(site(), minimum_pause_s=60, opening_s=1, max_age_s=300))
    if arm_first:
        await p.adapter.async_arm("here", 12)
    p.now = 61
    p.put(PUMP, "on")
    p.put(FEEDBACK, "on")
    p.now = 62
    p.put(PUMP, "off")
    p.put(FEEDBACK, "off")
    assert await p.tick() == "idle"
    assert p.adapter.status()["pause_remaining_s"] == 60
    with pytest.raises(ValueError, match="minimum_pause"):
        await p.adapter.async_arm("here", 12)
    p.now = 121.9
    assert p.adapter.status()["pause_remaining_s"] == 1
    with pytest.raises(ValueError, match="minimum_pause"):
        await p.adapter.async_arm("here", 12)
    assert not p.commands
    p.now = 122
    assert await p.release() == "opening"
    assert await p.tick(1) == "running"


@pytest.mark.parametrize("signal", [PUMP, FEEDBACK])
@pytest.mark.parametrize("value", ["unknown", "unavailable", None, "on"])
@asynchronous
async def test_missing_or_unconfirmed_idle_channel_restarts_pause_only_after_known_off(signal, value):
    p = Plant()
    p.put(signal, value)
    p.now += 20
    assert p.adapter.status()["pause_remaining_s"] == 3
    with pytest.raises(ValueError):
        await p.adapter.async_arm("here", 12)
    p.put(signal, "off")
    p.now += 2
    with pytest.raises(ValueError, match="minimum_pause"):
        await p.adapter.async_arm("here", 12)
    p.now += 1
    await p.adapter.async_arm("here", 12)
    assert not p.commands


@asynchronous
async def test_recent_ha_off_before_listener_and_missed_pulse_while_opening():
    p = Plant(replace(site(), minimum_pause_s=60, opening_s=1, max_age_s=300))
    p.now = 62
    p.put(PUMP, "off", emit=False, age=2)
    p.put(FEEDBACK, "off", emit=False, age=1)
    assert p.adapter.status()["pause_remaining_s"] == 59
    with pytest.raises(ValueError, match="minimum_pause"):
        await p.adapter.async_arm("here", 12)
    p.now = 121
    assert await p.release() == "opening"
    p.now += 0.5
    p.put(PUMP, "off", emit=False)
    assert await p.tick(0.5) == "coasting"
    assert (PUMP, 100) not in p.commands


@asynchronous
async def test_stale_idle_report_and_lost_identity_cannot_resume_previous_off_history():
    p = Plant(replace(site(), max_age_s=10))
    p.now += 10
    assert p.adapter.status()["pause_remaining_s"] == 3
    for key, state in p.states.items():
        state.last_reported = p.utc()  # Same OFF value and last_changed, fresh report only.
    with pytest.raises(ValueError, match="minimum_pause"):
        await p.adapter.async_arm("here", 12)
    p.now += 3
    assert p.adapter.status()["pause_remaining_s"] == 0
    p.changed.add(FEEDBACK)
    await p.tick(1)
    p.changed.clear()
    p.now += 2
    assert p.adapter.status()["pause_remaining_s"] == 3
    with pytest.raises(ValueError, match="minimum_pause"):
        await p.adapter.async_arm("here", 12)


@asynchronous
async def test_foreign_pump_service_before_arm_requires_new_off_reports_and_pause():
    p = Plant()
    p.service(entity_id=PUMP)
    p.now += 5
    with pytest.raises(ValueError, match="pump_unconfirmed"):
        await p.adapter.async_arm("here", 12)
    p.put(PUMP, "off")
    p.now += 1
    with pytest.raises(ValueError, match="pump_unconfirmed"):
        await p.adapter.async_arm("here", 12)
    p.put(FEEDBACK, "off")
    assert p.adapter.status()["pause_remaining_s"] == 3
    await p.tick(3)
    await p.adapter.async_arm("here", 12)
    assert not p.commands


def test_window_contact_is_pinned_current_binary_and_not_an_owned_endpoint():
    p = Plant()
    key = "binary_sensor.window"
    assert key not in p.adapter.entities and not p.adapter.contact_closed(key)
    p.put(key, "off")
    assert p.adapter.contact_closed(key)
    p.put(key, "on")
    event = p.states[key]
    p.put(key, "off")
    assert p.adapter.contact_closed(key) and not p.adapter.contact_closed(key, event)
    assert not p.adapter.contact_closed(key, p.states[CONTACT])
    assert not p.adapter.contact_closed("switch.other")
    for args in (dict(age=120), dict(age=-1), dict(attrs={"assumed_state": True}),
                 dict(attrs={"restored": True}), dict(context=Context(user_id="api"))):
        p.put(key, "off", **args)
        assert not p.adapter.contact_closed(key)
    p.put(key, "unknown")
    assert not p.adapter.contact_closed(key)
    p.put(key, "off")
    p.changed.add(key)
    assert not p.adapter.contact_closed(key)
    assert key not in p.adapter.entities


@asynchronous
async def test_exact_pulse_timer_covers_starting_and_running_without_ceil_or_extension():
    p = Plant()
    p.drop.add((FEEDBACK, 100))
    assert p.adapter.run_remaining_s is None
    await p.release()
    assert p.adapter.run_remaining_s is None
    assert await p.tick(10) == "starting"
    assert type(p.adapter.run_remaining_s) is float
    p.now += 0.75
    assert p.adapter.run_remaining_s == 11.25
    p.put(FEEDBACK, "on")
    assert await p.tick(0.5) == "running"
    assert p.adapter.run_remaining_s == 10.75
    p.now += 10.8
    assert p.adapter.run_remaining_s == 0.0
    assert await p.tick() == "coasting"
    assert p.adapter.run_remaining_s is None


@asynchronous
async def test_last_plan_check_runs_immediately_before_the_first_pump_command():
    p = Plant()
    checked = []

    def eligible():
        if p.phase == "starting" and not p.adapter.pump_requested:
            checked.append(p.phase)
            return False
        return True

    p.adapter._qualified = eligible
    assert await p.release() == "opening"
    assert await p.tick(10) == "coasting"
    assert checked == ["starting"]
    assert not p.adapter.pump_requested and (PUMP, 100) not in p.commands
    assert await p.tick(4) == "idle"
    p = Plant()
    await p.run()
    assert p.adapter.pump_requested
    await p.adapter.async_stop()
    assert await p.tick(4) == "idle"
    assert not p.adapter.pump_requested
