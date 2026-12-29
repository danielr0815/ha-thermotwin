"""Counterexamples for selection, complete evidence and runtime reporting."""
import json
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

import pytest

from scripts.test_selection import execution, metrics, selection
from scripts.test_selection.coverage_gate import REFERENCE, verify
from scripts.test_selection.mutations import MUTATIONS, verify_report
from scripts.test_selection.policy import INTEGRATIONS, SAFETY, WITNESSES, classify

REGISTER = json.loads(Path("docs/anforderungen/generiert/register.json").read_text())


def test_git_changes_include_staged_unstaged_renames_deletes_and_new_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    def git(*args):
        subprocess.run(["git", *args], check=True, capture_output=True)
    git("init", "-q")
    for name in ("before", "removed", "unstaged", "index"):
        Path(name).write_text(name)
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "base")
    git("mv", "before", "new name")
    Path("removed").unlink()
    Path("untracked").touch()
    Path("unstaged").write_text("different")
    Path("index").write_text("staged")
    git("add", "index")
    assert selection.changes("HEAD")[2] == ["before", "index", "new name", "removed", "unstaged", "untracked"]
    assert selection.changes("HEAD", "HEAD")[2] == []
    with pytest.raises(subprocess.CalledProcessError):
        selection.changes("does-not-exist")


def test_decorators_methods_and_javascript_components_have_stable_symbols():
    original = "class A:\n    @params(1)\n    def test_one(self): pass\n    def test_two(self): pass\n"
    assert selection.affected_symbols("tests/test_a.py", original, original.replace("(1)", "(2)")) == {"A", "A.test_one"}
    card = "class Card {\n  draw() {\n    this.x = 2;\n  }\n  save() {}\n}"
    assert selection.affected_symbols("ui.js", card, card.replace("2", "3")) == {"Card.draw"}


def test_transitive_helpers_stop_at_cycles_and_keep_downstream_tests():
    graph = {"lib": {"helper"}, "helper": {"lib", "test"}, "other": {"unrelated"}}
    assert selection.transitive(graph, ["lib"]) == {"lib", "helper", "test"}


def test_witness_ids_are_active_and_all_tests_have_an_environment():
    for ids in [SAFETY, *WITNESSES.values(), *INTEGRATIONS.values()]:
        for number in ids:
            assert f"TEST-{number:05}" in REGISTER["tests"]
    for row in REGISTER["tests"].values():
        assert row["group"] != "unknown"
        assert classify(row) == {name: row[name] for name in ("group", "stage", "runtime")}


def fixed(monkeypatch, text=""):
    monkeypatch.setattr(selection, "inventory", lambda: (REGISTER, {}))
    monkeypatch.setattr(selection, "costs", lambda: {})
    monkeypatch.setattr(selection, "source", lambda rev, path: text if rev else text.replace("pass", "return 2"))


@pytest.mark.parametrize("file", ["unknown.dat", "tests/conftest.py", "custom_components/thermotwin/actuation.py",
                                  "custom_components/thermotwin/runtime.py", "custom_components/thermotwin/observe_store.py"])
def test_uncertain_or_critical_changes_expand_and_empty_diff_fails(monkeypatch, file):
    fixed(monkeypatch)
    with pytest.raises(ValueError):
        selection.choose("base", None, [])
    plan = selection.choose("base", None, [file])
    assert plan["full_required"] and plan["tests"].keys() == REGISTER["tests"].keys()
    assert all(t["reasons"] for t in plan["tests"].values())
    assert all(plan["tests"][f"TEST-{i:05}"]["stage"] == "quick" for i in SAFETY)


def test_changed_parameterized_case_keeps_its_class_and_has_no_parameter_filter(monkeypatch, tmp_path):
    row = REGISTER["tests"]["TEST-00611"]
    fixed(monkeypatch, f"@parameters(1,2)\ndef {row['symbol']}(): pass")
    plan = selection.choose("base", None, [row["path"]])
    selected = plan["tests"][row["id"]]
    assert "geänderte Definition" in selected["reasons"]
    assert execution.command("python", tmp_path/"a.xml", [selected])[-1] == row["path"] + "::" + row["symbol"]
    assert metrics.locator(REGISTER["tests"]["TEST-00009"]).count("::") == 2


def test_junit_groups_parameters_counts_first_error_and_retries(tmp_path):
    path = tmp_path / "output.xml"
    path.write_text('<testsuites><testsuite><testcase classname="tests.sub.test_mod.A" name="test_x[1]" time=".1"/>'
                    '<testcase classname="tests.sub.test_mod.A" name="test_x[2]" time="1.9"><failure/></testcase>'
                    '<testcase name="browser" time="3"><rerunFailure/></testcase></testsuite></testsuites>')
    rows, first = metrics.junit(path, {"tests/sub/test_mod.py::A::test_x": "TEST-00001"})
    assert first == "TEST-00001"
    assert rows[first] == dict(seconds=2, failed=1, skipped=0, cases=2, retries=0)
    assert rows["browser"]["retries"] == 1
    stats = metrics.stats(rows.values())
    assert (stats["median"], stats["p95"], stats["delta"], stats["failure_rate"]) == (2.5, 3, 1, .5)
    path.write_text('<testsuites><testcase name="node"><failure message="\x1b[2mwait\x1b[22m"/></testcase></testsuites>')
    assert metrics.junit(path, {"node": "TEST-00004"})[1] == "TEST-00004"


def test_no_green_if_one_parameter_deselected_or_a_witness_is_missing(tmp_path, monkeypatch):
    row = REGISTER["tests"]["TEST-00611"]
    xml = tmp_path / "proof.xml"
    def result(*args, **kwargs):
        xml.write_text(f'<testsuites><testcase classname="tests.test_room_gaps" name="{row["symbol"]}[1]"/></testsuites>')
        Path(str(xml) + ".phases.json").write_text('{"deselected":1,"collected":1}')
        return subprocess.CompletedProcess([], 0)
    monkeypatch.setattr(subprocess, "run", result)
    with pytest.raises(ValueError, match="Unvollständig"):
        execution.suite("python", xml, [row], "quick")
    assert metrics.read(Path(str(xml) + ".run.json"))["status"] == "failed"
    with pytest.raises(ValueError, match="bereits"):
        execution.suite("python", xml, [row], "quick")


def test_partial_or_invalid_runs_are_never_valid_timing_samples(tmp_path):
    path = tmp_path / "test-selection" / "attempt"
    path.mkdir(parents=True)
    xml = path / "quick.xml"
    xml.write_text('<testsuites><testcase classname="tests.test_room_gaps" name="test_shadow_reconstructs_bounded_explicit_state_outages"/></testsuites>')
    Path(str(xml) + ".run.json").write_text(json.dumps(dict(environment="local", core="a", status="passed", suite="quick")))
    (path / "status.json").write_text('{"status":"invalid"}')
    report = metrics.report(tmp_path, destination=tmp_path)
    assert report["status"]["local/a/invalid"] == 1 and not report["tests"]


@pytest.mark.parametrize("kind", ["lines", "branches"])
def test_line_and_branch_baselines_cannot_compensate_for_each_other(kind):
    totals = dict(covered_lines=REFERENCE["lines"][0], num_statements=REFERENCE["lines"][1],
                  covered_branches=REFERENCE["branches"][0], num_branches=REFERENCE["branches"][1])
    data = {"meta": {"branch_coverage": True}, "totals": totals}
    verify(data)
    totals["covered_" + kind] -= 1
    with pytest.raises(ValueError, match=kind):
        verify(data)


@pytest.mark.parametrize("code", [0, 1, 2, -15])
def test_mutation_survival_or_unrelated_failure_cannot_pass(tmp_path, code):
    mutation = MUTATIONS[0]
    root = ET.Element("testsuite", tests="1", failures="1", errors="0", skipped="0")
    cls, name = mutation.junit_identity
    case = ET.SubElement(root, "testcase", classname=cls, name=name)
    ET.SubElement(case, "failure", message="different failure").text = "unrelated assertion"
    path = tmp_path / "mutant.xml"
    ET.ElementTree(root).write(path)
    with pytest.raises(ValueError):
        verify_report(mutation, path, code, mutated=True)



def test_registered_symbol_does_not_hide_unmapped_module_change():
    old = "LIMIT = 1\ndef known():\n    return LIMIT\n"
    symbols = selection.affected_symbols("lib.py", old, old.replace("1", "2").replace("return LIMIT", "return 3"),
                                         registered={"known"})
    assert symbols == {"known", "<unmapped>"}
    js = "class Card {\n  draw() {\n    this.x = 1;\n  }\n}\n"
    names = selection.affected_symbols("panel.js", js, js.replace("1", "2") + "const x = 1;",
                                       registered={"Card.draw"})
    assert {"<unmapped>", "Card.draw"} <= names


def test_every_mutation_oracle_is_in_its_feature_plan(monkeypatch):
    fixed(monkeypatch)
    for mutation in MUTATIONS:
        file = "custom_components/thermotwin/" + mutation.module
        plan = selection.choose("base", None, [file])
        assert mutation.test_id in plan["tests"]
        assert metrics.locator(plan["tests"][mutation.test_id]) == mutation.nodeid
        assert plan["tests"][mutation.test_id]["stage"] in ("quick", "integration")


def test_shadow_followup_avoids_unrelated_model_release_and_keeps_real_diagnostics(monkeypatch):
    file = "tests/test_room_rolling.py"
    fixed(monkeypatch, "def " + REGISTER["tests"]["TEST-00570"]["symbol"] + "(): pass")
    plan = selection.choose("base", None, [file, "docs/change.md"])
    assert plan["tests"]["TEST-00570"]["stage"] == "quick"
    assert plan["tests"]["TEST-00638"]["stage"] == "integration"
    assert plan["tests"]["TEST-00004"]["stage"] == "feature"
    assert plan["tests"]["TEST-00641"]["stage"] == "feature"
    assert plan["full_required"]
