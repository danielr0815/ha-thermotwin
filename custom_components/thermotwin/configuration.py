"""Validated, JSON-ready settings for the synthetic controller."""

from __future__ import annotations

from dataclasses import dataclass, fields, replace
from datetime import datetime, timezone
from math import isfinite
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .profiles import _json_data, synthetic_profile

SCHEMA_VERSION = 2
DEFAULT_RECOVERY_SECONDS = 7200
DEFAULT_TOLERANCE_K = 0.2
DEFAULT_COAST_SECONDS = 7200
DEMO_PROFILE = synthetic_profile("open_rooms")
_DEFAULT_ZONE = {zone.rooms[0]: zone for zone in DEMO_PROFILE.zones}
_ALL_DAYS = (1, 2, 3, 4, 5, 6, 7)


@dataclass(frozen=True)
class ZoneSettings:
    id: str
    name: str


@dataclass(frozen=True)
class RoomSettings:
    id: str
    name: str
    program_id: str
    temperature_min_c: float = 5.0
    temperature_max_c: float = 35.0
    zone_id: str | None = None
    temperature_sensor: str | None = None

    @property
    def effective_zone(self) -> str:
        return self.zone_id or self.id


@dataclass(frozen=True)
class CircuitSettings:
    id: str
    name: str
    room_id: str
    valve_group: str
    zone_id: str | None = None
    path_room_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class ProgramPoint:
    id: str
    weekdays: tuple[int, ...]
    local_time: str
    nominal_c: float
    minimum_offset_k: float
    maximum_offset_k: float

    @property
    def minute(self) -> int:
        return int(self.local_time[:2]) * 60 + int(self.local_time[3:])


@dataclass(frozen=True)
class Program:
    id: str
    name: str
    points: tuple[ProgramPoint, ...]


@dataclass(frozen=True)
class OverrideTarget:
    nominal_c: float | None = None
    nominal_delta_k: float | None = None
    minimum_offset_k: float | None = None
    maximum_offset_k: float | None = None
    resolved_nominal_c: float | None = None
    resolved_minimum_offset_k: float | None = None
    resolved_maximum_offset_k: float | None = None

    def request(self) -> OverrideTarget:
        return replace(
            self, resolved_nominal_c=None, resolved_minimum_offset_k=None,
            resolved_maximum_offset_k=None,
        )


@dataclass(frozen=True)
class Override:
    id: str
    room_ids: tuple[str, ...]
    starts_at: datetime
    ends_at: datetime
    timezone: str
    priority: int
    reason: str
    targets: dict[str, OverrideTarget]
    kind: str = "exception"
    revision: int = 0

    def request(self) -> Override:
        return replace(self, revision=0, targets={key: target.request() for key, target in self.targets.items()})


@dataclass(frozen=True)
class Configuration:
    schema_version: int
    timezone: str
    rooms: tuple[RoomSettings, ...]
    circuits: tuple[CircuitSettings, ...]
    programs: tuple[Program, ...]
    overrides: tuple[Override, ...] = ()
    nominal_recovery_time_s: int = DEFAULT_RECOVERY_SECONDS
    nominal_tolerance_k: float = DEFAULT_TOLERANCE_K
    coast_max_s: int = DEFAULT_COAST_SECONDS
    zones: tuple[ZoneSettings, ...] = ()

    @classmethod
    def from_dict(cls, data: dict) -> Configuration:
        """Read a complete candidate, including a schema-1 absolute-band migration."""
        try:
            raw = _object(data, cls)
            version = raw.get("schema_version")
            if type(version) is not int or version not in (1, SCHEMA_VERSION):
                raise ValueError("unsupported configuration schema_version")
            raw["schema_version"] = SCHEMA_VERSION
            zone(raw["timezone"])
            raw["programs"] = tuple(_program(item, version) for item in _array(raw["programs"]))
            raw["rooms"] = tuple(_room(item) for item in _array(raw["rooms"]))
            raw["circuits"] = tuple(_circuit(item) for item in _array(raw["circuits"]))
            raw["zones"] = tuple(_zone_settings(item) for item in _array(raw.get("zones", [])))
            raw["overrides"] = tuple(_override(item) for item in _array(raw.get("overrides", [])))
            result = cls(**raw)
            result.validate()
            return result
        except (KeyError, TypeError, OverflowError) as error:
            raise ValueError("invalid configuration fields") from error

    def validate(self) -> None:
        rooms = _index(self.rooms, "room")
        programs = _index(self.programs, "program")
        _index(self.circuits, "circuit")
        _index(self.overrides, "override")
        zones = _index(self.zones, "zone").keys() | {room.id for room in self.rooms if room.zone_id is None}
        if not rooms or not programs:
            raise ValueError("at least one room and one program are required")
        for room in self.rooms:
            if room.effective_zone not in zones:
                raise ValueError(f"unknown zone for room {room.id}")
            if room.program_id not in programs:
                raise ValueError(f"unknown program for room {room.id}")
            for point in programs[room.program_id].points:
                validate_band(room, point.nominal_c, point.minimum_offset_k, point.maximum_offset_k)
        for circuit in self.circuits:
            if circuit.room_id not in rooms or not set(circuit.path_room_ids) <= rooms.keys():
                raise ValueError("circuit references an unknown room")
            if circuit.zone_id is not None and circuit.zone_id not in zones:
                raise ValueError(f"unknown zone for circuit {circuit.id}")
        if any(not set(item.room_ids) <= rooms.keys() for item in self.overrides):
            raise ValueError("override references an unknown room")
        # Timedelta arithmetic and exact timestamp serialization need bounded integers.
        if (type(self.nominal_recovery_time_s) is not int
            or not 1 <= self.nominal_recovery_time_s <= 604800
            or type(self.coast_max_s) is not int
            or not 0 <= self.coast_max_s <= 604800):
            raise ValueError("invalid recovery or coasting duration")
        if _number(self.nominal_tolerance_k, "nominal_tolerance_k") < 0:
            raise ValueError("nominal tolerance must be nonnegative")

    def to_dict(self) -> dict:
        result = _json_data(self)
        result["overrides"] = [
            {
                **entry,
                "starts_at": override.starts_at.isoformat(),
                "ends_at": override.ends_at.isoformat(),
                "targets": {
                    room_id: {key: value for key, value in _json_data(target).items() if value is not None}
                    for room_id, target in override.targets.items()
                },
            }
            for entry, override in zip(result["overrides"], self.overrides, strict=True)
        ]
        return result


def demo_configuration(time_zone: str) -> Configuration:
    zone(time_zone)
    profile = DEMO_PROFILE
    return Configuration(
        SCHEMA_VERSION,
        time_zone,
        (
            RoomSettings("main", "Hauptraum", "comfort", temperature_sensor="virtual:main"),
            RoomSettings("neighbor", "Nachbarraum", "comfort_neighbor", temperature_sensor="virtual:neighbor"),
        ),
        tuple(
            CircuitSettings(circuit.id, ("Heizkreis Hauptraum", "Heizkreis Nachbarraum")[index],
                            circuit.path[-1].room, circuit.valve_group)
            for index, circuit in enumerate(profile.circuits)
        ),
        (
            _demo_program("comfort", "Komfort", "main", "00"),
            _demo_program("comfort_neighbor", "Komfort Nachbarraum", "neighbor", "30"),
            Program("reduced", "Abgesenkt", (ProgramPoint("reduced", _ALL_DAYS, "00:00", 18.5, 0.5, 0.3),)),
        ),
    )


def _demo_program(program_id: str, name: str, room: str, minutes: str) -> Program:
    zone_settings = _DEFAULT_ZONE[room]
    low, high = zone_settings.lower_offset, zone_settings.upper_offset
    return Program(program_id, name, (
        ProgramPoint("weekday_comfort", (1, 2, 3, 4, 5), f"07:{minutes}", zone_settings.nominal, low, high),
        ProgramPoint("weekend_comfort", (6, 7), f"08:{minutes}", zone_settings.nominal, low, high),
        ProgramPoint("night", _ALL_DAYS, "22:00", 18.5, low, high),
    ))


def zone(value: str) -> ZoneInfo:
    if not isinstance(value, str):
        raise ValueError("timezone must be an IANA zone")
    try:
        return ZoneInfo(value)
    except (ValueError, ZoneInfoNotFoundError) as error:
        raise ValueError("timezone must be an IANA zone") from error


def utc_time(value: datetime) -> datetime:
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("an offset-aware datetime is required")
    return value.astimezone(timezone.utc)


def _timestamp(value: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError("an offset-aware ISO timestamp is required")
    return utc_time(datetime.fromisoformat(value))


def _object(data: dict, cls) -> dict:
    if not isinstance(data, dict) or data.keys() - {field.name for field in fields(cls)}:
        raise ValueError(f"invalid {cls.__name__} fields")
    return data.copy()


def _array(value: list) -> list:
    if not isinstance(value, list):
        raise ValueError("expected an array")
    return value


def _identifier(value: str) -> str:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError("IDs and names must be nonempty trimmed text")
    return value


def _number(value: float, field: str) -> float:
    if type(value) not in (int, float) or not isfinite(value):
        raise ValueError(f"{field} must be finite")
    return value


def _offset(value: float, field: str) -> float:
    if _number(value, field) < 0:
        raise ValueError(f"{field} must be nonnegative")
    return value


def _index(entries, kind: str) -> dict:
    indexed = {entry.id: entry for entry in entries}
    if len(indexed) != len(entries):
        raise ValueError(f"duplicate {kind} ID")
    return indexed


def _room(data: dict) -> RoomSettings:
    raw = _object(data, RoomSettings)
    if "temperature_sensor" not in raw:
        raw["temperature_sensor"] = f"virtual:{_identifier(raw['id'])}"
    room = RoomSettings(**raw)
    for value in (room.id, room.name, room.program_id):
        _identifier(value)
    if room.zone_id is not None:
        _identifier(room.zone_id)
    if room.temperature_sensor is not None:
        _identifier(room.temperature_sensor)
    if _number(room.temperature_min_c, "temperature_min_c") >= _number(room.temperature_max_c, "temperature_max_c"):
        raise ValueError("room temperature limits must form an increasing interval")
    return room


def validate_band(room: RoomSettings, nominal: float, lower: float, upper: float) -> None:
    minimum, maximum = _absolute_band(nominal, lower, upper)
    if minimum < room.temperature_min_c or maximum > room.temperature_max_c:
        raise ValueError(f"target band outside temperature limits for room {room.id}")


def _absolute_band(nominal: float, lower: float, upper: float) -> tuple[float, float]:
    return _number(nominal - lower, "derived minimum temperature"), _number(nominal + upper, "derived maximum temperature")


def _circuit(data: dict) -> CircuitSettings:
    raw = _object(data, CircuitSettings)
    path = tuple(_identifier(room_id) for room_id in _array(raw.get("path_room_ids", [])))
    if len(set(path)) != len(path):
        raise ValueError("circuit path room IDs must be distinct")
    circuit = CircuitSettings(**{**raw, "path_room_ids": path})
    for value in (circuit.id, circuit.name, circuit.room_id, circuit.valve_group):
        _identifier(value)
    if circuit.zone_id is not None:
        _identifier(circuit.zone_id)
    return circuit


def _zone_settings(data: dict) -> ZoneSettings:
    raw = _object(data, ZoneSettings)
    return ZoneSettings(_identifier(raw["id"]), _identifier(raw["name"]))


def _program(data: dict, version: int) -> Program:
    raw = _object(data, Program)
    _identifier(raw["id"])
    _identifier(raw["name"])
    points = tuple(_point(item, version) for item in _array(raw["points"]))
    if not points:
        raise ValueError("program requires at least one point")
    _index(points, "program point")
    occupied = set()
    for point in points:
        for weekday in point.weekdays:
            key = (weekday, point.local_time)
            if key in occupied:
                raise ValueError("duplicate program point time on a weekday")
            occupied.add(key)
    return Program(raw["id"], raw["name"], points)


def _point(data: dict, version: int) -> ProgramPoint:
    if version == 1 and isinstance(data, dict):
        data = data.copy()
        if "minimum_offset_k" in data or "maximum_offset_k" in data:
            raise ValueError("schema 1 program bands must use absolute bounds")
        nominal = _number(data["nominal_c"], "nominal_c")
        data["minimum_offset_k"] = nominal - _number(data.pop("minimum_c"), "minimum_c")
        data["maximum_offset_k"] = _number(data.pop("maximum_c"), "maximum_c") - nominal
    raw = _object(data, ProgramPoint)
    _identifier(raw["id"])
    weekdays = _array(raw["weekdays"])
    if (not weekdays or any(type(day) is not int or not 1 <= day <= 7 for day in weekdays)
        or len(set(weekdays)) != len(weekdays)):
        raise ValueError("weekdays must be distinct ISO weekday numbers")
    raw["weekdays"] = tuple(weekdays)
    if not isinstance(raw["local_time"], str) or not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", raw["local_time"]):
        raise ValueError("local_time must be HH:MM")
    _number(raw["nominal_c"], "nominal_c")
    _offset(raw["minimum_offset_k"], "minimum_offset_k")
    _offset(raw["maximum_offset_k"], "maximum_offset_k")
    _absolute_band(raw["nominal_c"], raw["minimum_offset_k"], raw["maximum_offset_k"])
    return ProgramPoint(**raw)


def _override(data: dict) -> Override:
    raw = _object(data, Override)
    _identifier(raw["id"])
    _identifier(raw["reason"])
    origins = zone(raw["timezone"])
    for key in ("starts_at", "ends_at"):
        timestamp = raw[key]
        instant = _timestamp(timestamp)
        offset = datetime.fromisoformat(timestamp).utcoffset()
        if offset != timezone.utc.utcoffset(None) and offset != instant.astimezone(origins).utcoffset():
            raise ValueError("override timestamp contradicts its origin timezone")
        raw[key] = instant
    if not 2 <= raw["starts_at"].year <= 9998 or not 2 <= raw["ends_at"].year <= 9998:
        raise ValueError("override timestamps are outside the supported calendar")
    if raw["starts_at"] >= raw["ends_at"]:
        raise ValueError("override end must follow start")
    room_ids = tuple(_identifier(room_id) for room_id in _array(raw["room_ids"]))
    if not room_ids or len(set(room_ids)) != len(room_ids):
        raise ValueError("override room IDs must be nonempty and distinct")
    raw["room_ids"] = room_ids
    if not isinstance(raw["targets"], dict) or raw["targets"].keys() != set(room_ids):
        raise ValueError("override requires one target per listed room")
    if raw.get("kind", "exception") not in ("party", "exception"):
        raise ValueError("invalid override kind")
    raw["targets"] = {key: _override_target(value) for key, value in raw["targets"].items()}
    if type(raw["priority"]) is not int or type(raw.get("revision", 0)) is not int or raw.get("revision", 0) < 0:
        raise ValueError("invalid override priority or revision")
    return Override(**raw)


def _override_target(data: dict) -> OverrideTarget:
    target = OverrideTarget(**_object(data, OverrideTarget))
    if (target.nominal_c is None) == (target.nominal_delta_k is None):
        raise ValueError("override target requires exactly one nominal value or delta")
    for field in fields(OverrideTarget):
        value = getattr(target, field.name)
        if value is not None:
            (_offset if field.name.endswith("offset_k") else _number)(value, field.name)
    if target.nominal_delta_k is not None and target.nominal_delta_k <= 0:
        raise ValueError("override delta must be positive")
    return target
