"""Read JUnit from both the project runner and individual selections."""
from collections import Counter, defaultdict
from datetime import datetime
import json
import math
from pathlib import Path
import re
from statistics import median
import xml.etree.ElementTree as ET

ROOT = Path(".codex-artifacts/test-selection")
REGISTER = Path("docs/anforderungen/generiert/register.json")


def read(path):
    return json.loads(path.read_text())


def locator(t):
    return t["path"] + "::" + t["symbol"].replace(".", "::") if t["path"].endswith(".py") else t["symbol"]


def junit(path, by_locator):
    totals = {}
    first_error = None
    # Node's JUnit reporter can embed raw Playwright ANSI escapes in failures.
    # Keep the original artefact intact. Never treat invalid XML as a pass.
    try:
        tree = ET.parse(path)
    except ET.ParseError:
        clean = re.sub(rb"\x1b\[[0-9;]*m", b"", path.read_bytes())
        tree = ET.fromstring(clean)
        if tree.find(".//failure") is None and tree.find(".//error") is None:
            raise
    for case in tree.iter("testcase"):
        name = case.attrib["name"]
        cls = case.get("classname", "")
        if cls.startswith("tests."):
            parts = cls.split(".")
            candidates = ["::".join(["/".join(parts[:i]) + ".py", *parts[i:], name.partition("[")[0]])
                          for i in range(len(parts), 1, -1)]
            name = next((k for k in candidates if k in by_locator), candidates[-1])
        key = by_locator.get(name, name)
        row = totals.setdefault(key, dict(seconds=0, failed=0, skipped=0, cases=0, retries=0))
        row["cases"] += 1
        row["seconds"] += float(case.get("time", 0))
        row["skipped"] += int(case.find("skipped") is not None)
        row["retries"] += sum(len(case.findall(x)) for x in ("rerunFailure", "rerunError", "flakyFailure", "flakyError"))
        if case.find("failure") is not None or case.find("error") is not None:
            row["failed"] += 1
            first_error = first_error or key
    return totals, first_error


def stats(values):
    values = list(values)
    times = [r["seconds"] for r in values]
    return dict(n=len(times), median=round(median(times), 4),
                p95=round(sorted(times)[math.ceil(.95 * len(times))-1], 4),
                delta=round(times[-1] - times[-2], 4) if len(times) >= 2 else None,
                failures=sum(bool(r["failed"]) for r in values),
                failure_rate=sum(bool(r["failed"]) for r in values) / len(times),
                retries=sum(r["retries"] for r in values),
                skipped=sum(r["skipped"] for r in values))


def old_reports(artifacts, statuses):
    for log in sorted((artifacts / "checks").glob("*/run.json")):
        data = read(log)
        statuses["runner/" + data["status"]] += 1
        if data.get("profile") in {"dev", "integration", "feature", "quick"}:
            continue  # aggregate, stages have their own process metadata
        for cmd in data["commands"]:
            for report in cmd.get("reports", []):
                if report["type"] != "junit":
                    continue
                path = log.parent / Path(report["path"]).name
                if Path(str(path) + ".run.json").exists():
                    continue
                core = re.search(r"202\d-\d+-\d+", path.name)
                version = core[0].replace("-", ".") if core else "unknown"
                if path.name in {"editor-home-assistant-chromium.xml", "tests-ha-current.xml", "pytest.xml", "negative.xml"}:
                    for probe in data.get("context", {}).get("version_probes", []):
                        if probe["argv"][0] == ".venv/bin/python" and (
                            "homeassistant" in " ".join(probe["argv"])
                            or "scripts.test_selection.core_version" in probe["argv"]
                        ):
                            version = probe["stdout"].split()[-1]
                if path.name == "editor-chromium.xml":
                    version = "independent"
                yield path, dict(environment="local", core=version, status="timeout" if cmd["timed_out"] else
                                 ("failed" if cmd["exit_code"] else "passed"), suite=cmd["name"],
                                 started=datetime.strptime(log.parent.name.split("-")[0], "%Y%m%dT%H%M%S").isoformat() + "Z")


def report(artifacts=Path(".codex-artifacts"), github=(), destination=ROOT):
    tests = read(REGISTER)["tests"]
    ids = {locator(t): key for key, t in tests.items()}
    statuses, jobs, runs = Counter(), [], []
    by_id, groups, phases = defaultdict(list), defaultdict(list), defaultdict(list)
    reports = list(old_reports(artifacts, statuses))
    for root in (artifacts / "test-selection", artifacts / "checks", artifacts / "ci"):
        for meta in root.rglob("*.xml.run.json"):
            reports.append((Path(str(meta).removesuffix(".run.json")), read(meta)))
    for path, data in sorted(reports, key=lambda x: datetime.fromisoformat(x[1]["started"]).timestamp() if "started" in x[1] else 0):
        scope = data["environment"] + "/" + data["core"]
        state = path.parent / "status.json"
        log = path.parent / "run.json"
        if state.exists() and read(state)["status"] != "passed":
            data["parent"] = read(state)["status"]
        if log.exists():
            runner = read(log)
            if runner.get("fingerprint_after") and runner.get("fingerprint_after") != runner["fingerprint"]:
                data["parent"] = "invalid"
            elif runner["status"] == "running":
                data["parent"] = "incomplete"
        if data.get("parent") and data["status"] == "passed":
            data["status"] = data["parent"]
        statuses[scope + "/" + data["status"]] += 1
        try:
            rows, first = junit(path, ids)
        except (OSError, ET.ParseError, ValueError, KeyError):
            failure_log = Path(str(path) + ".failures.jsonl")
            first = (json.loads(failure_log.read_text().splitlines()[0])["node"] if failure_log.exists() else None)
            runs.append(dict(data, source=path.relative_to(artifacts).as_posix(), first_error=first))
            statuses[scope + "/missing-or-invalid"] += 1
            continue
        sidecar = Path(str(path) + ".phases.json")
        timing = read(sidecar) if sidecar.exists() else {}
        entry = dict(data, first_error=first, source=path.relative_to(artifacts).as_posix(),
                     startup=timing.get("startup"), collection=timing.get("collection"))
        entry["case_seconds"] = sum(row["seconds"] for row in rows.values())
        for phase in ("setup", "call", "teardown"):
            entry[phase] = sum(r[phase] for r in timing["cases"].values()) if timing else None
        browser = [read(child) for child in path.parent.glob(path.name + ".browser.*")]
        if browser:
            entry["browsers"] = browser
            entry["call"] = entry["case_seconds"]
            for key in ("startup", "collection", "setup", "teardown"):
                entry[key] = sum(b[key] for b in browser)
        runs.append(entry)
        if data["status"] not in {"passed", "failed"}:
            continue
        buckets = defaultdict(Counter)
        for key, row in rows.items():
            if key not in tests:
                statuses[scope + "/unmapped"] += 1
                continue
            group = tests[key]["group"]
            if row["skipped"] == row["cases"]:
                statuses[scope + "/skipped"] += 1
                continue
            label = f"{scope}/{group}/{key}"
            by_id[label].append(row)
            if sample := timing.get("cases", {}).get(locator(tests[key])):
                phases[label].append(sample)
            buckets[group].update(row)
        for group, values in buckets.items():
            groups[f"{scope}/{data['suite']}/{group}"].append(values)
    for filename in github:
        data = read(filename)
        for job in data["jobs"]:
            duration = (datetime.fromisoformat(job["completedAt"]) - datetime.fromisoformat(job["startedAt"])).total_seconds()
            jobs.append(dict(commit=data["headSha"], job=job["name"], status=job["conclusion"], seconds=duration))
    summary = {k: stats(rows) for k, rows in by_id.items()}
    for key, samples in phases.items():
        summary[key]["phase_medians"] = {p: median(s[p] for s in samples) for p in ("setup", "call", "teardown")}
    result = dict(status=statuses, tests=summary, groups={k: stats(v) for k, v in groups.items()},
                  runs=runs, github_jobs=jobs)
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True))
    lines = ["# ThermoTwin · Laufzeiten", "", "Sekunden pro Testdefinition mit Parametern. Δ zum vorigen Lauf derselben Umgebung und Core-Version. Fehlende Messungen bleiben offen.", "",
             "| Umgebung / Core / Gruppe / Test | n | Median | p95 | Δ | Fehler | Wiederholungen |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for k in sorted(summary, key=lambda k: (-summary[k]["median"], k))[:40]:
        r = summary[k]
        delta = r["delta"] if r["delta"] is not None else "–"
        lines.append(f"| {k} | {r['n']} | {r['median']} | {r['p95']} | {delta} | {r['failure_rate']:.1%} | {r['retries']} |")
    lines += ["", "## Letzte Prozesse je Lauf", "",
              "| Umgebung / Core · Suite | Start | Sammlung | Aufbau | Fälle | Abbau | Gesamt | Status |",
              "|---|---:|---:|---:|---:|---:|---:|---|"]
    for entry in runs[-30:]:
        def cell(key):
            return "–" if entry.get(key) is None else str(round(entry[key], 3))
        times = " | ".join(cell(k) for k in ("startup", "collection", "setup", "call", "teardown", "seconds"))
        lines.append(f"| {entry['environment']} / {entry['core']} · {entry['suite']} | {times} | {entry['status']} |")
    lines += ["", "## Laufstatus", ""] + [f"- {k} · {v}" for k, v in sorted(statuses.items())]
    lines += ["", "## GitHub-Jobs", ""] + [f"- {j['commit'][:8]} · {j['job']} · {j['status']} · {j['seconds']} s" for j in jobs]
    (destination / "report.md").write_text("\n".join(lines) + "\n")
    print(destination / "report.md", len(summary), "Zeitreihen", dict(statuses))
    return result

