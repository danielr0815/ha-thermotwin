"""HA transport for the isolated service and the development-only local worker."""
import asyncio
from pathlib import Path
import re
from time import monotonic
from uuid import uuid4

import aiohttp

from .process import run_worker
from .protocol import (
    ComputeError, LIMITS, MAX_CONFIG, MAX_REQUEST, MAX_RESPONSE, PORT, TOKEN, VERSION, decode, encode,
)

CONFIG = "thermotwin_compute.json"
DEVELOPMENT_LOCAL_WORKER = "thermotwin_compute_allow_local_worker"
_PREPARING = "thermotwin_compute_preparing"
_HOST = re.compile(r"(?:(?:local|[0-9a-f]{8})-)?thermotwin-compute\Z")
_ERRORS = frozenset({"cancelled", "time_limit", "compute_busy", "compute_job_failed", "compute_worker_exit",
                     "compute_worker_failed", "compute_unavailable", "compute_unauthorized"})
_PLAN_FIELDS = frozenset({"reason", "model_version", "horizon_s", "first_plan", "actuator_steps",
                         "predicted_room_temperatures", "comfort", "candidates", "energy", "terminal", "solver"})


def _configuration(hass):
    try:
        with Path(hass.config.path(CONFIG)).open("rb") as file:
            data = decode(file.read(MAX_CONFIG + 1), limit=MAX_CONFIG)
    except FileNotFoundError as error:
        if hass.data.get(DEVELOPMENT_LOCAL_WORKER) is True:
            return None
        raise ComputeError("compute_unavailable") from error
    except (OSError, ComputeError) as error:
        raise ComputeError("compute_configuration_invalid") from error
    host, token = data.get("host"), data.get("token")
    if (data.keys() != {"host", "token"} or not isinstance(host, str) or not isinstance(token, str)
            or (host != "127.0.0.1" and not _HOST.fullmatch(host)) or not TOKEN.fullmatch(token)):
        raise ComputeError("compute_configuration_invalid")
    return host, token


def _result(response, operation):
    if type(response.get("version")) is not int or response["version"] != VERSION:
        raise ComputeError("compute_protocol_mismatch")
    if response.keys() == {"version", "error"}:
        error = response["error"]
        raise ComputeError(error if isinstance(error, str) and error in _ERRORS else "compute_job_failed")
    result = response.get("result")
    if response.keys() != {"version", "result"} or not isinstance(result, dict):
        raise ComputeError("compute_invalid_result")
    if operation == "plan" and (result.keys() != _PLAN_FIELDS or not isinstance(result["reason"], str)
                                or len(result["reason"]) > 128
                                or not isinstance(result["actuator_steps"], list)
                                or any(not isinstance(step, dict) for step in result["actuator_steps"])
                                or (result["first_plan"] is not None and (
                                    not isinstance(result["first_plan"], dict)
                                    or not isinstance(result["first_plan"].get("plan_id"), str)))):
        raise ComputeError("compute_invalid_result")
    if operation == "fit" and (result.keys() != {"evidence", "comparisons"}
                               or not isinstance(result["evidence"], dict) or not isinstance(result["comparisons"], list)):
        raise ComputeError("compute_invalid_result")
    return result


async def ensure_available(hass):
    """Check local provisioning before scanning the fit's observation journal."""
    await hass.async_add_executor_job(_configuration, hass)


async def execute(hass, operation, make_snapshot, deadline, cancelled):
    def check_deadline():
        if cancelled.is_set():
            raise ComputeError("cancelled")
        if monotonic() >= deadline:
            raise ComputeError("time_limit")

    def prepare():
        check_deadline()
        option = _configuration(hass)
        check_deadline()
        snapshot = make_snapshot()
        check_deadline()
        payload = encode({"version": VERSION, "operation": operation,
                          "budget_s": LIMITS[operation], "snapshot": snapshot}, limit=MAX_REQUEST)
        return option, payload

    check_deadline()
    slot = "plan" if operation == "plan" else "learning"
    active = hass.data.setdefault(_PREPARING, {})
    if slot in active:
        raise ComputeError("compute_busy")
    future = active[slot] = hass.async_add_executor_job(prepare)

    def finished(preparation):
        if active.get(slot) is preparation:
            active.pop(slot)
        if not preparation.cancelled():
            preparation.exception()

    # An executor cannot interrupt a running snapshot copy. Keep its slot
    # reserved until it actually finishes even if the request times out first.
    future.add_done_callback(finished)
    try:
        while not future.done():
            check_deadline()
            await asyncio.wait((future,), timeout=min(max(deadline - monotonic(), 0), 0.02))
        option, payload = future.result()
    finally:
        if future.done():
            finished(future)
    check_deadline()
    response = (await _remote(hass, option, payload, operation, deadline, cancelled) if option
                else await run_worker(payload, operation, deadline, cancelled))
    return _result(response, operation)


async def _remote(hass, option, payload, operation, deadline, cancelled):
    host, token = option
    budget = deadline - monotonic() - .25
    if budget <= 0:
        raise ComputeError("time_limit")
    url = f"http://{host}:{PORT}/v1/jobs/{uuid4().hex}"
    headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json",
               "X-Compute-Operation": operation, "X-Compute-Budget": str(budget)}

    async def request():
        timeout = aiohttp.ClientTimeout(total=max(0.001, deadline - monotonic()), sock_connect=1)
        async with aiohttp.ClientSession(cookie_jar=aiohttp.DummyCookieJar(), trust_env=False) as session:
            async with session.post(url, data=payload, headers=headers, allow_redirects=False, timeout=timeout) as response:
                if response.status not in {200, 400, 401, 409, 413} or response.content_type != "application/json":
                    raise ComputeError("compute_unavailable")
                content = bytearray()
                async for chunk in response.content.iter_chunked(65536):
                    content.extend(chunk)
                    if len(content) > MAX_RESPONSE:
                        raise ComputeError("compute_message_too_large")
                return decode(content, limit=MAX_RESPONSE)

    task = asyncio.create_task(request())
    received = False
    try:
        while not task.done():
            left = deadline - monotonic()
            if cancelled.is_set():
                raise ComputeError("cancelled")
            if left <= 0:
                raise ComputeError("time_limit")
            await asyncio.wait((task,), timeout=min(left, 0.02))
        response = task.result()
        received = True
        if cancelled.is_set():
            raise ComputeError("cancelled")
        if monotonic() >= deadline:
            raise ComputeError("time_limit")
        return response
    except TimeoutError as error:
        raise ComputeError("time_limit") from error
    except aiohttp.ClientError as error:
        raise ComputeError("compute_unavailable") from error
    finally:
        if not received:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
            # Keep cancellation delivery independent from the response deadline.
            # The worker always has its own wall-clock limit if the service disappears.
            hass.async_create_task(_cancel_remote(url, headers), "Cancel isolated heating computation")


async def _cancel_remote(url, headers):
    try:
        async with aiohttp.ClientSession(cookie_jar=aiohttp.DummyCookieJar(), trust_env=False) as session:
            async with session.delete(url, headers=headers, allow_redirects=False,
                                      timeout=aiohttp.ClientTimeout(total=0.25)):
                pass
    except (aiohttp.ClientError, TimeoutError, RuntimeError):
        pass
