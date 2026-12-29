#!/usr/bin/env python3
"""Run the virtual heating cycle in a dedicated local Home Assistant instance."""

import argparse
import asyncio
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
import logging
from math import isfinite
import os
from pathlib import Path
import signal
import sys
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

from homeassistant import loader
from homeassistant.bootstrap import async_load_base_functionality
from homeassistant.components.http.config import (
    HTTP_STORAGE_SCHEMA,
    ActiveConfigType,
    async_get_and_load_store,
)
from homeassistant.components.http.server import async_verify_can_bind
from homeassistant.config_entries import SOURCE_USER, ConfigEntries, ConfigEntryState
from homeassistant.const import ATTR_ENTITY_ID, EVENT_CALL_SERVICE
from homeassistant.core import HomeAssistant, callback
from homeassistant.core_config import async_process_ha_core_config
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry, entity_registry
from homeassistant.helpers.recorder import async_initialize_recorder
from homeassistant.runner import LOCK_FILE_NAME, ensure_single_execution
from homeassistant.setup import async_setup_component

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "thermotwin"
HOST = "127.0.0.1"
PORT = 18123
DEMO_URL = f"http://{HOST}:{PORT}"
TIME_ZONE = ZoneInfo("Europe/Berlin")
START = datetime(2026, 1, 5, 7, tzinfo=TIME_ZONE)
STEP_BUTTON = "advance_minute"
MILESTONES = (0, 1, 5, 15, 20)
FORBIDDEN_COMPONENTS = {
    "default_config", "bluetooth", "dhcp", "ssdp", "usb", "zeroconf", "hassio", "cloud"
}


class DemoError(RuntimeError):
    """The isolated Home Assistant demo could not be completed."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise DemoError(message)


def prepare(config_dir: Path, serve: bool) -> dict:
    """Create the demo or reopen its own minimal local configuration."""
    config = {
        "homeassistant": {
            "name": "Virtuelle Heizungsdemo",
            "language": "de",
            "time_zone": TIME_ZONE.key,
            "unit_system": "metric",
        }
    }
    if serve:
        config.update(
            {
                "frontend": {},
                "recorder": {"commit_interval": 1},
                "history": {},
            }
        )
    config_path = config_dir / "configuration.yaml"
    components = config_dir / "custom_components"
    integration = components / DOMAIN
    component_source = ROOT / "custom_components" / DOMAIN
    if serve and config_path.is_file():
        require(
            not config_path.is_symlink() and not components.is_symlink()
            and json.loads(config_path.read_text(encoding="utf-8")) == config
            and integration.resolve() == component_source and list(components.iterdir()) == [integration],
            "Dieses Verzeichnis enthält keine passende lokale Heizungsdemo.",
        )
        return config
    require(not any(p.name != LOCK_FILE_NAME for p in config_dir.iterdir()), "Das Demo-Verzeichnis ist belegt.")
    components.mkdir()
    integration.symlink_to(component_source, target_is_directory=True)
    config_path.write_text(
        json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return config


async def configure_loopback_http(hass: HomeAssistant) -> None:
    """Confirm this fresh demo's listener through Home Assistant's HTTP store."""
    store = await async_get_and_load_store(hass)
    if store.yaml_migration_done:
        require(
            store.pending is None and store.stable.get("server_host") == [HOST]
            and store.stable.get("server_port") == PORT,
            "Die gespeicherte Demo muss ausschließlich den lokalen Port verwenden.",
        )
        await async_verify_can_bind(hass, store.stable)
        return
    require(
        not store.yaml_migration_done and store.pending is None,
        "Die HTTP-Konfiguration der Demo muss neu sein.",
    )
    candidate = HTTP_STORAGE_SCHEMA({"server_host": [HOST], "server_port": PORT})
    await async_verify_can_bind(hass, candidate)
    # Confirm the verified listener before normal startup. If the port is taken
    # between validation and startup, the only stable address is still loopback.
    await store.async_set_pending(candidate)
    await store.async_promote_pending()


async def setup_core(hass: HomeAssistant, config: dict, serve: bool) -> None:
    """Start the real HA core with only the components needed for this run."""
    # This isolated development harness can exercise the worker without Docker.
    # A normal HA installation uses the separately configured compute service.
    hass.data["thermotwin_compute_allow_local_worker"] = True
    if serve and os.getenv("THERMOTWIN_TEST_LOOPBACK") == "1":
        # In a loopback-only namespace HA's automatic adapter selection is
        # empty. Configure the ephemeral test Core before Analytics requests
        # its HTTP client. Keep the actual HA network and onboarding services.
        from homeassistant.components.network.const import ATTR_CONFIGURED_ADAPTERS
        from homeassistant.components.network.network import async_get_network

        require(Path(hass.config.config_dir).resolve().is_relative_to("/tmp"),
                "Der isolierte Browserlauf benötigt eine temporäre Testinstanz.")
        network = await async_get_network(hass)
        require([item["name"] for item in network.adapters] == ["lo"],
                "Der isolierte Testlauf benötigt ausschließlich Loopback.")
        require(network.configured_adapters in ([], ["lo"]),
                "Bestehende Netzwerkeinstellungen werden nicht überschrieben.")
        if not network.configured_adapters:
            await network.async_reconfig({ATTR_CONFIGURED_ADAPTERS: ["lo"]})
    loader.async_setup(hass)
    hass.config.skip_pip = True
    hass.config_entries = ConfigEntries(hass, config)
    await loader.async_get_custom_components(hass)
    require(await async_load_base_functionality(hass), "Home Assistant konnte nicht laden.")
    await async_process_ha_core_config(hass, config["homeassistant"])
    if serve:
        await configure_loopback_http(hass)
        async_initialize_recorder(hass)
    # A resumed onboarding session can open the analytics screen directly.
    # Its WebSocket commands must already exist when the frontend reconnects.
    domains = ("homeassistant", "frontend", "history", "analytics") if serve else ("homeassistant",)
    for domain in domains:
        require(
            await async_setup_component(hass, domain, config),
            f"Home Assistant konnte die Komponente {domain} nicht laden.",
        )
    await hass.async_start()
    await hass.async_block_till_done()


async def setup_simulation(hass: HomeAssistant) -> str:
    """Use the same config flow that the frontend uses to register an entry."""
    existing = hass.config_entries.async_entries(DOMAIN)
    if existing:
        require(len(existing) == 1, "Die Demo erwartet eine simulierte Anlage.")
        entry = existing[0]
        if entry.state is not ConfigEntryState.LOADED:
            await hass.config_entries.async_setup(entry.entry_id)
        require(entry.state is ConfigEntryState.LOADED, "Die gespeicherte Demo konnte nicht geladen werden.")
        return entry.entry_id
    flow = hass.config_entries.flow
    result = await flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    require(result["type"] is FlowResultType.FORM, "Die Einrichtung zeigt kein Formular.")
    result = await flow.async_configure(result["flow_id"], {"mode": "simulation"})
    require(result["type"] is FlowResultType.CREATE_ENTRY, "Die Einrichtung ist fehlgeschlagen.")
    entry = result["result"]
    await hass.async_block_till_done()
    require(entry.state is ConfigEntryState.LOADED, "Die Simulation ist nicht geladen.")
    return entry.entry_id


class VirtualEntities:
    """Resolve endpoints only inside the freshly created virtual config entry."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        self.hass = hass
        self.entry_id = entry_id
        self.registry = entity_registry.async_get(hass)
        devices = device_registry.async_entries_for_config_entry(
            device_registry.async_get(hass), entry_id
        )
        require(len(devices) == 1, "Das virtuelle Heizgerät fehlt oder ist mehrdeutig.")
        self.device_id = devices[0].id

    def entity_id(self, domain: str, key: str) -> str:
        entity_id = self.registry.async_get_entity_id(domain, DOMAIN, f"{self.entry_id}_{key}")
        if entity_id is None:
            raise DemoError(f"Virtuelle Entität fehlt ({domain}.{key}).")
        entry = self.registry.async_get(entity_id)
        if (
            entry is None
            or entry.config_entry_id != self.entry_id
            or entry.device_id != self.device_id
        ):
            raise DemoError(f"Die Entität {entity_id} gehört nicht zum virtuellen Gerät.")
        return entity_id

    def state(self, domain: str, key: str) -> str:
        entity_id = self.entity_id(domain, key)
        state = self.hass.states.get(entity_id)
        if state is None or state.state in ("unknown", "unavailable"):
            raise DemoError(f"Die virtuelle Entität {entity_id} liefert keinen Zustand.")
        return state.state

    def number(self, key: str) -> float:
        value = float(self.state("sensor", key))
        require(isfinite(value), f"Ungültiger Zahlenwert für {key}.")
        return value


@dataclass(frozen=True)
class Reading:
    time: datetime
    target: float
    room: float
    floor: float
    valve_command: str
    valve_opening: float
    pump: str
    flow: float
    afterheat: float
    reason: str

    @classmethod
    def read(cls, entities: VirtualEntities) -> "Reading":
        stamp = datetime.fromisoformat(entities.state("sensor", "time"))
        require(stamp.tzinfo is not None, "Die Simulationszeit hat keine Zeitzone.")
        return cls(
            stamp.astimezone(TIME_ZONE),
            entities.number("target_nominal"),
            entities.number("room_temperature"),
            entities.number("floor_temperature"),
            entities.state("binary_sensor", "valve_command"),
            entities.number("valve_opening"),
            entities.state("binary_sensor", "pump_on"),
            entities.number("effective_flow"),
            entities.number("afterheat"),
            entities.state("sensor", "reason"),
        )

    def print_row(self) -> None:
        valve = "an" if self.valve_command == "on" else "aus"
        pump = "an" if self.pump == "on" else "aus"
        print(
            f"{self.time:%H:%M:%S}  {self.target:6.2f}  {self.room:6.2f}  {self.floor:8.2f}"
            f"  {valve:>6}  {self.valve_opening:9.1f}  {pump:>5}  {self.flow:10.1f}"
            f"  {self.afterheat:13.2f}  {self.reason}"
        )


async def run_cycle(entities: VirtualEntities) -> None:
    """Advance the clock using real HA button services and verify the first pulse."""
    hass = entities.hass
    button_id = entities.entity_id("button", STEP_BUTTON)
    require(entities.state("switch", "automatic") == "off", "Die Simulation startet nicht pausiert.")
    calls = []

    @callback
    def record_call(event) -> None:
        calls.append((event.data["domain"], event.data["service"], event.data["service_data"]))

    unlisten = hass.bus.async_listen(EVENT_CALL_SERVICE, record_call)
    target = {ATTR_ENTITY_ID: button_id}
    print("Virtueller Heizzyklus · Montag, 5. Januar 2026 · Europe/Berlin")
    print(
        "Uhrzeit   Soll °C Raum °C  Boden °C  Ventil  Öffnung %  Pumpe  "
        "Durchfl. %  Nachwärme K/h  Grund"
    )
    readings = {}
    minute = 0
    try:
        for milestone in MILESTONES:
            for _ in range(milestone - minute):
                await hass.services.async_call("button", "press", target, blocking=True)
            reading = readings[milestone] = Reading.read(entities)
            require(
                reading.time == START + timedelta(minutes=milestone),
                f"Unerwartete Simulationszeit bei Minute {milestone}.",
            )
            reading.print_row()
            minute = milestone
        await hass.async_block_till_done()
    finally:
        unlisten()

    start, heating, end = (readings[minute] for minute in (0, 1, 15))
    require(
        start.valve_command == start.pump == "on"
        and start.flow == start.valve_opening == 0
        and start.reason == "warming_up_valve",
        "Der Impuls startet ohne die erwartete Ventilverzögerung.",
    )
    require(
        heating.valve_command == heating.pump == "on"
        and heating.flow > 0
        and heating.reason == "heating",
        "Der virtuelle Durchfluss setzt nicht ein.",
    )
    require(
        end.valve_command == end.pump == "off"
        and end.flow == 0
        and end.afterheat > 0
        and end.floor > start.floor
        and end.room > start.room
        and entities.state("sensor", "pulse_end_reason") == "completed",
        "Impulsende, Raumaufwärmung oder Nachwärme fehlen.",
    )
    require(
        calls == [("button", "press", target)] * MILESTONES[-1],
        "Die Demo hat unerwartete Home-Assistant-Aktionen ausgelöst.",
    )
    print(f"Prüfung bestanden · {len(calls)} virtuelle Tastendrücke, ein abgeschlossener Heizimpuls")


async def verify_loopback_http(hass: HomeAssistant) -> None:
    """Require the exact listening socket and a confirmed HTTP configuration."""
    # These pinned Core versions bind TCP sockets before aiohttp's runner starts.
    server = hass.http._server
    require(
        server is not None and server.is_serving()
        and {socket.getsockname() for socket in server.sockets} == {(HOST, PORT)},
        f"Das Home-Assistant-Frontend lauscht nicht ausschließlich auf {DEMO_URL}.",
    )
    store = await async_get_and_load_store(hass)
    require(
        store.active_config_type is ActiveConfigType.STABLE
        and store.pending is None
        and store.revert_deadline is None,
        "Die lokale HTTP-Konfiguration wartet noch auf Bestätigung.",
    )


async def serve_frontend(entities: VirtualEntities, config_dir: Path) -> None:
    """Print the native HA device page and wait for an orderly shutdown."""
    await verify_loopback_http(entities.hass)
    print(f"Home Assistant läuft unter {DEMO_URL}", flush=True)
    print(f"ThermoTwin mit Raum- und Wocheneditor\n{DEMO_URL}/thermotwin")
    print(
        "Virtuelles Gerät nach der Einrichtung öffnen\n"
        f"{DEMO_URL}/config/devices/device/{entities.device_id}"
    )
    print(f"Eigenes Konfigurationsverzeichnis\n{config_dir}", flush=True)
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for signum in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(signum, stop.set)
    try:
        await stop.wait()
    finally:
        for signum in (signal.SIGINT, signal.SIGTERM):
            loop.remove_signal_handler(signum)


async def run(config_dir: Path, serve: bool) -> None:
    config = prepare(config_dir, serve)
    hass = HomeAssistant(str(config_dir))
    try:
        await setup_core(hass, config, serve)
        entry_id = await setup_simulation(hass)
        require(
            not FORBIDDEN_COMPONENTS.intersection(hass.config.components),
            "In der isolierten Demo wurde eine Discovery- oder Verwaltungsintegration geladen.",
        )
        entities = VirtualEntities(hass, entry_id)
        if serve:
            await serve_frontend(entities, config_dir)
        else:
            await run_cycle(entities)
    finally:
        await hass.async_stop(force=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serve", action="store_true", help=f"HA-Frontend auf {DEMO_URL} starten")
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s · %(message)s")
    try:
        if args.serve:
            supervisor_variables = {"SUPERVISOR", "SUPERVISOR_TOKEN", "SUPERVISOR_CORE_API_SOCKET"}
            require(
                not supervisor_variables.intersection(os.environ),
                "Die Frontend-Demo muss außerhalb eines Home-Assistant-Supervisors starten.",
            )
            artifacts = ROOT / ".codex-artifacts"
            require(not artifacts.is_symlink(), ".codex-artifacts darf kein symbolischer Link sein.")
            artifacts.mkdir(exist_ok=True)
            config_dir = artifacts / "ha-demo"
            require(not config_dir.is_symlink(), "Das Demo-Verzeichnis darf kein symbolischer Link sein.")
            config_dir.mkdir(mode=0o700, exist_ok=True)
            with ensure_single_execution(str(config_dir)) as lock:
                require(lock.exit_code is None, "Die lokale Demo läuft bereits.")
                asyncio.run(run(config_dir, serve=True))
        else:
            with TemporaryDirectory(prefix="ha-heizungsdemo-") as directory:
                asyncio.run(run(Path(directory), serve=False))
    except (DemoError, HomeAssistantError, OSError, ValueError) as error:
        print(f"Demo fehlgeschlagen · {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
