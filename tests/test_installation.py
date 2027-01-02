"""Scope, persistence, lifecycle and the operator boundary of the Recorder fit."""

import asyncio
from copy import deepcopy
from datetime import timedelta
import json
from math import sin
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from homeassistant.const import EVENT_CALL_SERVICE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from custom_components.thermotwin import installation, installation_store, panel, room_thermal
from custom_components.thermotwin.installation_profile import fingerprint, proposal
from custom_components.thermotwin.observe_store import instant
from scripts import ha_demo
from test_room_thermal import HOUR, NOW, ZONE, journal
from test_shadow_diagnostics import _create_observe_entry


def _raw():
    return dict(pump="switch.example_pump", outdoor="sensor.outdoor", circuits={
        "loop": dict(valve="switch.example_valve", length_m=50),
    }, zones={ZONE: dict(name="Studio", windows=["binary_sensor.window"], indoor="sensor.studio",
                        paths={"loop": dict(meters=50, own=True)}, area_m2=16, height_m=2.6)})


class _Reader:
    def __init__(self):
        self.starts = []
        self.pending = asyncio.Event()
        self.finish = asyncio.Event()
        self.days = 20
        self.block_on = 0

    def scope(self, profile, bindings, cutoff):
        return self

    def identity(self):
        return {"source": getattr(self, "source", "stable")}

    async def async_inventory(self, profile, bindings, cutoff):
        self.start = cutoff - timedelta(days=self.days)
        return dict(start=self.start.isoformat(), signals={})

    async def async_block(self, profile, bindings, start, end):
        self.starts.append(start)
        if self.block_on == len(self.starts):
            self.pending.set()
            await self.finish.wait()
        rows = []
        while start < end:
            index = (start - self.start) // HOUR
            duty = int(index % 17 < 6)
            frame = room_thermal.frame(
                profile["zones"][ZONE], {"loop": (duty * 1000, False, duty)},
                indoor=19 + sin(index / 15), outdoor=4 + 5 * sin(index / 4),
                neighbor=None, hall=None, opened=0, end_open=0,
            )
            rows.append(dict(start=start.isoformat(), duties={"loop": duty}, zones={ZONE: frame}))
            start += HOUR
        return dict(hours=rows, signals={"sensor.indoor": dict(raw_hours=len(rows))})


def _controller(store, bindings, reader):
    loop = asyncio.get_running_loop()
    hass = SimpleNamespace(
        async_add_executor_job=lambda fn, *args: loop.run_in_executor(None, fn, *args),
        async_create_background_task=lambda coro, name: asyncio.create_task(coro),
    )
    observer = SimpleNamespace(hass=hass, store=store, bindings=bindings, closed=False, stop_at=None,
                               lock=asyncio.Lock(), _shadow_diagnostic_paused=False,
                               _is_bound_entity=lambda binding: True, _schedule_shadow_diagnostics=Mock(),
                               recorder_history=Mock(), comfort=SimpleNamespace(async_load=lambda: asyncio.sleep(0)))
    manager = installation.Installation(observer)
    manager.reader = reader
    manager.cutoff = lambda: NOW
    return manager


def _blocks(store):
    with store._connection() as db:
        return db.execute("SELECT COUNT(*) FROM room_training_blocks").fetchone()[0]


def test_scope_conflicts_abort_and_erase_temporary_hours(journal, monkeypatch):
    store, bindings = journal
    monkeypatch.setattr(installation, "YIELD_SECONDS", 0)

    async def exercise():
        reader = _Reader()
        manager = _controller(store, bindings, reader)
        await manager.async_load()
        expected = deepcopy(manager._active)
        reader.block_on = 2
        await manager.async_request("start", {"confirmed": True, "assignment": manager.assignment()}, 0)
        await reader.pending.wait()
        assert _blocks(store) == 1
        with pytest.raises(ValueError):
            await manager.async_request("start", {"confirmed": True, "assignment": manager.assignment()}, 1)
        bindings[expected["outdoor"]]["config_version"] = 2
        reader.finish.set()
        await manager.task
        assert manager.state["status"] == "stale"
        assert _blocks(store) == 0
        assert store.room_forecast_profile() == expected
        with pytest.raises(ValueError):
            await manager.async_request("apply", {"confirmed": True, "zones": [ZONE]}, manager.state["revision"])

    asyncio.run(asyncio.wait_for(exercise(), 10))


def test_cancel_restart_and_atomic_review_keep_existing_ledger(journal, monkeypatch):
    store, bindings = journal
    monkeypatch.setattr(installation, "YIELD_SECONDS", 0)

    async def exercise():
        reader = _Reader()
        manager = _controller(store, bindings, reader)
        await manager.async_load()
        original = store.room_forecast_profile()
        reader.block_on = 2
        await manager.async_request("start", {"confirmed": True, "assignment": manager.assignment()}, 0)
        await reader.pending.wait()
        stop = asyncio.create_task(manager.async_close())
        await asyncio.sleep(0)
        reader.finish.set()
        await stop
        assert _blocks(store) == 1
        installation_store.validate_archive(store)
        again = _controller(store, bindings, reader)
        await again.async_load()
        again.started(again.hass)
        await again.task
        assert reader.starts[1] == reader.starts[2] and reader.starts.count(reader.start) == 1
        result = await again.async_request("get", {})
        assert result["status"] == "review", result
        assert result["coverage"]["sensor.indoor"]["raw_hours"] == 480
        assert result["fit"]["zones"][ZONE]["status"] == "tested"
        assert _blocks(store) == 0 and store.room_forecast_profile() == original
        with pytest.raises(ValueError):
            await again.async_request("apply", {"confirmed": True, "zones": [ZONE]}, 0)
        with pytest.raises(ValueError):
            await again.async_request("apply", {"confirmed": False, "zones": [ZONE]}, result["revision"])
        applied = await again.async_request("apply", {"confirmed": True, "zones": [ZONE]}, result["revision"])
        assert applied["status"] == "applied" and applied["can_revert"]
        assert again.pilot_evidence()["zones"].keys() == {ZONE}
        with pytest.raises(installation.SourceChanged):
            await again.async_request("start", {"confirmed": True, "assignment": "obsolete"}, applied["revision"])
        again._active["zones"][ZONE]["area_m2"] += 1
        assert again.pilot_evidence()["zones"] == {}
        await again.async_refresh_profile()
        assert store.room_forecast_profile()["zones"][ZONE]["models"].keys() == {"1", "3", "6", "12", "24"}
        assert store.room_forecast_rows("2000-01-01T00:00:00Z") == []
        installation_store.validate_archive(store)
        await again.async_request("revert", {"confirmed": True}, applied["revision"])
        assert store.room_forecast_profile() == original
        assert not (await again.async_request("get", {}))["can_revert"]

    asyncio.run(asyncio.wait_for(exercise(), 20))


def test_pause_resume_empty_and_reject_insufficient_hours(journal, monkeypatch):
    store, bindings = journal
    monkeypatch.setattr(installation, "YIELD_SECONDS", 0)

    async def exercise():
        reader = _Reader()
        manager = _controller(store, bindings, reader)
        await manager.async_load()
        reader.days = 0
        await manager.async_request("start", {"confirmed": True, "assignment": manager.assignment()}, 0)
        await manager.task
        assert manager.state["status"] == "empty"
        reader.days = 4
        reader.block_on = 2
        await manager.async_request("start", {"confirmed": True, "assignment": manager.assignment()}, manager.state["revision"])
        await reader.pending.wait()
        paused = asyncio.create_task(manager.async_request("pause", {}))
        await asyncio.sleep(0)
        reader.finish.set()
        assert (await paused)["status"] == "paused"
        await manager.async_request("resume", {}, manager.state["revision"])
        await manager.task
        status = await manager.async_request("get", {})
        assert status["status"] == "review"
        assert status["fit"]["zones"][ZONE]["status"] == "insufficient"
        with pytest.raises(ValueError):
            await manager.async_request("apply", {"confirmed": True, "zones": [ZONE]}, status["revision"])
        assert (await manager.async_request("discard", {}, status["revision"]))["status"] == "idle"

    asyncio.run(asyncio.wait_for(exercise(), 10))


def test_proposal_never_admits_actions_or_ambiguous_hydraulics():
    config = _raw()
    staged = _raw() | {"pressure_stage": 2}
    staged["circuits"]["loop"]["flow_by_stage_lph"] = {"1": 80, "2": 95}
    assert proposal(staged)["circuits"]["loop"]["flow_lph"] == 95
    assert proposal(staged | {"pressure_stage": 3})["circuits"]["loop"]["flow_lph"] is None
    staged["circuits"]["loop"]["flow_lph"] = 80
    with pytest.raises(ValueError):
        proposal(staged)
    assert proposal(config)["zones"][ZONE]["provisional"]
    for raw in (config | {"service": "switch.turn_on"}, config | {"pump": config["outdoor"]},
                config | {"circuits": {}}, config | {"zones": config["zones"] | {"dup": config["zones"][ZONE]}}):
        with pytest.raises(ValueError):
            proposal(raw)
    assert fingerprint(config) == fingerprint(json.loads(json.dumps(config)))


def test_real_ha_commissioning_requires_admin_and_confirms_registry_identity(tmp_path, monkeypatch):
    monkeypatch.setattr(installation, "YIELD_SECONDS", 0)

    async def exercise():
        hass = HomeAssistant(str(tmp_path))
        config = ha_demo.prepare(tmp_path, serve=False)
        try:
            await ha_demo.setup_core(hass, config, serve=False)
            entry = await _create_observe_entry(hass)
            manager = entry.runtime_data.installation
            manager.reader = _Reader()
            calls = []
            hass.bus.async_listen(EVENT_CALL_SERVICE, lambda event: calls.append(event.data))
            registry = er.async_get(hass)
            for entity in ("sensor.studio", "sensor.outdoor", "binary_sensor.window",
                           "switch.example_valve", "switch.example_pump"):
                domain, name = entity.split(".")
                item = registry.async_get_or_create(domain, "test", name, suggested_object_id=name)
                assert item.entity_id == entity
                if domain == "sensor":
                    hass.states.async_set(entity, "20", {"unit_of_measurement": "°C"})
                else:
                    hass.states.async_set(entity, "off")
            connection = Mock()
            request = dict(id=1, type="thermotwin/installation", action="suggest")
            connection.user.is_admin = False
            await panel.handle_message(hass, connection, request)
            assert connection.send_error.call_args.args[1] == "unauthorized"
            connection.user.is_admin = True
            await panel.handle_message(hass, connection, request)
            result = connection.send_result.call_args.args[1]
            identities = {c["entity_id"]: c["identity"] for c in result["candidates"]}
            assert len(identities) == 5
            payload = dict(proposal=_raw(), identities=identities, confirmed=True)
            with pytest.raises(ValueError):
                await manager.async_request("start", payload | {"identities": identities | {"sensor.studio": "old"}}, 0)
            assert not entry.runtime_data.bindings
            await manager.async_request("start", payload, 0)
            await manager.task
            status = await manager.async_request("get", {})
            assert status["status"] == "review" and not status["configured"], status
            assert not entry.runtime_data.bindings
            await manager.async_request("apply", {"zones": [ZONE], "confirmed": True}, status["revision"])
            assert len(entry.runtime_data.bindings) == 5
            rev = (await manager.async_request("get", {}))["revision"]
            update = {"previous": 1500, "ppm": 1350}
            changed = await manager.async_request("air_limit", update, rev)
            assert changed["air_learning"]["limit_ppm"] == 1350
            with pytest.raises(ValueError):
                await manager.async_request("air_limit", update, rev)
            assert await hass.config_entries.async_reload(entry.entry_id)
            assert entry.runtime_data.air_limit() == 1350
            view = await entry.runtime_data.installation.async_request("get", {})
            assert view["configured"] and view["status"] == "applied"
            assert not calls
        finally:
            await hass.async_stop(force=True)

    asyncio.run(asyncio.wait_for(exercise(), 30))


def test_restore_rejects_missing_progress_and_changed_recorder_scope(journal, monkeypatch):
    store, bindings = journal
    monkeypatch.setattr(installation, "YIELD_SECONDS", 0)

    async def exercise():
        reader = _Reader()
        manager = _controller(store, bindings, reader)
        await manager.async_load()
        reader.block_on = 2
        await manager.async_request("start", {"confirmed": True, "assignment": manager.assignment()}, 0)
        await reader.pending.wait()
        pending = asyncio.create_task(manager.async_request("pause", {}))
        await asyncio.sleep(0)
        reader.finish.set()
        stopped = await pending
        assert stopped["status"] == "paused"
        with store._connection(write=True) as db:
            db.execute("DELETE FROM room_training_blocks")
        with pytest.raises(ValueError, match="Incomplete training checkpoint"):
            installation_store.validate_archive(store)
        reader.source = "different_filter"
        await manager.async_request("resume", {}, stopped["revision"])
        await manager.task
        assert manager.state["status"] == "stale"

    asyncio.run(asyncio.wait_for(exercise(), 10))


def test_unproven_model_and_missing_rollback_target_are_rejected(journal, monkeypatch):
    store, bindings = journal
    monkeypatch.setattr(installation, "YIELD_SECONDS", 0)

    async def exercise():
        manager = _controller(store, bindings, _Reader())
        await manager.async_load()
        await manager.async_request("start", {"confirmed": True, "assignment": manager.assignment()}, 0)
        await manager.task
        state = manager.state
        assert state["status"] == "review"
        installation_store.validate_archive(store)
        changes = [
            (("model",), 1), (("status",), "unknown"), (("run",), None),
            (("run", "automatic"), 1), (("run", "scope"), None), (("run", "profile", "signal_ids"), {}),
            (("run", "cutoff"), (NOW + timedelta(seconds=1)).isoformat()),
            (("run", "cursor"), (NOW + HOUR).isoformat()), (("run", "identities"), {}),
            (("run", "fit", "zones"), {}), (("run", "profile", "schema_version"), 1),
            (("run", "profile", "invalid"), 1),
        ]
        for path, replacement in changes:
            damaged = deepcopy(state)
            cursor = damaged
            for key in path[:-1]:
                cursor = cursor[key]
            if path[-1] == "signal_ids":
                replacement = {"sensor.not_mapped": "other"}
            cursor[path[-1]] = replacement
            with pytest.raises(ValueError):
                installation_store._validate(damaged)
        for case in ("missing_test", "placeholder", "null_rollback", "bad_metric", "no_horizon",
                     "no_split", "missing_training", "invalid_state", "unverified_gain"):
            forged = deepcopy(state)
            zone = forged["run"]["fit"]["zones"][ZONE]
            if case == "missing_test":
                zone["metrics"]["24"]["test_days"] = 0
            elif case == "bad_metric":
                zone["metrics"]["6"]["mae_k"] = -1
            elif case == "no_horizon":
                del zone["models"]["12"]
            elif case == "no_split":
                zone["split"]["selection_start"] = zone["split"]["test_start"]
            elif case == "missing_training":
                zone["metrics"]["3"]["train"] = 0
            elif case == "invalid_state":
                zone["status"] = "untested"
            elif case == "unverified_gain":
                zone.update(shadow={"unknown": True})
            elif case == "placeholder":
                zone["models"]["1"] = {"intercept": 0}
            else:
                forged["previous"] = dict(profile=None, applied=fingerprint(manager._active),
                                          at=NOW.isoformat(), zones=[ZONE])
            with store._connection(write=True) as db:
                db.execute("UPDATE room_installation SET data=?", (json.dumps(forged),))
            with pytest.raises(ValueError):
                installation_store.validate_archive(store)
        manager.reader.source = "different_filter"
        with pytest.raises(installation.SourceChanged):
            await manager.async_request("apply", {"confirmed": True, "zones": [ZONE]}, state["revision"])

    asyncio.run(asyncio.wait_for(exercise(), 15))


def test_opted_in_comparison_waits_for_new_days_and_stops_on_scope_change(journal, monkeypatch):
    store, bindings = journal
    monkeypatch.setattr(installation, "YIELD_SECONDS", 0)

    async def exercise():
        reader = _Reader()
        manager = _controller(store, bindings, reader)
        manager.now = lambda: NOW
        await manager.async_load()
        await manager.async_request("start", {"confirmed": True, "assignment": manager.assignment()}, 0)
        await manager.task
        result = await manager.async_request("apply", {"confirmed": True, "zones": [ZONE], "learn": True},
                                             manager.state["revision"])
        assert result["learning"]["evidence"].keys() == {ZONE}
        with pytest.raises(ValueError):
            await manager.async_request("start", {"confirmed": True, "assignment": manager.assignment()}, result["revision"])
        manager = _controller(store, bindings, reader)
        await manager.async_load()
        await manager.async_check_due()
        assert not manager.task
        now = instant(result["learning"]["next"]).replace(minute=0) + HOUR
        manager.now = manager.cutoff = lambda: now
        reader.days = 30
        await asyncio.gather(manager.async_check_due(), manager.async_check_due())
        await manager.task
        view = await manager.async_request("get", {})
        assert view["status"] == "checked", view.get("reason")
        assert len(view["learning"]["history"]) == 1
        assert view["learning"]["history"][0]["decisions"][ZONE] in {
            "selected", "insufficient", "small_improvement", "regression", "persistence"}
        assert instant(view["fit"]["zones"][ZONE]["split"]["test_start"]) > NOW
        assert _blocks(store) == 0
        installation_store.validate_archive(store)
        previous = store.room_forecast_profile()
        now += 10 * 24 * HOUR
        reader.source = "replaced"
        await manager.async_check_due()
        await manager.task
        assert manager.state["status"] == "stale"
        assert store.room_forecast_profile() == previous
        stopped = await manager.async_request("stop_learning", {"confirmed": True}, manager.state["revision"])
        assert stopped["status"] == "idle" and "learning" not in stopped
        assert store.room_forecast_profile() == previous

    asyncio.run(asyncio.wait_for(exercise(), 25))


def test_paired_automatic_update_and_reversion_change_only_temperature_models():
    from custom_components.thermotwin import installation_fit, installation_learning as learning
    from custom_components.thermotwin.installation_profile import source_key
    from test_installation_policy import _case, _FIRST

    profile, hours = _case(40)
    scope = fingerprint("recorder")
    config = learning.initial(profile, [], scope, ["lab"], _FIRST)
    report = installation_fit.fit(profile, hours, test_after=_FIRST)
    now = _FIRST + 40 * 24 * HOUR
    run = dict(base=fingerprint(profile), scope=scope, fit=report, cutoff=now.isoformat())
    changed, second, keys = learning.decide(profile, config, run, [], now)
    assert changed != profile and keys == ["lab"]
    assert changed["zones"]["lab"]["shadow"] == profile["zones"]["lab"]["shadow"]
    assert second["sources"] == source_key(changed, [])
    with pytest.raises(ValueError):
        learning.decide(profile, config, run | {"scope": "different"}, [], now)
    # A previous model must win a separate, paired replay before a rollback.
    from test_installation_policy import _rollback_case
    active, previous, new_hours = _rollback_case()
    since = instant(previous["at"])
    follow = learning.initial(active, [], scope, ["lab"], since)
    follow["alternatives"]["lab"] = {"models": previous["profile"]["zones"]["lab"]["models"], "at": previous["at"]}
    check = learning.previous_check(active, follow, "lab", new_hours, None)
    assert check["revert"]
    end = instant(new_hours[-1]["start"]) + HOUR
    comparison = installation_fit.fit(active, new_hours, test_after=since)
    comparison["zones"]["lab"]["rollback"] = check
    reverted, config, keys = learning.decide(active, follow, dict(
        base=fingerprint(active), scope=scope, cutoff=end.isoformat(), fit=comparison), [], end)
    assert reverted == previous["profile"] and keys == ["lab"]
    assert not config["alternatives"] and config["history"][-1]["decisions"]["lab"] == "reverted"


def test_automatic_promotion_survives_reload_and_preserves_original_gain_evidence(journal, monkeypatch):
    """First learn one operating regime, then observe a separate smooth trend."""
    store, bindings = journal
    monkeypatch.setattr(installation, "YIELD_SECONDS", 0)

    class Trend(_Reader):
        async def async_block(self, profile, bindings, start, end):
            data = await super().async_block(profile, bindings, start, end)
            for row in data["hours"]:
                index = (instant(row["start"]) - self.start) // HOUR
                # Deliberately different regime after a long retention gap.
                row["zones"][ZONE]["indoor"] = 16 + .01 * index
            return data

    async def exercise():
        manager = _controller(store, bindings, _Reader())
        manager.now = lambda: NOW
        await manager.async_load()
        await manager.async_request("start", {"confirmed": True, "assignment": manager.assignment()}, 0)
        await manager.task
        await manager.async_request("apply", {"confirmed": True, "zones": [ZONE], "learn": True},
                                    manager.state["revision"])
        old = deepcopy(manager._active)
        proof = manager.pilot_evidence()
        assert proof["zones"][ZONE]["models"] == old["zones"][ZONE]["models"]
        again = _controller(store, bindings, Trend())
        again.reader.days = 45
        again.now = again.cutoff = lambda: NOW + 60 * 24 * HOUR
        await again.async_load()
        await again.async_check_due()
        await again.task
        assert again.state["status"] == "checked", again.state["run"]["reason"]
        policy = again.state["learning"]
        assert policy["history"][-1]["decisions"] == {ZONE: "selected"}
        assert policy["alternatives"][ZONE]["models"] == old["zones"][ZONE]["models"]
        installation_store.validate_archive(store)
        await again.async_load()
        for name, value in (("next", NOW.isoformat()), ("alternatives", {"unknown": {}}),
                            ("history", [None] * 33), ("sources", ""), ("evidence", {}), ("unknown", False)):
            damaged = deepcopy(again.state)
            damaged["learning"][name] = value
            with pytest.raises(ValueError):
                installation_store._validate(damaged)
        assert again._active != old and again.pilot_evidence()["gains"] == proof["gains"]
        assert again.pilot_evidence()["zones"][ZONE]["models"] == again._active["zones"][ZONE]["models"]
        assert again.state["previous"]["profile"] == old
        await again.async_request("revert", {"confirmed": True}, again.state["revision"])
        assert again._active == old and again.state["learning"] is None

    asyncio.run(asyncio.wait_for(exercise(), 25))


def test_statistics_diagnostic_survives_checkpoint_without_authority(journal, monkeypatch):
    store, bindings = journal
    monkeypatch.setattr(installation, "YIELD_SECONDS", 0)
    active = store.room_forecast_profile()
    active["history_rules"] = dict(hold_seconds={active["outdoor"]: 5400})
    store.put_room_forecast_profile(active)

    class Separate(_Reader):
        async def async_block(self, *args):
            block = await super().async_block(*args)
            for row in block["hours"]:
                row["comparison"] = dict(zones=row["zones"], duties=row["duties"])
                row["zones"] = {ZONE: None}
            return block

    async def exercise():
        reader = Separate()
        reader.block_on = 2
        manager = _controller(store, bindings, reader)
        await manager.async_load()
        await manager.async_request("start", {"confirmed": True, "assignment": manager.assignment()}, 0)
        await reader.pending.wait()
        installation_store.validate_archive(store)
        reader.finish.set()
        await manager.task
        result = await manager.async_request("get", {})
        assert result["status"] == "review"
        main = result["fit"]["zones"][ZONE]
        assert main["status"] == "insufficient" and not main["models"]
        diagnostic = main["statistics_fit"]
        assert diagnostic["status"] == "tested" and diagnostic["metrics"]
        assert "models" not in diagnostic and "shadow" not in diagnostic
        assert manager.pilot_evidence()["zones"] == {} and _blocks(store) == 0
        assert store.room_forecast_profile() == active
        with pytest.raises(ValueError):
            await manager.async_request("apply", {"confirmed": True, "zones": [ZONE]}, result["revision"])

    asyncio.run(asyncio.wait_for(exercise(), 10))
