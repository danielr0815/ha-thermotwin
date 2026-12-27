"""Pure virtual thermal state, disturbances, observation and event propagation."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field, replace
from functools import cached_property
from hashlib import sha256
from json import dumps
from math import ceil, fsum, hypot

from .thermal_air import (
    AIR_DENSITY_KG_M3,
    AIR_HEAT_CAPACITY_J_KG_K,
    OUTDOORS,
    AirFlow,
    RoomLink,
    RoomVolume,
    air_components,
    finite,
    mass_residuals,
    resolve_network,
)
from .thermal_solver import LinearBalance
from .thermal_water import HeatingCircuit, NaturalCirculation, ThermalControls, allocate_flows, pipe_step, route_temperature

SUPPLY_SETTLING_S = 600.0
MODEL_SCHEMA = "m4-thermal-1"


def _revision_json(value) -> str:
    def normalize(item):
        if type(item) in (int, float):
            return float(item or 0)
        if isinstance(item, dict):
            return {key: normalize(entry) for key, entry in item.items()}
        if isinstance(item, (list, tuple)):
            return [normalize(entry) for entry in item]
        return item

    return dumps(normalize(value), sort_keys=True, separators=(",", ":"), allow_nan=False)


@dataclass(frozen=True)
class SolarGain:
    orientation: str
    glass_area_m2: float
    shading_fraction: float
    transmission_fraction: float = 0.5

    def __post_init__(self) -> None:
        if not self.orientation:
            raise ValueError("solar gain requires a window orientation")
        finite(self.glass_area_m2, "glass area", minimum=0)
        finite(self.shading_fraction, "shading", minimum=0, maximum=1)
        finite(self.transmission_fraction, "solar transmission", minimum=0, maximum=1)


@dataclass(frozen=True)
class RoomThermal:
    id: str
    air_capacity_j_k: float = 120_000
    mass_capacity_j_k: float = 360_000
    mass_conductance_w_k: float = 8.0
    outdoor_conductance_w_k: float = 1.0
    window_conductance_w_k: float = 12.0
    volume: RoomVolume = field(default_factory=lambda: RoomVolume.from_geometry())
    solar: SolarGain | None = None
    empirical_solar_w: float = 12.0
    upper_c: float | None = None
    zone_id: str | None = None
    sensor: str | None = None

    def __post_init__(self) -> None:
        if not self.id or self.id == OUTDOORS:
            raise ValueError("invalid room ID")
        finite(self.air_capacity_j_k, "air capacity", minimum=1e-6)
        finite(self.mass_capacity_j_k, "mass capacity", minimum=1e-6)
        for value in (self.mass_conductance_w_k, self.outdoor_conductance_w_k, self.window_conductance_w_k,
                      self.empirical_solar_w):
            finite(value, "room conductance or solar gain", minimum=0)
        if self.upper_c is not None:
            finite(self.upper_c, "room upper limit")


@dataclass(frozen=True)
class FloorThermal:
    id: str
    room_id: str
    capacity_j_k: float = 240_000
    conductance_w_k: float = 16.0

    def __post_init__(self) -> None:
        if not self.id or not self.room_id:
            raise ValueError("floor requires an ID and room")
        finite(self.capacity_j_k, "floor capacity", minimum=1e-6)
        finite(self.conductance_w_k, "floor conductance", minimum=0)


@dataclass(frozen=True)
class ThermalBoundary:
    room_id: str
    kind: str
    conductance_w_k: float
    assumed_c: float
    uncertainty_k: float
    floor_id: str | None = None
    observation_id: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in {"ground", "adjacent", "unheated", "outdoor"}:
            raise ValueError("unknown thermal boundary kind")
        finite(self.conductance_w_k, "boundary conductance", minimum=0)
        finite(self.assumed_c, "assumed boundary temperature")
        finite(self.uncertainty_k, "boundary uncertainty", minimum=0)
        if self.kind != "outdoor" and self.uncertainty_k == 0:
            raise ValueError("an assumed boundary requires uncertainty")


@dataclass(frozen=True)
class ThermalDisturbances:
    outdoor_c: float | None = None
    supply_c: float | None = None
    ambient_c: float | None = None
    window_open: Mapping[str, bool] = field(default_factory=dict)
    supply_setpoint_c: float | None = None
    input_uncertainty_k: float = 0.0
    boundary_c: Mapping[str, float] = field(default_factory=dict)
    doors_open: Mapping[tuple[str, str], bool] = field(default_factory=dict)
    air_flows: tuple[AirFlow, ...] = ()
    pressure_or_wind_known: bool = False
    irradiance_w_m2: Mapping[str, float] = field(default_factory=dict)
    solar_phase: float | None = None
    outdoor_co2_ppm: float | None = None
    outdoor_humidity_g_m3: float | None = None
    co2_source_m3_s: Mapping[str, float] = field(default_factory=dict)
    humidity_source_g_s: Mapping[str, float] = field(default_factory=dict)
    internal_gain_w: Mapping[str, float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for value in (self.outdoor_c, self.supply_c, self.ambient_c, self.supply_setpoint_c, *self.boundary_c.values()):
            if value is not None:
                finite(value, "disturbance temperature", minimum=-100, maximum=150)
        for state in (*self.window_open.values(), *self.doors_open.values(), self.pressure_or_wind_known):
            if type(state) is not bool:
                raise ValueError("observed window, door and pressure inputs must be boolean")
        finite(self.input_uncertainty_k, "input uncertainty", minimum=0)
        for value in self.irradiance_w_m2.values():
            finite(value, "irradiance", minimum=0, maximum=2000)
        if self.solar_phase is not None:
            finite(self.solar_phase, "empirical solar phase", minimum=0, maximum=1)
        if self.outdoor_co2_ppm is not None:
            finite(self.outdoor_co2_ppm, "outside CO2 concentration", minimum=0, maximum=1_000_000)
        if self.outdoor_humidity_g_m3 is not None:
            finite(self.outdoor_humidity_g_m3, "outside absolute humidity", minimum=0)
        for mapping, maximum in ((self.co2_source_m3_s, 0.01), (self.humidity_source_g_s, 1.0)):
            for rate in mapping.values():
                finite(rate, "tracer source", minimum=0, maximum=maximum)
        for gain in self.internal_gain_w.values():
            finite(gain, "internal thermal gain", minimum=0, maximum=20_000)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["doors_open"] = [
            {"room_a": a, "room_b": b, "open": opened} for (a, b), opened in sorted(self.doors_open.items())
        ]
        data["air_flows"] = [asdict(flow) for flow in self.air_flows]
        return data

    @classmethod
    def from_dict(cls, data: Mapping) -> ThermalDisturbances:
        raw = dict(data)
        entries = raw.pop("doors_open", ())
        if isinstance(entries, Mapping) and entries:
            raise ValueError("persisted doors must be endpoint records")
        raw["doors_open"] = {(row["room_a"], row["room_b"]): row["open"] for row in entries}
        if len(raw["doors_open"]) != len(entries):
            raise ValueError("duplicate persisted door input")
        raw["air_flows"] = tuple(AirFlow(**row) for row in raw.get("air_flows", ()))
        return cls(**raw)


@dataclass(frozen=True)
class ThermalEvent:
    offset_s: float
    controls: ThermalControls | None = None
    disturbances: ThermalDisturbances | None = None


@dataclass(frozen=True)
class ThermalState:
    air_c: Mapping[str, float]
    floor_c: Mapping[str, float]
    floors_c: Mapping[str, float]
    mass_c: Mapping[str, float]
    pipe_c: Mapping[str, float]
    return_c: Mapping[str, float]
    co2_ppm: Mapping[str, float] = field(default_factory=dict)
    humidity_g_m3: Mapping[str, float] = field(default_factory=dict)
    last_supply_c: float | None = None
    last_supply_setpoint_c: float | None = None
    model_version: str = ""
    topology_revision: str = ""
    supply_uncertain_remaining_s: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Mapping) -> ThermalState:
        fields = dict(data)
        for field_name in ("air_c", "floor_c", "floors_c", "mass_c", "pipe_c",
                           "return_c", "co2_ppm", "humidity_g_m3"):
            if field_name in fields:
                fields[field_name] = dict(fields[field_name])
        return cls(**fields)


@dataclass(frozen=True)
class ThermalObservation:
    air_c: Mapping[str, float]
    floor_c: Mapping[str, float]
    return_c: Mapping[str, float]
    measurement_uncertainty_k: float
    return_uncertainty_k: Mapping[str, float]


@dataclass(frozen=True)
class ThermalDiagnostics:
    steps: int
    max_step_s: float
    event_offsets_s: tuple[float, ...]
    process_uncertainty_k: float
    input_assumptions: tuple[str, ...]
    supply_source: str
    replanning_required: bool
    energy_scale_source: str | None
    heat_input_j: dict[str, float] | None
    floor_heat_j: dict[str, float] | None
    other_heat_j: dict[str, float] | None
    effective_flow: dict[str, float]
    air_mass_residual_kg_s: dict[str, float]
    thermal_balance_residual_w: float | None
    thermal_balance_residual_model_units: float
    quantitative_air_rooms: tuple[str, ...]
    quantitative_co2_rooms: tuple[str, ...]
    quantitative_humidity_rooms: tuple[str, ...]
    ventilation_paths: tuple[tuple[str, ...], ...]
    duration_s: float
    flow_source: str
    flow_uncertainty_fraction: float
    floor_heating_effect_k: dict[str, float]
    confirmed_ventilation_paths: tuple[tuple[str, ...], ...]
    quantitative_exterior_air_rooms: tuple[str, ...]
    thermal_balance_residual_by_node: dict[str, float]
    net_boundary_heat_j: float | None
    supply_uncertain_remaining_s: float
    measured_supply_c: float | None = None
    manual_supply_setpoint_c: float | None = None
    modeled_supply_c: float | None = None
    unsensed_door_probabilities: tuple[tuple[str, str, float], ...] = ()
    flow_boundary: str = "modeled_secondary"
    circulation_evidence: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class ThermalResult:
    state: ThermalState
    diagnostics: ThermalDiagnostics


@dataclass(frozen=True)
class EnergyCalibration:
    source: str
    measurement_boundary: str
    interval_s: float
    circuit_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.source.strip() or self.measurement_boundary not in {"space_thermal_balance", "hydronic_input"}:
            raise ValueError("energy calibration requires an identified thermal measurement boundary")
        finite(self.interval_s, "calibration interval", minimum=1)
        if len(set(self.circuit_ids)) != len(self.circuit_ids):
            raise ValueError("duplicate calibrated circuit")


@dataclass
class _Interval:
    balance: LinearBalance
    load: list[float]
    flow: dict[str, float]
    supply_c: float | None
    ambient_c: float | None
    air_flows: tuple[AirFlow, ...]
    air_residuals: dict[str, float]
    quantitative_air_rooms: set[str]
    ventilation_paths: tuple[tuple[str, ...], ...]
    confirmed_ventilation_paths: tuple[tuple[str, ...], ...]
    outdoor_air_rooms: set[str]
    flags: set[str]
    uncertainty_k: float
    supply_source: str
    replan: bool
    unsensed_door_probabilities: tuple[tuple[str, str, float], ...]
    flow_source: str
    flow_boundary: str
    flow_uncertainty_fraction: float
    circulation_evidence: str | None


def _temperature_offsets(
    values: Mapping[str, Mapping[str, float]], noise_k: Mapping[str, float],
) -> dict[str, dict[str, float]]:
    allowed = {f"{kind}:{node}" for kind, temperatures in values.items() for node in temperatures}
    if noise_k.keys() - allowed:
        raise ValueError("temperature noise references an unknown node")
    for offset in noise_k.values():
        finite(offset, "temperature noise offset")
    return {
        kind: {node: temperature + noise_k[f"{kind}:{node}"] if f"{kind}:{node}" in noise_k else temperature
               for node, temperature in temperatures.items()}
        for kind, temperatures in values.items()
    }


@dataclass(frozen=True)
class ThermalModel:
    rooms: tuple[RoomThermal, ...]
    floors: tuple[FloorThermal, ...]
    circuits: tuple[HeatingCircuit, ...] = ()
    links: tuple[RoomLink, ...] = ()
    boundaries: tuple[ThermalBoundary, ...] = ()
    energy_anchor: str | None = None
    pump_capacity: float = 1.0
    cross_loss_w_k: float = 18.0
    process_uncertainty_k: float = 0.25
    measurement_uncertainty_k: float = 0.2
    energy_calibration: EnergyCalibration | None = None
    heat_multiplier: float = 1.0
    loss_multiplier: float = 1.0

    def __post_init__(self) -> None:
        rooms, floors = set(self.room_ids), {floor.id for floor in self.floors}
        if not rooms or len(rooms) != len(self.rooms) or len(floors) != len(self.floors):
            raise ValueError("model requires distinct rooms and floors")
        if len({circuit.id for circuit in self.circuits}) != len(self.circuits):
            raise ValueError("duplicate heating circuit")
        if any(floor.room_id not in rooms for floor in self.floors):
            raise ValueError("floor references an unknown room")
        for circuit in self.circuits:
            if any(floor_id not in floors for floor_id, _ in circuit.floor_shares):
                raise ValueError("circuit references an unknown floor")
            if circuit.room_id is not None and circuit.room_id not in rooms:
                raise ValueError("circuit references an unknown room")
            if not any(share > 0 for _, share in circuit.floor_shares):
                raise ValueError("circuit requires a positive floor share")
        if len({link.key for link in self.links}) != len(self.links):
            raise ValueError("duplicate room link")
        for link in self.links:
            if not set(link.key) <= rooms:
                raise ValueError("link references an unknown room")
        floor_rooms = {floor.id: floor.room_id for floor in self.floors}
        for boundary in self.boundaries:
            if boundary.room_id not in rooms or (
                boundary.floor_id is not None and floor_rooms.get(boundary.floor_id) != boundary.room_id
            ):
                raise ValueError("thermal boundary references an unknown room or floor")
        finite(self.pump_capacity, "pump capacity", minimum=0, maximum=1)
        finite(self.cross_loss_w_k, "empirical cross-ventilation loss", minimum=0)
        finite(self.process_uncertainty_k, "process uncertainty", minimum=0)
        finite(self.measurement_uncertainty_k, "measurement uncertainty", minimum=0)
        finite(self.heat_multiplier, "heat multiplier", minimum=0)
        finite(self.loss_multiplier, "loss multiplier", minimum=0)
        if self.energy_anchor is not None or self.energy_calibration is not None:
            if (
                self.energy_calibration is None or self.energy_anchor != self.energy_calibration.source
                or set(self.energy_calibration.circuit_ids) != set(self.circuit_ids)
                or (self.circuits and self.energy_calibration.measurement_boundary != "hydronic_input")
            ):
                raise ValueError("absolute energy requires a matching calibration and complete circuit allocation")

    @property
    def room_ids(self) -> tuple[str, ...]:
        return tuple(room.id for room in self.rooms)

    @cached_property
    def model_revision(self) -> str:
        parameters = asdict(self)
        for key in ("rooms", "floors", "circuits"):
            parameters[key] = sorted(parameters[key], key=lambda row: row["id"])
        for circuit in parameters["circuits"]:
            circuit["floor_shares"] = sorted(circuit["floor_shares"])
        for link in parameters["links"]:
            link["room_a"], link["room_b"] = sorted((link["room_a"], link["room_b"]))
        for key in ("links", "boundaries"):
            parameters[key] = sorted(parameters[key], key=_revision_json)
        if parameters["energy_calibration"]:
            parameters["energy_calibration"]["circuit_ids"] = sorted(parameters["energy_calibration"]["circuit_ids"])
        digest = sha256(_revision_json(parameters).encode()).hexdigest()
        return f"{MODEL_SCHEMA}/{digest}"

    @property
    def version(self) -> str:
        """A stable full identity for states, forecasts and persisted calibration."""
        return self.model_revision

    @cached_property
    def topology_revision(self) -> str:
        topology = (
            sorted((room.id, room.zone_id, room.sensor) for room in self.rooms),
            sorted((floor.id, floor.room_id) for floor in self.floors),
            sorted((circuit.id, circuit.room_id, circuit.valve_group, sorted(circuit.floor_shares))
                   for circuit in self.circuits),
            sorted((link.key, link.link_type, link.adjacency) for link in self.links),
            sorted(((boundary.room_id, boundary.kind, boundary.floor_id, boundary.observation_id)
                    for boundary in self.boundaries), key=_revision_json),
        )
        return sha256(_revision_json(topology).encode()).hexdigest()

    @property
    def circuit_rooms(self) -> dict[str, str]:
        floor_rooms = {floor.id: floor.room_id for floor in self.floors}
        result = {}
        for circuit in self.circuits:
            rooms = {floor_rooms[floor_id] for floor_id, share in circuit.floor_shares if share > 0}
            if circuit.room_id is not None:
                result[circuit.id] = circuit.room_id
            elif len(rooms) == 1:
                result[circuit.id] = rooms.pop()
        return result

    def describe(self) -> dict:
        """Topology and sources suitable for a virtual model snapshot."""
        capacities = {room.id: room.air_capacity_j_k for room in self.rooms}
        floor_capacities = {floor.id: floor.capacity_j_k for floor in self.floors}
        links = [asdict(link) for link in self.links]
        boundaries = [asdict(boundary) for boundary in self.boundaries]
        if not self.energy_anchor:
            for entry in links:
                for field_name in ("thermal_conductance_w_k", "empirical_air_conductance_w_k"):
                    prior = entry.pop(field_name)
                    entry[field_name.replace("_w_k", "_rate_per_hour")] = {
                        room: 3600 * prior / capacities[room] for room in (entry["room_a"], entry["room_b"])
                    }
            for entry in boundaries:
                capacity = capacities[entry["room_id"]] if entry["floor_id"] is None else floor_capacities[entry["floor_id"]]
                entry["conductance_rate_per_hour"] = 3600 * entry.pop("conductance_w_k") / capacity
        return {
            "version": self.version,
            "model_revision": self.model_revision,
            "topology_revision": self.topology_revision,
            "relative_multipliers": {"heat": self.heat_multiplier, "loss": self.loss_multiplier},
            "energy_scale": self.energy_anchor or "unanchored_model_prior",
            "energy_calibration": asdict(self.energy_calibration) if self.energy_calibration else None,
            "rooms": {
                room.id: {"volume": asdict(room.volume), "zone_id": room.zone_id,
                          "upper_c": room.upper_c, "sensor": room.sensor}
                for room in self.rooms
            },
            "floor_rooms": {floor.id: floor.room_id for floor in self.floors},
            "room_links": links,
            "unspecified_adjacency": "unknown",
            "boundaries": boundaries,
            "circuits": {
                circuit.id: {"valve_group": circuit.valve_group, "floor_shares": dict(circuit.floor_shares),
                             "room_id": self.circuit_rooms.get(circuit.id),
                             "other_losses_share": circuit.other_losses_share, "route_source": circuit.route_source,
                             "route_uncertainty_fraction": circuit.route_uncertainty_fraction}
                for circuit in self.circuits
            },
            "nominal_rates_per_hour": {
                room.id: {"outdoor_air": 3600 * room.outdoor_conductance_w_k / room.air_capacity_j_k,
                          "air_mass": 3600 * room.mass_conductance_w_k / room.air_capacity_j_k}
                for room in self.rooms
            },
            "air_density_kg_m3": AIR_DENSITY_KG_M3,
            "air_cp_j_kg_k": AIR_HEAT_CAPACITY_J_KG_K,
            "supply_settling_seconds_prior": SUPPLY_SETTLING_S,
        }

    def with_multipliers(self, *, heat: float = 1.0, loss: float = 1.0) -> ThermalModel:
        finite(heat, "heat multiplier", minimum=0)
        finite(loss, "loss multiplier", minimum=0)
        return replace(
            self,
            rooms=tuple(replace(room, outdoor_conductance_w_k=room.outdoor_conductance_w_k * loss)
                        for room in self.rooms),
            circuits=tuple(replace(circuit, heat_transfer_w_k=circuit.heat_transfer_w_k * heat)
                           for circuit in self.circuits),
            energy_anchor=self.energy_anchor if heat == loss == 1 else None,
            energy_calibration=self.energy_calibration if heat == loss == 1 else None,
            heat_multiplier=self.heat_multiplier * heat,
            loss_multiplier=self.loss_multiplier * loss,
        )

    def transfer_state(self, state: ThermalState, *, from_model: ThermalModel) -> ThermalState:
        """Seed a same-topology fit candidate from an explicitly identified model state."""
        from_model._validate_state(state)
        if from_model.topology_revision != self.topology_revision:
            raise ValueError("state transfer requires matching thermal topology")
        transferred = replace(state, model_version=self.version)
        self._validate_state(transferred)
        return transferred

    def _room_floor_means(self, floors: Mapping[str, float]) -> dict[str, float]:
        weighted = defaultdict(list)
        capacities = defaultdict(list)
        for floor in self.floors:
            weighted[floor.room_id].append(floors[floor.id] * floor.capacity_j_k)
            capacities[floor.room_id].append(floor.capacity_j_k)
        return {room: fsum(values) / fsum(capacities[room]) for room, values in weighted.items()}

    def initial_state(
        self, air_c: Mapping[str, float], floor_c: Mapping[str, float] | None = None, *,
        return_c: Mapping[str, float] | None = None,
        floor_nodes_c: Mapping[str, float] | None = None,
        mass_c: Mapping[str, float] | None = None,
        co2_ppm: Mapping[str, float] | None = None,
        humidity_g_m3: Mapping[str, float] | None = None,
    ) -> ThermalState:
        floor_c, floor_nodes_c, return_c = floor_c or {}, floor_nodes_c or {}, return_c or {}
        if set(air_c) != set(self.room_ids):
            raise ValueError("initial air temperature is required for every room")
        if set(floor_c) - set(self.room_ids) or set(floor_nodes_c) - {floor.id for floor in self.floors}:
            raise ValueError("unknown initial floor temperature reference")
        if set(return_c) - {circuit.id for circuit in self.circuits}:
            raise ValueError("unknown initial return temperature reference")
        floors = {floor.id: floor_nodes_c.get(floor.id, floor_c.get(floor.room_id, air_c[floor.room_id]))
                  for floor in self.floors}
        pipes = {circuit.id: route_temperature(circuit, floors) for circuit in self.circuits}
        state = ThermalState(dict(air_c), self._room_floor_means(floors), floors, dict(air_c) | (mass_c or {}),
                             pipes, pipes | return_c, dict(co2_ppm or {}), dict(humidity_g_m3 or {}),
                             model_version=self.version, topology_revision=self.topology_revision)
        self._validate_state(state)
        return state

    def _validate_state(self, state: ThermalState) -> None:
        if state.model_version != self.version or state.topology_revision != self.topology_revision:
            raise ValueError("thermal state model version or topology has changed")
        room_ids = set(self.room_ids)
        circuit_ids = {circuit.id for circuit in self.circuits}
        for mapping, ids in (
            (state.air_c, room_ids), (state.mass_c, room_ids),
            (state.floor_c, {floor.room_id for floor in self.floors}),
            (state.floors_c, {floor.id for floor in self.floors}),
            (state.pipe_c, circuit_ids), (state.return_c, circuit_ids),
        ):
            if set(mapping) != ids:
                raise ValueError("thermal state does not match model topology")
            for value in mapping.values():
                finite(value, "state temperature", minimum=-273.15)
        for mapping, maximum in ((state.co2_ppm, 1_000_000), (state.humidity_g_m3, None)):
            if set(mapping) - room_ids:
                raise ValueError("tracer state references an unknown room")
            for value in mapping.values():
                finite(value, "tracer concentration", minimum=0, maximum=maximum)
        for value in (state.last_supply_c, state.last_supply_setpoint_c):
            if value is not None:
                finite(value, "previous supply temperature")
        finite(state.supply_uncertain_remaining_s, "supply settling interval", minimum=0, maximum=SUPPLY_SETTLING_S)

    def with_observations(
        self, state: ThermalState, *, air_c: Mapping[str, float] | None = None,
        floor_c: Mapping[str, float] | None = None, return_c: Mapping[str, float] | None = None,
    ) -> ThermalState:
        air_c, floor_c, return_c = air_c or {}, floor_c or {}, return_c or {}
        if set(floor_c) - state.floor_c.keys():
            raise ValueError("floor reading references an unknown room")
        floors = {floor.id: state.floors_c[floor.id] + floor_c[floor.room_id] - state.floor_c[floor.room_id]
                  if floor.room_id in floor_c else state.floors_c[floor.id] for floor in self.floors}
        updated = replace(state, air_c=dict(state.air_c) | air_c, floor_c=self._room_floor_means(floors),
                          floors_c=floors, return_c=dict(state.return_c) | return_c)
        self._validate_state(updated)
        return updated

    def observation(self, state: ThermalState, *, measurement_noise_k: Mapping[str, float] | None = None) -> ThermalObservation:
        """Evaluate h(x, θ) with optional additive v at air, floor-room and return nodes."""
        self._validate_state(state)
        values = {"air": dict(state.air_c), "floor": dict(state.floor_c), "return": dict(state.return_c)}
        if measurement_noise_k:
            values = _temperature_offsets(values, measurement_noise_k)
        return ThermalObservation(values["air"], values["floor"], values["return"],
                                  self.measurement_uncertainty_k,
                                  {circuit.id: circuit.sensor.uncertainty_k for circuit in self.circuits})

    def _network(self, controls: ThermalControls, inputs: ThermalDisturbances, state: ThermalState,
                 circulation: NaturalCirculation | None = None) -> _Interval:
        n = len(self.rooms)
        room_index = {room.id: i for i, room in enumerate(self.rooms)}
        floor_index = {floor.id: 2 * n + i for i, floor in enumerate(self.floors)}
        circuit_ids = {circuit.id for circuit in self.circuits}
        if set(controls.effective_flow) - circuit_ids:
            raise ValueError("effective flow references an unknown heating circuit")
        if circulation is not None and circulation.effective_flow.keys() - circuit_ids:
            raise ValueError("natural circulation references an unknown heating circuit")
        for mapping in (inputs.window_open, inputs.co2_source_m3_s, inputs.humidity_source_g_s,
                        inputs.internal_gain_w):
            if set(mapping) - room_index.keys():
                raise ValueError("thermal disturbances reference an unknown room")
        if set(inputs.doors_open) - {link.key for link in self.links if link.link_type == "door"}:
            raise ValueError("door state requires a configured door and a sorted endpoint tuple")

        flags = set()
        uncertainty = [self.process_uncertainty_k, inputs.input_uncertainty_k]
        volumes = {room.id: room.volume for room in self.rooms}
        outdoor_flows = any(flow.kg_s and OUTDOORS in (flow.source, flow.target) for flow in inputs.air_flows)
        use_prescribed = not outdoor_flows or (inputs.pressure_or_wind_known and inputs.outdoor_c is not None)
        if not use_prescribed:
            flags.add("exterior_airflow_unsubstantiated")
            uncertainty.append(0.7)
        # Dropping only the exterior edges could leave an open indoor mass balance.
        prescribed = inputs.air_flows if use_prescribed else ()
        network = resolve_network(self.links, inputs.doors_open, inputs.window_open, prescribed)
        mass_residuals(network.flows, self.room_ids)
        if network.unsensed_doors:
            flags.add("door_open_probability")
            uncertainty.append(0.35)
        if network.unknown_adjacency:
            flags.add("unknown_room_adjacency")
            uncertainty.append(0.35)
        outdoor = inputs.outdoor_c
        if outdoor is None:
            outdoor = 13.0
            flags.add("outdoor_temperature_prior")
            uncertainty.append(0.7)

        use_air = {room for room, volume in volumes.items() if volume.m3 is not None}
        for component in air_components(self.room_ids, network.flows):
            if not component <= use_air:
                use_air -= component
        if len(use_air) != n:
            flags.add("missing_volume_empirical_temperature")
            uncertainty.append(0.5 * (n - len(use_air)) / n)
        if any(volumes[room].source == "assumed_height_2.5_m" for room in use_air):
            flags.add("volume_assumed_height_2.5_m")
            uncertainty.append(0.35)
        flows = tuple(flow for flow in network.flows if {flow.source, flow.target} - {OUTDOORS} <= use_air)
        residuals = mass_residuals(flows, self.room_ids)
        quantitative_edges = {tuple(sorted((flow.source, flow.target))) for flow in flows if flow.kg_s}
        unquantified_edges = network.open_fractions.keys() - quantitative_edges
        outdoor_nodes = {room for flow in flows if flow.kg_s and OUTDOORS in (flow.source, flow.target)
                         for room in (flow.source, flow.target) if room != OUTDOORS}
        incomplete_air = {room for pair in unquantified_edges for room in pair}
        incomplete_air.update(room for room, opened in inputs.window_open.items() if opened and room not in outdoor_nodes)
        quantitative_air_rooms = use_air.copy()
        for component in air_components(self.room_ids, flows):
            if component & incomplete_air:
                quantitative_air_rooms -= component
        if unquantified_edges:
            flags.add("unquantified_interroom_airflow")
        correlation_paths = network.possible_paths
        quantitative_components = air_components(self.room_ids, tuple(
            flow for flow in prescribed if flow in flows
        ))
        empirical_cross = {
            room for path in correlation_paths
            if not any(len(set(path) & outdoor_nodes & group) >= 2 for group in quantitative_components)
            for room in path if inputs.window_open.get(room, False)
        }
        if empirical_cross:
            flags.add("empirical_shared_ventilation")
            uncertainty.append(0.8)

        capacity = tuple(room.air_capacity_j_k for room in self.rooms)
        capacity += tuple(room.mass_capacity_j_k for room in self.rooms)
        capacity += tuple(floor.capacity_j_k for floor in self.floors)
        balance = LinearBalance(capacity)
        loads = [inputs.internal_gain_w.get(room.id, 0.0) for room in self.rooms]
        loads += [0.0] * (len(capacity) - n)
        for i, room in enumerate(self.rooms):
            balance.reciprocal(i, n + i, room.mass_conductance_w_k)
            balance.boundaries.append((i, room.outdoor_conductance_w_k, outdoor))
            if inputs.window_open.get(room.id, False) and room.id not in outdoor_nodes:
                balance.boundaries.append((i, room.window_conductance_w_k, outdoor))
                flags.add("empirical_window_temperature")
                uncertainty.append(0.3)
            if room.solar and room.solar.orientation in inputs.irradiance_w_m2:
                window = room.solar
                loads[i] += (inputs.irradiance_w_m2[window.orientation] * window.glass_area_m2
                             * (1 - window.shading_fraction) * window.transmission_fraction)
            elif room.empirical_solar_w:
                loads[i] += room.empirical_solar_w * (inputs.solar_phase or 0.0)
                flags.add("solar_daytime_weather_prior" if inputs.solar_phase is not None else "solar_unknown")
        if {"solar_unknown", "solar_daytime_weather_prior"} & flags:
            uncertainty.append(0.35)
        for path in correlation_paths:
            fallback_open = [room for room in path if room in empirical_cross]
            for room in fallback_open:
                # Allocate one common empirical conductance across the open endpoints.
                balance.boundaries.append((room_index[room], self.cross_loss_w_k / len(fallback_open), outdoor))
        for floor in self.floors:
            balance.reciprocal(floor_index[floor.id], room_index[floor.room_id], floor.conductance_w_k)
        for link in self.links:
            balance.reciprocal(room_index[link.room_a], room_index[link.room_b], link.thermal_conductance_w_k)
            if link.key in unquantified_edges and link.empirical_air_conductance_w_k:
                effective = link.empirical_air_conductance_w_k * network.open_fractions.get(link.key, 0)
                if effective:
                    flags.add("empirical_interroom_air_temperature")
                    balance.reciprocal(room_index[link.room_a], room_index[link.room_b], effective)
        for boundary in self.boundaries:
            node = floor_index[boundary.floor_id] if boundary.floor_id is not None else room_index[boundary.room_id]
            measured = inputs.boundary_c.get(
                boundary.observation_id or f"{boundary.room_id}:{boundary.kind}",
                inputs.outdoor_c if boundary.kind == "outdoor" else inputs.boundary_c.get(boundary.kind),
            )
            if measured is None and boundary.conductance_w_k:
                flags.add(f"{boundary.kind}_temperature_prior")
                uncertainty.append(boundary.uncertainty_k)
            balance.boundaries.append((node, boundary.conductance_w_k,
                                       boundary.assumed_c if measured is None else measured))
        for flow in flows:
            conductance = flow.kg_s * AIR_HEAT_CAPACITY_J_KG_K
            if flow.source == OUTDOORS:
                balance.boundaries.append((room_index[flow.target], conductance, outdoor))
            elif flow.target != OUTDOORS:
                balance.edges.append((room_index[flow.source], room_index[flow.target], conductance))

        supply = inputs.supply_c
        flow = allocate_flows(self.circuits, controls, self.pump_capacity)
        flow_source, flow_boundary = controls.source, controls.flow_boundary
        flow_uncertainty = controls.uncertainty_fraction
        circulation_evidence = None
        if not controls.pump_on and circulation is not None and any(circulation.effective_flow.values()):
            if supply is None:
                flags.add("natural_circulation_missing_measured_supply")
                uncertainty.append(1.5)
            else:
                flow.update(circulation.effective_flow)
                flow_source, flow_boundary = "observed_natural_circulation", "measured_secondary"
                flow_uncertainty = circulation.uncertainty_fraction
                circulation_evidence = circulation.evidence_reference
                flags.add("observed_natural_circulation")
                uncertainty.append(flow_uncertainty)
        source = "measured"
        if supply is None:
            supply = inputs.supply_setpoint_c
            source = "setpoint_estimate" if supply is not None else "missing"
            if controls.pump_on:
                flags.add(f"supply_{source}")
                uncertainty.append(0.8 if supply is not None else 1.5)
        setpoint_change = (inputs.supply_setpoint_c is not None
                           and (state.last_supply_setpoint_c is not None or state.last_supply_c is not None)
                           and inputs.supply_setpoint_c != state.last_supply_setpoint_c)
        measurement_jump = (inputs.supply_c is not None and state.last_supply_c is not None
                            and abs(inputs.supply_c - state.last_supply_c) >= 2.0)
        if setpoint_change:
            flags.add("manual_supply_setpoint_changed")
        if measurement_jump:
            flags.add("measured_supply_jump" if setpoint_change else "unannounced_measured_supply_jump")
        if setpoint_change or measurement_jump or state.supply_uncertain_remaining_s > 0:
            flags.add("supply_settling")
            uncertainty.append(0.8)
        if inputs.ambient_c is None and self.circuits:
            flags.add("pipe_ambient_floor_prior")
            uncertainty.append(0.2)
        if controls.pump_on:
            uncertainty.append(controls.uncertainty_fraction)
        for circuit in self.circuits:
            if circuit.route_source != "configured":
                flags.add(f"circuit_route_{circuit.route_source}")
                if flow[circuit.id] > 0:
                    uncertainty.append(circuit.route_uncertainty_fraction)
        door_probabilities = tuple(
            (*link.key, link.open_probability) for link in self.links if link.key in network.unsensed_doors
        )
        return _Interval(
            balance, loads, flow, supply,
            inputs.ambient_c, flows, residuals, quantitative_air_rooms,
            tuple(correlation_paths), network.confirmed_paths, outdoor_nodes, flags, hypot(*uncertainty),
            source, setpoint_change or measurement_jump, tuple(sorted(door_probabilities)),
            flow_source, flow_boundary, flow_uncertainty, circulation_evidence,
        )

    def _tracer_balance(
        self, concentrations: Mapping[str, float], outdoor: float | None, sources: Mapping[str, float],
        interval: _Interval, scale: float,
    ) -> tuple[tuple[str, ...], LinearBalance, list[float]]:
        use = interval.quantitative_air_rooms & concentrations.keys() & sources.keys()
        exterior_targets = {flow.target for flow in interval.air_flows if flow.source == OUTDOORS and flow.kg_s}
        for component in air_components(self.room_ids, interval.air_flows):
            if not component <= use or (outdoor is None and component & exterior_targets):
                use -= component
        nodes = tuple(room.id for room in self.rooms if room.id in use)
        index = {room: i for i, room in enumerate(nodes)}
        volumes = {room.id: room.volume.m3 for room in self.rooms}
        balance = LinearBalance(tuple(volumes[room] for room in nodes))
        for flow in interval.air_flows:
            if flow.target not in index or not flow.kg_s:
                continue
            volume_flow = flow.kg_s / AIR_DENSITY_KG_M3
            if flow.source == OUTDOORS:
                balance.boundaries.append((index[flow.target], volume_flow, outdoor))
            elif flow.source in index:
                balance.edges.append((index[flow.source], index[flow.target], volume_flow))
        return nodes, balance, [sources.get(room, 0.0) * scale for room in nodes]

    @property
    def circuit_ids(self) -> tuple[str, ...]:
        return tuple(circuit.id for circuit in self.circuits)

    def heated_rooms(self, controls: ThermalControls) -> frozenset[str]:
        flows = allocate_flows(self.circuits, controls, self.pump_capacity)
        heated_floors = {floor_id for circuit in self.circuits if flows[circuit.id] > 0
                         for floor_id, share in circuit.floor_shares if share > 0}
        return frozenset(floor.room_id for floor in self.floors if floor.id in heated_floors)

    def _water_load(
        self, interval: _Interval, previous_floors: Mapping[str, float], seconds: float,
    ) -> tuple[dict[str, float], dict[str, float], dict[str, float]]:
        routes = {circuit.id: route_temperature(circuit, previous_floors) for circuit in self.circuits}
        if interval.supply_c is None:
            empty = dict.fromkeys(routes, 0.0)
            return routes, empty, empty
        supply = interval.supply_c
        requested = {circuit.id: circuit.heat_transfer_w_k * interval.flow[circuit.id]
                     * max(0.0, supply - routes[circuit.id]) for circuit in self.circuits}
        active = [circuit for circuit in self.circuits if requested[circuit.id] > 0]
        if not active:
            return routes, requested, {circuit: heat * 1.0 for circuit, heat in requested.items()}
        requested_by_floor = defaultdict(float)
        for circuit in active:
            for floor_id, share in circuit.floor_shares:
                requested_by_floor[floor_id] += share * requested[circuit.id]
        # Constrain the combined load at a shared floor while retaining each circuit's allocation.
        maximum_factor = {
            floor.id: min(1.0, floor.capacity_j_k * max(0.0, supply - previous_floors[floor.id])
                          / (requested_by_floor[floor.id] * seconds))
            for floor in self.floors if requested_by_floor[floor.id] > 0
        }
        actual = {circuit: heat * 1.0 for circuit, heat in requested.items()}
        for circuit in active:
            actual[circuit.id] = requested[circuit.id] * min(
                maximum_factor.get(floor_id, 1.0) for floor_id, share in circuit.floor_shares if share > 0
            )
        return routes, requested, actual

    def advance(
        self, state: ThermalState, seconds: float, controls: ThermalControls, disturbances: ThermalDisturbances, *,
        events: tuple[ThermalEvent, ...] = (), max_step_s: float = 60, resolve_pipe_response: bool = True,
        process_noise_k: Mapping[str, float] | None = None,
        observed_circulation: NaturalCirculation | None = None,
    ) -> ThermalResult:
        """Advance piecewise constant inputs.

        Aggregate demand forecasts may opt out of the return-sensor time-step limit.
        Actuation validation and observation retain the detailed default.
        A separate circulation reading covers only this measured interval.
        Never store it with persistent forecast disturbances or infer future flow.
        Optional additive w is applied once to the thermal state after f(x, u, d, θ).
        """
        self._validate_state(state)
        if observed_circulation is not None and (
            not isinstance(observed_circulation, NaturalCirculation) or controls.pump_on or events
        ):
            raise ValueError("circulation evidence requires a single stationary pump-off interval")
        finite(seconds, "integration duration", minimum=0)
        finite(max_step_s, "maximum integration step", minimum=0.01, maximum=60)
        if type(resolve_pipe_response) is not bool:
            raise ValueError("resolve_pipe_response must be boolean")
        offsets = tuple(event.offset_s for event in events)
        for offset in offsets:
            finite(offset, "event offset", minimum=0, maximum=seconds)
        if tuple(sorted(set(offsets))) != offsets:
            raise ValueError("thermal events must have distinct, increasing offsets")
        if any(event.controls is None and event.disturbances is None for event in events):
            raise ValueError("thermal event must provide changed inputs")

        floor_ids = tuple(floor.id for floor in self.floors)
        room_count = len(self.rooms)
        floor_indexes = {floor.id: 2 * room_count + index for index, floor in enumerate(self.floors)}
        vector = ([state.air_c[room] for room in self.room_ids] + [state.mass_c[room] for room in self.room_ids]
                  + [state.floors_c[floor_id] for floor_id in floor_ids])
        pipe, readings = dict(state.pipe_c), dict(state.return_c)
        co2, humidity = dict(state.co2_ppm), dict(state.humidity_g_m3)
        input_j = dict.fromkeys(self.circuit_ids, 0.0)
        floor_j = dict.fromkeys(floor_ids, 0.0)
        other_j = dict.fromkeys(self.circuit_ids, 0.0)

        steps, largest_step, boundary_j = 0, 0.0, 0.0
        node_residual = [0.0] * len(vector)
        uncertainty, replan = 0.0, False
        flags: set[str] = set()
        start = 0.0
        for event in (*events, ThermalEvent(seconds)):
            interval = self._network(controls, disturbances, state, observed_circulation)
            runtime = event.offset_s - start
            # Apply an event at zero before interpreting any prior input regime.
            if runtime or event.controls is None and event.disturbances is None:
                flags.update(interval.flags)
                uncertainty = max(uncertainty, interval.uncertainty_k)
                replan = replan or interval.replan
                state = replace(state, last_supply_c=disturbances.supply_c
                                if disturbances.supply_c is not None else state.last_supply_c,
                                last_supply_setpoint_c=disturbances.supply_setpoint_c
                                if disturbances.supply_setpoint_c is not None else state.last_supply_setpoint_c,
                                supply_uncertain_remaining_s=max(
                                    0.0, (SUPPLY_SETTLING_S if interval.replan
                                          else state.supply_uncertain_remaining_s) - runtime,
                                ))
            co2_nodes, co2_balance, co2_load = self._tracer_balance(
                co2, disturbances.outdoor_co2_ppm, disturbances.co2_source_m3_s, interval, 1_000_000,
            )
            humidity_nodes, humidity_balance, humidity_load = self._tracer_balance(
                humidity, disturbances.outdoor_humidity_g_m3, disturbances.humidity_source_g_s, interval, 1.0,
            )
            if set(co2) - set(co2_nodes):
                flags.add("co2_missing_volume_source_or_airflow")
            if set(humidity) - set(humidity_nodes):
                flags.add("humidity_missing_volume_source_or_airflow")
            fast_step = max_step_s
            if resolve_pipe_response:
                fast_step = min((min(circuit.sensor.response_s,
                                     circuit.sensor.pipe_flow_s if interval.flow[circuit.id] else circuit.sensor.pipe_idle_s)
                                 / 4 for circuit in self.circuits), default=max_step_s)
            count = ceil(runtime / min(max_step_s, fast_step))
            if count:
                dt = runtime / count
                steps += count
                largest_step = max(dt, largest_step)
                for _ in range(count):
                    load = interval.load.copy()
                    previous_floors = dict(zip(floor_ids, vector[2 * room_count:], strict=True))
                    routes, requested, delivered = self._water_load(interval, previous_floors, dt)
                    for circuit in self.circuits:
                        route_c = routes[circuit.id]
                        ambient = route_c if interval.ambient_c is None else interval.ambient_c
                        flow = interval.flow[circuit.id]
                        heat = delivered[circuit.id]
                        active = flow > 0 and interval.supply_c is not None
                        return_target = ambient
                        if active:
                            return_target = interval.supply_c
                            if requested[circuit.id]:
                                return_target -= (circuit.return_effectiveness * (interval.supply_c - route_c)
                                                  * heat / requested[circuit.id])
                        for floor_id, share in circuit.floor_shares:
                            load[floor_indexes[floor_id]] += share * heat
                            floor_j[floor_id] += share * heat * dt
                        input_j[circuit.id] += heat * dt
                        other_j[circuit.id] += circuit.other_losses_share * heat * dt
                        pipe[circuit.id], readings[circuit.id] = pipe_step(
                            circuit.sensor, pipe[circuit.id], readings[circuit.id], return_target, ambient, active, dt,
                        )
                    vector, residual = interval.balance.advance(vector, dt, load)
                    node_residual = list(map(max, node_residual, residual))
                    if self.energy_anchor:
                        boundary_j += dt * (
                            fsum(g * (temperature - vector[node]) for node, g, temperature in interval.balance.boundaries)
                            + fsum(g * (vector[source] - vector[target])
                                   for source, target, g in interval.balance.edges)
                        )
                    for nodes, balance, source, concentrations in (
                        (co2_nodes, co2_balance, co2_load, co2),
                        (humidity_nodes, humidity_balance, humidity_load, humidity),
                    ):
                        if nodes:
                            values, _ = balance.advance([concentrations[key] for key in nodes], dt, source)
                            concentrations.update(zip(nodes, values, strict=True))
            if event.controls is not None:
                controls = event.controls
            if event.disturbances is not None:
                disturbances = event.disturbances
            start = event.offset_s

        floors = dict(zip(floor_ids, vector[2 * room_count:], strict=True))
        result = replace(
            state, air_c=dict(zip(self.room_ids, vector[:room_count], strict=True)),
            floor_c=self._room_floor_means(floors), floors_c=floors,
            mass_c=dict(zip(self.room_ids, vector[room_count:2 * room_count], strict=True)),
            pipe_c=pipe, return_c=readings, co2_ppm=co2, humidity_g_m3=humidity,
        )
        if process_noise_k:
            values = _temperature_offsets({
                "air": result.air_c, "mass": result.mass_c, "floor": result.floors_c,
                "pipe": result.pipe_c, "return": result.return_c,
            }, process_noise_k)
            result = replace(
                result, air_c=values["air"], mass_c=values["mass"], floors_c=values["floor"],
                floor_c=self._room_floor_means(values["floor"]), pipe_c=values["pipe"], return_c=values["return"],
            )
        self._validate_state(result)
        largest_residual = max(node_residual)
        normalized_residual = [
            residual / capacity for residual, capacity in zip(node_residual, interval.balance.capacities, strict=True)
        ]
        node_keys = ([f"air:{room}" for room in self.room_ids] + [f"mass:{room}" for room in self.room_ids]
                     + [f"floor:{floor_id}" for floor_id in floor_ids])
        diagnostics = ThermalDiagnostics(
            steps, largest_step, offsets, uncertainty, tuple(sorted(flags)), interval.supply_source, replan,
            self.energy_anchor, input_j if self.energy_anchor else None, floor_j if self.energy_anchor else None,
            other_j if self.energy_anchor else None, interval.flow, interval.air_residuals,
            largest_residual if self.energy_anchor else None, max(normalized_residual),
            tuple(sorted(interval.quantitative_air_rooms)), co2_nodes, humidity_nodes, interval.ventilation_paths,
            seconds, interval.flow_source, interval.flow_uncertainty_fraction,
            {floor.id: floor_j[floor.id] / floor.capacity_j_k for floor in self.floors},
            interval.confirmed_ventilation_paths, tuple(sorted(interval.outdoor_air_rooms)),
            dict(zip(node_keys, node_residual if self.energy_anchor else normalized_residual, strict=True)),
            boundary_j if self.energy_anchor else None,
            result.supply_uncertain_remaining_s,
            measured_supply_c=disturbances.supply_c, manual_supply_setpoint_c=disturbances.supply_setpoint_c,
            modeled_supply_c=interval.supply_c, unsensed_door_probabilities=interval.unsensed_door_probabilities,
            flow_boundary=interval.flow_boundary, circulation_evidence=interval.circulation_evidence,
        )
        return ThermalResult(result, diagnostics)


def default_model(configuration: Mapping) -> ThermalModel:
    """Create independent room nodes from the validated HA configuration snapshot."""
    rooms = tuple(
        RoomThermal(
            id=room["id"], zone_id=room.get("zone_id") or room["id"],
            upper_c=room.get("temperature_max_c"), sensor=room.get("temperature_sensor"),
        )
        for room in configuration["rooms"]
    )
    floors = tuple(FloorThermal(room.id, room.id) for room in rooms)
    circuits = []
    for circuit in configuration["circuits"]:
        traversed = circuit.get("path_room_ids") or ()
        rooms_on_route = tuple(dict.fromkeys((*traversed, circuit["room_id"])))
        circuits.append(HeatingCircuit(
            circuit["id"], circuit["valve_group"], tuple((room, 1 / len(rooms_on_route)) for room in rooms_on_route),
            route_source="uniform_topology_prior" if traversed else "aggregated_route_prior",
            route_uncertainty_fraction=0.5,
            room_id=circuit["room_id"],
        ))
    return ThermalModel(rooms, floors, tuple(circuits))
