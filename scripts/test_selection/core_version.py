"""One exact Home Assistant test version for local runs and GitHub Actions."""
from importlib.metadata import version
from pathlib import Path
import re
import sys

_PIN_FILE = Path(__file__).resolve().parents[2] / "requirements" / "ha-current.in"


def pinned_core():
    line = _PIN_FILE.read_text(encoding="utf-8").splitlines()[0]
    pin = re.fullmatch(r"homeassistant==(\d+\.\d+\.\d+)", line)
    if not pin:
        raise ValueError(f"Expected an exact stable Core pin in {_PIN_FILE.name}")
    return pin[1]


def main():
    pinned = pinned_core()
    installed = version("homeassistant")
    if installed != pinned:
        raise SystemExit(f"Expected Home Assistant {pinned}, installed {installed}")
    print(sys.version, installed)


if __name__ == "__main__":
    main()
