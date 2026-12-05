"""Serve the compute workers on the private HA OS or container network."""
import asyncio
from collections import deque
from hmac import compare_digest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import signal
from socket import SHUT_RDWR
from threading import BoundedSemaphore, Event, Lock, Thread, Timer
from time import monotonic

from .process import run_worker
from .protocol import (
    ComputeError, JOB_PATH, MAX_CONFIG, MAX_REQUEST, MAX_RESPONSE, PORT, TOKEN, VERSION,
    decode, encode, error_message, valid_budget,
)


class ComputeServer(ThreadingHTTPServer):
    daemon_threads = False
    request_queue_size = 8
    allow_reuse_address = True

    def __init__(self, address, token):
        if not isinstance(token, str) or not TOKEN.fullmatch(token):
            raise ValueError("a 43–128 character base64url compute token is required")
        self.token = ("Bearer " + token).encode("ascii")
        self.slots = BoundedSemaphore(6)
        self.jobs = {}
        self.cancelled_ids = deque(maxlen=128)
        self.limits = {name.replace(".", "_"): _cgroup_value(name) for name in ("cpu.max", "memory.max")}
        self.lock = Lock()
        self.stopping = False
        super().__init__(address, ComputeHandler)

    def process_request(self, request, address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            request.settimeout(4.0)
            super().process_request(request, address)
        except Exception:
            self.slots.release()
            raise

    def process_request_thread(self, request, address):
        try:
            super().process_request_thread(request, address)
        finally:
            self.slots.release()

    def run_job(self, job_id, payload, kind, deadline):
        slot = "plan" if kind == "plan" else "learning"
        with self.lock:
            if job_id in self.cancelled_ids:
                return 200, error_message("cancelled")
            if self.stopping or job_id in self.jobs or any(item[0] == slot for item in self.jobs.values()):
                return 409, error_message("compute_busy")
            cancelled = Event()
            self.jobs[job_id] = (slot, cancelled, kind)
        try:
            result = asyncio.run(run_worker(payload, kind, deadline, cancelled))
            return 200, result
        finally:
            with self.lock:
                self.jobs.pop(job_id)

    def stop(self):
        with self.lock:
            self.stopping = True
            for _, cancelled, _ in self.jobs.values():
                cancelled.set()
        self.shutdown()


class ComputeHandler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.header_deadline = Timer(4, self._stop_header_read)
        self.header_deadline.daemon = True
        self.header_deadline.start()

    def _stop_header_read(self):
        try:
            self.connection.shutdown(SHUT_RDWR)
        except OSError:
            pass

    def parse_request(self):
        try:
            return super().parse_request()
        finally:
            self.header_deadline.cancel()

    def finish(self):
        self.header_deadline.cancel()
        super().finish()

    def log_message(self, _format, *_args):
        # Request path, credentials and snapshot contents are private.
        pass

    def _reply(self, status, data):
        if data.get("version") is None:
            data = {"version": VERSION} | data
        body = encode(data, limit=MAX_RESPONSE)
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(body)
        except OSError:
            pass

    def _authorize(self):
        headers = self.headers.get_all("Authorization") or []
        if len(headers) != 1 or not compare_digest(headers[0].encode("latin-1"), self.server.token):
            self._reply(401, error_message("compute_unauthorized"))
            return False
        return True

    def _job_id(self):
        route = JOB_PATH.fullmatch(self.path)
        if route is None:
            self._reply(404, error_message("compute_unknown_route"))
            return None
        return route[1]

    def do_GET(self):
        if not self._authorize():
            return
        if self.path != "/v1/health":
            self._reply(404, error_message("compute_unknown_route"))
            return
        with self.server.lock:
            running = {job_id: kind for job_id, (_, _, kind) in self.server.jobs.items()}
        self._reply(200, {"running": running, "limits": self.server.limits})

    def do_DELETE(self):
        if not self._authorize() or not (job_id := self._job_id()):
            return
        with self.server.lock:
            job = self.server.jobs.get(job_id)
            self.server.cancelled_ids.append(job_id)
            if job:
                job[1].set()
        self._reply(200, {"cancelled": bool(job)})

    def do_POST(self):
        started = monotonic()
        if not self._authorize() or not (job_id := self._job_id()):
            return
        lengths = self.headers.get_all("Content-Length") or []
        if (len(lengths) != 1 or not lengths[0].isascii() or not lengths[0].isdigit() or len(lengths[0]) > 9
                or self.headers.get("Transfer-Encoding") or self.headers.get_content_type() != "application/json"):
            self._reply(400, error_message("compute_invalid_body"))
            return
        size = int(lengths[0])
        if not 0 < size <= MAX_REQUEST:
            self._reply(413, error_message("compute_message_too_large"))
            return
        operation = self.headers.get("X-Compute-Operation", "")
        raw_budget = self.headers.get("X-Compute-Budget", "")
        try:
            budget = float(raw_budget) if len(raw_budget) <= 32 else 0
        except ValueError:
            budget = 0
        if not valid_budget(operation, budget):
            self._reply(400, error_message("compute_invalid_job"))
            return
        body = bytearray()
        try:
            while len(body) < size:
                left = started + min(4, budget) - monotonic()
                if left <= 0:
                    raise TimeoutError
                self.connection.settimeout(left)
                chunk = self.rfile.read1(min(65536, size - len(body)))
                if not chunk:
                    raise ComputeError("compute_invalid_body")
                body.extend(chunk)
            self.connection.settimeout(0.10)
        except (OSError, ComputeError):
            self._reply(400, error_message("compute_invalid_body"))
            return
        status, response = self.server.run_job(job_id, body, operation, started + budget)
        self._reply(status, response)


def _cgroup_value(name):
    try:
        return (Path("/sys/fs/cgroup") / name).read_text().strip()
    except OSError:
        return None


def main():
    options_path = Path(os.environ.get("THERMOTWIN_COMPUTE_OPTIONS", "/data/options.json"))
    try:
        with options_path.open("rb") as options:
            token = decode(options.read(MAX_CONFIG + 1), limit=MAX_CONFIG).get("token")
        bind = os.environ.get("THERMOTWIN_COMPUTE_BIND", "0.0.0.0")
    except FileNotFoundError:
        token = os.environ.get("THERMOTWIN_COMPUTE_TOKEN")
        bind = os.environ.get("THERMOTWIN_COMPUTE_BIND", "127.0.0.1")
    if bind not in {"0.0.0.0", "127.0.0.1"}:
        raise ValueError("compute service binds to loopback or the private container interface")
    os.environ.pop("SUPERVISOR_TOKEN", None)
    os.environ.pop("THERMOTWIN_COMPUTE_TOKEN", None)
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        os.setgroups([])
        os.setgid(65532)
        os.setuid(65532)
    with ComputeServer((bind, PORT), token) as server:
        for sig in (signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, lambda *_: Thread(target=server.stop).start())
        server.serve_forever(poll_interval=0.1)
