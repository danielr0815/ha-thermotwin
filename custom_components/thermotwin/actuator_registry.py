"""One local lease for a complete virtual manifold, across HA entries and processes."""

from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from .project_data import ProjectBusy, _lock_file


class ActuatorConflict(ValueError):
    """A virtual endpoint is already assigned to another runtime."""


class ActuatorRegistry:
    """Reserve shared endpoint names as one transaction, independent of entry IDs."""

    def __init__(self, storage: Path):
        self.storage = storage

    def claim(self, endpoints):
        if isinstance(endpoints, str):
            raise ValueError("Expected a collection of virtual endpoints")
        names = tuple(endpoints)
        if (not names or any(not isinstance(key, str) or not key or key.strip() != key for key in names)
                or len(set(names)) != len(names)):
            raise ValueError("Invalid virtual endpoint set")
        # A manifold has one indivisible valve bank. A partial overlap with the
        # bank must conflict even when two revisions use different group names.
        keys = {"valve:*" if name.startswith("valve:") else name for name in names}
        stack = ExitStack()
        with stack:
            for name in sorted(keys):
                # Never unlink a locked inode. A fresh process must contend on the same file.
                key = sha256(name.encode()).hexdigest()
                try:
                    stack.enter_context(_lock_file(self.storage / f"thermotwin-virtual-{key}.lock"))
                except ProjectBusy:
                    raise ActuatorConflict("Virtual actuator already assigned") from None
            return VirtualLease(stack.pop_all(), frozenset(names))


class VirtualLease:
    def __init__(self, locks, endpoints):
        self._locks = locks
        self.endpoints = endpoints
        self.instance_key = uuid4().hex

    def close(self):
        self._locks.close()
