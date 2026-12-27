"""Private project paths and the exclusive lease shared with offline maintenance."""

from __future__ import annotations

import asyncio
import fcntl
import json
import os
import re
import shutil
import stat
from collections import deque
from contextlib import contextmanager, suppress
from dataclasses import asdict, dataclass
from datetime import timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile

from .const import DOMAIN
from .observe_store import instant

OBSERVE_JOURNALS = ("observe.sqlite3", "forecasts.sqlite3", "meters.sqlite3")
DATABASES = (*OBSERVE_JOURNALS, "model_forecasts.sqlite3")
SIDECARS = ("-journal", "-wal", "-shm")
OBSERVE_RESTORE_MARKER = "observe-project.json"
OBSERVE_RESTORE_METADATA = {"version": 1, "mode": "observe"}


class ProjectBusy(ValueError):
    """The project's data files are owned by another operation."""


async def project_job(hass, function, *args):
    """Keep the caller's lock until storage I/O stops, including after cancellation."""
    future = hass.async_add_executor_job(function, *args)
    try:
        return await asyncio.shield(future)
    except asyncio.CancelledError:
        while not future.done():
            try:
                await asyncio.shield(future)
            except asyncio.CancelledError:
                continue
            except Exception:
                break
        if not future.cancelled():
            future.exception()
        raise


@dataclass(frozen=True)
class Retention:
    raw_days: int = 365
    decision_days: int = 90
    quality_days: int = 730

    def __post_init__(self):
        if any(type(days) is not int or not 1 <= days <= 3650 for days in asdict(self).values()):
            raise ValueError("Retention days must be integers between 1 and 3650")

    @classmethod
    def from_dict(cls, settings):
        if not isinstance(settings, dict) or settings.keys() != asdict(cls()).keys():
            raise ValueError("Invalid retention policy")
        return cls(**settings)


def sync_directory(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def atomic_json(path: Path, payload: dict) -> None:
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            json.dump(payload, handle, allow_nan=False)
            handle.flush()
            os.fsync(handle.fileno())
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    sync_directory(path.parent)


def ensure_regular(path: Path) -> bool:
    """Distinguish a missing optional file from an unexpected entry at its path."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("Unexpected project file type")
    return True


def ensure_directory(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if not stat.S_ISDIR(info.st_mode):
        raise ValueError("Unexpected project directory type")
    return True


def _lock_file(path: Path):
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    lease = os.fdopen(fd, "rb")
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("Invalid heating project lock")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lease.close()
        raise ProjectBusy("Stop Home Assistant before offline heating project maintenance") from None
    except BaseException:
        lease.close()
        raise
    return lease


class ProjectData:
    """Resolve current and historical layouts without opening HA's storage or recorder."""

    def __init__(self, storage: Path, entry_id: str):
        if not isinstance(entry_id, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", entry_id):
            raise ValueError("Invalid heating entry ID")
        self.storage = storage
        self.entry_id = entry_id
        self.key = f"{DOMAIN}.{entry_id}"
        self.directory = storage / f"{DOMAIN}_project_{entry_id}"
        self.legacy_observations = storage / f"{DOMAIN}_observe_{entry_id}"
        self.legacy_checkpoint = storage / self.key
        self._active_restored = None

    def acquire(self, *, active=False, observe_only=None):
        """Keep the returned file open until the last writer has drained."""
        self.storage.mkdir(mode=0o700, parents=True, exist_ok=True)
        lease = _lock_file(self.storage / f"{self.key}.operation-lock")
        try:
            if active:
                self._active_restored = ensure_directory(self.directory)
                paths = self.project_files()
                if self._active_restored:
                    has_checkpoint = ensure_regular(paths["checkpoint.json"])
                    observe_restore = self.is_observe_restore()
                    if has_checkpoint == observe_restore:
                        raise ValueError("Restored heating project has inconsistent mode or checkpoint")
                    if observe_restore and observe_only is False:
                        raise ValueError("Restored OBSERVE project requires an OBSERVE config entry")
                    if observe_restore and any(not ensure_regular(paths[name]) for name in OBSERVE_JOURNALS):
                        raise ValueError("Restored OBSERVE journals are incomplete")
                for path in (*paths.values(), self.checkpoint):
                    ensure_regular(path)
                if observe_only is False and not self._active_restored:
                    if not ensure_regular(self.legacy_simulation_marker):
                        atomic_json(self.legacy_simulation_marker, {"version": 1, "mode": "simulation"})
        except BaseException:
            lease.close()
            raise
        return lease

    @contextmanager
    def offline(self):
        """Exclude HA Core including releases predating the project-specific lease."""
        self.storage.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with _lock_file(self.storage.parent / ".ha_run.lock"), self.acquire():
            yield

    def _restored(self) -> bool:
        if self._active_restored is not None:
            return self._active_restored
        return ensure_directory(self.directory)

    def is_observe_restore(self) -> bool:
        marker = self.directory / OBSERVE_RESTORE_MARKER
        if not self._restored() or not ensure_regular(marker):
            return False
        if marker.stat().st_size > 256:
            raise ValueError("Invalid restored OBSERVE project marker")
        data = json.loads(marker.read_text(encoding="utf-8"))
        if data != OBSERVE_RESTORE_METADATA or type(data["version"]) is not int:
            raise ValueError("Invalid restored OBSERVE project marker")
        return True

    @property
    def observations(self) -> Path:
        return self.directory / "observe" if self._restored() else self.legacy_observations

    @property
    def checkpoint(self) -> Path:
        return self.directory / self.key if self._restored() else self.legacy_checkpoint

    @property
    def trip(self) -> Path:
        return self.checkpoint.with_suffix(".trip-" + self.entry_id)

    @property
    def learning(self) -> Path:
        return self.checkpoint.with_suffix(".learning-" + self.entry_id + ".sqlite3")

    @property
    def retention(self) -> Path:
        return self.checkpoint.with_name(self.key + ".retention")

    @property
    def pending_checkpoint(self) -> Path:
        return self.checkpoint.with_name(self.key + ".plan-pending")

    @property
    def legacy_simulation_marker(self) -> Path:
        return self.legacy_checkpoint.with_name(self.key + ".simulation")

    def require_observe_candidate(self) -> None:
        if self._restored() and not self.is_observe_restore():
            raise ValueError("Restored heating project checkpoint is missing")
        files = (self.checkpoint, self.trip, self.pending_checkpoint, *_database_files(self.learning),
                 *_database_files(self.observations / "model_forecasts.sqlite3"), self.legacy_simulation_marker)
        if any(ensure_regular(path) for path in files):
            raise ValueError("Heating project has simulation state and requires a valid checkpoint")

    def policy(self) -> Retention:
        if not ensure_regular(self.retention):
            return Retention()
        return Retention.from_dict(json.loads(self.retention.read_text(encoding="utf-8")))

    def set_policy(self, request: dict, *, trim_checkpoints=None) -> Retention:
        if not isinstance(request, dict) or request.keys() != {"expected", "retention", "confirm_reduction"}:
            raise ValueError("Invalid retention change")
        expected = Retention.from_dict(request["expected"])
        policy = Retention.from_dict(request["retention"])
        current = self.policy()
        if current != expected:
            raise ValueError("The retention settings have changed")
        if type(request["confirm_reduction"]) is not bool:
            raise ValueError("Invalid retention confirmation")
        if not request["confirm_reduction"] and any(
            days < getattr(current, name) for name, days in asdict(policy).items()
        ):
            raise ValueError("Shortening retention requires confirmation")
        if policy != current:
            if trim_checkpoints and policy.decision_days < current.decision_days:
                trim_checkpoints(policy)
            atomic_json(self.retention, asdict(policy))
        return policy

    def project_files(self) -> dict[str, Path]:
        ensure_directory(self.observations)
        return {
            "checkpoint.json": self.trip if ensure_regular(self.trip) else self.checkpoint,
            "retention.json": self.retention,
            "learning.sqlite3": self.learning,
            **{name: self.observations / name for name in DATABASES},
        }

    def legacy_files(self):
        base = self.legacy_checkpoint
        return (base, base.with_suffix(".trip-" + self.entry_id), base.with_name(self.key + ".plan-pending"),
                base.with_name(self.key + ".retention"), self.legacy_simulation_marker,
                *_database_files(base.with_suffix(".learning-" + self.entry_id + ".sqlite3")))

    def fresh(self) -> bool:
        return not any(path.exists() or path.is_symlink() for path in
                       (self.directory, self.legacy_observations, *self.legacy_files()))

    def status(self) -> dict:
        size = 0
        paths = {path for path in self.project_files().values()}
        paths.add(self.checkpoint)  # A separate trip checkpoint can coexist.
        if self._restored():
            paths.add(self.directory / OBSERVE_RESTORE_MARKER)
        else:
            paths.add(self.legacy_simulation_marker)
        for path in paths:
            files = _database_files(path) if path.suffix == ".sqlite3" else (path,)
            for file in files:
                with suppress(FileNotFoundError):
                    if ensure_regular(file):
                        size += file.stat().st_size
        return {"bytes": size, "free_bytes": shutil.disk_usage(self.storage).free,
                "retention": asdict(self.policy())}

    def delete(self, confirmation: str) -> None:
        """Remove only these named project artifacts, under the exclusive lease."""
        if confirmation != self.entry_id:
            raise ValueError("Confirm deletion with the exact heating entry ID")
        with self.offline():
            if ensure_directory(self.directory):
                _remove_project_directory(
                    self.directory, self.directory / "observe",
                    (self.checkpoint, self.trip, self.retention, *_database_files(self.learning),
                     self.pending_checkpoint, self.directory / OBSERVE_RESTORE_MARKER),
                )
            if ensure_directory(self.legacy_observations):
                _remove_project_directory(self.legacy_observations, self.legacy_observations)
            for path in self.legacy_files():
                if ensure_regular(path):
                    path.unlink()
            sync_directory(self.storage)


def _database_files(path: Path) -> tuple[Path, ...]:
    return (path, *(path.with_name(path.name + suffix) for suffix in SIDECARS))


def _remove_project_directory(root: Path, observations: Path, root_files=()) -> None:
    """Never recurse through storage or remove files outside the project allowlist."""
    files = [path for name in DATABASES for path in _database_files(observations / name)]
    if not ensure_directory(observations) and observations != root:
        files = []
    observed = set(observations.iterdir()) if observations.exists() else set()
    allowed_observed = set(files)
    allowed_root = {*root_files, observations} if root != observations else allowed_observed
    if observed - allowed_observed or set(root.iterdir()) - allowed_root:
        raise ValueError("Unexpected files in the project directory")
    for path in (*files, *root_files):
        ensure_regular(path)
    for path in (*files, *root_files):
        path.unlink(missing_ok=True)
    if observations != root:
        with suppress(FileNotFoundError):
            observations.rmdir()
    root.rmdir()


def trim_decisions(state: dict, policy: Retention) -> None:
    """Age diagnostic decision journals against the same virtual clock as their rows."""
    now = instant(state["epoch_utc"]) + timedelta(seconds=state["seconds"])
    cutoff = now - timedelta(days=policy.decision_days)

    def trim(parent, name):
        if name in parent:
            parent[name] = [row for row in parent[name] if instant(row["at"]) >= cutoff]

    trim(state, "operator_audit")
    trim(state.get("planning", {}), "audit")
    model = state.get("model_lab") or {}
    trim(model.get("trial") or {}, "journal")
    learning = model.get("learning") or {}
    trim(learning.get("registry") or {}, "decisions")
    adapter = state.get("local_control", {}).get("sequence", {}).get("adapter", {})
    if "journal" in adapter:
        after = state["seconds"] - policy.decision_days * 86400
        adapter["journal"] = [row for row in adapter["journal"] if row["at"] >= after]


def trim_live_decisions(simulation, policy: Retention) -> bool:
    """Drop aged evidence without mutating control state or model provenance."""
    cutoff = simulation._now - timedelta(days=policy.decision_days)
    journals = [(simulation, "_audit")]
    if simulation._planning:
        journals.append((simulation._planning, "audit"))
    if simulation._model_lab:
        lab = simulation._model_lab
        journals.append((lab.trial, "journal"))
        if lab.learning:
            journals.append((lab.learning.registry, "_decisions"))
    changed = False
    for owner, name in journals:
        journal = getattr(owner, name)
        retained = type(journal)(row for row in journal if instant(row["at"]) >= cutoff)
        if len(journal) != len(retained):
            setattr(owner, name, retained)
            changed = True
    if control := simulation._local_control:
        adapter = control.sequence.adapter
        after = simulation._seconds - policy.decision_days * 86400
        retained = deque((row for row in adapter.journal if row["at"] >= after), maxlen=adapter.journal.maxlen)
        if len(retained) != len(adapter.journal):
            adapter.journal = retained
            changed = True
    return changed
