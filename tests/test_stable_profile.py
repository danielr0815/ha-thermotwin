"""Verify that SHADOW stabilization uses observed inputs and ephemeral report state."""

import asyncio
from datetime import timedelta, timezone
from threading import get_ident
from types import SimpleNamespace

import pytest
from homeassistant.core import HomeAssistant

from custom_components.thermotwin import room_forecast as rf
from custom_components.thermotwin.observe_live import LiveObserver
from test_room_thermal import HOUR, MIN, NOW, ROOM, WIN, ZONE, event, journal
from test_shadow import PUMP, VALVE, _activate
from test_shadow_schedule import _database_contents, _scheduled_profile

STABILITY = dict(
    minimum_run_minutes=30, minimum_pause_minutes=15,
    opening_minutes=3, closing_minutes=5, switch_tolerance_k=.1,
)


def _profile(stability=STABILITY):
    profile = _scheduled_profile() | {"shadow_joint": {"rolling": True}}
    if stability is not None:
        profile["shadow_joint"]["stability"] = stability
    return profile


def test_stability_normalizes_only_by_explicit_rolling_opt_in():
    base = rf.validate_profile(_profile(None))
    for version in (
        STABILITY,
        STABILITY | {"ventilation_recovery_minutes": 1},
        STABILITY | {"ventilation_recovery_minutes": 60},
        STABILITY | {"ventilation_recovery_minutes": 180},
        dict(minimum_run_minutes=15, minimum_pause_minutes=120,
             opening_minutes=1, closing_minutes=15, switch_tolerance_k=0),
        dict(minimum_run_minutes=120, minimum_pause_minutes=15,
             opening_minutes=15, closing_minutes=1, switch_tolerance_k=1),
    ):
        config = rf.validate_profile(_profile(version))
        assert config == base | {"shadow_joint": base["shadow_joint"] | {"stability": version}}
        assert type(config["shadow_joint"]["stability"]["switch_tolerance_k"]) is float
        assert rf.required_entities(base) == rf.required_entities(config)
        assert rf.validate_profile(config) == config
    for rolling in (False, None):
        profile = _profile()
        if rolling is None:
            del profile["shadow_joint"]["rolling"]
        else:
            profile["shadow_joint"]["rolling"] = rolling
        with pytest.raises(ValueError, match="requires rolling"):
            rf.validate_profile(profile)


def test_stability_requires_five_exact_bounded_parameters():
    invalid_values = {
        "minimum_run_minutes": (False, 15.0, 0, 16, 135),
        "minimum_pause_minutes": (True, 30.0, -15, 29, 121),
        "opening_minutes": (True, 15.0, 0, 16),
        "closing_minutes": (False, "1", 0, 16),
        "switch_tolerance_k": (False, "0.5", -.01, 1.01, float("nan"), float("inf")),
        "ventilation_recovery_minutes": (None, True, False, 0, -1, 60.0, "60", 181),
    }
    profiles = [
        _profile(STABILITY | {key: invalid})
        for key, values in invalid_values.items() for invalid in values
    ]
    profiles.extend(_profile({k: v for k, v in STABILITY.items() if k != key}) for key in STABILITY)
    profiles.extend(_profile(value) for value in (True, [], {}, STABILITY | {"enabled": True}))
    explicit_null = _profile()
    explicit_null["shadow_joint"]["stability"] = None
    profiles.append(explicit_null)
    for profile in profiles:
        with pytest.raises(ValueError):
            rf.validate_profile(profile)


def test_stability_adds_exact_utc_command_spans_to_existing_read(journal, monkeypatch):
    from custom_components.thermotwin import room_stability

    store, bindings = journal
    now = NOW + 10 * MIN
    local_now = now.astimezone(timezone(timedelta(hours=5, minutes=45)))
    for entity, when, value in (
        (VALVE, NOW - 12 * HOUR + 15 * MIN, 20),
        (ROOM, NOW, 20),
        (VALVE, NOW + 2 * MIN, 25),
        (PUMP, NOW - MIN, 0),
        (PUMP, NOW + 4 * MIN, 40),
        (PUMP, now + MIN, 99),
    ):
        event(store, bindings[entity], when, value)
    reads, plans = [], []
    read = store.report_inputs

    def report_inputs(*args, **kwargs):
        reads.append((args, kwargs))
        return read(*args, **kwargs)

    def capture(**kwargs):
        plans.append(kwargs)
        return {"hypothetical": True}

    monkeypatch.setattr(store, "report_inputs", report_inputs)
    monkeypatch.setattr(room_stability, "stable_plan", capture)
    _activate(store, bindings, _profile(None))
    base_config = store.room_forecast_profile()
    base_rows = rf._issue(store, base_config, bindings.values(), NOW)
    assert base_rows
    reads.clear()
    base = rf.report(store, local_now)
    assert not plans and "shadow_stable" not in base
    (base_read,) = reads

    _activate(store, bindings, _profile())
    config = store.room_forecast_profile()
    assert rf._issue(store, config, bindings.values(), NOW) == base_rows
    database = _database_contents(store)
    reads.clear()
    previous = {"hypothetical": "earlier"}
    result = rf.report(store, local_now, previous_stable=previous)
    assert reads == [base_read]
    assert result["rows"] == base["rows"] and result["current"] == base["current"]
    assert result["shadow_rolling"] == base["shadow_rolling"]
    assert result["shadow_stable"] == {"hypothetical": True}
    (call,) = plans
    assert call["config"] == config and call["hour"] == NOW
    assert call["now"] == now and call["now"].tzinfo is timezone.utc
    assert call["reference"] is result["shadow_rolling"] and call["previous"] is previous
    snapshot = call["snapshots"][ZONE]
    assert not {"last_window_closed_at", "vent_dip_k", "vent_indoor_c"} & snapshot.keys()
    assert set(snapshot["valves"]) == {"loop"}
    valve = snapshot["valves"]["loop"]
    pump = snapshot["pump_history"]
    assert valve[:2] == [(300., 1.), (2700., .2)]
    assert valve[-1] == (480., .25)
    assert pump[-2:] == [(300., 0.), (360., .4)]
    for stream in (valve, pump):
        assert sum(seconds for seconds, _ in stream) == 12 * 3600
        assert all(seconds > 0 and 0 <= command <= 1 for seconds, command in stream)
    assert _database_contents(store) == database


def test_stability_replans_from_observed_window_with_previous_report(journal):
    store, bindings = journal
    raw = _profile()
    for period in raw["zones"][ZONE]["shadow"]["schedule"]["periods"]:
        period.update(minimum_c=21, nominal_c=22, maximum_c=24)
    _activate(store, bindings, raw)
    event(store, bindings[ROOM], NOW, 20)
    event(store, bindings[PUMP], NOW, 0)
    event(store, bindings[VALVE], NOW, 0)
    first = rf.report(store, NOW + MIN)["shadow_stable"]
    assert first is not None
    assert first["zones"][ZONE]["minutes"] > 0
    assert not first["stability"]["previous_used"]
    event(store, bindings[WIN], NOW + 2 * MIN, "on")
    now = NOW + 3 * MIN
    database = _database_contents(store)
    report = rf.report(store, now, previous_stable=first)
    replanned = report["shadow_stable"]
    assert replanned["stability"]["previous_used"]
    rehearsal = rf.report(store, now, previous_stable=first, pilot_limits={})
    assert not rehearsal["shadow_stable"]["stability"]["previous_used"]
    assert replanned["zones"][ZONE]["minutes"] == 0
    assert all("loop" not in interval["groups"] for interval in replanned["intervals"])
    assert report["shadow_rolling"]["zones"][ZONE]["window"] == "open"
    assert _database_contents(store) == database


def test_ventilation_recovery_observes_combined_zone_closure_across_hours(journal, monkeypatch):
    from custom_components.thermotwin import room_stability

    store, bindings = journal
    other = "binary_sensor.second_window"
    bindings[other] = bindings[WIN] | {"entity_id": other, "signal_id": "pin-" + other}
    store.put_mappings([bindings[other]])
    store.put_coverage([
        {**bindings[other], "start": NOW - 13 * HOUR, "end": NOW + HOUR,
         "complete": True, "source_kind": "ha_live"},
    ])
    raw = _profile(STABILITY | {"ventilation_recovery_minutes": 60})
    raw["zones"][ZONE]["windows"].append(other)
    _activate(store, bindings, raw)
    for entity, minute, value in (
        (other, -13 * 60, "off"),
        (ROOM, -25, 21),
        (WIN, -20, "on"),
        (other, -10, "on"),
        (WIN, -5, "off"),
        (ROOM, 0, 19),
        (other, 3, "off"),
        (ROOM, 4, 18),
        (WIN, 9, "on"),
        (ROOM, 10, 17.5),
        (WIN, 11, "off"),
        (ROOM, 14, 23),
    ):
        event(store, bindings[entity], NOW + minute * MIN, value)
    snapshots = []

    def capture(*, snapshots: dict, **kwargs):
        return snapshots[ZONE]

    monkeypatch.setattr(room_stability, "stable_plan", capture)
    zone = timezone(timedelta(hours=5, minutes=45))
    for minute in (2, 7, 10, 13):
        now = (NOW + minute * MIN).astimezone(zone)
        snapshots.append(rf.report(store, now)["shadow_stable"])
    open_first, closed_first, reopened, closed_again = snapshots
    assert open_first["last_window_closed_at"] is None and open_first["vent_dip_k"] is None
    assert closed_first["last_window_closed_at"] == NOW + 3 * MIN
    assert closed_first["last_window_closed_at"].tzinfo is timezone.utc
    assert closed_first["vent_indoor_c"] == 18 and closed_first["vent_dip_k"] == 3
    assert reopened["last_window_closed_at"] is None and reopened["vent_dip_k"] is None
    assert closed_again["last_window_closed_at"] == NOW + 11 * MIN
    assert closed_again["vent_indoor_c"] == 17.5 and closed_again["vent_dip_k"] == .5


def test_ventilation_recovery_clears_unproven_closure_and_dip():
    def span(left, right, value, *, unit=None, quality="measured"):
        return SimpleNamespace(
            start=NOW + left * MIN, end=NOW + right * MIN, value=value,
            unit=unit, quality=quality,
        )

    zone = {"windows": [WIN], "indoor": ROOM}
    closed = span(-30, -20, 0)
    opened = span(-20, -10, 1)
    reclosed = span(-10, 0, 0)
    for interruption in ([], [span(-11, -10, 100, unit="unexpected")]):
        spans = {WIN: [closed, span(-20, -11, 1), *interruption, reclosed]}
        assert rf._ventilation_recovery(spans, zone, NOW, 18) == (None, None)
    intermittent = {WIN: [closed, opened, span(-10, -5, 0), span(-4, 0, 0)]}
    assert rf._ventilation_recovery(intermittent, zone, NOW, 18) == (None, None)
    for temperature in (
        [],
        [span(-25, -21, 21, unit="°C")],
        [span(-25, -20, 21, unit="°C", quality=rf.RECORDER_HELD)],
        [span(-20, -15, 21, unit="°C")],
        [span(-25, -20, 17, unit="°C")],
    ):
        spans = {WIN: [closed, opened, reclosed], ROOM: temperature}
        assert rf._ventilation_recovery(spans, zone, NOW, 18) == (NOW - 10 * MIN, None)
    truncated = {WIN: [span(-800, -10, 1), reclosed], ROOM: [span(-800, -790, 21, unit="°C")]}
    assert rf._ventilation_recovery(truncated, zone, NOW, 18) == (NOW - 10 * MIN, None)


def test_observer_passes_only_last_stable_report_in_ram(tmp_path, journal, monkeypatch):
    _, bindings = journal
    (tmp_path / ".storage").mkdir()

    async def exercise():
        hass = HomeAssistant(str(tmp_path))
        observer = LiveObserver(hass, "stable_profile", observe_only=True)
        await observer.async_prepare_storage()
        observer.bindings = {binding["signal_id"]: binding for binding in bindings.values()}
        event_loop_thread = get_ident()
        calls = []
        next_plan = {}

        def unexpected_service(*args, **kwargs):
            pytest.fail("A SHADOW report must not dispatch Home Assistant services")

        def report(store, now, *, history, weather_archive, include_timeline, **options):
            assert include_timeline is True
            assert observer.lock.locked()
            assert get_ident() != event_loop_thread
            calls.append(options)
            if isinstance(next_plan, Exception):
                raise next_plan
            return {"shadow_stable": next_plan}

        async def run(plan, *, expected=None, **change):
            nonlocal next_plan
            next_plan = plan
            result = await observer.async_room_forecast(**change)
            wanted = {"previous_stable": expected} if expected is not None else {}
            if change.get("profile") is not None:
                wanted["advice_limit"] = 1500
            assert calls.pop() == wanted
            return result

        monkeypatch.setattr(type(hass.services), "async_call", unexpected_service)
        monkeypatch.setattr(rf, "report", report)
        first = {"intervals": [{"groups": ["loop"]}]}
        second = {"intervals": []}
        database = _database_contents(observer.store)
        try:
            response = await run({"intervals": [{"groups": ["loop"]}]})
            response["shadow_stable"]["intervals"][0]["groups"].clear()
            await run(second, expected=first)
            await run(None, expected=second)
            await run(first)
            next_plan = RuntimeError("planning unavailable")
            with pytest.raises(RuntimeError, match="planning unavailable"):
                await observer.async_room_forecast()
            assert calls.pop() == {"previous_stable": first}
            await run(second)
            assert _database_contents(observer.store) == database

            await run(first, change=True, profile=_profile())
            await run(second, change=True, profile=None)
            assert observer.store.room_forecast_profile() is None
        finally:
            await observer.async_stop()

        restarted = LiveObserver(hass, "stable_profile", observe_only=True)
        await restarted.async_prepare_storage()
        try:
            observer = restarted
            await run(None)
        finally:
            await restarted.async_stop()

    asyncio.run(asyncio.wait_for(exercise(), timeout=10))
