"""Passive room impulse scenarios and their separation from issued forecasts."""

from copy import deepcopy
from math import exp, log

import pytest

from custom_components.thermotwin import room_forecast as rf
from custom_components.thermotwin.room_shadow import response_hours
from test_room_thermal import CONFIG, HOUR, MIN, NOW, ROOM, WIN, ZONE, event, issue, journal

HORIZONS = ("1", "3", "6", "12", "24")
PUMP = CONFIG["pump"]
VALVE = CONFIG["circuits"]["loop"]["valve"]


def _profile():
    raw = deepcopy(CONFIG)
    raw["circuits"]["shared"] = {"valve": VALVE, "length_m": 30}
    raw["zones"][ZONE]["shadow"] = dict(
        baseline={h: {"intercept": int(h) / 10} for h in HORIZONS},
        groups={"loop": {"gain_k_per_h": 2.0, "training_days": 10}},
    )
    return raw


def _activate(store, bindings, raw):
    validated = rf.validate_profile(raw)
    store.put_room_forecast_profile(rf.bind_profile(validated, bindings.values(), store.room_forecast_profile()))


def _state(store, now=NOW):
    return rf.report(store, now)["current"][ZONE]


def _unit_response_integral(start, end, horizon):
    # Numerically integrate the exact effect of each infinitesimal heat input.
    a, b = log(2) / 4, log(2) / 12
    step = (end - start) / 5000
    mean = 0.0
    for n in range(5000):
        origin = start + step * (n + 0.5)
        left, right = max(0, horizon - 1 - origin), max(0, horizon - origin)
        mean += (exp(-b * left) - exp(-b * right)) / b - (exp(-a * left) - exp(-a * right)) / a
    return mean * step * a / (a - b)


@pytest.mark.parametrize("start,end,horizon", [(0, 0.25, 1), (0, 2, 1), (0, 2, 3), (0, 2, 24), (1.25, 1.75, 2)])
def test_response_is_mean_of_causal_serial_stores(start, end, horizon):
    assert response_hours(start, end, horizon) == pytest.approx(
        _unit_response_integral(start, end, horizon), abs=1e-8,
    )


def test_response_edges_delay_linearity_and_tail():
    assert response_hours(1, 3, 1) == 0
    assert response_hours(0, 0, 24) == 0
    assert response_hours(0, 1, 1) == response_hours(0, 2, 1)
    assert response_hours(2, 2.25, 5) == pytest.approx(response_hours(0, 0.25, 3))
    assert response_hours(0, 2, 3) == pytest.approx(response_hours(0, 1, 3) + response_hours(1, 2, 3))
    assert 0 < response_hours(0, 2, 24) < response_hours(0, 2, 12)


def test_shadow_profile_rejects_missing_models_invalid_gains_and_duplicate_valves():
    raw = _profile()
    normalized = rf.validate_profile(raw)
    assert rf.validate_profile(normalized) == normalized
    assert "shadow" not in rf.validate_profile(CONFIG)["zones"][ZONE]

    for field, value in [("gain_k_per_h", -1), ("gain_k_per_h", float("inf")),
                         ("gain_k_per_h", float("nan")), ("gain_k_per_h", False),
                         ("training_days", -1), ("training_days", 1.5), ("training_days", True)]:
        invalid = deepcopy(raw)
        invalid["zones"][ZONE]["shadow"]["groups"]["loop"][field] = value
        with pytest.raises(ValueError):
            rf.validate_profile(invalid)

    for horizon, coefficients in [("24", {}), ("12", {"unknown": 1}), ("48", {"intercept": 1})]:
        invalid = deepcopy(raw)
        invalid["zones"][ZONE]["shadow"]["baseline"][horizon] = coefficients
        with pytest.raises(ValueError):
            rf.validate_profile(invalid)
    invalid = deepcopy(raw)
    del invalid["zones"][ZONE]["shadow"]["baseline"]["24"]
    with pytest.raises(ValueError, match="requires horizons"):
        rf.validate_profile(invalid)

    zone = raw["zones"][ZONE]
    group = zone["shadow"]["groups"]["loop"]
    zone["shadow"]["groups"]["shared"] = group
    with pytest.raises(ValueError, match="one own circuit per valve"):
        rf.validate_profile(raw)
    zone["paths"]["shared"] = {"meters": 30, "own": True}
    with pytest.raises(ValueError, match="one own circuit per valve"):
        rf.validate_profile(raw)
    raw["circuits"]["shared"]["valve"] = "number.other_valve"
    assert set(rf.validate_profile(raw)["zones"][ZONE]["shadow"]["groups"]) == {"loop", "shared"}
    del zone["shadow"]["groups"]["shared"]
    with pytest.raises(ValueError, match="one own circuit per valve"):
        rf.validate_profile(raw)


def test_shared_valve_once_and_shadow_stays_out_of_forecast_journal(journal):
    store, bindings = journal
    raw = _profile()
    without_shadow = deepcopy(raw)
    del without_shadow["zones"][ZONE]["shadow"]
    event(store, bindings[PUMP], NOW - MIN, 0)
    _activate(store, bindings, without_shadow)
    original = issue(store, bindings)
    original_rows = rf._issue(store, store.room_forecast_profile(), bindings.values(), NOW)
    assert "shadow" not in original["current"][ZONE]

    _activate(store, bindings, raw)
    assert rf._issue(store, store.room_forecast_profile(), bindings.values(), NOW) == original_rows
    result = issue(store, bindings)
    assert result["rows"] == original["rows"]
    shadow = result["current"][ZONE]["shadow"]
    assert result["current"][ZONE] == original["current"][ZONE] | {"shadow": shadow}
    assert shadow["anchor"] == rf.utc_text(NOW)
    assert shadow["baseline_c"] == {h: 20 + int(h) / 10 for h in HORIZONS}
    group, = shadow["groups"]
    assert group["circuits"] == ["loop", "shared"] and group["training_days"] == 10
    assert [pulse["minutes"] for pulse in group["pulses"]] == [15, 30, 60, 120]
    for pulse in group["pulses"]:
        delta = {h: 2 * response_hours(0, pulse["minutes"] / 60, int(h)) for h in HORIZONS}
        assert pulse["delta_k"] == pytest.approx(delta)
        assert pulse["predicted_c"] == pytest.approx({h: shadow["baseline_c"][h] + delta[h] for h in HORIZONS})


def test_anchor_uses_completed_hours_before_and_after_hour_rollover(journal):
    store, bindings = journal
    event(store, bindings[PUMP], NOW - MIN, 0)
    event(store, bindings[ROOM], NOW, 22)
    event(store, bindings[CONFIG["outdoor"]], NOW, 0)
    _activate(store, bindings, _profile())
    first = _state(store)["shadow"]
    assert _state(store, NOW + 59 * MIN)["shadow"] == first
    later = _state(store, NOW + HOUR)["shadow"]
    assert later["anchor"] == rf.utc_text(NOW + HOUR)
    assert later["baseline_c"] == {h: first["baseline_c"][h] + 2 for h in HORIZONS}
    assert later["groups"][0]["pulses"][0]["delta_k"] == first["groups"][0]["pulses"][0]["delta_k"]


@pytest.mark.parametrize("entity,value", [(WIN, "on"), (WIN, "unavailable"), (PUMP, 100)])
def test_open_unknown_window_or_active_heat_suppresses_shadow_at_both_snapshots(journal, entity, value):
    store, bindings = journal
    event(store, bindings[PUMP], NOW - 2 * MIN, 0)
    event(store, bindings[ROOM], NOW, 22)
    _activate(store, bindings, _profile())
    assert _state(store)["shadow"] is not None
    event(store, bindings[entity], NOW + MIN, value)
    assert _state(store, NOW + 2 * MIN)["shadow"] is None
    event(store, bindings[entity], NOW + 3 * MIN, "off" if entity == WIN else 0)
    recovered = _state(store, NOW + 4 * MIN)["shadow"]
    assert (recovered is not None) == (entity == WIN and value == "unavailable")
    assert _state(store)["shadow"] is not None


@pytest.mark.parametrize("entity", [PUMP, VALVE])
def test_missing_command_history_suppresses_shadow_even_with_temperature_forecast(journal, entity):
    store, bindings = journal
    _activate(store, bindings, _profile())
    event(store, bindings[PUMP], NOW - MIN, 0)
    assert _state(store)["shadow"] is not None
    event(store, bindings[entity], NOW - 10 * HOUR + MIN, "unavailable")
    event(store, bindings[entity], NOW - 10 * HOUR + 32 * MIN, 100)
    result = issue(store, bindings)
    assert result["rows"]
    assert result["current"][ZONE]["shadow"] is None


@pytest.mark.parametrize("case", ["transit", "parallel_missing", "parallel_gap", "parallel_known"])
def test_unbound_transit_path_does_not_make_an_optimistic_shadow(journal, case):
    store, bindings = journal
    event(store, bindings[PUMP], NOW - MIN, 0)
    raw = _profile()
    valve = "number.other"
    raw["circuits"]["shared"]["valve"] = valve
    if case == "transit":
        raw["zones"][ZONE]["paths"]["shared"] = {"meters": 30, "own": False}
    else:
        raw["zones"][ZONE]["shadow"]["baseline"]["3"]["parallel"] = 1
        if case in {"parallel_known", "parallel_gap"}:
            binding = bindings[valve] = bindings[VALVE] | {"entity_id": valve, "signal_id": "pin-other"}
            store.put_mappings(bindings.values())
            store.put_coverage([{**binding, "start": (NOW - HOUR).isoformat(),
                                 "end": NOW.isoformat(), "complete": True, "source_kind": "ha_live"}])
            event(store, binding, NOW - HOUR, 100)
            if case == "parallel_gap":
                event(store, binding, NOW - 45 * MIN, "unavailable")
                event(store, binding, NOW - 12 * MIN, 100)
    _activate(store, bindings, raw)
    result = issue(store, bindings)
    assert result["rows"]
    shadow = result["current"][ZONE]["shadow"]
    if case == "parallel_known":
        assert shadow["baseline_c"]["3"] > 20.3
    else:
        assert shadow is None
