"""Reproducible, navigable projections. All links start in the generated directory."""
from __future__ import annotations

from collections import Counter, defaultdict
import csv
import io
import json
import re
from html import escape

from .inventory import OUT, DOC, ROOT, relative, require


def block(key, title, level=2):
    return f'\n<a id="{key}"></a>\n\n{"#"*level} {key} · {title}\n'


def url(key):
    page = "nachweismatrix" if key.startswith(("TEST-", "CHECK-")) else "gesamt"
    return f"[{key}]({page}.md#{key})"


def links(keys):
    return " · ".join(url(k) for k in keys) or "—"


def link_to(key, line):
    path, symbol = key.split("::", 1)
    return f"[`{symbol.replace('`','')}`](../../../{path}#L{line})"


def source(item):
    return f"[Quelle](../../../{item['path']})"


def overview(data):
    lines = ["# ThermoTwin · Gesamtansicht", "",
             "Erzeugt aus den [Fachquellen](../README.md). Änderungen dort pflegen.",
             "[Systemgrenzen](../systemgrenzen.md) · [Begriffe](../begriffe.md) · "
             "[Quellen und offene Fragen](../quellen.md) · [Nachweisindex](nachweismatrix.md) · [Lücken](luecken.md)", "",
             "## Inhalt", ""]
    lines.append("- [Ursprüngliche Kapitel](#kapitel)")
    chunks = ['\n<a id="kapitel"></a>\n\n## Ursprüngliche Kapitel\n',
              "Abschnitte ohne eigene Regel dokumentieren den Kontext. "
              "Die Prüfaufbauten stehen unter [Abnahmeszenarien](#scenarios)."]
    for number, title in data["chapters"].items():
        keys = [k for k, r in data["rules"].items() if str(r.get("chapter")) == number and not r.get("parent")]
        chunks += [f'\n<a id="kapitel-{number}"></a>\n\n### {number} {title}\n',
                   links(keys) if keys else "Kontext oder Prüfabschnitt ohne eigene Regel-ID."]
    for group, heading in (("uses", "Abläufe"), ("rules", "Anforderungen"),
                           ("decisions", "Architekturentscheidungen"), ("scenarios", "Abnahmeszenarien")):
        lines.append(f"- [{heading}](#{group})")
        chunks.append(f'\n<a id="{group}"></a>\n\n## {heading}\n')
        last = None
        for key, row in data[group].items():
            title = row.get("title", "Prüfaufbau und Erwartung")
            if group == "rules" and last != row["path"]:
                last = row["path"]
                label = (ROOT / last).read_text().splitlines()[0].lstrip("# ")
                lines.append(f"  - [{label}](#{key})")
                chunks.append(f"\n### {label}\n")
            chunks.append(block(key, title, 4 if group == "rules" else 3))
            if group == "scenarios":
                chunks += ["**Aufbau** " + row["setup"], "", "**Erwartung** " + row["expected"], "",
                           "Original · " + links(row["requirements"]), "", "Ergänzend · " + links(row["additional"])]
                continue
            if group == "rules":
                provenance = f"{row['source']} · {row['origin']} · [Kapitel {row['chapter']}](#kapitel-{row['chapter']})" if "chapter" in row else row["source"]
                chunks += [f"*{row['status']} · {row['area']} · {row['scope']}*", "",
                           f"{source(row)} · {provenance} · [Nachweise](nachweismatrix.md#{key})", "", row["body"], "",
                           "Anwendungsfälle · " + links(row["uses"]), "", "Entscheidungen · " + links(row["decisions"]),
                           "", "Abnahme · " + links(row["scenarios"])]
                for field, name in (("children","Teilregeln"), ("successors","Nachfolger")):
                    if row.get(field):
                        chunks += ["", name + " · " + links(row[field])]
                if row.get("parent"):
                    chunks += ["", "Ursprung · " + url(row["parent"])]
            else:
                chunks += [row["body"], "", source(row) + " · " + links(row["requirements"])]
                if group == "decisions":
                    chunks += ["", f"[Implementierung und Prüfbezüge](nachweismatrix.md#{key})"]
    return "\n".join(lines + chunks) + "\n"


def matrix(data):
    rows = ["# Nachweise in beiden Richtungen", "",
            "[Vertrag](gesamt.md) · [Lücken](luecken.md) · [Tests](#tests) · [Verfahren](#verfahren) · "
            "[Symbolindex](#symbole) · [CSV](nachweismatrix.csv)", "",
            "Symbole zeigen Einstiegspunkte. Bei Gruppen sind die Symbole der Teilregeln zunächst Suchräume der Gruppe. "
            "Ein direkter Test belegt nur die angegebene Erwartung. Verweise einer Entscheidung sind aus ihren Regeln abgeleitet."]
    rev = defaultdict(list)
    file = io.StringIO(newline="")
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(["ID","Titel","Geltung","UC","ADR","AT","Symbole","Tests","Verfahren","Nachweisarten"])
    for group in ("rules", "decisions"):
        for key, row in data[group].items():
            for sym in row["symbols"]:
                rev[sym].append(key)
            rows.extend([block(key,row["title"]), url(key) + " · " + (" · ".join(
                link_to(s, data["symbols"][s]) for s in row["symbols"]) or "Kein Symbol zugeordnet"), ""])
            by_kind = defaultdict(list)
            for ref in row["tests"] + row["checks"]:
                by_kind[(data["tests"].get(ref) or data["checks"][ref])["kind"]].append(ref)
            rows.extend(f"- {kind} · {links(keys)}" for kind,keys in sorted(by_kind.items()))
            if not by_kind:
                rows.append("Keine eigene Prüfkante.")
            if group == "rules":
                writer.writerow([key,row["title"],row["status"],*(" ".join(row[k]) for k in
                                 ("uses","decisions","scenarios","symbols","tests","checks","evidence"))])
    for name, anchor, title in (("tests","tests","Tests"),("checks","verfahren","Weitere Prüfverfahren")):
        rows.append(f'\n<a id="{anchor}"></a>\n\n## {title}')
        for key, row in data[name].items():
            if name == "tests":
                locator = row["path"]+"::"+row["symbol"]
                ref = link_to(locator, row["line"])
                head = row["path"].split("/")[-1]
            else:
                ref = row["procedure"]
                head = row["title"]
            rows += [block(key, head, 3), row["kind"]+" · "+ref, "", row["expect"], "",
                     "Prüfbezug · " + links(row["requirements"])]
            if row.get("related"):
                rows.extend(["", "Verwandt · " + links(row["related"])])
    rows.append('\n<a id="symbole"></a>\n\n## Implementierung und Rückverweise\n')
    for sym in sorted(rev):
        rows.append(f"- {sym.split('::')[0]} · {link_to(sym,data['symbols'][sym])} · {links(rev[sym])}")
    return "\n".join(rows)+"\n", file.getvalue()


def priority(key):
    if key.startswith(("SAFE-", "ARC-", "RUN-", "ACT-", "HYD-", "REQ-SAFE-")) or key in {
        "SET-07", "API-04", "NFR-02", "PWM-03", "NFR-04", "NFR-05", "COM-03", "PMP-02"}:
        return "P0"
    if key.startswith(("UI-", "SCH-", "OCC-", "OVR-")):
        return "P2"
    return "P1"


def gaps(data):
    groups = defaultdict(list)
    counts, test_counts = Counter(), Counter(t["kind"] for t in data["tests"].values())
    for key, row in data["rules"].items():
        if row["status"] in {"Gruppe", "historisch", "abgelöst"}:
            continue
        ev = row["evidence"]
        counts.update(ev)
        if "direkt" not in ev:
            counts["ohne direkten Test"] += 1
        if not ev:
            counts["ohne Zuordnung"] += 1
        reasons = []
        if "direkt" not in ev:
            reasons.append("direkter Test fehlt" if ev else "keine Prüfzuordnung")
        assessment = data["p0"].get(key)
        if assessment:
            if assessment["software"]:
                reasons.append("Softwarelücke")
            if assessment["site"]:
                reasons.append("Installationsnachweis offen")
            if reasons:
                reasons.append(f"[Prüfumfang](p0.md#{key})")
        if not row["symbols"]:
            reasons.append("kein Implementierungssymbol")
        if not assessment and ("extern" in ev or "manuell" in ev):
            reasons.append("gesonderter Ergebnisbeleg erforderlich")
        if row["status"] == "offen":
            reasons.append("Entscheidung offen")
        if reasons:
            groups[priority(row.get("parent",key))].append(f"- {url(key)} · {row['title']} — {', '.join(reasons)}")
    output = ["# Nachweisstand und Lücken", "",
              "Priorität für die Nachprüfung, keine Produkteinstufung. P0 betrifft Schutz, Integrität oder Zuständigkeit. "
              "P1 betrifft Funktionen und Betrieb. P2 betrifft Bedienung und Programme. "
              "Jede Regel kann mehrere Nachweisarten haben. Gruppen und abgelöste Aussagen sind aus den Regelzahlen ausgenommen.",
              "", "Ein direkter Teilnachweis ist keine Gesamtabnahme. CI bezeichnet ein Verfahren, keinen aktuellen Lauferfolg. "
              "Externe Belege bleiben außerhalb des Repositories. Weitere [Konflikte](../quellen.md) separat prüfen.", "",
              "[P0-Prüfstand einschließlich abgeschlossener Fälle](p0.md)", "",
              f"Testdefinitionen insgesamt · {len(data['tests'])}", ""]
    for category, values in (("Testdefinitionen",test_counts),("Regeln",counts)):
        output.extend(f"- {category} · {name} · {value}" for name,value in sorted(values.items()))
    for p in ("P0","P1","P2"):
        output.extend(["",f"## {p} · {len(groups[p])}", "", *groups[p]])
    return "\n".join(output)+"\n"


def p0_report(data):
    rows = data["p0"]
    counts = Counter((bool(r["software"]), bool(r["site"])) for r in rows.values())
    lines = ["# P0 · Prüfstand und verbleibende Nachweise", "",
             "Die Tabelle trennt den geprüften Softwareumfang von Voraussetzungen der konkreten Installation. "
             "Eine Testzuordnung ist kein Laufprotokoll. Kein Eintrag erteilt eine Schaltfreigabe.", "",
             "[Prüfablauf und Protokollvorlage](../abnahme.md) · [Alle Prioritäten](luecken.md)", "",
             f"Von {len(rows)} Ausgangspunkten sind {counts[False, False]} im virtuellen Geltungsbereich abgeschlossen. "
             f"Bei {counts[False, True]} fehlt allein der Installationsnachweis. "
             f"Bei {counts[True, False]} fehlt allein Software. "
             f"Bei {counts[True, True]} ist beides offen.", "",
             "| Regel | Software | Installation |", "|---|---|---|"]
    details = []
    for key, row in sorted(rows.items()):
        title = data["rules"][key]["title"]
        code = "offen" if row["software"] else "virtuell geprüft"
        site = "offen" if row["site"] else "kein eigener Nachweis"
        lines.append(f"| [{key} · {title}](#{key}) | {code} | {site} |")
        details.extend([block(key, title), url(key) + " · " + links(row["tests"]), "", row["proof"]])
        for field, title in (("software", "Offene Softwarearbeit"), ("site", "Nachweis am Standort")):
            if row[field]:
                details.extend(["", f"**{title}** " + row[field]])
    return "\n".join(lines + details) + "\n"


def outputs(data):
    index, table = matrix(data)
    return {OUT / "p0.md":p0_report(data), OUT / "gesamt.md":overview(data), OUT / "nachweismatrix.md":index,
            OUT / "nachweismatrix.csv":table, OUT / "luecken.md":gaps(data),
            OUT / "register.json":json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True)+"\n"}
