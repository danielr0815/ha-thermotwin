"""Room geometry, directed air exchange and tracer inputs for the thermal model."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from math import fsum, isfinite

AIR_DENSITY_KG_M3 = 1.204
AIR_HEAT_CAPACITY_J_KG_K = 1005.0
OUTDOORS = "@outdoors"
DEFAULT_HEIGHT_M = 2.5


def finite(value: float, name: str, *, minimum: float | None = None, maximum: float | None = None) -> None:
    try:
        numeric = type(value) in (int, float) and isfinite(value)
    except OverflowError:
        numeric = False
    if (
        not numeric
        or (minimum is not None and value < minimum)
        or (maximum is not None and value > maximum)
    ):
        raise ValueError(f"{name} must be finite and within its bounds")


@dataclass(frozen=True)
class RoomVolume:
    m3: float | None
    source: str
    uncertainty_fraction: float | None

    @classmethod
    def from_geometry(
        cls, *, volume_m3: float | None = None, area_m2: float | None = None, height_m: float | None = None,
    ) -> RoomVolume:
        for name, value in (("volume_m3", volume_m3), ("area_m2", area_m2), ("height_m", height_m)):
            if value is not None:
                finite(value, name, minimum=0.01)
        if volume_m3 is not None:
            return cls(volume_m3, "entered_volume", 0.1)
        if area_m2 is None:
            return cls(None, "missing_geometry", None)
        if height_m is None:
            return cls(area_m2 * DEFAULT_HEIGHT_M, "assumed_height_2.5_m", 0.35)
        return cls(area_m2 * height_m, "area_times_height", 0.15)

    def __post_init__(self) -> None:
        if self.m3 is None:
            if self.uncertainty_fraction is not None:
                raise ValueError("unavailable volume has no quantitative uncertainty")
            return
        finite(self.m3, "volume_m3", minimum=0.01)
        finite(self.uncertainty_fraction, "volume uncertainty", minimum=0, maximum=1)
        if self.source == "assumed_height_2.5_m" and self.uncertainty_fraction < 0.25:
            raise ValueError("assumed height requires broad uncertainty")


@dataclass(frozen=True)
class RoomLink:
    room_a: str
    room_b: str
    link_type: str = "wall"
    adjacency: str = "connected"
    thermal_conductance_w_k: float = 0.0
    open_exchange_kg_s: float = 0.0
    open_probability: float = 0.7
    source: str = "entered"
    uncertainty_fraction: float = 0.25
    empirical_air_conductance_w_k: float = 0.0

    def __post_init__(self) -> None:
        if self.room_a == self.room_b or self.link_type not in {"wall", "door", "open"}:
            raise ValueError("invalid room link")
        if self.adjacency not in {"connected", "not_connected", "unknown"}:
            raise ValueError("invalid adjacency")
        finite(self.thermal_conductance_w_k, "thermal conductance", minimum=0)
        finite(self.open_exchange_kg_s, "air exchange", minimum=0)
        finite(self.open_probability, "open probability", minimum=0, maximum=1)
        finite(self.uncertainty_fraction, "link uncertainty", minimum=0, maximum=1)
        finite(self.empirical_air_conductance_w_k, "empirical air conductance", minimum=0)
        if self.adjacency != "connected" and (
            self.thermal_conductance_w_k or self.open_exchange_kg_s or self.empirical_air_conductance_w_k
        ):
            raise ValueError("only a connected link may declare coupling")
        if self.link_type == "wall" and (self.open_exchange_kg_s or self.empirical_air_conductance_w_k):
            raise ValueError("a wall cannot supply a door air exchange")

    @property
    def key(self) -> tuple[str, str]:
        return tuple(sorted((self.room_a, self.room_b)))


@dataclass(frozen=True)
class AirFlow:
    source: str
    target: str
    kg_s: float

    def __post_init__(self) -> None:
        if self.source == self.target:
            raise ValueError("an air flow requires distinct nodes")
        finite(self.kg_s, "air mass flow", minimum=0)


def mass_residuals(flows: tuple[AirFlow, ...], rooms: tuple[str, ...]) -> dict[str, float]:
    """Net inflow in kg/s at each room and at the exterior boundary."""
    terms = {node: [] for node in (*rooms, OUTDOORS)}
    for flow in flows:
        if flow.source not in terms or flow.target not in terms:
            raise ValueError("air flow references an unknown node")
        terms[flow.target].append(flow.kg_s)
        terms[flow.source].append(-flow.kg_s)
    residuals = {node: fsum(values) for node, values in terms.items()}
    for node, values in terms.items():
        tolerance = fsum(abs(value) for value in values) * 1e-12
        if abs(residuals[node]) > tolerance:
            raise ValueError(f"unbalanced airflow at {node}")
    return residuals


def air_components(rooms: tuple[str, ...], flows: tuple[AirFlow, ...]) -> list[set[str]]:
    """Exterior air is a prescribed boundary and never connects indoor components."""
    neighbors = defaultdict(set)
    for flow in flows:
        if flow.kg_s and OUTDOORS not in (flow.source, flow.target):
            neighbors[flow.source].add(flow.target)
            neighbors[flow.target].add(flow.source)
    components = []
    remaining = set(rooms)
    while remaining:
        component = {remaining.pop()}
        queue = list(component)
        while queue:
            connected = neighbors[queue.pop()] & remaining
            remaining -= connected
            component.update(connected)
            queue.extend(connected)
        components.append(component)
    return components


@dataclass(frozen=True)
class AirNetwork:
    flows: tuple[AirFlow, ...]
    confirmed_paths: tuple[tuple[str, ...], ...]
    possible_paths: tuple[tuple[str, ...], ...]
    unsensed_doors: tuple[tuple[str, str], ...]
    unknown_adjacency: tuple[tuple[str, str], ...]
    open_fractions: dict[tuple[str, str], float]


def resolve_network(
    links: tuple[RoomLink, ...],
    doors_open: Mapping[tuple[str, str], bool],
    windows_open: Mapping[str, bool],
    prescribed_flows: tuple[AirFlow, ...],
) -> AirNetwork:
    adjacency = defaultdict(dict)
    flows = list(prescribed_flows)
    unsensed, unknown = [], []
    fractions = {}
    for link in links:
        if link.adjacency == "unknown":
            unknown.append(link.key)
        if link.adjacency != "connected" or link.link_type == "wall":
            continue
        fraction = 1.0
        certain = True
        if link.link_type == "door":
            if link.key in doors_open:
                fraction = float(doors_open[link.key])
            else:
                certain = False
                fraction = link.open_probability
                unsensed.append(link.key)
        if fraction > 0:
            fractions[link.key] = fraction
            adjacency[link.room_a][link.room_b] = certain
            adjacency[link.room_b][link.room_a] = certain
            if link.open_exchange_kg_s:
                exchange = fraction * link.open_exchange_kg_s
                flows.extend((AirFlow(link.room_a, link.room_b, exchange), AirFlow(link.room_b, link.room_a, exchange)))

    # Explicit inter-room advection must also have an open or possible air path.
    for flow in prescribed_flows:
        if (flow.kg_s and OUTDOORS not in (flow.source, flow.target)
                and not adjacency[flow.source].get(flow.target, False)):
            raise ValueError("directed airflow requires a confirmed open air link")
        if flow.kg_s and OUTDOORS in (flow.source, flow.target):
            room = flow.target if flow.source == OUTDOORS else flow.source
            if not windows_open.get(room, False):
                raise ValueError("outdoor airflow requires a confirmed open window in the model")

    confirmed, possible = [], []
    open_rooms = {room for room, opened in windows_open.items() if opened}
    remaining = set(adjacency)
    while remaining:
        seed = min(remaining)
        candidates = reachable(adjacency, seed, confirmed=False)
        remaining -= candidates
        if len(candidates & open_rooms) < 2:
            continue
        possible.append(tuple(sorted(candidates)))
        unresolved = set(candidates)
        while unresolved:
            matched = reachable(adjacency, min(unresolved), confirmed=True)
            unresolved -= matched
            if len(matched & open_rooms) >= 2:
                confirmed.append(tuple(sorted(matched)))
    return AirNetwork(tuple(flows), tuple(confirmed), tuple(possible), tuple(unsensed), tuple(unknown), fractions)


def reachable(adjacency: dict, seed: str, *, confirmed: bool) -> set[str]:
    seen = {seed}
    queue = [seed]
    while queue:
        for neighbor, certain in adjacency[queue.pop()].items():
            if neighbor not in seen and (certain or not confirmed):
                seen.add(neighbor)
                queue.append(neighbor)
    return seen
