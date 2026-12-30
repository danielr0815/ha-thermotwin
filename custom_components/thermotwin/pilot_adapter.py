"""One locally released pulse on a commissioned, exclusively owned HA manifold.

The owner supplies a durable recovery marker, the site checks, HA event handlers
and a one-second tick. A reported output is an electrical indication only.
An independent hardware cut-out and flow interlock must remain effective without
HA, including during delayed writes, a stalled event loop and loss of power.
"""

from __future__ import annotations

import asyncio
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from math import ceil, isfinite
from time import monotonic

from homeassistant.core import Context, callback, valid_entity_id

_ACTIVE = {"armed", "opening", "starting", "running"}
_CALL_TIMEOUT = 1
_RECEIPT_S = 5


def _utcnow():
    return datetime.now(timezone.utc)


class _Interlock(ValueError):
    """Only predefined codes may reach public status."""


def _require(condition, code="invalid_site"):
    if not condition:
        raise _Interlock(code)


def _name(value):
    return type(value) is str and 0 < len(value) <= 128 and value.strip() == value


def _entity(value, domains):
    _require(_name(value) and value == value.lower() and valid_entity_id(value)
             and value.partition(".")[0] in domains)


@dataclass(frozen=True)
class PilotOutput:
    entity_id: str
    feedback: str | None = None

    def __post_init__(self):
        _entity(self.entity_id, ("switch", "number"))
        if self.feedback is not None:
            _entity(self.feedback, ("binary_sensor", "sensor"))

    @property
    def signals(self):
        return (self.entity_id, self.feedback) if self.feedback else (self.entity_id,)


@dataclass(frozen=True)
class PilotLimit:
    entity_id: str
    minimum_c: float
    maximum_c: float

    def __post_init__(self):
        _entity(self.entity_id, ("sensor",))
        _require(type(self.minimum_c) in (float, int) and type(self.maximum_c) in (float, int)
                 and -30 <= self.minimum_c < self.maximum_c <= 100)


@dataclass(frozen=True)
class PilotSite:
    site_id: str
    pump: PilotOutput
    zones: dict[str, tuple[PilotOutput, ...]]
    rooms: dict[str, PilotLimit]
    enable: str
    protection: tuple[PilotLimit, ...]
    opening_s: int
    stop_s: int
    max_run_s: int
    session_s: int
    max_age_s: int
    minimum_pause_s: int

    def __post_init__(self):
        _entity(self.enable, ("binary_sensor",))
        _require(_name(self.site_id) and type(self.pump) is PilotOutput
                 and type(self.zones) is dict and type(self.rooms) is dict
                 and self.zones and self.zones.keys() == self.rooms.keys()
                 and type(self.protection) is tuple)
        for key, valves in self.zones.items():
            room = self.rooms[key]
            _require(_name(key) and type(valves) is tuple and valves
                     and all(type(v) is PilotOutput for v in valves)
                     and type(room) is PilotLimit and 0 <= room.minimum_c < room.maximum_c <= 35)
        _require(all(type(s) is PilotLimit for s in self.protection))
        names = [self.enable, *(s.entity_id for s in (*self.rooms.values(), *self.protection))]
        for output in (self.pump, *self.valves):
            names.extend(output.signals)
        _require(len(set(names)) == len(names))
        for value, maximum in ((self.opening_s, 900), (self.stop_s, 900), (self.minimum_pause_s, 900),
                               (self.max_run_s, 3600), (self.session_s, 7200), (self.max_age_s, 300)):
            _require(type(value) is int and 1 <= value <= maximum)
        _require(self.session_s > self.opening_s + self.max_run_s + self.stop_s)

    @property
    def valves(self):
        return tuple(v for group in self.zones.values() for v in group)


def _reading(state, unit):
    _require(state.attributes.get("unit_of_measurement") == unit, "invalid_unit")
    try:
        value = float(state.state)
    except (ValueError, TypeError, OverflowError):
        raise _Interlock("invalid_reading") from None
    _require(isfinite(value), "invalid_reading")
    return value


def _binary(state):
    if state.domain in ("switch", "binary_sensor"):
        _require(state.state in ("on", "off"), "invalid_state")
        return state.state == "on"
    if state.domain == "number":
        low, high, step = (state.attributes.get(k) for k in ("min", "max", "step"))
        _require(all(type(x) in (int, float) for x in (low, high, step))
                 and low == 0 and high == 100 and 0 < step <= 100
                 and (100 / step).is_integer(), "invalid_range")
    value = _reading(state, "%")
    _require(value in (0, 100), "invalid_state")
    return value == 100


def _valve_request(state):
    if state is None or any(state.attributes.get(key, False) is not False
                            for key in ("assumed_state", "optimistic", "restored")):
        return None
    if state.domain == "switch":
        return {"on": 100, "off": 0}.get(state.state)
    if state.domain == "number":
        try:
            value = float(state.state)
        except (ValueError, TypeError):
            return None
        if 0 <= value <= 100:
            return value
    return None


class PilotAdapter:
    """All public methods run on HA's event loop. Only the stop path may retry."""

    def __init__(
        self, hass, site: PilotSite, *, qualified: Callable[[], bool],
        same_identity: Callable[[str], bool], monotonic=monotonic, utcnow=_utcnow,
    ):
        # Snapshot mutable mappings so a subsequent edit cannot redirect a command.
        site.__post_init__()
        self._zones = site.zones.copy()
        self._pump, self._valves = site.pump, site.valves
        self._signals = {s: v for v in (self._pump, *self._valves) for s in v.signals}
        self._limits = {s.entity_id: s for s in (*site.rooms.values(), *site.protection)}
        self.entities = frozenset((site.enable, *self._signals, *self._limits))
        self._site, self._hass = site, hass
        self._qualified, self._same_identity = qualified, same_identity
        self._time, self._utcnow = monotonic, utcnow
        self._lock = asyncio.Lock()
        self._own_calls = deque(maxlen=128)
        self._valve_receipts = {}
        self._valve_zones = {v.entity_id: k for k, valves in self._zones.items() for v in valves}
        self._pending = {}
        self._pause_until = self._time() + site.minimum_pause_s
        self._pause_lost = False
        self._pause_reports = {}
        self._foreign_at = None
        self._phase = "idle"
        self._reason = self._zone = None
        self._owned = self._released = False
        self._requested = set()
        self._off_needed = set()
        self._after = {}
        self._observed = {}
        self._stop_revision = 0
        self._stopping_since = {}
        self._services = set()
        for output in (self._pump, *self._valves):
            if output.entity_id.startswith("number."):
                self._services.add(("number", "set_value"))
            else:
                self._services.update((("switch", "turn_on"), ("switch", "turn_off")))

    @property
    def released(self):
        """A valid local edge has been received for this unexpired armed pulse."""
        return self._released and self._phase in _ACTIVE

    @property
    def pump_requested(self) -> bool:
        """Distinguish final pre-dispatch checks from actual pump operation."""
        return self._pump in self._requested

    @property
    def run_remaining_s(self) -> float | None:
        """Exact monotonic deadline for the owner's additional stop timer."""
        if self._phase in ("starting", "running"):
            return float(max(0, self._run_end - self._time()))
        return None

    @property
    def safe(self):
        """No owned stop is outstanding. This does not certify physical safety."""
        return self._phase == "idle"

    def status(self):
        if self.safe:
            self._observe_pause()
        now = self._time()
        end = self._run_end if self._phase in ("running", "starting") else (
            self._session_end if self._phase in _ACTIVE else now)
        return dict(phase=self._phase, reason=self._reason, zone=self._zone, safe=self.safe,
                    armed=self._phase in _ACTIVE, pause_remaining_s=max(0, ceil(self._pause_until - now)),
                    remaining_s=max(0, ceil(end - now)))

    def _identity(self, entity_id):
        try:
            return self._same_identity(entity_id) is True
        except Exception:
            return False

    def _state(self, entity_id, state=None):
        _require(self._identity(entity_id), "identity_changed")
        current = state is None
        if current:
            state = self._hass.states.get(entity_id)
        _require(state is not None and state.entity_id == entity_id and state.context.user_id is None
                 and all(state.attributes.get(k, False) is False for k in
                         ("assumed_state", "optimistic", "restored")), "untrusted_state")
        try:
            age = (self._utcnow() - state.last_reported).total_seconds()
            valid = state.last_changed <= state.last_updated <= state.last_reported
        except (AttributeError, TypeError, OverflowError):
            raise _Interlock("invalid_time") from None
        _require(valid and 0 <= age < self._site.max_age_s, "stale_state")
        if current:
            # A correction of the wall clock must not renew an old report.
            prior = self._observed.get(entity_id)
            now = self._time()
            if prior and prior[0] == state.last_reported:
                _require(0 <= now - prior[1] < self._site.max_age_s, "stale_state")
            else:
                self._observed[entity_id] = (state.last_reported, now - age)
        return state

    def contact_closed(self, entity_id, state=None):
        """Check a separately pinned window contact, including transient events."""
        try:
            return (entity_id.startswith("binary_sensor.")
                    and not _binary(self._state(entity_id, state)))
        except Exception:
            return False

    def _lose_pause(self):
        self._pause_lost = True
        self._pause_until = self._time() + self._site.minimum_pause_s

    def _pump_pause(self):
        """Prove a continuous stopped interval on both pump channels before use."""
        states = [self._state(key) for key in self._pump.signals]
        _require(all(not _binary(state) for state in states), "unexpected_output")
        _require(self._foreign_at is None or all(
            state.last_reported > self._foreign_at for state in states), "pump_unconfirmed")
        now, utc = self._time(), self._utcnow()
        for state in states:
            previous = self._pause_reports.get(state.entity_id)
            if previous is None or state.last_changed != previous[0]:
                # Include OFF transitions that preceded listener registration or
                # were already complete when a queued callback was delivered.
                age = (utc - state.last_changed).total_seconds()
                self._pause_until = max(self._pause_until, now + self._site.minimum_pause_s - age)
            if previous and not 0 <= (state.last_reported - previous[1]).total_seconds() < self._site.max_age_s:
                self._pause_lost = True
        if self._pause_lost:
            self._pause_until = now + self._site.minimum_pause_s
        self._pause_lost = False
        self._foreign_at = None
        self._pause_reports = {s.entity_id: (s.last_changed, s.last_reported) for s in states}

    def _observe_pause(self, *, enforce=False):
        try:
            self._pump_pause()
        except Exception:
            self._lose_pause()
            if enforce:
                raise
        if enforce:
            _require(self._time() >= self._pause_until, "minimum_pause")

    def _temperature(self, entity_id, state):
        limit = self._limits[entity_id]
        _require(limit.minimum_c < _reading(state, "°C") < limit.maximum_c, "temperature_limit")

    def _reported(self, output, target):
        states = [self._state(key) for key in output.signals]
        values = [_binary(s) for s in states]
        return all(value is target for value in values) and (
            output not in self._after or all(s.last_reported > self._after[output] for s in states)
        )

    def _checks(self):
        if self._pump not in self._requested:
            self._observe_pause(enforce=True)
        try:
            ready = self._qualified() is True
        except Exception:
            ready = False
        _require(ready, "qualification_missing")
        _require(all(self._hass.services.has_service(*key) is True for key in self._services),
                 "missing_service")
        _require(_binary(self._state(self._site.enable)) is self._released, "release_missing")
        for key in self._limits:
            self._temperature(key, self._state(key))
        for output in (self._pump, *self._valves):
            if output not in self._requested:
                _require(self._reported(output, False), "unexpected_output")
            elif self._phase == "running" or self._phase == "starting" and output != self._pump:
                _require(self._reported(output, True), "output_lost")
            else:
                # A pending actuator may still show OFF. Unknown values never qualify.
                for key in output.signals:
                    _binary(self._state(key))

    async def async_arm(self, zone: str, duration_s: int):
        """Reserve one pulse. Arming itself cannot send a command."""
        _require(self.safe and not self._lock.locked(), "busy")
        _require(type(zone) is str and zone in self._zones, "invalid_zone")
        _require(type(duration_s) is int and 0 < duration_s <= self._site.max_run_s, "invalid_duration")
        self._checks()
        self._zone, self._duration = zone, duration_s
        self._armed_at = self._utcnow()
        self._session_end = self._time() + self._site.session_s
        self._phase, self._reason = "armed", None

    def _trip(self, reason):
        if self._phase in _ACTIVE:
            self._phase, self._reason = "stopping", reason

    @callback
    def state_changed(self, event):
        """Latch even a momentary loss between ticks or while dispatching a service."""
        data = event.data
        key = data.get("entity_id")
        if key in self._pump.signals and self._pump not in self._requested:
            try:
                new = data.get("new_state")
                _require(new is not None and not _binary(self._state(key, new)), "unexpected_output")
            except Exception:
                self._lose_pause()
                self._trip("state_conflict")
            else:
                self._observe_pause()
                if self._time() < self._pause_until:
                    self._trip("minimum_pause")
        if self.safe or key not in self.entities:
            return
        try:
            _require(data.get("new_state") is not None, "missing_state")
            state = self._state(key, data["new_state"])
            previous = data.get("old_state")
            if key == self._site.enable:
                enabled = _binary(state)
                if enabled and not self._released and self._phase == "armed":
                    _require(previous is not None and not _binary(self._state(key, previous))
                             and state.last_changed > self._armed_at
                             and state.context.parent_id is None,
                             "invalid_release")
                    self._released = True
                _require(enabled == self._released, "release_lost")
            elif key in self._limits:
                self._temperature(key, state)
            else:
                output = self._signals[key]
                on = _binary(state)
                if self._phase in _ACTIVE:
                    if on != (output in self._requested):
                        _require(not on and self._phase in ("opening", "starting")
                                 and previous is not None and not _binary(previous), "unexpected_output")
                elif on and self._owned:
                    self._stopping_since.pop(output, None)
                    if output == self._pump:
                        self._unconfirmed_pump()
                    else:
                        self._stop_revision += 1
                        self._off_needed.add(output)
        except (ValueError, TypeError, AttributeError):
            self._trip("state_conflict")
            if key in self._pump.signals:
                self._unconfirmed_pump()

    @callback
    def manual_zone(self, event):
        """Recognize unsolicited transitions of pinned valve command entities."""
        key = event.data.get("entity_id")
        if key not in self._valve_zones or not self._identity(key):
            return None
        old, new = (event.data.get(name) for name in ("old_state", "new_state"))
        before, after = _valve_request(old), _valve_request(new)
        if before is None or after is None or before == after:
            return None
        expected = self._valve_receipts.pop(key, None)
        if expected is not None:
            target, issued_at, context_id = expected
            context = new.context
            own = context.id == context_id or (
                context.user_id is None and context.parent_id is None
            )
            if after == target and own and 0 <= (new.last_changed - issued_at).total_seconds() <= _RECEIPT_S:
                return None
        return self._valve_zones[key]

    def _unconfirmed_pump(self):
        if self._owned:
            self._phase = "stopping"
            self._stop_revision += 1
            self._stopping_since.pop(self._pump, None)
            self._off_needed.add(self._pump)

    @callback
    def service_called(self, event):
        """Reject foreign writers, including ambiguous area/device/group targets."""
        data = event.data
        domain, service = data.get("domain"), data.get("service")
        if domain not in ("number", "switch", "homeassistant"):
            return
        if domain == "homeassistant" and service not in ("turn_on", "turn_off", "toggle"):
            return
        args = data.get("service_data") or {}
        call = (event.context.id, domain, service, args)
        if call in self._own_calls:
            self._own_calls.remove(call)
            return
        targets = args.get("entity_id")
        if isinstance(targets, str):
            targets = [targets]
        direct = (isinstance(targets, (tuple, list)) and targets
                  and all(isinstance(t, str) and valid_entity_id(t) and t == t.lower()
                          and not t.startswith("group.") for t in targets)
                  and not {"device_id", "area_id", "floor_id", "label_id"} & args.keys())
        if direct and self.entities.isdisjoint(targets):
            return
        if direct:
            for entity in targets:
                self._valve_receipts.pop(entity, None)
        if (not self._owned and domain in ("homeassistant", self._pump.entity_id.partition(".")[0])
                and (not direct or self._pump.entity_id in targets)):
            self._foreign_at = self._utcnow()
            self._lose_pause()
        self._trip("foreign_command")
        if self._owned:
            self._stopping_since.clear()
            self._off_needed.update(self._valves)
            self._unconfirmed_pump()

    def _preflight(self):
        _require(self._phase in _ACTIVE, "cancelled")
        now = self._time()
        _require(now < self._session_end - self._site.stop_s, "session_expired")
        if self._phase in ("starting", "running"):
            _require(now < self._run_end, "completed")
        else:
            _require(now + self._duration <= self._session_end - self._site.stop_s, "session_expired")
            if self._phase == "opening" and self._open_at is None:
                _require(now < self._receipt_end, "valve_unconfirmed")
        self._checks()

    async def _dispatch(self, output, on):
        """Recheck in the actual sending task. There is no await before async_call."""
        if on:
            self._preflight()
            _require(self._released and (
                self._phase == "opening" and output in self._zones[self._zone]
                or self._phase == "starting" and output == self._pump and self._time() >= self._open_at
            ), "cancelled")
            self._after[output] = self._utcnow()
            self._owned = True
            self._requested.add(output)
            self._off_needed.add(output)
        else:
            _require(self._owned and output in (self._pump, *self._valves)
                     and self._identity(output.entity_id), "identity_changed")
            if output != self._pump:
                _require(self._phase == "closing" and self._off(self._pump), "pump_unconfirmed")
            # Repeated OFF calls must not erase the first valid report when the
            # two independent channels report asynchronously. Any intervening ON
            # invalidates this cutoff and requires a new stop and new evidence.
            self._after[output] = self._stopping_since.setdefault(output, self._utcnow())
        domain = output.entity_id.partition(".")[0]
        data = {"entity_id": output.entity_id}
        if domain == "switch":
            service = "turn_on" if on else "turn_off"
        else:
            service = "set_value"
            data["value"] = 100 if on else 0
        context = Context()
        self._own_calls.append((context.id, domain, service, data.copy()))
        if output != self._pump:
            self._valve_receipts[output.entity_id] = (100 if on else 0, self._utcnow(), context.id)
        await self._hass.services.async_call(domain, service, data, blocking=True, context=context)

    async def _send(self, output, on):
        key = (output, on)
        if key in self._pending:
            return False
        task = self._pending[key] = asyncio.create_task(self._dispatch(output, on))

        def finished(result):
            self._pending.pop(key)
            if not result.cancelled():
                result.exception()  # Consume a late failure after timeout or cancellation.
            if on and self._phase not in _ACTIVE:
                self._stop_revision += 1
                self._stopping_since.pop(output, None)
                self._off_needed.add(output)

        task.add_done_callback(finished)
        done, _ = await asyncio.wait((task,), timeout=_CALL_TIMEOUT)
        if not done or task.cancelled() or task.exception() is not None:
            self._trip("command_failed")
            return False
        return True

    async def _advance(self):
        self._preflight()
        valves = self._zones[self._zone]
        if self._phase == "armed":
            if not self._released:
                return
            _require(self._time() + self._site.opening_s + self._duration + self._site.stop_s
                     <= self._session_end, "session_expired")
            self._phase = "opening"
            self._open_at = None
            self._receipt_end = self._time() + _RECEIPT_S
            for valve in valves:
                if not await self._send(valve, True):
                    return
                self._preflight()
        if self._phase == "opening":
            _require(self._open_at is not None or self._time() < self._receipt_end, "valve_unconfirmed")
            if not all(self._reported(v, True) for v in valves):
                _require(self._open_at is None, "valve_unconfirmed")
                return
            if self._open_at is None:
                self._open_at = self._time() + self._site.opening_s
            if self._time() < self._open_at:
                return
            self._phase = "starting"
            self._run_end = self._time() + self._duration
            self._receipt_end = self._time() + _RECEIPT_S
            if not await self._send(self._pump, True):
                return
            self._preflight()
        if self._phase == "starting":
            _require(self._time() < self._receipt_end, "pump_unconfirmed")
            if not self._reported(self._pump, True):
                return
            self._phase = "running"

    def _off(self, output):
        if output in self._off_needed or any((output, on) in self._pending for on in (True, False)):
            return False
        try:
            return self._reported(output, False)
        except Exception:
            return False

    async def _stop_output(self, output):
        if not self._off(output):
            revision = self._stop_revision
            self._off_needed.add(output)
            if (await self._send(output, False) and (output, True) not in self._pending
                    and self._stop_revision == revision):
                self._off_needed.discard(output)

    async def _stopping(self):
        if self._owned:
            if not self._off(self._pump):
                self._phase = "stopping"
                await self._stop_output(self._pump)
                if not self._off(self._pump):
                    return
            if self._phase == "stopping":
                self._phase = "coasting"
                self._still_at = self._time() + self._site.stop_s
            if self._time() < self._still_at:
                return
            self._phase = "closing"
            for valve in self._valves:
                if self._phase != "closing" or not self._off(self._pump):
                    break
                await self._stop_output(valve)
            if self._phase != "closing" or not self._off(self._pump):
                # A competing writer can wake the pump during any valve call.
                # Dispatch OFF now, before returning to the periodic scheduler.
                self._unconfirmed_pump()
                await self._stop_output(self._pump)
                return
            if not all(self._off(v) for v in self._valves):
                return
            self._pause_until = self._time() + self._site.minimum_pause_s
            self._pause_lost = False
            self._pause_reports.clear()
            self._foreign_at = None
        if self._pending:
            return
        self._requested.clear()
        self._after.clear()
        self._stopping_since.clear()
        self._off_needed.clear()
        self._owned = self._released = False
        self._phase, self._zone = "idle", None

    async def async_tick(self):
        if self.safe:
            self._observe_pause()
            return
        if self._lock.locked():
            return
        async with self._lock:
            try:
                if self._phase in _ACTIVE:
                    try:
                        await self._advance()
                    except _Interlock as exc:
                        self._trip(str(exc))
                    except Exception:
                        self._trip("control_failure")
                if self._phase not in _ACTIVE:
                    await self._stopping()
            except asyncio.CancelledError:
                self._trip("cancelled")
                raise

    async def async_stop(self, reason="operator_stop"):
        """Invalidate the pulse before waiting for a competing tick to finish."""
        self._trip(reason)
        async with self._lock:
            if not self.safe:
                await self._stopping()

    async def async_recover(self):
        """Stop an installation whose owner found a matching unfinished marker."""
        _require(self.safe and not self._lock.locked(), "busy")
        self._owned = True
        self._phase, self._reason = "stopping", "restart"
        # Delivery of pre-crash commands is unknown, even for apparently idle
        # channels. Require new OFF evidence for the entire owned manifold.
        self._off_needed.update((self._pump, *self._valves))
        await self.async_tick()
