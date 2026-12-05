"""Run the worker with isolated Python imports and a scrubbed environment."""
import os
from pathlib import Path
import signal
import sys
from time import monotonic

# Isolated mode omits the entrypoint directory and environment-supplied paths.
sys.path.append(str(Path(__file__).resolve().parents[3]))

from custom_components.thermotwin.compute.protocol import (  # noqa: E402
    ComputeError, MAX_REQUEST, MAX_RESPONSE, VERSION, decode, encode, error_message, request_header,
)


def worker(expected_operation, deadline):
    left = deadline - monotonic()
    if left <= 0:
        return
    if hasattr(signal, "setitimer"):
        signal.signal(signal.SIGALRM, signal.SIG_DFL)
        signal.setitimer(signal.ITIMER_REAL, left)
    if sys.platform == "linux":
        import resource

        maximum = 1536 * 1024 * 1024
        current, hard = resource.getrlimit(resource.RLIMIT_AS)
        maximum = min([maximum, *(limit for limit in (current, hard) if limit != resource.RLIM_INFINITY)])
        resource.setrlimit(resource.RLIMIT_AS, (maximum, maximum))
    try:
        request = decode(sys.stdin.buffer.read(MAX_REQUEST + 1), limit=MAX_REQUEST)
        operation, _ = request_header(request)
        if operation != expected_operation:
            raise ComputeError("compute_invalid_job")
        if operation != "plan" and hasattr(os, "nice"):
            os.nice(10)
        from custom_components.thermotwin.compute.operations import execute

        result = execute(operation, request["snapshot"], lambda: deadline - monotonic())
        payload = encode({"version": VERSION, "result": result}, limit=MAX_RESPONSE)
    except (ComputeError, ArithmeticError, AttributeError, KeyError, TypeError, ValueError, RecursionError, MemoryError):
        payload = encode(error_message("compute_job_failed"), limit=MAX_RESPONSE)
    sys.stdout.buffer.write(payload)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "worker":
        worker(sys.argv[2], float(sys.argv[3]))
    elif len(sys.argv) == 2 and sys.argv[1] == "serve":
        from custom_components.thermotwin.compute.server import main

        main()
    else:
        raise SystemExit("expected serve or worker OPERATION DEADLINE")
