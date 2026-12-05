"""Supervise disposable workers with hard termination and reaping."""
import asyncio
from pathlib import Path
import sys
from time import monotonic

from .protocol import ComputeError, MAX_RESPONSE, decode, error_message

_ENTRYPOINT = Path(__file__).with_name("entrypoint.py").resolve()


async def run_worker(payload, operation, deadline, cancelled):
    if cancelled.is_set():
        return error_message("cancelled")
    if monotonic() >= deadline:
        return error_message("time_limit")
    # Shield creation so that a cancellation during fork/exec still reaps the child.
    spawn = asyncio.create_task(asyncio.create_subprocess_exec(
        sys.executable, "-I", "-B", str(_ENTRYPOINT), "worker", operation, str(deadline), env={},
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL,
    ))
    communication = None
    try:
        process = await asyncio.shield(spawn)
        communication = asyncio.create_task(process.communicate(payload))
        while not communication.done():
            left = deadline - monotonic()
            if cancelled.is_set():
                return error_message("cancelled")
            if left <= 0:
                return error_message("time_limit")
            await asyncio.wait((communication,), timeout=min(left, 0.02))
        response, _ = communication.result()
        if cancelled.is_set():
            return error_message("cancelled")
        if monotonic() >= deadline:
            return error_message("time_limit")
        if process.returncode != 0:
            return error_message("compute_worker_exit")
        return decode(response, limit=MAX_RESPONSE)
    except (OSError, ComputeError):
        return error_message("compute_worker_failed")
    finally:
        cleanup = asyncio.create_task(_reap(spawn, communication))
        while not cleanup.done():
            try:
                await asyncio.shield(cleanup)
            except asyncio.CancelledError:
                cancelled.set()
                if cleanup.done():
                    raise
                # The caller may cancel again during shutdown. Reap before propagating it.
                while not cleanup.done():
                    try:
                        await asyncio.shield(cleanup)
                    except asyncio.CancelledError:
                        continue
                raise


async def _reap(spawn, communication):
    try:
        process = await spawn
    except OSError:
        return
    if process.returncode is None:
        try:
            process.kill()
        except ProcessLookupError:
            pass
    if communication is not None:
        await asyncio.gather(communication, return_exceptions=True)
    else:
        await process.communicate()
