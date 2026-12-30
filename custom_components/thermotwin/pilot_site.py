"""Private, explicitly commissioned single-pump pilot. No plant defaults."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path

from homeassistant.helpers import entity_registry as er

from .installation_profile import fingerprint
from .pilot_adapter import PilotLimit, PilotOutput, PilotSite

FILE = "thermotwin_pilot.json"
CHECKS = (
    "on_site_approval", "exclusive_control", "local_hardware_enable", "independent_shutdown",
    "pump_interlock", "supply_and_floor_cutout", "every_zone_hydraulically_safe_alone",
    "outputs_and_feedback_verified", "travel_and_pause_verified", "power_loss_and_restart_tested",
)
_VIRTUAL = frozenset({"group", "template", "demo", "generic_thermostat", "switch_as_x",
                      "threshold", "trend", "bayesian", "schedule", "tod", "timer", "thermotwin",
                      "helper", "input_boolean", "input_number", "command_line", "rest", "utility_meter"})


def _direct(observer, row):
    if (not row or row.disabled or row.config_entry_id == observer.entry_id
            or row.platform in _VIRTUAL):
        return False
    state = observer.hass.states.get(row.entity_id)
    return state is None or "entity_id" not in state.attributes


TIMES = ("opening_s", "stop_s", "max_run_s", "minimum_pause_s", "session_s", "max_age_s")


def _check(condition):
    if not condition:
        raise ValueError("Pilot commissioning incomplete or changed")


def _pairs(items):
    result = dict(items)
    _check(len(items) == len(result))
    return result


def read_file(path):
    try:
        with Path(path).open("rb") as stream:
            raw = stream.read(262145)
        _check(len(raw) <= 262144)
        return json.loads(raw, object_pairs_hook=_pairs)
    except (OSError, ValueError, RecursionError):
        return None


def template(observer):
    """Expose the current binding, never past approvals or a reusable release."""
    owner = observer.installation
    profile = owner._active
    _check(profile and owner.assignment())

    def identity(alias):
        binding = observer.bindings[profile["signal_ids"][alias]]
        _check(binding["enabled"] and binding["registry_id"] and observer._is_bound_entity(binding))
        return binding["entity_id"]

    def output(entity):
        return dict(entity_id=entity, feedback=None)

    rooms, zones, windows = {}, {}, {}
    loops = profile["circuits"]
    assigned = set()
    for key, zone in profile["zones"].items():
        windows[key] = sorted(identity(w) for w in zone["windows"])
        rooms[key] = dict(entity_id=identity(zone["indoor"]), minimum_c=None, maximum_c=None)
        paths = {k for k, part in zone["paths"].items() if part["own"]}
        _check(paths and not assigned.intersection(paths))
        assigned.update(paths)
        zones[key] = [output(n) for n in sorted({identity(loops[k]["valve"]) for k in paths})]
    _check(assigned == loops.keys())
    return dict(mode="pilot", entry_id=observer.entry_id, assignment=owner.assignment(), site_id=None,
                pump=output(identity(profile["pump"])), rooms=rooms, zones=zones, windows=windows,
                enable=None, protection=[], approved_zones=[], checked=dict.fromkeys(CHECKS, False),
                valid_until=None, test_s=None, minimum_run_s=None, **dict.fromkeys(TIMES))


@dataclass(frozen=True)
class Commissioning:
    site: PilotSite
    approved: tuple[str, ...]
    assignment: str
    valid_until: datetime
    test_s: int
    minimum_run_s: int
    pins: dict

    def current(self, observer, entity):
        row = er.async_get(observer.hass).async_get(entity)
        return bool(_direct(observer, row)
                    and [row.id, row.platform, row.unique_id, row.config_entry_id] == self.pins.get(entity))


def _build(observer, doc, *, recovery=False, pinned=None):
    expected = template(observer) if not recovery else doc
    _check(type(doc) is dict and doc.keys() == expected.keys() and doc["mode"] == "pilot")
    _check(doc["entry_id"] == observer.entry_id and doc["assignment"] == expected["assignment"])
    _check(doc["checked"].keys() == set(CHECKS) and all(v is True for v in doc["checked"].values()))
    _check(doc["windows"] == expected["windows"])
    _check(doc["pump"]["entity_id"] == expected["pump"]["entity_id"])
    _check(doc["rooms"].keys() == expected["rooms"].keys() and doc["zones"].keys() == expected["zones"].keys())
    for key, room in doc["rooms"].items():
        _check(room["entity_id"] == expected["rooms"][key]["entity_id"])
        _check([item["entity_id"] for item in doc["zones"][key]]
               == [item["entity_id"] for item in expected["zones"][key]])
    site = PilotSite(doc["site_id"], PilotOutput(**doc["pump"]),
                     {k: tuple(PilotOutput(**v) for v in values) for k, values in doc["zones"].items()},
                     {k: PilotLimit(**room) for k, room in doc["rooms"].items()}, doc["enable"],
                     tuple(PilotLimit(**p) for p in doc["protection"]), **{k: doc[k] for k in TIMES})
    approved = doc["approved_zones"]
    _check(type(approved) is list and approved and len(set(approved)) == len(approved)
           and set(approved) <= site.zones.keys())
    _check(type(doc["test_s"]) is int and type(doc["minimum_run_s"]) is int
           and 0 < doc["minimum_run_s"] <= doc["test_s"] <= site.max_run_s)
    until = datetime.fromisoformat(doc["valid_until"])
    _check(until.utcoffset() is not None)
    if not recovery:
        _check(until > datetime.now(UTC) + timedelta(seconds=site.session_s))
    ids = {site.enable, *(v.entity_id for v in (*site.rooms.values(), *site.protection)),
           *(entity for v in (site.pump, *site.valves) for entity in v.signals)}
    windows = {entity for contacts in doc["windows"].values() for entity in contacts}
    _check(ids.isdisjoint(windows))
    ids.update(windows)
    if recovery:
        _check(pinned.keys() == ids)
        return Commissioning(site, tuple(approved), doc["assignment"], until, doc["test_s"], doc["minimum_run_s"], pinned)
    bound = {b["entity_id"] for b in observer.bindings.values() if b["signal_id"]
             in observer.installation._active["signal_ids"].values()}
    _check(site.enable not in bound and not any(
        item.feedback in bound for item in (site.pump, *site.valves) if item.feedback
    ))
    _check(all(w.startswith("binary_sensor.") for contacts in doc["windows"].values() for w in contacts))
    pins = {}
    registry = er.async_get(observer.hass)
    for entity in ids:
        row = registry.async_get(entity)
        _check(_direct(observer, row))
        pins[entity] = [row.id, row.platform, row.unique_id, row.config_entry_id]
    return Commissioning(site, tuple(approved), doc["assignment"], until, doc["test_s"], doc["minimum_run_s"], pins)


def commission(observer, doc, *, pinned=None):
    try:
        approval = _build(observer, doc, recovery=pinned is not None, pinned=pinned)
        _check(len(json.dumps([doc, approval.pins]).encode()) < 260000)
        return approval, fingerprint([doc, approval.pins])
    except (KeyError, AttributeError, IndexError, TypeError, ValueError, OverflowError):
        raise ValueError("Pilot commissioning incomplete or changed") from None


async def load(observer):
    hass = observer.hass
    doc = await hass.async_add_executor_job(read_file, hass.config.path(FILE))
    if observer.installation.state["status"] not in {"idle", "checked", "applied"}:
        raise ValueError("Complete or discard any pending model comparison first")
    approval, key = commission(observer, doc)
    return approval, key, doc
