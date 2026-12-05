"""Optional versioned M4 room geometry and topology for virtual estimation."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass, fields, replace

from .thermal_air import OUTDOORS, RoomLink, RoomVolume, air_components, finite, mass_residuals, resolve_network
from .thermal_model import ThermalDisturbances, ThermalModel, default_model

SITE_SCHEMA_VERSION = 1

_ROOM_FIELDS = {"volume_m3", "area_m2", "height_m", "volume_uncertainty_fraction"}
_LINK_NUMBERS = {
    "thermal_conductance_w_k": 1_000_000,
    "empirical_air_conductance_w_k": 1_000_000,
    "open_exchange_kg_s": 1_000,
    "open_probability": 1,
    "uncertainty_fraction": 1,
}
_LINK_FIELDS = {"room_a", "room_b", "link_type", "adjacency", "source", *_LINK_NUMBERS}
_SCENARIO_FIELDS = {"schema_version", "window_open", "doors_open", "air_flows",
                    "outdoor_c", "pressure_or_wind_known"}


@dataclass(frozen=True)
class _Geometry:
    room_id: str
    volume_m3: float | None = None
    area_m2: float | None = None
    height_m: float | None = None
    volume_uncertainty_fraction: float | None = None

    def volume(self) -> RoomVolume:
        resolved = RoomVolume.from_geometry(
            volume_m3=self.volume_m3, area_m2=self.area_m2, height_m=self.height_m,
        )
        if self.volume_uncertainty_fraction is not None:
            return replace(resolved, uncertainty_fraction=self.volume_uncertainty_fraction)
        return resolved


@dataclass(frozen=True)
class _SiteModel(ThermalModel):
    entered_geometry: tuple[_Geometry, ...] = ()
    site_profile_version: int = SITE_SCHEMA_VERSION

    def describe(self) -> dict:
        description = super().describe()
        description.update(
            site_profile_version=self.site_profile_version,
            site_geometry={
                geometry.room_id: {key: value for key, value in asdict(geometry).items()
                                   if key != "room_id" and value is not None}
                for geometry in self.entered_geometry
            },
        )
        return description


def _object(raw, fields: set[str], what: str) -> Mapping:
    if not isinstance(raw, Mapping):
        raise ValueError(f"{what} must be a JSON object")
    if raw.keys() - fields:
        raise ValueError(f"{what} contains an unsupported field")
    return raw


def _check_version(raw: Mapping) -> None:
    version = raw.get("schema_version")
    if type(version) is not int or version != SITE_SCHEMA_VERSION:
        raise ValueError("M4 site schema_version must be 1")


def _number(value, name: str, minimum: float, maximum: float) -> float:
    finite(value, name, minimum=minimum, maximum=maximum)
    return float(value)


def _geometry_config(room_id: str, raw) -> _Geometry:
    data = _object(raw, _ROOM_FIELDS, f"geometry for room {room_id}")
    if ("volume_m3" in data) == ("area_m2" in data):
        raise ValueError(f"{room_id} requires either volume_m3 or area_m2")
    if "height_m" in data and "area_m2" not in data:
        raise ValueError(f"{room_id} height_m requires area_m2")
    values = {key: _number(value, key, .01, 1_000_000) for key, value in data.items()
              if key != "volume_uncertainty_fraction"}
    if "volume_uncertainty_fraction" in data:
        values["volume_uncertainty_fraction"] = _number(
            data["volume_uncertainty_fraction"], "volume_uncertainty_fraction", .01, 1,
        )
    return _Geometry(room_id, **values)


def _room_link(raw, room_ids: set[str]) -> RoomLink:
    data = _object(raw, _LINK_FIELDS, "room link")
    room_a, room_b = data.get("room_a"), data.get("room_b")
    if any(not isinstance(room, str) or room not in room_ids for room in (room_a, room_b)):
        raise ValueError("room link references an unknown M1 room")
    link_type = data.get("link_type", "wall")
    adjacency = data.get("adjacency", "connected")
    if not isinstance(link_type, str) or not isinstance(adjacency, str):
        raise ValueError("room link type and adjacency must be text")
    if "open_probability" in data and (link_type != "door" or adjacency != "connected"):
        raise ValueError("open_probability requires a connected door")
    source = data.get("source", "site_profile_prior")
    if not isinstance(source, str) or not source.strip() or len(source) > 160:
        raise ValueError("room link source requires a nonempty label of at most 160 characters")
    values = {key: _number(data[key], key, 0, maximum) for key, maximum in _LINK_NUMBERS.items() if key in data}
    room_a, room_b = sorted((room_a, room_b))
    return RoomLink(room_a, room_b, link_type, adjacency, source=source.strip(), **values)


def build_site_model(configuration: Mapping, profile: Mapping | None = None) -> ThermalModel:
    """Apply the optional site profile to the current validated M1 configuration.

    Geometry and empirical links remain explicit priors. Temperature limits, sensors,
    comfort zones, floors and heating circuits come from the M1 IDs and settings.
    """
    base = default_model(configuration)
    if profile is None:
        return base
    raw = _object(profile, {"schema_version", "rooms", "links"}, "M4 site profile")
    if not raw:
        return base
    _check_version(raw)
    room_ids = set(base.room_ids)
    rooms = _object(raw.get("rooms", {}), room_ids, "site rooms")
    if not isinstance(links := raw.get("links", []), list):
        raise ValueError("site links must be a JSON array")
    if not rooms and not links:
        return base
    geometry = tuple(_geometry_config(room_id, data) for room_id, data in sorted(rooms.items()))
    volumes = {entry.room_id: entry.volume() for entry in geometry}
    links = tuple(sorted((_room_link(link, room_ids) for link in links), key=lambda link: link.key))
    parameters = {entry.name: getattr(base, entry.name) for entry in fields(ThermalModel)}
    parameters.update(
        rooms=tuple(replace(room, volume=volumes.get(room.id, room.volume)) for room in base.rooms),
        links=links,
    )
    return _SiteModel(**parameters, entered_geometry=geometry)


def build_site_air_scenario(model: ThermalModel, scenario: Mapping) -> ThermalDisturbances:
    """Validate a standalone synthetic flow scenario with the solver's air graph.

    A scenario is a replay input, separate from the persisted site profile. Exterior
    flows require explicit forcing, confirmed openings and an outdoor temperature.
    Values are declared synthetic conditions throughout.
    """
    raw = _object(scenario, _SCENARIO_FIELDS, "synthetic air scenario")
    _check_version(raw)
    room_ids = set(model.room_ids)
    _object(raw.get("window_open", {}), room_ids, "scenario window states")
    for field in ("doors_open", "air_flows"):
        if not isinstance(raw.get(field, []), list):
            raise ValueError(f"{field} must be a JSON array")
    for door in raw.get("doors_open", []):
        _object(door, {"room_a", "room_b", "open"}, "scenario door state")
        if any(not isinstance(door.get(key), str) or door[key] not in room_ids for key in ("room_a", "room_b")):
            raise ValueError("scenario door references an unknown M1 room")
    for flow in raw.get("air_flows", []):
        _object(flow, {"source", "target", "kg_s"}, "scenario airflow")
        if any(not isinstance(flow.get(key), str) or flow[key] not in room_ids | {OUTDOORS}
               for key in ("source", "target")):
            raise ValueError("scenario airflow references an unknown node")
        _number(flow.get("kg_s"), "scenario mass flow", 0, 1000)
    try:
        # Convert the existing disturbance JSON contract; no separate solver input type.
        inputs = ThermalDisturbances.from_dict({key: value for key, value in raw.items() if key != "schema_version"})
    except (TypeError, KeyError) as error:
        raise ValueError("invalid or incomplete synthetic air scenario") from error
    doors = {link.key for link in model.links if link.link_type == "door" and link.adjacency == "connected"}
    if inputs.doors_open.keys() - doors:
        raise ValueError("scenario door references an unknown connected door or unsorted endpoints")
    edges = [flow for flow in inputs.air_flows if flow.kg_s > 0]
    if any(OUTDOORS in (flow.source, flow.target) for flow in edges) and (
        not inputs.pressure_or_wind_known or inputs.outdoor_c is None
    ):
        raise ValueError("exterior scenario flow requires a stated pressure or wind condition and outdoor temperature")
    participating = {room for flow in edges for room in (flow.source, flow.target)} - {OUTDOORS}
    network = resolve_network(model.links, inputs.doors_open, inputs.window_open, inputs.air_flows)
    mass_residuals(network.flows, model.room_ids)
    geometry = {room.id for room in model.rooms if room.volume.m3 is not None}
    for component in air_components(model.room_ids, network.flows):
        if component & participating and component - geometry:
            raise ValueError("synthetic airflow requires known volume throughout the participating air component")
    return inputs
