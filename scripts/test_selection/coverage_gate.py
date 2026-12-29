"""Keep both Python line and branch coverage of the v0.18.0 reference."""
import json
from pathlib import Path
import subprocess
import sys

# Immutable reference, HA 2026.12.0, Python 3.14.7, coverage 7.18.1.
REFERENCE = {"lines": (18686, 20421), "branches": (6701, 8224)}


def verify(data):
    if not data["meta"]["branch_coverage"]:
        raise ValueError("Zweigmessung fehlt")
    summary = data["totals"]
    for key, (baseline, count) in REFERENCE.items():
        total = summary["num_statements" if key == "lines" else "num_branches"]
        covered = summary["covered_" + key]
        if total <= 0 or covered * count < baseline * total:
            raise ValueError(f"{key}: {covered}/{total} unter Referenz {baseline}/{count}")
        print(f"{key}: {covered}/{total} ({covered/total:.3%})")


if __name__ == "__main__":
    path = Path(sys.argv[1])
    subprocess.run([sys.executable, "-m", "coverage", "json", "-o", str(path),
                    "--data-file=" + str(path.with_suffix(".data"))], check=True)
    verify(json.loads(path.read_text()))

