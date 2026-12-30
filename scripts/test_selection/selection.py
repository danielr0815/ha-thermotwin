"""Conservative change analysis. This is a prioritizer, never a release gate."""
import ast
from collections import defaultdict
from difflib import SequenceMatcher
from functools import lru_cache
import hashlib
from pathlib import Path
import subprocess

from scripts.requirements_docs.inventory import js_symbols, python_symbols, node_tests, scan
from .core_version import pinned_core
from .metrics import REGISTER, ROOT, read
from .policy import BOUNDARIES, CRITICAL, INTEGRATIONS, LIFECYCLE, SAFETY, WITNESSES, classify, domain


def git(*args):
    return subprocess.check_output(["git", *args])


def resolve(rev):
    return git("rev-parse", "--verify", "--end-of-options", rev + "^{commit}").decode().strip()


def files(*args):
    return {p.decode() for p in git(*args).split(b"\0") if p}


def changes(base, head=None):
    before = resolve(base)
    after = [resolve(head)] if head else []
    paths = files("diff", "--no-renames", "--name-only", "-z", before, *after, "--")
    if not head:
        paths |= files("ls-files", "-z", "--others", "--exclude-standard")
    return before, next(iter(after), None), sorted(paths)


def fingerprint():
    digest = hashlib.sha256(resolve("HEAD").encode())
    for name in sorted(files("ls-files", "-z", "--cached", "--others", "--exclude-standard")):
        path = Path(name)
        digest.update(name.encode() + b"\0")
        if path.is_symlink():
            digest.update(str(path.readlink()).encode())
        elif path.is_file():
            digest.update(hashlib.sha256(path.read_bytes()).digest())
        else:
            digest.update(b"missing")
    return digest.hexdigest()


def source(rev, path):
    if rev:
        return subprocess.run(["git", "show", rev + ":" + path], stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, check=True).stdout.decode()
    return Path(path).read_text()


def affected_symbols(path, before, after, *, registered=None):
    """Both sides are needed for decorators, renamed and deleted methods."""
    old, new = before.splitlines(), after.splitlines()
    result = set()
    for lines, side in ((old, 1), (new, 3)):
        if path.endswith(".py"):
            spans = list(python_symbols("\n".join(lines)))
        elif path.startswith("tests/"):
            spans = list(node_tests("\n".join(lines)))
        else:
            declarations = list(js_symbols("\n".join(lines)))
            spans = []
            for name, first, _ in declarations:
                # A declaration never owns a later sibling, class terminator
                # or module statement. Ambiguous JS layout must widen the plan.
                if lines[first-1].startswith(("class ", "export class ")):
                    spans.append((name, first, first))
                    continue
                indent = len(lines[first-1]) - len(lines[first-1].lstrip())
                end = first
                for index in range(first, len(lines)):
                    line = lines[index]
                    if line.strip() and len(line) - len(line.lstrip()) <= indent:
                        if line.strip() == "}" and len(line) - len(line.lstrip()) == indent:
                            end = index + 1
                        break
                    end = index + 1
                spans.append((name, first, end))
        for op in SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
            if op[0] == "equal":
                continue
            start, end = op[side:side+2]
            if end > start:
                result.update(name for name, first, last in spans if start < last and end >= first)
                if registered is not None:
                    for line in range(start+1, end+1):
                        inner = [name for name, first, last in spans if first <= line <= last]
                        if not inner or inner[-1] not in registered:
                            result.add("<unmapped>")
                            break
    return result


def importers():
    paths = sorted(p for tree in ("tests", "scripts", "custom_components/thermotwin", "examples")
                   for p in Path(tree).rglob("*.py") if "__pycache__" not in p.parts)
    names = {str(p.with_suffix("")).replace("/", ".").removesuffix(".__init__"): str(p) for p in paths}
    names.update({p.stem: str(p) for p in paths if p.parts[0] == "tests"})
    graph = defaultdict(set)
    for p in paths:
        for node in ast.walk(ast.parse(p.read_text())):
            if isinstance(node, ast.Import):
                dependencies = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                prefix = list(p.parts[:-node.level]) if node.level else []
                owner = ".".join(prefix + ([node.module] if node.module else []))
                dependencies = [owner] + [owner + "." + alias.name for alias in node.names]
            else:
                continue
            for key in dependencies:
                if key in names:
                    graph[names[key]].add(str(p))
    return graph


def transitive(graph, paths):
    seen = set(paths)
    queue = list(paths)
    while queue:
        for other in graph.get(queue.pop(), ()):
            if other not in seen:
                seen.add(other)
                queue.append(other)
    return seen


@lru_cache(maxsize=1)
def inventory():
    data = read(REGISTER)
    _, found = scan()
    tests = data["tests"]
    expected = {t["path"] + "::" + t["symbol"] for t in tests.values()}
    if any(t["runtime"].endswith("chromium") for t in tests.values() if t["path"].endswith(".py")):
        raise ValueError("Testlaufzeit widerspricht dem Register")
    if expected != found.keys():
        raise ValueError(f"Testregister unvollständig, Vertrag aktualisieren: {sorted(expected ^ found.keys())[:5]}")
    for t in tests.values():
        t.update(classify(t))
    return data, importers()


def costs():
    path = ROOT / "report.json"
    if not path.exists():
        return {}
    result = {}
    local_core = f"local/{pinned_core()}/"
    for key, row in read(path)["tests"].items():
        if key.startswith((local_core, "local/independent/")):
            result[key.split("/")[-1]] = max(row["p95"], row["median"])
    return result


def choose(before, after, paths):
    if not paths:
        raise ValueError("Keine Änderungen. Eine Basis angeben oder full verwenden.")
    data, graph = inventory()
    tests = data["tests"]
    reasons = defaultdict(set)
    expanded, themes, exact, touched, symbols = set(), set(), set(), set(), {}
    costs_by_id = costs()
    dependents = transitive(graph, paths)
    for path in paths:
        group = domain(path)
        if path.startswith("tests/"):
            touched.add(path)
        elif not path.startswith(("scripts/", "custom_components/thermotwin/")):
            group = None
        if not group or path.endswith("conftest.py"):
            expanded.add("unbekannter Eingriff: " + path)
        else:
            themes.add(group)
        if not path.startswith("tests/") and (group in CRITICAL or Path(path).stem in LIFECYCLE):
            expanded.add("gemeinsame Betriebsgrenze: " + path)
        if path.endswith((".py", ".js", ".mjs")):
            try:
                registered = {s.split("::")[1] for s in data["symbols"] if s.startswith(path + "::")}
                names = affected_symbols(path, source(before, path), source(after, path),
                                         registered=None if path in touched else registered)
            except (subprocess.CalledProcessError, OSError, UnicodeError, SyntaxError):
                expanded.add("neue, entfernte oder nicht lesbare Datei: " + path)
                continue
            symbols[path] = sorted(names)
            if path in touched:
                exact.update(k for k, t in tests.items() if t["path"] == path and t["symbol"] in names)
            elif "<unmapped>" in names or not names:
                # Registry covers public symbols, not every helper.
                expanded.add("kein direkter Symbolnachweis: " + path)
    boundaries = set().union(*(BOUNDARIES.get(g, set()) for g in themes))
    for k, test in tests.items():
        path, group = test["path"], test["group"]
        if path in touched:
            reasons[k].add("geänderte Definition" if k in exact else "gleiche Testdatei / gemeinsame Vorbereitung")
        if path in dependents - touched:
            reasons[k].add("abhängiger Import")
        if group in themes:
            reasons[k].add("Fachgruppe " + group)
        if group in boundaries:
            reasons[k].add("Integrationsgrenze " + group)
        if group == "unknown":
            expanded.add("Test ohne Fachgruppe: " + k)
    direct = set()
    for rid, rule in data["rules"].items():
        for key in rule["symbols"]:
            file, name = key.split("::")
            if file not in paths:
                continue
            hit = name in symbols.get(file, ())
            for test_id in rule["tests"]:
                if hit and tests[test_id]["kind"] == "direkt":
                    direct.add(test_id)
                reasons[test_id].add(rid + (" · " + name if hit else " · Modul " + file))
    bridges = {"TEST-00009"}
    reasons["TEST-00009"].add("HA-Neuladen ohne Dienstaufruf")
    for group in themes:
        for number in INTEGRATIONS.get(group, ()):
            key = f"TEST-{number:05}"
            bridges.add(key)
            reasons[key].add("gezielte Integration " + group)
    for k in sorted(set(reasons)):
        for other in tests[k]["related"]:
            reasons[other].add("Regression zu " + k)
    targeted = set(reasons)
    # A fixture import from another test file is a real test dependency.
    # An indirect path via the HA bootstrap alone is too broad for dev.
    helper_consumers = transitive(graph, touched)
    immediate = {p for changed in paths for p in graph.get(changed, ())}
    priority = bridges | direct | exact
    priority.update(link for k in direct | exact for link in tests[k]["related"])
    if expanded or not reasons:
        if not reasons:
            expanded.add("keine Zuordnung")
        for k in tests:
            reasons[k].add("Vollprüfung erforderlich")
    anchors = [f"TEST-{i:05}" for i in SAFETY]
    for g in sorted(themes):
        anchors.extend(f"TEST-{i:05}" for i in WITNESSES[g])
    for key in anchors:
        reasons[key].add("Sicherheits- oder Fachreferenz")
    # Include one fast witness per changed domain first. All overflow is deferred.
    preferred = {f"TEST-{WITNESSES[g][0]:05}" for g in themes}
    def weight(k):
        return costs_by_id.get(k, 3 if tests[k]["runtime"] == "chromium" else .25)
    def rank(k):
        return (-1 if k in anchors[:3] else 0 if k in preferred else 1 if k in exact else 2 if k in anchors else
                3 if k in direct else 4 if tests[k]["group"] in themes else 5, weight(k), k)
    # 7 s for case bodies, leaving 23 s for interpreter, analysis and browser setup.
    selected, budget, slots = {}, 7.0, 40
    for k in sorted(reasons, key=rank):
        test = tests[k]
        stage = test["stage"]
        if stage == "integration" and not (
            k in priority or test["group"] in themes or test["path"] in immediate
            or test["path"] in helper_consumers
        ):
            stage = "feature"
            reasons[k].add("weiterer Bezug · erweiterte Prüfung")
        if k not in targeted and k not in anchors:
            stage = "feature"
        if stage == "quick":
            if (test["runtime"] == "chromium" and "frontend" not in themes) or rank(k)[0] > 4 or ((weight(k) > budget or not slots) and k not in anchors[:3]):
                stage = "feature"
            else:
                budget -= weight(k)
                slots = max(0, slots - 1)
        if stage == "feature" and (k in exact or test["path"] in helper_consumers):
            stage = "integration"
            reasons[k].add("geänderte Tests samt Vorbereitungen vollständig nachholen")
        selected[k] = dict(test, stage=stage, reasons=sorted(reasons[k]), estimated_s=costs_by_id.get(k))
    return dict(base=before, head=after, paths=paths, symbols=symbols,
                full_required=sorted(expanded), tests=selected)

