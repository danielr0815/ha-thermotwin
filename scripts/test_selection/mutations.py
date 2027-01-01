"""Check that selected regression tests reject small, isolated source mutations."""

import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIRS = ("custom_components", "scripts", "tests", "examples", "thermotwin_compute")


@dataclass(frozen=True)
class Mutation:
    name: str
    module: str
    original: str
    replacement: str
    test_id: str
    test_path: str
    symbol: str
    assertion: str
    failure: str

    @property
    def nodeid(self):
        return f"{self.test_path}::{self.symbol.replace('.', '::')}"

    @property
    def junit_identity(self):
        test_class, _, test_name = self.symbol.rpartition(".")
        module = self.test_path.removesuffix(".py").replace("/", ".")
        return (f"{module}.{test_class}" if test_class else module, test_name)


MUTATIONS = (
    # Send a synthetic bus notification only. No HA service is called.
    Mutation(
        name="passive-service-guard",
        module="observe_live.py",
        original="    async def async_report(self):",
        replacement=(
            "    async def async_report(self):\n"
            "        from homeassistant.const import EVENT_CALL_SERVICE\n"
            '        self.hass.bus.async_fire(EVENT_CALL_SERVICE, {"domain": "switch", "service": "turn_on"})'
        ),
        test_id="TEST-00069",
        test_path="tests/test_m1_ha.py",
        symbol="HeatingEditorTest.test_observe_receives_virtual_pump_and_never_dispatches_a_service",
        assertion="self.assertEqual(self.actuator_calls, [])",
        failure=r"Lists differ: .*switch.*turn_on",
    ),
    Mutation(
        name="passivity",
        module="observe_live.py",
        original='"physical_control_enabled": self.pilot_mode,',
        replacement='"physical_control_enabled": True,',
        test_id="TEST-00069",
        test_path="tests/test_m1_ha.py",
        symbol="HeatingEditorTest.test_observe_receives_virtual_pump_and_never_dispatches_a_service",
        assertion='self.assertFalse(view["physical_control_enabled"])',
        failure=r"True is not false",
    ),
    Mutation(
        name="plan-release",
        module="actuation.py",
        original="if any(group not in self.valves or not permitted.get(group, False) for group in candidate.groups):",
        replacement="if any(group not in self.valves for group in candidate.groups):",
        test_id="TEST-00100",
        test_path="tests/test_m3_actuation.py",
        symbol="test_lease_identity_expiry_and_fallback_shared_period",
        assertion='assert seq.submit_plan(0, plan(seq), {"a": False}) == "group_not_permitted"',
        failure=r"assert 'accepted' == 'group_not_permitted'",
    ),
    Mutation(
        name="data-integrity",
        module="observe_store.py",
        original="                yield db\n        finally:\n            db.close()",
        replacement=(
            "                try:\n"
            "                    yield db\n"
            "                except Exception:\n"
            "                    db.commit()\n"
            "                    raise\n"
            "        finally:\n"
            "            db.close()"
        ),
        test_id="TEST-00340",
        test_path="tests/test_observe_store.py",
        symbol="test_block_failure_and_concurrent_retry_are_atomic",
        assertion="assert store.events(BEGIN, END) == []",
        failure=r"assert \[\{.+ == \[\]",
    ),
    Mutation(
        name="heat",
        module="room_thermal.py",
        original="1.163 * flow * duty",
        replacement="1.0 * flow * duty",
        test_id="TEST-00407",
        test_path="tests/test_room_thermal.py",
        symbol="test_fractional_pump_shared_valves_and_settling",
        assertion="assert used is steady and watts == pytest.approx",
        failure=r"assert \(False is False and 432\.0 == ",
    ),
    Mutation(
        name="unit",
        module="room_forecast.py",
        original="total *= 1000",
        replacement="total *= 100",
        test_id="TEST-00409",
        test_path="tests/test_room_thermal.py",
        symbol="test_optional_power_preserves_unit_conflicts_and_converts_uniform_kw",
        assertion='assert rf._mean(spans, "meter", NOW-HOUR, "W") == pytest.approx(300)',
        failure=r"assert 30\.0 == 300",
    ),
    Mutation(
        name="limit",
        module="room_joint_plan.py",
        original="return flow is not None and flow <= limit",
        replacement="return flow is not None and flow < limit",
        test_id="TEST-00553",
        test_path="tests/test_room_joint_plan.py",
        symbol="test_one_pump_two_groups_three_branches",
        assertion='assert plan["peak_lph"] == 180',
        failure=r"assert 100(?:\.0)? == 180",
    ),
)


def verify_registration(mutation, registry):
    expected = mutation.test_path, mutation.symbol
    test = registry.get(mutation.test_id, {})
    if (test.get("path"), test.get("symbol")) != expected:
        raise ValueError(f"{mutation.test_id} does not identify {mutation.nodeid}")


def verify_report(mutation, report, returncode, *, mutated):
    expected_code = int(mutated)
    if mutated and returncode == 0:
        raise ValueError("mutation survived")
    if returncode != expected_code:
        raise ValueError(f"pytest exited with {returncode}; expected {expected_code}")
    root = ElementTree.parse(report).getroot()
    suites = list(root.iter("testsuite"))
    counters = dict(tests="1", failures=str(expected_code), errors="0", skipped="0")
    if len(suites) != 1 or any(suites[0].get(key) != value for key, value in counters.items()):
        raise ValueError("JUnit must contain one finished test with the expected outcome")
    cases = list(suites[0].iter("testcase"))
    if len(cases) != 1 or (cases[0].get("classname"), cases[0].get("name")) != mutation.junit_identity:
        raise ValueError(f"JUnit does not identify {mutation.nodeid}")
    case = cases[0]
    failure = case.find("failure")
    if not mutated:
        if any(case.find(tag) is not None for tag in ("failure", "error", "skipped")):
            raise ValueError("control did not pass")
        return
    if (failure is None or case.find("error") is not None or case.find("skipped") is not None
            or mutation.assertion not in (failure.text or "")
            or not re.search(mutation.failure, failure.get("message", ""))):
        raise ValueError("JUnit does not prove the expected assertion failed")


def run_variant(snapshot, run_dir, mutation, *, mutated):
    label = "mutant" if mutated else "control"
    report = run_dir / f"{label}.xml"
    log = run_dir / f"{label}.log"
    with tempfile.TemporaryDirectory(prefix=f"{mutation.name}-{label}-") as directory:
        project = Path(directory) / "project"
        shutil.copytree(snapshot, project)
        if mutated:
            path = project / "custom_components" / "thermotwin" / mutation.module
            source = path.read_text(encoding="utf-8")
            if source.count(mutation.original) != 1:
                raise ValueError("mutation anchor must match once")
            revised = source.replace(mutation.original, mutation.replacement, 1)
            compile(revised, str(path), "exec")
            path.write_text(revised, encoding="utf-8")
        env = os.environ.copy()
        for key in ("PYTHONPATH", "PYTHONHOME", "PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
            env.pop(key, None)
        env.update(PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        args = [sys.executable, "-B", "-m", "pytest", "-q", "--tb=long", "-p", "no:cacheprovider",
                "-o", "junit_family=xunit2", f"--junitxml={report}", mutation.nodeid]
        with log.open("w", encoding="utf-8") as output:
            result = subprocess.run(args, cwd=project, env=env, stdout=output, stderr=subprocess.STDOUT,
                                    timeout=120, check=False)
    verify_report(mutation, report, result.returncode, mutated=mutated)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact-dir", type=Path, default=ROOT / ".codex-artifacts" / "test-mutations",
                        help="Directory for a new run's logs, JUnit and summary")
    args = parser.parse_args(argv)
    artifact_dir = args.artifact_dir.resolve()
    artifact_dir.mkdir(parents=True, exist_ok=True)
    artifact_dir = Path(tempfile.mkdtemp(prefix="run-", dir=artifact_dir))
    entries = json.loads((ROOT / "docs/anforderungen/register/tests.json").read_text(encoding="utf-8"))
    registry = {entry["id"]: entry for entry in entries}
    summary = []
    with tempfile.TemporaryDirectory(prefix="thermotwin-mutation-source-") as directory:
        snapshot = Path(directory)
        ignore = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache")
        for name in SOURCE_DIRS:
            shutil.copytree(ROOT / name, snapshot / name, ignore=ignore)
        for mutation in MUTATIONS:
            run_dir = artifact_dir / mutation.name
            run_dir.mkdir()
            record = {"mutation": mutation.name, "test_id": mutation.test_id, "nodeid": mutation.nodeid,
                      "control": "not_run", "mutant": "not_run"}
            try:
                verify_registration(mutation, registry)
                record["control"] = "failed"
                run_variant(snapshot, run_dir, mutation, mutated=False)
                record["control"] = "passed"
                record["mutant"] = "failed"
                run_variant(snapshot, run_dir, mutation, mutated=True)
                record["mutant"] = "detected"
            except (OSError, ValueError, SyntaxError, subprocess.TimeoutExpired, ElementTree.ParseError) as error:
                record["error"] = str(error)
            summary.append(record)
            print(f"{mutation.name} ({mutation.test_id}): {record.get('error', record['mutant'])} · {run_dir}",
                  flush=True)
    (artifact_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return int(any(record["mutant"] != "detected" for record in summary))


if __name__ == "__main__":
    raise SystemExit(main())
