"""One causal no-new-opening reference per connected short-ventilation episode."""
from dataclasses import replace

from .thermal_model import ThermalControls, ThermalDisturbances, ThermalState


class VentilationReference:
    def __init__(self):
        self.episodes = {}
        self.last_at = None
        self.inputs = ThermalControls()
        self.disturbances = ThermalDisturbances()

    def update(self, sim, lab, previous, estimate, inputs, disturbances):
        short = {
            r for r, w in sim._windows.items()
            if w.mode(sim._seconds) in {"opening", "short", "unknown"} or
            w.is_open and w.mode(sim._seconds) != "long"
        }
        components = {tuple(sorted(sim.window_component(r))) for r in short}
        elapsed = sim._seconds - self.last_at if self.last_at is not None else 0
        next_episodes = {}
        for members in components:
            if members in self.episodes:
                state, suppressed = self.episodes[members]
                windows = {r: v and r not in suppressed for r, v in self.disturbances.window_open.items()}
                past = replace(self.disturbances, window_open=windows)
                if elapsed:
                    state = lab.model.advance(state, elapsed, self.inputs, past).state
            elif previous is not None and previous.state is not None:
                # The last causal estimate precedes the new raw contact edge.
                state = previous.state
                if elapsed:
                    state = lab.model.advance(state, elapsed, self.inputs, self.disturbances).state
            else:
                state = estimate.state
            if state is not None:
                # Long episodes already underway remain a disturbance when a second room opens.
                next_episodes[members] = state, frozenset(short.intersection(members))
        self.episodes = next_episodes
        self.last_at = sim._seconds
        self.inputs, self.disturbances = inputs, disturbances

    def for_room(self, room):
        for members, (state, _) in self.episodes.items():
            if room in members:
                return state
        return None

    def summary(self):
        return [{"rooms": list(members), "suppressed_openings": sorted(suppressed),
                 "air_c": {r: state.air_c[r] for r in members},
                 "floor_c": {r: state.floor_c.get(r) for r in members}}
                for members, (state, suppressed) in sorted(self.episodes.items())]

    def export(self):
        return {"at": self.last_at, "controls": self.inputs.to_dict(), "disturbances": self.disturbances.to_dict(),
                "episodes": [{"rooms": list(rooms), "state": state.to_dict(), "suppressed": sorted(suppressed)}
                             for rooms, (state, suppressed) in self.episodes.items()]}

    @classmethod
    def restore(cls, data):
        result = cls()
        result.last_at = data["at"]
        result.inputs = ThermalControls.from_dict(data["controls"])
        result.disturbances = ThermalDisturbances.from_dict(data["disturbances"])
        result.episodes = {tuple(row["rooms"]): (ThermalState.from_dict(row["state"]), frozenset(row["suppressed"]))
                           for row in data["episodes"]}
        return result
