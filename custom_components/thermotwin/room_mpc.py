"""Bounded, passive 48-hour pulse search. No actuator or Home Assistant access."""

from dataclasses import dataclass
from functools import lru_cache
from itertools import chain
from math import fsum, isfinite
from time import monotonic

from .room_mpc_physics import END, Trace, disabled, normalize, replay
from .room_mpc_score import Reference, _curve, _delta, _interp

_MINUTES = frozenset(range(END + 1))
_STEPS = ((0, 60, 1), (60, 180, 5), (180, 360, 10), (360, 720, 15),
          (720, 1440, 30), (1440, END, 60))


def grid_for(mode):
    """The basic grid is relative to now, never aligned to the wall clock."""
    if mode == "minute":
        return _MINUTES
    if mode == "quarter":
        return frozenset(range(0, END + 1, 15))
    if mode != "adaptive":
        raise ValueError("unknown MPC grid")
    return frozenset(t for start, end, step in _STEPS for t in range(start, end, step)) | {END}


def _remaining(state, run, pause):
    return max(0., (run if state["on"] else pause) - state["age_min"])


def _initial(groups, pump, run, pause):
    """Cover existing on-times first, including a pump running longer than a valve."""
    required = [(0, remaining, key) for key, group in groups.items()
                if group["on"] and (remaining := _remaining(group, run, pause))]
    pump_run = _remaining(pump, run, pause) if pump["on"] else 0
    if pump_run <= max((end for _, end, _ in required), default=0):
        yield normalize(required)
    else:
        for key, group in groups.items():
            end = pump_run if group["on"] else max(run, pump_run)
            yield normalize([*required, (0, end, key)])


def _objective(trace, results):
    """Only a directly heated zone can veto its own heat on comfort grounds."""
    if any(row["added_excess_k"] > 1e-9 for row in results.values()):
        return None
    gap = fsum(row["min_gap_kh"] for row in results.values())
    error = fsum(row["nominal_error_k2h"] for row in results.values())
    cost = trace.energy_wh
    first = trace.pulses[0]["start"] if trace.pulses else END
    missed = fsum(row.get("morning_shortfall_k", 0.) for row in results.values())
    overshoot = fsum(row.get("morning_overshoot_k", 0.) for row in results.values())
    early = fsum(row.get("early_minutes", 0.) for row in results.values())
    risk = fsum(row.get("recovery_risk_k", 0.) for row in results.values())
    # One hour of equivalent shortfall at the recovery deadline (K h).
    recovery_weight_h = 1.
    return (missed, gap + risk * recovery_weight_h, early, overshoot), error, cost is None, cost or 0., -first, trace.switches


@dataclass
class _Candidate:
    sequence: tuple
    trace: Trace
    results: dict
    rank: tuple


class _Search:
    def __init__(self, zones, groups, pump, limits, mode, budget_s):
        self.deadline = monotonic() + budget_s
        self.zones, self.groups, self.pump, self.limits = zones, groups, pump, limits
        settings = limits["stability"]
        self.run = settings["minimum_run_minutes"]
        self.pause = settings["minimum_pause_minutes"]
        self.keys = sorted(k for k, g in groups.items()
                           if any(value > 0 for value in g["gains"].values()) and not disabled(g, zones, limits))
        self.airing = {k: Reference(z) for k, z in zones.items() if "ordinary_loss" in z}
        self.references = {
            k: Reference(z | dict(loss=z["ordinary_loss"], reserve_checks=(), events=()))
            if k in self.airing else Reference(z) for k, z in zones.items()
        }
        # A CO2 forecast may retime an ordinary pulse, never order a
        # separate charge. Expected losses remain in the comfort forecast.
        self.advance = {k for k, ref in self.airing.items() if ref.checks
                        and zones[k]["reserve_info"].get("co2_status") in ("expected", "due")
                        and zones[k]["reserve_info"].get("threshold_at")}
        self.shifts = {}
        self.finish = self.deadline
        if self.advance:
            self.deadline -= min(.6, budget_s / 5)
        events = set().union(*(ref.events for ref in self.references.values()))
        events.update(_remaining(state, self.run, self.pause) for state in [pump, *groups.values()])
        self.base_grid = grid_for(mode)
        self.grid = self.base_grid | events
        self.minute_grid = _MINUTES | events
        self.mode = mode
        self.seen = set()
        self.limited = False
        self.checked = 0
        self.windows = {key: set() for key in zones}
        self.idle = self.best = None
        self.warm = None
        self.horizon = END
        self.fixed = ()
        # A changed valve usually leaves other rooms' entire heat traces intact.
        # Keep the cache local to this forecast and never retain exported arrays.
        self.cached = lru_cache(maxsize=256)(self._score)
        self.verified = lru_cache(maxsize=16)(self._verify)

    def _verify(self, zone, heat, direct):
        return self.references[zone].score(heat, self.minute_grid, export=True, direct=direct)

    def _score(self, zone, heat, direct):
        return self.references[zone].score(heat, self.grid, direct=direct)

    def _suffix(self, sequence, horizon=None):
        boundary = self.horizon if horizon is None else horizon
        return tuple(sorted((max(a, boundary), b, k) for a, b, k in sequence if b > boundary))

    def _evaluate(self, sequence, *, minute=False):
        if self.horizon < END and self._suffix(sequence) != self.fixed:
            return None
        trace = replay(sequence, self.groups, self.zones, self.pump, self.limits)
        if trace is None:
            return None
        if minute:
            self.checked += 1
            results = {z: self.verified(z, tuple(heat), tuple(trace.direct[z])) for z, heat in trace.heat.items()}
        else:
            results = {z: self.cached(z, tuple(heat), tuple(trace.direct[z])) for z, heat in trace.heat.items()}
        # A previous direct request in a transit zone must not permanently
        # exclude a new request elsewhere. Try withdrawing the conflicting
        # zone's own pulses and replay dwell and hydraulics from scratch.
        if not minute:
            conflicts = {z for z, row in results.items() if row["added_excess_k"] > 1e-9
                         and any(z in self.groups[k]["gains"] and self.groups[k]["zone"] != z
                                 for _, _, k in sequence)}
            if conflicts:
                required = [(0, remaining, key) for key, group in self.groups.items()
                            if group["zone"] in conflicts and group["on"]
                            and (remaining := _remaining(group, self.run, self.pause))]
                reduced = normalize([p for p in sequence if self.groups[p[2]]["zone"] not in conflicts] + required)
                if reduced and reduced not in self.seen:
                    self.seen.add(reduced)
                    return self._evaluate(reduced)
        rank = _objective(trace, results)
        return _Candidate(sequence, trace, results, rank) if rank is not None else None

    def _accept(self, candidate):
        if self.best is None or candidate.rank < self.best.rank:
            self.best = candidate
        seen = set()
        for start, _, key in candidate.sequence:
            zone = self.groups[key]["zone"]
            if zone in seen:
                continue
            seen.add(zone)
            self.windows[zone].add((candidate.rank[:2], start))
            # Only the first direct request of each zone is a possible start.
            if len(self.zones) == 1:
                break

    def _expired(self):
        if monotonic() >= self.deadline:
            self.limited = True
        return self.limited

    def _round(self, requests):
        """Shortlist by grid score, then accept only minute-replayed improvements."""
        prior = self.best
        shortlist = []
        for sequence in requests:
            if self._expired():
                break
            sequence = normalize(sequence)
            if sequence in self.seen:
                continue
            self.seen.add(sequence)
            trial = self._evaluate(sequence)
            if trial:
                shortlist.append((trial.rank, trial.sequence))
        shortlist.sort()
        # Also validate the bounding useful starts. These are sample bounds,
        # not a promise that every intermediate time is feasible.
        choices = [sequence for _, sequence in shortlist[:1 if self.horizon <= 180 else 3]]
        if shortlist and self.idle and self.horizon > 180:
            useful = [seq for rank, seq in shortlist if seq and rank[:2] < self.idle.rank[:2]]
            if useful:
                choices.extend((min(useful), max(useful)))
        for sequence in dict.fromkeys(choices):
            if self._expired():
                break
            if candidate := self._evaluate(sequence, minute=True):
                self._accept(candidate)
        return self.best is not prior

    def _coarse(self, sequence):
        # Search the entire horizon again after each accepted addition. Short
        # comfort periods also receive explicit preheat opportunities.
        starts = set(range(0, END, 120))
        for ref in self.references.values():
            starts.update(t - lead for t in ref.times for lead in (0, 120, 420) if 0 <= t - lead < END)
        for start, end, _ in sequence:
            starts.update((start, end, end + self.pause))
        for key in self.keys:
            group = self.groups[key]
            first = max(*(_remaining(s, self.run, self.pause) if not s["on"] else 0
                          for s in (group, self.pump)))
            starts.add(first)
        if self.horizon < END:
            starts.update(t for t in self.base_grid if t < self.horizon and t % 15 == 0)
        for key in self.keys:
            ref = self.references[self.groups[key]["zone"]]
            for _, latest, end, due, *_ in ref.preheat:
                starts.add(latest)
                if latest + self.run <= self.horizon:
                    for stop in {end, due}:
                        yield (*sequence, (latest, min(self.horizon, max(latest+self.run, stop)), key))
        for start in sorted(starts):
            if start >= self.horizon:
                break
            for duration in sorted({self.run, max(120, self.run), max(360, self.run)}):
                if start + duration <= self.horizon:
                    for key in self.keys:
                        yield (*sequence, (start, start + duration, key))

    def _edits(self, sequence, step):
        """Shift either edge, move, remove, split or retarget individual pulses."""
        for i, (start, end, key) in enumerate(sequence):
            if start >= self.horizon:
                continue
            rest = sequence[:i] + sequence[i + 1:]
            yield rest
            for other in self.keys:
                if other != key:
                    yield (*rest, (start, end, other))
            for shift in (-step, step):
                for left, right in ((start + shift, end), (start, end + shift), (start + shift, end + shift)):
                    if 0 <= left < right <= END:
                        yield (*rest, (left, right, key))
            middle = (start + end - self.pause) // 2
            if middle - start >= self.run and end - middle - self.pause >= self.run:
                yield (*rest, (start, middle, key), (middle + self.pause, end, key))

    def _consolidations(self, sequence):
        """Replace two requests in one move, without heating through the gap."""
        last, batches = {}, {}
        for start, end, key in sequence:
            if start >= self.horizon:
                break
            if key in last:
                batches.setdefault((*last[key], start, end), []).append(key)
            last[key] = start, end
        for (first, stop, start, end), keys in batches.items():
            # Moving just one valve can leave a forbidden short pump pause.
            # Also offer one atomic replacement for all synchronous valves.
            for batch in ([keys] if len(keys) > 1 else []) + [[k] for k in keys]:
                rest = tuple((a, b, k) for a, b, k in sequence
                             if k not in batch or a not in (first, start))
                # One opening ramp disappears. Replay decides actual Wh.
                for trim in (0, 1, 2, 5, 15, 30):
                    duration = stop - first + end - start - trim
                    if duration < self.run:
                        continue
                    for left in (first, first + (start - stop + trim) // 2, end - duration):
                        yield rest + tuple((left, left + duration, k) for k in batch)

    def _retimings(self, sequence):
        # A shorter shifted pulse need not pass through a worse intermediate
        # plan. Also try aligning pump edges across different valves.
        for i, (start, end, key) in enumerate(sequence):
            if start >= self.horizon:
                break
            if end > self.horizon or end - start <= self.run:
                continue
            rest = sequence[:i] + sequence[i+1:]
            for trim in (1, 5):
                duration = end - start - trim
                if duration < self.run:
                    continue
                starts = {start - 5, start + 5, start - 15, start + 15}
                for a, b, _ in rest:
                    if abs(b - start) <= self.pause:
                        starts.add(b)
                    if abs(a - end) <= self.pause:
                        starts.add(a - duration)
                for left in sorted(starts):
                    if 0 <= left <= self.horizon - duration:
                        yield (*rest, (left, left + duration, key))

    def _compact(self):
        """Keep only verified resource savings without trading comfort between rooms."""
        origin = self.best
        if not origin or origin.trace.energy_wh is None:
            return
        seen = set()
        for request in chain(self._consolidations(origin.sequence), self._retimings(origin.sequence)):
            if self._expired():
                break
            sequence = normalize(request)
            if sequence in seen:
                continue
            seen.add(sequence)
            self.seen.add(sequence)
            # Hydraulic rejection is cheap. Only score resource improvements.
            trace = replay(sequence, self.groups, self.zones, self.pump, self.limits)
            if trace is None or trace.energy_wh is None:
                continue
            if (trace.energy_wh > origin.trace.energy_wh or trace.switches > origin.trace.switches
                    or (trace.energy_wh, trace.switches) == (origin.trace.energy_wh, origin.trace.switches)):
                continue
            trial = self._evaluate(sequence, minute=True)
            if not trial:
                continue
            if all(row[metric] <= origin.results[zone][metric]
                   for zone, row in trial.results.items()
                   for metric in ("min_gap_kh", "nominal_error_k2h", "max_excess_k")):
                self._accept(trial)

    def _fit_before_limit(self):
        """Fit lead and follow-up pulses against all subsequent ceilings.

        Try the nearest deadlines across the whole manifold first. At each
        rising minimum compare extending/replacing the lead with retaining
        it and starting again after the mandatory pause. Conflicts can make
        duration feasibility discontinuous, so bisection only seeds the
        regular joint search. Every accepted change gets a minute replay.
        """
        jobs = []
        for key in self.keys:
            ref = self.references[self.groups[key]["zone"]]
            jobs.extend((due, key, low) for due, low in ref.targets.items())
        for due, key, low in sorted(jobs):
            if self._expired():
                return
            group = self.groups[key]
            zone = group["zone"]
            ref = self.references[zone]
            first = max(_remaining(s, self.run, self.pause) if not s["on"] else 0
                        for s in (group, self.pump))
            if due < first + self.run:
                continue
            seed = self.best.sequence if self.best else ()
            if self.best and int(due) == due:
                available = self.best.results[zone]["air"][int(due)]
                if available >= low:
                    continue
            # Keep completed targets on the earlier side of the search.
            earlier = [t for t in ref.targets if t < due]
            anchor = max(earlier, default=first)
            starts = {first, max(first, due - 360), max(first, anchor)}
            for start, latest, _, _, _, _, targets, _, _ in ref.preheat:
                if (due, low) in targets:
                    starts.update((max(first, start), max(first, latest)))
            # The staged suffix and other circuits stay fixed.
            rest = tuple(p for p in seed if p[2] != key or p[0] >= due or p[1] > self.horizon)
            trials = [(rest, starts)]
            if rest != seed:
                last = max(b for a, b, k in seed if k == key and a < due)
                resume = max(first, last + self.pause)
                trials.insert(0, (seed, {resume, max(resume, anchor), max(resume, due - 180)}))
            for origin, options in trials:
                candidates = []
                for start in sorted(options, reverse=True):
                    left, right = start + self.run, min(due, self.horizon)
                    while left <= right:
                        if self._expired():
                            return
                        end = (left + right) // 2
                        seq = normalize((*origin, (start, end, key)))
                        self.seen.add(seq)
                        trial = self._evaluate(seq)
                        if trial is None or trial.sequence != seq:
                            right = end - 1
                        else:
                            # Shorten a feasible burst once it reaches the
                            # requested minimum, reserving room for later heat.
                            heat = trial.trace.heat[zone]
                            piece = next(p for p in _curve(heat) if p[0] <= due < p[1])
                            margin = _interp(ref.comfort, due) + _delta(piece, due) - low
                            candidates.append(((max(0., -margin), abs(margin), trial.rank), seq))
                            if margin >= 0:
                                right = end - 1
                            else:
                                left = end + 1
                if candidates and not self._expired():
                    seq = min(candidates)[1]
                    if verified := self._evaluate(seq, minute=True):
                        self._accept(verified)

    def _preheat_seed(self):
        requests = []
        for key in self.keys:
            ref = self.references[self.groups[key]["zone"]]
            if not ref.preheat:
                continue
            _, latest, _, due, *_, selected = ref.preheat[0]
            if key in selected and latest + self.run <= self.horizon:
                requests.append((latest, min(self.horizon, max(latest + self.run, due)), key))
        if not requests:
            return
        origin = self.best.sequence if self.best else ()
        by_zone = {}
        for request in requests:
            by_zone.setdefault(self.groups[request[2]]["zone"], []).append(request)
        self._round([(*origin, *requests)] + [(*origin, *batch) for batch in by_zone.values()]
                    + [(*origin, request) for request in requests])

    def _wet(self, candidate):
        return {k: ref.score(candidate.trace.heat[k], self.minute_grid, export=True,
                             direct=candidate.trace.direct[k]) for k, ref in self.airing.items()}

    def _advance_reserve(self):
        """One unchanged pulse per zone. Verify the whole manifold at minute resolution."""
        if not self.best or self.best.trace.energy_wh is None:
            return
        ordered = sorted(self.advance, key=lambda z: (self.airing[z].checks[0][0], z))
        for zone in ordered:
            base = self.best
            wet = self._wet(base)
            risk = wet[zone]["recovery_risk_k"]
            if risk <= 0:
                continue
            winner = None
            for index, (a, b, key) in enumerate(base.sequence):
                if not a or b > self.horizon or self.groups[key]["zone"] != zone:
                    continue
                openings = [t for t, *_ in self.airing[zone].checks if t > 0]
                if not openings or a > max(d for _, d, *_ in self.airing[zone].checks):
                    continue
                starts = {max(0, min(a-1, t - (b-a))) for t in openings}
                starts.update(max(0, a-lead) for lead in (5, 15, 30, 60, 120, 180))
                for start in sorted(starts, reverse=True):
                    if monotonic() >= self.finish:
                        self.limited = True
                        break
                    seq = tuple(sorted(base.sequence[:index] + base.sequence[index+1:] + ((start, start+b-a, key),)))
                    if normalize(seq) != seq:
                        continue
                    trial = self._evaluate(seq, minute=True)
                    if (not trial or trial.trace.energy_wh is None
                            or trial.trace.energy_wh > base.trace.energy_wh + 1e-8
                            or trial.trace.switches > base.trace.switches):
                        continue
                    after = self._wet(trial)
                    remaining = after[zone]["recovery_risk_k"]
                    if remaining >= risk - 1e-9 or any(
                        row.get(field, 0.) > before[k].get(field, 0.) + 1e-9
                        for before, updated in ((base.results, trial.results), (wet, after))
                        for k, row in updated.items()
                        for field in ("morning_shortfall_k", "min_gap_kh", "max_excess_k",
                                      "nominal_error_k2h", "recovery_risk_k", "early_minutes", "morning_overshoot_k")
                    ):
                        continue
                    rank = (remaining, trial.rank, a-start)
                    if winner is None or rank < winner[0]:
                        winner = rank, trial, dict(group=key, original_start=a, start=start,
                                                   duration=b-a, before_k=risk, after_k=remaining)
                break
            if winner:
                _, self.best, self.shifts[zone] = winner
                self._accept(self.best)

    def run_search(self, previous, horizon):
        clipped = normalize([(max(0, a), min(END, b), k) for a, b, k in previous
                             if k in self.groups and max(0, a) < min(END, b)])
        if horizon < END:
            # Never pin a plan which fails the current full physics check.
            self.warm = self._evaluate(clipped, minute=True)
            if not self.warm:
                # A hypothetical pulse may never have started in SHADOW.
                # Repair its dwell from real valve ages, never from the plan.
                # If extension is unsafe, try dropping only the missed starts.
                for extend in (True, False):
                    repaired = []
                    for start, end, key in clipped:
                        group = self.groups[key]
                        if start == 0 and not group["on"] and end < self.run:
                            if not extend:
                                continue
                            end = self.run
                        repaired.append((start, end, key))
                    repaired = normalize(repaired)
                    if repaired != clipped and self._suffix(repaired, horizon) == self._suffix(clipped, horizon):
                        self.warm = self._evaluate(repaired, minute=True)
                        if self.warm:
                            clipped = repaired
                            break
            if self.warm:
                self.horizon = horizon
                self.fixed = self._suffix(clipped)
                self._accept(self.warm)
                self.seen.add(clipped)

        # Always reserve one independently checked baseline even with a zero
        # search budget. The deadline may stop improvement, never verification.
        for seed in _initial(self.groups, self.pump, self.run, self.pause):
            if seed in self.seen or self.horizon < END and self._suffix(seed) != self.fixed:
                continue
            self.seen.add(seed)
            if candidate := self._evaluate(seed, minute=True):
                self._accept(candidate)
        self.idle = self.best
        if clipped and self.horizon == END and not self._expired():
            self.warm = self._evaluate(clipped, minute=True)
            if self.warm:
                self._accept(self.warm)
        if self.horizon == 60 and self.warm and not any(a < 60 for a, _, _ in clipped) and all(
            not ref.checks and all(low is None or min(ref.air[int(t):int(stop)+1]) >= low
                for (t, low, _, _), stop in zip(ref.bands, ref.times[1:] + [END], strict=True))
            and all(nom is None or min(ref.air[int(t):int(stop)+1]) >= nom
                    for (t, _, nom, _), stop in zip(ref.bands, ref.times[1:] + [END], strict=True))
            for ref in self.references.values()
        ):
            self.horizon = 0  # No positive heating response can improve comfort.
        if self.horizon and self.keys and not self._expired():
            self._preheat_seed()
            self._fit_before_limit()
            # Finite coordinate search, with no template imposed on the order
            # or spacing of pulses. The warm start may itself be arbitrarily long.
            for _ in range(1 if self.horizon == 60 else 4 + 2 * len(self.keys)):
                origin = self.best.sequence if self.best else ()
                if not self._round(self._coarse(origin)):
                    break
            steps = (60, 30, 15) if self.mode == "quarter" else (60, 30, 15, 5, 2, 1)
            for step in ((5, 1) if self.horizon == 60 else steps):
                if not self.best or not self.best.sequence or self._expired():
                    break
                self._round(self._edits(self.best.sequence, step))
        if self.horizon and not self._expired():
            self._compact()
        self._expired()
        if self.advance and self.horizon:
            self._advance_reserve()
        self.cached.cache_clear()
        self.verified.cache_clear()

    def report(self):
        best = self.best
        status = "limited" if self.limited else "ok"
        if best is None:
            status = "infeasible"
            # Provide an explicitly infeasible idle comparison, without
            # asserting that the interrupted initial dwell was satisfied.
            results = {z: ref.score((), self.minute_grid, export=True) for z, ref in self.references.items()}
            trace = Trace([], [], {z: [] for z in self.zones}, {}, 0., 0, set(), {})
        else:
            results, trace = best.results, best.trace
            if not self.keys and not self.limited:
                status = "blocked"
        grid = set(self.grid) | trace.edges
        for interval in trace.pulses + trace.pump_intervals:
            grid.add(min(END, interval["start"] + self.run))
            grid.add(min(END, interval["end"] + self.pause))
        scenarios = self._wet(best) if best else {
            k: ref.score((), self.minute_grid, export=True) for k, ref in self.airing.items()
        }
        for k, wet in scenarios.items():
            row = results[k]
            row["ordinary_comfort"] = {name: row[name] for name in ("min_gap_kh", "nominal_error_k2h")}
            row["knots"] = set(row["knots"]) | set(wet.pop("knots"))
            row.update(wet)
            grid.update(self.airing[k].events)
        for key, row in results.items():
            if key in self.shifts:
                row["reserve_shift"] = self.shifts[key]
            times = [start for rank, start in self.windows[key] if best and rank == best.rank[:2]]
            row.update(earliest=min(times, default=None), latest=max(times, default=None))
            grid.update(row.pop("knots"))
            grid.add(row["peak_at"])
        score = dict(max_excess_k=max((row["max_excess_k"] for row in results.values()), default=0.),
                     min_gap_kh=fsum(row["min_gap_kh"] for row in results.values()),
                     nominal_error_k2h=fsum(row["nominal_error_k2h"] for row in results.values()),
                     energy_wh=trace.energy_wh, switches=trace.switches)
        return dict(status=status, complete=not self.limited, limited_reason="budget" if self.limited else None,
                    optimized_minutes=self.horizon,
                    previous_retained=bool(self.warm and self.warm is best), candidates=len(self.seen), minute_checks=self.checked, minute_verified=best is not None,
                    mode=self.mode, base_intervals=len(self.base_grid) - 1, grid=sorted(grid), score=score,
                    pulses=trace.pulses, pump_intervals=trace.pump_intervals, energy_wh=trace.energy_wh,
                    residual_minutes=trace.residual_minutes, zones=results)


def solve(*, zones, groups, limits, pump, previous=(), mode="adaptive", budget_s=5.0, horizon=END):
    """Compare hypothetical 0/100% sequences using a fixed pump-stage reference.

    The budget bounds the candidate search. A verified baseline and reporting
    are mandatory. 'complete' refers to the finite search, not global optimality.
    """
    if not isfinite(budget_s) or budget_s < 0:
        raise ValueError("invalid MPC budget")
    search = _Search(zones, groups, pump, limits, mode, budget_s)
    if horizon not in (60, 180, 360, 720, 1440, END):
        raise ValueError("Invalid MPC search horizon")
    search.run_search(previous, horizon)
    return search.report()
