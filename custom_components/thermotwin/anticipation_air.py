"""Local recommendations for manual ventilation based on independent air channels."""

from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from math import exp, isfinite
from zoneinfo import ZoneInfo

from .observe_store import utc_text


@dataclass(frozen=True)
class AirRule:
    trigger: float
    target: float
    minimum_s: int = 120
    critical: float | None = None

    def __post_init__(self):
        if any(type(value) not in (int, float) or not isfinite(value)
               for value in (self.trigger, self.target)):
            raise ValueError("invalid air threshold")
        if self.target >= self.trigger or type(self.minimum_s) is not int or self.minimum_s < 0:
            raise ValueError("air threshold requires a lower recovery target and a nonnegative dwell")
        if self.critical is not None and (
            type(self.critical) not in (int, float) or not isfinite(self.critical) or self.critical < self.trigger
        ):
            raise ValueError("invalid critical air threshold")


_DEFAULT_RULES = {
    "co2": AirRule(1200, 900, critical=2500),
    "humidity": AirRule(65, 58),
    "temperature": AirRule(25, 23),
    "pm25": AirRule(25, 15),
}
_CHANNELS = {
    "co2_ppm": (0, 100000), "relative_humidity_pct": (0, 100), "outdoor_relative_humidity_pct": (0, 100),
    "temperature_c": (-70, 65), "outdoor_temperature_c": (-70, 65),
    "pm25_ug_m3": (0, 10000), "outdoor_pm25_ug_m3": (0, 10000),
    "surface_temperature_c": (-70, 100), "voc_index": (0, 10000),
}


def _reading(channels, key):
    value = channels.get(key)
    low, high = _CHANNELS[key]
    if value is not None and (type(value) not in (int, float) or not low <= value <= high):
        raise ValueError(f"invalid value for {key}")
    return value


def absolute_humidity(temperature_c, relative_humidity_pct):
    """Magnus saturation approximation converted with vapor gas constant, in g/m³."""
    temperature = _reading({"temperature_c": temperature_c}, "temperature_c")
    humidity = _reading({"relative_humidity_pct": relative_humidity_pct}, "relative_humidity_pct")
    vapor_pressure_hpa = 6.112 * exp(17.62 * temperature / (243.12 + temperature)) * humidity / 100
    return 216.7 * vapor_pressure_hpa / (273.15 + temperature)


def _seconds_since_midnight(value):
    if not isinstance(value, str) or len(value) != 5 or value[2] != ":":
        raise ValueError("quiet hours must use HH:MM")
    hours, minutes = value.split(":")
    if not (hours.isdecimal() and minutes.isdecimal() and 0 <= int(hours) < 24 and 0 <= int(minutes) < 60):
        raise ValueError("invalid quiet hours")
    return int(hours) * 3600 + int(minutes) * 60


@dataclass(frozen=True)
class AirSettings:
    rules: dict = field(default_factory=lambda: dict(_DEFAULT_RULES))
    cooldown_s: int = 1800
    validity_s: int = 900
    notification_channel: str | None = None
    quiet_hours: tuple[str, str] | None = None
    time_zone: str = "UTC"

    def __post_init__(self):
        if set(self.rules) != set(_DEFAULT_RULES) or any(not isinstance(rule, AirRule) for rule in self.rules.values()):
            raise ValueError("invalid air channel rules")
        if any(type(value) is not int or value <= 0 for value in (self.cooldown_s, self.validity_s)):
            raise ValueError("invalid recommendation timing")
        if self.notification_channel is not None and (
            not isinstance(self.notification_channel, str) or not self.notification_channel.strip()
        ):
            raise ValueError("invalid notification channel")
        ZoneInfo(self.time_zone)
        if self.quiet_hours is not None:
            start, end = self.quiet_hours
            if _seconds_since_midnight(start) == _seconds_since_midnight(end):
                raise ValueError("quiet hours must have distinct start and end")

    @classmethod
    def from_dict(cls, data):
        values = dict(data)
        rules = dict(_DEFAULT_RULES)
        for channel, rule in values.pop("rules", {}).items():
            if channel not in rules:
                raise ValueError("unknown air rule")
            rules[channel] = AirRule(**dict(asdict(rules[channel]), **rule))
        if values.get("quiet_hours") is not None:
            values["quiet_hours"] = tuple(values["quiet_hours"])
        return cls(rules=rules, **values)


def _quiet(at, settings):
    if settings.quiet_hours is None:
        return False
    start, end = map(_seconds_since_midnight, settings.quiet_hours)
    local = at.astimezone(ZoneInfo(settings.time_zone))
    value = local.hour * 3600 + local.minute * 60 + local.second
    return start <= value < end if start < end else value >= start or value < end


def _channels(values):
    indoor = {key: _reading(values, key) for key in _CHANNELS}
    outside, temperature = indoor["outdoor_temperature_c"], indoor["temperature_c"]
    humidity, outside_humidity = indoor["relative_humidity_pct"], indoor["outdoor_relative_humidity_pct"]
    pm, outside_pm = indoor["pm25_ug_m3"], indoor["outdoor_pm25_ug_m3"]
    internal_av = absolute_humidity(temperature, humidity) if None not in (temperature, humidity) else None
    external_av = absolute_humidity(outside, outside_humidity) if None not in (outside, outside_humidity) else None
    vocab = values.get("voc_device_id")
    return {
        "co2": {"value": indoor["co2_ppm"], "unit": "ppm", "outdoor_benefit": None},
        "humidity": {"value": humidity, "unit": "%", "indoor_absolute_g_m3": internal_av,
                     "outdoor_absolute_g_m3": external_av, "method": "absolute_humidity_magnus",
                     "pressure_assumption": "not_required_for_absolute_humidity",
                     "surface_temperature_available": indoor["surface_temperature_c"] is not None,
                     "outdoor_benefit": internal_av > external_av if None not in (internal_av, external_av) else None},
        "temperature": {"value": temperature, "unit": "°C", "outdoor_value": outside,
                        "outdoor_benefit": temperature > outside if None not in (temperature, outside) else None},
        "pm25": {"value": pm, "unit": "µg/m³", "outdoor_value": outside_pm,
                 "outdoor_benefit": pm > outside_pm if None not in (pm, outside_pm) else None},
        "voc": {"value": indoor["voc_index"], "unit": "device_index", "device_id": vocab,
                "status": "device_specific" if indoor["voc_index"] is not None else "unavailable"},
    }


class AirAssist:
    """Track threshold dwell and communications independently of debounced contacts."""

    def __init__(self, settings=None):
        self.settings = settings or AirSettings()
        self.rooms = {}
        self.log = []

    def configure(self, settings):
        if self.settings.rules != settings.rules:
            for room in self.rooms.values():
                room["thresholds"].clear()
        self.settings = settings

    def _emit(self, state, at, room, reason, action, *, critical=False, episode=None):
        key = reason
        previous = state["last_sent"].get(key)
        if previous is not None and (at - datetime.fromisoformat(previous)).total_seconds() < self.settings.cooldown_s:
            if not critical or state["last_critical"].get(key):
                return None
        if _quiet(at, self.settings) and not critical:
            return None
        issued_at = utc_text(at)
        item = {
            "id": f"{room}:{key}:{issued_at}",
            "room": room, "reason": reason, "action": action, "critical": critical,
            "issued_at": issued_at,
            "valid_until": utc_text(at + timedelta(seconds=self.settings.validity_s)),
            "notification_channel": self.settings.notification_channel,
        }
        if episode is not None:
            item["observed_episode"] = episode
        state["last_sent"][key] = issued_at
        state["last_critical"][key] = critical
        self.log.append(item)
        self.log[:] = self.log[-256:]
        return dict(item)

    def update(self, at, room, channels, *, window_mode="closed", window_episode=None, short_until=None):
        at = datetime.fromisoformat(utc_text(at))
        statuses = _channels(channels)
        state = self.rooms.setdefault(room, {
            "at": None, "thresholds": {}, "last_sent": {}, "last_critical": {}, "closure_episode": None,
        })
        if state["at"] is not None and utc_text(at) < state["at"]:
            raise ValueError("air assessment cannot precede prior observations")
        state["at"] = utc_text(at)
        hints = []
        for name, rule in self.settings.rules.items():
            status = statuses[name]
            value = status["value"]
            tracker = state["thresholds"].get(name)
            if value is None or value <= rule.target:
                tracker = None
                state["thresholds"].pop(name, None)
            elif tracker is None and value >= rule.trigger:
                tracker = state["thresholds"][name] = utc_text(at)
            if tracker is not None and value < rule.trigger and not isinstance(tracker, dict):
                # Before the dwell is met, dropping below the trigger resets the clock.
                if (at - datetime.fromisoformat(tracker)).total_seconds() < rule.minimum_s:
                    tracker = None
                    state["thresholds"].pop(name, None)
            active = isinstance(tracker, dict) or (
                tracker is not None and (at - datetime.fromisoformat(tracker)).total_seconds() >= rule.minimum_s
            )
            critical = value is not None and rule.critical is not None and value >= rule.critical
            if active:
                state["thresholds"][name] = {"active": True}
            status.update(status="unavailable" if value is None else
                          "active" if active or critical else "pending" if tracker else "normal",
                          trigger=rule.trigger, target=rule.target, minimum_s=rule.minimum_s)
            if not (active or critical) or window_mode not in {"closed", "recovery"}:
                continue
            if name == "co2" or status["outdoor_benefit"] is True:
                action = "consider_short_ventilation"
            elif name == "pm25":
                action = "check_particle_sources_and_outdoor_air"
            else:
                action = "check_conditions_before_ventilation"
            hint = self._emit(state, at, room, f"{name}_above_target", action, critical=critical)
            if hint is not None:
                hints.append(hint)

        if (window_mode in {"short", "long"} and window_episode is not None and
            state["closure_episode"] != window_episode):
            evaluated = [statuses[name] for name in self.settings.rules if statuses[name]["value"] is not None]
            reached = bool(evaluated) and all(status["value"] <= status["target"] for status in evaluated)
            expiring = short_until is not None and utc_text(at) >= utc_text(short_until)
            if reached or expiring or window_mode == "long":
                reason = "short_ventilation_limit" if expiring or window_mode == "long" else "air_targets_reached"
                hint = self._emit(state, at, room, reason, "consider_closing_windows", episode=window_episode)
                if hint is not None:
                    hints.append(hint)
                    state["closure_episode"] = window_episode
        return {"room": room, "observed_window_mode": window_mode, "observed_episode": window_episode,
                "channels": statuses, "recommendations": hints}

    def acknowledge(self, at, room, recommendation_id, response):
        if response not in {"acknowledged", "dismissed", "reported_open"}:
            raise ValueError("invalid resident response")
        now = utc_text(at)
        for item in self.log:
            if item["id"] == recommendation_id and item["room"] == room:
                if not item["issued_at"] <= now < item["valid_until"]:
                    raise ValueError("recommendation has expired or not been issued")
                prior = item.get("resident_response")
                if prior is not None and prior != response:
                    raise ValueError("recommendation already has a different response")
                if prior is None:
                    item.update(resident_response=response, response_at=now)
                return dict(item)
        raise ValueError("unknown recommendation")

    def snapshot(self):
        return {"settings": asdict(self.settings), "rooms": self.rooms, "log": self.log}

    @classmethod
    def restore(cls, data):
        result = cls(AirSettings.from_dict(data["settings"]))
        result.rooms = data["rooms"]
        result.log = data["log"]
        return result
