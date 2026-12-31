"""Live estimates stay separate from the immutable hourly predictions."""

from datetime import datetime

import pytest

from custom_components.thermotwin import room_forecast as rf, room_outlook
from custom_components.thermotwin.observe_quality import _Span, utc_text
from custom_components.thermotwin.room_shadow import instantaneous_response
from test_room_thermal import HOUR, MIN, NOW, ROOM, WIN, ZONE, event, issue, journal
from test_shadow import PUMP, VALVE, _activate, _profile


def test_rolling_pulse_has_short_knots_residual_heat_and_no_archive_effect(journal):
    store, bindings = journal
    _activate(store, bindings, _profile())
    old = issue(store, bindings)
    data = rf.report(store, NOW, include_timeline=True)
    view = data["current"][ZONE].pop("timeline")
    assert old == data == rf.report(store, NOW)
    assert view["phase"] == "heating" and view["method"] == "thermal"
    curve = {round((datetime.fromisoformat(t) - NOW) / MIN): v for t, v in view["forecast"]}
    assert sorted(curve) == [*range(0, 61, 5), *range(75, 181, 15), *range(210, 361, 30), *range(420, 1441, 60)]
    assert curve[0] == 20
    assert curve[30] == pytest.approx(20.05 + 2 * instantaneous_response(0, 1, .5), abs=.0001)
    assert curve[150] == pytest.approx(20.25 + 2 * instantaneous_response(0, 1, 2.5), abs=.0001)
    assert len(view["events"]) == 1 and view["events"][0]["kind"] == "heating"


def test_update_after_stop_opening_and_closure_tracks_observed_anchor(journal):
    store, bindings = journal
    _activate(store, bindings, _profile())
    for entity, state in ((PUMP, 0), (VALVE, 100), (WIN, "off"), (ROOM, 20)):
        event(store, bindings[entity], NOW, state)

    def view(t):
        return rf.report(store, NOW + t * MIN, include_timeline=True)["current"][ZONE]["timeline"]

    assert view(1)["phase"] == "cooling"
    event(store, bindings[WIN], NOW + MIN, "on")
    assert view(2)["phase"] == "ventilating"
    event(store, bindings[WIN], NOW + 10 * MIN, "off")
    event(store, bindings[ROOM], NOW + 10 * MIN, 18)
    after = view(11)
    assert after["phase"] == "recovery"
    assert after["forecast"][0] == [utc_text(NOW + 11 * MIN), 18]
    assert after["events"][-1]["end"] == utc_text(NOW + 10 * MIN)
    assert view(80)["forecast"] == []


def test_steady_state_and_missing_features_do_not_fabricate_heat():
    partial = _Span(NOW - HOUR, NOW, 50, "%", "recorded")
    assert room_outlook._events({WIN: [partial]}, [(WIN,)], NOW - HOUR, NOW, contact=True) == []
    profile = _profile()
    zone = profile["zones"][ZONE]
    for features, horizon in (({"intercept": 0.}, 24), (None, 3)):
        result = room_outlook.timeline(profile, zone, {}, NOW, 19, features, False, 0, {VALVE: 1}, None)
        assert result["phase"] == "idle"
        assert {v for _, v in result["forecast"]} == {19}
        assert result["forecast"][-1][0] == utc_text(NOW + horizon * HOUR)
        assert result["measured"] == [[utc_text(NOW), None]]

    zone["shadow"]["groups"] = {key: {"gain_k_per_h": 1e308} for key in ("loop", "shared")}
    overflow = room_outlook.timeline(profile, zone, {}, NOW, 19, {"intercept": 0.}, False, 1, {VALVE: 1}, None)
    assert overflow["forecast"] == []


def test_phase_edges_require_continuous_joint_evidence_and_merge_parallel_valves():
    from custom_components.thermotwin.room_phases import heat_phase

    def span(a, b, value):
        return _Span(NOW + a * MIN, NOW + b * MIN, value, "%", "recorded")

    spans = {PUMP: [span(-90, -60, 0), span(-60, 10, 40)],
             VALVE: [span(-90, -20, 100), span(-20, 10, 0)],
             "other": [span(-90, -30, 0), span(-30, 10, 100)]}
    assert heat_phase(spans, PUMP, [VALVE, "other"], NOW - MIN) == "startup"
    assert heat_phase(spans, PUMP, [VALVE, "other"], NOW) == "heating"
    assert heat_phase(spans, PUMP, [VALVE], NOW) == "cooling"
    spans[PUMP] = [span(-90, -60, 0), span(-59, 10, 100)]
    assert heat_phase(spans, PUMP, [VALVE, "other"], NOW) is None
    raw = _profile()
    view = room_outlook.timeline(raw, raw["zones"][ZONE], spans, NOW, 20, None, False, 1, {VALVE: 0, "other": 1}, None)
    assert view["phase"] == "unknown"
    spans[PUMP] = [span(-90, -21, 100), span(-19, 10, 0)]
    assert heat_phase(spans, PUMP, [VALVE], NOW) is None
    raw = _profile()
    view = room_outlook.timeline(raw, raw["zones"][ZONE], spans, NOW, 20, None, False, 0, {VALVE: 0}, None)
    assert view["phase"] == "unknown" and "phase_scales" not in view


PHYSICS = dict(open_min=4, close_min=3, supply_c=35, inner_mm=12, fallback_lph=80,
               pipe_w_mk=2, surface_w_m2k=8, floor_wh_m2k=30, room_wh_m2k=40, loss_w_m2k=.6)


def test_balance_conserves_energy_and_integrates_valve_stroke():
    from custom_components.thermotwin.room_balance import step, stroke

    assert stroke(0, 1, 2, PHYSICS) == (.5, .25)
    assert stroke(.5, 1, 4, PHYSICS) == (1, .875)
    assert stroke(1, 0, 6, PHYSICS) == (0, .25)
    branches = [("a", 9, 100, 120), ("b", 6, 70, 80)]
    for demand in (0, .4, 1):
        water, floor, room = step(([31, 26], 24, 20), branches, {"a": demand, "b": 0}, .1, 10, PHYSICS, 5)
        stored = 9 * (water[0] - 31) + 6 * (water[1] - 26) + 300 * (floor - 24) + 400 * (room - 20)
        assert stored == pytest.approx(.1 * (120 * demand * (35 - water[0]) - 6 * (room - 5)))
        assert room > 20 and water[1] < 26


def test_balance_changes_only_the_display_curve(journal):
    from test_room_rolling import _profile as rolling

    store, bindings = journal
    raw = rolling()
    _activate(store, bindings, raw)
    original = rf.report(store, NOW, include_timeline=True)
    for invalid in ({"open_min": True}, {"floor_wh_m2k": 0}, {"scale": 1.1}):
        with pytest.raises(ValueError):
            rf.validate_profile(raw | {"physics": PHYSICS | invalid})
    _activate(store, bindings, raw | {"physics": PHYSICS})
    adjusted = rf.report(store, NOW, include_timeline=True)
    before, after = [v["current"][ZONE].pop("timeline") for v in (original, adjusted)]
    assert adjusted["profile"].pop("physics") == PHYSICS
    assert adjusted == original
    assert after["method"] == "physical"
    assert after["forecast"][0] == before["forecast"][0]
    assert after["forecast"][12] != before["forecast"][12]


def test_balance_restarts_only_from_contiguous_history():
    from custom_components.thermotwin.room_balance import history_start, project

    config = rf.validate_profile(_profile() | {"physics": PHYSICS})
    zone = config["zones"][ZONE]
    valves = {config["circuits"][k]["valve"]: 1 for k, path in zone["paths"].items() if path["own"]}
    spans = {e: [_Span(NOW - 14 * HOUR, NOW, 100, "%", "recorded")] for e in [config["pump"], *valves]}
    assert history_start(spans, spans, NOW) == NOW - 12 * HOUR
    for minutes in (240, 239):
        start = NOW - minutes * MIN
        spans[config["pump"]] = [_Span(NOW - 14 * HOUR, start - MIN, 100, "%", "recorded"),
                                 _Span(start, NOW, 100, "%", "recorded")]
        assert history_start(spans, spans, NOW) == start
        curve = project(config, zone, spans, NOW, 20, 10, 1, valves, (0, 60))
        assert (curve is None) == (minutes < 240)


def test_pressure_stage_selects_fixed_flows_without_interpolation():
    from custom_components.thermotwin.room_joint_plan import group_flows
    from custom_components.thermotwin.room_thermal import heat_inputs

    raw = _profile() | {"pressure_stage": 1}
    for key, circuit in raw["circuits"].items():
        circuit.pop("flow_lph", None)
        circuit["flow_by_stage_lph"] = {"1": 60 if key == "loop" else 30, "3": 85}
    config = rf.validate_profile(raw)
    assert rf.validate_profile(config) == config
    assert group_flows(config) == {"loop": 90}
    assert group_flows(rf.validate_profile(config | {"pressure_stage": 3})) == {"loop": 170}
    second = rf.validate_profile(config | {"pressure_stage": 2})
    assert group_flows(second) == {"loop": None}
    assert not heat_inputs(second["circuits"], {VALVE: (1, True)}, 35, {"loop": 26})
    assert heat_inputs(second["circuits"], {VALVE: (0, False)}, None, {})["loop"][0] == 0
    assert group_flows(rf.validate_profile(second | {"pressure_stage": 1})) == {"loop": 90}
    for stage in (0, 4, True, 1.5, "1", None):
        with pytest.raises(ValueError):
            rf.validate_profile(raw | {"pressure_stage": stage})
    for table in ({"4": 90}, {"2": True}, {"1": 0}, {"1": float("nan")}):
        raw["circuits"]["loop"]["flow_by_stage_lph"] = table
        with pytest.raises(ValueError):
            rf.validate_profile(raw)


def test_balance_tracks_settled_mixed_supply_and_never_guesses_stage_flow():
    from custom_components.thermotwin.room_balance import project, supply_history

    raw = _profile() | {"pressure_stage": 1, "physics": PHYSICS}
    for circuit in raw["circuits"].values():
        circuit["flow_by_stage_lph"] = {"1": 80}
    config = rf.validate_profile(raw)
    zone = config["zones"][ZONE]
    start = NOW - 12 * HOUR
    spans = {e: [_Span(start, NOW, 100, "%", "recorded", "observed")] for e in (PUMP, VALVE)}
    supply = config["supply"]

    def prediction(profile):
        return project(profile, zone, spans, NOW, 20, 10, 1, {VALVE: 1}, (0, 60))

    baseline = prediction(config)
    spans[supply] = [_Span(start + 9 * MIN, NOW, 45, "°C", "recorded", "observed")]
    assert prediction(config) == baseline
    spans[supply] = [_Span(start + 10 * MIN, NOW, 45, "°C", "recorded", "observed")]
    assert prediction(config)[1] > baseline[1]
    assert config["circuits"]["loop"]["flow_lph"] == 80
    assert prediction(rf.validate_profile(config | {"pressure_stage": 2})) is None
    spans[supply] = [_Span(NOW - 4 * MIN, NOW, 45, "°C", "recorded", "observed")]
    spans["other"] = [_Span(start, NOW - 2 * MIN, 100, "%", "recorded", "observed"),
                      _Span(NOW - 2 * MIN, NOW - MIN, 100, "%", "recorded", "observed")]
    assert list(supply_history(config, spans, [VALVE, "other"], start, NOW)) == [(NOW - 4 * MIN, NOW, 45)]
    spans[PUMP] = [_Span(start, NOW, 40, "%", "recorded", "observed")]
    assert not list(supply_history(config, spans, [VALVE], start, NOW))


TRANSFER = dict(skin_wh_m2k=10, conduction_w_m2k=20)


def test_separate_surfaces_conserve_energy_with_measured_and_modelled_outlets():
    from custom_components.thermotwin.room_transfer import step

    branches = [("a", 9, 100, 120, 6, "first"), ("b", 6, 70, 80, 4, "second")]
    state = ([(31, 24, 22), (26, 22, 21)], 20)
    p = PHYSICS | {"transfer": TRANSFER}
    for outlets in (None, {"first": 27}):
        stores, room = step(state, branches, {"a": 1, "b": 0}, .1, 10, p, 5, returns=outlets)
        delta = 400 * (room - 20)
        for before, after, (_, cw, _, _, area, _) in zip(state[0], stores, branches, strict=True):
            delta += sum(c * (x - y) for c, x, y in zip((cw, 20 * area, 10 * area), after, before, strict=True))
        outlet = 27 if outlets else stores[0][0]
        assert delta == pytest.approx(.1 * (120 * (35 - outlet) - 6 * (room - 5)))
        assert stores[0][1] > stores[0][2] > room > 20
    slow = step(state, branches, {"a": 0, "b": 0}, .1, 10, p | {"surface_w_m2k": 3}, 5)
    fast = step(state, branches, {"a": 0, "b": 0}, .1, 10, p, 5)
    assert fast[1] > slow[1] and fast[0][0][2] < slow[0][0][2]


def test_surface_parameters_and_return_require_local_evidence():
    from custom_components.thermotwin.room_balance import project
    from custom_components.thermotwin.room_transfer import return_history
    from test_room_thermal import CONFIG

    def profile(**options):
        return rf.validate_profile(CONFIG | {"physics": PHYSICS | {"transfer": TRANSFER | options}})

    for invalid in (dict(room_by_zone={ZONE: {"room_wh_m2k": 10}}),
                    dict(room_by_zone={ZONE: {"room_wh_m2k": 0, "loss_w_m2k": 2}}),
                    dict(room_by_zone={ZONE: {"room_wh_m2k": 30, "loss_w_m2k": -1}}),
                    dict(surface_by_zone={"unknown": 7}), dict(weights={ZONE: {"other": 1}}),
                    dict(skin_wh_m2k=30), dict(conduction_w_m2k=0), dict(surface_by_zone={ZONE: True})):
        with pytest.raises(ValueError):
            profile(**invalid)
    cfg = profile(surface_by_zone={ZONE: 6}, weights={ZONE: {"loop": 1}})
    assert rf.validate_profile(cfg) == cfg
    start = NOW - 6 * HOUR
    spans = {e: [_Span(start, NOW, 100, "%", "recorded", "observed")] for e in (PUMP, VALVE)}
    back = cfg["circuits"]["loop"]["return_sensor"]
    spans[cfg["supply"]] = [_Span(start + 10 * MIN, NOW, 40, "°C", "recorded", "observed")]

    def predict():
        return project(cfg, cfg["zones"][ZONE], spans, NOW, 20, 10, 1, {VALVE: 1}, (0, 60))

    baseline = predict()
    room = dict(room_wh_m2k=60, loss_w_m2k=1.2)
    local = profile(surface_by_zone={ZONE: 6}, weights={ZONE: {"loop": 1}}, room_by_zone={ZONE: room})
    shared = cfg | {"physics": cfg["physics"] | room}
    assert rf.validate_profile(local) == local
    args = spans, NOW, 20, 10, 1, {VALVE: 1}, (0, 60)
    adjusted = project(local, local["zones"][ZONE], *args)
    assert adjusted != baseline and adjusted == project(shared, shared["zones"][ZONE], *args)
    from copy import deepcopy

    duplicate = deepcopy(local)
    first = duplicate["zones"][ZONE]
    first["paths"]["loop"]["meters"] /= 2
    duplicate["zones"]["other"] = deepcopy(first)
    duplicate = rf.validate_profile(duplicate)
    second = duplicate["zones"]["other"]
    expected = duplicate | {"physics": cfg["physics"]}
    assert project(duplicate, second, *args) == project(expected, second, *args)
    assert project(duplicate, second, *args) != project(duplicate, duplicate["zones"][ZONE], *args)
    assert project(duplicate, deepcopy(second), *args) is None
    assert predict() == baseline
    for offset, temp, origin in ((9, 27, "observed"), (10, 42, "observed"), (10, 27, None)):
        spans[back] = [_Span(start + offset * MIN, NOW, temp, "°C", "recorded", origin)]
        assert predict() == baseline
    spans[back] = [_Span(start + 10 * MIN, NOW, 27, "°C", "recorded", "observed")]
    assert predict()[1] != baseline[1]
    spans[PUMP] = [_Span(start, NOW, 40, "%", "recorded", "observed")]
    assert not list(return_history(cfg, ["loop"], spans, start, NOW))
    from custom_components.thermotwin.room_balance import supply_history

    spans[PUMP] = [_Span(start, start + MIN, 0, "%", "recorded", "observed"),
                   _Span(start + MIN, NOW, 100, "%", "recorded", "observed", measurement_at=start - MIN)]
    for sensor, value in ((back, 27), (cfg["supply"], 40)):
        spans[sensor] = [_Span(start + 20 * MIN, NOW, value, "°C", "recorded", "observed")]
    assert not list(return_history(cfg, ["loop"], spans, start, NOW))
    assert not list(supply_history(cfg, spans, [VALVE], start, NOW))


def test_return_cannot_heat_water_above_all_sources():
    from custom_components.thermotwin.room_transfer import step

    p = PHYSICS | {"transfer": TRANSFER, "supply_c": 40}
    branch = [("a", 6, 90, 130, 10, "first")]
    state = ([(39., 35., 30.)], 20.)
    args = branch, {"a": 1}, 1 / 12, 10, p, 5, 20
    assert step(state, *args, {"first": 27}) == step(state, *args)
    for _ in range(144):
        state = step(state, *args, {"first": 27})
        assert max(state[0][0]) <= 40 + 1e-9
    hot = ([(48., 46., 42.)], 20.)
    assert step(hot, *args)[0][0][0] > 40


def test_airing_replaces_window_terms_without_changing_shadow_or_archive(journal):
    from custom_components.thermotwin import room_habits as habits
    store, bindings = journal
    raw = _profile()
    for weights in raw["zones"][ZONE]["shadow"]["baseline"].values():
        weights["window_loss"] = 1.
    _activate(store,bindings,raw)
    issue(store,bindings)
    profile=store.room_forecast_profile()
    event(store,bindings[WIN],NOW,"on")
    event(store,bindings[ROOM],NOW,19)
    for entity, value in ((profile["outdoor"],0),(PUMP,0),(VALVE,0)):
        event(store,bindings[entity],NOW,value)
    instant = NOW + 2*MIN
    base = rf.report(store,instant,include_timeline=True)
    events = [habits.Episode(NOW-3*HOUR,10,(),0,1,.01,20,())]
    model = {ZONE:dict(cutoff=NOW,events=events,table={},recent=False,checked=False)}
    report=rf.report(store,instant,include_timeline=True,habits=(profile,model,"UTC"))
    view=report["current"][ZONE].pop("timeline")
    original=base["current"][ZONE].pop("timeline")
    assert view["airing"]["status"]=="open"
    assert view["airing"]["forecast"][0]==view["forecast"][0]
    assert view["forecast"][12][1] > original["forecast"][12][1]
    assert report==base
    assert rf.report(store,instant)==base
    assert "airing" not in rf.report(store,instant,include_timeline=True,
                                      habits=({},model,"UTC"))["current"][ZONE]["timeline"]
