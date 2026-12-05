"""Versioned site-independent topology and data for three synthetic profiles."""

from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass
from datetime import date
from math import isfinite


@dataclass(frozen=True)
class Parameter:
    value: float | None
    unit: str
    source: str
    status: str
    lower: float | None = None
    upper: float | None = None
    updated: str | None = None

    def __post_init__(self) -> None:
        _identifier(self.unit, "parameter unit")
        _identifier(self.source, "parameter source")
        if self.value is None:
            if self.status != "unknown" or self.lower is not None or self.upper is not None:
                raise ValueError("an unknown parameter cannot have a value or bounds")
        else:
            if self.status not in ("entered", "estimated", "learned", "fixed") or self.updated is None:
                raise ValueError("a known parameter needs a status and change date")
            value, lower, upper = map(_number, (self.value, self.lower, self.upper))
            if not lower <= value <= upper:
                raise ValueError("parameter value must be within its uncertainty bounds")
        if self.updated is not None:
            date.fromisoformat(self.updated)


@dataclass(frozen=True)
class Room:
    id: str
    temperature_sensor: str | None
    window_sensor: str | None = None
    initial_air: Parameter | None = None
    initial_floor: Parameter | None = None


@dataclass(frozen=True)
class Zone:
    id: str
    rooms: tuple[str, ...]
    nominal: float
    lower_offset: float
    upper_offset: float

    @property
    def minimum(self) -> float:
        return self.nominal - self.lower_offset

    @property
    def maximum(self) -> float:
        return self.nominal + self.upper_offset


@dataclass(frozen=True)
class ZoneLimits:
    requested_minimum: float
    upper_limit: float

    @property
    def conflict(self) -> bool:
        return self.requested_minimum > self.upper_limit


@dataclass(frozen=True)
class Sensor:
    id: str
    kind: str
    source: str


@dataclass(frozen=True)
class RoomLink:
    a: str
    b: str
    state: str
    coupling: Parameter | None = None


@dataclass(frozen=True)
class PipeSegment:
    room: str
    length: Parameter | None = None


@dataclass(frozen=True)
class Circuit:
    id: str
    zone: str
    emitter: str
    pump: str
    valve_group: str
    path: tuple[PipeSegment, ...]
    supply_sensor: str | None = None
    return_sensor: str | None = None


@dataclass(frozen=True)
class ValveGroup:
    id: str
    pump: str
    actuator_type: str
    output: str
    travel_seconds: Parameter | None = None
    useful_opening: Parameter | None = None


@dataclass(frozen=True)
class Pump:
    id: str
    actuator_type: str
    output: str
    period_seconds: Parameter | None = None
    pulse_seconds: Parameter | None = None


@dataclass(frozen=True)
class Profile:
    version: int
    id: str
    rooms: tuple[Room, ...]
    zones: tuple[Zone, ...]
    sensors: tuple[Sensor, ...]
    links: tuple[RoomLink, ...]
    circuits: tuple[Circuit, ...]
    valve_groups: tuple[ValveGroup, ...]
    pumps: tuple[Pump, ...]

    def to_dict(self) -> dict:
        """Export JSON-ready data including explicit nulls for unavailable parameters."""
        return _json_data(self)

    @classmethod
    def from_dict(cls, data: dict) -> Profile:
        """Read and validate a schema-1 profile."""
        try:
            raw = _mapping(data).copy()
            for key, entry_type in (
                ("rooms", Room), ("zones", Zone), ("sensors", Sensor), ("links", RoomLink),
                ("circuits", Circuit), ("valve_groups", ValveGroup), ("pumps", Pump),
            ):
                raw[key] = tuple(_read_entry(entry_type, item) for item in _sequence(raw[key]))
            result = cls(**raw)
            result.validate()
        except (TypeError, KeyError, OverflowError) as error:
            raise ValueError("invalid profile object or missing field") from error
        return result

    def validate(self) -> None:
        if type(self.version) is not int or self.version != 1:
            raise ValueError("unsupported profile version")
        _identifier(self.id, "profile ID")
        rooms, zones, sensors = map(_index, (self.rooms, self.zones, self.sensors))
        circuits, valve_groups, pumps = map(_index, (self.circuits, self.valve_groups, self.pumps))
        if not all((rooms, zones, circuits, valve_groups, pumps)):
            raise ValueError("profile must contain rooms, zones, circuits, valve groups and pumps")
        _unique((sensor.source for sensor in self.sensors), "sensor source")
        _unique((entry.output for entry in (*self.valve_groups, *self.pumps)), "actuator output")
        for sensor in self.sensors:
            if sensor.kind not in ("room_temperature", "window_contact", "supply_temperature", "return_temperature"):
                raise ValueError("unsupported sensor type")
        for room in self.rooms:
            _sensor_ref(room.temperature_sensor, "room_temperature", sensors)
            _sensor_ref(room.window_sensor, "window_contact", sensors)
            _parameter_value(room.initial_air, "degC")
            _parameter_value(room.initial_floor, "degC")
        for zone in self.zones:
            _unique(iter(zone.rooms), "zone room reference")
            if not zone.rooms or not set(zone.rooms) <= rooms.keys():
                raise ValueError("zone references an unknown room or has no rooms")
            _number(zone.nominal)
            if min(_number(zone.lower_offset), _number(zone.upper_offset)) < 0:
                raise ValueError("zone offsets must be nonnegative")
        links = set()
        for link in self.links:
            pair = frozenset((link.a, link.b))
            if len(pair) != 2 or not pair <= rooms.keys() or pair in links:
                raise ValueError("invalid or duplicate room link")
            if link.state not in ("open", "closed", "unknown"):
                raise ValueError("unsupported room link state")
            _parameter_value(link.coupling, "1/h", minimum=0)
            links.add(pair)
        for pump in self.pumps:
            if pump.actuator_type != "binary_pump":
                raise ValueError("unsupported pump actuator type")
            period = _parameter_value(pump.period_seconds, "s", minimum=1)
            pulse = _parameter_value(pump.pulse_seconds, "s", minimum=1)
            if period is not None and pulse is not None and pulse > period:
                raise ValueError("pump pulse cannot exceed its period")
        for valve in self.valve_groups:
            if valve.actuator_type != "binary_valve" or valve.pump not in pumps:
                raise ValueError("unsupported valve actuator type or unknown pump")
            _parameter_value(valve.travel_seconds, "s", minimum=1)
            _parameter_value(valve.useful_opening, "1", minimum=0)
            if valve.useful_opening is not None and valve.useful_opening.upper is not None:
                if valve.useful_opening.upper >= 1:
                    raise ValueError("useful valve opening bounds must be below full travel")
        for circuit in self.circuits:
            if circuit.emitter not in ("hydronic_floor", "hydronic_radiator"):
                raise ValueError("unsupported circuit emitter")
            if circuit.zone not in zones or circuit.pump not in pumps or circuit.valve_group not in valve_groups:
                raise ValueError("circuit references an unknown zone, pump or valve group")
            if valve_groups[circuit.valve_group].pump != circuit.pump:
                raise ValueError("circuit and valve group must use the same pump")
            if any(segment.room not in rooms for segment in circuit.path):
                raise ValueError("pipe segment references an unknown room")
            for segment in circuit.path:
                _parameter_value(segment.length, "m", minimum=0)
            _sensor_ref(circuit.supply_sensor, "supply_temperature", sensors)
            _sensor_ref(circuit.return_sensor, "return_temperature", sensors)

    def zone_limits(self, zone_ids: tuple[str, ...]) -> ZoneLimits:
        """Show a shared band's conflict while retaining the lowest upper limit."""
        _unique(iter(zone_ids), "zone reference")
        zones = _index(self.zones)
        if not zone_ids or not set(zone_ids) <= zones.keys():
            raise ValueError("zone assessment requires known zones")
        return ZoneLimits(max(zones[key].minimum for key in zone_ids), min(zones[key].maximum for key in zone_ids))


def _mapping(item: dict) -> dict:
    if not isinstance(item, dict):
        raise ValueError("expected a profile object")
    return item


def _sequence(item: list | tuple) -> list | tuple:
    if not isinstance(item, (list, tuple)):
        raise ValueError("expected a profile array")
    return item


def _read_entry(cls, item: dict):
    data = _mapping(item).copy()
    parameter_fields = {
        Room: ("initial_air", "initial_floor"), RoomLink: ("coupling",), PipeSegment: ("length",),
        ValveGroup: ("travel_seconds", "useful_opening"), Pump: ("period_seconds", "pulse_seconds"),
    }
    for key in parameter_fields.get(cls, ()):
        if data.get(key) is not None:
            data[key] = Parameter(**_mapping(data[key]))
    if cls is Zone:
        data["rooms"] = tuple(_sequence(data["rooms"]))
    if cls is Circuit:
        data["path"] = tuple(_read_entry(PipeSegment, segment) for segment in _sequence(data["path"]))
    return cls(**data)


def _json_data(item):
    if is_dataclass(item):
        return {key.name: _json_data(getattr(item, key.name)) for key in fields(item)}
    if isinstance(item, tuple):
        return [_json_data(value) for value in item]
    return item


def _number(value: float) -> float:
    if type(value) not in (int, float) or not isfinite(value):
        raise ValueError("expected a finite number")
    return value


def _identifier(value: str, kind: str) -> None:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"invalid {kind}")


def _unique(values, kind: str) -> None:
    seen = set()
    for key in values:
        _identifier(key, kind)
        if key in seen:
            raise ValueError(f"duplicate {kind}")
        seen.add(key)


def _index(entries) -> dict:
    _unique((entry.id for entry in entries), "logical ID")
    return {entry.id: entry for entry in entries}


def _sensor_ref(key: str | None, kind: str, sensors: dict) -> None:
    if key is not None and (key not in sensors or sensors[key].kind != kind):
        raise ValueError(f"unknown sensor or wrong sensor type for {kind}")


def _parameter_value(parameter: Parameter | None, unit: str, minimum: float | None = None) -> float | None:
    if parameter is None:
        return None
    if parameter.unit != unit:
        raise ValueError(f"expected parameter unit {unit}")
    if minimum is not None and parameter.lower is not None and parameter.lower < minimum:
        raise ValueError(f"parameter must be at least {minimum} {unit}")
    return parameter.value


def _fixed(value: float, unit: str) -> Parameter:
    return Parameter(value, unit, "synthetic fixture", "fixed", value, value, "2026-01-05")


def synthetic_profile(name: str) -> Profile:
    """Return one of three independent examples with virtual binding IDs."""
    if name not in ("single_loop", "open_rooms", "shared_valve"):
        raise ValueError("unknown synthetic profile")
    rooms = [Room("main", "air_main", "window_main", _fixed(19.5, "degC"), _fixed(20.3, "degC"))]
    zones = [Zone("zone_main", ("main",), 20.0, 0.5, 0.3)]
    sensors = [Sensor("air_main", "room_temperature", "virtual:air-main"),
               Sensor("window_main", "window_contact", "virtual:window-main")]
    pumps = (Pump("pump", "binary_pump", "virtual:pump", _fixed(1800, "s"), _fixed(900, "s")),)
    groups = [ValveGroup("valve_main", "pump", "binary_valve", "virtual:valve-main", _fixed(180, "s"), _fixed(0.25, "1"))]
    circuits = [Circuit("loop_main", "zone_main", "hydronic_floor", "pump", "valve_main", (PipeSegment("main"),))]
    links = []
    if name == "open_rooms":
        rooms.append(Room("neighbor", "air_neighbor", None, _fixed(19.2, "degC"), _fixed(19.6, "degC")))
        zones.append(Zone("zone_neighbor", ("neighbor",), 20.0, 0.5, 0.3))
        sensors.append(Sensor("air_neighbor", "room_temperature", "virtual:air-neighbor"))
        links.append(RoomLink("main", "neighbor", "open", _fixed(0.12, "1/h")))
        groups.append(ValveGroup("valve_neighbor", "pump", "binary_valve", "virtual:valve-neighbor",
                                 _fixed(180, "s"), _fixed(0.25, "1")))
        circuits.append(Circuit("loop_neighbor", "zone_neighbor", "hydronic_floor", "pump", "valve_neighbor",
                                (PipeSegment("main"), PipeSegment("neighbor"))))
    if name == "shared_valve":
        rooms.append(Room("neighbor", None))
        zones.append(Zone("zone_neighbor", ("neighbor",), 22.0, 0.5, 0.3))
        links.append(RoomLink("main", "neighbor", "open"))
        sensors.append(Sensor("supply", "supply_temperature", "virtual:shared-supply"))
        main_length = Parameter(38, "m", "synthetic estimate", "estimated", 34, 42, "2026-01-05")
        unknown_length = Parameter(None, "m", "synthetic fixture", "unknown")
        circuits[0] = Circuit("loop_main", "zone_main", "hydronic_floor", "pump", "valve_main",
                              (PipeSegment("main", main_length),), "supply")
        circuits.append(Circuit("loop_neighbor", "zone_neighbor", "hydronic_radiator", "pump", "valve_main",
                                (PipeSegment("main", unknown_length), PipeSegment("neighbor")), "supply"))
    profile = Profile(1, name, tuple(rooms), tuple(zones), tuple(sensors), tuple(links), tuple(circuits), tuple(groups), pumps)
    profile.validate()
    return profile
