"""Elapsed simulated time and observed comfort shortfalls by ventilation regime."""

from dataclasses import dataclass, field

REGIMES = ("closed", "opening", "short", "long", "recovery", "unknown")
HISTORY_LIMIT = 48


@dataclass
class RegimeHistory:
    started: int | None = None
    through: int | None = None
    _regime: str | None = None
    _below_minimum: bool = False
    _elapsed: dict[str, int] = field(default_factory=lambda: dict.fromkeys(REGIMES, 0))
    _deficit: dict[str, int] = field(default_factory=lambda: dict.fromkeys(REGIMES, 0))
    _transitions: list[dict] = field(default_factory=list)

    def observe(self, now: int, regime: str, *, below_minimum: bool) -> None:
        """Assign [previous observation, now) to the previous observed state."""
        if self.through is None:
            self.started = now
        else:
            elapsed = now - self.through
            self._elapsed[self._regime] += elapsed
            if self._below_minimum:
                self._deficit[self._regime] += elapsed
        if regime != self._regime:
            self._transitions.append({"at": now, "regime": regime})
            del self._transitions[:-HISTORY_LIMIT]
        self.through, self._regime, self._below_minimum = now, regime, below_minimum

    def report(self, now: int) -> dict:
        if type(now) is not int or now < 0 or self.through is not None and now < self.through:
            raise ValueError("ventilation report predates its last observation")
        return {
            "from": self.started, "through": self.through,
            "regimes": {regime: {
                "seconds": self._elapsed[regime], "below_minimum_seconds": self._deficit[regime],
            } for regime in REGIMES},
            "transitions": [dict(change) for change in self._transitions],
        }

    def snapshot(self) -> dict:
        return self.report(self.through or 0) | {"below_minimum": self._below_minimum}

    @classmethod
    def restore(cls, state: dict | None, now: int) -> "RegimeHistory":
        if state is None:
            return cls()
        started, through = state["from"], state["through"]
        regimes, transitions = state["regimes"], state["transitions"]
        below_minimum = state["below_minimum"]
        if type(below_minimum) is not bool or not isinstance(transitions, list) or set(regimes) != set(REGIMES):
            raise ValueError("invalid ventilation report")
        elapsed = {key: values["seconds"] for key, values in regimes.items()}
        deficit = {key: values["below_minimum_seconds"] for key, values in regimes.items()}
        for key in REGIMES:
            if type(elapsed[key]) is not int or type(deficit[key]) is not int or not 0 <= deficit[key] <= elapsed[key]:
                raise ValueError("invalid ventilation report duration")
        if started is None and through is None and not transitions and not sum(elapsed.values()) and not below_minimum:
            return cls()
        if (
            type(started) is not int or type(through) is not int or not 0 <= started <= through <= now
            or sum(elapsed.values()) != through - started or not 1 <= len(transitions) <= HISTORY_LIMIT
        ):
            raise ValueError("invalid ventilation report timeline")
        previous = started
        for change in transitions:
            at = change["at"]
            if type(at) is not int or not previous <= at <= through or change["regime"] not in REGIMES:
                raise ValueError("invalid ventilation regime transition")
            previous = at
        return cls(started, through, transitions[-1]["regime"], below_minimum, elapsed, deficit,
                   [dict(change) for change in transitions])
