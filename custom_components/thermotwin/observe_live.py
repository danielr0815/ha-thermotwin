"""Receive HA state events without dispatching services or modifying their entities."""

from __future__ import annotations

import asyncio
import json
import logging
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from functools import partial
from math import isfinite
from pathlib import Path

from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT
from homeassistant.components.weather.const import DATA_COMPONENT, WeatherEntityFeature
from homeassistant.core import HomeAssistant, callback, valid_entity_id
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_state_report_event,
    async_track_time_interval,
    async_track_utc_time_change,
)
from homeassistant.helpers.start import async_at_started

from . import room_forecast
from .comfort_live import ComfortPrograms
from .const import DOMAIN
from .installation import Installation
from .observe_forecast import ForecastArchive
from .observe_live_buffer import LiveBuffer, LiveReportStore
from .observe_meter import MeterJournal
from .observe_quality import PRESENCE_KINDS, build_quality_report, unmeasured_room_state
from .observe_shadow_diagnostics import (
    SHADOW_DIAGNOSTIC_INTERVAL,
    ShadowDiagnostics,
    open_contact,
    plan_rows,
)
from .observe_store import ObserveStore, signal_id_for_entity, utc_text
from .project_data import project_job
from .recorder_history import RecorderHistory
from .room_habits_live import Habits

_LOGGER = logging.getLogger(__name__)
_UNSET = object()
KINDS = {
    "co2", "humidity", "power",
    "room_temperature",
    "supply_temperature",
    "return_temperature",
    "outdoor_temperature",
    "pump_command",
    "valve_command",
    "pump_feedback",
    "valve_feedback",
    "window_contact",
    "presence_contact",
    "presence_state",
    "weather_forecast",
}
DEMO = (
    ("sensor", "room_temperature", "room_temperature", "main"),
    ("sensor", "neighbor_temperature", "room_temperature", "neighbor"),
    ("binary_sensor", "pump_on", "pump_command", None),
    ("binary_sensor", "valve_command", "valve_command", "main"),
    ("switch", "window_open", "window_contact", "main"),
    ("sensor", "valve_opening", "valve_feedback", "main"),
)


def _has_air_profile(profile):
    return (isinstance(profile, dict) and profile.get("schema_version") == 2
            and not profile.get("starter") and any(z.get("windows") or z.get("co2")
                                                   for z in profile.get("zones", {}).values()))


def _has_shadow_profile(profile):
    if not isinstance(profile, dict) or profile.get("schema_version") != 2:
        return False
    zones = profile.get("zones")
    return isinstance(zones, dict) and any(isinstance(zone, dict) and "shadow" in zone for zone in zones.values())


class LiveObserver:
    def __init__(self, hass: HomeAssistant, entry_id: str, *, project=None, observe_only=False) -> None:
        self.hass = hass
        self.pilot = None
        self.pilot_mode = False
        self.observe_only = observe_only
        self.entry_id = entry_id
        self._next_retention = None
        self._retention = getattr(project, "policy", None)
        self.directory = (
            project.observations if project else Path(hass.config.path(".storage", f"{DOMAIN}_observe_{entry_id}"))
        )
        self.bindings = {}
        self.listeners = {}
        self.since = {}
        self.pending = []
        self.pending_forecasts = []
        self.pending_coverage = []
        self.writer = None
        self.error = None
        self.closed = False
        self.stop_at = None
        self.cancel_observers = []
        self.lock = asyncio.Lock()
        self.comfort = ComfortPrograms(self) if observe_only else None
        self.installation = Installation(self) if observe_only else None
        self._stored_mappings = None
        self.recorder_history = RecorderHistory(hass, entry_id) if observe_only else None
        self.habits = Habits(self) if observe_only else None
        self._recorder_warmup = None
        self._settlement_rows = None
        self._live_buffer = LiveBuffer() if observe_only else None
        self._recorder_signals = set()
        self._previous_stable = None
        self.shadow_diagnostics = ShadowDiagnostics() if observe_only else None
        self._shadow_diagnostic_task = None
        self._shadow_diagnostic_running = False
        self._shadow_diagnostic_paused = False
        self._mpc = None
        self._night_caps = {}
        self._mpc_generation = 0
        self._shadow_ticks = 0
        self._diagnostic_profile = None
        self._diagnostic_previous_stable = None

    def _open(self):
        self.directory.mkdir(mode=0o700, exist_ok=True)
        self.meters = MeterJournal(self.directory / "meters.sqlite3")
        self.forecasts = ForecastArchive(self.directory / "forecasts.sqlite3")
        self.store = ObserveStore(self.directory / "observe.sqlite3", retention=self._retention)
        if self.observe_only:
            self.store.initialize_room_forecasts()
            self._night_caps = self.store.night_caps()
        self.report_store = LiveReportStore(self.store, self._live_buffer) if self._live_buffer else self.store
        return self.store.mappings()

    async def async_prepare_storage(self):
        """Validate and migrate journals before the controller resumes."""
        self._stored_mappings = await project_job(self.hass, self._open)

    async def async_start(self):
        if self._stored_mappings is None:
            await self.async_prepare_storage()
        stored, self._stored_mappings = self._stored_mappings, None
        if self.observe_only:
            stored = [binding for binding in stored if binding["source"] == "ha-local"]
        registry = er.async_get(self.hass)
        defaults = []
        existing = {(m["source"], m["signal_id"]): m for m in stored}
        for domain, key, kind, room_id in (() if self.observe_only else DEMO):
            entity = registry.async_get_entity_id(domain, DOMAIN, f"{self.entry_id}_{key}")
            if entity:
                binding = self._mapping(entity, kind, room_id)
                previous = existing.get((binding["source"], binding["signal_id"]))
                if previous is None:
                    defaults.append(binding)
                elif not previous.get("live"):
                    defaults.append(
                        self._next_version(previous, binding, datetime.now(timezone.utc))
                    )
        updated = []
        for i, binding in enumerate(stored):
            if not binding.get("live") or binding["source"] not in ("simulation", "ha-local"):
                continue
            registry_id = binding.get("registry_id")
            registered = registry.async_get(registry_id) if registry_id else None
            if registered and registered.entity_id != binding["entity_id"]:
                stored[i] = self._next_version(
                    binding,
                    dict(binding, entity_id=registered.entity_id),
                    datetime.now(timezone.utc),
                )
                updated.append(stored[i])
        await project_job(self.hass, self.store.put_mappings, [*updated, *defaults])
        try:
            for binding in [*stored, *defaults]:
                if binding.get("live") and binding["source"] in ("simulation", "ha-local"):
                    self.bindings[binding["signal_id"]] = binding
                    if binding["enabled"]:
                        self._attach(binding)
            self.cancel_observers.append(
                async_track_time_interval(self.hass, self._checkpoint, timedelta(minutes=1))
            )
            self.cancel_observers.append(
                self.hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, self._renamed)
            )
            if self.observe_only:
                await self.comfort.async_load()
                await self.installation.async_load()
                self.cancel_observers.append(
                    # Recorder summarizes the preceding hour shortly after the turn of the hour.
                    async_track_utc_time_change(self.hass, self._room_forecast_hour, minute=0, second=30)
                )
            await self.async_flush()
            if self.observe_only:
                self.cancel_observers.append(async_at_started(self.hass, self._start_recorder_warmup))
                self.cancel_observers.append(async_at_started(self.hass, self._start_shadow_diagnostics))
                self.cancel_observers.append(async_at_started(self.hass, self.installation.started))
        except BaseException:
            self._unsubscribe_all()
            self.closed = True
            raise

    def _mapping(self, entity_id, kind, room_id=None):
        if (
            not isinstance(entity_id, str)
            or not valid_entity_id(entity_id)
            or not isinstance(kind, str)
            or kind not in KINDS
        ):
            raise ValueError("Invalid entity or signal kind")
        if room_id is not None and not isinstance(room_id, str):
            raise ValueError("Invalid entity or signal kind")
        registry_entry = er.async_get(self.hass).async_get(entity_id)
        synthetic = registry_entry is not None and registry_entry.config_entry_id == self.entry_id
        if synthetic and self.observe_only:
            raise ValueError("Select an external Home Assistant entity")
        domain = entity_id.split(".", 1)[0]
        if kind == "humidity" and domain != "sensor":
            raise ValueError("Expected a relative humidity sensor")
        if ((kind == "presence_contact" and domain != "binary_sensor")
                or (kind == "presence_state" and domain != "sensor")):
            raise ValueError("Invalid presence sensor domain")
        if (kind == "weather_forecast") != (domain == "weather"):
            raise ValueError("Forecast bindings require a weather entity")
        if domain not in {
            "sensor",
            "binary_sensor",
            "number",
            "input_number",
            "switch",
            "input_boolean",
            "weather",
        }:
            raise ValueError("Unsupported heating observation domain")
        source = "simulation" if synthetic else "ha-local"
        return {
            "signal_id": signal_id_for_entity(
                source, entity_id, registry_entry.id if registry_entry else None
            ),
            "registry_id": registry_entry.id if registry_entry else None,
            "source": source,
            "origin": "synthetic" if synthetic else "observed",
            "entity_id": entity_id,
            "kind": kind,
            "room_id": room_id,
            "confirmed": synthetic,
            "critical": kind == "room_temperature",
            "enabled": True,
            "live": True,
            "value_type": "binary"
            if domain in {"binary_sensor", "switch", "input_boolean"}
            else "continuous",
            "unit": self.hass.states.get(entity_id).attributes.get("unit_of_measurement")
            if self.hass.states.get(entity_id)
            else None,
        }

    async def async_bind(self, options):
        async with self.lock:
            if self.stop_at or self.closed:
                raise ValueError("Observer is stopping")
            entity = options["entity_id"]
            binding = self._mapping(entity, options["kind"], options.get("room_id") or None)
            old = self.bindings.get(binding["signal_id"])
            if old is None:
                saved = await self.hass.async_add_executor_job(
                    lambda: self.store.mappings(
                        source=binding["source"], signal_ids=[binding["signal_id"]]
                    )
                )
                old = saved[0] if saved else None
            if self.hass.states.get(entity) is None and old is None:
                raise ValueError("Entity is unavailable for initial binding")
            maximum = options.get("max_age_seconds")
            if maximum is not None and (
                type(maximum) not in (int, float) or not isfinite(maximum) or maximum <= 0
            ):
                raise ValueError("Temperature age limit must be positive")
            if type(options.get("enabled", True)) is not bool:
                raise ValueError("Invalid enabled flag")
            binding.update(enabled=options.get("enabled", True), max_age_seconds=maximum)
            if old:
                binding = self._next_version(old, binding, datetime.now(timezone.utc))
            if binding["kind"] == "weather_forecast" and binding["enabled"]:
                weather = self._weather(entity)
                if weather is None or not (
                    weather.supported_features & WeatherEntityFeature.FORECAST_HOURLY
                ):
                    raise ValueError("Hourly forecasts are unavailable for this weather entity")
            await self._replace(binding)

    async def _checkpoint(self, now):
        async with self.lock:
            if not self.closed and not self.stop_at:
                await self.async_flush(end=now)
                if self.recorder_history is not None:
                    await self._check_recorder_storage(now)
                    await self._reconcile_room_forecasts(now)
                if self.observe_only and self._retention and (not self._next_retention or now >= self._next_retention):
                    try:
                        await project_job(self.hass, self._maintain_journals, now)
                    except Exception:
                        self._next_retention = now + timedelta(hours=1)
                        _LOGGER.exception("Live journal maintenance failed")
                    else:
                        self._next_retention = now + timedelta(days=1)

    def _maintain_journals(self, now):
        from .project_maintenance import maintain_wall

        maintain_wall(self.directory, self._retention(), now)

    @callback
    def _start_recorder_warmup(self, hass):
        self._recorder_warmup = hass.async_create_background_task(
            self._warm_recorder(), "ThermoTwin live Recorder warmup",
        )

    async def _warm_recorder(self):
        async with self.lock:
            if not self.closed and not self.stop_at:
                now = datetime.now(timezone.utc)
                await self._check_recorder_storage(now)
                await self._reconcile_room_forecasts(now)

    async def _reconcile_room_forecasts(self, now):
        cutoff = utc_text(now - timedelta(days=7))
        try:
            rows = self._settlement_rows
            if rows is None:
                rows = await project_job(self.hass, partial(
                    self.store.room_forecast_rows,
                    pending_before=utc_text(self.recorder_history.settlement_cutoff(now)), recover_at=utc_text(now),
                ), cutoff)
                if not rows:
                    return
            self._settlement_rows = rows
            end = max(room_forecast.utc(row["target_end"]) for row in rows)
            history = await self.recorder_history.async_read_settlement(
                self.bindings, {row["signal_id"] for row in rows},
                min(room_forecast.utc(row["target_start"]) for row in rows), end,
            )
            if self.recorder_history.settlement_pending:
                return
            self._settlement_rows = None
            retry = timedelta(minutes=5) if history is None else timedelta(hours=1)
            await project_job(self.hass, partial(
                room_forecast.settle_room_forecasts, history=history, defer_missing=history is None,
                retry_at=utc_text(now + retry),
                recorder_expected=self.recorder_history.settlement_signals(self.bindings, end),
            ), self.report_store, tuple(self.bindings.values()), rows, cutoff)
        except Exception:
            self._settlement_rows = None
            _LOGGER.exception("Could not reconcile archived passive room forecasts")

    async def _check_recorder_storage(self, cutoff):
        try:
            await self.recorder_history.async_probe(self.bindings, cutoff)
        except Exception:
            self.recorder_history.invalidate_proof()
            _LOGGER.debug("Could not verify Recorder for passive live storage")
        self._sync_recorder_routes(allow_enable=True)

    async def _room_forecast_history(self, cutoff, *, exact=False, profile=None, wait_pending=False, isolated=False):
        try:
            if profile is None:
                profile = await project_job(self.hass, self.store.room_forecast_profile)
            return await self.recorder_history.async_read(
                profile, self.bindings, cutoff, exact=exact, wait_pending=wait_pending,
            )
        except Exception:
            if isolated:
                raise ValueError("Recorder unavailable for isolated preview") from None
            self._previous_stable = None
            self._diagnostic_previous_stable = None
            self.recorder_history.invalidate_snapshot()
            _LOGGER.debug("Could not read Recorder for passive room forecasts")
            return {}

    @callback
    def _start_shadow_diagnostics(self, hass):
        if self.closed or self.stop_at:
            return
        self.cancel_observers.append(async_track_time_interval(
            hass, self._shadow_tick, timedelta(minutes=1),
        ))
        self._schedule_shadow_diagnostics()

    @callback
    def _shadow_tick(self, scheduled):
        self._shadow_ticks = (self._shadow_ticks + 1) % 5
        profile = self._diagnostic_profile or {}
        if not self._shadow_ticks or not self.pilot_mode and (_has_air_profile(profile) or "stability" in profile.get("shadow_joint", {})):
            self._schedule_shadow_diagnostics(scheduled)

    @callback
    def _schedule_shadow_diagnostics(self, _scheduled=None):
        if self.closed or self.stop_at or self._shadow_diagnostic_paused or (
            self._shadow_diagnostic_task is not None and not self._shadow_diagnostic_task.done()
        ):
            return
        self._shadow_diagnostic_task = self.hass.async_create_background_task(
            self._refresh_shadow_diagnostics(), "ThermoTwin SHADOW diagnostics",
        )

    @callback
    def async_pause_shadow_diagnostics(self):
        self._shadow_diagnostic_paused = True

    @callback
    def async_resume_shadow_diagnostics(self):
        self._shadow_diagnostic_paused = False
        if self._shadow_diagnostic_task is not None:
            self._schedule_shadow_diagnostics()

    async def _refresh_shadow_diagnostics(self, _scheduled=None):
        if self._shadow_diagnostic_running or not self.observe_only or self.closed or self.stop_at:
            return
        self._shadow_diagnostic_running = True
        try:
            async with self.lock:
                if not self.closed and not self.stop_at and not self._shadow_diagnostic_paused:
                    await self._calculate_shadow_diagnostics()
        finally:
            self._shadow_diagnostic_running = False

    def air_limit(self):
        from .room_air_advice import limit
        entry = self.hass.config_entries and self.hass.config_entries.async_get_entry(self.entry_id)
        return limit(entry.data.get("air_limit_ppm") if entry else None)

    def _mpc_options(self, profile, preview=None):
        if self.pilot_mode or not _has_shadow_profile(profile) or "stability" not in profile.get("shadow_joint", {}):
            return {}
        entry = self.hass.config_entries and self.hass.config_entries.async_get_entry(self.entry_id)
        stored = entry.data.get("pilot_manual_zones", []) if entry else []
        manual = (tuple(stored) if isinstance(stored, list) and all(isinstance(k, str) for k in stored)
                  else tuple(profile["zones"]))
        installation = getattr(self, "installation", None)
        survey = None
        if getattr(installation, "physics", None) and installation._active == profile:
            view = installation.physics.view()
            if view and not view.get("failed"):
                survey = view.get("result")
        return {"include_timeline": True, "mpc_context": dict(previous=self._mpc, manual=manual, preview=preview,
                                                               survey=survey,
                                                               night_caps=self._night_caps)}

    async def _calculate_shadow_diagnostics(self):
        now = datetime.now(timezone.utc)
        generation = self._mpc_generation
        profile = self._diagnostic_profile
        report, failed = {}, False
        bindings = [binding for binding in self.bindings.values() if binding["enabled"]]
        states = {b["entity_id"]: self.hass.states.get(b["entity_id"])
                  for b in bindings if self._is_bound_entity(b)}
        signal_rows = self.shadow_diagnostics.signal_rows(bindings, states, now)
        try:
            profile = await project_job(self.hass, self.store.room_forecast_profile)
            habits = self.habits.schedule(profile, now)
            if not _has_shadow_profile(profile) and (self.pilot_mode or not _has_air_profile(profile)):
                self._mpc = None
                if not self._shadow_diagnostic_paused:
                    self.shadow_diagnostics.async_publish({})
                self._diagnostic_profile = self._diagnostic_previous_stable = None
                return
            if profile != self._diagnostic_profile:
                self._diagnostic_previous_stable = None
                self._mpc = None
            self._diagnostic_profile = profile
            options = self._mpc_options(profile)
            if not self.pilot_mode:
                options.update(advice_limit=self.air_limit(), include_timeline=True)
            if options and habits:
                options["habits"] = (profile, *habits)
            await self.async_flush(end=now)
            history = await self._room_forecast_history(now, profile=profile)
            report = await project_job(
                self.hass, partial(
                    room_forecast.report, history=history, weather_archive=self.forecasts,
                    previous_stable=self._diagnostic_previous_stable, diagnostic_profile=profile,
                    allow_indoor_backup=not self.pilot_mode,
                    **self.comfort.options(), **options,
                ), self.report_store, now,
            )
            if generation != self._mpc_generation:
                self.hass.loop.call_soon(self._schedule_shadow_diagnostics)
                return
            candidate = report.get("mpc")
            if candidate and candidate.get("minute_verified") and not candidate.get("preview"):
                # A contact event discards pulses, never the agreed cap. Persist
                # only changed ceilings, independently of the volatile plan.
                caps = candidate.get("night_caps", {})
                if caps != self._night_caps:
                    await project_job(self.hass, self.store.save_night_caps, caps)
                    self._night_caps = caps
                    if generation != self._mpc_generation:
                        self.hass.loop.call_soon(self._schedule_shadow_diagnostics)
                        return
            self._mpc = candidate
            self._diagnostic_previous_stable = report.get("shadow_stable")
        except Exception:
            self._diagnostic_previous_stable = None
            self._mpc = None
            failed = True
            _LOGGER.exception("Could not calculate passive SHADOW diagnostics")
        if self._shadow_diagnostic_paused:
            return
        from .room_air_advice import sensors
        if not _has_shadow_profile(profile):
            if not self.pilot_mode and _has_air_profile(profile):
                # A restored profile alone is no evidence of an operational input.
                # Existing rows become unavailable until a contact or gas value returns.
                hints = report.get("air_advice")
                available = any(states.get(binding["entity_id"]) is not None
                                for binding in bindings if binding["kind"] in {"window_contact", "co2"}
                                and binding["signal_id"] in profile.get("signal_ids", {}).values())
                self.shadow_diagnostics.async_publish(sensors(hints, profile) if available else {})
            return
        contacts = set()
        entity_ids = {}
        for configured, signal in profile.get("signal_ids", {}).items():
            if binding := self.bindings.get(signal):
                entity_ids[configured] = binding["entity_id"]
                if binding["enabled"] and binding["kind"] == "window_contact":
                    if open_contact(binding, states.get(binding["entity_id"]), now):
                        contacts.add(configured)
        self.shadow_diagnostics.async_publish(
            sensors(report.get("air_advice"), profile) | plan_rows(profile, report, now, contacts, entity_ids, error=failed) | signal_rows,
        )

    def _sync_recorder_routes(self, *, allow_enable=False):
        now = datetime.now(timezone.utc)
        for key in self.since:
            routed = key in self._recorder_signals
            if not routed and not allow_enable:
                continue
            binding = self.bindings[key]
            supported = self.recorder_history.supports_live(binding)
            if supported != routed:
                boundary = self._switch_recorder_route(binding, now, supported)
                self._sample(binding, self.hass.states.get(binding["entity_id"]), boundary, boundary=True)

    def _switch_recorder_route(self, binding, now, recorder):
        key = binding["signal_id"]
        now = max(now, self.since[key])
        self._advance_coverage(key, now)
        if recorder:
            self._recorder_signals.add(key)
        else:
            self._recorder_signals.discard(key)
            self.recorder_history.forget_live(key)
        return now

    async def _room_forecast_hour(self, scheduled):
        async with self.lock:
            if self.closed or self.stop_at or not self.observe_only:
                return
            anchor = scheduled.replace(minute=0, second=0, microsecond=0)
            try:
                await self.async_flush(end=anchor)
                starter = self.installation.starter
                if (self.installation._active or {}).get("starter") or self.pilot_mode and self.installation.assignment():
                    starter.schedule()
                    await asyncio.shield(starter.task)
                history = await self._room_forecast_history(anchor, exact=True)
                if (
                    self.recorder_history.status in {"loading", "timeout", "error"}
                    and datetime.now(timezone.utc) < anchor + timedelta(seconds=100)
                ):
                    retry = await self._room_forecast_history(anchor, exact=True, wait_pending=True)
                    if self.recorder_history.status == "ready" or not history:
                        history = retry
                await project_job(
                    self.hass, partial(
                        room_forecast.tick, history=history,
                        recorder_through=self.recorder_history.settlement_cutoff(datetime.now(timezone.utc)),
                        recorder_complete=self.recorder_history.status == "ready",
                        recorder_expected=self.recorder_history.settlement_signals(self.bindings, anchor),
                        recorder_queried=self.recorder_history.exact_signals(anchor),
                        **({"starter_models": starter.snapshot()} if starter.models else {}),
                    ),
                    self.report_store, list(self.bindings.values()), anchor,
                )
            except Exception:
                self._previous_stable = None
                _LOGGER.exception("Could not process passive room forecasts")

        try:
            await self.installation.async_check_due()
        except Exception as error:
            _LOGGER.warning("Deferred ThermoTwin model comparison (%s)", type(error).__name__)

    async def async_room_forecast(self, *, change=False, profile=None, rehearsal=None, preview=None,
                                  expected_profile=_UNSET, confirm_program_loss=False):
        if preview is not None and (change or rehearsal is not None or self.pilot_mode):
            raise ValueError("Preview cannot change a profile or rehearse a pilot")
        async with self.lock:
            if rehearsal is not None and rehearsal["assignment"] != self.installation.assignment():
                raise ValueError("Installation changed. Review the current assignments.")
            if not self.observe_only or self.closed or self.stop_at:
                raise ValueError("Room forecasts are available only in the active OBSERVE mode")
            if change and self.pilot_mode:
                raise ValueError("Switch to OBSERVE to change the profile")
            if change and expected_profile is not _UNSET:
                # Match exactly the editable projection returned by room_forecast.report.
                # A periodic refresh must not silently rebase an open editor.
                stored = await project_job(self.hass, self.store.room_forecast_profile)
                public = ({"schema_version": 1, **{k: v for k, v in stored.items() if k != "signal_ids"}}
                          if stored else None)
                if expected_profile != public:
                    raise ValueError("Profile changed. Reload the current profile before editing.")
                if public and (profile is None or profile.get("schema_version") != public["schema_version"]
                               or not isinstance(profile.get("zones"), dict)
                               or not public["zones"].keys() <= profile["zones"].keys()):
                    if confirm_program_loss is not True:
                        raise ValueError("Confirm the possible loss of heating programs")
            try:
                if change:
                    self._mpc = None
                    self._previous_stable = None
                    normalized = room_forecast.validate_profile(profile) if profile is not None else None
                    try:
                        await project_job(
                            self.hass, self._save_room_forecast_profile, normalized, list(self.bindings.values()),
                        )
                    finally:
                        self.recorder_history.invalidate_snapshot()
                        await self.comfort.async_load()
                        await self.installation.async_refresh_profile()
                        self.installation.starter.schedule()
                    if not self.pilot_mode:
                        self._schedule_shadow_diagnostics()
                now = datetime.now(timezone.utc)
                generation = self._mpc_generation
                await self.async_flush(end=now)
                active = await project_job(self.hass, self.store.room_forecast_profile)
                if preview is None:
                    history = await self._room_forecast_history(now, profile=active)
                else:
                    history = await self._room_forecast_history(now, profile=active, isolated=True)
                options = {"history": history, "weather_archive": self.forecasts, "include_timeline": True,
                           **self.comfort.options()}
                if preview is not None:
                    from .room_adaptive import validate_preview

                    validate_preview(preview, active, now)
                    options.update(self._mpc_options(active, preview))
                    if "mpc_context" not in options:
                        raise ValueError("Missing stable SHADOW profile")
                if not self.pilot_mode and rehearsal is None and _has_air_profile(active):
                    options["advice_limit"] = self.air_limit()
                if rehearsal is None and (habits := self.habits.schedule(active, now)):
                    options["habits"] = (active, *habits)
                if self.installation.starter.models:
                    options["starter_models"] = self.installation.starter.snapshot()
                if self._previous_stable is not None:
                    options["previous_stable"] = self._previous_stable
                if self.pilot_mode:
                    options["allow_indoor_backup"] = False
                if rehearsal is not None:
                    options["pilot_limits"] = rehearsal["limits"]
                report = await project_job(
                    self.hass, partial(room_forecast.report, **options), self.report_store, now,
                )
                report["mode"] = "PILOT" if self.pilot_mode else "OBSERVE"
                if (report.get("profile") or {}).get("schema_version") == 2:
                    report["recorder_status"] = self.recorder_history.status
                if rehearsal is not None:
                    from . import room_pilot

                    evidence = self.installation.pilot_evidence()
                    return await project_job(self.hass, partial(
                        room_pilot.preview, report, rehearsal["zones"], rehearsal["limits"], now=now,
                        evidence=evidence))
                if preview is not None:
                    if generation != self._mpc_generation:
                        raise ValueError("SHADOW inputs changed during preview")
                    return report
                if not self.pilot_mode and self._mpc and active == self._diagnostic_profile:
                    stored = self._mpc
                    stable = report.get("shadow_stable")
                    if not stable or stored.get("revision") != stable["stability"]["revision"]:
                        report["mpc"] = dict(status="blocked", zones={}, as_of=utc_text(now))
                    elif now - datetime.fromisoformat(stored["as_of"]) > 2 * SHADOW_DIAGNOSTIC_INTERVAL:
                        report["mpc"] = stored | dict(status="stale", complete=False)
                    else:
                        report["mpc"] = stored
                self._sync_recorder_routes()
                active = {key for key in self.since if self.bindings[key]["kind"] != "weather_forecast"}
                recorder_signals = len(active & self._recorder_signals)
                report["storage"] = {
                    "recorder_signals": recorder_signals, "journal_signals": len(active) - recorder_signals,
                }
                # The client receives its own object. Only this process holds the remembered plan.
                self._previous_stable = deepcopy(report.get("shadow_stable"))
            except BaseException:
                if rehearsal is None and preview is None:
                    self._previous_stable = None
                raise
            return report

    def _save_room_forecast_profile(self, normalized, bindings):
        if normalized:
            normalized = room_forecast.bind_profile(normalized, bindings, self.store.room_forecast_profile())
        self.store.put_room_forecast_profile(normalized)

    async def _renamed(self, event):
        old_name = event.data.get("old_entity_id")
        if not old_name:
            return
        async with self.lock:
            for old in list(self.bindings.values()):
                if self.stop_at or self.closed or old["entity_id"] != old_name:
                    continue
                registered = er.async_get(self.hass).async_get(event.data["entity_id"])
                if registered and old.get("registry_id") == registered.id:
                    await self._replace(
                        self._next_version(
                            old, dict(old, entity_id=registered.entity_id), event.time_fired
                        )
                    )

    @staticmethod
    def _next_version(old, new, observed_at):
        aliases = list(old.get("aliases", []))
        if new["entity_id"] != old["entity_id"]:
            aliases.append(
                {
                    "entity_id": old["entity_id"],
                    "from": aliases[-1]["until"] if aliases else None,
                    "until": utc_text(observed_at),
                }
            )
        return dict(
            new,
            aliases=aliases,
            effective_from=utc_text(observed_at),
            config_version=old.get("config_version", 1) + 1,
        )

    def _is_bound_entity(self, binding):
        if not binding.get("registry_id"):
            return True
        registered = er.async_get(self.hass).async_get(binding["entity_id"])
        return registered is not None and registered.id == binding["registry_id"]

    async def _replace(self, mapping):
        key = mapping["signal_id"]
        await self.async_flush()
        await project_job(self.hass, self.store.put_mappings, [mapping])
        if key in self.since:
            self._advance_coverage(key, datetime.now(timezone.utc))
        self._detach(key)
        self.bindings[key] = mapping
        if self.recorder_history is not None:
            self.recorder_history.invalidate_snapshot()
            self.recorder_history.forget_live(key)
        if mapping["enabled"]:
            self._attach(mapping)

    def _weather(self, entity_id):
        component = self.hass.data.get(DATA_COMPONENT)
        return component.get_entity(entity_id) if component else None

    def _attach(self, binding):
        key, entity = binding["signal_id"], binding["entity_id"]
        start = datetime.now(timezone.utc)
        self.since[key] = start
        unsub = self.listeners[key] = []
        if binding["kind"] == "weather_forecast":
            provider = unsubscribe_forecast = None

            @callback
            def release_forecast():
                nonlocal provider, unsubscribe_forecast
                provider = None
                if unsubscribe_forecast:
                    unsubscribe_forecast()
                    unsubscribe_forecast = None

            @callback
            def listen_forecast(_event=None):
                nonlocal provider, unsubscribe_forecast
                weather = self._weather(entity) if self._is_bound_entity(binding) else None
                if weather is provider:
                    return
                release_forecast()
                if weather is None or not (
                    weather.supported_features & WeatherEntityFeature.FORECAST_HOURLY
                ):
                    return

                @callback
                def collect(points):
                    if provider is not weather:
                        return
                    reported_at = datetime.now(timezone.utc)
                    received = utc_text(reported_at)
                    state = self.hass.states.get(entity)
                    unit = state.attributes.get("temperature_unit") if state else None
                    for point in points or ():
                        if isinstance(point, dict) and point.get("temperature") is not None:
                            if self.shadow_diagnostics is not None:
                                self.shadow_diagnostics.remember(key, reported_at)
                            self.pending_forecasts.append(
                                {
                                    "signal_id": key,
                                    "source": binding["source"],
                                    "origin": binding["origin"],
                                    "issued_at": None,
                                    "received_at": received,
                                    "valid_at": point.get("datetime"),
                                    "value": point["temperature"],
                                    "unit": unit,
                                }
                            )
                    self._schedule()

                provider = weather
                unsubscribe_forecast = weather.async_subscribe_forecast("hourly", collect)
                self.hass.async_create_task(weather.async_update_listeners({"hourly"}))

            unsub.append(async_track_state_change_event(self.hass, entity, listen_forecast))
            unsub.append(release_forecast)
            listen_forecast()
            return

        @callback
        def sample(event):
            self._sample(
                binding,
                event.data["new_state"],
                event.time_fired,
                old_state=event.data.get("old_state"),
                reported_at=event.data.get("last_reported"),
            )

        @callback
        def changed(event):
            old, new = event.data.get("old_state"), event.data.get("new_state")
            if (self.observe_only and not self.pilot_mode and self._diagnostic_profile
                    and binding["kind"] in room_forecast.STEP_KINDS
                    and getattr(old, "state", None) != getattr(new, "state", None)):
                self._mpc_generation += 1
                self._mpc = None
                self._schedule_shadow_diagnostics()
            sample(event)
            if self.observe_only and not self.pilot_mode and self._diagnostic_profile and binding["kind"] == "co2":
                def reached(state):
                    try:
                        return float(state.state) >= self.air_limit()
                    except (AttributeError, ValueError, TypeError):
                        return False
                if reached(old) != reached(new):
                    # An in-flight report predates this threshold crossing.
                    # Discard its publication and coalesce the follow-up.
                    self._mpc_generation += 1
                    self._schedule_shadow_diagnostics()

        unsub.extend(
            (
                async_track_state_change_event(self.hass, entity, changed),
                async_track_state_report_event(self.hass, entity, sample),
            )
        )
        self._sample(binding, self.hass.states.get(entity), start, boundary=True)

    def _sample(self, binding, state, now, *, old_state=None, reported_at=None, boundary=False):
        # The attachment instant establishes an availability boundary. Preserve the actual last
        # measurement time as well, so reconnecting cannot make a stale temperature fresh.
        if not self._is_bound_entity(binding):
            state = old_state = None
        key = binding["signal_id"]
        observed_at = now if boundary or state is None else reported_at or state.last_updated
        if self.shadow_diagnostics is not None:
            self.shadow_diagnostics.observe_state(binding, state, reported_at, now, boundary=boundary)
        in_recorder = key in self._recorder_signals
        if in_recorder and not self.recorder_history.supports_live(binding):
            observed_at = self._switch_recorder_route(binding, observed_at, False)
            if not boundary:
                self._sample(binding, state if reported_at else old_state, observed_at, boundary=True)
            in_recorder = False
        item = {
            "source": binding["source"],
            "signal_id": binding["signal_id"],
            "entity_id": binding["entity_id"],
            "source_kind": "ha_live",
            "origin": binding["origin"],
            "config_version": binding.get("config_version", 1),
            "event_at": utc_text(observed_at),
            "received_at": utc_text(datetime.now(timezone.utc)),
            "boundary": boundary,
            "state": state.state if state else None,
            "old_state": old_state.state if old_state else None,
            "measurement_at": utc_text(
                reported_at or (state.last_reported if boundary else state.last_updated)
            )
            if state
            else None,
        }
        if binding["kind"] in PRESENCE_KINDS and state and state.attributes.get("restored"):
            # LiveBuffer drops arbitrary attributes. Retain the evidence flag only.
            item["restored"] = True
        if binding["kind"] == "room_temperature" and state and unmeasured_room_state(state.attributes):
            item["state"] = "unknown"
        if reported_at:
            item["event_role"] = "report"
        if in_recorder:
            item["unit"] = state.attributes.get(ATTR_UNIT_OF_MEASUREMENT) if state else None
            self._live_buffer.append(item, binding)
            self._schedule()
            return
        raw = json.loads(state.as_dict_json) if state else {}
        self.pending.append(item | {"raw": raw, "attributes": raw.get("attributes", {})})
        self._schedule()

    def _schedule(self):
        if (
            not self.closed and (self.pending or self.pending_forecasts or self.pending_coverage)
            and (self.writer is None or self.writer.done())
        ):
            self.writer = self.hass.async_create_task(self._write(), "Heating observation journal")

    async def _write(self):
        while self.pending or self.pending_forecasts or self.pending_coverage:
            samples, points, coverage = self.pending, self.pending_forecasts, self.pending_coverage
            self.pending, self.pending_forecasts, self.pending_coverage = [], [], []
            try:
                if samples:
                    await project_job(self.hass, self.store.append_events, samples)
                if points:
                    await project_job(self.hass, self.forecasts.append_delivery, points)
                if coverage:
                    await project_job(self.hass, self.store.put_coverage, coverage)
            except Exception:
                self.pending[:0] = samples
                self.pending_forecasts[:0] = points
                self.pending_coverage[:0] = coverage
                self.error = "journal_write_failed"
                _LOGGER.exception("Could not save the heating observation batch")
                return
            self.error = None

    def _advance_coverage(self, key, end):
        start = self.since[key]
        binding = self.bindings[key]
        if start >= end or binding["kind"] == "weather_forecast":
            return
        record = {
            **{name: binding[name] for name in ("entity_id", "signal_id", "origin", "source")},
            "start": utc_text(start),
            "end": utc_text(end),
            "complete": True,
            "config_version": binding.get("config_version", 1),
            "source_kind": "ha_live",
            "reason": "subscribed_ha_state_stream",
        }
        if key in self._recorder_signals:
            self._live_buffer.put_coverage(record)
        else:
            self.pending_coverage.append(record)
        self.since[key] = end

    async def async_flush(self, *, end=None):
        end = end or datetime.now(timezone.utc)
        if self.recorder_history is not None and not self.stop_at:
            self._sync_recorder_routes()
        for key in self.since:
            self._advance_coverage(key, end)
        if self._live_buffer is not None:
            self._live_buffer.prune(end)
        self._schedule()
        if self.writer:
            await asyncio.shield(self.writer)
        if self.error:
            raise ValueError("Heating journal could not be written")

    def _detach(self, key):
        for unsubscribe in self.listeners.pop(key, ()):
            unsubscribe()
        self.since.pop(key, None)
        self._recorder_signals.discard(key)
        if self.shadow_diagnostics is not None:
            self.shadow_diagnostics.forget(key)

    def _unsubscribe_all(self):
        if self.comfort:
            self.comfort.close()
        if self._shadow_diagnostic_task is not None:
            self._shadow_diagnostic_task.cancel()
            self._shadow_diagnostic_task = None
        if self._recorder_warmup is not None:
            self._recorder_warmup.cancel()
            self._recorder_warmup = None
        if self.recorder_history is not None:
            self.recorder_history.clear()
        for unsubscribe in self.cancel_observers:
            unsubscribe()
        self.cancel_observers.clear()
        for callbacks in self.listeners.values():
            for unsubscribe in callbacks:
                unsubscribe()
        self.listeners.clear()

    async def async_stop(self, _event=None):
        self.async_pause_shadow_diagnostics()
        if self.habits:
            await self.habits.close()
        if self.installation:
            await self.installation.async_close()
        async with self.lock:
            if self.closed:
                return
            if self.stop_at is None:
                self.stop_at = datetime.now(timezone.utc)
                self._previous_stable = None
                self._unsubscribe_all()
            # Preserve the last subscribed instant across a transient SQLite write failure.
            await self.async_flush(end=self.stop_at)
            self.closed = True
            self.since.clear()

    async def async_report(self):
        async with self.lock:
            end = self.stop_at or datetime.now(timezone.utc)
            start = end - timedelta(hours=1)
            await self.async_flush(end=end)
            bindings = list(self.bindings.values())

            def read():
                reports = {}
                for source in ("simulation", "ha-local"):
                    active = [
                        b
                        for b in bindings
                        if b["source"] == source and b["kind"] != "weather_forecast"
                    ]
                    ids = [b["signal_id"] for b in active]
                    if not ids:
                        continue
                    active, events, coverage = self.report_store.report_inputs(
                        start, end, source=source, signal_ids=ids
                    )
                    reports.update(
                        build_quality_report(
                            active, events, start, end, coverage=coverage, include_phases=False
                        )["bindings"]
                    )
                return {
                    "mode": "PILOT" if self.pilot_mode else "OBSERVE",
                    "start": utc_text(start),
                    "end": utc_text(end),
                    "bindings": bindings,
                    "quality": reports,
                    "meters": self.meters.report(),
                    "forecasts": self.forecasts.status(
                        end,
                        end + timedelta(days=2),
                        signal_ids=[
                            b["signal_id"]
                            for b in bindings
                            if b["kind"] == "weather_forecast" and b["enabled"]
                        ],
                    ),
                    "physical_control_enabled": self.pilot_mode,
                }

            return await self.hass.async_add_executor_job(read)

    async def async_record_meter(self, reading):
        async with self.lock:
            if self.stop_at or self.closed:
                raise ValueError("Observer is stopping")
            await project_job(self.hass, self.meters.record, reading)
