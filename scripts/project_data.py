"""Back up, restore, inspect or delete an offline ThermoTwin project."""

import argparse
import json
import sqlite3
from pathlib import Path
from zipfile import BadZipFile

from custom_components.thermotwin.project_backup import backup, restore
from custom_components.thermotwin.project_data import ProjectData
from custom_components.thermotwin.project_maintenance import diagnostics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config-dir", type=Path, required=True)
    parser.add_argument("--entry-id", required=True)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("backup", "restore"):
        commands.add_parser(action).add_argument("archive", type=Path)
    commands.add_parser("delete").add_argument("--confirm", required=True)
    commands.add_parser("status")
    commands.add_parser("diagnostics")
    options = parser.parse_args()
    try:
        if not options.config_dir.is_dir():
            raise ValueError("Home Assistant configuration directory does not exist")
        project = ProjectData(options.config_dir / ".storage", options.entry_id)
        if options.action == "backup":
            backup(project, options.archive)
        elif options.action == "restore":
            restore(project, options.archive)
        elif options.action == "delete":
            project.delete(options.confirm)
        else:
            with project.offline():
                result = diagnostics(project) if options.action == "diagnostics" else project.status()
            print(json.dumps(result, indent=2))
    except (OSError, ValueError, TypeError, KeyError, OverflowError, sqlite3.Error, BadZipFile) as error:
        parser.exit(1, f"Heating project operation failed: {error}\n")


if __name__ == "__main__":
    main()
