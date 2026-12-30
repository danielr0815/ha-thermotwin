"""Serialize passive program changes and publish their state to owned switches."""

from __future__ import annotations

import asyncio
import logging
import sqlite3
from datetime import UTC, datetime

from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_point_in_utc_time

from . import comfort
from .const import DOMAIN
from .project_data import project_job

_LOGGER = logging.getLogger(__name__)


def switch_uid(entry_id, zone, preset):
    return f"{entry_id}_comfort_{len(zone)}_{zone}_{preset}"


class ComfortPrograms:
    """One local schedule per zone. The observer lock also protects profile changes."""

    def __init__(self, observer):
        self.observer = observer
        self.hass = observer.hass
        self.state = None
        self.names = {}
        self.required = set()
        self.responses = set()
        self.listeners = set()
        self.cancel = None

    @staticmethod
    def now():
        return datetime.now(UTC)

    def options(self):
        if self.state and self.state["revision"]:
            return {"comfort_state": self.state}
        return {}

    def _read(self):
        store = self.observer.store
        return store.room_forecast_profile(), store.comfort_state()

    async def async_load(self):
        profile, saved = await project_job(self.hass, self._read)
        state = comfort.initial(profile, self.hass.config.time_zone or "UTC", saved)
        self.names = {k: profile["zones"][k]["name"] for k in state["config"]["zones"]}
        self.responses = {key for key in self.names if "shadow" in profile["zones"][key]}
        self.required = {key for key in self.responses if "schedule" in profile["zones"][key]["shadow"]}
        if saved and state != saved:
            state["revision"] += 1
        state = comfort.change(state, "expire", {}, self.now())
        if saved and state != saved:
            await project_job(self.hass, self.observer.store.save_comfort, state)
        self.state = state
        self._publish()

    def close(self):
        if self.cancel:
            self.cancel()
            self.cancel = None

    def _publish(self, *, after=None):
        self.close()
        ends = (comfort.instant(v["end"]) for v in self.state["active"].values())
        end = min((t for t in ends if after is None or t > after), default=None)
        if end is not None:
            self.cancel = async_track_point_in_utc_time(self.hass, self._deadline, end)
        for listener in tuple(self.listeners):
            listener()

    @callback
    def _deadline(self, _scheduled):
        # Rearm before waiting for SQLite. A slow report may span multiple deadlines.
        if self.observer.closed or self.observer.stop_at:
            return
        self._publish(after=self.now())
        self.hass.async_create_task(self.async_expire())

    async def async_expire(self):
        async with self.observer.lock:
            if self.observer.closed or self.observer.stop_at:
                return
            state = comfort.change(self.state, "expire", {}, self.now())
            if state is not self.state:
                # A failed cleanup cannot revive the run. Reload also checks its absolute end.
                try:
                    await project_job(self.hass, self.observer.store.save_comfort, state)
                except (OSError, RuntimeError, sqlite3.Error) as error:
                    _LOGGER.warning("Program expiry cleanup failed: %s", error)
                finally:
                    self._commit(state)
            else:
                self._publish()

    def _commit(self, state):
        self.state = state
        self.observer._previous_stable = self.observer._diagnostic_previous_stable = None
        self._publish()
        if self.observer._shadow_diagnostic_task is not None:
            self.observer._schedule_shadow_diagnostics()

    def view(self, now):
        registry = er.async_get(self.hass)
        zones = {}
        for key, zone in self.state["config"]["zones"].items():
            switches = {
                p["id"]: registry.async_get_entity_id(
                    "switch", DOMAIN, switch_uid(self.observer.entry_id, key, p["id"])
                ) for p in zone["presets"]
            }
            zones[key] = dict(name=self.names[key], switches=switches, requires_baseline=key in self.required,
                              has_response=key in self.responses,
                              active=comfort.running(self.state, key, now),
                              effective=comfort.WeeklyPeriods(self.state, key).at(now)[0])
        return dict(revision=self.state["revision"], timezone=self.state["timezone"],
                    now=now.isoformat(), zones=zones, config=self.state["config"])

    async def async_request(self, action, payload, revision=None, *, signal=False):
        async with self.observer.lock:
            if (self.observer.closed or self.observer.stop_at or self.observer._shadow_diagnostic_paused
                    or self.state is None):
                raise ValueError("Programs are temporarily unavailable")
            if action != "get":
                if not signal and (type(revision) is not int or revision != self.state["revision"]):
                    from .runtime import RevisionConflict

                    raise RevisionConflict("Programm wurde geändert. Bitte neu laden.")
                state = comfort.change(self.state, action, payload, self.now(), signal=signal)
                if state is not self.state:
                    if action == "save":
                        profile = await project_job(self.hass, self.observer.store.room_forecast_profile)
                        if profile:
                            comfort.apply(profile, state)
                    try:
                        await project_job(self.hass, self.observer.store.save_comfort, state)
                    except asyncio.CancelledError:
                        # project_job has finished. A disconnected editor may have committed.
                        await self.async_load()
                        raise
                    self._commit(state)
            if not signal:
                return self.view(self.now())
