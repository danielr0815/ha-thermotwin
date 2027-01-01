"""Public synthetic scenarios for the read-only planning adapter."""

from copy import deepcopy
from datetime import timedelta, timezone

import pytest

from custom_components.thermotwin import room_adaptive as ad
from custom_components.thermotwin.room_mpc_physics import replay
from custom_components.thermotwin.room_mpc_score import Reference
from test_room_stability import START, case


def evidence():
    data = case({})
    for state in data["snapshots"].values():
        state["indoor"] = 19.
    return data | {"current": {"a": {}, "b": {}}}


def target():
    return dict(zone="a", start=(START + timedelta(days=1, hours=6, minutes=35)).isoformat(),
                end=(START + timedelta(days=2)).isoformat(), minimum_c=20, nominal_c=21, maximum_c=23,
                grace_minutes=17)


def test_preview_exact_minute_deadline_and_restored_limit():
    args = evidence()
    saved = deepcopy(args)
    preview = ad.validate_preview(target(), args["config"], START)
    now, inputs = ad.prepare(**args, preview=preview)
    assert args == saved and now == START
    zone = inputs["zones"]["a"]
    assert zone["bands"] == [(0, 19, 20, 22), (1835, 20, None, 23), (1852, 20, 21, 23), (2880, 19, 20, 22)]
    assert inputs["zones"]["b"]["bands"] == [(0, 19, 20, 22)]
    optional = ad.validate_preview(target() | {"maximum_c": None}, args["config"], START)
    _, opened = ad.prepare(**args, preview=optional)
    ref = Reference(opened["zones"]["a"])
    assert ref.bands[1][-1] == float("inf") and ref.bands[-1][-1] == 22
    schedule = args["config"]["zones"]["a"]["shadow"]["schedule"]
    schedule["timezone"] = "Asia/Kolkata"
    schedule["periods"].append(dict(hour=6, minimum_c=18, nominal_c=19, maximum_c=20, grace_hours=0))
    assert ad._bands(schedule, START, None, 0)[1] == (30, 18, 19, 20)
    for patch in (dict(start="2026-01-02T06:35"), dict(end=START.isoformat()), dict(minimum_c=22),
                  dict(zone="unknown"), dict(nominal_c=float("nan")), dict(grace_minutes=True),
                  dict(profile={}), dict(grace_minutes=1045)):
        with pytest.raises(ValueError):
            ad.validate_preview(target() | patch, args["config"], START)


def test_following_maximum_vetoes_terminal_pulse():
    args = evidence()
    schedule = args["config"]["zones"]["a"]["shadow"]["schedule"]
    schedule["periods"].append(dict(hour=1, minimum_c=17, nominal_c=18, maximum_c=19.1, grace_hours=0))
    _, inputs = ad.prepare(**args, preview=ad.validate_preview(target(), args["config"], START))
    ref = Reference(inputs["zones"]["a"])
    trace = replay(((2760, 2880, "a"),), **inputs)
    result = ref.score(trace.heat["a"], set(range(2881)) | ref.events)
    assert result["tail_peak_at"] > 2880
    assert result["max_excess_k"] == 0 and result["added_excess_k"] > .1


def test_manual_shared_branch_and_measured_recovery_boundary():
    args = evidence()
    a, b = args["config"]["zones"].values()
    a.update(paths={"a": dict(own=True, meters=50)}, area_m2=10)
    b.update(paths={"share": dict(own=False, meters=5)}, area_m2=20)
    args["snapshots"]["b"].update(last_window_closed_at=START-timedelta(minutes=11), vent_dip_k=.8)
    _, inputs = ad.prepare(**args, manual=("b",))
    assert inputs["groups"]["a"]["gains"]["b"] == pytest.approx(.025)
    assert replay(((0, 30, "a"),), **inputs) is None
    inputs["groups"]["a"]["gains"] = {"a": 0., "b": 0.}
    assert replay(((0, 30, "a"),), **inputs) is None
    assert inputs["zones"]["b"]["bands"][1] == (49, 19, 20, 22)
    assert inputs["groups"]["a"]["flow_lph"] == 100
    assert inputs["groups"]["a"]["estimated_spread"]


def test_airing_optional_data_and_recovery_past_last_knot():
    entry = dict(cutoff=START, events=[object()], table={})
    for drop in (None, -2):
        loss, _ = ad._loss({}, START, entry, timezone.utc, dict(duration_min=None, drop_k=drop))
        assert not any(loss)
    left, right = [(START + timedelta(minutes=m)).isoformat() for m in (165, 180)]
    view = dict(forecast=[[left, 20], [right, 20]],
                airing=dict(start=left, duration_min=15, probability_3h=.8, recovery_min=180,
                            forecast=[[left, 20], [right, 18]]))
    loss, events = ad._loss(view, START, None, timezone.utc, {})
    assert events == [165, 180]
    assert (loss[180], loss[360], loss[-1]) == pytest.approx((1.6, .16, 0), abs=1e-10)
    later, _ = ad._loss({}, START, entry, timezone.utc, dict(duration_min=15, drop_k=.2))
    assert not any(later[:181]) and later[300] > 0 and later[-1] > 0


def test_staggered_due_times_and_input_changes():
    _, args = ad.prepare(**evidence())
    weather = dict.fromkeys(args["zones"], 0.)
    stamps = {str(span): START.isoformat() for _, span in ad.CADENCE}
    old = dict(minute_verified=True, status="ok", searched_at=stamps, weather_anchor=weather,
               zones={k: dict(blocked=False, points=[[None, 19, 19, 19]] * 61) for k in args["zones"]})
    for minute, span in ((1, 60), (5, 180), (15, 360), (30, 720), (60, 1440), (180, 2880)):
        now = START + minute * ad.MIN
        old["origin"] = (now - ad.MIN).isoformat()
        assert ad._due(old, now, args, weather) == (span, "periodic")
        stamps.update({str(h): now.isoformat() for _, h in ad.CADENCE if h <= span})
    old["origin"] = now.isoformat()
    assert ad._due(old, now, args, weather | {"a": .3}) == (2880, "weather")
    assert ad._due(old, now + 11 * ad.MIN, args, weather) == (2880, "expired")
    args["zones"]["a"]["blocked"] = True
    assert ad._due(old, now, args, weather) == (2880, "lock")
    args["zones"]["a"].update(blocked=False, base=[20.]*2881)
    assert ad._due(old, now, args, weather) == (180, "temperature")
    # Local drift must not defer an already due longer search.
    assert ad._due(old | {"origin": (now + 14*ad.MIN).isoformat()}, now + 15*ad.MIN,
                   args, weather) == (360, "periodic")
    args["zones"]["a"]["base"][0] = 19
    pending = old | {"unfinished": 2880}
    assert ad._due(pending, now + 5 * ad.MIN, args, weather) == (180, "periodic")
    pending["origin"] = (now + 14*ad.MIN).isoformat()
    assert ad._due(pending, now + 15 * ad.MIN, args, weather) == (2880, "resume")


def test_minute_search_keeps_far_heat_and_checks_full_tail():
    _, args = ad.prepare(**evidence())
    old = [(0, 29, "a"), (725, 815, "b")]
    result = ad.room_mpc.solve(**args, previous=old, horizon=60)
    assert result["optimized_minutes"] == 60 and result["minute_verified"]
    assert [(p["start"], p["end"]) for p in result["pulses"] if p["end"] > 60] == [(725, 815)]
    assert all(p["end"] - p["start"] >= 30 for p in result["pulses"])
    assert all(len(z["dry"]) == 2881 for z in result["zones"].values())
    long_run = deepcopy(args)
    long_run["limits"]["stability"]["minimum_run_minutes"] = 120
    for prior in ([(0, 119, "a")], [(0, 119, "a"), (134, 254, "a")]):
        expanded = ad.room_mpc.solve(**long_run, previous=prior, horizon=60, budget_s=0)
        assert expanded["optimized_minutes"] == 2880
    args["zones"]["b"]["blocked"] = True
    result = ad.room_mpc.solve(**args, previous=old, horizon=60)
    assert result["optimized_minutes"] == 2880 and result["minute_verified"]
    assert not any(p["group"] == "b" for p in result["pulses"])
    for z in args["zones"].values():
        z["base"] = [20.5]*2881
    result = ad.room_mpc.solve(**args, horizon=60)
    assert result["optimized_minutes"] == 0 and not result["pulses"]
    with pytest.raises(ValueError):
        ad.room_mpc.solve(**args, horizon=10)


def _night_model():
    from test_room_joint_plan import band
    return dict(schedule=dict(timezone="UTC", periods=[band(6), band(22, 18, 19)]),
                night_setback=dict(start_hour=22, end_hour=6, maximum_c=19., ceiling_c=19.5, residual_k=.15))


def _night_zone(model, origin, base, anchors=None):
    schedule = model["schedule"]
    z = dict(base=[base]*2881, loss=[0.]*2881, bands=ad._bands(schedule, origin, None, 0),
             tail=ad._tail(schedule, origin), night_model=model, blocked=False)
    z["night_windows"] = ad._night_windows(model, origin, z, anchors or {})
    return z


def test_night_setback_profile_and_spring_clock():
    from custom_components.thermotwin.room_forecast import validate_profile
    from test_shadow_schedule import _scheduled_profile, ZONE

    model = _night_model()
    raw = _scheduled_profile()
    raw["zones"][ZONE]["shadow"].update(model)
    assert validate_profile(raw)["zones"][ZONE]["shadow"]["night_setback"] == model["night_setback"]
    uncapped = deepcopy(model)
    uncapped["schedule"]["periods"][-1]["maximum_c"] = None
    raw["zones"][ZONE]["shadow"].update(uncapped)
    validate_profile(raw)
    night = _night_zone(uncapped, START, 20)
    assert not night["night_windows"]
    assert Reference(night).score([], {0, 2880})["max_excess_k"] == 0
    raw["zones"][ZONE]["shadow"].update(model)
    for patch in (dict(start_hour=True), dict(end_hour=22), dict(ceiling_c=19.1),
                  dict(residual_k=-1), dict(extra=True), dict(maximum_c=float("nan"))):
        raw["zones"][ZONE]["shadow"]["night_setback"] = model["night_setback"] | patch
        with pytest.raises(ValueError):
            validate_profile(raw)
    model["schedule"]["timezone"] = "Europe/Berlin"
    for month, day, hours in ((3, 28, 7), (10, 24, 9)):
        z = _night_zone(model, START.replace(month=month, day=day), 19.)
        a, b, *_ = z["night_windows"][0]
        assert b-a == hours*60


def test_night_setback_only_decaying_heat_with_joint_budget():
    model = _night_model()
    z = _night_zone(model, START, 19.)
    ref = Reference(z)
    grid = ref.events | set(range(2881))
    first = ((480, 510, .45, .45),)
    late = ((1260, 1290, .45, .45),)
    assert ref.score(first, grid)["added_excess_k"] == 0
    assert Reference(z | {"night_windows": []}).score(first, grid)["added_excess_k"] > 0
    assert ref.score(late, grid)["added_excess_k"] > 0
    assert ref.score(first + ((600, 630, .45, .45),), grid)["added_excess_k"] > 0
    assert ref.score(first + ((1350, 1365, .01, .01),), grid)["added_excess_k"] > 0
    assert ref.score(((2800, 2860, 1., 1.),), grid)["added_excess_k"] > 0
    # A previous excess must never overwrite the subsequent day maximum.
    z["base"] = [19.25]*2881
    result = Reference(z).score(((1810, 1840, .3, .3),), grid, export=True)
    assert result["added_excess_k"] > 0  # Second night has a frozen cap of 19.15.
    day = _night_zone(model, START, 19.)
    day["base"][:350] = [19.4]*350
    assert Reference(day).score(((400, 430, .3, .3),), grid)["added_excess_k"] == 0


def test_night_cap_survives_plan_invalidation_and_restart(tmp_path):
    from custom_components.thermotwin.observe_store import ObserveStore

    model = _night_model()
    z = _night_zone(model, START, 19.)
    caps = {"a": {stamp: cap for _, _, _, cap, stamp in z["night_windows"]}}
    store = ObserveStore(tmp_path / "night.sqlite3")
    store.initialize_room_forecasts()
    assert store.night_caps() == {}
    store.save_night_caps(caps)
    restored = ObserveStore(store.path).night_caps()
    later = START + timedelta(minutes=30)
    assert _night_zone(model, later, 19.15)["night_windows"][0][3] == pytest.approx(19.30)
    assert _night_zone(model, later, 19.15, restored["a"])["night_windows"][0][3] == 19.15
    assert _night_zone(model, later, 21.)["night_windows"][0][3] == 19.5
    model["schedule"]["periods"][-1]["maximum_c"] = 18.5
    assert not _night_zone(model, later, 19.)["night_windows"]


def _morning_inputs(base=19., start=22):
    from test_room_mpc import inputs
    from test_room_joint_plan import band

    args = inputs()
    model = _night_model()
    model["night_setback"]["morning_preheat"] = True
    model["schedule"]["periods"] = [band(6, 21, 22), band(start, 18, 19)]
    zone = _night_zone(model, START, base)
    zone["bands"] = zone["bands"][:2]
    zone["tail"] = [(2880, 22)]
    zone["night_windows"] = []
    args["zones"]["a"] = zone
    args["groups"]["a"]["gains"]["a"] = .8
    return args, model, zone


def test_preheat_latest_minute_accounts_for_hydraulic_limit():
    args, model, zone = _morning_inputs()
    args["groups"]["other"] = deepcopy(args["groups"]["a"])
    args["limits"]["max_groups"] = 1
    zone["preheat"] = ad._preheat(model, START, args, "a")
    start = zone["preheat"][0][1]
    assert start == 89
    # Same heat, same lead regardless of wall time, even without night policy.
    ordinary = deepcopy(args)
    plain = ordinary["zones"]["a"]
    plain["bands"][0] = (*plain["bands"][0][:3], float("inf"))
    for hour in (0, 6, 12, 19):
        plain["preheat"] = ad._preheat({}, START.replace(hour=hour), ordinary, "a")
        assert plain["preheat"][0][1] == start
        assert plain["preheat"][0][4] is None
    evening = ad.room_mpc.solve(**ordinary, budget_s=2)
    assert evening["pulses"][0]["start"] == start
    assert 20 <= evening["zones"]["a"]["air"][360] < 20.01
    ref = Reference(zone)
    for t in (start, start+1):
        trace = replay(((t, 360, "a"),), **args)
        row = ref.score(trace.heat["a"], ref.events | set(range(2881)), direct=trace.direct["a"], export=True)
        assert row["added_excess_k"] == 0
        assert (row["air"][360] >= 20) == (t == start)
    plan = ad.room_mpc.solve(**args, budget_s=2)
    assert plan["pulses"][0]["start"] == start
    assert 20 <= plan["zones"]["a"]["air"][360] < 20.01


def test_preheat_never_excuses_earlier_heat_or_a_different_night():
    args, model, zone = _morning_inputs(18.9)
    zone["preheat"] = ad._preheat(model, START, args, "a")
    ref = Reference(zone)
    grid = ref.events | set(range(2881))
    first = ((10, 60, .8, .8),)
    assert ref.score(first, grid)["added_excess_k"] > .2
    assert ref.score(first + ((345, 360, .8, .8),), grid)["added_excess_k"] > .2
    args, model, zone = _morning_inputs(start=23)
    zone["preheat"] = ad._preheat(model, START, args, "a")
    assert zone["preheat"][0][4] is None
    assert Reference(zone).score(first, grid)["added_excess_k"] > .2
    args, model, zone = _morning_inputs(20.1)
    assert not ad._preheat(model, START, args, "a")


def test_morning_preheat_preserves_prior_residual_and_own_closing_stroke():
    args, model, zone = _morning_inputs()
    zone.update(_night_zone(model, START + timedelta(hours=6), 19.))
    zone["bands"] = [band for band in zone["bands"] if band[0] <= 1440]
    zone["tail"] = [(2880, 22)]
    zone["preheat"] = ad._preheat(model, START + timedelta(hours=6), args, "a")
    ref = Reference(zone)
    grid = ref.events | set(range(2881))
    start = zone["preheat"][0][1]
    assert ref.score(((120, 140, .8, .8), (start, 1440, .8, .8)), grid)["added_excess_k"] == 0

    args, model, zone = _morning_inputs()
    args["zones"]["b"] = dict(zone)
    args["groups"]["b"] = dict(args["groups"]["a"], zone="b", gains={"b": .5})
    zone["preheat"] = ad._preheat(model, START, args, "a")
    trace = replay(((89, 330, "a"), (330, 360, "b")), **args)
    assert trace.direct["a"][-1] == (330, 336, .8, 0., 89)
    ref = Reference(zone)
    assert ref.score(trace.heat["a"], ref.events | set(range(2881)),
                     direct=trace.direct["a"])["added_excess_k"] == 0


def test_morning_flow_limit_prefers_two_smaller_groups():
    args, model, zone = _morning_inputs()
    args["limits"]["max_flow_lph"] = 100
    for k in ("b", "c"):
        args["groups"][k] = dict(args["groups"]["a"], flow_lph=50., gains={"a": .7})
    zone["preheat"] = ad._preheat(model, START, args, "a")
    start = zone["preheat"][0][1]
    result = ad.room_mpc.solve(**args, budget_s=2)
    assert {p["group"] for p in result["pulses"] if p["start"]==start} == {"b","c"}
    assert start >= 163
    assert 20 <= result["zones"]["a"]["air"][360] < 20.02


def test_next_setback_advances_and_shortens_preheat():
    args, model, z = _morning_inputs()
    assert ad._preheat(model, START, args, "a")[0][1] == 89
    model["night_setback"].update(ceiling_c=20.1, residual_k=1.1)
    z["bands"].extend([(1320, 17, 18, 19), (1800, 20, 21, 22)])
    z["night_windows"] = [(1320, 1800, 19, 20.1, "next")]
    z["preheat"] = ad._preheat(model, START, args, "a")
    start = z["preheat"][0][1]
    assert 0 < start < 89
    result = ad.room_mpc.solve(**args, budget_s=3)
    pulse = result["pulses"][0]
    assert pulse["start"] == start and pulse["end"] < 360
    assert 20 <= result["zones"]["a"]["air"][360] < 20.01
    assert result["zones"]["a"]["dry"][1320] <= 20.1
    assert result["zones"]["a"]["added_excess_k"] <= 1e-9


def test_second_morning_uses_following_setback_beyond_horizon():
    args, model, z = _morning_inputs()
    model["night_setback"].update(ceiling_c=20.1, residual_k=1.1)
    origin = START.replace(hour=15)
    z.update(_night_zone(model, origin, 19.))
    z["base"][:1350] = [20.3] * 1350
    z["preheat"] = ad._preheat(model, origin, args, "a")
    assert z["preheat"][0][1:3] == (2035, 2340)
    result = ad.room_mpc.solve(**args, budget_s=3)
    assert 20 <= result["zones"]["a"]["air"][2340] < 20.01
    assert result["zones"]["a"]["added_excess_k"] <= 1e-9


def test_evening_preheat_preserves_existing_minimum_during_cooling():
    from test_room_mpc import inputs

    args = inputs()
    args["groups"]["a"]["gains"]["a"] = .8
    room = args["zones"]["a"]
    room.update(base=[19.3 - .6 * min(i / 180, 1) for i in range(2881)],
                bands=[(0, 19, 19.1, 23), (720, 19.5, 20, 23)])
    room["preheat"] = ad._preheat({}, START.replace(hour=6), args, "a")
    plan = ad.room_mpc.solve(**args, budget_s=2)
    assert plan["minute_verified"]
    assert plan["pulses"][0]["start"] < 90
    assert min(plan["zones"]["a"]["air"][:720]) >= 19
    assert 19.5 <= plan["zones"]["a"]["air"][720] < 20.5
