"""Synthetic installation survey, including a real isolated HA Recorder."""
import asyncio
from datetime import UTC, datetime, timedelta
import json
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from homeassistant import loader
from homeassistant.bootstrap import async_load_base_functionality
from homeassistant.components.recorder import statistics
from homeassistant.components.recorder.db_schema import (
    RecorderRuns, StateAttributes, States, StatesMeta, Statistics, StatisticsMeta,
)
from homeassistant.components.recorder.models import StatisticMeanType
from homeassistant.components.recorder.tasks import SynchronizeTask
from homeassistant.config_entries import ConfigEntries
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import DATA_INSTANCE, async_initialize_recorder
from homeassistant.setup import async_setup_component
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session

from custom_components.thermotwin import room_forecast
from custom_components.thermotwin.installation_history import InstallationHistory, SurveyChanged
from custom_components.thermotwin.observe_store import signal_id_for_entity

START = datetime(2026, 12, 27, 21, tzinfo=UTC)
HOUR = timedelta(hours=1)
MIN = timedelta(minutes=1)
YEAR = 365 * 24 * HOUR
ROOM, OUTDOOR = "sensor.study", "sensor.outdoor"
PUMP, VALVE, WINDOW = "switch.pump", "number.study_valve", "binary_sensor.window"
SUPPLY, RETURN = "sensor.supply", "sensor.return"
POWER, CO2 = "sensor.power", "sensor.co2"
PROFILE = room_forecast.validate_profile({
    "schema_version": 2, "pump": PUMP, "outdoor": OUTDOOR, "supply": SUPPLY,
    "power": {"oven": [POWER]}, "contacts": [WINDOW],
    "circuits": {"study": {"valve": VALVE, "length_m": 10, "return_sensor": RETURN}},
    "zones": {"study": {"name": "Study", "indoor": ROOM, "windows": [WINDOW], "co2": CO2,
                        "paths": {"study": {"meters": 10, "own": True}}, "area_m2": 10,
                        "height_m": 2.5, "models": {"1": {"intercept": 0}, "3": {"intercept": 0}}}},
})
ROLES = room_forecast.required_entities(PROFILE)


def binding(entity, registry_id):
    return dict(
        entity_id=entity, kind=ROLES[entity], signal_id=signal_id_for_entity("ha-local", entity, registry_id),
        live=True, enabled=True, registry_id=registry_id, origin="observed", source="ha-local",
        value_type="binary" if entity in {PUMP, WINDOW} else "continuous", max_age_seconds=7200,
    )


def meta(entity, **overrides):
    return dict(statistic_id=entity, source="recorder", mean_type=StatisticMeanType.ARITHMETIC,
                unit_class="temperature", unit_of_measurement="°F", name=None, has_sum=False) | overrides


class Survey:
    def __init__(self):
        self.engine = create_engine("sqlite://")
        for table in (RecorderRuns, StateAttributes, StatesMeta, States, StatisticsMeta, Statistics):
            table.__table__.create(self.engine)
        self.registry = {entity: SimpleNamespace(id="registry-" + entity, created_at=START - 3 * YEAR,
                                                 config_entry_id="sensor", disabled=False)
                         for entity in ROLES}
        self.bindings = {key: binding(key, entry.id) for key, entry in self.registry.items()}
        self.ids = {key: i for i, key in enumerate(self.bindings, start=1)}
        self.profile = PROFILE | {"signal_ids": {k: b["signal_id"] for k, b in self.bindings.items()}}
        ready = SimpleNamespace(done=lambda: True, cancelled=lambda: False, result=lambda: True, exception=lambda: None)

        async def submit(call, *args):
            return call(*args)

        self.recorder = SimpleNamespace(enabled=True, async_db_ready=ready, entity_filter=None,
                                        get_session=lambda: Session(self.engine), async_add_executor_job=submit)
        self.hass = SimpleNamespace(data={DATA_INSTANCE: self.recorder}, states={})
        self.history = InstallationHistory(SimpleNamespace(hass=self.hass, entry_id="test"))
        with self.engine.begin() as conn:
            conn.execute(StatesMeta.__table__.insert(), [dict(metadata_id=i, entity_id=e) for e, i in self.ids.items()])
            conn.execute(RecorderRuns.__table__.insert(), dict(start=START - YEAR, closed_incorrect=False))

    def raw(self, entity, at, value, unit=None, **extra):
        with self.engine.begin() as conn:
            attrs = json.dumps(dict(unit_of_measurement=unit, private="excluded attribute", **extra))
            if extra.get("malformed"):
                attrs = "{"
            row = conn.execute(StateAttributes.__table__.insert(), dict(hash=12, shared_attrs=attrs))
            conn.execute(States.__table__.insert(), dict(
                metadata_id=self.ids[entity], last_updated_ts=at.timestamp(), state=value,
                attributes_id=row.inserted_primary_key[0],
            ))

    def stats(self, entity, rows, **overrides):
        with self.engine.begin() as conn:
            conn.execute(StatisticsMeta.__table__.insert(), meta(entity, **overrides) | {"id": self.ids[entity]})
            conn.execute(Statistics.__table__.insert(), [
                dict(metadata_id=self.ids[entity], start_ts=at.timestamp(), mean=value) for at, value in rows
            ])

    def steps(self, at=START - HOUR):
        self.raw(PUMP, at, "on")
        self.raw(VALVE, at, "100", "%")
        self.raw(WINDOW, at, "off")

    def inventory(self, end=START + HOUR):
        return asyncio.run(self.history.async_inventory(self.profile, list(self.bindings.values()), end))

    def block(self, start=START, end=START + HOUR):
        result = asyncio.run(self.history.async_block(self.profile, list(self.bindings.values()), start, end))
        assert "excluded attribute" not in json.dumps(result, allow_nan=False)
        return result


@pytest.fixture
def survey():
    rig = Survey()
    try:
        with patch.object(er, "async_get", return_value=SimpleNamespace(async_get=rig.registry.get)):
            yield rig
    finally:
        rig.engine.dispose()


def test_inventory_reads_only_eligible_identity_ranges_and_preserves_old_means(survey):
    rig = survey
    old = START - 2 * YEAR
    rig.registry[ROOM].created_at = old - 30 * MIN
    rig.raw(ROOM, old - HOUR, "95", "°C")
    rig.raw(ROOM, START + HOUR, "90", "°C")
    rig.raw(OUTDOOR, START + 15 * MIN, "5", "°C")
    rig.stats(ROOM, [(old - HOUR, 99), (old, 68), (START, 77), (START + HOUR, 80)])
    rig.stats(POWER, [(old, 0.3)], unit_class="power", unit_of_measurement="kW")
    rig.stats(CO2, [(old, 550)], unit_class=None, unit_of_measurement="ppm")
    rig.stats(PUMP, [(old, 1)])
    rig.stats(SUPPLY, [(old, 60)], source="foreign")

    @event.listens_for(rig.engine, "before_cursor_execute")
    def read_only(_connection, _cursor, statement, _params, _context, _many):
        assert statement.lstrip().startswith("SELECT")

    inventory = rig.inventory()
    assert inventory["start"] == old.isoformat()
    info = inventory["signals"]
    assert info[ROOM]["raw_start"] is None and info[ROOM]["statistics_start"] == old.isoformat()
    assert info[ROOM]["statistics_end"] == (START + HOUR).isoformat()
    assert info[OUTDOOR]["raw_start"] == info[OUTDOOR]["raw_end"] == (START + 15 * MIN).isoformat()
    assert info[PUMP]["status"] == info[SUPPLY]["status"] == "empty"
    data = rig.block(old, old + 7 * 24 * HOUR)
    assert len(data["hours"]) == 168
    first = data["hours"][0]
    assert first["values"] == {ROOM: pytest.approx(20), CO2: 550, POWER: 300}
    assert first["sources"] == dict.fromkeys((ROOM, CO2, POWER), "statistics")
    assert data["signals"][ROOM] == dict(raw_hours=0, statistics_hours=1, missing_hours=167)
    assert first["zones"] == first["duties"] == {"study": None}
    assert all(not row["values"] for row in data["hours"][1:])


def test_integrates_joint_duty_temperature_units_contacts_and_gaps(survey):
    rig = survey
    rig.steps()
    rig.raw(VALVE, START, "50", "%")
    rig.raw(VALVE, START + 30 * MIN, "100", "%")
    rig.raw(PUMP, START + 45 * MIN, "off")
    rig.raw(WINDOW, START + 48 * MIN, "on")
    rig.raw(ROOM, START, "68", "°F")
    rig.raw(ROOM, START + 30 * MIN, "295.15", "K")
    rig.raw(OUTDOOR, START, "4", "°C")
    rig.raw(POWER, START, ".5", "kW")
    rig.raw(CO2, START, "810", "ppm")
    rig.stats(ROOM, [(START, 99)])
    rig.raw(VALVE, START + HOUR + MIN, "unavailable")
    rig.raw(VALVE, START + HOUR + MIN + timedelta(seconds=1), "50", "%")
    rig.raw(ROOM, START + 2 * HOUR, "100", "°C")
    data = rig.block(end=START + 2 * HOUR)
    first, second = data["hours"]
    assert first["start"] == START.isoformat()
    assert first["values"][VALVE] == first["values"][PUMP] == 0.75
    assert first["duties"]["study"] == 0.5
    zone = first["zones"]["study"]
    assert zone["indoor"] == pytest.approx(21) and zone["outdoor"] == 4
    assert zone["ppm"] == 810 and zone["power"] == {"oven": 500}
    assert zone["opened"] == pytest.approx(0.2) and zone["end_open"] == 1
    assert zone["stable"] == 0 and zone["duty"] == 0.5
    assert second["zones"] == second["duties"] == {"study": None}
    assert second["values"][ROOM] == pytest.approx(22)
    assert data["signals"][ROOM] == dict(raw_hours=2, statistics_hours=0, missing_hours=0)


def test_chunking_preserves_predecessors_and_flow_settling(survey):
    rig = survey
    rig.steps(START - 5 * MIN)
    with rig.engine.begin() as conn:
        # A real Recorder timestamp may round up to the nearest microsecond.
        previous = (START - 5 * MIN).timestamp() - 0.00000025
        assert datetime.fromtimestamp(previous, UTC).timestamp() > previous
        conn.execute(States.__table__.update().values(last_updated_ts=previous))
    rig.raw(SUPPLY, START, "40", "°C")
    rig.raw(RETURN, START, "30", "°C")
    rig.raw(ROOM, START - 4 * HOUR, "21", "°C")
    rig.raw(ROOM, START + 2 * HOUR, "27", "°C")
    rig.raw(WINDOW, START + HOUR, "unavailable")
    full = rig.block(end=START + 2 * HOUR)["hours"]
    assert full == rig.block()["hours"] + rig.block(START + HOUR, START + 2 * HOUR)["hours"]
    early, late = (hour["zones"]["study"] for hour in full)
    assert early["stable"] == 0 and late["stable"] == pytest.approx(2.326)
    assert early["indoor"] is late["indoor"] is None
    assert early["end_open"] == 0 and late["opened"] is late["end_open"] is None


def test_rejects_stale_conflicting_restored_and_missing_values_even_with_means(survey):
    rig = survey
    rig.steps()
    rig.bindings[ROOM]["max_age_seconds"] = 600
    rig.raw(ROOM, START, "22", "°C")
    rig.raw(OUTDOOR, START - MIN, "0", "°C")
    rig.raw(OUTDOOR, START - MIN, "4", "°C")
    rig.raw(RETURN, START, "25", "°C", restored=True)
    rig.raw(SUPPLY, START, "30", "°C", malformed=True)
    rig.raw(CO2, START, "600", "%")
    rig.raw(POWER, START, "4000", "kW")
    rig.raw(WINDOW, START + MIN, None)
    for entity in (ROOM, OUTDOOR, SUPPLY, RETURN):
        rig.stats(entity, [(START, 68)])
    row, = rig.block()["hours"]
    assert set(row["values"]) == {PUMP, VALVE}
    assert row["zones"]["study"]["opened"] is None
    assert row["zones"]["study"]["indoor"] is None


def test_recorder_restart_breaks_event_holds_without_a_new_observation(survey):
    rig = survey
    rig.steps()
    with rig.engine.begin() as conn:
        conn.execute(RecorderRuns.__table__.update().values(end=START + 30 * MIN))
        conn.execute(RecorderRuns.__table__.insert(), dict(start=START + 31 * MIN))
    rig.steps(START + HOUR)
    a, b = rig.block(end=START + 2 * HOUR)["hours"]
    assert a["zones"]["study"] is a["duties"]["study"] is None
    assert b["duties"]["study"] == 1


def test_scope_filters_replacements_revisions_and_recorder_changes(survey):
    rig = survey
    rig.raw(ROOM, START, "22", "°C")
    rig.registry[ROOM].id = "replacement"
    rig.registry[PUMP].disabled = True
    rig.registry[WINDOW].config_entry_id = "test"
    rig.recorder.entity_filter = lambda key: key != RETURN
    rig.bindings[SUPPLY]["kind"] = "room_temperature"
    rig.bindings[OUTDOOR].update(config_version=2)
    rig.bindings[VALVE]["live"] = False
    rig.profile["signal_ids"][POWER] = "new"
    rig.bindings[CO2]["signal_id"] = rig.profile["signal_ids"][CO2] = "invalid"
    inventory = rig.inventory()
    assert inventory["start"] is None
    assert all(info["status"] == "ineligible" for info in inventory["signals"].values())
    assert all(info["missing_hours"] == 1 for info in rig.block()["signals"].values())
    rig.registry[ROOM].id = rig.bindings[ROOM]["registry_id"]
    before = rig.history.scope(rig.profile, list(rig.bindings.values()), START)
    rig.hass.data[DATA_INSTANCE] = rig.recorder = SimpleNamespace(**vars(rig.recorder))
    after = rig.history.scope(rig.profile, list(reversed(rig.bindings.values())), START)
    assert before != after
    assert json.loads(json.dumps(before.identity(), allow_nan=False)) == after.identity()
    assert after.identity()["targets"][0]["identity_start"] == rig.registry[ROOM].created_at.isoformat()
    assert "recorder_id" not in after.identity()

    async def replace(call, *args):
        result = call(*args)
        rig.registry[ROOM].id = "new"
        return result

    rig.recorder.async_add_executor_job = replace
    with pytest.raises(SurveyChanged, match="scope changed"):
        rig.inventory()
    rig.recorder.enabled = False
    with pytest.raises(RuntimeError, match="unavailable"):
        rig.inventory()


def test_rename_and_effective_time_bound_raw_and_statistics(survey):
    rig = survey
    new = "sensor.renamed"
    rig.registry[new] = rig.registry.pop(ROOM)
    rig.bindings[ROOM].update(entity_id=new, config_version=2, effective_from=START - HOUR,
                              aliases=[dict(entity_id=ROOM, until=START - MIN)])
    rig.bindings[OUTDOOR].update(config_version=2, effective_from=START + MIN)
    with rig.engine.begin() as conn:
        conn.execute(StatesMeta.__table__.update().where(StatesMeta.entity_id == ROOM).values(entity_id=new))
    rig.raw(ROOM, START - 2 * MIN, "4", "°C")
    rig.raw(ROOM, START, "21", "°C")
    rig.stats(OUTDOOR, [(START, 68)])
    info = rig.inventory()
    assert info["start"] == START.isoformat()
    assert info["signals"][ROOM]["entity_id"] == new
    assert info["signals"][ROOM]["identity_start"] == (START - MIN).isoformat()
    assert rig.block()["hours"][0]["values"] == {ROOM: 21}
    rig.bindings[ROOM]["aliases"] = []
    assert rig.inventory()["signals"][ROOM]["status"] == "ineligible"


def test_invalid_ranges_and_unsupported_measurements(survey):
    rig = survey
    with pytest.raises(ValueError, match="hour boundary"):
        rig.inventory(START + MIN)
    for end in (START, START + 169 * HOUR):
        with pytest.raises(ValueError, match="non-empty"):
            rig.block(end=end)
    with pytest.raises(ValueError, match="V2"):
        rig.history.scope({"schema_version": 1}, [], START)
    rig.bindings[CO2]["max_age_seconds"] = None
    rig.bindings[ROOM]["max_age_seconds"] = None
    rig.bindings[ROOM]["expected_interval_seconds"] = 1300
    rig.bindings[RETURN]["value_type"] = "binary"
    rig.raw(ROOM, START, "22", "°C")
    rig.raw(VALVE, START, "101", "%")
    rig.raw(POWER, START, "12", "kWh")
    rig.raw(CO2, START, "900", "ppm")
    rig.raw(OUTDOOR, START, "18", "bogus")
    rig.stats(SUPPLY, [(START + MIN, 3), (START + HOUR, None)])
    assert rig.inventory(START + 2 * HOUR)["signals"][SUPPLY]["status"] == "empty"
    assert rig.block()["hours"][0]["values"] == {ROOM: 22}


def test_statistics_require_the_correct_semantics_and_full_hour(survey):
    rig = survey
    rig.stats(ROOM, [(START, 294.15)], unit_of_measurement="K")
    rig.stats(OUTDOOR, [(START, 56.0)], mean_type=StatisticMeanType.CIRCULAR)
    rig.stats(RETURN, [(START, 55.0)], unit_class="energy")
    rig.stats(SUPPLY, [(START, 23.0)], unit_of_measurement="%")
    rig.stats(POWER, [(START, 450)], unit_class="power", unit_of_measurement="W")
    rig.stats(CO2, [(START, 10)], unit_class=None, unit_of_measurement="ppm")
    row, = rig.block()["hours"]
    assert row["values"] == {ROOM: pytest.approx(21), POWER: 450}
    assert row["sources"] == {ROOM: "statistics", POWER: "statistics"}


def test_queries_real_recorder_in_isolated_home_assistant(tmp_path):
    async def exercise():
        hass = HomeAssistant(str(tmp_path))
        hass.config.skip_pip = True
        hass.config_entries = ConfigEntries(hass, {})
        loader.async_setup(hass)
        try:
            await loader.async_get_custom_components(hass)
            assert await async_load_base_functionality(hass)
            assert await async_setup_component(hass, "homeassistant", {})
            async_initialize_recorder(hass)
            assert await asyncio.wait_for(async_setup_component(hass, "recorder", {"recorder": {}}), timeout=10)
            await hass.async_start()
            registry = er.async_get(hass)
            bindings = []
            for key in ROLES:
                domain, name = key.split(".")
                entry = registry.async_get_or_create(domain, "test", name, suggested_object_id=name)
                assert entry.entity_id == key
                bindings.append(binding(key, entry.id))
            profile = room_forecast.bind_profile(PROFILE, bindings)
            hass.states.async_set(ROOM, "68", {"unit_of_measurement": "°F"})
            hass.states.async_set(VALVE, "75", {"unit_of_measurement": "%"})
            hass.states.async_set(PUMP, "on")
            hass.states.async_set(WINDOW, "off")
            recorder = hass.data[DATA_INSTANCE]
            await asyncio.wait_for(recorder.async_block_till_done(), timeout=10)
            start = datetime.now(UTC).replace(minute=0, second=0, microsecond=0) + HOUR
            statistics.async_import_statistics(hass, meta(OUTDOOR), [
                {"start": start, "mean": 41.0}, {"start": start + HOUR, "mean": 86.0},
            ])
            imported = asyncio.get_running_loop().create_future()
            recorder.queue_task(SynchronizeTask(imported))
            await asyncio.wait_for(imported, timeout=10)
            adapter = InstallationHistory(SimpleNamespace(hass=hass, entry_id="test"))
            result = await adapter.async_inventory(profile, bindings, start + HOUR)
            assert result["signals"][ROOM]["raw_start"] == hass.states.get(ROOM).last_updated.isoformat()
            assert result["signals"][OUTDOOR]["statistics_end"] == (start + HOUR).isoformat()
            data = await adapter.async_block(profile, bindings, start, start + HOUR)
            row, = data["hours"]
            assert row["sources"][ROOM] == "raw" and row["sources"][OUTDOOR] == "statistics"
            assert row["zones"]["study"]["indoor"] == pytest.approx(20)
            assert row["zones"]["study"]["outdoor"] == pytest.approx(5)
            assert row["duties"]["study"] == 0.75
        finally:
            if hass.is_running:
                await hass.async_stop()

    asyncio.run(exercise())


def _metadata(rig, entity):
    rig.ids[entity] = max(rig.ids.values()) + 1
    with rig.engine.begin() as conn:
        conn.execute(StatesMeta.__table__.insert(), dict(metadata_id=rig.ids[entity], entity_id=entity))


def test_mounting_replaces_pairing_as_window_boundary(survey):
    from copy import deepcopy
    from custom_components.thermotwin import room_habits, room_habits_live

    rig = survey
    target = "binary_sensor.second"
    _metadata(rig, target)
    entry = rig.registry[target] = SimpleNamespace(id="new", created_at=START - YEAR,
                                                 config_entry_id="sensor", disabled=False)
    rig.bindings[target] = rig.bindings[WINDOW] | dict(entity_id=target, registry_id=entry.id,
        signal_id=signal_id_for_entity("ha-local", target, entry.id))
    profile = deepcopy(PROFILE)
    profile["contacts"].append(target)
    profile["zones"]["study"]["windows"].append(target)
    until = START + HOUR + MIN
    profile["history_rules"] = dict(windows={target: dict(source=WINDOW, until=until.isoformat())})
    rig.profile = room_forecast.validate_profile(profile) | {
        "signal_ids": {k: b["signal_id"] for k, b in rig.bindings.items()}}
    rig.steps()
    rig.raw(target, START - MIN, "on")
    rig.raw(WINDOW, START + 45 * MIN, "on")
    rig.raw(target, START + 2 * HOUR, "off")
    rig.raw(target, START + 3 * HOUR, "unavailable")
    rig.raw(ROOM, START, "20", "°C")
    rig.raw(OUTDOOR, START, "5", "°C")
    end = START + 4 * HOUR
    result = rig.block(end=end)
    first, transition, actual, missing = result["hours"]
    assert first["values"][target] == first["zones"]["study"]["opened"] == .25
    assert first["sources"][target] == "proxy"
    assert target not in transition["values"] and target not in missing["values"]
    assert actual["values"][target] == 0 and actual["values"][WINDOW] == 1
    assert result["signals"][target]["proxy_hours"] == 1
    scope = rig.history.scope(rig.profile, list(rig.bindings.values()), end, airing=True)
    spans = room_habits_live._block(rig.recorder, scope, START, end)
    zone = rig.profile["zones"]["study"]
    assert room_habits._contacts(spans, zone, START, START + HOUR) == [
        (START, START + 45 * MIN, False), (START + 45 * MIN, START + HOUR, True)]
    assert room_habits._panes(spans, zone, START + 50 * MIN) is None
    from custom_components.thermotwin.history_rules import discard_unmounted
    from dataclasses import replace
    fresh = spans[target][-1]
    stale = replace(fresh, measurement_at=START)
    recent = {target: [spans[target][0], stale, fresh]}
    discard_unmounted(rig.profile, recent)
    assert recent == {target: [fresh]}
    assert not room_habits._contacts(spans, zone, START + HOUR, START + 2 * HOUR)
    rig.raw(WINDOW, START + MIN, "unavailable")
    assert target not in rig.block()["hours"][0]["values"]
    partial = room_habits_live._block(rig.recorder, scope, START, end)
    assert room_habits._contacts(partial, zone, START, START + HOUR) == [
        (START, START + MIN, False), (START + 45 * MIN, START + HOUR, True)]


def test_retired_outdoor_is_bounded_and_never_a_live_binding(survey):
    rig = survey
    old = "sensor.retired"
    _metadata(rig, old)
    rule = dict(entity_id=old, start=START.isoformat(), until=(START + 2 * HOUR).isoformat(),
                max_age_seconds=7200)
    rig.profile = room_forecast.validate_profile(PROFILE | {"history_rules": dict(outdoor=rule)}) | {
        "signal_ids": rig.profile["signal_ids"]}
    assert old not in room_forecast.required_entities(rig.profile)
    rig.steps()
    rig.raw(old, START - MIN, "50", "°C")
    rig.raw(old, START, "4", "°C")
    rig.raw(old, START + 2 * HOUR, "8", "°C")
    rig.raw(ROOM, START, "20", "°C")
    rig.stats(ROOM, [(START - HOUR, 68), (START, 77)])
    before = rig.block(START - HOUR, START)["hours"][0]
    assert before["sources"][ROOM] == "statistics" and before["values"][ROOM] == pytest.approx(20)
    assert old not in before["values"]
    rig.raw(OUTDOOR, START + HOUR, "6", "°C")
    report = rig.block(end=START + 3 * HOUR)
    first, primary, expired = report["hours"]
    assert first["zones"]["study"]["indoor"] == 20
    assert first["comparison"]["zones"]["study"]["indoor"] == pytest.approx(25)
    assert first["zones"]["study"]["outdoor"] == first["comparison"]["zones"]["study"]["outdoor"] == 4
    assert primary["zones"]["study"]["outdoor"] == 6 and old not in expired["values"]
    assert report["signals"][old]["archive_hours"] == 1
    rig.recorder.entity_filter = lambda alias: alias != old
    assert old not in rig.block()["hours"][0]["values"]
    rig.recorder.entity_filter = None
    rig.hass.states[old] = object()
    assert old not in rig.block()["hours"][0]["values"]
    rig.hass.states.clear()
    rig.bindings[old] = rig.bindings[ROOM] | {"entity_id": old, "signal_id": "unrelated"}
    assert old not in rig.block()["hours"][0]["values"]
    rig.bindings[old]["kind"] = "outdoor_temperature"
    assert rig.block()["hours"][0]["values"][old] == 4
    rig.bindings[old]["signal_id"] = rig.bindings[OUTDOOR]["signal_id"]
    assert old not in rig.block()["hours"][0]["values"]
    del rig.bindings[old]
    alias = {"entity_id": old, "from": None, "until": (START + HOUR).isoformat()}
    rig.bindings[SUPPLY]["aliases"] = [alias]
    assert old not in rig.block()["hours"][0]["values"]
    alias["until"] = None
    assert old not in rig.block()["hours"][0]["values"]
    alias["until"] = START.isoformat()
    assert rig.block()["hours"][0]["values"][old] == 4
    alias.update({"from": rule["until"], "until": (START + 3 * HOUR).isoformat()})
    assert rig.block()["hours"][0]["values"][old] == 4
    rig.registry[old] = rig.registry[OUTDOOR]
    assert old not in rig.block()["hours"][0]["values"]


def test_historical_age_is_bounded_and_never_crosses_invalid_events(survey):
    rig = survey
    rig.bindings[ROOM]["max_age_seconds"] = 900
    rig.steps()
    rig.raw(ROOM, START, "20", "°C")
    rig.raw(OUTDOOR, START, "4", "°C")
    assert ROOM not in rig.block()["hours"][0]["values"]
    rig.profile["history_rules"] = {"hold_seconds": {ROOM: 3600}}
    first, second = rig.block(end=START + 2 * HOUR)["hours"]
    assert first["sources"][ROOM] == "held" and first["zones"]["study"]["indoor_held"]
    assert ROOM not in second["values"]
    rig.raw(ROOM, START + 30 * MIN, "unavailable")
    assert ROOM not in rig.block()["hours"][0]["values"]
    for invalid in ({"hold_seconds": {ROOM: 7201}}, {"hold_seconds": {PUMP: 20}},
                    {"windows": {WINDOW: {"source": WINDOW, "until": START.isoformat()}}},
                    {"outdoor": dict(entity_id="sensor.past", start="2025-01-01",
                                     until=START.isoformat(), max_age_seconds=60)}):
        with pytest.raises(ValueError):
            room_forecast.validate_profile(PROFILE | {"history_rules": invalid})
