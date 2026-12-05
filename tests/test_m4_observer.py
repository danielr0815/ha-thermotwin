"""M4 causal estimation, immutable free forecasts, quality and M2 event replay."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
import json

import pytest

from custom_components.thermotwin.model_archive import (
    HORIZON_SECONDS,
    ForecastActual,
    ModelForecastArchive,
    calibrate_bands,
    forecast_metrics,
)
from custom_components.thermotwin.model_observer import (
    ForecastPlanStep,
    ModelObservation,
    ThermalObserver,
    WeatherInput,
)
from custom_components.thermotwin.model_observer_replay import replay_observer
from custom_components.thermotwin.observe_forecast import ForecastArchive
from custom_components.thermotwin.observe_store import ObserveStore
from custom_components.thermotwin.thermal_model import (
    RoomLink,
    ThermalControls,
    ThermalDisturbances,
    default_model,
)

T0 = datetime(2026, 1, 1, tzinfo=UTC)
CONTEXT = ThermalDisturbances(outdoor_c=6, supply_c=32)
SOURCE = "synthetic_replay"


def _model(two=False):
    rooms = ["a", "b"] if two else ["a"]
    model = default_model({"rooms": [{"id": room} for room in rooms],
                           "circuits": [{"id": f"v-{room}", "room_id": room, "valve_group": room} for room in rooms]})
    return replace(model, links=(RoomLink("a", "b", thermal_conductance_w_k=22),)) if two else model


def _observer(*, two=False, calibration=None):
    return ThermalObserver(_model(two), source=SOURCE, origin="synthetic", calibration=calibration)


def test_robust_measurement_noise_window_drop_and_missing_data():
    observer = _observer()
    initial = observer.update(ModelObservation(T0, {"a": 23}), disturbances=CONTEXT)
    assert initial.state.floor_c["a"] == pytest.approx(20)
    assert initial.state.mass_c["a"] == pytest.approx(20)
    assert initial.floor_uncertainty_k["a"] > initial.air_uncertainty_k["a"]
    strong = ThermalObserver.restore(observer.model, json.loads(json.dumps(observer.export())))
    weak = ThermalObserver.restore(observer.model, observer.export())
    t1 = T0 + timedelta(seconds=45)
    assert strong.update(ModelObservation(t1, {"a": 22.7}, air_sigma_k={"a": .15})).state.air_c["a"] < (
        weak.update(ModelObservation(t1, {"a": 22.7}, air_sigma_k={"a": 1.6})).state.air_c["a"]
    )
    suspect = observer.update(ModelObservation(t1, {"a": 19}))
    assert suspect.raw_observations[-1]["value_c"] == 19
    assert suspect.raw_observations[-1]["quality"] == "suspect"
    assert suspect.state.air_c["a"] > 21.5
    assert any(item["code"] == "sensor_offset_or_local_disturbance" for item in suspect.diagnoses)
    assert suspect.air_uncertainty_k["a"] > initial.air_uncertainty_k["a"]
    opened = observer.update(ModelObservation(t1 + timedelta(seconds=10), {"a": 19}),
                             disturbances=replace(CONTEXT, window_open={"a": True}))
    assert opened.raw_observations[-1]["quality"] == "measured"
    assert opened.state.air_c["a"] < 20
    assert 20 < opened.state.floor_c["a"] < 20.1
    assert opened.regimes["a"] == "window_open"
    gap = observer.update(ModelObservation(t1 + timedelta(minutes=25)))
    assert gap.air_uncertainty_k["a"] > opened.air_uncertainty_k["a"]
    assert gap.floor_uncertainty_k["a"] > opened.floor_uncertainty_k["a"]
    assert gap.data_through == opened.data_through
    assert any(item["code"] == "air_measurement_gap" for item in gap.diagnoses)


def test_supply_common_jump_and_opposed_coupling_diagnostics():
    base = _observer(two=True)
    base.update(ModelObservation(T0, {"a": 22, "b": 20}), disturbances=CONTEXT)
    opposite = ThermalObserver.restore(base.model, base.export())
    t1 = T0 + timedelta(seconds=30)
    common = base.update(ModelObservation(t1, {"a": 26, "b": 25}), disturbances=replace(CONTEXT, supply_c=38))
    assert {row["code"] for row in common.diagnoses} >= {"supply_temperature_change", "common_jump_or_system_disturbance"}
    coupled = opposite.update(ModelObservation(t1, {"a": 18, "b": 25}))
    assert any(row["code"] == "possible_room_coupling_change" for row in coupled.diagnoses)
    assert all(value == "unknown_disturbance" for value in coupled.regimes.values())


def test_causality_of_measurements_and_open_loop_plan_lease():
    observer = _observer()
    controls = ThermalControls(True, {"v-a": .55})
    observer.update(ModelObservation(T0, {"a": 22}), controls, CONTEXT)
    t1 = T0 + timedelta(seconds=55)
    with pytest.raises(ValueError, match="not yet known"):
        observer.update(ModelObservation(t1, {"a": 36}, available_at=t1 + timedelta(seconds=10)))
    t2 = T0 + timedelta(hours=1)
    expires = T0 + timedelta(hours=2)
    plan = {"id": "known", "issued_at": T0, "received_at": T0, "expires_at": expires}
    step = ForecastPlanStep(t2, controls)
    off = ThermalControls()
    series = observer.predict(T0, controls=off, plan=plan, plan_steps=(step,))
    without = observer.predict(T0, controls=off)
    assert [row.horizon_seconds for row in series] == list(HORIZON_SECONDS)
    assert series[1].air_c == without[1].air_c
    assert series[2].air_c["a"] > without[2].air_c["a"]
    assert series[2].plan["after_expiry_assumption"] == "no_further_heat"
    assert series[-1].upper_c["a"] - series[-1].lower_c["a"] > series[0].upper_c["a"] - series[0].lower_c["a"]
    with pytest.raises(ValueError, match="not known"):
        observer.predict(T0, plan=plan | {"received_at": t1}, plan_steps=(step,))
    assert observer.estimate.at == T0


def test_archive_repeated_issue_restart_and_weather_version(tmp_path):
    observer = _observer()
    observer.update(ModelObservation(T0, {"a": 22}), disturbances=CONTEXT)
    weather_old = WeatherInput(T0, T0, 4, "weather", T0, "synthetic")
    weather_late = WeatherInput(T0, T0 + timedelta(minutes=5), 50, "weather", T0, "synthetic")
    weather_foreign = WeatherInput(T0, T0, 80, "weather", T0, "observed")
    forecasts = observer.predict(T0, weather=(weather_old, weather_late, weather_foreign))
    assert forecasts[0].weather["points"][0]["outdoor_c"] == 4
    assert forecasts == observer.predict(T0, weather=(weather_old,))
    db_path = tmp_path / "model_forecast.sqlite"
    archive = ModelForecastArchive(db_path)
    assert archive.append(forecasts) == 6
    assert archive.append(forecasts) == 0
    assert archive.select(forecasts[0].target_at, known_at=T0 - timedelta(seconds=1), source=SOURCE, origin="synthetic") == []
    restored = ThermalObserver.restore(observer.model, json.loads(json.dumps(observer.export())))
    assert restored.predict(T0, weather=(weather_old,)) == forecasts
    new = restored.predict(T0, disturbances=replace(CONTEXT, supply_setpoint_c=38), plan={"approval_revision": 2})
    assert archive.append(new) == 6
    restarted = ModelForecastArchive(db_path)
    first, second = restarted.select(forecasts[0].target_at, known_at=T0, source=SOURCE, origin="synthetic")
    assert first["issue_id"] == new[0].issue_id
    assert second == forecasts[0].as_dict()
    assert restarted.latest(source=SOURCE, origin="synthetic") == [row.as_dict() for row in new]
    with pytest.raises(ValueError, match="different content"):
        archive.append((replace(new[0], plan={"bad": 1}),))


def test_calibration_exact_time_and_independent_verification():
    obs = _observer()
    obs.update(ModelObservation(T0, {"a": 20.0}), disturbances=CONTEXT)
    sample = obs.predict(T0)[0]
    forecasts, actuals = [], []
    for i, err in enumerate((0.3, .7, -.8, -1.2, 4., -12.)):
        issued = T0 - timedelta(hours=12 - i)
        point = replace(sample, issued_at=issued, target_at=issued + timedelta(minutes=30), data_through=issued)
        forecasts.append(point)
        actuals.append(ForecastActual(point.target_at, "a", point.air_c["a"] - err, SOURCE, "synthetic", "cooling",
                                      T0 + timedelta(days=1) if i == 5 else point.target_at))
    calibrated = calibrate_bands(forecasts, actuals, source=SOURCE, origin="synthetic", frozen_at=T0, minimum_samples=5)
    assert calibrated.widths_k == {("a", 1800, "cooling"): pytest.approx(4.0)}
    prediction = _observer(calibration=calibrated)
    prediction.update(ModelObservation(T0, {"a": 20.0}), disturbances=CONTEXT)
    issued = prediction.predict(T0)
    half_hour = issued[0]
    assert half_hour.band_basis == "empirical_error_floor"
    assert half_hour.upper_c["a"] - half_hour.air_c["a"] == pytest.approx(4.0)
    assert issued[-1].band_basis == "provisional_uncalibrated"
    scored = forecast_metrics(issued, [ForecastActual(half_hour.target_at, "a", half_hour.air_c["a"] + .8, SOURCE,
                                                    "synthetic", "cooling")])
    assert scored[0]["mae_k"] == pytest.approx(.8)
    assert scored[0]["bias_k"] == pytest.approx(-.8)
    assert scored[0]["p90_absolute_error_k"] == pytest.approx(.8)
    assert scored[0]["band_coverage"] == 1
    assert scored[1]["status"] == "no_eligible_actuals"


def _binding(signal, kind, **metadata):
    return {"source": SOURCE, "signal_id": signal, "entity_id": f"sensor.{signal}", "kind": kind, **metadata}


def _event(signal, at, value, *, received=None, unit=None, **metadata):
    return {"source": SOURCE, "signal_id": signal, "entity_id": f"sensor.{signal}", "origin": "synthetic",
            "event_at": at.isoformat(), "received_at": (received or at).isoformat(), "state": value, "unit": unit,
            **metadata}


def test_m2_replay_boundaries_provenance_receipt_and_weather(tmp_path):
    store = ObserveStore(tmp_path / "obs.sqlite")
    store.put_mappings([
        _binding("air", "room_temperature", room_id="a"), _binding("out", "outdoor_temperature"),
        _binding("window", "window_contact", room_id="a"), _binding("weather", "weather_forecast"),
    ])
    store.append_events([
        _event("air", T0 - timedelta(minutes=1), 71.6, unit="°F"),
        _event("air", T0 - timedelta(seconds=5), 43, unit="°C", received=T0 + timedelta(minutes=12)),
        _event("out", T0 - timedelta(minutes=2), 278.15, unit="K"),
        _event("window", T0 + timedelta(seconds=25), "on", source_kind="ha_live"),
        _event("air", T0 + timedelta(seconds=25), 18, unit="°C", source_kind="ha_live"),
        _event("air", T0 + timedelta(minutes=30), 19, unit="°C"),
    ])
    weather = ForecastArchive(tmp_path / "weather.sqlite")
    weather.append_many({"source": SOURCE, "signal_id": "weather", "origin": "synthetic", "valid_at": T0.isoformat(),
                         "issued_at": T0.isoformat(), "received_at": minute.isoformat(), "value": temp, "unit": "°C"}
                        for minute, temp in [(T0, 3), (T0 + timedelta(minutes=1), 85)])
    end = T0 + timedelta(minutes=31)
    archive = ModelForecastArchive(tmp_path / "model.sqlite")
    report = replay_observer(_observer(), store, T0, end, source=SOURCE, origin="synthetic", archive=archive, weather_archive=weather)
    assert report.estimates[0].state.air_c["a"] == pytest.approx(22)
    assert report.estimates[0].data_through == T0 - timedelta(minutes=1)
    assert report.estimates[1].at == T0 + timedelta(seconds=25)
    assert report.estimates[1].regimes["a"] == "window_open"
    assert report.estimates[1].state.floor_c["a"] < 20.1
    assert all((right.at - left.at).total_seconds() <= 60 for left, right in zip(report.estimates, report.estimates[1:]))
    assert report.estimates[-1].state.air_c["a"] < 21
    assert report.limitations["out_of_order_delivery"] == 1
    assert report.forecasts[0].weather["points"][0]["outdoor_c"] == 3
    assert report.metrics[0]["samples"] == 1
    assert report.forecasts == replay_observer(_observer(), store, T0, end, source=SOURCE, origin="synthetic",
                                              archive=archive, weather_archive=weather).forecasts
    assert len(archive.latest(source=SOURCE, origin="synthetic")) == 6


def test_m2_replay_versions_and_csv_are_distinct(tmp_path):
    store = ObserveStore(tmp_path / "obs.sqlite")
    store.put_mappings([_binding("air", "room_temperature", room_id="a")])
    store.append_events([
        _event("air", T0, 18, unit="°C", source_kind="ha_csv", received=T0 + timedelta(days=1)),
        _event("air", T0 + timedelta(minutes=2), 20, unit="°C"),
    ])
    store.put_mappings([_binding("air", "room_temperature", room_id="a", config_version=2,
                                 effective_from=(T0 + timedelta(minutes=1)).isoformat())])
    store.append_event(_event("air", T0 + timedelta(minutes=3), 22, unit="°C"))
    end = T0 + timedelta(minutes=4)
    replay = replay_observer(_observer(), store, T0, end, source=SOURCE, origin="synthetic")
    assert replay.estimates[0].quality == "unavailable"
    assert replay.estimates[-1].state.air_c["a"] == 22
    assert replay.limitations["unverified_binding"] == 1
    retrospective = replay_observer(_observer(), store, T0, end, source=SOURCE, origin="synthetic", retrospective=True)
    assert retrospective.mode == "retrospective"
    assert retrospective.estimates[0].state.air_c["a"] == 18


def test_forecast_revision_and_known_at_prevent_mixing_models_and_calibration(tmp_path):
    base = _observer()
    alternative = ThermalObserver(base.model.with_multipliers(heat=1.5), source=SOURCE, origin="synthetic")
    later = T0 + timedelta(hours=1)
    base.update(ModelObservation(T0, {"a": 20.0}), disturbances=CONTEXT)
    alternative.update(ModelObservation(later, {"a": 20.0}), disturbances=CONTEXT)
    earlier = base.predict(T0)
    future = alternative.predict(later)
    assert earlier[0].model_version != future[0].model_version
    assert earlier[0].as_dict()["model_revision"] == base.model.version
    archive = ModelForecastArchive(tmp_path / "model_forecast.sqlite")
    assert archive.append((*earlier, *future)) == 12
    assert archive.latest(source=SOURCE, origin="synthetic", known_at=T0) == [row.as_dict() for row in earlier]
    assert archive.latest(source=SOURCE, origin="synthetic", known_at=T0,
                          model_version=alternative.model.version) == []
    assert archive.latest(source=SOURCE, origin="synthetic", known_at=later,
                          model_version=alternative.model.version) == [row.as_dict() for row in future]
    assert archive.select(future[0].target_at, known_at=later, source=SOURCE, origin="synthetic",
                          model_version=base.model.version) == []
    with pytest.raises(ValueError, match="incompatible with the model"):
        ThermalObserver.restore(alternative.model, base.export())

    with pytest.raises(ValueError, match="select one model revision"):
        calibrate_bands((*earlier, *future), (), source=SOURCE, origin="synthetic",
                        frozen_at=later + timedelta(days=2))
    empty = calibrate_bands((*earlier, *future), (), source=SOURCE, origin="synthetic",
                            frozen_at=later + timedelta(days=2), model_version=base.model.version)
    assert empty.model_version == base.model.version
    with pytest.raises(ValueError, match="match the thermal model revision"):
        ThermalObserver(alternative.model, source=SOURCE, origin="synthetic", calibration=empty)
    with pytest.raises(ValueError, match="match the thermal model revision"):
        ThermalObserver(alternative.model, source=SOURCE, origin="synthetic",
                        calibration_k={("a", 1800): 2.0})


def test_band_regime_is_the_issue_time_class_even_when_the_actual_changes_regime():
    observer = _observer()
    observer.update(ModelObservation(T0, {"a": 20.0}), disturbances=CONTEXT)
    threshold = observer.predict(T0)[0]
    forecasts, actuals = [], []
    for i in range(5):
        issued = T0 - timedelta(hours=5 - i)
        point = replace(threshold, issued_at=issued, target_at=issued + timedelta(minutes=30), data_through=issued)
        forecasts.append(point)
        actuals.append(ForecastActual(point.target_at, "a", point.air_c["a"] + 5.0, SOURCE, "synthetic", "window_open"))
    calibration = calibrate_bands(forecasts, actuals, source=SOURCE, origin="synthetic", frozen_at=T0, minimum_samples=5)
    assert calibration.widths_k == {("a", 1800, "cooling"): 5.0}
    assert forecast_metrics(forecasts, actuals)[0]["regime"] == "cooling"
    assert forecast_metrics(forecasts, actuals)[0]["model_version"] == observer.model.version
