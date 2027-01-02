"""Only actual contacts and learned local evidence can support closing advice."""
from copy import deepcopy
from datetime import timedelta
import json

import pytest

from custom_components.thermotwin import room_air_advice as tips, room_habits as habits
from test_room_habits import CONFIG, NOW, MIN, synthetic, sample
from test_room_thermal import journal, AIR, ZONE, NOW as CLOCK, rf, event, CONFIG as PROFILE


def test_ceiling_inclusive_pinned_and_no_thermostat_effect(journal):
    store, bindings = journal
    event(store, bindings[AIR], CLOCK - MIN, 1300)
    expected = rf.report(store, CLOCK, include_timeline=True)
    actual = rf.report(store, CLOCK, include_timeline=True, advice_limit=1300)
    advice = actual.pop("air_advice")
    assert expected == actual
    assert advice["zones"][ZONE]["action"] == "open"
    assert advice["home"]["open"] == [ZONE]
    assert rf.report(store, CLOCK, advice_limit=1301)["air_advice"]["home"]["action"] != "open"
    assert tips.limit(None) == 1500
    for bad in [True, 420, 100001, 1500.5, "high"]:
        with pytest.raises(ValueError):
            tips.limit(bad)


def test_open_and_close_are_separate_and_group_needs_individual_support():
    spans = synthetic()
    model = habits.fit(CONFIG, spans, NOW, "UTC")
    config = deepcopy(CONFIG)
    for k, zone in config["zones"].items():
        zone["name"] = k
    def at(m, a, b):
        now = NOW + m * MIN
        current = {k: dict(indoor=20, ppm=value, timeline=dict(
            airing=habits.behaviour(model, config, spans, now, k, "UTC")
        )) for k, value in (("a", a), ("b", b))}
        return tips.recommend(config, spans, now, current, (config, model, "UTC"), 1500)
    due = at(300, 1500, 1500)
    assert due["zones"]["a"]["group"] == ["b"]
    assert at(300, 1500, 500)["zones"]["a"]["group"] == []
    assert at(424, 1600, 900)["zones"]["a"]["action"] == "continue"
    spans["a"] = [s for s in spans["a"] if s.start < NOW + 420 * MIN]
    spans["a"].append(sample(NOW + 420 * MIN, NOW + 450 * MIN, 1))
    both = at(440, 900, 1550)
    assert both["home"]["close"] == ["a"] and both["home"]["open"] == ["b"]
    assert at(440, 1550, 900)["zones"]["a"]["action"] == "continue"
    assert at(440, None, 900)["zones"]["a"]["action"] == "observe"
    rows = tips.sensors(both, config)
    assert rows["air_advice_home"].value == "open"
    assert rows["air_advice_zone_a"].value == "close"
    assert not rows["air_advice_zone_a"].attributes
    assert rows["air_advice_home"].attributes == {"open": ["b"], "close": ["a"]}
    json.dumps([r.attributes for r in rows.values()], allow_nan=False)
    assert not tips.sensors(None, config)


def test_contact_loss_and_unknown_opening_never_invent_an_end():
    now = NOW + timedelta(hours=2)
    current = {"a": dict(ppm=1550), "b": dict(ppm=None)}
    assert tips.recommend(CONFIG, {}, now, current, None, 1500)["home"]["action"] == "check"
    spans = {"a": [sample(NOW, now, 1)]}
    current["a"]["ppm"] = 900
    assert tips.recommend(CONFIG, spans, now, current, None, 1500)["home"]["action"] == "observe"


def test_humidity_is_optional_and_cannot_replace_the_room_sensor():
    profile = deepcopy(PROFILE)
    profile["outdoor_humidity"] = "sensor.test_outdoor_humidity"
    z = profile["zones"][ZONE]
    z["humidity"] = "sensor.test_humidity"
    roles = rf.required_entities(rf.validate_profile(profile))
    assert roles[z["humidity"]] == roles[profile["outdoor_humidity"]] == "humidity"
    z["humidity"] = z["indoor"]
    with pytest.raises(ValueError):
        rf.required_entities(rf.validate_profile(profile))


def test_snapshot_is_not_a_new_measurement_and_partial_group_stays_separate():
    from dataclasses import replace
    cfg = deepcopy(CONFIG)
    cfg["zones"]["c"] = dict(cfg["zones"]["b"], windows=["c"])
    spans = {k: [sample(NOW - 10*MIN, NOW, 0)] for k in cfg["zones"]}
    windows = dict(zones=list(cfg["zones"]), group_probability=1., group_sample_count=4)
    state = {k: dict(ppm=1550 if k != "c" else 600, timeline=dict(airing=windows)) for k in cfg["zones"]}
    result = tips.recommend(cfg, spans, NOW, state, None, 1500)
    assert not any(row["group"] for row in result["zones"].values())
    spans["a"] = [sample(NOW-3*MIN, NOW-2*MIN, 0), sample(NOW-2*MIN, NOW, 1)]
    spans["gas"] = [replace(sample(NOW-MIN, NOW, 750), measurement_at=NOW-3*MIN)]
    state["a"] = dict(ppm=750, timeline=dict(airing=dict(remaining_min=8, end_co2_ppm=800)))
    assert tips.recommend(cfg, spans, NOW, state, None, 1500)["zones"]["a"]["action"] == "continue"
    spans["gas"] = [sample(NOW-MIN, NOW, 750)]
    assert tips.recommend(cfg, spans, NOW, state, None, 1500)["zones"]["a"]["action"] == "close"


def test_crossing_supersedes_inflight_diagnostics_without_resetting_pulses(monkeypatch):
    from types import SimpleNamespace
    from custom_components.thermotwin import observe_live as live
    listeners = []
    scheduled = []
    monkeypatch.setattr(live, "async_track_state_change_event", lambda h, e, cb: listeners.append(cb))
    monkeypatch.setattr(live, "async_track_state_report_event", lambda *args: None)
    prepared = {"minute_verified": True}
    observer = SimpleNamespace(
        hass=SimpleNamespace(states={}), since={}, listeners={}, observe_only=True, pilot_mode=False,
        _sample=lambda *args, **kwargs: None, _diagnostic_profile={"schema_version": 2},
        _mpc_generation=3, _mpc=prepared, air_limit=lambda: 1350,
        _schedule_shadow_diagnostics=lambda: scheduled.append(observer._mpc_generation)
    )
    live.LiveObserver._attach(observer, dict(kind="co2", signal_id="air", entity_id="sensor.test"))
    for before, after in [(1300, 1301), (1301, 1350), (1350, 1400), (1400, 1200)]:
        listeners[0](SimpleNamespace(time_fired=CLOCK, data={
            "new_state": SimpleNamespace(state=str(after)), "old_state": SimpleNamespace(state=str(before))}
        ))
    assert scheduled == [4, 5]
    assert observer._mpc is prepared
