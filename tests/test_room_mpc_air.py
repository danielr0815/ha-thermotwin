"""Conservation, timing, manual airing and recovery in passive MPC."""
from datetime import timedelta, timezone

import pytest

from custom_components.thermotwin import room_adaptive as ad, room_mpc_air as air
from custom_components.thermotwin.room_mpc import solve
from custom_components.thermotwin.room_mpc_score import Reference, stored_at
from custom_components.thermotwin.room_ventilation import predict_ventilation
from test_room_mpc import inputs
from test_room_stability import START

PHYSICS = dict(room_wh_m2k=50, floor_wh_m2k=50, loss_w_m2k=0)
PROFILE = dict(n_eff=1, drop_k=1., duration_min=15, recovery_k=.8,
               opening={"3": {"due": [.9]*3, "expected": [.7]*3, "below": [.1]*3}})
ZONE = dict(area_m2=20, height_m=2.5, ventilation=PROFILE)


def at(minutes):
    return START + timedelta(minutes=minutes)


def gas(ppm=1400, rise=10):
    return predict_ventilation(PROFILE, anchor=START, horizon=3, indoor=20, outdoor=0, volume=50,
                               window_open=False, samples=[(at(-i), ppm-i*rise) for i in (20, 10, 0)])


def predicted(vent, *, choice=None, entry=None, state=None, aligned=None):
    state = dict(window="closed", indoor=20., outside=0., vent=vent) | (state or {})
    return air.reserve("a", ZONE, PHYSICS, state, {"airing": choice or {}}, START,
                       entry, timezone.utc, [(0, 19, 20, 23)], 60, aligned)


def test_energy_conservation_and_rebound():
    store = air.Stores(PHYSICS, "a", ZONE, 300, 15, 1., 30)
    total = contrast = 0.
    for i in range(600):
        total, contrast, room = store.step(total, contrast, 20 if i < 15 else 0)
        slow = (total-contrast)/store.capacity
        assert room*store.fast + slow*(store.capacity-store.fast) == pytest.approx(min(i+1, 15)*20)
        if i == 14:
            assert room == pytest.approx(1.)
    assert room == pytest.approx(.15, abs=.00001)
    assert total == 300
    store = air.Stores(PHYSICS | dict(loss_w_m2k=1), "a", ZONE, 300, 15, 1., 30)
    assert 0 < air.trajectory(store, [300] + [0]*600)[1] < 300


def test_live_co2_timing_probabilities_and_zero_heat():
    estimate = predicted(gas())
    info = estimate["reserve_info"]
    assert info["threshold_at"] == at(10).isoformat()
    assert [a["start"] for a in info["alternatives"]] == [0, 10, 25]
    assert info["no_opening"] == pytest.approx(.3)
    assert info["expected_wh"] == pytest.approx(.336*50*20*.7)
    assert info["remaining_wh"] == pytest.approx(info["expected_wh"])
    assert predicted(gas(1500))["reserve_info"]["no_opening"] == pytest.approx(.1)
    assert predicted(gas(900, 0)) is None
    assert predicted(dict(status="unknown")) is None
    assert not any(predicted(gas() | dict(loss_wh=0.))["loss"])
    assert not any(predicted(gas(), choice=dict(drop_k=0.))["loss"])
    assert predicted(gas(), state=dict(window="open")) is None
    assert predicted(gas(), state=dict(presence=dict(status="available", occupancy="vacation"))) is None


def test_disjoint_manual_alternatives_and_future_slots():
    choice = dict(start=at(90).isoformat(), earliest=at(30).isoformat(), latest=at(140).isoformat(),
                  probability_3h=.5, duration_min=15, drop_k=1., loss_wh=300.)
    history = dict(cutoff=START, events=[object()], table={None:(1, 100)})
    alone = predicted(dict(status="unknown"), choice=choice)
    assert alone["reserve_info"]["expected_wh"] == pytest.approx(150.)
    assert sum(check[3] for check in alone["reserve_checks"]) == pytest.approx(1.)
    assert alone["reserve_info"]["horizon_wh"] == pytest.approx(150.)
    assert predicted(gas(), choice=choice)["reserve_info"]["alternatives"][1]["start"] == 50
    assert predicted(gas(), choice=choice, aligned=at(60).isoformat())["reserve_checks"][1][0] == 60
    assert predicted(gas(900, 0), choice=choice)["reserve_info"]["expected_wh"] < 150
    assert predicted(gas(), choice=choice)["reserve_info"]["expected_wh"] > 150
    future = predicted(gas(), choice=choice, entry=history)
    assert future["loss"][-1] > alone["loss"][-1]
    missing = ZONE | dict(ventilation=PROFILE | dict(drop_k=None))
    assert air.reserve("a", missing, PHYSICS, dict(window="closed", indoor=20., outside=0., vent=gas()),
                       dict(airing=choice), START, history, timezone.utc, [(0, 19, 20, 23)], 60)
    history["cutoff"] = at(1)
    assert predicted(dict(status="unknown"), choice=choice, entry=history) == alone


def test_reserve_cannot_credit_heat_after_window_lock_or_break_dry_cap():
    args = inputs()
    z = args["zones"]["a"]
    z.update(predicted(gas(1500)))
    z["reserve_checks"] = [(0, 75, 19.5, 1.)]
    ref = Reference(z)
    grid = ref.events | {0, 2880}
    assert ref.score(((0, 75, 5, 5),), grid)["recovery_risk_k"] == pytest.approx(.5)
    assert stored_at([(0, 30, 0, 1)], 15, 60) == pytest.approx(stored_at([(0,15,0,.5)],15,60))
    z["bands"] = [(0, 19., 19., 19.)]
    plan = solve(**args, budget_s=2)
    assert plan["minute_verified"] and not plan["pulses"]
    assert plan["zones"]["a"]["recovery_risk_k"] == pytest.approx(.5)


def test_co2_replanning_keeps_lock_and_long_refresh_priority():
    args = inputs("ab")
    args["limits"]["stability"]["switch_tolerance_k"] = .1
    args["zones"]["a"]["reserve_info"] = dict(co2_status="due")
    stamps = {str(span): START.isoformat() for _, span in ad.CADENCE}
    old = dict(minute_verified=True, status="ok", searched_at=stamps, origin=START.isoformat(),
               zones={k: dict(blocked=False, points=[[None, 19, 19, 19]] * 61) for k in args["zones"]})
    weather = dict.fromkeys(args["zones"], 0.)
    assert ad._due(old, at(1), args, weather) == (360, "ventilation")
    stamps["2880"] = at(-180).isoformat()
    assert ad._due(old, at(1), args, weather) == (2880, "periodic")
    args["zones"]["b"]["blocked"] = True
    assert ad._due(old, at(1), args, weather) == (2880, "lock")


def test_real_adapter_recomputes_without_fictitious_debt_or_profile_mutation():
    from copy import deepcopy
    from test_room_adaptive import evidence

    data = evidence()
    data["config"]["physics"] = PHYSICS
    data["config"]["shadow_joint"]["stability"].update(
        anticipate_ventilation=True, manual_ventilation=True, ventilation_recovery_minutes=60)
    for k in ("a", "b"):
        data["config"]["zones"][k].update(ZONE)
        data["snapshots"][k].update(outside=0., vent=gas(1500))
    original = deepcopy(data)
    _, plan = ad.prepare(**data)
    assert data == original
    assert plan["zones"]["a"]["reserve_info"]["expected_wh"] == pytest.approx(302.4)
    data["snapshots"]["a"]["vent"] = gas(800, 0)
    data["snapshots"]["b"]["window"] = "open"
    _, updated = ad.prepare(**data)
    assert not any(updated["zones"]["a"]["loss"])
    assert updated["zones"]["b"]["blocked"]
    assert "reserve_info" not in updated["zones"]["b"]
    data["config"].pop("physics")
    assert "reserve_info" not in ad.prepare(**data)[1]["zones"]["a"]


def test_preheating_compares_stored_heat_before_uncertain_opening():
    args = inputs()
    z = args["zones"]["a"]
    z["bands"] = [(0, 19, 19, 20)]
    assert not solve(**args)["pulses"]
    choice = dict(start=at(150).isoformat(), earliest=at(90).isoformat(), latest=at(170).isoformat(),
                  probability_3h=.5, duration_min=15, drop_k=1., loss_wh=300.)
    z.update(predicted(gas(), choice=choice))
    ref = Reference(z)
    idle = ref.score((), ref.events, direct=())
    plan = solve(**args, budget_s=2)
    assert not plan["pulses"] and plan["energy_wh"] == 0
    assert min(plan["zones"]["a"]["air"]) < 19
    row = plan["zones"]["a"]
    assert row["ordinary_comfort"]["nominal_error_k2h"] == 0 < row["nominal_error_k2h"]
    assert plan["score"]["min_gap_kh"] == row["min_gap_kh"] > 0
    assert plan["zones"]["a"]["recovery_risk_k"] == idle["recovery_risk_k"]
    assert max(plan["zones"]["a"]["dry"]) <= 20


def test_recovery_weights_once_and_replan_discards_cancelled_extraction():
    scenario = dict(start=at(60).isoformat(), duration_min=15, drop_k=1., loss_wh=300.)
    risks = []
    for probability in (.25, .5, 1.):
        z = inputs()["zones"]["a"]
        z.update(predicted(dict(status="unknown"), choice=scenario | dict(probability_3h=probability)))
        ref = Reference(z)
        risks.append(ref.score((), ref.events)["recovery_risk_k"])
        assert z["reserve_info"]["remaining_wh"] == pytest.approx(probability*300)
    assert risks[2] == pytest.approx(2*risks[1])
    assert risks[2] == pytest.approx(4*risks[0])
    assert predicted(dict(status="unknown"), choice=scenario | dict(probability_3h=0.)) is None


def test_retime_existing_pulse_only_with_stored_heat_benefit():
    from custom_components.thermotwin.room_mpc import _Search

    args = inputs()
    z = args["zones"]["a"]
    z.update(predicted(gas(1300, 2)))
    search = _Search(**args, mode="adaptive", budget_s=5)
    search.best = old = search._evaluate(((120, 150, "a"),), minute=True)
    search._advance_reserve()
    shift = search.shifts["a"]
    assert shift["after_k"] < shift["before_k"]
    assert shift["start"] < 100 and shift["duration"] == 30
    assert search.best.trace.energy_wh == pytest.approx(old.trace.energy_wh)
    assert search.best.trace.switches == old.trace.switches
    assert search.best.results["a"]["nominal_error_k2h"] <= old.results["a"]["nominal_error_k2h"]
    for status in ("below", "unknown"):
        z["reserve_info"].update(co2_status=status)
        assert not _Search(**args, mode="adaptive", budget_s=5).advance
    for field in ("reserve_info", "reserve_checks", "exempt", "loss", "ordinary_loss"):
        z.pop(field)
    z.update(loss=[0.] * 2881)
    assert predicted(gas(1300, 0)) is None
    search = _Search(**args, mode="adaptive", budget_s=5)
    search.best = old = search._evaluate(((120, 150, "a"),), minute=True)
    search._advance_reserve()
    assert search.best is old and not search.shifts


def test_retiming_never_buys_a_reserve_or_moves_fixed_suffix():
    from custom_components.thermotwin.room_mpc import _Search

    args = inputs()
    z = args["zones"]["a"]
    z.update(predicted(gas(1300, 2)))
    search = _Search(**args, mode="adaptive", budget_s=5)
    for seq in ((), ((0, 30, "a"),), ((120, 150, "a"),)):
        search.horizon = 60
        search.fixed = search._suffix(seq)
        search.best = old = search._evaluate(seq, minute=True)
        assert old
        search._advance_reserve()
        assert search.best is old and not search.shifts


def test_replay_learns_air_response_without_site_physics():
    from test_room_habits import CONFIG, NOW, synthetic, view
    from custom_components.thermotwin import room_habits

    spans = synthetic()
    model = room_habits.fit(CONFIG, spans, NOW, "UTC")
    entry = model["a"]
    assert entry["response"]["duration"] == 10 and entry["response"]["exchange"] > 0
    now = NOW + 400 * air.MIN
    choice = view(model, spans, now)
    state = dict(window="closed", indoor=20., outside=0., vent=dict(status="unknown"))
    args = ("a", CONFIG["zones"]["a"], None, state, dict(airing=choice), now)
    result = air.reserve(*args, entry, timezone.utc, [(0, 19, 20, 23)], 60)
    info = result["reserve_info"]
    assert info["observed_only"] and info["response_source"] == "history"
    assert info["remaining_wh"] is None and info["capacity_wh_k"] is None
    assert info["expected_wh"] > 0 and max(result["loss"]) > 0
    assert air.reserve(*args, entry | dict(cutoff=now + air.MIN), timezone.utc, [(0,19,20,23)], 60) is None


def test_suppressed_loss_cannot_reappear_through_background_history():
    from test_room_adaptive import evidence

    data = evidence()
    data["config"]["physics"] = PHYSICS
    data["config"]["shadow_joint"]["stability"].update(
        anticipate_ventilation=True, manual_ventilation=True, ventilation_recovery_minutes=60)
    data["config"]["zones"]["a"].update(ZONE)
    data["habits"] = (None, {"a": dict(cutoff=START, events=[object()], table={None:(1, 100)})}, "UTC")
    points = [[at(i).isoformat(), 19.] for i in (0, 90, 105, 180)]
    scenario = dict(forecast=points, probability_3h=.9, start=points[1][0], duration_min=15)
    data["current"]["a"]["timeline"] = dict(airing=scenario, forecast=points)
    for away in (True, False):
        data["snapshots"]["a"].update(
            outside=0 if away else 22, vent=gas(), presence=dict(
                status="available", occupancy="vacation" if away else "home"))
        scenario.update(drop_k=1 if away else 0, loss_wh=300 if away else 0)
        zone = ad.prepare(**data)[1]["zones"]["a"]
        assert not any(zone["loss"]) and not any(zone["ordinary_loss"])
