"""Run one isolated process per environment, retaining failures before retries."""
from datetime import datetime, timezone
from importlib.metadata import version
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

from .metrics import REGISTER, ROOT, junit, locator, read
from .selection import fingerprint


def directory():
    root = ROOT / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    root.mkdir(parents=True, mode=0o700)
    return root


def matching(runtime):
    rows = read(REGISTER)["tests"].values()
    return [t for t in rows if (t["runtime"] if "chromium" in t["runtime"] else "python") == runtime]


def command(runtime, path, subset, coverage=False):
    if runtime in ("chromium", "ha-chromium"):
        cmd = ["node", "--test", "--test-reporter=tap", "--test-reporter-destination=stdout",
               "--test-reporter=junit", f"--test-reporter-destination={path}"]
        if subset:
            cmd += ["--test-name-pattern=^(?:" + "|".join(re.escape(t["symbol"]) for t in subset) + ")$"]
        paths = sorted({t["path"] for t in subset or matching(runtime)})
        if not paths:
            raise ValueError(f"{runtime}: kein registrierter Test")
        return cmd + paths
    prefix = [sys.executable, "-B", "-m"]
    if coverage:
        prefix.extend(["coverage", "run", "--branch", "--source=custom_components/thermotwin", "-m"])
    return prefix + ["pytest", "-p", "no:cacheprovider", "-p", "scripts.test_selection.timing",
                     "-q", "--durations=10", f"--junitxml={path}"] + ([locator(t) for t in subset] or ["tests"])


def suite(runtime, path, subset, stage, coverage=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    metadata = Path(str(path) + ".run.json")
    log = Path(str(path) + ".log")
    if any(p.exists() for p in (metadata, path, log)):
        raise ValueError(f"Nachweis existiert bereits: {path}")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1",
               HEATING_HA_PYTHON=sys.executable)
    env.pop("PYTEST_ADDOPTS", None)
    if runtime != "python":
        env["THERMOTWIN_BROWSER_PHASES"] = str(path.resolve()) + ".browser"
    if coverage:
        env["COVERAGE_FILE"] = str(path.with_name("coverage.data").resolve())
    data = dict(status="incomplete", environment="github" if os.environ.get("GITHUB_ACTIONS") else "local",
                core=version("homeassistant") if runtime != "chromium" else "independent",
                suite=stage + "-" + runtime, started=datetime.now(timezone.utc).isoformat(),
                attempt=os.getenv("GITHUB_RUN_ATTEMPT", "1"), commit=os.getenv("GITHUB_SHA"))
    metadata.write_text(json.dumps(data))
    args = command(runtime, path, subset, coverage)
    start = time.monotonic()
    try:
        with log.open("x") as handle:
            env["THERMOTWIN_START"] = str(time.time())
            result = subprocess.run(args, stdout=handle, stderr=subprocess.STDOUT, env=env,
                                    timeout=1500 if runtime == "python" and not subset else 900)
        data["exit"] = result.returncode
        data["status"] = "failed"
        expected = subset or matching(runtime)
        ids = {locator(t): t["id"] for t in expected}
        if len(ids) != len(expected) or not ids:
            raise ValueError("Leere oder mehrdeutige Testauswahl")
        rows, first = junit(path, ids)
        data["first_error"] = first
        missing = set(ids.values()) - rows.keys()
        if runtime == "python":
            observed = json.loads(Path(str(path) + ".phases.json").read_text())
            if observed["deselected"] or observed["collected"] != sum(r["cases"] for r in rows.values()):
                raise ValueError(f"Unvollständige pytest-Ausführung: {log}")
        if result.returncode or set(rows) != set(ids.values()) or missing or any(r["failed"] or r["skipped"] or r["retries"] for r in rows.values()):
            raise ValueError(f"{stage} {runtime} fehlgeschlagen, erster Fehler {first}, fehlend {sorted(missing)[:5]}. {log}")
        data["cases"] = sum(row["cases"] for row in rows.values())
        data["status"] = "passed"
    except (KeyboardInterrupt, subprocess.TimeoutExpired):
        data["status"] = "aborted"
        raise
    finally:
        failures = Path(str(path) + ".failures.jsonl")
        if failures.exists():
            first = json.loads(failures.read_text().splitlines()[0])
            data["first_node"] = first["node"]
            print(first["node"], first["phase"], first["error"][-800:])
        data["seconds"] = round(time.monotonic() - start, 4)
        metadata.write_text(json.dumps(data))
        print(data["suite"], data["status"], data.get("cases", "–"), data["seconds"], "s", log, flush=True)
        if data["status"] != "passed" and log.exists():
            print(log.read_text(errors="replace")[-1400:])
    return data


def execute(plan, stages, stamp, folder, output=None):
    (folder / "selection.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2))
    results = []
    state = folder / "status.json"
    state.write_text(json.dumps(dict(status="incomplete", fingerprint=stamp)))
    combined = ET.Element("testsuites")
    for stage in stages:
        selected = [t for t in plan["tests"].values() if t["stage"] == stage]
        if not selected:
            raise ValueError(f"{stage}: keine belastbare Auswahl. full verwenden.")
        for runtime in ("python", "chromium", "ha-chromium"):
            subset = [t for t in selected if (t["runtime"] if "chromium" in t["runtime"] else "python") == runtime]
            if not subset:
                continue
            xml = folder / f"{stage}-{runtime}.xml"
            results.append(suite(runtime, xml, subset, stage))
            combined.extend(ET.parse(xml).getroot())
        if fingerprint() != stamp:
            state.write_text(json.dumps(dict(status="invalid", fingerprint=stamp)))
            raise ValueError("Projektstand während der Prüfung geändert. Ergebnis ungültig.")
        print(stage, "abgeschlossen · Teilprüfung, keine Freigabe", flush=True)
    if output:
        ET.ElementTree(combined).write(output, encoding="utf-8", xml_declaration=True)
    state.write_text(json.dumps(dict(status="passed", fingerprint=stamp)))
    return results

