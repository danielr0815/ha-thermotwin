"""Run AT-18 without Home Assistant services or physical actuators."""
import json

from custom_components.thermotwin.learning_reference import run_reference


if __name__ == "__main__":
    report = run_reference()
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if report["status"] != "passed":
        raise SystemExit("Synthetic learning qualification did not pass")
