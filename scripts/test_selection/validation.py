"""Replay old changes against today's suite without checking out private inputs."""
import json
from pathlib import Path
import subprocess
import sys
import time

from .execution import directory, execute
from .selection import changes, choose, fingerprint, inventory

# One real, bounded source delta from each merge-sized feature. Always inspect the
# full diff as well. A witness is a validation oracle, never added by this module.
HISTORY = [
    ("517a26c", "observe_shadow_diagnostics.py", 637),
    ("35b1b0c", "observe_quality.py", 627),
    ("f71610f", "room_gaps.py", 624),
    ("7b9cd52", "room_gaps.py", 623),
    ("9569595", "room_gaps.py", 611),
    ("aeb8c75", "room_stability.py", 584),
    ("0b0e27e", "recorder_merge.py", 382),
    ("6472843", "recorder_history.py", 377),
    ("0bdd47b", "panel.py", 25),
    ("1408329", "room_ventilation.py", 410),
]


def validate(action, base):
    run = directory()
    record = run / (action + ".json")
    stamp = fingerprint()
    data = {"source": stamp, "status": "incomplete", "samples": []}
    def save():
        record.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    save()
    for commit, focus, witness in HISTORY if action == "replay" else [(None, None, None)]:
        before, head, paths = changes(commit + "^" if commit else base, commit)
        if focus:
            full = choose(before, head, paths)
            paths = [p for p in paths if p == "custom_components/thermotwin/" + focus]
        folder = directory()
        sample = dict(commit=head, focus=focus, folder=folder.name, status="started")
        data["samples"].append(sample)
        save()
        start = time.monotonic()
        inventory.cache_clear()
        plan = choose(before, head, paths)
        if witness:
            key = f"TEST-{witness:05}"
            sample.update(witness=key, full_diff_stage=full["tests"][key]["stage"])
            if plan["tests"][key]["stage"] != "quick":
                raise ValueError(f"{commit}: Fachreferenz {key} fehlt in quick")
        result = execute(plan, ["quick"], stamp, folder)
        sample.update(seconds=round(time.monotonic() - start, 3), status="passed",
                      cases=sum(row["cases"] for row in result))
        save()
        print(sample, flush=True)
        if action == "pilot":
            # Pair this comparison with an independent full run at the same fingerprint.
            for stage in ("integration", "full"):
                step = time.monotonic()
                sample[stage] = "started"
                save()
                if stage == "integration":
                    execute(plan, ["integration"], stamp, folder)
                else:
                    subprocess.run([sys.executable, "-B", "-m", "scripts.test_selection", "full"], check=True)
                if stamp != fingerprint():
                    raise ValueError("Stand während der Doppelprüfung geändert")
                sample[stage] = round(time.monotonic() - step, 3)
                save()
    data["within_30s"] = sum(row["seconds"] <= 30 for row in data["samples"]) / len(data["samples"])
    data["status"] = "passed" if data["within_30s"] >= .95 else "over-budget"
    save()
    print(data["status"], record)
    if data["status"] != "passed":
        raise ValueError("Zeitbudget für mindestens 95 % verfehlt")

