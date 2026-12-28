"""Deterministic OBSERVE oracles for AT-02 and AT-03."""

from datetime import UTC, datetime, timedelta

import pytest

from custom_components.thermotwin.observe_forecast import ForecastArchive
from custom_components.thermotwin.observe_quality import (
    build_quality_report,
    fuse_temperatures,
    iter_minutes,
)

BASE = datetime(2026, 12, 4, tzinfo=UTC)


def instant(seconds):
    return (BASE + timedelta(seconds=seconds)).isoformat().replace("+00:00", "Z")


def mapping(key, kind, **metadata):
    return {"signal_id": key, "source": "house", "entity_id": f"sensor.{key}", "kind": kind} | metadata


def event(key, seconds, state, **metadata):
    return {
        "signal_id": key,
        "source": "house",
        "entity_id": f"sensor.{key}",
        "event_at": instant(seconds),
        "state": state,
        "origin": "observed",
        "quality": "measured",
    } | metadata


def coverage(key, start, end, **metadata):
    return {
        "signal_id": key,
        "source": "house",
        "entity_id": f"sensor.{key}",
        "start": instant(start),
        "end": instant(end),
        "origin": "observed",
        "complete": True,
    } | metadata


def test_exact_flanks_and_unchanged_contact_cross_window_boundaries():
    maps = [mapping("pump", "pump_feedback"), mapping("window", "window_contact")]
    events = [
        event("pump", -20, "on", prior=True),
        event("pump", 31.000001, "off"),
        event("pump", 60, "on"),
        event("pump", 95, "off"),
        event("window", -10, "off", prior=True),
    ]
    windows = [coverage("pump", -20, 120), coverage("window", -10, 120)]
    raster = list(iter_minutes(maps, events, instant(10), instant(120), coverage=windows))
    assert [row["start"] for row in raster] == [instant(10), instant(60)]
    assert [row["signals"]["pump"]["confirmed_on_seconds"] for row in raster] == pytest.approx([21.000001, 35])
    assert [row["signals"]["pump"]["value"] for row in raster] == pytest.approx([21.000001 / 50, 35 / 60])
    assert [row["signals"]["window"]["value"] for row in raster] == [0, 0]
    quality = build_quality_report(maps, events, instant(10), instant(120), coverage=windows)
    assert quality["bindings"]["window"]["freshness"]["status"] == "available"
    assert quality["bindings"]["window"]["coverage_fraction"] == 1
    assert [edge["at"] for edge in quality["bindings"]["pump"]["edges"]] == [
        instant(31.000001),
        instant(60),
        instant(95),
    ]


def test_binary_gap_and_snapshots_never_invent_a_switch_time():
    maps = [mapping("pump", "pump_feedback")]
    events = [
        event("pump", -10, "off"),
        event("pump", 30, "on", boundary=True, quality="held"),
        event("pump", 85, "unavailable"),
        event("pump", 100, "off", old_state="unavailable"),
    ]
    windows = [coverage("pump", -10, 35), coverage("pump", 37, 120)]
    raster = list(iter_minutes(maps, events, instant(0), instant(120), coverage=windows))
    assert raster[0]["signals"]["pump"]["value"] is None
    assert raster[0]["signals"]["pump"]["confirmed_on_seconds"] == 5
    assert "missing_edge" in raster[0]["signals"]["pump"]["issues"]
    assert raster[1]["signals"]["pump"]["confirmed_on_seconds"] == 0
    assert raster[1]["signals"]["pump"]["value"] is None
    report = build_quality_report(maps, events, instant(0), instant(120), coverage=windows)
    assert report["bindings"]["pump"]["edges"] == []
    assert report["forecast_archive"]["status"] == "missing"


def test_csv_availability_and_duty_commands_do_not_prove_pump_runtime():
    maps = [mapping("pump", "pump_feedback"), mapping("duty", "valve_command", value_type="continuous")]
    events = [
        event("pump", -10, "on", source_kind="ha_csv", quality="suspect"),
        event("duty", -10, "50", unit="%"),
    ]
    windows = [coverage("pump", -10, 60, complete=False)]
    row = next(iter_minutes(maps, events, instant(0), instant(60), coverage=windows))
    assert row["signals"]["pump"]["value"] is None
    assert row["signals"]["pump"]["confirmed_on_seconds"] == 0
    assert row["signals"]["duty"]["value"] == 50
    assert "confirmed_on_seconds" not in row["signals"]["duty"]


def test_analog_values_weighted_and_report_rename_units_and_long_gap():
    maps = [
        mapping(
            "new",
            "room_temperature",
            room_id="a",
            critical=True,
            max_age_seconds=45,
            aliases=[{"entity_id": "sensor.old", "until": instant(60)}],
        )
    ]
    events = [
        event("new", 0, "20", unit="°C", entity_id="sensor.old"),
        event("new", 20, "71.6", unit="°F", entity_id="sensor.old"),
        event("new", 80, "22", unit="°C"),
    ]
    raster = list(iter_minutes(maps, events, instant(0), instant(180)))
    assert raster[0]["signals"]["new"]["value"] == pytest.approx((20 * 20 + 22 * 40) / 60)
    assert raster[1]["signals"]["new"]["value"] is None
    assert raster[1]["signals"]["new"]["covered_time_mean"] == 22
    assert raster[2]["signals"]["new"]["covered_seconds"] == 5
    report = build_quality_report(maps, events, instant(0), instant(180), retention_days=365)
    binding = report["bindings"]["new"]
    assert binding["covered_seconds"] == 105
    assert binding["freshness"]["status"] == "stale"
    assert binding["gaps"] == [
        {"start": instant(60), "end": instant(80), "reason": "renamed"},
        {"start": instant(125), "end": instant(180), "reason": "stale"},
    ]
    assert binding["renames"] == [{"at": instant(60), "from_entity": "sensor.old", "to_entity": "sensor.new"}]
    assert [change["to_unit"] for change in binding["unit_changes"]] == ["°F", "°C"]
    assert report["retention"]["covers_365_days_by_configuration"] is True


def test_optional_short_analog_interpolation_and_snapshot_age():
    maps = [mapping("t", "room_temperature", interpolation_max_gap_seconds=90, critical=True)]
    events = [
        event("t", 0, 20, unit="°C"),
        event("t", 60, 22, unit="°C"),
        event("t", 150, 25, unit="°C", event_role="snapshot"),
    ]
    raster = list(iter_minutes(maps, events, instant(0), instant(180)))
    assert raster[0]["signals"]["t"]["value"] == 21
    assert raster[0]["signals"]["t"]["qualities"] == ["estimated"]
    assert raster[1]["signals"]["t"]["value"] == 22
    assert raster[2]["signals"]["t"]["issues"] == ["unverified_sample_age"]
    report = build_quality_report(maps, events, instant(0), instant(180))
    assert report["bindings"]["t"]["freshness"]["critical_max_age_missing"] is True


def test_fusion_keeps_reported_spread_and_never_blends_origins():
    assert fuse_temperatures({"a": 19.9, "b": 20.1, "c": 26}, {"a": 2.0}) == {
        "value": pytest.approx(19.9666666667),
        "used": ["a", "b"],
        "excluded": ["c"],
        "weights": {"a": 2, "b": 1},
        "spread_kelvin": pytest.approx(6.1),
    }
    maps = [mapping(key, "room_temperature", room_id="a") for key in ("a", "b")]
    events = [event("a", 0, 19, unit="°C"), event("b", 0, 22, unit="°C", origin="synthetic")]
    row = next(iter_minutes(maps, events, instant(0), instant(60)))
    assert {origin: item["value"] for origin, item in row["room_temperatures"]["a"].items()} == {
        "observed": 19,
        "synthetic": 22,
    }


def test_ambiguous_order_cannot_assert_an_edge_or_a_state():
    maps = [mapping("pump", "pump_feedback")]
    events = [
        event("pump", 0, "off"),
        event("pump", 20, "on", order_group="a", source_order=3),
        event("pump", 20, "off", order_group="b", source_order=8),
    ]
    windows = [coverage("pump", 0, 60)]
    report = build_quality_report(maps, events, instant(0), instant(60), coverage=windows)
    assert report["bindings"]["pump"]["edges"] == []
    assert report["bindings"]["pump"]["gaps"] == [
        {"start": instant(20), "end": instant(60), "reason": "ambiguous_order"}
    ]


def test_pwm_hypothesis_uses_only_contiguous_confirmed_cycles():
    maps = [mapping("pump", "pump_feedback")]
    waveform = [
        event("pump", second, "on" if index % 2 else "off")
        for index, second in enumerate((0, 20, 40, 80, 100, 140, 160))
    ]
    full = build_quality_report(maps, waveform, instant(0), instant(180), coverage=[coverage("pump", 0, 180)])
    assert full["bindings"]["pump"]["pwm_hypothesis"] == {
        "status": "hypothesis",
        "period_seconds": 60,
        "observed_periods": 2,
    }
    gap = build_quality_report(
        maps, waveform, instant(0), instant(180), coverage=[coverage("pump", 0, 70), coverage("pump", 80, 180)]
    )
    assert gap["bindings"]["pump"]["pwm_hypothesis"] is None


def test_two_simulated_heating_and_cooling_phases_do_not_qualify_as_observed():
    maps = [
        mapping("heat", "heat_feedback", room_id="a", confirmed=True),
        mapping("air", "room_temperature", room_id="a", confirmed=True, max_age_seconds=90),
    ]
    events = [
        event("heat", time, state, origin="synthetic")
        for time, state in ((0, "on"), (360, "off"), (720, "on"), (1080, "off"))
    ]
    temperatures = [20 + (minute if minute <= 6 else 12 - minute) / 10 for minute in range(12)]
    events.extend(
        event("air", minute * 60, value, unit="°C", origin="synthetic")
        for minute, value in enumerate(temperatures * 2)
    )
    report = build_quality_report(
        maps, events, instant(0), instant(1440), coverage=[coverage("heat", 0, 1440, origin="synthetic")]
    )
    phases = report["phases"]["a"]
    assert phases["synthetic_heating"] == phases["synthetic_cooling"] == 2
    assert phases["observed_heating"] == phases["observed_cooling"] == 0
    assert phases["status"] == "insufficient_observed_phases"


def test_forecasts_respect_issue_receipt_validity_and_synthetic_origin(tmp_path):
    archive_path = tmp_path / "forecasts.sqlite3"
    archive = ForecastArchive(archive_path)
    point = {
        "signal_id": "weather",
        "source": "provider",
        "issued_at": instant(10),
        "received_at": instant(12),
        "valid_at": instant(60),
        "value": 4,
        "unit": "°C",
    }
    assert archive.append_many([point, point, point | {"received_at": instant(20), "value": 5}]) == 2
    assert archive.append(point | {"issued_at": instant(20), "received_at": instant(62), "value": 6})
    assert archive.append(point | {"issued_at": None, "received_at": instant(25), "value": 7})
    assert archive.append(point | {"issued_at": instant(30), "received_at": instant(30), "origin": "synthetic"})
    with pytest.raises(ValueError):
        archive.append(point | {"kind": "observation"})
    archive = ForecastArchive(archive_path)
    assert archive.as_of("weather", instant(11), instant(60))["status"] == "missing"
    assert archive.as_of("weather", instant(15), instant(60))["value"] == 4
    assert archive.as_of("weather", instant(24), instant(60))["value"] == 5
    selected = archive.as_of("weather", instant(59), instant(60))
    assert selected["value"] == 7
    assert selected["issued_at"] is None and selected["issue_time_basis"] == "receipt_only"
    assert archive.as_of("weather", instant(59), instant(61))["status"] == "missing"
    assert archive.as_of("weather", instant(59), instant(60), origin="synthetic")["value"] == 4
    assert archive.status(instant(0), instant(100)) == {
        "status": "archived_points",
        "eligible_observed_points": 3,
        "eligible_synthetic_points": 1,
        "rejected_points_total": 0,
    }


def test_certified_query_anchor_supports_only_the_logical_window():
    maps = [mapping("pump", "pump_feedback")]
    events = [
        event("pump", -10, "on", event_role="prior", boundary=True, quality="held"),
        event("pump", 10, "off"),
    ]
    windows = [coverage("pump", 0, 60, prior_at=instant(-10))]
    row = next(iter_minutes(maps, events, instant(0), instant(60), coverage=windows))
    assert row["signals"]["pump"]["value"] == 10 / 60
    report = build_quality_report(maps, events, instant(-5), instant(60), coverage=windows)
    assert report["bindings"]["pump"]["covered_seconds"] == 60
    assert report["bindings"]["pump"]["edges"] == [
        {"at": instant(10), "state": 0, "quality": "confirmed", "origin": "observed"}
    ]


def test_export_from_store_pseudonymizes_and_shifts_matching_entities(tmp_path):
    import json

    from custom_components.thermotwin.observe_store import ObserveStore
    from scripts.observe_report import export_report

    path = tmp_path / "observations.sqlite3"
    store = ObserveStore(path)
    store.put_mappings([mapping("private_name", "pump_feedback", room_id="actual_room", description="DELETE-ME")])
    store.append_event(event("private_name", 0, "on", received_at=instant(0), attributes={"ip": "DELETE-ME"}))
    store.put_coverage([coverage("private_name", 0, 60)])
    output = tmp_path / "portable"
    export_report(
        path, "house", instant(0), instant(60), output, pseudonym_key=b"key_material_test_1", shift_days=1
    )
    report, exported_mapping, row = [
        json.loads((output / name).read_text()) for name in ("report.json", "mapping.json", "dataset.jsonl")
    ]
    anonymized_mapping = exported_mapping["mappings"][0]
    signal = anonymized_mapping["signal_id"]
    assert signal.startswith("signal.")
    assert report["bindings"][signal]["entity_id"] == anonymized_mapping["entity_id"]
    assert row["signals"][signal]["value"] == 1
    assert row["start"] == instant(86400)
    for file in output.iterdir():
        data = file.read_text()
        assert all(secret not in data for secret in ("private_name", "actual_room", "DELETE-ME", '"house"'))
    with pytest.raises(ValueError, match="output directory must be new"):
        export_report(path, "house", instant(0), instant(60), output)


def test_reconnecting_with_an_old_temperature_does_not_refresh_it():
    maps = [mapping("air", "room_temperature", max_age_seconds=40)]
    events = [event("air", 0, "20", unit="°C", boundary=True, quality="held", measurement_at=instant(-20))]
    row = next(iter_minutes(maps, events, instant(0), instant(60)))
    assert row["signals"]["air"]["covered_seconds"] == 20
    assert row["signals"]["air"]["value"] is None
    assert row["signals"]["air"]["issues"] == ["stale"]
    report = build_quality_report(maps, events, instant(0), instant(60))
    assert report["bindings"]["air"]["freshness"]["age_seconds"] == 80
    assert report["bindings"]["air"]["freshness"]["status"] == "stale"


def test_live_disconnect_gaps_do_not_extend_analog_holds_or_interpolate_across_sessions():
    maps = [mapping("air", "room_temperature", interpolation_max_gap_seconds=90)]
    events = [
        event("air", 0, 20, unit="°C", source_kind="ha_live"),
        event("air", 40, 24, unit="°C", source_kind="ha_live"),
    ]
    windows = [coverage("air", 0, 10), coverage("air", 40, 60)]
    item = next(iter_minutes(maps, events, instant(0), instant(60), coverage=windows))["signals"]["air"]
    assert item["covered_seconds"] == 30
    assert item["covered_time_mean"] == pytest.approx((10 * 20 + 20 * 24) / 30)
    assert item["value"] is None
    assert item["qualities"] == ["held"]
    assert item["issues"] == ["unverified_availability"]


def test_changed_reconnect_snapshot_retains_the_earlier_proven_run_time():
    maps = [mapping("pump", "pump_feedback")]
    events = [
        event("pump", 0, "on", source_kind="ha_live"),
        event("pump", 40, "off", source_kind="ha_live", event_role="snapshot"),
    ]
    windows = [coverage("pump", 0, 20), coverage("pump", 40, 60)]
    item = next(iter_minutes(maps, events, instant(0), instant(60), coverage=windows))["signals"]["pump"]
    assert item["confirmed_on_seconds"] == 20
    assert item["missing_seconds"] == 20
    assert item["issues"] == ["missing_edge"]
    assert item["value"] is None
    report = build_quality_report(maps, events, instant(0), instant(60), coverage=windows)
    assert report["bindings"]["pump"]["edges"] == []


def test_numeric_samples_require_a_unit_unless_explicitly_dimensionless():
    maps = [mapping("power", "power"), mapping("ratio", "aspect_ratio", dimensionless=True)]
    events = [event("power", 0, 72), event("ratio", 0, 0.6)]
    signals = next(iter_minutes(maps, events, instant(0), instant(60)))["signals"]
    assert signals["power"]["value"] is None
    assert signals["power"]["issues"] == ["missing_unit"]
    assert signals["ratio"]["value"] == 0.6
    assert signals["ratio"]["unit"] == "1"
    events = [event("power", 0, 72, unit="W"), event("power", 30, 0.073, unit="kW")]
    power = next(iter_minutes(maps[:1], events, instant(0), instant(60)))["signals"]["power"]
    assert power["value"] is None
    assert power["issues"] == ["unit_conflict"]


def test_mapping_revisions_do_not_turn_historical_commands_into_feedback(tmp_path):
    from custom_components.thermotwin.observe_store import ObserveStore

    store = ObserveStore(tmp_path / "versioned.sqlite3")
    store.put_mappings([mapping("pump", "pump_command", config_version=1, confirmed=True)])
    store.append_event(event("pump", 0, "on", config_version=1))
    store.put_coverage([coverage("pump", 0, 60, config_version=1)])
    store.put_mappings(
        [mapping("pump", "pump_feedback", config_version=2, effective_from=instant(60), confirmed=True)]
    )
    store.append_event(event("pump", 70, "off", config_version=None, binding_version_unverified=True))
    store.put_coverage([coverage("pump", 60, 120, config_version=None)])

    maps, events, windows = store.report_inputs(instant(0), instant(120), source="house")
    report = build_quality_report(maps, events, instant(0), instant(120), coverage=windows)["bindings"]["pump"]
    assert report["config_version"] == 2
    assert report["kind"] == "pump_feedback"
    assert report["feedback"] == {"mapped": True, "observed_signal": False}
    assert report["usable_seconds"] == 60
    assert report["unverified_config_events"] == 1
    assert report["versions"][0]["kind"] == "pump_command"
    assert report["versions"][0]["usable_seconds"] == 60
    assert report["versions"][1]["usable_seconds"] == 0
    results = [
        row["signals"]["pump"] for row in iter_minutes(maps, events, instant(0), instant(120), coverage=windows)
    ]
    assert [row["config_version"] for row in results] == [1, 2]
    assert [row["value"] for row in results] == [1, None]


def test_report_inputs_preserve_chunked_proof_since_the_real_prior_state(tmp_path):
    from custom_components.thermotwin.observe_store import ObserveStore

    store = ObserveStore(tmp_path / "chunked.sqlite3")
    store.put_mappings([mapping("connected", "pump_feedback"), mapping("interrupted", "pump_feedback")])
    windows = []
    for key in ("connected", "interrupted"):
        store.append_event(event(key, 0, "on"))
        windows.extend(
            (coverage(key, 0, 60), coverage(key, 60 if key == "connected" else 70, 120), coverage(key, 120, 180))
        )
    store.put_coverage(windows)
    maps, events, windows = store.report_inputs(instant(120), instant(180), source="house")
    row = next(iter_minutes(maps, events, instant(120), instant(180), coverage=windows))["signals"]
    assert row["connected"]["confirmed_on_seconds"] == 60
    assert row["connected"]["value"] == 1
    assert row["interrupted"]["confirmed_on_seconds"] == 0
    assert row["interrupted"]["value"] is None


def test_unverified_analog_value_has_presence_but_no_usable_coverage():
    maps = [mapping("air", "room_temperature")]
    events = [event("air", 0, "21", unit="°C", source_kind="ha_csv", quality="suspect")]
    result = build_quality_report(maps, events, instant(0), instant(60))["bindings"]["air"]
    assert result["covered_seconds"] == 60
    assert result["usable_seconds"] == 0
    assert result["usable_coverage_fraction"] == 0
    assert result["seconds_by_quality"] == {"suspect": 60}
    assert result["freshness"]["status"] == "suspect"
    minutes = next(iter_minutes(maps, events, instant(0), instant(60)))["signals"]["air"]
    assert minutes["value"] is None
    assert minutes["qualities"] == ["suspect"]
    assert minutes["usable_seconds"] == 0


def test_report_export_forecasts_only_include_selected_source_and_weather_bindings(tmp_path):
    import json

    from custom_components.thermotwin.observe_store import ObserveStore
    from scripts.observe_report import export_report

    store = ObserveStore(tmp_path / "scope.sqlite3")
    store.put_mappings([mapping("weather", "weather_forecast"), mapping("room", "room_temperature")])
    archive_path = tmp_path / "scope_weather.sqlite3"
    archive = ForecastArchive(archive_path)
    point = {
        "source": "house",
        "signal_id": "weather",
        "issued_at": instant(0),
        "received_at": instant(1),
        "valid_at": instant(50),
        "value": -1,
        "unit": "°C",
    }
    archive.append_many([point, point | {"source": "other"}, point | {"signal_id": "room"}])
    output = tmp_path / "export"
    export_report(store.path, "house", instant(0), instant(60), output, forecast_path=archive_path)
    forecast = json.loads((output / "report.json").read_text())["forecast_archive"]
    assert forecast["status"] == "archived_points"
    assert forecast["eligible_observed_points"] == 1


def test_coverage_denominator_spans_all_versions_and_freshness_uses_latest():
    previous = mapping("air", "room_temperature", config_version=1)
    current = mapping("air", "room_temperature", config_version=2, effective_from=instant(3540))
    current["config_history"] = [previous]
    events = [event("air", 3540, 20, config_version=2, unit="°C")]
    result = build_quality_report([current], events, instant(0), instant(3600))["bindings"]["air"]
    assert result["covered_seconds"] == result["usable_seconds"] == 60
    assert result["missing_seconds"] == 3540
    assert result["coverage_fraction"] == result["usable_coverage_fraction"] == 1 / 60
    assert result["gaps"] == [{"start": instant(0), "end": instant(3540), "reason": "missing"}]
    assert result["freshness"]["status"] == "fresh"
    assert result["latest"]["value"] == 20


def test_configured_temperature_age_replaces_implicit_cadence_in_coverage_and_freshness():
    maps = [
        mapping("default", "room_temperature", expected_interval_seconds=60),
        mapping("extended", "room_temperature", expected_interval_seconds=60, max_age_seconds=600),
    ]
    events = [
        event("default", 0, 20, old_state="19", unit="°C", source_kind="ha_live"),
        event("extended", 0, 68, old_state="67", unit="°F", source_kind="ha_live"),
        event("extended", 500, 68, unit="°F", source_kind="ha_live", boundary=True, measurement_at=instant(0)),
    ]
    windows = [coverage(key, 0, 720) for key in ("default", "extended")]
    bindings = build_quality_report(maps, events, instant(0), instant(540), coverage=windows)["bindings"]
    assert bindings["default"]["covered_seconds"] == 300
    assert bindings["default"]["freshness"]["status"] == "stale"
    assert bindings["extended"]["covered_seconds"] == 540
    assert bindings["extended"]["freshness"]["status"] == "fresh"
    bindings = build_quality_report(maps, events, instant(0), instant(720), coverage=windows)["bindings"]
    result = bindings["extended"]
    assert result["usable_seconds"] == 600
    assert result["freshness"]["status"] == "stale"
    assert result["freshness"]["max_age_seconds"] == 600
    assert result["freshness"]["last_change_at"] == instant(0)
    assert result["freshness"]["last_report_at"] == instant(0)
    assert result["versions"][-1]["freshness"] == result["freshness"]
    assert result["latest"]["value"] == 20
    assert result["gaps"] == [{"start": instant(600), "end": instant(720), "reason": "stale"}]
    minute = next(iter_minutes(maps, events, instant(540), instant(600), coverage=windows))
    assert minute["signals"]["extended"]["value"] == 20
    assert minute["signals"]["default"]["value"] is None


def test_persistent_commands_preserve_state_reports_expiry_and_unavailability():
    maps = [
        mapping("pump", "pump_command"),
        mapping("valve", "valve_command", value_type="continuous", interpolation_max_gap_seconds=900),
        mapping("window", "window_contact", value_type="continuous", interpolation_max_gap_seconds=900),
        mapping("aged", "valve_command", max_age_seconds=120),
    ]
    events = [
        event("pump", 0, "on", old_state="off"),
        event("pump", 400, "on", old_state="off", event_role="report"),
        event("pump", 500, "on", boundary=True, measurement_at=instant(400)),
        event("valve", 0, 30, old_state="0", unit="%", source_kind="ha_live"),
        event("valve", 600, 70, old_state="30", unit="%", source_kind="ha_live"),
        event("valve", 660, "unavailable", source_kind="ha_live"),
        event("window", 0, 0, unit="%", source_kind="ha_live"),
        event("window", 600, 100, old_state="0", unit="%", source_kind="ha_live"),
        event("aged", 0, "off", measurement_at=instant(-60), boundary=True),
    ]
    windows = [coverage(key, 0, 720) for key in ("pump", "valve", "window", "aged")]
    bindings = build_quality_report(maps, events, instant(0), instant(720), coverage=windows)["bindings"]
    assert bindings["pump"]["usable_seconds"] == 720
    assert bindings["pump"]["freshness"]["state_status"] == "unchanged"
    assert bindings["pump"]["freshness"]["last_change_at"] == instant(0)
    assert bindings["pump"]["freshness"]["last_report_at"] == instant(400)
    assert bindings["valve"]["usable_seconds"] == 660
    assert bindings["valve"]["freshness"]["state_status"] == "unavailable"
    assert bindings["valve"]["freshness"]["last_change_at"] == instant(600)
    assert bindings["valve"]["freshness"]["last_report_at"] == instant(600)
    assert bindings["valve"]["gaps"] == [{"start": instant(660), "end": instant(720), "reason": "unavailable"}]
    assert bindings["window"]["usable_seconds"] == 720
    assert bindings["window"]["freshness"]["state_status"] == "unchanged"
    assert bindings["window"]["gaps"] == []
    assert bindings["aged"]["usable_seconds"] == 60
    assert bindings["aged"]["freshness"]["state_status"] == "aged"
    assert bindings["aged"]["freshness"]["last_change_at"] is None
    assert bindings["aged"]["freshness"]["last_report_at"] == instant(-60)
    signals = next(iter_minutes(maps, events, instant(480), instant(540), coverage=windows))["signals"]
    assert signals["valve"]["value"] == 30
    assert signals["window"]["value"] == 0

    rest_kinds = ("pump_command", "valve_command", "window_contact")
    rest_maps = [mapping(kind, kind, value_type="continuous") for kind in rest_kinds]
    rest_events = [event(kind, 0, 0, unit="%", source_kind="ha_rest") for kind in rest_kinds]
    rest_windows = [coverage(kind, 0, 30) for kind in rest_kinds]
    for certified in (rest_windows, []):
        report = build_quality_report(rest_maps, rest_events, instant(0), instant(3600), coverage=certified)
        covered = 30 if certified else 0
        for result in report["bindings"].values():
            assert result["usable_seconds"] == covered
            assert result["freshness"]["status"] == "unverified_availability"
            assert result["gaps"] == [
                {"start": instant(covered), "end": instant(3600), "reason": "unverified_availability"}
            ]
            assert result["latest"]["value"] == 0

    snapshot_maps = [rest_maps[0] | {"max_age_seconds": 120}]
    snapshot_events = [rest_events[0] | {"boundary": True}]
    snapshot_windows = [coverage("pump_command", 0, 60)]
    report = build_quality_report(snapshot_maps, snapshot_events, instant(0), instant(60), coverage=snapshot_windows)
    snapshot = report["bindings"]["pump_command"]
    assert snapshot["usable_seconds"] == 0
    assert snapshot["freshness"]["status"] == "unverified_sample_age"
    assert snapshot["freshness"]["last_report_at"] is None


@pytest.mark.parametrize(
    ("kind", "state", "origin", "complete", "second_pump", "expected"),
    [
        ("pump_feedback", "off", "observed", True, False, "pump_off"),
        ("pump_command", "off", "observed", True, False, "pump_command_off"),
        ("pump_feedback", "on", "observed", True, False, "unknown"),
        ("pump_feedback", "off", "synthetic", True, False, "unknown"),
        ("pump_feedback", "off", "observed", False, False, "unknown"),
        ("pump_feedback", "off", "observed", True, True, "unknown"),
    ],
)
def test_pipe_relevance_uses_only_unambiguous_observed_pump_off_without_masking_temperature(
    kind, state, origin, complete, second_pump, expected
):
    maps = [mapping("pump", kind, confirmed=True), mapping("pipe", "return_temperature", max_age_seconds=300)]
    if second_pump:
        maps.append(mapping("other_pump", "pump_command"))
    events = [event("pump", 0, state, origin=origin), event("pipe", 0, 26, unit="°C")]
    windows = [coverage("pump", 0, 600, origin=origin, complete=complete)]
    result = build_quality_report(maps, events, instant(0), instant(600), coverage=windows)["bindings"]["pipe"]
    assert result["heating_relevance"] == expected
    assert result["latest"]["value"] == 26
    assert result["usable_seconds"] == 300
    assert result["gaps"] == [{"start": instant(300), "end": instant(600), "reason": "stale"}]
