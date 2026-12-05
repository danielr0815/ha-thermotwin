"""Acceptance regressions for local fallback and per-room ventilation."""

from dataclasses import replace
from datetime import datetime, timezone
import json

import pytest

from custom_components.thermotwin.fallback import RoomFallback, ThermalSample, fallback_capabilities
from custom_components.thermotwin.fallback_windows import WindowState
from custom_components.thermotwin.targets import Target


def _target(nominal=20.0):
    return Target(nominal, 0.5, 0.3, None, datetime(2026, 1, 5, tzinfo=timezone.utc), None, "week", "demo")


def _sample(air, floor=None):
    return ThermalSample(air, air if floor is None else floor)


def _reload(room, now):
    return RoomFallback.restore(json.loads(json.dumps(room.snapshot())), now=now)


@pytest.mark.parametrize(("duration", "before"), ((1199, "short"), (1200, "short"), (1201, "long")))
def test_at28_original_edges_threshold_and_reload_during_close_debounce(duration, before):
    room = RoomFallback()
    room.window.set_contact("first", True, 100)
    assert room.window.mode(109) == "opening"
    room.window.advance(110)
    assert room.window.mode(110) == "short"
    assert room.window.opened_at == 100
    when = 100 + duration
    room.window.set_contact("first", False, when)
    room = _reload(room, when + 15)
    room.window.advance(when + 29)
    assert room.window.mode(when + 29) == before
    # Delayed processing retains the original closing edge and confirmation time.
    room.window.advance(when + 50)
    assert room.window.mode(when + 50) == "recovery"
    assert room.window.closed_at == when
    assert room.window.recovery_until == when + 30 + 7200


def test_at28_overlapping_contacts_and_config_changes_keep_one_frozen_timer():
    room = RoomFallback()
    window = room.window
    window.set_contact("left", True, 100, grace_s=1200)
    window.set_contact("right", True, 108, grace_s=10)
    window.set_contact("third", True, 800, grace_s=10)
    window.set_contact("left", False, 1200, grace_s=10)
    window.set_contact("third", False, 1250, grace_s=10)
    window = _reload(room, 1300).window
    assert window.mode(1300) == "short"
    assert window.opened_at == 100
    assert window.grace_s == 1200
    assert window.episode_id == 1
    window.advance(1301)
    assert window.mode(1301) == "long"
    window.set_contact("right", False, 1400)
    window.advance(1430)
    assert window.closed_at == 1400
    assert window.mode(1430) == "recovery"
    window.set_contact("left", True, 1500, grace_s=500)
    window.advance(1510)
    assert window.episode_id == 2
    assert window.grace_s == 500


def test_at28_pending_last_close_blocks_escalation_and_reopen_retains_episode():
    window = WindowState()
    window.set_contact("left", True, 100)
    window.advance(110)
    window.set_contact("left", False, 1300)
    window.advance(1310)
    assert window.mode(1310) == "short"
    window.set_contact("left", True, 1315)
    assert window.mode(1315) == "long"
    assert window.opened_at == 100
    assert window.episode_id == 1


def test_at28_overlapping_raw_open_does_not_close_episode_during_open_debounce():
    window = WindowState()
    window.set_contact("left", True, 100, grace_s=20)
    window.advance(110)
    window.set_contact("left", False, 120)
    window.set_contact("right", True, 147)
    window.advance(151)
    assert window.opened_at == 100
    assert window.mode(151) == "short"
    window.advance(157)
    assert window.mode(157) == "long"
    assert window.episode_id == 1


def test_at29_unobserved_opening_is_unknown_after_restart_and_recovers_on_closed():
    room = RoomFallback()
    room.window.set_contact("missing", None, 100)
    room.window.set_contact("missing", True, 1000)
    room = _reload(room, 4000)
    room.window.advance(4000)
    assert room.window.mode(4000) == "unknown"
    assert room.window.opened_at == -1
    assert room.window.episode_id == 0
    decision = room.evaluate(4000, _target(), _sample(17), shadow=_sample(20))
    assert decision.reason_code == "ventilation_reference_unavailable"
    room.window.set_contact("missing", False, 4100)
    room.window.advance(4130)
    assert room.window.mode(4130) == "closed"
    room.window.set_contact("missing", True, 4200)
    room.window.advance(4210)
    assert room.window.mode(4210) == "short"
    assert room.window.opened_at == 4200


def test_at29_loss_of_last_known_contact_does_not_backdate_long_ventilation():
    window = WindowState()
    window.set_contact("left", True, 100, grace_s=20)
    window.advance(110)
    window.set_contact("left", None, 115)
    window = WindowState.restore(window.snapshot(), now=120)
    window.set_contact("left", True, 150)
    assert window.mode(150) == "unknown"
    assert window.opened_at == 100
    assert window.episode_id == 1
    window.set_contact("left", False, 200)
    window.advance(230)
    assert window.mode(230) == "recovery"


def test_at28_counterfactual_preserves_independent_program_demand_in_coupled_rooms():
    main, neighbor, without_window = RoomFallback(), RoomFallback(), RoomFallback()
    main.window.set_contact("left", True, 0)
    main.window.advance(10)
    main_target, neighbor_target = _target(), _target(19.0)
    regular = _sample(19.1, 19.2)
    cooled = _sample(17.2, 19.2)
    want = without_window.evaluate(10, neighbor_target, regular)
    actual = neighbor.evaluate(10, neighbor_target, cooled, shadow=regular, reference_required=True,
                               freeze_reference=False)
    assert actual.demand == want.demand is False
    assert actual.regime == "closed"
    assert actual.comfort_gap > want.comfort_gap
    raised = _target(20.0)
    want = without_window.evaluate(11, raised, regular)
    actual = neighbor.evaluate(11, raised, cooled, shadow=regular, reference_required=True, freeze_reference=False)
    assert actual.demand == want.demand is True
    assert main.evaluate(11, main_target, cooled, shadow=regular).target.nominal == 20.0
    main.window.advance(1201)
    assert main.evaluate(1201, main_target, cooled, shadow=regular).target.nominal == 18.0
    assert neighbor.evaluate(1201, raised, cooled, shadow=regular, reference_required=True).target.nominal == 20.0


def test_at28_local_fallback_freezes_coupled_demand_through_reference_temperature_change():
    room = RoomFallback()
    before = room.evaluate(0, _target(), _sample(20.1))
    assert not before.demand
    held = room.evaluate(10, _target(), _sample(17), shadow=_sample(18), reference_required=True)
    assert held.reference_source == "held"
    assert not held.demand
    raised = room.evaluate(11, _target(21), _sample(17), shadow=_sample(18), reference_required=True)
    assert raised.demand


def test_at11_optimizer_loss_during_short_ventilation_restores_the_original_demand():
    room = RoomFallback()
    before = room.evaluate(0, _target(), _sample(20.1))
    assert not before.demand
    room.window.set_contact("default", True, 1)
    room.window.advance(11)
    online = room.evaluate(11, _target(), _sample(17), shadow=_sample(19), freeze_reference=False)
    assert online.demand
    room = _reload(room, 11)
    offline = room.evaluate(12, _target(), _sample(17), shadow=_sample(19))
    assert offline.reference_source == "held"
    assert not offline.demand


def test_at11_missing_shadow_holds_request_and_uses_start_sample_for_program_change():
    room = RoomFallback()
    before = room.evaluate(0, _target(), _sample(20, 20.2))
    assert not before.demand
    room.window.set_contact("default", True, 1)
    room.window.advance(11)
    room = _reload(room, 11)
    cooled = _sample(17.2, 20.2)
    held = room.evaluate(11, _target(), cooled)
    assert held.reference_source == "held"
    assert not held.demand
    assert held.comfort_gap == pytest.approx(2.3)
    raised = room.evaluate(12, _target(21.0), cooled)
    assert raised.reference_source == "held"
    assert raised.demand
    assert room.evaluate(13, _target(), _sample(20.31)).reason_code == "upper_limit"


def test_at11_nominal_hysteresis_trend_coasting_and_missing_room_temperature():
    room = RoomFallback()
    value = room.evaluate(0, _target(), _sample(19.9))
    assert value.demand  # Already above the minimum, below the nominal threshold.
    assert room.evaluate(1, _target(), _sample(19.98)).demand
    room = _reload(room, 1)
    assert room.evaluate(2, _target(), _sample(19.98)).demand
    room = RoomFallback()
    assert room.evaluate(0, _target(), _sample(19.8)).demand
    rising = room.evaluate(60, _target(), _sample(20.20))
    assert rising.reason_code == "residual_heat_limit"
    assert rising.estimated_peak_c > rising.target.maximum
    assert not rising.permitted
    assert room.evaluate(360, _target(), _sample(19.8), coasting=True).reason_code == "scheduled_coasting"
    assert not room.evaluate(360, _target(), _sample(19.8), coasting=True).demand
    for bad in (None, float("nan"), float("inf")):
        result = room.evaluate(361, _target(), ThermalSample(bad, 19.8))
        assert not result.demand and not result.permitted
        assert result.reason_code == "room_temperature_unavailable"


def test_at11_fallback_requires_valid_residual_heat_and_reports_bounded_pulse():
    room = RoomFallback()
    result = room.evaluate(1, _target(), ThermalSample(18.5, None), max_pulse_s=600)
    assert result.reason_code == "residual_heat_unavailable"
    assert result.max_pulse_s == 0
    result = room.evaluate(2, _target(), ThermalSample(18.5, 19.0, 0, 1))
    assert result.reason_code == "room_temperature_unavailable"
    result = room.evaluate(3, _target(), ThermalSample(18.5, 19.0, 1, 2), max_pulse_s=600)
    assert result.demand
    assert result.max_pulse_s == 600


def test_at29_party_ends_recovery_uses_current_band_and_real_stored_heat():
    room = RoomFallback()
    room.window.set_contact("default", True, 0, grace_s=10)
    room.window.advance(11)
    party = replace(_target(22.0), upper_offset=0.4)
    long = room.evaluate(11, party, _sample(19, 20))
    assert (long.target.nominal, long.target.lower_offset, long.target.upper_offset) == (20.0, 0.5, 0.4)
    assert long.demand
    clamped = room.evaluate(12, _target(18), _sample(17), minimum_c=17, maximum_c=20)
    assert clamped.target.minimum == 17
    room.window.set_contact("default", False, 20, recovery_s=60)
    room.window.advance(50, recovery_s=60)
    room = _reload(room, 50)
    recovered = room.evaluate(50, _target(), _sample(19.1, 23.0))
    assert recovered.regime == "recovery"
    assert recovered.target.nominal == 20.0
    assert recovered.estimated_peak_c > 20.3
    assert not recovered.permitted
    room.window.advance(110, recovery_s=60)
    gap = room.evaluate(110, _target(), _sample(18.9))
    assert gap.regime == "closed"
    assert gap.comfort_gap == pytest.approx(0.6)
    assert gap.demand


def test_at34_deficits_are_independent_and_report_actual_substitutes():
    missing = fallback_capabilities(
        weather=False, presence=False, air_quality=False, pump_power=False, energy_anchor=False,
        room_volumes=False, pipe_length=False,
    )
    assert missing["weather_forecast"]["method"] == "persistence_high_uncertainty"
    assert missing["pump_electrical_energy"]["method"] == "pump_runtime"
    assert not missing["presence_adaptation"]["available"]
    assert not missing["air_quality"]["available"]
    assert not missing["absolute_energy_kwh"]["available"]
    assert not missing["quantitative_air_exchange"]["available"]
    assert missing["empirical_learning"] == {"available": True, "reason_code": "pipe_length_missing"}
    assert not missing["optimizer_model"]["available"]
    assert RoomFallback().evaluate(0, _target(), _sample(19.0)).demand


def test_legacy_window_migration_preserves_confirmed_episode_and_recovery_end():
    state = {"is_open": False, "changed_at": 200, "opened_at": 100, "confirmed": True, "long": False,
             "recovery_until": 0}
    room = RoomFallback.from_legacy_window(state, now=220)
    assert room.window.opened_at == 100
    assert room.window.mode(220) == "short"
    room.window.advance(230)
    assert room.window.recovery_until == 7430
    assert room.window.mode(230) == "recovery"


def test_vnt06_elapsed_and_deficit_partition_counts_every_observed_second_once():
    room = RoomFallback()
    target = _target()
    assert room.regime_report(100)["from"] is None
    room.evaluate(100, target, _sample(19))
    room.window.set_contact("west", True, 105, grace_s=15)
    room.evaluate(105, target, _sample(19))
    room.window.advance(115)
    room.evaluate(115, target, _sample(18))
    room.window.advance(121)
    room.evaluate(121, target, _sample(18))
    room = _reload(room, 121)
    room.evaluate(121, target, _sample(18))  # Internal clone and real restart at the same clock.
    room.window.set_contact("west", False, 123, recovery_s=10)
    room.evaluate(123, target, _sample(17))
    room.window.advance(153, recovery_s=10)
    room.evaluate(153, target, _sample(19))
    room.evaluate(155, target, _sample(20))
    room.window.set_contact("west", None, 160)
    room.evaluate(160, target, ThermalSample(None, 20))
    room.window.set_contact("west", False, 170)
    room.evaluate(170, target, _sample(19))
    room.window.set_contact("west", False, 171)
    room.window.advance(200)
    room.evaluate(200, target, _sample(19))

    report = room.regime_report(200)
    assert (report["from"], report["through"]) == (100, 200)
    assert [(point["at"], point["regime"]) for point in report["transitions"]] == [
        (100, "closed"), (105, "opening"), (115, "short"), (121, "long"),
        (153, "recovery"), (160, "unknown"), (200, "closed"),
    ]
    assert [(point["at"], point["contact_id"], point["is_open"]) for point in report["contact_edges"]] == [
        (105, "west", True), (123, "west", False), (160, "west", None), (170, "west", False),
    ]
    expected = {"closed": (5, 5), "opening": (10, 10), "short": (6, 6), "long": (32, 30),
                "recovery": (7, 2), "unknown": (40, 30)}
    assert report["regimes"] == {
        regime: {"seconds": elapsed, "below_minimum_seconds": deficit}
        for regime, (elapsed, deficit) in expected.items()
    }
    assert room.regime_report(999) == report  # A report cannot extend the measured horizon.
    assert _reload(room, 200).regime_report(200) == report


def test_vnt06_bounded_transition_and_edge_histories_retain_all_cumulative_time():
    room = RoomFallback()
    for now in range(100):
        room.window.set_contact("default", now % 2 == 0, now)
        room.evaluate(now, _target(), _sample(19))
    report = _reload(room, 99).regime_report(99)
    assert len(report["transitions"]) == len(report["contact_edges"]) == 48
    assert report["transitions"][0]["at"] == report["contact_edges"][0]["at"] == 52
    assert sum(value["seconds"] for value in report["regimes"].values()) == 99
    assert sum(value["below_minimum_seconds"] for value in report["regimes"].values()) == 99
