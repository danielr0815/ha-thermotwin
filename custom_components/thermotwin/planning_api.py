"""Authenticated Home Assistant transport for the installation-local M6 contract."""

import asyncio
from ipaddress import ip_address
from uuid import uuid4

from homeassistant.components.http import KEY_HASS, KEY_HASS_USER, HomeAssistantView
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import HomeAssistantError

from .const import DOMAIN
from .observe_live import LiveObserver
from .planning_state import fingerprint, identifier, utc_timestamp
from .runtime import RevisionConflict


class ProtocolError(ValueError):
    def __init__(self, code, status=400):
        super().__init__(code)
        self.code, self.status = code, status


def training_job(runtime, mode, request_id):
    service = runtime.planning
    if mode not in ("full", "incremental"):
        raise ValueError("invalid_training_mode")
    if existing := service.job_requests.get(request_id):
        if service.jobs[existing]["mode"] != mode:
            raise ProtocolError("request_id_conflict", 409)
        return service.jobs[existing].copy()
    if service.training and not service.training.done():
        raise ProtocolError("training_busy", 409)
    lab = runtime._simulation._model_lab
    if not lab or not lab.learning:
        raise ProtocolError("learning_not_enabled", 409)
    if len(service.jobs) >= 1024:
        raise ProtocolError("training_job_limit", 429)
    job = {"job_id": uuid4().hex, "mode": mode, "status": "queued"}
    revision = lab.revision
    async def run():
        if job.get("cancel_requested"):
            job["status"] = "cancelled"
            return
        job["status"] = "running"
        try:
            result = await runtime.async_model("learning_full" if mode == "full" else "learning_fit", {}, revision)
            report = result.get("report") or {}
            job["status"] = report.get("status", "completed")
            job["evaluation"] = report.get("evaluation")
            job["candidate_id"] = ((job["evaluation"] or {}).get("fit") or {}).get("candidate_id")
        except asyncio.CancelledError:
            job["status"] = "cancelled"
        except (ValueError, HomeAssistantError, OSError, ArithmeticError, RuntimeError):
            job["status"] = "cancelled" if runtime._retiring else "failed"
    service.job_requests[request_id] = job["job_id"]
    service.jobs[job["job_id"]] = job
    service.training = runtime.hass.async_create_task(run(), "virtual thermal training")
    return job.copy()


async def operate(runtime, op, args, model_id=None, *, request_id=None):
    if op == "health":
        if args:
            raise ValueError("unexpected_fields")
        return {"status": "ready", "scope": "virtual", "session": runtime.planning.session, "runtime_id": runtime.data["publication"]["runtime_id"],
                "model_version": (runtime.data.get("model_lab") or {}).get("model_version"),
                "settings_revision": runtime.planning.settings_revision(), "capabilities":
                (runtime.data["local_control"].get("capabilities") or {})}
    if op == "config" and "archive" in args:
        from .planning_configuration import configuration_request
        result = await configuration_request(runtime, "config_import", args)
        return {"revisions": result["revisions"]}
    if op == "config" and args.keys() == {"config"}:
        await runtime.async_configure(args["config"], runtime.revision, admin=True)
        return {"revision": runtime.revision}
    if op == "observations" and args.keys() == {"events"}:
        return await runtime.planning.import_events(request_id, args["events"], runtime.revision)
    if op == "observations" and args.keys() == {"cancel_request_id"}:
        return runtime.planning.cancel_import(identifier(args["cancel_request_id"]))
    if op == "plan":
        if not args or args.keys() == {"state_at", "model_version", "input_watermark"}:
            if args and (utc_timestamp(args["state_at"]) != runtime._simulation._now
                         or args["input_watermark"] != runtime.data["publication"]
                         or args["model_version"] != (runtime.data.get("model_lab") or {}).get("model_version")):
                raise RevisionConflict("snapshot_superseded")
            return await runtime.planning.preview()
        if args.keys() == {"plan_id"}:
            return await runtime.planning.apply(identifier(args["plan_id"]))
    if op == "training" and args.keys() == {"cancel_job_id"}:
        job = runtime.planning.jobs.get(identifier(args["cancel_job_id"]))
        if not job or job["status"] not in ("queued", "running"):
            raise ProtocolError("job_not_active", 409)
        job["cancel_requested"] = True
        if job["status"] == "running":
            runtime.planning.training.cancel()
        return job.copy()
    if op == "training" and args.keys() == {"mode"}:
        return training_job(runtime, args["mode"], request_id)
    if op == "job" and not args:
        if model_id not in runtime.planning.jobs:
            raise ProtocolError("job_not_found", 404)
        return runtime.planning.jobs[model_id].copy()
    if op in ("promote", "rollback") and args.keys() == {"model_revision"}:
        lab = runtime._simulation._model_lab
        if not lab or not lab.learning:
            raise ProtocolError("learning_not_enabled", 409)
        registry = lab.learning.registry
        expected = registry.candidate_id if op == "promote" else registry.active_id
        if model_id != expected or model_id == registry.base_id:
            raise ProtocolError("model_identity_conflict", 409)
        payload = {"candidate_id": model_id} if op == "promote" else {"active_id": model_id}
        await runtime.async_model("learning_" + op, payload, args["model_revision"])
        return {"active_id": runtime._simulation._model_lab.learning.registry.active_id}
    raise ValueError("unexpected_fields")


class PlanningView(HomeAssistantView):
    max_body_size = 512 * 1024

    def __init__(self, operation, path, method):
        self.operation = operation
        self.url = "/api/thermotwin/v1/" + path
        self.extra_urls = ["/v1/" + path]
        self.name = f"api:thermotwin:{operation}"
        setattr(self, method.lower(), self.handle)

    async def handle(self, request, id=None):
        def error(code, message, status, retry=False):
            return self.json({"error": {"code": code, "message": message,
                              "retryable": retry, "affected_ids": affected}}, status)
        affected = []
        try:
            if not request[KEY_HASS_USER].is_admin:
                return error("forbidden", "Installation administrator required", 403)
            if not request.secure and not ip_address(request.remote or "0.0.0.0").is_loopback:
                return error("tls_required", "Use TLS or the loopback interface", 403)
            if request.method == "GET":
                data = dict(request.query)
                for key in ("api_version", "config_version"):
                    raw = data.get(key)
                    if isinstance(raw, str) and raw.isascii() and raw.isdecimal():
                        data[key] = int(raw)
            else:
                if request.content_type != "application/json":
                    return error("invalid_json", "Expected application/json", 415)
                data = await request.json()
            if not isinstance(data, dict):
                raise ValueError("invalid_envelope")
            fingerprint(data)  # Reject non-finite numbers throughout the envelope.
            if type(data.get("api_version")) is not int or data["api_version"] != 1:
                raise ValueError("unsupported_api_version")
            installation = identifier(data.pop("installation_id"))
            request_id = identifier(data.pop("request_id"))
            revision = data.pop("config_version")
            data.pop("api_version")
            hass = request.app[KEY_HASS]
            panel = hass.data[DOMAIN]
            entry = hass.config_entries.async_get_entry(installation) if panel.entry_id == installation else None
            if not entry or entry.state is not ConfigEntryState.LOADED:
                raise ProtocolError("installation_unavailable", 404)
            affected.append(installation)
            runtime = entry.runtime_data
            if isinstance(runtime, LiveObserver):
                raise ProtocolError("installation_unavailable", 404)
            if type(revision) is not int or revision != runtime.revision:
                raise RevisionConflict("configuration_revision_conflict")
            result = await operate(runtime, self.operation, data, identifier(id) if id else None, request_id=request_id)
            return self.json({"api_version": 1, "installation_id": installation, "config_version": runtime.revision,
                              "request_id": request_id, "result": result})
        except ProtocolError as exc:
            return error(exc.code, str(exc), exc.status)
        except RevisionConflict as exc:
            return error("conflict", str(exc), 409, True)
        except (ValueError, KeyError, TypeError, RecursionError, OverflowError) as exc:
            if str(exc) == "event_id_conflict":
                return error("event_id_conflict", "Event identifier already describes another observation", 409)
            return error("invalid_input", "Invalid request or unsatisfied operational prerequisites", 400)
        except (HomeAssistantError, OSError, TimeoutError):
            return error("unavailable", "Local service temporarily unavailable", 503, True)


async def register_views(hass, _domain):
    for op, path, method in (
        ("health", "health", "GET"), ("config", "config", "PUT"),
        ("observations", "observations", "POST"), ("plan", "plan", "POST"),
        ("training", "training/jobs", "POST"), ("job", "training/jobs/{id}", "GET"),
        ("promote", "models/{id}/promote", "POST"), ("rollback", "models/{id}/rollback", "POST"),
    ):
        hass.http.register_view(PlanningView(op, path, method))
