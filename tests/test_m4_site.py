"""M4 site profile and synthetic scenario contract."""

import json
from copy import deepcopy
from dataclasses import replace

import pytest

from custom_components.thermotwin.configuration import Configuration, demo_configuration
from custom_components.thermotwin.model_site import build_site_air_scenario, build_site_model
from custom_components.thermotwin.thermal_air import OUTDOORS
from custom_components.thermotwin.thermal_model import ThermalControls, ThermalDisturbances, default_model


def _conf():
    return demo_configuration("Europe/Berlin").to_dict()


def _profile():
    return {
        "schema_version": 1,
        "rooms": {
            "main": {"volume_m3": 61, "volume_uncertainty_fraction": .13},
            "neighbor": {"area_m2": 14.5},
        },
        "links": [{
            "room_a": "main", "room_b": "neighbor", "link_type": "door", "adjacency": "connected",
            "thermal_conductance_w_k": 2, "open_exchange_kg_s": .015,
            "open_probability": .7, "empirical_air_conductance_w_k": 2.5,
        }],
    }


def _scenario():
    return {
        "schema_version": 1,
        "outdoor_c": 9,
        "pressure_or_wind_known": True,
        "window_open": {"main": True, "neighbor": True},
        "doors_open": [{"room_a": "main", "room_b": "neighbor", "open": True}],
        "air_flows": [
            {"source": OUTDOORS, "target": "main", "kg_s": .012},
            {"source": "main", "target": "neighbor", "kg_s": .012},
            {"source": "neighbor", "target": OUTDOORS, "kg_s": .012},
        ],
    }


def test_empty_profile_preserves_the_default_version_and_state_exactly():
    configuration = _conf()
    default = default_model(configuration)
    for profile in (None, {}, {"schema_version": 1}, {"schema_version": 1, "rooms": {}, "links": []}):
        model = build_site_model(configuration, profile)
        assert model == default
        assert model.describe() == default.describe()
    with pytest.raises(ValueError, match="JSON object"):
        build_site_model(configuration, [])
    with pytest.raises(ValueError, match="schema_version"):
        build_site_model(configuration, {"schema_version": True})


def test_default_model_revision_tracks_graph_and_parameters():
    configuration = _conf()
    model = default_model(configuration)
    reordered = configuration | {"rooms": list(reversed(configuration["rooms"])),
                                 "circuits": list(reversed(configuration["circuits"]))}
    assert default_model(reordered).version == model.version
    rerouted = deepcopy(configuration)
    rerouted["circuits"][0]["path_room_ids"] = ["neighbor"]
    new = default_model(rerouted)
    assert new.version != model.version
    assert new.topology_revision != model.topology_revision
    changed = model.with_multipliers(heat=1.5)
    assert changed.model_revision != model.model_revision
    assert changed.describe()["relative_multipliers"] == {"heat": 1.5, "loss": 1.0}
    state = model.initial_state({"main": 20, "neighbor": 21})
    with pytest.raises(ValueError, match="model version or topology has changed"):
        changed.observation(state)
    assert changed.observation(changed.transfer_state(state, from_model=model)).air_c == state.air_c
    with pytest.raises(ValueError, match="model version or topology has changed"):
        model.transfer_state(state, from_model=changed)


def test_site_geometry_preserves_m1_limits_and_reports_provenance():
    configuration = _conf()
    configuration["rooms"][0]["temperature_max_c"] = 25.0
    profile = _profile()
    before = deepcopy(profile)
    model = build_site_model(configuration, profile)
    snapshot = model.describe()
    assert profile == before
    assert snapshot["site_profile_version"] == 1
    assert snapshot["site_geometry"]["neighbor"] == {"area_m2": 14.5}
    assert snapshot["rooms"]["main"]["volume"] == {
        "m3": 61, "source": "entered_volume", "uncertainty_fraction": .13,
    }
    assert snapshot["rooms"]["neighbor"]["volume"] == {
        "m3": 36.25, "source": "assumed_height_2.5_m", "uncertainty_fraction": .35,
    }
    assert snapshot["rooms"]["main"]["upper_c"] == 25
    assert snapshot["rooms"]["main"]["sensor"] == "virtual:main"
    assert snapshot["circuits"]["loop_main"]["room_id"] == "main"
    assert snapshot["room_links"][0]["source"] == "site_profile_prior"
    assert snapshot["energy_scale"] == "unanchored_model_prior"
    json.dumps(snapshot, allow_nan=False)
    derived = build_site_model(configuration, {
        "schema_version": 1, "rooms": {"neighbor": {"area_m2": 14.5, "height_m": 2.75}},
    }).describe()
    assert derived["rooms"]["neighbor"]["volume"] == {
        "m3": 14.5 * 2.75, "source": "area_times_height", "uncertainty_fraction": .15,
    }
    assert derived["rooms"]["main"]["volume"]["m3"] is None


def test_revisions_ignore_names_schedules_and_order_but_capture_bindings_and_fit():
    configuration = _conf()
    profile = _profile()
    model = build_site_model(configuration, profile)
    original = model.describe()
    cosmetic = deepcopy(configuration)
    cosmetic["rooms"].reverse()
    cosmetic["circuits"].reverse()
    cosmetic["rooms"][0].update(name="Renamed room", program_id="reduced")
    cosmetic["programs"][0]["points"][0].update(local_time="07:15")
    cosmetic["overrides"] = [{
        "id": "event", "room_ids": ["main"], "starts_at": "2026-12-04T11:00:00Z",
        "ends_at": "2026-12-04T12:00:00Z", "timezone": "Europe/Berlin", "priority": 1,
        "reason": "Registered comfort exception", "targets": {"main": {"nominal_delta_k": 0.1}},
    }]
    cosmetic = Configuration.from_dict(cosmetic).to_dict()
    equivalent = deepcopy(profile)
    equivalent["rooms"] = dict(reversed(list(equivalent["rooms"].items())))
    equivalent["rooms"]["main"]["volume_m3"] = 61.0
    equivalent["links"][0].update(room_a="neighbor", room_b="main")
    ref = build_site_model(cosmetic, equivalent).describe()
    for key in ("version", "model_revision", "topology_revision"):
        assert ref[key] == original[key]

    parameter_change = deepcopy(profile)
    parameter_change["rooms"]["neighbor"]["height_m"] = 2.5
    tuned_site = build_site_model(configuration, parameter_change).describe()
    assert tuned_site["version"] != original["version"]
    assert tuned_site["model_revision"] != original["model_revision"]
    assert tuned_site["topology_revision"] == original["topology_revision"]

    changed_graph = deepcopy(profile)
    changed_graph["links"][0] = {"room_a": "main", "room_b": "neighbor", "link_type": "open"}
    changed = build_site_model(configuration, changed_graph)
    assert changed.describe()["topology_revision"] != original["topology_revision"]
    rebound = deepcopy(configuration)
    rebound["rooms"][0]["temperature_sensor"] = "virtual:new_binding"
    assert build_site_model(rebound, profile).topology_revision != model.topology_revision

    tuned = model.with_multipliers(heat=1.5, loss=.8)
    assert tuned.describe()["model_revision"] != original["model_revision"]
    assert tuned.topology_revision == model.topology_revision
    assert model.with_multipliers().describe()["model_revision"] == original["model_revision"]
    state = model.initial_state({"main": 20, "neighbor": 20})
    controls = ThermalControls(True, {"loop_main": .5})
    inputs = ThermalDisturbances(outdoor_c=8, supply_c=35, ambient_c=19)
    learned_state = tuned.transfer_state(state, from_model=model)
    assert learned_state.model_version == tuned.version != model.version
    assert tuned.advance(learned_state, 300, controls, inputs).state.floor_c["main"] > (
        model.advance(state, 300, controls, inputs).state.floor_c["main"]
    )
    with pytest.raises(ValueError, match="matching thermal topology"):
        changed.transfer_state(state, from_model=model)
    for other in (changed, build_site_model(configuration, parameter_change), default_model(configuration)):
        with pytest.raises(ValueError, match="model version or topology has changed"):
            other.advance(state, 60, controls, inputs)


@pytest.mark.parametrize("changes, error", [
    ({"schema_version": 2}, "schema_version"),
    ({"rooms": {"unknown": {"volume_m3": 45}}}, "unsupported field"),
    ({"rooms": {"main": {"volume_m3": 45, "area_m2": 15}}}, "either"),
    ({"rooms": {"main": {"volume_m3": 45, "height_m": 2.5}}}, "requires area_m2"),
    ({"rooms": {"main": {"height_m": 2.5}}}, "either"),
    ({"rooms": {"main": {"volume_m3": None}}}, "finite"),
    ({"rooms": {"main": {"volume_m3": float("nan")}}}, "finite"),
    ({"rooms": {"main": {"area_m2": 15, "volume_uncertainty_fraction": .1}}}, "broad uncertainty"),
    ({"links": [{"room_a": "main", "room_b": "missing"}]}, "unknown M1 room"),
    ({"links": [{"room_a": "main", "room_b": "main"}]}, "invalid room link"),
    ({"links": [{"room_a": "main", "room_b": "neighbor", "thermal_conductance_w_k": -1}]}, "finite"),
    ({"links": [{"room_a": "main", "room_b": "neighbor", "open_exchange_kg_s": .05}]}, "wall cannot"),
    ({"links": [{"room_a": "main", "room_b": "neighbor", "link_type": "open", "open_probability": .6}]},
     "connected door"),
    ({"links": [{"room_a": "main", "room_b": "neighbor", "adjacency": "unknown", "thermal_conductance_w_k": 2}]},
     "only a connected link"),
    ({"links": [{"room_a": "main", "room_b": "neighbor"}, {"room_a": "neighbor", "room_b": "main"}]},
     "duplicate room link"),
    ({"air_flows": []}, "unsupported field"),
])
def test_bad_profiles_are_rejected_without_partially_applying(changes, error):
    configuration = _conf()
    profile = _profile()
    with pytest.raises(ValueError, match=error):
        build_site_model(configuration, profile | changes)
    assert build_site_model(configuration, profile).describe()["rooms"]["main"]["volume"]["m3"] == 61


def test_standalone_synthetic_scenario_is_mass_balanced_and_needs_forcing_and_volume():
    model = build_site_model(_conf(), _profile())
    scenario = _scenario()
    inputs = build_site_air_scenario(model, scenario)
    defaults = model.initial_state({"main": 21, "neighbor": 21})
    result = model.advance(defaults, 60, ThermalControls(), inputs)
    assert result.diagnostics.quantitative_exterior_air_rooms == ("main", "neighbor")
    assert result.diagnostics.air_mass_residual_kg_s == dict.fromkeys(("main", "neighbor", OUTDOORS), 0.0)
    assert result.state.air_c["main"] < result.state.air_c["neighbor"]
    for change in ({"outdoor_c": None}, {"pressure_or_wind_known": False}):
        with pytest.raises(ValueError, match="pressure or wind"):
            build_site_air_scenario(model, scenario | change)
    with pytest.raises(ValueError, match="confirmed open air link"):
        build_site_air_scenario(model, scenario | {"doors_open": []})
    with pytest.raises(ValueError, match="unbalanced airflow"):
        build_site_air_scenario(model, scenario | {"air_flows": scenario["air_flows"][:-1]})
    with pytest.raises(ValueError, match="known volume"):
        build_site_air_scenario(replace(model, rooms=default_model(_conf()).rooms), scenario)
