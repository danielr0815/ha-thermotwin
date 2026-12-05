"""M6 metering, modeled quantities, and measured comparison evidence."""

from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from custom_components.thermotwin.energy import THERMAL_PROXY_UNIT, energy_report, modeled_input
from custom_components.thermotwin.observe_meter import MeterJournal
from custom_components.thermotwin.thermal_model import EnergyCalibration, ThermalDisturbances, default_model
from custom_components.thermotwin.thermal_water import ThermalControls

ORIGIN = datetime(2026, 1, 1, tzinfo=timezone.utc)
PRIMARY = {"meter_id": "test-meter", "location": "primary_before_mixer", "source": "synthetic meter fixture",
           "origin": "synthetic"}


def _reading(journal, days, value, *, action="reading", boundary="dwelling_import", meter="test-meter"):
    journal.record({
        "meter_id": meter, "timestamp": ORIGIN + timedelta(days=days), "action": action,
        "measurement_boundary": boundary, "display_resolution": 0.1, "cumulative_energy_kwh": value,
    })


def _estimate(start, end, value, boundary="dwelling_import", meter="test-meter", origin="synthetic"):
    return {"start": ORIGIN + timedelta(days=start), "end": ORIGIN + timedelta(days=end),
            "value": value, "uncertainty": 1.0, "source": "validated full interval estimate",
            "measurement_boundary": boundary, "unit": "kWh", "meter_id": meter, "origin": origin}


def test_m6_interval_calibration_stays_with_same_meter_boundary_and_contiguous_period(tmp_path):
    journal = MeterJournal(tmp_path / "heat.sqlite3")
    _reading(journal, 0, 100)
    _reading(journal, 4, 120)
    _reading(journal, 5, 5, action="replacement")
    _reading(journal, 6, 4)
    _reading(journal, 0, 0, boundary="circuit_heat")
    _reading(journal, 4, 11, boundary="circuit_heat")
    estimates = [_estimate(0, 1, 5), _estimate(1, 4, 10), _estimate(0, 4, 40, "room_emission"),
                 _estimate(0, 4, 500, meter="other")]
    result = energy_report(journal.report(), estimates=estimates, meter_installation=PRIMARY)
    intervals = result["thermal"]["meter_intervals"]
    dwelling = [row for row in intervals if row["measurement_boundary"] == "dwelling_import"]
    assert dwelling[0]["calibration_status"] == "interval_scale"
    assert dwelling[0]["estimate"]["value"] == 15
    assert dwelling[0]["scale"]["factor"] == pytest.approx(20 / 15)
    assert dwelling[0]["scale"]["lower"] < dwelling[0]["scale"]["factor"] < dwelling[0]["scale"]["upper"]
    assert dwelling[0]["resolution_scope"] == "meter_interval_total"
    assert [row["status"] for row in dwelling[1:]] == ["replacement", "needs_review"]
    assert all(row["energy_kwh"] is None for row in dwelling[1:])
    assert intervals[0]["calibration_status"] == "missing_estimate"
    overlap = energy_report(journal.report(), estimates=[*estimates, _estimate(0, 4, 12)],
                            meter_installation=PRIMARY)
    assert overlap["thermal"]["meter_intervals"][1]["calibration_status"] == "overlap_or_gap"


def test_m6_meter_boundary_and_pump_origins(tmp_path):
    journal = MeterJournal(tmp_path / "heat.sqlite3")
    _reading(journal, 0, 2)
    _reading(journal, 4, 20)
    estimates = [_estimate(0, 4, 10)]
    result = energy_report(journal.report(), estimates=estimates, pump={"runtime_s": 3600},
                           metrics={"comfort_degree_hours": {"main": {"normal": 2}},
                                    "data_gaps": ["missing solar input"]})
    assert result["savings"]["status"] == "not_demonstrated"
    assert result["savings"]["saving_percent"] is None
    assert result["pump"]["unit"] == "s" and result["pump"]["energy_kwh"] is None
    assert result["comfort_degree_hours"]["main"]["normal"] == 2
    assert result["data_gaps"] == ["missing solar input"]
    assert result["thermal"]["meter_intervals"][0]["calibration_status"] == "uncertain_dwelling_boundary"
    result = energy_report(
        journal.report(), estimates=estimates,
        pump={"runtime_s": 3600, "power_w": 25, "power_source": "pump nameplate", "power_uncertainty_w": 10},
        meter_installation=PRIMARY | {"other_consumers": [
            {"name": "bathroom radiator", "included": True, "accounted_for": False},
        ]},
    )
    assert result["thermal"]["meter_installation"]["uses_primary_flow_as_secondary"] is False
    assert "unaccounted_other_consumers" in result["thermal"]["meter_installation"]["issues"]
    assert result["thermal"]["meter_intervals"][0]["scale"] is None
    assert result["pump"]["source"] == "pump nameplate"
    assert result["pump"]["measured_or_estimated"] == "estimated"
    assert result["pump"]["value"] == pytest.approx(0.025)
    assert result["pump"]["uncertainty"] == pytest.approx(0.01)
    measured = energy_report(journal.report(), pump={"energy_kwh": 0.032, "source": "separate pump meter",
                                                     "uncertainty_kwh": 0.002})
    assert measured["pump"]["measured_or_estimated"] == "measured"
    assert measured["pump"]["measurement_boundary"] == "pump_electricity"


def test_m6_savings_requires_comparable_measured_multiday_blocks(tmp_path):
    journal = MeterJournal(tmp_path / "heat.sqlite3")
    for days, kwh in ((0, 100), (3, 140), (6, 172), (9, 212), (12, 244)):
        _reading(journal, days, kwh)
    blocks = [
        {"start": ORIGIN + timedelta(days=start), "end": ORIGIN + timedelta(days=start + 3),
         "mode": "baseline" if i % 2 == 0 else "adaptive"}
        for i, start in enumerate(range(0, 12, 3))
    ]
    comparison = {"method": "alternating_blocks", "meter_id": "test-meter", "blocks": blocks,
                  "origin": "site_observation",
                  "evidence_reference": "synthetic measured-block fixture", "usage_basis": "matched activities",
                  "weather_basis": "matched weather records", "thermal_storage_basis": "matched floor and mass states",
                  "external_heat_basis": "matched ancillary sources", "comparable_usage": True,
                  "comparable_weather": True, "comparable_start_end_storage": True, "comparable_external_heat": True}
    site = PRIMARY | {"origin": "site_observation"}
    result = energy_report(journal.report(), meter_installation=site, comparison=comparison)["savings"]
    assert result["status"] == "measured_comparison"
    assert result["saving_kwh"] == pytest.approx(16)
    assert result["saving_percent"] == pytest.approx(20)
    assert result["uncertainty_kwh"] == pytest.approx(0.4)
    for variant, reason in (
        ({"comparable_start_end_storage": False}, "incomparable_blocks"),
        ({"meter_id": "wrong-meter"}, "uncertain_dwelling_boundary"),
        ({"blocks": blocks[:2]}, "alternation_unproved"),
        ({"blocks": [blocks[0] | {"end": ORIGIN + timedelta(days=1)}, *blocks[1:]]}, "single_day_comparison"),
    ):
        result = energy_report(journal.report(), meter_installation=site,
                               comparison=comparison | variant)["savings"]
        assert result["status"] == "not_demonstrated" and result["reason"] == reason
        assert result["saving_percent"] is None
    result = energy_report(journal.report(), meter_installation=PRIMARY,
                           comparison=comparison | {"origin": "synthetic"})["savings"]
    assert result["status"] == "synthetic_comparison" and result["synthetic_reduction_percent"] == pytest.approx(20)
    assert result["saving_percent"] is None and result["saving_kwh"] is None
    mixed = energy_report(journal.report(), meter_installation=PRIMARY, comparison=comparison)["savings"]
    assert mixed["reason"] == "unmatched_evidence_origin" and mixed["saving_percent"] is None


def test_m6_report_in_runtime_checks_identical_meter_boundary_and_origin(tmp_path):
    from custom_components.thermotwin.planning_state import ensure_state
    from custom_components.thermotwin.simulation import Simulation

    sim = Simulation("UTC")
    assist = ensure_state(sim).assistance
    journal = MeterJournal(tmp_path / "heat.sqlite3")
    _reading(journal, 0, 100)
    _reading(journal, 4, 120)
    assist.configure({"energy": {"estimates": [_estimate(0, 4, 15)], "meter_installation": PRIMARY}})
    result = assist.report(sim, meters=journal.report())["energy"]["thermal"]["meter_intervals"][0]
    assert result["calibration_status"] == "interval_scale" and result["origin"] == "synthetic"
    assert result["estimate"]["origin"] == "synthetic"
    assist.configure({"energy": {"meter_installation": PRIMARY | {"origin": "site_observation"}}})
    result = assist.report(sim, meters=journal.report())["energy"]["thermal"]["meter_intervals"][0]
    assert result["calibration_status"] == "unmatched_evidence_origin" and result["scale"] is None


def test_m6_only_calibrated_diagnostics_emit_kwh():
    model = default_model({"rooms": [{"id": "main"}], "circuits": [{"id": "main", "room_id": "main", "valve_group": "main"}]})
    controls = ThermalControls(True, {model.circuit_ids[0]: 0.5})
    disturbances = ThermalDisturbances(outdoor_c=8, supply_c=35)
    end = ORIGIN + timedelta(minutes=1)
    state = model.initial_state({"main": 20})
    result = model.advance(state, 60, controls, disturbances)
    estimate = modeled_input(result.diagnostics, ORIGIN, end)
    assert estimate["unit"] == THERMAL_PROXY_UNIT and estimate["value"] > 0
    assert estimate["measurement_boundary"] == "floor_heat_input_proxy"
    assert "heat_input_by_circuit_kwh" not in estimate
    model = replace(model, energy_anchor="bench",
                    energy_calibration=EnergyCalibration("bench", "hydronic_input", 60, model.circuit_ids))
    state = model.initial_state({"main": 20})
    result = model.advance(state, 60, controls, disturbances)
    estimate = modeled_input(result.diagnostics, ORIGIN, end, uncertainty_kwh=0.1, meter_id="circuits")
    assert estimate["unit"] == "kWh" and estimate["value"] > 0
    assert estimate["measurement_boundary"] == "circuit_heat"
    assert estimate["uncertainty"] == 0.1
    with pytest.raises(ValueError, match="does not cover"):
        modeled_input(result.diagnostics, ORIGIN, ORIGIN + timedelta(seconds=61))
