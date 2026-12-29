"""Join the human sources and validate identities before any output is written."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
from collections import defaultdict

import yaml

from .inventory import DOC, REG, ROOT, read, regular, relative, require, scan, unique

AREAS = "SYS DAT COM ACT MOD PLN SAFE OPS".split()
OLD_SHA = "40d5367465dbedcf344ce3dc2e9db831768d57c4fb081b455b562b893d001df6"
KINDS = {"direkt", "thematisch", "infrastruktur"}
UC = ["Akteur", "Ziel", "Voraussetzungen", "Auslöser", "Normalablauf", "Fehlerpfade", "Ergebnis"]
ADR = ["Status", "Kontext", "Alternativen", "Beschluss", "Folgen", "Fundstelle"]


class StrictLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        return unique(self.construct_pairs(node, deep=deep))


def baseline():
    path = regular(REG / "ausgang.csv")
    require(hashlib.sha256(path.read_bytes()).hexdigest() == OLD_SHA, "Historische Matrix verändert")
    with path.open(newline="") as stream:
        return unique((v["Anforderung"], v) for v in csv.DictReader(stream))


def fields(record, names, context):
    for name in names:
        require(isinstance(record.get(name), str) and record[name].strip(), f"{context}: {name} fehlt")


def relation(keys, allowed, context, empty=False):
    require(isinstance(keys, list) and (empty or keys) and len(set(keys)) == len(keys),
            f"{context}: leere oder doppelte Beziehung")
    require(not set(keys) - set(allowed), f"{context}: unbekannte Verweise {sorted(set(keys)-set(allowed))}")


def sections(folder, kind, labels=()):
    for path in sorted((DOC / folder).glob("*.md")):
        text = regular(path).read_text()
        chunks = re.split(r"^## ", text, flags=re.M)
        require(len(chunks) > 1, f"{path}: keine Abschnitte")
        for chunk in chunks[1:]:
            title, _, tail = chunk.partition("\n")
            key, sep, title = title.partition(" · ")
            require(sep and title.strip(), f"{path}: Titel fehlt {key}")
            if kind:
                require(re.fullmatch(kind + r"-(?!0000)\d{4}", key), f"Ungültige ID {key}")
            match = re.fullmatch(r"```yaml\n(.+?)\n```\s*(.+)", tail.strip(), re.S)
            require(match, f"{key}: Metadaten oder Text fehlen")
            meta = yaml.load(match[1], Loader=StrictLoader)
            require(isinstance(meta, dict), f"{key}: ungültige Metadaten")
            body = match[2].strip()
            record = dict(meta, id=key, title=title, path=relative(path), body=body)
            for label in labels:
                require(re.search(rf"^\*\*{label}\*\* +\S", body, re.M), f"{key}: {label} fehlt")
            yield key, record


def check_rules(rules, old):
    require(set(old) <= rules.keys(), f"Verlorene IDs: {sorted(set(old)-rules.keys())}")
    history = read("herkunft")
    require(set(history["chapters"]) == {str(i) for i in range(1, 47)}
            and history["rules"].keys() == old.keys(), "Unvollständige Kapitelzuordnung")
    children = defaultdict(list)
    for key, rule in rules.items():
        area = rule.get("area")
        require(area in AREAS, f"{key}: Bereich fehlt")
        require(key in old or re.fullmatch(rf"REQ-{area}-(?!0000)\d{{4}}", key), f"Ungültige ID {key}")
        fields(rule, ["scope", "status", "origin"], key)
        require(rule["status"] in {"Gruppe", "Zielvertrag", "verbindlich", "offen", "historisch", "abgelöst"},
                f"{key}: Status unbekannt")
        if key in old or rule.get("parent"):
            require(history["rules"].get(rule.get("parent", key)) == [rule.get("chapter"), rule["origin"]],
                    f"{key}: Herkunft")
        else:
            require(rule["origin"] in {"SRC-0003", "SRC-0004", "SRC-0005"}, f"{key}: unbelegte Quelle")
        if rule.get("parent"):
            parent = rule["parent"]
            require(parent in rules and rules[parent]["status"] == "Gruppe" and key != parent,
                    f"{key}: ungültige Gruppe {parent}")
            children[parent].append(key)
        if rule["status"] == "abgelöst":
            relation(rule.get("successors"), rules.keys() - {key}, key)
        if rule["status"] != "Gruppe":
            clause, sep, criterion = rule["body"].partition("**Abnahme**")
            require(clause.strip() and sep and criterion.strip(), f"{key}: Verpflichtung oder Abnahme fehlt")
    for key, rule in rules.items():
        require(rule["status"] != "Gruppe" or children[key], f"{key}: verwaiste Gruppe")
    return children


def check_tests(items, found, rules):
    indexed = unique((t["id"], t) for t in items)
    seen = set()
    for key, t in indexed.items():
        require(re.fullmatch(r"TEST-(?!00000)\d{5}", key), f"Ungültige Test-ID {key}")
        fields(t, ["path", "symbol", "expect", "kind"], key)
        locator = t["path"] + "::" + t["symbol"]
        require(locator in found and locator not in seen, f"{key}: unbekannter oder doppelter Test {locator}")
        seen.add(locator)
        require(t["kind"] in KINDS, f"{key}: Nachweisart unbekannt")
        relation(t["requirements"], rules, key, empty=t["kind"] == "infrastruktur")
        relation(t["related"], indexed.keys() - {key}, key, empty=True)
        for link in t["related"]:
            require(key in indexed[link]["related"], f"{key}: Rückverweis von {link} fehlt")
        t["line"] = found[locator]["line"]
    require(seen == found.keys(), f"Nicht zugeordnete Tests: {sorted(found.keys() - seen)}")
    return indexed


def check_ids(ids, active, prior=None):
    for key, row in (prior or {}).items():
        require(key in ids and ids[key]["initial"] == row["initial"], f"{key}: ID gelöscht oder wiederverwendet")
        require(not row.get("retired") or ids[key].get("retired"), f"{key}: wiederbelebte ID")
    for key, row in ids.items():
        fields(row, ["initial"], key)
        if row.get("retired"):
            require(key not in active, f"{key}: reservierte ID wiederverwendet")
            fields(row, ["reason"], key)
            relation(row.get("successors"), active, key, empty=True)
        else:
            require(key in active, f"{key}: verwaiste ID")
            name = active[key]
            require(name == row.get("renamed", row["initial"]), f"{key}: Umbenennung nicht dokumentiert")
    require(not active.keys() - ids.keys(), f"IDs nicht reserviert: {sorted(active.keys()-ids.keys())}")


def prior_ids(base):
    if base == "HEAD":
        base = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if not base:
        return {}
    require(re.fullmatch(r"[a-f0-9]{40}", base), "Vergleich benötigt einen vollständigen Git-Hash")
    path = relative(REG / "ids.json")
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True)
    if not git("ls-tree", base, "--", path):
        return {}
    return json.loads(git("show", base + ":" + path), object_pairs_hook=unique)


def check_scenarios(scenarios, original):
    require(set(scenarios) == {f"AT-{i:02}" for i in range(1, 38)}, "AT-Bestand unvollständig")
    for key, item in scenarios.items():
        fields(item, ["setup", "expected"], key)
        relation(item["requirements"], original, key)
        required = {k for k, row in original.items() if row["Angeforderte_Pruefung"] == key}
        require(required == set(item["requirements"]), f"{key}: ursprüngliche AT-Beziehung verändert")
        item["additional"] = [k for k, row in original.items() if key in row["Ergaenzende_Pruefungen"]]


def indices(rows, rules):
    mapping = defaultdict(list)
    for key, row in rows.items():
        relation(row["requirements"], rules, key, empty=row.get("kind") == "infrastruktur")
        for ref in row["requirements"]:
            mapping[ref].append(key)
    return mapping


def check_mentions(text, names, context):
    prefixes = {key.split("-")[0] for key in names}
    for ref in re.findall(r"\b[A-Z]+-(?:[A-Z]+-)?[0-9]+\b", text):
        if ref.partition("-")[0] in prefixes:
            require(ref in names, f"{context}: unbekannter Textverweis {ref}")


def check_p0(rows, rules, tests):
    initial = set("ACT-03 ACT-07 PWM-03 HYD-01 HYD-02 PMP-02 SET-07 NFR-04 NFR-05 SAFE-01 "
                  "SAFE-07 SAFE-08 RUN-01 REQ-SAFE-0102 NFR-02 ARC-03 ARC-04".split())
    require(initial <= rows.keys(), "P0-Ausgangsbestand unvollständig")
    for key, row in rows.items():
        require(key in rules, f"{key}: unbekannte P0-Regel")
        fields(row, ["proof"], key)
        relation(row["tests"], rules[key]["tests"], key)
        require(all(tests[t]["kind"] == "direkt" for t in row["tests"]),
                f"{key}: P0-Beleg muss direkt sein")
        for field in ("software", "site"):
            value = row[field]
            require(isinstance(value, str) and (not value or value.strip()), f"{key}: {field}")
        require(not {"manuell", "extern"}.intersection(rules[key]["evidence"]) or row["site"],
                f"{key}: gesonderter Nachweis fehlt")


def build(base=None):
    original = baseline()
    rules = unique(sections("fachbereiche", ""))
    children = check_rules(rules, original)
    uses = unique(sections("anwendungsfaelle", "UC", UC))
    decisions = unique(sections("architekturentscheidungen", "ADR", ADR))
    scenarios = unique((s["id"], s) for s in read("szenarien"))
    check_scenarios(scenarios, original)
    symbols, found = scan()
    links = read("implementierung")
    require(links.keys() <= rules.keys(), "Unbekannte Anforderung im Implementierungsregister")
    tests = check_tests(read("tests") + read("werkzeugtests"), found, rules)
    from scripts.test_selection.policy import classify
    browser_titles = set()
    for test in tests.values():
        test.update(classify(test))
        require(test["group"] != "unknown", f'{test["id"]}: Fachgruppe fehlt')
        if not test["path"].endswith(".py"):
            require(test["symbol"] not in browser_titles, f'{test["id"]}: Browsername nicht eindeutig')
            browser_titles.add(test["symbol"])
    checks = unique((s["id"], s) for s in read("verfahren"))
    for key, check in checks.items():
        require(re.fullmatch(r"CHECK-(?!0000)\d{4}", key), f"Ungültige Prüf-ID {key}")
        fields(check, ["title", "kind", "procedure", "expect"], key)
        require(check["kind"] in {"manuell", "extern", "CI"}, f"{key}: Prüfart")
        if check["kind"] == "CI":
            require(check["procedure"] in (ROOT / ".github/workflows/test.yml").read_text(),
                    f"{key}: CI-Befehl fehlt")
    lookup = {name: indices(rows, rules) for name, rows in
              [("uses", uses), ("decisions", decisions), ("tests", tests), ("checks", checks)]}
    for key, rule in rules.items():
        group = rule.get("parent", key)
        for name, index in lookup.items():
            rule[name] = sorted(set(index[key] + (index[group] if name in {"uses", "decisions"} else [])))
        require(rule["uses"], f"{key}: kein Anwendungsfall")
        rule["symbols"] = links.get(key, links.get(group))
        relation(rule["symbols"], symbols, key, empty=True)
        rule["children"] = children[key]
        rule["scenarios"] = [k for k, s in scenarios.items() if group in s["requirements"] + s["additional"]]
        rule["source"] = "SRC-0001" if rule["origin"] in {"U", "S"} else rule["origin"]
        rule["evidence"] = sorted({tests[i]["kind"] for i in rule["tests"]} |
                                  {checks[i]["kind"] for i in rule["checks"]})
    for key, adr in decisions.items():
        for field in ("tests", "symbols", "checks"):
            adr[field] = sorted({x for k in rules if key in rules[k]["decisions"] for x in rules[k][field]})
        require(adr["symbols"] and (adr["tests"] or adr["checks"]), f"{key}: unverbundene Entscheidung")
    src = regular(DOC / "quellen.md").read_text()
    names = unique((k, row["title"]) for group in (uses, decisions, rules, checks) for k,row in group.items())
    names.update(unique((m[1],m[2]) for m in re.finditer(r"^## (SRC-\d{4}) · (.+)$",src,re.M)))
    names.update(unique((m[1],m[2]) for m in re.finditer(r"^\| (ISSUE-\d{4}) \| ([^|]+) \|",src,re.M)))
    questions = unique((m[1], m[2]) for m in re.finditer(r"^\| (H-\d{2}) · ([^|]+) \|",src,re.M))
    require({f"H-{i:02}" for i in range(1,11)} <= questions.keys(), "Historische Frage fehlt")
    names.update(questions)
    require({r["source"] for r in rules.values()} <= names.keys(), "Unbekannte Regelquelle")
    names.update({k:v["path"]+"::"+v["symbol"] for k,v in tests.items()})
    names.update({k:k for k in scenarios})
    for row in [*rules.values(), *uses.values(), *decisions.values()]:
        check_mentions(row["body"], names, row["id"])
    check_mentions(src, names, "Quellen")
    entries = {"chapters":read("herkunft")["chapters"], "rules":rules, "uses":uses, "decisions":decisions, "tests":tests, "checks":checks,
               "scenarios":scenarios, "symbols":{k:symbols[k] for k in sorted({s for r in rules.values() for s in r["symbols"]})}}
    entries["p0"] = read("p0")
    check_p0(entries["p0"], rules, tests)
    return entries, names, found
