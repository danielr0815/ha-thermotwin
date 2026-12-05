"""Validate the existing checkpoint contract outside HA as well as at startup."""

import json
from pathlib import Path

from .const import STORAGE_VERSION
from .learning_history import decode_outbox
from .simulation import Simulation


def _reject_constant(_value):
    raise ValueError("Invalid checkpoint number")


def read_checkpoint(path: Path, key: str) -> dict:
    checkpoint = json.loads(path.read_text(encoding="utf-8"), parse_constant=_reject_constant)
    if (
        not isinstance(checkpoint, dict)
        or type(checkpoint.get("version")) is not int
        or checkpoint["version"] != STORAGE_VERSION
        or checkpoint.get("key") != key
        or type(checkpoint.get("minor_version", 1)) is not int
        or checkpoint.get("minor_version", 1) not in (0, 1)
        or not isinstance(checkpoint.get("data"), dict)
    ):
        raise ValueError("Unsupported heating simulation checkpoint")
    return checkpoint["data"]


def envelope(key: str, data: dict) -> dict:
    return {"version": STORAGE_VERSION, "minor_version": 1, "key": key, "data": data}


def decode_checkpoint(saved: dict, *, restart=True):
    automatic = saved["automatic"]
    if type(automatic) is not bool:
        raise ValueError("Invalid automatic mode")
    simulation = Simulation.from_state(saved["simulation"], restart=restart)
    revision = saved.get("revision", 0)
    if type(revision) is not int or revision < 0:
        raise ValueError("Invalid configuration revision")
    reset_programs = saved.get("reset_programs", {})
    if not isinstance(reset_programs, dict) or not all(
        isinstance(key, str) and isinstance(value, str) for key, value in reset_programs.items()
    ):
        raise ValueError("Invalid program assignments")
    config = simulation.configuration()
    if (set(reset_programs) - {room["id"] for room in config["rooms"]}
            or set(reset_programs.values()) - {program["id"] for program in config["programs"]}):
        raise ValueError("Unknown reset room or program")
    outbox = decode_outbox(saved.get("learning_outbox"))
    return simulation, automatic, revision, reset_programs, outbox


def prepare_restore(saved: dict, source_entry: str, target_entry: str) -> dict:
    simulation, _, _, _, _ = decode_checkpoint(saved)
    control = simulation._local_control
    if control:
        if control.installation != source_entry:
            raise ValueError("Checkpoint belongs to another installation")
        simulation.quiesce()
        if not simulation.confirmed_standstill():
            raise ValueError("Checkpoint cannot reach a confirmed stop")
        if control.sequence.set_operating_state(simulation._seconds, "OBSERVE") != "accepted":
            raise ValueError("Checkpoint cannot enter observation mode")
        control.installation = control.sequence.instance_id = target_entry
    simulation._predictive_lease = None
    prepared = {**saved, "automatic": False, "simulation": simulation.export_state()}
    decode_checkpoint(prepared)
    return prepared
