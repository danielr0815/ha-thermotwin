"""ThermoTwin developer commands. Full acceptance is independent of selection."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from .execution import directory, execute, suite
from .metrics import report
from .policy import STAGES
from .selection import changes, choose, fingerprint


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["explain", *STAGES, "dev", "full", "report", "suite", "replay", "pilot"])
    parser.add_argument("--base", default=os.environ.get("THERMOTWIN_BASE", "HEAD"))
    parser.add_argument("--head", help="Historischer Vergleich auf heutigen Tests, ohne lokalen Diff")
    parser.add_argument("--github", type=Path, action="append", default=[], help="Lokale gh run view JSON-Datei")
    parser.add_argument("--xml", type=Path)
    parser.add_argument("--runtime", choices=["python", "chromium", "ha-chromium"])
    parser.add_argument("--coverage", action="store_true")
    args = parser.parse_args()
    action = args.action
    if action == "report":
        report(github=args.github)
        return
    if action == "suite":
        if not args.runtime or not args.xml:
            parser.error("suite benötigt --runtime und --xml")
        suite(args.runtime, args.xml, [], "full", args.coverage)
        return
    if action == "full":
        runner = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "model-policy/run.py"
        subprocess.run([sys.executable, str(runner), "runner", "--project", str(Path.cwd()),
                        "--profile", "full"], check=True)
        return
    if action in ("replay", "pilot"):
        from .validation import validate
        validate(action, args.base)
        return
    start = time.monotonic()
    stamp = fingerprint()
    plan = choose(*changes(args.base, args.head))
    print("Auswahl", dict(Counter(t["stage"] for t in plan["tests"].values())))
    if plan["full_required"]:
        print("Vollprüfung erforderlich:", *plan["full_required"], sep="\n  ")
    if action == "explain":
        for key, t in plan["tests"].items():
            print(key, t["stage"], t["path"], t["symbol"], "·", ", ".join(t["reasons"]))
        return
    stages = {"dev": STAGES[:2], "feature": STAGES}.get(action, [action])
    folder = directory()
    execute(plan, stages, stamp, folder, args.xml)
    print(f"{action} · {time.monotonic()-start:.2f} s · {folder}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
        sys.exit(str(error))

