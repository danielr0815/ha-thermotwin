"""Single-owner virtual adapter with separate request, receipt and electrical evidence."""

from __future__ import annotations

from collections import deque
from copy import deepcopy
from dataclasses import asdict, dataclass, fields
from typing import Any

from .actuation_profiles import number, seconds

JOURNAL_LIMIT = 1024
PUMP = "pump"


def valve_endpoint(group: str) -> str:
    return f"valve:{group}"


@dataclass(frozen=True)
class Command:
    command_id: str
    generation: int
    valid_until: int
    target_state: float


@dataclass
class _Channel:
    electrical_state: float | None
    ack_delay_s: int
    electrical_delay_s: int
    command_requested: Command | None = None
    command_acknowledged: Command | None = None
    electrical_observed_for: str | None = None
    attempts: int = 0
    next_attempt_at: int | None = None
    acknowledge_at: int | None = None
    electrical_at: int | None = None
    failure: bool = False
    completed: bool = False
    drop_ack: bool = False
    drop_electrical: bool = False
    reject_attempts: int = 0
    effect: float | None = None
    effect_changed_at: int = 0


class VirtualActuatorAdapter:
    """Apply binary valve targets and pump duty to in-memory channels."""

    def __init__(self) -> None:
        self.generation = 1
        self.channels: dict[str, _Channel] = {}
        self.journal: deque[dict[str, Any]] = deque(maxlen=JOURNAL_LIMIT)
        self._owner: object | None = None
        self._commands: dict[str, int] = {}
        self._last_now = 0

    def claim(self, owner: object) -> bool:
        if self._owner is None:
            self._owner = owner
        return self._owner is owner

    def log(self, now: int, event: str, **details: Any) -> None:
        self.journal.append({"at": now, "event": event, "generation": self.generation, **details})

    def add(
        self, endpoint: str, initial: float, ack_delay_s: int, electrical_delay_s: int, now: int
    ) -> None:
        if endpoint in self.channels:
            channel = self.channels[endpoint]
            channel.ack_delay_s = ack_delay_s
            channel.electrical_delay_s = electrical_delay_s
        else:
            self.channels[endpoint] = _Channel(
                initial, ack_delay_s, electrical_delay_s, effect=initial, effect_changed_at=now
            )

    def advance_generation(self, now: int, owner: object) -> None:
        if not self.claim(owner):
            return
        self.generation += 1
        self._commands.clear()
        for channel in self.channels.values():
            channel.next_attempt_at = channel.acknowledge_at = channel.electrical_at = None
            channel.failure = False
        self.log(now, "generation_changed")

    def request(self, now: int, owner: object, endpoint: str, command: Command) -> str:
        if not self.claim(owner):
            return "owner_conflict"
        if command.generation != self.generation:
            return "stale_generation"
        seconds(now, "now")
        if now < self._last_now:
            raise ValueError("adapter clock cannot move backwards")
        seconds(command.valid_until, "valid_until")
        number(command.target_state, "target_state", 0, 100)
        if endpoint != PUMP and command.target_state not in (0, 100):
            raise ValueError("valve targets must be binary")
        if not command.command_id:
            raise ValueError("command_id is required")
        if now > command.valid_until:
            return "expired"
        self._commands = {key: expiry for key, expiry in self._commands.items() if expiry >= now}
        if command.command_id in self._commands:
            return "duplicate"
        if len(self._commands) >= JOURNAL_LIMIT:
            return "command_limit"
        self._commands[command.command_id] = command.valid_until
        channel = self.channels[endpoint]
        channel.command_requested = command
        channel.attempts = 0
        channel.next_attempt_at = now
        channel.electrical_at = channel.acknowledge_at = None
        channel.failure = False
        channel.completed = False
        self.log(now, "command_requested", endpoint=endpoint, **asdict(command))
        self._advance_channel(now, endpoint, channel)
        return "accepted"

    def _effect(self, now: int, endpoint: str, channel: _Channel, value: float) -> None:
        if channel.effect != value:
            channel.effect = value
            channel.effect_changed_at = now
            self.log(now, "electrical_effect", endpoint=endpoint, value=value)

    def acknowledge(self, now: int, endpoint: str, command_id: str, generation: int) -> bool:
        channel = self.channels[endpoint]
        command = channel.command_requested
        if (
            command is None or command.command_id != command_id or command.generation != generation
            or generation != self.generation or now > command.valid_until or now < self._last_now
        ):
            self.log(now, "late_ack_ignored", endpoint=endpoint, command_id=command_id, reply_generation=generation)
            return False
        if channel.command_acknowledged != command:
            channel.command_acknowledged = command
            self.log(now, "command_acknowledged", endpoint=endpoint, **asdict(command))
        return True

    def _advance_channel(self, now: int, endpoint: str, channel: _Channel) -> None:
        command = channel.command_requested
        if command is None or command.generation != self.generation or channel.failure or channel.completed:
            return

        if channel.next_attempt_at is not None and channel.next_attempt_at <= now <= command.valid_until:
            channel.attempts += 1
            self.log(now, "command_attempt", endpoint=endpoint, command_id=command.command_id, attempt=channel.attempts)
            if channel.reject_attempts:
                channel.reject_attempts -= 1
            else:
                if not channel.drop_ack and channel.acknowledge_at is None and channel.command_acknowledged != command:
                    channel.acknowledge_at = now + channel.ack_delay_s
                if channel.electrical_at is None and (
                    channel.attempts == 1 or channel.electrical_state != command.target_state
                ):
                    channel.electrical_at = now + channel.electrical_delay_s
            interval = max(1, (command.valid_until - now + 1) // (4 - channel.attempts))
            channel.next_attempt_at = now + interval if channel.attempts < 3 else None
        if channel.acknowledge_at is not None and channel.acknowledge_at <= now <= command.valid_until:
            self.acknowledge(now, endpoint, command.command_id, command.generation)
            channel.acknowledge_at = None
        if channel.electrical_at is not None and channel.electrical_at <= now <= command.valid_until:
            self._effect(now, endpoint, channel, command.target_state)
            if channel.drop_electrical:
                channel.electrical_state = None
                channel.electrical_observed_for = None
            else:
                channel.electrical_state = command.target_state
                channel.electrical_observed_for = command.command_id
                self.log(now, "electrical_state", endpoint=endpoint, value=command.target_state,
                         command_id=command.command_id)
            channel.electrical_at = None

        if channel.command_acknowledged == command and channel.electrical_observed_for == command.command_id:
            channel.next_attempt_at = None
            channel.completed = True
        elif now >= command.valid_until:
            channel.next_attempt_at = channel.acknowledge_at = channel.electrical_at = None
            channel.failure = True
            self.log(now, "command_evidence_missing", endpoint=endpoint, command_id=command.command_id)

    def tick(self, now: int) -> None:
        if now < self._last_now:
            raise ValueError("adapter clock cannot move backwards")
        self._last_now = now
        for endpoint, channel in self.channels.items():
            self._advance_channel(now, endpoint, channel)

    def inject(
        self, endpoint: str, *, drop_ack: bool | None = None, drop_electrical: bool | None = None,
        reject_attempts: int | None = None,
    ) -> None:
        channel = self.channels[endpoint]
        if drop_ack is not None:
            channel.drop_ack = drop_ack
        if drop_electrical is not None:
            channel.drop_electrical = drop_electrical
        if reject_attempts is not None:
            seconds(reject_attempts, "reject_attempts")
            channel.reject_attempts = reject_attempts

    def observe(self, now: int, endpoint: str, value: float) -> bool:
        number(value, "electrical_state", 0, 100)
        if endpoint != PUMP and value not in (0, 100):
            raise ValueError("valve electrical states must be binary")
        channel = self.channels[endpoint]
        previous = channel.effect
        channel.electrical_state = value
        self._effect(now, endpoint, channel, value)
        command = channel.command_requested
        expected = command.target_state if command is not None else previous
        if value != expected:
            channel.electrical_observed_for = None
        self.log(now, "external_change", endpoint=endpoint, electrical_state=value, expected=expected)
        return value != expected

    def watchdog_cut(self, now: int, owner: object) -> None:
        """Model the independent virtual cut-out without creating a local command."""
        if not self.claim(owner):
            return
        channel = self.channels[PUMP]
        self._effect(now, PUMP, channel, 0)
        channel.electrical_state = 0 if not channel.drop_electrical else None
        channel.command_requested = channel.command_acknowledged = None
        channel.electrical_observed_for = None
        self.log(now, "watchdog_cut", endpoint=PUMP, electrical_state=channel.electrical_state)

    def serialize(self) -> dict[str, Any]:
        return {
            "generation": self.generation,
            "channels": {key: asdict(channel) for key, channel in self.channels.items()},
            "journal": deepcopy(list(self.journal)),
            "commands": dict(self._commands),
            "last_now": self._last_now,
        }

    @classmethod
    def restore(cls, payload: dict[str, Any]) -> VirtualActuatorAdapter:
        result = cls()
        result.generation = payload["generation"]
        result._last_now = payload["last_now"]
        result._commands = dict(payload["commands"])
        for endpoint, data in payload["channels"].items():
            channel = {field.name: data[field.name] for field in fields(_Channel) if field.name in data}
            for key in ("command_requested", "command_acknowledged"):
                if channel.get(key) is not None:
                    channel[key] = Command(**channel[key])
            result.channels[endpoint] = _Channel(**channel)
        result.journal.extend(dict(event) for event in payload["journal"])
        return result
