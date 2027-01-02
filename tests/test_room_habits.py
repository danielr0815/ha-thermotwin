"""Synthetic Recorder episodes. The product never receives an apartment profile."""

import asyncio
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from custom_components.thermotwin import room_habits as habits, room_habits_live as live
from custom_components.thermotwin.observe_quality import _Span, utc_text
from test_installation_history import START, WINDOW, ROOM, OUTDOOR, survey  # noqa: F401

DAY = timedelta(days=1)
MIN = timedelta(minutes=1)
START_DAY = datetime(2026, 1, 1, tzinfo=UTC)
NOW = START_DAY + 17 * DAY
CONFIG = dict(
    outdoor="out",
    zones={
        key: dict(windows=[key], indoor="temp", co2="gas" if key == "a" else None, area_m2=10, height_m=2.5)
        for key in ("a", "b")
    },
)


def sample(start, end, value, unit=None):
    return _Span(start, end, value, unit, "recorder_raw", "observed")


def synthetic():
    spans = {k: [] for k in ("a", "b", "temp", "gas")}
    spans["out"] = [sample(START_DAY, NOW + DAY, 0, "°C")]
    for d in range(18):
        t = START_DAY + d * DAY
        for key, offset in (("a", 0), ("b", 1)):
            a = t + (420 + offset) * MIN
            spans[key].extend((sample(t, a, 0), sample(a, a + 10 * MIN, 1), sample(a + 10 * MIN, t + DAY, 0)))
        a = t + 420 * MIN
        for key, unit, x, y, z in (("temp", "°C", 20, 18, 19), ("gas", "ppm", 1600, 900, 930)):
            spans[key].extend(
                (
                    sample(t, a, x, unit),
                    sample(a, a + 20 * MIN, y, unit),
                    sample(a + 20 * MIN, a + 60 * MIN, z, unit),
                    sample(a + 60 * MIN, t + DAY, x, unit),
                )
            )
    return spans


def view(model, spans, at, key="a", temp=20):
    curve = [[utc_text(at + n * MIN), temp] for n in (0, 15, 30, 60, 180)]
    return habits.predict(model, CONFIG, spans, at, key, curve, "UTC")


def test_habits_learn_mornings_and_groups_without_future_samples():
    data = synthetic()
    model = habits.fit(CONFIG, data, NOW, "UTC")
    assert model["a"]["checked"]
    assert model["a"]["through"] < NOW
    night = view(model, data, NOW + 90 * MIN)
    morning = view(model, data, NOW + 390 * MIN)
    assert 0 <= night["probability_1h"] < morning["probability_1h"] <= morning["probability_3h"] <= 1
    assert morning["zones"] == ["a", "b"]
    assert morning["lags_min"] == {"b": 1}
    assert morning["earliest"] <= morning["start"] <= morning["latest"]
    assert len(morning["windows"]) == 3
    assert min(y for _, y in morning["forecast"]) == pytest.approx(18)
    assert morning["expected_wh"] == pytest.approx(morning["loss_wh"] * morning["probability_3h"])
    assert view(model, data, NOW + 390 * MIN, "b")["source"] == "pooled"
    for rows in data.values():
        rows[:] = [s for s in rows if s.start < NOW]
    assert habits.fit(CONFIG, data, NOW, "UTC") == model
    assert view(model, data, NOW - MIN)["status"] == "unknown"

    # Contacts predate trustworthy temperatures. The accepted timing sample
    # contains no temperature pairs, but three more recent openings do.
    late = synthetic()
    late["temp"] = [s for s in late["temp"] if s.start >= NOW - 3 * DAY]
    trained = habits.fit(CONFIG, late, NOW, "UTC")
    assert all(e.rate is None for e in trained["a"]["events"])
    recovered = view(trained, late, NOW + 390 * MIN)
    assert recovered["paired_events"] == 3 and recovered["supplementary"] and recovered["provisional"]
    assert recovered["drop_k"] == pytest.approx(2)
    assert recovered["probability_3h"] == morning["probability_3h"]
    assert min(y for _, y in recovered["forecast"]) == pytest.approx(18)

    late["temp"] = []
    empty = habits.fit(CONFIG, late, NOW, "UTC")
    assert view(empty, late, NOW + 390 * MIN)["missing"] == "cooling"
    profile = dict(CONFIG, zones=dict(CONFIG["zones"]))
    profile["zones"]["a"] = dict(profile["zones"]["a"], ventilation=dict(drop_k=1, duration_min=10))
    at = NOW + 390 * MIN
    curve = [[utc_text(at + n * MIN), 20] for n in (0, 60, 180)]
    estimate = habits.predict(empty, profile, late, at, "a", curve, "UTC")
    assert estimate["profile_drop"] and estimate["provisional"]
    assert estimate["drop_k"] == pytest.approx(1)
    assert min(y for _, y in estimate["forecast"]) == pytest.approx(19)
    profile["zones"]["a"]["ventilation"]["duration_min"] = 5
    late["out"] = [sample(START_DAY, NOW + DAY, 19.5, "°C")]
    curve[1][1] = curve[2][1] = 19.6
    bounded = habits.predict(empty, profile, late, at, "a", curve, "UTC")
    onset = datetime.fromisoformat(bounded["start"])
    actual = dict(bounded["forecast"])
    assert utc_text(onset + 5 * MIN) in actual
    assert min(actual.values()) >= 19.5
    assert actual[curve[-1][0]] > actual[curve[1][0]]
    late["out"] = []
    assert habits.predict(empty, profile, late, at, "a", curve, "UTC")["missing"] == "outdoor"


def test_recovery_and_open_alternatives_use_observed_deficit_once():
    spans = synthetic()
    model = habits.fit(CONFIG, spans, NOW, "UTC")
    ongoing = view(model, spans, NOW + 425 * MIN, temp=18)
    assert ongoing["status"] == "open" and ongoing["duration_min"] == 5
    assert ongoing["forecast"][0] == ongoing["baseline"][0]
    assert ongoing["forecast"][1][1] < 18
    assert ongoing["expected_wh"] == ongoing["loss_wh"]
    closed = view(model, spans, NOW + 431 * MIN, temp=18)
    assert closed["recovering"]
    assert closed["baseline"][0][1] == 18
    assert 18 < closed["baseline"][-1][1] <= 20
    spans["a"] = [sample(NOW, NOW + 430 * MIN, 1)]
    assert view(model, spans, NOW + 431 * MIN)["status"] == "unknown"
    assert not view(model, spans, NOW + 400 * MIN)["forecast"]


def test_recorder_survey_incremental_tail_and_scope_change(survey):
    rig = survey
    rig.raw(WINDOW, START - 60 * MIN, "off")
    rig.raw(WINDOW, START + 5 * MIN, "on")
    rig.raw(WINDOW, START + 15 * MIN, "off")
    rig.raw(ROOM, START, "20", "°C")
    rig.raw(ROOM, START + 10 * MIN, "18", "°C")
    rig.raw(OUTDOOR, START, "5", "°C")
    rig.hass.config = SimpleNamespace(time_zone="UTC")
    rig.hass.async_create_background_task = lambda work, name: asyncio.create_task(work, name=name)
    rig.hass.async_add_executor_job = rig.recorder.async_add_executor_job
    observer = SimpleNamespace(
        hass=rig.hass,
        entry_id="test",
        bindings=rig.bindings,
        store=SimpleNamespace(room_forecast_profile=lambda: rig.profile),
    )

    async def exercise():
        reader = live.Habits(observer)
        assert not reader.schedule(rig.profile, START + 65 * MIN)
        await reader.task
        assert reader.through == START + 60 * MIN
        events = reader.model["study"]["events"]
        assert len(events) == 1 and events[0].duration == 10 and events[0].rate > 0
        assert reader.schedule(rig.profile, START + 125 * MIN)
        await reader.task
        assert reader.through == START + 120 * MIN and reader.model["study"]["events"] == events

        # Force full replay in the same hour. Publish only after completion.
        original = reader.model
        previous = reader.task
        assert reader.schedule(rig.profile, START + 125 * MIN, rebuild=True)
        assert reader.task is not previous and reader.model is original
        fresh = reader.task
        reader.schedule(rig.profile, START + 125 * MIN, rebuild=True)
        assert reader.task is fresh
        await fresh
        assert reader.model is not original and reader.model == original

        # Identity changes during the last storage await must win.
        def switch_scope():
            rig.bindings[WINDOW]["enabled"] = False
            assert reader.schedule(rig.profile, START + 185 * MIN) is None
            return rig.profile

        observer.store.room_forecast_profile = switch_scope
        assert reader.schedule(rig.profile, START + 185 * MIN)
        await reader.task
        assert not rig.bindings[WINDOW]["enabled"]
        assert reader.through is None
        await reader.close()
        assert not reader.model

    asyncio.run(exercise())


def test_presence_scope_and_unconfirmed_room_measurements(survey):
    rig = survey
    from dataclasses import replace

    contact = rig.bindings[WINDOW] | dict(kind="presence_contact", max_age_seconds=60)
    target = rig.history._target(rig.recorder, WINDOW, "presence_contact", contact)
    assert target and target.value_type == "binary" and target.age == 60
    rig.raw(WINDOW, START, "on")
    rig.raw(ROOM, START, "20", "°C", optimistic=True)
    rig.raw(ROOM, START + MIN, "21", "°C", assumed_state=True)
    scope = rig.history.scope(rig.profile, rig.bindings.values(), START, airing=True)
    scope = replace(scope, targets=(target, next(t for t in scope.targets if t.alias == ROOM)))
    data = live._block(rig.recorder, scope, START, START + 15 * MIN)
    assert data[ROOM] == []
    assert data[WINDOW] == [sample(START, START + MIN, 1)]


def test_comparison_excludes_boundary_and_unknown_pools():
    spans = synthetic()
    examples = habits.collect(CONFIG, spans, START_DAY, NOW, "UTC")
    model = habits.train(examples, NOW)
    through = model["a"]["through"]
    positives, observations = model["a"]["table"][None]
    selected = [r for r in examples["a"][0] if r[0] + habits.STEP < through]
    decay = model["a"]["recent"]
    assert (positives, observations) == pytest.approx(habits._counts(selected, through, decay)[None])
    model["a"]["checked"] = False
    assert "loss_wh" not in view(model, spans, NOW + 390 * MIN, "b")
    assert view(model, spans, NOW + 390 * MIN, "a")["provisional"]

    early = habits.train(examples, START_DAY + 431 * MIN)
    assert early["a"]["events"][0].half is None
    assert len(early["a"]["events"]) == 1


def test_rate_change_requires_two_independent_days_and_reverts():
    def event(day, rate):
        return habits.Episode(NOW - day * DAY + 60 * MIN, 10, (), 1, None, rate, 20, ())

    history = [event(i, 0.012) for i in range(6, 15)]
    recent = [event(i, 0.003) for i in (5, 4, 3)]
    recent.append(habits.replace(recent[-1], start=recent[-1].start + 120 * MIN))
    rows = history + recent + [event(2, 0.003), event(1, 0.003)]
    assert habits._recent_cooling(rows, NOW)[0] == 0.003
    assert habits._recent_cooling(rows[:-1], NOW) is None
    assert habits._recent_cooling(rows[:-1] + [event(1, 0.012)], NOW) is None
    assert habits._recent_cooling(rows + [event(0, 0.1)], NOW)[0] == 0.003
    assert habits._recent_cooling([habits.replace(e, rate=max(e.rate, 0.008)) for e in rows], NOW) is None
    assert habits._recent_cooling([habits.replace(e, duration=31) for e in rows], NOW) is None
    data = synthetic()
    model = habits.fit(CONFIG, data, NOW, "UTC")
    before = view(model, data, NOW + 390 * MIN)
    opened = view(model, data, NOW + 425 * MIN, temp=18)
    model["a"]["short_rate"] = habits._recent_cooling(rows, NOW)
    assert not habits._better_rate(0.003, 0.004, (((10, 0.004),), ((10, 0.003),)))
    assert not habits._better_rate(0.003, 0.002, (((10, 0.003),), ((10, 0.003),)))
    after = view(model, data, NOW + 390 * MIN)
    assert 0 < after["drop_k"] < before["drop_k"]
    assert 0 < after["loss_wh"] < before["loss_wh"]
    for field in ("probability_3h", "baseline", "duration_min", "recovery_min"):
        assert after[field] == before[field]
    assert view(model, data, NOW + 425 * MIN, temp=18) == opened


def test_long_opening_relaxes_without_double_counting_or_heat_creation():
    from math import exp

    spans = synthetic()
    model = habits.fit(CONFIG, spans, NOW, "UTC")
    model["a"]["events"] = [habits.replace(e, duration=120, rate=0.0003, half=20) for e in model["a"]["events"]]
    spans["a"] = [sample(NOW, NOW + 420 * MIN, 0), sample(NOW + 420 * MIN, NOW + 650 * MIN, 1)]
    spans["temp"] = [sample(NOW, NOW + 420 * MIN, 20, "°C"), sample(NOW + 420 * MIN, NOW + 650 * MIN, 18, "°C")]
    result = view(model, spans, NOW + 450 * MIN, temp=18)
    assert result["duration_min"] == 90
    points = dict(result["forecast"])
    assert points[utc_text(NOW + 450 * MIN)] == 18
    assert 18 < points[utc_text(NOW + 510 * MIN)] < 20
    assert all(
        value <= dict(result["baseline"])[t] + 1e-10
        for t, value in points.items()
        if t in dict(result["baseline"])
    )
    assert result["drop_k"] == 0
    # Short openings cannot qualify a long event even within a factor of two.
    group = model["a"]["events"]
    model["a"]["events"] = [habits.replace(e, duration=25 if i < 3 else 40,
        rate=0.01 if i < 3 else None) for i, e in enumerate(group)]
    limited = view(model, spans, NOW + 390 * MIN)
    assert limited["duration_min"] == 40 and limited["paired_events"] == 0
    assert not limited["forecast"]
    assert habits._open_deficit(120, 120, 20, 0, 0.0003, 20) == pytest.approx(20 * (1 - exp(-0.0003 * 120)))
    assert habits._open_deficit(30, 120, 20, 0, 0.0003, 20) > 0
    assert habits._open_deficit(0, 120, 20, 2, 0.0003, 20) == 2
