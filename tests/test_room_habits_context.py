"""Air behaviour can be learned and queried without a thermal trajectory."""

from copy import deepcopy
from dataclasses import replace
from datetime import UTC

import pytest

from custom_components.thermotwin import room_habits as habits
from test_room_habits import CONFIG, DAY, MIN, NOW, START_DAY, sample, synthetic


def test_recommendation_is_anchored_to_the_observed_opening_and_never_chases_ppm():
    data = synthetic()
    model = habits.fit(CONFIG, data, NOW, "UTC")
    onset = NOW + 420 * MIN
    data["a"] = [sample(NOW, onset, 0), sample(onset, onset + 90 * MIN, 1)]
    data["gas"] = [
        sample(NOW, onset, 1600, "ppm"),
        sample(onset, onset + 6 * MIN, 400, "ppm"),
        sample(onset + 6 * MIN, onset + 90 * MIN, 2500, "ppm"),
    ]
    for elapsed in (1, 5, 6, 9, 10, 11, 80):
        at = onset + elapsed * MIN
        view = habits.behaviour(model, CONFIG, data, at, "a", "UTC")
        assert view == habits.predict(model, CONFIG, data, at, "a", [], "UTC")
        assert view["status"] == "open" and not view["forecast"]
        assert view["opened_at"] == habits.utc_text(onset)
        assert view["elapsed_min"] == elapsed
        assert view["typical_duration_min"] == 10
        assert view["remaining_min"] == max(0, 10 - elapsed)
        assert view["end_co2_ppm"] == 900 and view["end_co2_samples"] == 17
        if elapsed < 10:
            assert view["duration_min"] == 10 - elapsed and view["total_duration_min"] == 10
        else:
            assert "duration_min" not in view
    data["a"] = [sample(onset, onset + 90 * MIN, 1)]
    gap = habits.behaviour(model, CONFIG, data, onset + 3 * MIN, "a", "UTC")
    assert gap["status"] == "open" and "remaining_min" not in gap


def test_humidity_context_selects_local_durations_and_genuine_combinations():
    config = deepcopy(CONFIG)
    config["zones"]["a"]["humidity"] = "rh"
    config["outdoor_humidity"] = "outside_rh"
    data = synthetic()
    data.update(a=[], b=[], rh=[], outside_rh=[])
    for day in range(18):
        t = START_DAY + day * DAY
        onset = t + 420 * MIN
        end = onset + (30 if day % 2 else 10) * MIN
        data["a"].extend([sample(t, onset, 0), sample(onset, end, 1), sample(end, t + DAY, 0)])
        data["rh"].append(sample(t, t + DAY, 65 if day % 2 else 35, "%"))
        data["outside_rh"].append(sample(t, t + DAY, 85 if day % 2 else 45, "%"))
        if day % 2:
            data["b"].append(sample(t, t + DAY, 0))
        else:
            data["b"].extend(
                [sample(t, onset, 0), sample(onset, end, 1), sample(end, t + DAY, 0)]
            )
    model = habits.fit(config, data, NOW, "UTC")
    at = NOW + 421 * MIN
    wet = habits.behaviour(model, config, data, at, "a", "UTC")
    assert wet["typical_duration_min"] == 30 and wet["remaining_min"] == 29
    assert wet["zones"] == ["a"] and wet["zone_probabilities"] == {"b": 0}
    assert wet["group_probability"] == 1
    data["rh"][-1] = replace(data["rh"][-1], value=35)
    data["outside_rh"][-1] = replace(data["outside_rh"][-1], value=45)
    dry = habits.behaviour(model, config, data, at, "a", "UTC")
    assert dry["typical_duration_min"] == 10 and dry["remaining_min"] == 9
    assert dry["zones"] == ["a", "b"] and dry["zone_probabilities"] == {"b": 1}
    assert dry["lags_min"] == {"b": 0}
    assert dry["duration_sample_count"] >= 3


def test_unobserved_peers_and_stale_gas_do_not_become_negative_evidence():
    data = synthetic()
    data["b"] = []
    data["gas"] = [sample(START_DAY, NOW + DAY, 1300, "ppm")]
    model = habits.fit(CONFIG, data, NOW, "UTC")
    at = NOW + 390 * MIN
    result = habits.behaviour(model, CONFIG, data, at, "a", "UTC")
    assert result["typical_duration_min"] == 10
    assert "remaining_min" not in result and "end_co2_ppm" not in result
    assert "zone_probabilities" not in result and "group_probability" not in result
    assert all(not e.group_known and e.context[3] is None for e in model["a"]["completed"])
    assert not habits._continuous([(NOW, NOW + MIN, False), (NOW + 2 * MIN, NOW + DAY, False)], NOW, at)
    model["a"]["completed"] = model["a"]["completed"][:2]
    sparse = habits.behaviour(model, CONFIG, data, at, "a", "UTC")
    assert sparse["sample_count"] == 2 and "typical_duration_min" not in sparse


def test_context_uses_local_season_and_valid_preopening_readings_only():
    config = deepcopy(CONFIG)
    config["zones"]["a"]["humidity"] = "rh"
    config["outdoor_humidity"] = "outside_rh"
    config["zones"]["b"]["co2"] = "other"
    data = synthetic()
    data["rh"] = [sample(NOW, NOW + DAY, 103, "%")]
    data["outside_rh"] = [sample(NOW, NOW + DAY, 75, "%")]
    data["other"] = [sample(NOW, NOW + DAY, 1800, "ppm")]
    at = NOW + 420 * MIN
    data["gas"] = [
        sample(NOW, at - 5 * MIN, 1200, "ppm"),
        sample(at - 5 * MIN, at, 1450, "ppm"),
        sample(at, at + DAY, 750, "ppm"),
    ]
    states = {k: habits._contacts(data, z, NOW, at) for k, z in config["zones"].items()}
    features = habits._features(config, data, states, "a", at, UTC)
    assert features[5:] == (0, 10, 0, None, 7, 3, 2)
    assert features[0] == (1, True)
    table = {None: (10, 100), (9, 7): (8, 20)}
    full = habits._hazard(table, 28, False, features, "full")
    legacy = habits._hazard(table, 28, False, features, "legacy")
    assert full > legacy
    assert habits._hazard(table, 28, False, features, "full", 95) == pytest.approx(legacy, abs=1e-4)


def test_median_start_is_separate_from_modal_thermal_scenario():
    # A flat, low hazard has its mode immediately but substantial later mass.
    table = {None: (10, 1000), (9, 7): (8, 30)}
    context = (None,) * 9 + (7,)
    simple = habits._timing(dict(table=table, variant="legacy"), context, NOW, UTC, "full")
    richer = habits._timing(dict(table=table, variant="full"), context, NOW, UTC, "full")
    assert simple["start"] == richer["start"] == habits.utc_text(NOW + habits.STEP / 2)
    assert simple["probability_3h"] < richer["probability_3h"]
    assert simple["start"] < simple["median_start"] <= simple["latest"]
    assert richer["earliest"] <= richer["median_start"] <= richer["latest"]


def test_tree_training_does_not_cross_missing_quarters_or_learn_future_events():
    tree = habits.tree
    features = (None, None, None, None, None, 0, None, None, None, None, None, None)
    rows = [(NOW + i * tree.STEP, i, False, features, i == 6) for i in range(12)]
    one, three = tree._cases(rows, NOW + 12 * tree.STEP)
    assert [y for _, y in one] == [0] and [y for _, y in three] == [1]
    missing = rows[:5] + rows[6:]
    one, three = tree._cases(missing, NOW + 12 * tree.STEP)
    assert [y for _, y in one] == [0] and not three
    assert tree._cases(rows, NOW + 11 * tree.STEP) == ([], [])
    assert tree._cases(rows, NOW + 30 * DAY) == ([], [])
    assert tree.fit(rows, NOW + DAY) is None
    # Inconsistent empirical horizons are projected onto the ordered pair.
    p, q = tree.combine((0.9, 0.1), NOW, features, 0.1, 0.6)
    assert 0.1 < p <= q < 0.6
    adjusted = tree.blend((0.9, 0.1), NOW, features, [0.0] * 12)
    assert len(adjusted) == 12 and sum(adjusted) == pytest.approx(tree.WEIGHT * 0.5)


def test_trees_learn_local_morning_activity_without_changing_the_thermal_scenario():
    data = synthetic()
    model = habits.fit(CONFIG, data, NOW, "UTC")
    assert model["a"]["trees"] is not None
    at = NOW + 390 * MIN
    curve = [[habits.utc_text(at + n * MIN), 20] for n in (0, 60, 180)]
    result = habits.predict(model, CONFIG, data, at, "a", curve, "UTC")
    simple = {**model, "a": dict(model["a"], trees=None)}
    prior = habits.predict(simple, CONFIG, data, at, "a", curve, "UTC")
    assert result["forecast"] == prior["forecast"]
    assert result["probability_3h"] != prior["probability_3h"]
    assert result["earliest"] <= result["median_start"] <= result["latest"]
