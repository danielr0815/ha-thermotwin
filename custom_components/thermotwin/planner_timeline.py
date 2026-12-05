"""One program and disturbance timeline shared by every M6 candidate."""
from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone

from .planner_types import Budget, PlannerInput
from .targets import Target
from .thermal_air import OUTDOORS
from .thermal_model import ThermalDisturbances


@dataclass(frozen=True)
class RoomBand:
    target: Target
    maximum: float
    holding: float
    short_episode: bool


class Timeline:
    def __init__(self, source: PlannerInput, end: int, budget: Budget) -> None:
        if source.now.utcoffset() is None:
            raise ValueError("planning time requires a timezone")
        self.now = source.now.astimezone(timezone.utc)
        self.origin = source.sequence.now
        self.end = end
        self.rooms = source.model.room_ids
        self.tolerance = source.nominal_tolerance_k
        self.coast_max_s = source.coast_max_s
        self.air_uncertainty_k = source.air_uncertainty_k
        self.changes: dict[str, tuple[int, ...]] = {}
        self.bands: dict[str, tuple[RoomBand, ...]] = {}
        edges = {self.origin, end}
        for room in source.model.rooms:
            budget.check()
            known = source.resolver.changes(room.id, self.now, self.wall(end))
            moments = self.now, *known, self.wall(end)
            changes = tuple(sorted({self.second(at) for at in moments}))
            bands = tuple(self._target(source, room.id, self.wall(second)) for second in changes)
            self.changes[room.id] = changes
            self.bands[room.id] = tuple(
                RoomBand(
                    target,
                    min(target.maximum, room.upper_c) if room.upper_c is not None else target.maximum,
                    max(target.minimum, target.nominal - self.tolerance),
                    bool(target.active_override_id and target.next_lower_at == target.ends_at
                         and target.deadline is not None and target.ends_at is not None
                         and target.deadline >= target.ends_at),
                )
                for target in bands
            )
            edges.update(changes)
            edges.update(
                self.second(moment)
                for target in bands
                for moment in (target.deadline, target.minimum_required_at,
                               target.next_lower_at - timedelta(seconds=self.coast_max_s)
                               if target.next_lower_at else None)
                if moment is not None and self.now < moment < self.wall(end)
            )
        forecast = [(self.origin, source.disturbances)]
        for step in source.forecast:
            budget.check()
            second = self.second(step.at)
            if second <= forecast[-1][0]:
                raise ValueError("disturbance steps must be future and strictly increasing")
            forecast.append((second, step.disturbances))
            if second < end:
                edges.add(second)
        self.edges = tuple(sorted(edges))
        self.disturbance_edges = tuple(second for second, _ in forecast)
        self.nominal = tuple(disturbance for _, disturbance in forecast)
        self.demand = tuple(self._without_openings(disturbance, source.short_openings) for disturbance in self.nominal)
        self.conservative = tuple(
            self._conservative(source, disturbance) for disturbance in self.nominal
        )

    def wall(self, second: int) -> datetime:
        return self.now + timedelta(seconds=second - self.origin)

    def second(self, at: datetime) -> int:
        from math import ceil

        if at.utcoffset() is None:
            raise ValueError("disturbance time requires a timezone")
        return self.origin + ceil((at.astimezone(timezone.utc) - self.now).total_seconds())

    def iso(self, second: int) -> str:
        return self.wall(second).isoformat()

    def band(self, room: str, second: int) -> RoomBand:
        return self.bands[room][bisect_right(self.changes[room], second) - 1]

    def edge_after(self, second: int, maximum: int) -> int:
        index = bisect_right(self.edges, second)
        return min(maximum, self.edges[index]) if index < len(self.edges) else maximum

    def tighter_successors(self, after: int, through: int) -> tuple[int, ...]:
        falling = set()
        for room in self.rooms:
            maximum = self.band(room, after).maximum
            for second in self.changes[room]:
                if not after < second <= through:
                    continue
                limit = self.band(room, second).maximum
                if limit < maximum:
                    falling.add(second)
                    maximum = limit
        return tuple(sorted(falling))

    def inputs(self, second: int, *, upper: bool = False, demand: bool = False) -> ThermalDisturbances:
        index = bisect_right(self.disturbance_edges, second) - 1
        inputs = self.conservative if upper else self.demand if demand else self.nominal
        return inputs[index]

    @staticmethod
    def _target(source: PlannerInput, room: str, at: datetime) -> Target:
        target = source.resolver.resolve(room, at)
        context = source.room_context.get(room)
        if context is None:
            return target
        anchor = context.anchored_target
        if at == source.now:
            return context.target
        if target.nominal == anchor.nominal and (target.nominal_since is None or target.nominal_since <= source.now):
            target = replace(target, nominal_since=anchor.nominal_since, deadline=anchor.deadline)
        if target.minimum == anchor.minimum and (target.minimum_since is None or target.minimum_since <= source.now):
            target = replace(target, minimum_since=anchor.minimum_since, minimum_required_at=anchor.minimum_required_at)
        if context.regime == "long":
            target = replace(target, nominal=max(context.minimum_c + target.lower_offset, target.nominal - context.setback_k))
        return target

    @staticmethod
    def _without_openings(inputs: ThermalDisturbances, rooms: frozenset[str]) -> ThermalDisturbances:
        if not rooms:
            return inputs
        exterior = any(
            OUTDOORS in (row.source, row.target) and bool(rooms.intersection((row.source, row.target)))
            for row in inputs.air_flows
        )
        return replace(
            inputs, window_open={room: opened for room, opened in inputs.window_open.items() if room not in rooms},
            air_flows=() if exterior else inputs.air_flows,
        )

    def _conservative(self, source: PlannerInput, nominal: ThermalDisturbances) -> ThermalDisturbances:
        explicit = source.conservative_disturbances
        disturbance = explicit or nominal
        # The hot case removes any credit for a predicted future window opening.
        # Removing the prescribed exterior regime also removes its mass-balanced partners.
        flows = () if any(OUTDOORS in (row.source, row.target) for row in disturbance.air_flows) else disturbance.air_flows
        outdoor = disturbance.outdoor_c
        supply = disturbance.supply_c
        return replace(
            disturbance,
            outdoor_c=min(150.0, outdoor + 1.5) if outdoor is not None and explicit is None else outdoor,
            supply_c=min(150.0, supply + 1.0) if supply is not None and explicit is None else supply,
            window_open={},
            air_flows=flows,
        )

    def coasting(
        self, band: RoomBand, second: int, reached: datetime | None, *, at_nominal: bool = False,
    ) -> bool:
        target = band.target
        return bool(
            self.coast_max_s and target.next_lower_at is not None
            and 0 < (target.next_lower_at - self.wall(second)).total_seconds() <= self.coast_max_s
            and (band.short_episode or at_nominal or (reached is not None and reached == target.nominal_since))
        )
