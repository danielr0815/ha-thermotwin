"""One explicitly authorized learning experiment on the existing virtual M3 sequencer."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
from math import isfinite

from .model_trial_prediction import affected_rooms, plan_trial, request_pulse, within_limits


@dataclass(frozen=True)
class TrialPolicy:
    enabled: bool = False
    rooms: tuple[str, ...] = ()
    start_minute: int = 0
    end_minute: int = 1440
    minimum_c: float = 16.0
    maximum_c: float = 24.0
    max_pulse_s: int = 900
    daily_limit: int = 1

    @classmethod
    def parse(cls, values, rooms):
        if not isinstance(values, dict):
            raise ValueError("Invalid trial settings")
        policy = cls(**values)
        if type(policy.enabled) is not bool or not isinstance(policy.rooms, (tuple, list)):
            raise ValueError("Invalid trial authorization")
        if any(not isinstance(room, str) or room not in rooms for room in policy.rooms):
            raise ValueError("Unknown authorized room")
        if len(set(policy.rooms)) != len(policy.rooms) or policy.enabled and not policy.rooms:
            raise ValueError("Select the authorized rooms")
        for value, lower, upper in ((policy.start_minute, 0, 1439), (policy.end_minute, 1, 1440),
                                    (policy.daily_limit, 1, 24), (policy.max_pulse_s, 1, 86400)):
            if type(value) is not int or not lower <= value <= upper:
                raise ValueError("Invalid trial time or daily limit")
        if policy.start_minute >= policy.end_minute:
            raise ValueError("Use a window within one local calendar day")
        if any(type(x) not in (int, float) or not isfinite(x) for x in (policy.minimum_c, policy.maximum_c)):
            raise ValueError("Invalid trial comfort limits")
        if not -10 <= policy.minimum_c < policy.maximum_c <= 45:
            raise ValueError("Invalid trial comfort band")
        return cls(**(asdict(policy) | {"rooms": tuple(policy.rooms)}))


class LearningTrial:
    def __init__(self):
        self.policy = TrialPolicy()
        self.current = None
        self.counts = {}
        self.journal = []

    def export(self):
        return {"policy": asdict(self.policy), "current": dict(self.current) if self.current else None,
                "counts": dict(self.counts), "journal": list(self.journal)}

    @classmethod
    def restore(cls, data, sim, model):
        self = cls()
        self.policy = TrialPolicy.parse(data["policy"], sim._rooms)
        self.counts = dict(data["counts"])
        if any(type(n) is not int or n < 0 for n in self.counts.values()):
            raise ValueError("Invalid trial counter")
        for day in self.counts:
            if date.fromisoformat(day).isoformat() != day:
                raise ValueError("Invalid trial day")
        self.current = dict(data["current"]) if data["current"] is not None else None
        if self.current is not None:
            current = self.current
            if (not self.policy.enabled or sim._local_control is None
                    or current["group"] not in sim._group_rooms or current["phase"] not in {"heating", "cooling"}
                    or not set(affected_rooms(sim, model, current["group"])) <= set(self.policy.rooms)
                    or any(type(current[key]) is not int for key in ("started", "heat_end", "cool_end"))
                    or not 0 <= current["started"] <= sim._seconds < current["cool_end"]
                    or not current["started"] < current["heat_end"] < current["cool_end"]
                    or self.counts.get(current["local_day"], 0) <= 0):
                raise ValueError("Invalid current virtual trial")
            self.current["rooms"] = list(affected_rooms(sim, model, current["group"]))
        self.journal = list(data["journal"])[-64:]
        return self

    def _record(self, sim, event, **values):
        self.journal.append(dict(at=sim._now.isoformat(), event=event, **values))
        self.journal = self.journal[-64:]

    def configure(self, sim, settings):
        policy = TrialPolicy.parse(settings, sim._rooms)
        if self.current:
            self.stop(sim, "authorization_changed")
        self.policy = policy
        self._record(sim, "authorization", enabled=policy.enabled)

    def stop(self, sim, reason):
        if self.current:
            sim._local_control.sequence.request_standstill(sim._seconds)
            self._record(sim, "stopped", group=self.current["group"], reason=reason)
            self.current = None

    def cancel(self, sim):
        self.stop(sim, "resident_cancelled")
        self.policy = TrialPolicy(**(asdict(self.policy) | {"enabled": False}))

    def _restriction(self, sim, rooms, *, heating):
        policy, control = self.policy, sim._local_control
        if sim._model_lab.learning and sim._model_lab.learning.registry.fallback_required:
            return "learned_model_fallback"
        if not policy.enabled or control is None:
            return "explicit_virtual_authorization_required"
        if not rooms or not set(rooms) <= set(policy.rooms):
            return "group_outside_authorized_rooms"
        now = sim._now.astimezone(sim._resolver.timezone)
        if not policy.start_minute <= now.hour * 60 + now.minute < policy.end_minute:
            return "outside_local_window"
        if not control.signals["supply_online"]:
            return "supply_measurement_missing"
        if sim._seconds < sim._model_lab.supply_uncertain_until:
            return "supply_settling"
        if control.causes or control.sequence.fault_active:
            return "safety_interlock"
        for room in rooms:
            if sim._windows[room].mode(sim._seconds) != "closed":
                return "ventilation_disturbance"
            temperature = sim._plant[room].air
            if (room in control.room_offline or sim._rooms[room].temperature_sensor is None
                    or not within_limits(sim, policy, room, temperature, sim._now)):
                return "comfort_or_sensor_limit"
            if heating and not control.decisions[room].permitted:
                return "target_limit"
        return None

    def start(self, sim, model, estimate, group):
        if self.current:
            raise ValueError("A learning trial is already in progress")
        if not isinstance(group, str) or group not in sim._group_rooms:
            raise ValueError("Unknown virtual valve group")
        rooms = affected_rooms(sim, model, group)
        restriction = self._restriction(sim, rooms, heating=True)
        if restriction:
            raise ValueError(restriction)
        control, policy = sim._local_control, self.policy
        seq = control.sequence
        if not seq.confirmed_off or seq.operating_state in {"MANUAL", "CONTROL", "OBSERVE"}:
            raise ValueError("Select OFF and wait for confirmed standstill before starting a trial")
        local = sim._now.astimezone(sim._resolver.timezone)
        day = local.date().isoformat()
        if self.counts.get(day, 0) >= policy.daily_limit:
            raise ValueError("Daily trial limit reached")
        if estimate.state is None:
            raise ValueError("A measured thermal state is required for a trial")
        supply = control.signals["supply_c"]
        end = sim._resolver.civil_window_end(sim._now, policy.end_minute)
        window_left = int((end - sim._now).total_seconds())
        allowed = sim._permitted_groups({r: d.permitted for r, d in control.decisions.items()})
        elapsed, cool = plan_trial(sim, group, rooms, policy, estimate.state, window_left, allowed)
        outcome = request_pulse(seq, sim._seconds, group, elapsed, allowed)
        if outcome != "accepted":
            raise ValueError(outcome)
        self.counts[day] = self.counts.get(day, 0) + 1
        self.current = {"group": group, "phase": "heating", "started": sim._seconds,
                        "heat_end": sim._seconds + elapsed, "cool_end": sim._seconds + elapsed + cool,
                        "supply_c": supply, "local_day": day, "rooms": list(rooms)}
        self._record(sim, "start", group=group, heat_seconds=elapsed, observation_seconds=cool,
                     supply_c=supply, affected_rooms=list(rooms), day_count=self.counts[day])
        control.evaluate(sim._seconds, sim)

    def check(self, sim):
        trial = self.current
        if not trial:
            return
        control = sim._local_control
        heating = trial["phase"] == "heating"
        restriction = self._restriction(sim, trial["rooms"], heating=heating)
        if control.signals["supply_online"] and control.signals["supply_c"] != trial["supply_c"]:
            restriction = "supply_changed"
        if restriction:
            self.stop(sim, restriction)
            return
        if heating:
            if sim._seconds >= trial["heat_end"]:
                control.sequence.request_standstill(sim._seconds)
                trial["phase"] = "cooling"
                self._record(sim, "cooling", group=trial["group"])
        elif sim._seconds >= trial["cool_end"]:
            self._record(sim, "completed", group=trial["group"])
            self.current = None
