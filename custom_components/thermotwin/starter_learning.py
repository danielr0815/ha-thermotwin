"""Passive commissioning from temperature plus recorded output requests."""

from __future__ import annotations

import asyncio
from datetime import timedelta
import logging

from . import starter_model
from .comfort import WeeklyPeriods, comfort_ceiling
from .installation_history import InstallationHistory, _age
from .installation_profile import fingerprint
from .observe_store import instant as owner_time, utc_text
from .room_shadow import HORIZONS

_LOGGER = logging.getLogger(__name__)
HOUR = timedelta(hours=1)
WINDOW = timedelta(days=90)


def current(observer, profile, alias, now, *, contact=False):
    """No forecast may stand in for the actual, pinned room measurement."""
    mapping = observer.bindings.get(profile["signal_ids"].get(alias))
    if not mapping or not mapping.get("enabled") or not observer._is_bound_entity(mapping):
        return None
    state = observer.hass.states.get(mapping["entity_id"])
    if not state or any(state.attributes.get(k) for k in ("restored", "assumed_state", "optimistic")):
        return None
    if contact:
        return {"on": True, "off": False}.get(state.state)
    if not 0 <= (now - state.last_reported).total_seconds() < _age(mapping):
        return None
    try:
        value = float(state.state)
    except (ValueError, TypeError, OverflowError):
        return None
    unit = state.attributes.get("unit_of_measurement")
    degrees = {"°C": value, "°F": (value - 32) / 1.8, "K": value - 273.15}.get(unit)
    return degrees if degrees is not None and -20 <= degrees <= 60 else None


def demand(model, temperature, closed, program, now, *, ceiling=35):
    """Size one supervised pulse. Unknown measurements and new limits always dominate."""
    if temperature is None:
        return 0, "sensor"
    if not closed:
        return 0, "window"
    band, due = program.at(now)
    if not band:
        return 0, "no_schedule"
    if temperature >= min(ceiling, comfort_ceiling(band["maximum_c"])):
        return 0, "limit"
    target = band["nominal_c" if due else "minimum_c"]
    free = starter_model.predict(model, temperature, 3)
    if temperature >= target or free >= target:
        return 0, "satisfied"
    # Check every change of the active band as well as quarter-hours through
    # the floor tail. Never increase a request to compensate for uncertainty.
    deadlines = {now + timedelta(minutes=m) for m in range(0, 1441, 15)}
    if program.clock:
        deadlines.update(start for start, *_ in program.intervals(now, now + 24 * HOUR))
    if program["active"]:
        from .comfort import instant
        deadlines.add(instant(program["active"]["end"]))
    points = [(max(0, (at - now) / HOUR), program.at(at)[0])
              for at in deadlines if now <= at <= now + 24 * HOUR]
    best = 0
    for minutes in (15, 30, 60):
        if any(not limit or starter_model.predict(model, temperature, h, heat_minutes=minutes)
               >= min(ceiling, comfort_ceiling(limit["maximum_c"])) for h, limit in points):
            break
        best = minutes
        if starter_model.predict(model, temperature, 3, heat_minutes=minutes) >= target:
            break
    return (best, "demand") if best else (0, "limit")


def _fit(profile, rows):
    models = {}
    for key, zone in profile["zones"].items():
        # The inventory may start before this air sensor has a single full
        # hour. Preserve every gap after the first actual measurement.
        first = next((i for i, row in enumerate(rows) if zone["indoor"] in row["values"]), len(rows))
        models[key] = starter_model.fit(profile, key, rows[first:])
    return models


class StarterLearning:
    """One bounded, disposable history window. Only Recorder is durable."""

    def __init__(self, owner):
        self.owner = owner
        self.task = None
        self.models = {}
        self.rows = []
        self.assignment = self.scope = self.cutoff = None
        self.status = "waiting"

    def schedule(self):
        if self.owner.closing or self.task and not self.task.done():
            return
        if not ((self.owner._active or {}).get("starter") or
                (getattr(self.owner.observer, "pilot_mode", False) and self.owner.assignment())):
            self.rows, self.models = [], {}
            self.assignment = self.scope = self.cutoff = None
            self.status = "waiting"
            return
        self.task = self.owner.hass.async_create_background_task(self._run(), "ThermoTwin starter history")

    async def close(self):
        if self.task and not self.task.done():
            await asyncio.shield(self.task)

    async def _run(self):
        owner = self.owner
        assignment = owner.assignment()
        self.status = "reading"
        try:
            profile = owner._active | {"starter": True}
            bindings, end = owner._bindings(), owner.cutoff()
            reader = InstallationHistory(owner.observer)
            scope = reader.scope(profile, bindings, end)
            inventory = await reader.async_inventory(profile, bindings, end)
            window = WINDOW if owner._active.get("starter") else 24 * HOUR
            start = end if not inventory["start"] else max(end - window, owner_time(inventory["start"]))
            previous = []
            cursor = start
            if (self.assignment == assignment and self.scope == scope and self.cutoff
                    and start < self.cutoff <= end):
                cursor = max(start, self.cutoff - 2 * HOUR)
                previous = [r for r in self.rows if start <= owner_time(r["start"]) < cursor]
                if not previous or owner_time(previous[0]["start"]) != start:
                    previous, cursor = [], start
            while cursor < end:
                if owner.closing or owner.assignment() != assignment:
                    return
                right = min(end, cursor + 72 * HOUR)
                block = await reader.async_block(profile, bindings, cursor, right)
                previous.extend(block["hours"])
                cursor = right
                if cursor < end:
                    await asyncio.sleep(.25)
            models = await owner.hass.async_add_executor_job(_fit, profile, previous)
            if owner.closing or owner.assignment() != assignment or scope != reader.scope(profile, owner._bindings(), end):
                raise ValueError("Recorder inputs changed")
            self.models, self.rows = models, previous
            self.assignment, self.scope, self.cutoff = assignment, scope, end
            self.status = "ready" if previous else "waiting"
        except Exception as error:
            self.status = "unavailable"
            _LOGGER.warning("Deferred ThermoTwin starter survey (%s)", type(error).__name__)
        finally:
            if not owner.closing and owner.assignment() != assignment:
                owner.hass.loop.call_soon(self.schedule)

    def snapshot(self):
        if not self.models or self.assignment != self.owner.assignment():
            return {}
        return self.models

    def view(self):
        owner = self.owner
        profile, now = owner._active, owner.now()
        models = self.snapshot()
        zones = {}
        for key, zone in profile["zones"].items():
            model = models.get(key, starter_model.initial())
            temp = current(owner.observer, profile, zone["indoor"], now)
            closed = all(current(owner.observer, profile, w, now, contact=True) is False for w in zone["windows"])
            program = WeeklyPeriods(owner.observer.comfort.state, key)
            minutes, reason = demand(model, temp, closed, program, now)
            zones[key] = dict(name=zone["name"], indoor=temp, model=model, minutes=minutes, reason=reason,
                              forecasts={h: starter_model.predict(model, temp, int(h))
                                         for h in HORIZONS if temp is not None})
        return dict(zones=zones, status=self.status, cutoff=self.cutoff.isoformat() if models else None)


def forecasts(config, selected, anchor, temperatures, models):
    """Archive predictions of the target hour mean, not its endpoint."""
    rows, current_values = [], {}
    revision = fingerprint(["starter-v1", config, models])
    for key, zone in config["zones"].items():
        signal = selected.get(zone["indoor"], {}).get("signal_id")
        model = models.get(key, starter_model.initial())
        value = temperatures[key] if signal else None
        quality = ["starter"] if value is not None else ["starter", "missing_required"]
        from .room_forecast import _identity
        current_values[key] = dict(name=zone["name"], provisional=True, indoor=value, ppm=None, mode="unknown",
                                   forecasts={h: starter_model.predict(model, value, int(h))
                                              for h in HORIZONS if value is not None},
                                   outside_source="missing", quality=quality, ventilation={}, gaps=[],
                                   measurement_key=_identity(signal), revision=revision)
        if value is None:
            continue
        for h in HORIZONS:
            end = anchor + int(h) * HOUR
            mean = sum(starter_model.predict(model, value, int(h) - (i + .5) / 12) for i in range(12)) / 12
            rows.append(dict(zone=key, name=zone["name"], horizon=int(h), revision=revision,
                             anchor=utc_text(anchor), target_start=utc_text(end - HOUR),
                             target_end=utc_text(end), measured_entity=zone["indoor"], signal_id=signal,
                             predicted=mean, persistence=value, provisional=True, quality=quality,
                             mode="unknown", outside_source="missing"))
    return rows, current_values, None
