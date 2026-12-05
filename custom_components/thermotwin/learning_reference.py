"""Independent hourly-instrumented virtual reference plant for AT-18."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from math import cos, pi, sin
from random import Random

from .learning_data import LearningBlock, LearningManifest, LearningProfile, LearningSample
from .model_observer import ForecastPlanStep, ModelObservation, WeatherInput
from .thermal_model import ThermalControls, ThermalDisturbances, default_model

SOURCE = "synthetic_reference_building"
START = datetime(2026, 1, 1, tzinfo=UTC)
HOUR = timedelta(hours=1)
# Frozen before the end test. New noise and weather enter each subsequent period.
PERIODS = (("training", 3), ("selection", 10), ("reference", 14), ("end", 18), ("shadow", 12), ("drift", 8))
SEED = 51018


def reference_model():
    return default_model({"rooms": [{"id": "test_room", "temperature_sensor": "virtual:reference", "temperature_max_c": 35.0}],
                          "circuits": [{"id": "test_loop", "room_id": "test_room", "valve_group": "test_valve"}]})


def _weather(h):
    return 8 + 5*sin(2*pi*(h-5)/24) + 2.5*cos(2*pi*h/(24*6.7))


def _control(h):
    # The pump and valve follow a pre-issued test schedule. No physical endpoint exists.
    day, hour = divmod(h, 24)
    on = 4 <= hour < 7 or 14 + day % 3 <= hour < 17 + day % 3
    return ThermalControls(on, {"test_loop": .23 + .035*(day % 5) if on else 0}, source="virtual_reference_actuators")


def reference_blocks():
    model = reference_model()
    profile = LearningProfile(("test_room",))
    air = floor = mass = 21.
    noise = Random(SEED)
    by_role = {}
    hour = 0
    for role, days in PERIODS:
        samples = []
        for _ in range(24 * days):
            at = START + hour * HOUR
            control = _control(hour)
            weather = tuple(WeatherInput(at + k*HOUR, at, _weather(hour+k), SOURCE, at, "synthetic")
                            for k in range(24))
            plan = tuple(ForecastPlanStep(at + k*HOUR, _control(hour+k)) for k in range(24)
                         if k == 0 or _control(hour+k) != _control(hour+k-1))
            measured = air + noise.gauss(0, .085)
            obs = ModelObservation(at, air_c={"test_room": measured}, floor_c={"test_room": floor + noise.gauss(0, .08)},
                                   air_sigma_k={"test_room": .09}, floor_sigma_k={"test_room": .09},
                                   available_at=at, measured_at=at)
            supply = 32.
            disturbances = ThermalDisturbances(outdoor_c=_weather(hour), supply_c=supply)
            samples.append(LearningSample(obs, control, disturbances, plan, weather, "synthetic",
                                           at, at, at + 24*HOUR))
            # Three independent heat balances use explicit 60 s steps and known physical priors.
            # The last block changes the exterior boundary, simulating a structural disturbance.
            for _step in range(60):
                exchange = 16 * (floor - air)
                storage = 8 * (mass - air)
                loss = (1.7 if role != "drift" else 6.5) * (_weather(hour) - air)
                water = 110 * .56 * control.effective_flow["test_loop"] * max(0, supply-floor)
                air, floor, mass = (air + 60*(exchange+storage+loss)/120000,
                                    floor + 60*(water-exchange)/240000,
                                    mass - 60*storage/360000)
            hour += 1
        by_role[role] = LearningBlock(role, samples[0].at, samples[-1].at, tuple(samples), SOURCE, "synthetic")
    manifest = LearningManifest(profile, *(by_role[role] for role in ("training","selection","end","reference")))
    return model, manifest, by_role["shadow"], by_role["drift"]


def _reference_simulation(now):
    from .simulation import Simulation
    sim = Simulation("UTC")
    config = sim.configuration()
    config["rooms"] = [dict(config["rooms"][0], id="test_room", temperature_sensor="virtual:reference")]
    config["circuits"] = [dict(config["circuits"][0], id="test_loop", room_id="test_room", valve_group="test_valve")]
    sim.configure(config)
    sim._now = now
    sim._seconds = int((now - sim._epoch).total_seconds())
    sim.control_action("commission", {"preset": "flow_required"}, installation=SOURCE)
    sim.control_action("mode", {"mode": "OFF"}, installation=SOURCE)
    sim.control_action("configure", {"settings": {"valves": {"test_valve": {"open_delay_s": 0}}}}, installation=SOURCE)
    sim.model_action("enable", {}, 0)
    sim._model_lab.enable_learning(sim, SOURCE)
    return sim


def _serving(sim):
    rows = sim._model_lab.forecast(sim)
    return {"model_version": sim._model_lab.model.version,
            "forecast_versions": sorted({row.model_version for row in rows}),
            "learning_versions": sorted({row.plan.get("learning_version", "base") for row in rows}),
            "horizons_h": [row.horizon_seconds / 3600 for row in rows],
            "forecast_c": [row.air_c["test_room"] for row in rows]}


def run_reference(cancel=None):
    """Fit the independent plant and exercise the real model switch, restart and rollback paths."""
    from .learning_evaluation import evaluate_candidate, fit_candidate
    from .learning_evaluation_replay import check_cancelled
    from .compute.operations import evaluation_summary
    from .simulation import Simulation

    base, manifest, shadow, drift = reference_blocks()
    profile = manifest.profile
    now = max(manifest.end.end, manifest.reference.end)
    sim = _reference_simulation(now)
    lab = sim._model_lab
    learning = lab.learning
    registry = learning.registry
    assert (base.version, profile.profile_id) == (lab.model.version, learning.profile.profile_id)
    programs = sim.configuration()["programs"]
    ticket = registry.reserve_fit(now=now, data_end=now, valid_new_samples=len(manifest.training.samples),
                                  resources_available=True, control_busy=False, full=True)
    fit = fit_candidate(base, profile, manifest.training, manifest.selection, manifest=manifest, cancel=cancel, actuator_profile=learning.actuator_profile)
    reports = [evaluate_candidate(fit, base, profile, block, cancel=cancel) for block in (manifest.end, manifest.reference)]
    candidate = registry.record_fit(fit.as_dict(), ticket=ticket, now=now, evaluations=reports,
                                    active_model_version=base.version)
    output = {"origin": "synthetic", "source": SOURCE, "installation": "isolated_reference",
              "seed": SEED, "candidate": candidate, "manifest": manifest.as_dict(),
              "evaluation": evaluation_summary(fit.as_dict(), reports), "active_before": registry.active_id,
              "profile": profile.as_dict(), "ventilation_preheat_fraction": 0}
    if not candidate:
        return output | {"status": "unqualified"}
    learning.synchronize(sim, lab)
    warnings_seen = False
    for block in (shadow, drift):
        for row in block.samples:
            check_cancelled(cancel)
            at = sim._now = row.at
            sim._seconds = int((at - sim._epoch).total_seconds())
            # The independent plant supplies the observations and pre-issued actuator schedule.
            # Time passes only when another sensor receipt arrives.
            sim._plant["test_room"].air = row.observation.air_c["test_room"]
            lab.observer.update(row.observation, row.controls, row.disturbances)
            lab.last_sample = sim._seconds
            learning.observe_outcomes(sim, row.observation, row.controls, row.disturbances, True)
            if registry.candidate_id and registry.snapshot()["shadow_days"] >= profile.minimum_shadow_days:
                output["shadow_days_at_promotion"] = registry.snapshot()["shadow_days"]
                output["serving_before"] = _serving(sim)
                registry.promote(candidate, now=at)
                learning.synchronize(sim, lab)
                output["serving_promoted"] = _serving(sim)
                output["promoted_at"] = at.isoformat()
                output["active_factors"] = registry.factors
            if block is drift and at == drift.start:
                sim.control_action("mode", {"mode": "READY"}, installation=SOURCE)
                output["mode_before_drift"] = sim._local_control.sequence.operating_state
            plan, steps = row.known_plan()
            learning.issue_due(lab, at, row.controls, row.disturbances, plan, steps, row.weather)
            warnings_seen |= registry.band_multiplier > 1 and not registry.fallback_required
    output["drift"] = {"warning_seen": warnings_seen, "fallback_required": registry.fallback_required,
                       "band_multiplier": registry.band_multiplier,
                       "operating_state": sim._local_control.sequence.operating_state}
    sim = Simulation.from_state(sim.export_state(), restart=True)
    lab = sim._model_lab
    restored = lab.learning.registry
    output["restored_active"] = restored.active_id
    output["serving_restored"] = _serving(sim)
    output["rolled_back_to"] = restored.rollback(now=drift.end, reason="reference_drift")
    lab.learning.synchronize(sim, lab)
    output["serving_rollback"] = _serving(sim)
    valve = sim._local_control.valve_profiles["test_valve"]
    output["fixed_valve_timing"] = {"open_delay_s": valve.open_delay_s, "default_fields": valve.default_times,
                                    "fit_profile": fit.as_dict().get("actuator_profile")}
    output["programs_preserved"] = sim.configuration()["programs"] == programs
    qualified = (output.get("shadow_days_at_promotion", 0) >= 7 and warnings_seen and registry.fallback_required
                 and output.get("mode_before_drift") == "READY" and output["drift"]["operating_state"] == "FALLBACK"
                 and output["restored_active"] == candidate and output["rolled_back_to"] == registry.base_id
                 and output["programs_preserved"] and valve.open_delay_s == 0
                 and "open_delay_s" not in valve.default_times
                 and "close_delay_s" in valve.default_times
                 and output["fixed_valve_timing"]["fit_profile"] == lab.learning.actuator_profile
                 and output["serving_before"]["learning_versions"] == [registry.base_id]
                 and output["serving_promoted"]["learning_versions"] == [candidate]
                 and output["serving_rollback"]["learning_versions"] == [registry.base_id]
                 and output["serving_before"]["forecast_c"] != output["serving_promoted"]["forecast_c"]
                 and output["serving_restored"]["forecast_versions"] == [fit.model.version]
                 and output["serving_rollback"]["forecast_versions"] == [base.version])
    return output | {"status": "passed" if qualified else "unqualified"}
