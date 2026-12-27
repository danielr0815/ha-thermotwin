"""Run from the root with python -B -m scripts.requirements_docs."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys

import yaml

from .catalog import baseline, build, check_ids, prior_ids
from .inventory import DOC, REG, ROOT, collect, read, require, scan
from .render import gaps, outputs
from .verify import boundaries, check_outputs

MATRIX = ROOT / "docs/entwicklung/traceability.csv"


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def migrate(rules):
    old = baseline()
    table = {}
    for key, row in old.items():
        entry = rules[key]
        table[key] = {"chapter":entry["chapter"], "origin":entry["origin"], "area":entry["area"],
                      "children":entry["children"], "stage":row["Arbeitsstufe"],
                      "primary":row["Angeforderte_Pruefung"], "additional":row["Ergaenzende_Pruefungen"].split(),
                      "original_status":row["Status_Gesamtanforderung"],
                      "legacy_evidence":{k:v for k,v in row.items() if k.startswith("Teilnachweis") and v}}
    return table


def update(path, text):
    require(path.resolve() == path, "Ungültiger Ausgabepfad")
    if not path.exists() or path.read_bytes() != text.encode():
        path.write_bytes(text.encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["inventory","migrate","generate","check","report","reserve"])
    parser.add_argument("--base", help="Vollständiger Commit des Vergleichsstands")
    parser.add_argument("--collect",action="store_true",help="pytest-Testfälle zusätzlich real sammeln")
    args = parser.parse_args()
    if args.action == "inventory":
        symbols, tests = scan()
        print(dump({"tests":tests, "symbols":symbols, "cases":collect(tests) if args.collect else None,
                    "legacy":len(baseline())}),end="")
        return
    data,names,found = build(args.base)
    ids = read("ids")
    if args.action == "reserve":
        for key,title in names.items():
            ids.setdefault(key, {"initial":title})
    check_ids(ids,names,prior_ids(args.base))
    if args.action == "reserve":
        update(REG/"ids.json",dump(ids))
        return
    if args.action == "report":
        print(gaps(data),end="")
        return
    data["identities"] = ids
    data["migration"] = migrate(data["rules"])
    data["test_hashes"] = {key:record["hash"] for key,record in found.items()}
    result = outputs(data)
    result[MATRIX] = (REG/"ausgang.csv").read_bytes().decode()
    result[DOC/"generiert/migration.json"] = dump(data["migration"])
    boundaries(result)
    if args.action == "check":
        check_outputs(result)
    else:
        (DOC/"generiert").mkdir(exist_ok=True)
        for path, text in result.items():
            update(path, text)
    if args.collect:
        cases = collect(found)
        print(f"pytest: {sum(map(len,cases.values()))} Fälle aus {len(cases)} Definitionen")
    print(", ".join(f"{key}={len(data[key])}" for key in
                    ("rules","uses","decisions","scenarios","tests","checks","symbols")))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError, subprocess.CalledProcessError) as error:
        sys.exit(f"Vertragsprüfung: {error}")
