"""Pytest hook. Record phases separately from instrumentation and collection."""
import json
import os
from pathlib import Path
import time

CASES = {}
LOADED = time.time()
STARTED = float(os.environ.get("THERMOTWIN_START", LOADED))


def pytest_collection_finish(session):
    global collected, evidence
    collected = time.time()
    evidence = session.config.option.xmlpath


def pytest_runtest_logreport(report):
    node = report.nodeid.partition("[")[0]
    row = CASES.setdefault(node, {"setup": 0, "call": 0, "teardown": 0})
    row[report.when] += report.duration
    if report.failed and evidence:
        # JUnit is finalized only on normal shutdown. Preserve every failure
        # synchronously, including the first one if a later test times out.
        with Path(evidence + ".failures.jsonl").open("a") as out:
            out.write(json.dumps(dict(node=report.nodeid, phase=report.when,
                                      error=report.longreprtext, time=time.time())) + "\n")


def pytest_sessionfinish(session, exitstatus):
    if path := session.config.option.xmlpath:
        Path(path + ".phases.json").write_text(json.dumps({
            "startup": LOADED - STARTED if "THERMOTWIN_START" in os.environ else None,
            "collection": globals().get("collected", time.time()) - LOADED,
            "cases": CASES,
            "deselected": globals().get("deselected", 0),
            "collected": session.testscollected,
        }))



def pytest_deselected(items):
    global deselected
    deselected = globals().get("deselected", 0) + len(items)
