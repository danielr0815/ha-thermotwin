"""Version, transport bounds and shared request validation."""
import json
from math import isfinite
import re

VERSION = 1
MAX_REQUEST = 24 * 1024 * 1024
MAX_RESPONSE = 4 * 1024 * 1024
MAX_CONFIG = 4096
PORT = 8766
LIMITS = {"plan": 20.0, "fit": 180.0, "reference": 180.0}
TOKEN = re.compile(r"[A-Za-z0-9_-]{43,128}\Z")
JOB_PATH = re.compile(r"/v1/jobs/([a-f0-9]{32})\Z")


class ComputeError(ValueError):
    """The job could not produce a usable result."""


def _json_default(value):
    from datetime import datetime

    if isinstance(value, datetime):
        return value.isoformat()
    raise TypeError("unsupported snapshot value")


def encode(data, *, limit):
    payload = json.dumps(data, allow_nan=False, separators=(",", ":"), default=_json_default).encode()
    if len(payload) > limit:
        raise ComputeError("compute_message_too_large")
    return payload


def _reject_constant(_value):
    raise ComputeError("compute_invalid_json")


def decode(payload, *, limit):
    if len(payload) > limit:
        raise ComputeError("compute_message_too_large")
    try:
        value = json.loads(payload, parse_constant=_reject_constant)
    except (ValueError, RecursionError) as error:
        raise ComputeError("compute_invalid_json") from error
    if not isinstance(value, dict):
        raise ComputeError("compute_invalid_message")
    return value


def valid_budget(operation, budget):
    return (isinstance(operation, str) and operation in LIMITS and type(budget) in (int, float)
            and isfinite(budget) and 0 < budget <= LIMITS[operation])


def request_header(data):
    if data.keys() != {"version", "operation", "budget_s", "snapshot"} or type(data["version"]) is not int or data["version"] != VERSION:
        raise ComputeError("compute_protocol_mismatch")
    operation, budget = data["operation"], data["budget_s"]
    if not valid_budget(operation, budget) or not isinstance(data["snapshot"], dict):
        raise ComputeError("compute_invalid_job")
    return operation, budget


def error_message(reason):
    return {"version": VERSION, "error": reason}
