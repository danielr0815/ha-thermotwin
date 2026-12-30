"""Verify point-in-time archive reads for passive SHADOW planning."""

import asyncio
from datetime import datetime, timedelta, timezone
from threading import get_ident
from types import SimpleNamespace

from homeassistant.components.weather import WeatherEntity
from homeassistant.components.weather.const import DATA_COMPONENT, WeatherEntityFeature
from homeassistant.core import HomeAssistant

from custom_components.thermotwin import room_forecast
from custom_components.thermotwin.observe_forecast import ForecastArchive, hourly_weather
from custom_components.thermotwin.observe_live import LiveObserver


HOUR = timedelta(hours=1)
ANCHOR = datetime(2026, 12, 27, 12, tzinfo=timezone.utc)
NOW = ANCHOR + timedelta(minutes=15)
BINDING = {
    "entity_id": "weather.local", "signal_id": "local", "kind": "weather_forecast",
    "source": "ha-local", "origin": "observed", "enabled": True,
}


def _point(offset, value, **fields):
    return {
        "signal_id": "local", "source": "ha-local", "origin": "observed",
        "issued_at": ANCHOR, "received_at": NOW, "valid_at": ANCHOR + offset * HOUR,
        "value": value, "unit": "°C",
    } | fields


def test_hourly_weather_selects_exact_targets_known_at_report(tmp_path):
    archive = ForecastArchive(tmp_path / "weather #1.sqlite3")
    archive.append_many([
        _point(0, 0, received_at=ANCHOR),
        _point(1, 7, received_at=ANCHOR),
        _point(1, 8),
        _point(1, 9, issued_at=NOW, received_at=NOW + timedelta(seconds=1)),
        _point(2, 20, received_at=NOW + timedelta(seconds=1)),
        _point(2, 21, origin="synthetic"),
        _point(2, 22, source="other-provider"),
        _point(2, 23, signal_id="other-signal"),
        _point(3.5, 35),
        _point(24, 50, unit="°F", issued_at=None),
        _point(25, 30),
    ])

    assert hourly_weather(archive, [BINDING], ANCHOR, NOW) == {1: 8.0, 24: 10.0}
    assert hourly_weather(archive, [BINDING], ANCHOR, NOW + timedelta(seconds=1)) == {
        1: 9.0, 2: 20.0, 24: 10.0,
    }


def test_hourly_weather_requires_one_active_observed_local_binding(tmp_path):
    archive = ForecastArchive(tmp_path / "forecasts.sqlite3")
    archive.append(_point(1, 8))
    other = BINDING | {"signal_id": "other", "entity_id": "weather.other"}
    assert hourly_weather(archive, [], ANCHOR, NOW) == {}
    assert hourly_weather(archive, [BINDING, other], ANCHOR, NOW) == {}

    inactive = (
        other | {"enabled": False},
        other | {"source": "other-provider"},
        other | {"origin": "synthetic"},
        other | {"kind": "outdoor_temperature"},
        other | {"effective_from": NOW + HOUR},
    )
    assert hourly_weather(archive, inactive, ANCHOR, NOW) == {}
    assert hourly_weather(archive, [BINDING, *inactive], ANCHOR, NOW) == {1: 8.0}


def test_hourly_weather_omits_ambiguous_and_invalid_points(tmp_path):
    archive = ForecastArchive(tmp_path / "forecasts.sqlite3")
    archive.append_many([
        _point(1, 9, received_at=ANCHOR), _point(1, 10), _point(1, 11),
        _point(2, 3, unit=None), _point(3, 3, unit="m/s"),
        _point(4, True), _point(5, {"value": 8}), _point(6, "Infinity"),
        _point(7, 80), _point(8, -150), _point(9, -4),
    ])
    assert hourly_weather(archive, [BINDING], ANCHOR, NOW) == {9: -4.0}


def test_hourly_weather_tolerates_unavailable_archive_without_recreating_it(tmp_path):
    path = tmp_path / "forecasts.sqlite3"
    archive = ForecastArchive(path)
    assert hourly_weather(None, [BINDING], ANCHOR, NOW) == {}
    path.unlink()
    assert hourly_weather(archive, [BINDING], ANCHOR, NOW) == {}
    assert not path.exists()


def test_live_room_forecast_passes_archived_ha_weather_to_existing_executor(tmp_path, monkeypatch):
    (tmp_path / ".storage").mkdir()

    async def exercise():
        hass = HomeAssistant(str(tmp_path))
        observer = LiveObserver(hass, "rolling_weather", observe_only=True)
        await observer.async_prepare_storage()
        try:
            anchor = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)

            class LocalWeather(WeatherEntity):
                _attr_unique_id = "rolling_local_forecast"
                _attr_name = "Rolling Local Weather"
                _attr_native_temperature_unit = "°C"
                _attr_supported_features = WeatherEntityFeature.FORECAST_HOURLY
                _attr_should_poll = False
                requests = 0

                async def async_forecast_hourly(self):
                    self.requests += 1
                    return [{"datetime": (anchor + 2 * HOUR).isoformat(), "native_temperature": 10}]

            weather = LocalWeather()
            weather.hass = hass
            weather.entity_id = BINDING["entity_id"]
            hass.data[DATA_COMPONENT] = SimpleNamespace(get_entity={weather.entity_id: weather}.get)
            hass.states.async_set(weather.entity_id, "sunny", {"temperature_unit": "°C"})
            await observer._replace(BINDING | {"live": True})
            await hass.async_block_till_done()
            requests = weather.requests
            assert requests > 0
            event_loop_thread = get_ident()

            def report(store, now, *, history, weather_archive, include_timeline):
                assert include_timeline is True
                assert get_ident() != event_loop_thread
                assert weather_archive is observer.forecasts
                return {"weather": hourly_weather(weather_archive, store.mappings(), anchor, now)}

            monkeypatch.setattr(room_forecast, "report", report)
            assert (await observer.async_room_forecast())["weather"] == {2: 10.0}
            assert weather.requests == requests
        finally:
            await observer.async_stop()

    asyncio.run(asyncio.wait_for(exercise(), timeout=10))
