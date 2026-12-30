"""Supervised real HA pilot, separate from OBSERVE and the virtual actuators."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
import json
import logging
from math import exp, log
import os
from pathlib import Path

from homeassistant.const import EVENT_CALL_SERVICE, EVENT_HOMEASSISTANT_STOP
from homeassistant.core import callback
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval

from . import pilot_site, starter_learning, starter_model
from .comfort import WeeklyPeriods
from .pilot_adapter import PilotAdapter

_LOGGER = logging.getLogger(__name__)


def _marker(path, doc):
    """Exclusive durable intent before first dispatch. Never overwrite an unknown owner."""
    if doc is None:
        path.unlink()
    else:
        with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as stream:
            stream.write(json.dumps(doc, allow_nan=False).encode())
            stream.flush()
            os.fsync(stream.fileno())
    handle = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(handle)
    finally:
        os.close(handle)


def _unfinished(path):
    if not path.exists():
        return None
    doc = pilot_site.read_file(path)
    if not doc:
        raise ValueError("Unresolved pilot marker")
    return doc


def _recent_heat(rows, paths):
    # Also retain previous requests when ventilation or another circuit
    # excluded a temperature row from parameter estimation. Round heat to
    # the latest possible instant in its hour for the upper-bound check.
    if len(rows) < 6:
        return None
    total = 0.0
    for index, row in enumerate(reversed(rows[-12:])):
        duties = [row["duties"].get(k) for k, item in paths.items() if item["own"]]
        if not duties or None in duties:
            return None
        total += max(duties) * exp(-log(2) * index / 4)
    return total


def _model(owner, key, now):
    learning = owner.starter
    model = learning.snapshot().get(key)
    if (learning.status != "ready" or not model or learning.cutoff != owner.cutoff()
            or model["stored_request_h"] is None):
        return None
    stored = _recent_heat(learning.rows, owner._active["zones"][key]["paths"])
    if stored is None:
        return None
    model = model | {"stored_request_h": max(stored, model["stored_request_h"])}
    if owner._active.get("starter"):
        return model if model["source"] == "isolated_joint_duty" and model["samples"] > 0 else None
    # A full installation must have the actual held-out temperature and gain
    # evidence. Never trust parameters pasted into a forecast profile.
    from .room_pilot import _matched

    evidence = owner.pilot_evidence()
    zone = owner._active["zones"][key]
    if (zone["provisional"] or not zone.get("shadow")
            or not _matched(evidence["zones"].get(key, {}), zone, now)
            or not _matched(evidence["gains"].get(key, {}), zone, now, shadow=True)):
        return None
    groups = zone["shadow"]["groups"]
    valves = {k: item["valve"] for k, item in owner._active["circuits"].items() if zone["paths"].get(k, {}).get("own")}
    if {valves.get(k) for k in groups} != set(valves.values()):
        return None
    gain = sum(value["gain_k_per_h"] for value in groups.values())
    return model | {"gain_k_per_h": gain} if gain > 0 else None


class Pilot:
    """No heat-on path from schedules, services, start, recovery or a state alone."""

    def __init__(self, observer, approval, doc):
        self.observer, self.approval, self.doc = observer, approval, doc
        self.hass = observer.hass
        self.path = Path(self.hass.config.path(".storage", "thermotwin_pilot_" + observer.entry_id))
        self.adapter = PilotAdapter(self.hass, approval.site, qualified=self.qualified,
                                    same_identity=lambda entity: approval.current(observer, entity))
        self.lock = asyncio.Lock()
        self.intent = self.closed = self.fault = self.busy = False
        self.pulse = self.deadline = None
        self.windows = {}
        self.entry = None
        self.manual = set()

    @callback
    def _set_manual(self, key, manual):
        if manual == (key in self.manual):
            return
        if manual:
            self.manual.add(key)
        else:
            self.manual.remove(key)
        self.hass.config_entries.async_update_entry(
            self.entry, data={**self.entry.data, "pilot_manual_zones": sorted(self.manual)},
        )

    def resume_automatic(self, key):
        if self.closed or not self.adapter.safe or key not in self.manual:
            raise ValueError("Manual zone cannot be reset now")
        self._set_manual(key, False)

    def _eligible(self, key, now):
        observer, approval = self.observer, self.approval
        owner = observer.installation
        if (self.closed or self.fault or not observer.pilot_mode or observer.closed or observer.stop_at
                or observer._shadow_diagnostic_paused or owner.closing or key not in approval.approved or key in self.manual
                or not self.hass.is_running or now >= approval.valid_until
                or owner.assignment() != approval.assignment):
            return False
        profile = owner._active
        zone = profile["zones"][key]
        return (starter_learning.current(observer, profile, zone["indoor"], now) is not None
                and all(self.adapter.contact_closed(entity) for entity in self.windows[key]))

    def _minutes(self, key, now):
        if not self._eligible(key, now):
            return 0
        owner = self.observer.installation
        model = _model(owner, key, now)
        pump = self.hass.states.get(self.approval.site.pump.entity_id)
        if model is None or pump is None or pump.last_changed > owner.starter.cutoff:
            # Do not stack another pulse until the Recorder projects the previous one.
            return 0
        profile = owner._active
        temp = starter_learning.current(self.observer, profile, profile["zones"][key]["indoor"], now)
        program = WeeklyPeriods(self.observer.comfort.state, key)
        minutes, _ = starter_learning.demand(model, temp, True, program, now,
                                               ceiling=self.approval.site.rooms[key].maximum_c)
        return max((m for m in (15, 30, 60) if m <= minutes and self.approval.minimum_run_s
                    <= m * 60 <= self.approval.site.max_run_s), default=0)

    def qualified(self):
        if not self.pulse or (self.adapter.released and not self.intent):
            return False
        key, planned, revision, band, duration = self.pulse
        now = datetime.now(UTC)
        if not self._eligible(key, now):
            return False
        if not planned:
            return True
        state = self.observer.comfort.state
        if state["revision"] != revision or WeeklyPeriods(state, key).at(now)[0] != band:
            return False
        if not self.adapter.pump_requested:
            return self._minutes(key, now) * 60 >= duration
        profile = self.observer.installation._active
        current = starter_learning.current(self.observer, profile, profile["zones"][key]["indoor"], now)
        return current < band["nominal_c"]

    async def arm(self, key, *, planned, expected):
        now = datetime.now(UTC)
        if (self.busy or self.lock.locked() or self.intent or not self.adapter.safe
                or not self._eligible(key, now)
                or now + timedelta(seconds=self.approval.site.session_s) >= self.approval.valid_until):
            raise ValueError("Pilot unavailable")
        duration = self._minutes(key, now) * 60 if planned else self.approval.test_s
        if type(expected) is not int or expected != duration or duration <= 0:
            raise ValueError("Confirm the current pulse duration")
        state = self.observer.comfort.state
        self.pulse = key, planned, state["revision"], WeeklyPeriods(state, key).at(now)[0], duration
        try:
            await self.adapter.async_arm(key, duration)
        except BaseException:
            self.pulse = None
            raise

    def status(self):
        now = datetime.now(UTC)
        zones = {k: dict(name=self.observer.comfort.names.get(k, k), minutes=self._minutes(k, now))
                 for k in self.approval.approved}
        manual = {key: self.observer.comfort.names.get(key, key) for key in sorted(self.manual)
                  if key in self.approval.site.zones}
        return self.adapter.status() | dict(zones=zones, manual_zones=manual,
                                            test_s=0 if self.closed or self.fault else self.approval.test_s)

    @callback
    def _deadline(self):
        self.deadline = None
        self._wake()

    def _retime(self):
        if self.deadline is not None:
            self.deadline.cancel()
            self.deadline = None
        remaining = self.adapter.run_remaining_s
        if remaining is not None:
            self.deadline = self.hass.loop.call_later(remaining, self._deadline)

    async def _clear(self):
        self._retime()
        if self.adapter.safe:
            self.pulse = None
            if self.intent:
                await self.hass.async_add_executor_job(_marker, self.path, None)
                self.intent = False

    async def tick(self):
        if self.lock.locked():
            return
        async with self.lock:
            try:
                if self.adapter.released and not self.intent:
                    await self.hass.async_add_executor_job(_marker, self.path, {"doc": self.doc, "pins": self.approval.pins})
                    self.intent = True
                await self.adapter.async_tick()
                await self._clear()
            except Exception:
                self.fault = True
                await self.adapter.async_stop("pilot_failure")
                _LOGGER.exception("Pilot stopped. Check local interlock and recovery marker")

    @callback
    def _wake(self, _now=None):
        if self.busy or self.adapter.safe and not self.intent:
            return
        self.busy = True
        async def service():
            try:
                await self.tick()
            finally:
                self.busy = False
        self.hass.async_create_task(service())

    @callback
    def _state(self, event):
        self.adapter.state_changed(event)
        if not self.closed and (key := self.adapter.manual_zone(event)) is not None:
            self._set_manual(key, True)
        if self.pulse and not self.adapter.safe:
            key = self.pulse[0]
            window = event.data.get("entity_id") in self.windows.get(key, ())
            new = event.data.get("new_state")
            if (window and (new is None or not self.adapter.contact_closed(event.data["entity_id"], new))
                    or not self._eligible(key, datetime.now(UTC))):
                self.pulse = None
        self._wake()

    @callback
    def _command(self, event):
        self.adapter.service_called(event)
        if self.adapter.status()["phase"] == "stopping":
            self._wake()

    async def stop(self):
        self.pulse = None
        await self.adapter.async_stop()
        async with self.lock:
            await self._clear()

    async def retire(self):
        self.closed = True
        await self.stop()
        return self.adapter.safe and not self.intent

    async def shutdown(self, _event):
        if not await self.retire():
            # Only finish the bounded coast while HA is still able to dispatch.
            try:
                async with asyncio.timeout(self.approval.site.stop_s + 2):
                    while not self.adapter.safe:
                        await asyncio.sleep(.2)
                        await self.tick()
            except TimeoutError:
                _LOGGER.error("Unconfirmed pilot stop. Verify independent shutdown on site")

    def listen(self, entry):
        self.entry = entry
        stored = entry.data.get("pilot_manual_zones", [])
        if isinstance(stored, list) and all(isinstance(key, str) for key in stored):
            self.manual = set(stored)
        else:
            self.manual = set(self.approval.site.zones)
        self.windows = self.doc["windows"]
        windows = set().union(*self.windows.values())
        entry.async_on_unload(async_track_state_change_event(self.hass, self.adapter.entities | windows, self._state))
        entry.async_on_unload(self.hass.bus.async_listen(EVENT_CALL_SERVICE, self._command))
        entry.async_on_unload(async_track_time_interval(self.hass, self._wake, timedelta(seconds=1)))
        entry.async_on_unload(self.hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, self.shutdown))


async def setup(observer, entry):
    observer.pilot_mode = True
    if observer.hass.is_running:
        observer.installation.starter.schedule()
    hass = observer.hass
    path = Path(hass.config.path(".storage", "thermotwin_pilot_" + observer.entry_id))
    try:
        unfinished = await hass.async_add_executor_job(_unfinished, path)
        if unfinished is not None:
            doc = unfinished["doc"]
            approval, key = pilot_site.commission(observer, doc, pinned=unfinished["pins"])
        else:
            approval, key, doc = await pilot_site.load(observer)
        if key != entry.data["pilot_key"]:
            raise ValueError("Pilot configuration changed")
        pilot = Pilot(observer, approval, doc)
        pilot.closed = pilot.intent = unfinished is not None
        pilot.listen(entry)
        observer.pilot = pilot
        if unfinished is not None:
            await pilot.adapter.async_recover()
    except (ValueError, KeyError, OSError, TypeError):
        _LOGGER.error("PILOT locked. Verify hardware shutdown, site identity, file and unfinished marker")


async def request(observer, msg):
    action = msg["action"]
    if action == "template":
        return {"template": pilot_site.template(observer)}
    pilot = observer.pilot
    if not observer.pilot_mode or not pilot:
        raise ValueError("Pilot not commissioned")
    if action == "stop":
        await pilot.stop()
    elif action in {"arm_test", "arm_heat"}:
        if msg.get("confirmed") is not True:
            raise ValueError("Explicit confirmation required")
        await pilot.arm(msg["zone"], planned=action == "arm_heat", expected=msg["duration_s"])
    elif action == "resume_automatic":
        pilot.resume_automatic(msg.get("zone"))
    elif action != "status":
        raise ValueError("Unknown pilot action")
    return pilot.status()
