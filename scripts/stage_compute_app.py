"""Assemble the Home Assistant OS local app from the same OCI source allowlist."""
import argparse
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parents[1]
APP = "thermotwin_compute"


def stage(target):
    target = Path(target).resolve()
    target.mkdir(parents=True, exist_ok=False)
    files = [Path("Dockerfile"), Path(".dockerignore"), Path("LICENSE")]
    files.extend(Path(line[1:]) for line in (ROOT / ".dockerignore").read_text().splitlines()
                 if line.startswith("!custom_components/")
                 and (line.endswith(".py") or line == "!custom_components/thermotwin/manifest.json"))
    for path in files:
        source, output = ROOT / path, target / path
        if source.is_symlink():
            raise ValueError(f"Symbolic link in compute build context: {path}")
        output.parent.mkdir(parents=True, exist_ok=True)
        copyfile(source, output)
    copyfile(ROOT / APP / "config.yaml", target / "config.yaml")
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", help="New app directory, named thermotwin_compute for Supervisor")
    print(stage(parser.parse_args().destination))
