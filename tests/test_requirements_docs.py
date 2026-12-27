"""Small counterexamples for contract validation, isolated from the product."""
from copy import deepcopy

import pytest

from scripts.requirements_docs.catalog import (
    baseline, check_p0, check_mentions, relation, check_ids, check_rules, check_scenarios, check_tests, sections,
)
from scripts.requirements_docs.inventory import ROOT, node_tests, python_symbols, read, js_symbols, unique
from scripts.requirements_docs.verify import check_outputs, links, public_text


def test_duplicate_key_cannot_overwrite_a_definition():
    with pytest.raises(ValueError, match="Doppelter Schlüssel"):
        unique([("UC-0001", {}), ("UC-0001", {})])


@pytest.mark.parametrize("change", ["orphan", "reused", "removed", "renamed", "unreserved"])
def test_identity_history_rejects_recycling_and_implicit_renames(change):
    before = {"TEST-00001": {"initial": "old"}}
    after = deepcopy(before)
    active = {"TEST-00001": "old"}
    if change == "orphan":
        active.clear()
    elif change == "reused":
        before["TEST-00001"]["retired"] = True
    elif change == "removed":
        after.clear()
        active.clear()
    elif change == "unreserved":
        active["TEST-00002"] = "new"
    else:
        active["TEST-00001"] = "new"
    with pytest.raises(ValueError):
        check_ids(after, active, before)


def test_explicit_rename_keeps_identity():
    check_ids({"TEST-00001": {"initial":"old", "renamed":"new"}},
              {"TEST-00001":"new"}, {"TEST-00001":{"initial":"old"}})


@pytest.mark.parametrize("change", ["bad_id", "missing_acceptance", "missing_parent", "missing_successor", "wrong_chapter"])
def test_invalid_rule_and_missing_lineage(change):
    rules = unique(sections("fachbereiche",""))
    if change == "bad_id":
        rules["REQ-XYZ-0000"] = rules.pop("REQ-SAFE-0001")
    elif change == "missing_acceptance":
        rules["REQ-SAFE-0001"]["body"] = "Nur eine Aussage."
    elif change == "missing_parent":
        rules["REQ-SYS-0100"]["parent"] = "SYS-99"
    elif change == "wrong_chapter":
        rules["SYS-01"]["chapter"] = 2
    else:
        rules["AIR-04"]["successors"] = []
    with pytest.raises(ValueError):
        check_rules(rules, baseline())


def test_scenario_loses_original_reference():
    with pytest.raises(ValueError, match="AT-99"):
        check_mentions("Siehe AT-99.", {"AT-01"}, "Vertrag")
    rows = {r["id"]:r for r in read("szenarien")}
    rows["AT-01"]["requirements"].remove("SYS-01")
    with pytest.raises(ValueError, match="AT-01"):
        check_scenarios(rows,baseline())


@pytest.mark.parametrize("failure", ["unmapped", "unknown", "empty", "orphan", "duplicate", "stale"])
def test_new_test_and_incomplete_evidence_are_rejected(failure):
    found = {"tests/demo.py::test_a": {"line":1}}
    t = dict(id="TEST-00001", path="tests/demo.py", symbol="test_a", kind="direkt",
             expect="Case A", requirements=["SYS-01"], related=[])
    rows = [t]
    if failure == "unmapped":
        rows.clear()
    elif failure == "unknown":
        t["symbol"] = "test_b"
    elif failure == "empty":
        t["expect"] = ""
    elif failure == "orphan":
        t["requirements"] = ["SYS-99"]
    elif failure == "duplicate":
        rows.append(dict(t, id="TEST-00002"))
    else:
        t["related"] = ["TEST-00002"]
    with pytest.raises(ValueError):
        check_tests(rows,found,{"SYS-01"})


def test_function_body_does_not_create_an_implementation_symbol():
    items = list(python_symbols("class Demo:\n    async def actual(self):\n        missing()\n"))
    assert [r[0] for r in items] == ["Demo","Demo.actual"]


def test_unknown_node_declaration_needs_explicit_support():
    with pytest.raises(ValueError, match="Node"):
        list(node_tests("test.skip('case', () => {})"))


@pytest.mark.parametrize("dest", ["#missing","absent-file.md","../escape.md","file:///local"])
def test_link_must_resolve_inside_repository(dest):
    with pytest.raises(ValueError):
        links({ROOT/"sample.md":f"[unbekannt]({dest})"})


def test_stale_output_is_reported_without_repair(tmp_path):
    p = tmp_path / "demo.md"
    p.write_text("before")
    with pytest.raises(ValueError):
        check_outputs({p:"after"})
    assert p.read_text() == "before"


@pytest.mark.parametrize("value", ["private/data", "sensor.example_test", "192.168.10.2", "Bearer "+"a"*24])
def test_export_rejects_local_or_sensitive_content(value):
    with pytest.raises(ValueError):
        public_text("fixture", value)

def test_unknown_implementation_reference_is_rejected():
    symbols = dict((name, line) for name, line, _ in js_symbols(
        "/*\nclass Fake {\n}\n*/\nclass Live {\n  read() {}\n}"))
    assert set(symbols) == {"Live", "Live.read"}
    with pytest.raises(ValueError, match="unbekannte Verweise"):
        relation(["Fake"], symbols, "SYS-01", empty=True)

@pytest.mark.parametrize("change", ["removed", "unrelated", "indirect", "missing_site"])
def test_p0_assessment_requires_direct_evidence_and_retains_site_checks(change):
    rows = read("p0")
    rules = {key: {"tests": row["tests"][:], "evidence": []} for key, row in rows.items()}
    tests = {ref: {"kind": "direkt"} for row in rows.values() for ref in row["tests"]}
    rules["SAFE-08"]["evidence"] = ["extern"]
    check_p0(rows, rules, tests)
    if change == "removed":
        del rows["ACT-03"]
    elif change == "unrelated":
        rows["ACT-03"]["tests"] = rows["SAFE-08"]["tests"]
    elif change == "indirect":
        tests[rows["ACT-03"]["tests"][0]]["kind"] = "thematisch"
    else:
        rows["SAFE-08"]["site"] = ""
    with pytest.raises(ValueError):
        check_p0(rows, rules, tests)
