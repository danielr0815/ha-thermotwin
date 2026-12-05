"""Debounced, persistent ventilation episodes for one physical room."""

from dataclasses import asdict, dataclass, field

from .fallback_reporting import HISTORY_LIMIT

DEFAULT_CONTACT = "default"
DEFAULT_GRACE_SECONDS = 1200
DEFAULT_RECOVERY_SECONDS = 7200
OPEN_DEBOUNCE_SECONDS = 10
CLOSE_DEBOUNCE_SECONDS = 30


@dataclass
class _Contact:
    raw: bool | None = False
    stable: bool | None = False
    changed_at: int = 0
    opening_grace_s: int | None = None

    def advance(self, now: int) -> bool:
        """Return whether a known opening became stable."""
        if self.raw is False and now >= self.changed_at + CLOSE_DEBOUNCE_SECONDS:
            self.stable = False
        if self.raw is True and self.stable is False and now >= self.changed_at + OPEN_DEBOUNCE_SECONDS:
            self.stable = True
            return True
        return False


@dataclass
class WindowState:
    """Track an episode from the first confirmed opening through the final close."""

    opened_at: int = -1
    grace_s: int | None = None
    long: bool = False
    episode_id: int = 0
    closed_at: int = -1
    recovery_until: int = 0
    history_uncertain: bool = False
    _contacts: dict[str, _Contact] = field(default_factory=lambda: {DEFAULT_CONTACT: _Contact()})
    _edges: list[dict] = field(default_factory=list)

    @property
    def is_open(self) -> bool:
        return any(contact.raw is True for contact in self._contacts.values())

    @property
    def has_unknown_contact(self) -> bool:
        return any(contact.stable is None for contact in self._contacts.values())

    @property
    def reference_active(self) -> bool:
        """Use the reference during pending, confirmed or uncertain ventilation."""
        return self.opened_at >= 0 or self.is_open or self.has_unknown_contact

    def contact_state(self, contact_id: str) -> bool | None:
        return self._contacts[contact_id].raw

    def contact_edges(self) -> list[dict]:
        return [dict(edge) for edge in self._edges]

    def set_contact(
        self, contact_id: str, is_open: bool | None, now: int, *,
        grace_s: int = DEFAULT_GRACE_SECONDS, recovery_s: int = DEFAULT_RECOVERY_SECONDS,
    ) -> None:
        """Record a simulated edge or a contact whose reading became unavailable."""
        if (not isinstance(contact_id, str) or not contact_id
            or (is_open is not None and type(is_open) is not bool)
            or type(grace_s) is not int or grace_s < 1):
            raise ValueError("invalid contact or window grace")
        self.advance(now, recovery_s=recovery_s)
        contact = self._contacts.setdefault(contact_id, _Contact())
        if is_open is contact.raw:
            return

        contact.raw = is_open
        contact.changed_at = now
        contact.opening_grace_s = grace_s if is_open is True and contact.stable is False else None
        self._edges.append({"at": now, "contact_id": contact_id, "is_open": is_open})
        del self._edges[:-HISTORY_LIMIT]
        if is_open is None:
            contact.stable = None
            if self.opened_at >= 0 and not any(item.stable is True for item in self._contacts.values()):
                self.history_uncertain = True
        self.advance(now, recovery_s=recovery_s)

    def advance(self, now: int, *, recovery_s: int = DEFAULT_RECOVERY_SECONDS) -> None:
        if type(now) is not int or now < 0 or type(recovery_s) is not int or recovery_s < 1:
            raise ValueError("invalid window clock or recovery duration")
        first_opening = None
        stable_open = open_after_debounce = unknown = False
        for contact in self._contacts.values():
            if now < contact.changed_at:
                raise ValueError("window clock predates the last contact edge")
            if contact.advance(now) and (first_opening is None or contact.changed_at < first_opening.changed_at):
                first_opening = contact
            stable_open |= contact.stable is True
            open_after_debounce |= contact.stable is True and contact.raw is True
            unknown |= contact.stable is None

        if first_opening is not None and self.opened_at < 0:
            self.opened_at = first_opening.changed_at
            self.grace_s = first_opening.opening_grace_s
            self.episode_id += 1
        if self.opened_at < 0:
            return
        if not stable_open and unknown:
            self.history_uncertain = True
        if not stable_open and not unknown and not self.is_open:
            self.closed_at = max(contact.changed_at for contact in self._contacts.values())
            self.recovery_until = self.closed_at + CLOSE_DEBOUNCE_SECONDS + recovery_s
            self.opened_at = -1
            self.grace_s = None
            self.long = self.history_uncertain = False
        elif open_after_debounce and not self.history_uncertain and now - self.opened_at > self.grace_s:
            self.long = True

    def mode(self, now: int) -> str:
        if self.history_uncertain:
            return "unknown"
        if self.opened_at >= 0:
            return "long" if self.long else "short"
        if self.has_unknown_contact:
            return "unknown"
        if self.is_open:
            return "opening"
        return "recovery" if now < self.recovery_until else "closed"

    def snapshot(self) -> dict:
        state = asdict(self)
        state["contacts"] = state.pop("_contacts")
        state["contact_edges"] = state.pop("_edges")
        return state

    @classmethod
    def restore(cls, state: dict, *, now: int) -> "WindowState":
        state = dict(state)
        contacts = state.pop("contacts")
        edges = state.pop("contact_edges", [])
        if not isinstance(contacts, dict) or not contacts:
            raise ValueError("invalid saved contacts")
        for contact_id, values in contacts.items():
            _validate_contact(contact_id, values, now)

        if not isinstance(edges, list) or len(edges) > HISTORY_LIMIT:
            raise ValueError("invalid saved contact history")
        previous = 0
        for edge in edges:
            at, state_open = edge["at"], edge["is_open"]
            if (
                type(at) is not int or not previous <= at <= now or edge["contact_id"] not in contacts
                or (state_open is not None and type(state_open) is not bool)
            ):
                raise ValueError("invalid saved contact edge")
            previous = at
        window = cls(**state, _contacts={key: _Contact(**values) for key, values in contacts.items()},
                     _edges=[dict(edge) for edge in edges])
        if (
            type(window.opened_at) is not int or not -1 <= window.opened_at <= now
            or type(window.closed_at) is not int or not -1 <= window.closed_at <= now
            or type(window.episode_id) is not int or window.episode_id < 0
            or type(window.recovery_until) is not int or window.recovery_until < 0
            or type(window.long) is not bool or type(window.history_uncertain) is not bool
        ):
            raise ValueError("invalid saved ventilation episode")
        if window.opened_at >= 0:
            if type(window.grace_s) is not int or window.grace_s < 1 or window.episode_id < 1:
                raise ValueError("missing saved episode grace")
        elif window.grace_s is not None or window.long or window.history_uncertain:
            raise ValueError("missing saved episode timestamp")
        return window

    @classmethod
    def from_legacy(cls, state: dict, *, now: int) -> "WindowState":
        raw, confirmed = state["is_open"], state["confirmed"]
        opened_at = state["opened_at"]
        contact = _Contact(
            raw, confirmed, state["changed_at"],
            DEFAULT_GRACE_SECONDS if raw and not confirmed else None,
        )
        window = cls(
            opened_at=opened_at if confirmed else -1,
            grace_s=DEFAULT_GRACE_SECONDS if confirmed else None,
            long=state["long"],
            episode_id=int(confirmed or bool(state["recovery_until"])),
            recovery_until=state["recovery_until"],
            _contacts={DEFAULT_CONTACT: contact},
        )
        return cls.restore(window.snapshot(), now=now)


def _validate_contact(contact_id: str, state: dict, now: int) -> None:
    if not isinstance(contact_id, str) or not contact_id:
        raise ValueError("invalid saved contact identifier")
    raw, stable = state["raw"], state["stable"]
    if any(value is not None and type(value) is not bool for value in (raw, stable)):
        raise ValueError("invalid saved contact state")
    changed_at = state["changed_at"]
    grace_s = state["opening_grace_s"]
    if type(changed_at) is not int or not 0 <= changed_at <= now:
        raise ValueError("invalid saved contact timestamp")
    if raw is True and stable is False:
        if type(grace_s) is not int or grace_s < 1:
            raise ValueError("missing saved opening grace")
    elif grace_s is not None and (raw is not True or stable is not True or type(grace_s) is not int or grace_s < 1):
        raise ValueError("invalid saved opening grace")
