"""Locate definitions without importing integration or test code."""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/anforderungen"
REG = DOC / "register"
OUT = DOC / "generiert"
COMPONENT = ROOT / "custom_components/thermotwin"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def regular(path, parent=ROOT):
    require(path.is_relative_to(parent) and path.resolve() == path and path.is_file(),
            f"Keine reguläre Projektdatei: {path}")
    return path


def unique(pairs):
    row = {}
    for key, value in pairs:
        require(key not in row, f"Doppelter Schlüssel {key}")
        row[key] = value
    return row


def read(name):
    return json.loads(regular(REG / (name + ".json")).read_text(), object_pairs_hook=unique)


def relative(path):
    return path.relative_to(ROOT).as_posix()


def python_symbols(text):
    def visit(body, prefix=""):
        for node in body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                key = prefix + node.name
                yield key, min(x.lineno for x in [node, *node.decorator_list]), node.end_lineno
                if isinstance(node, ast.ClassDef):
                    yield from visit(node.body, key + ".")
    yield from visit(ast.parse(text).body)


def js_symbols(text):
    """Only registered declaration forms at module and class scope, no substring matching."""
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m[0].count("\n"), text, flags=re.S)
    owner = None
    for i, line in enumerate(text.splitlines(), 1):
        if line.startswith("}"):
            owner = None
        if match := re.match(r"^(?:export )?class (\w+)\b", line):
            owner = match[1]
            yield owner, i, i
        elif match := re.match(r"^(?:export )?(?:async )?function (\w+)\(", line):
            yield match[1], i, i
        elif owner and (match := re.match(r"^  (?:(?:async|get|set|static) )*(\w+)\(", line)):
            yield owner + "." + match[1], i, i


def node_tests(text):
    # The suite uses top-level named calls. Fail closed on new declaration forms.
    if "node:test" in text:
        require(re.findall(r"^import .*?from ['\"]node:test['\"];?", text, re.M)
                in (['import {test} from "node:test";'], ['import {after, before, test} from "node:test";']), "Unbekannter Node-Testimport")
    lines = text.splitlines()
    for i, line in enumerate(lines, 1):
        if re.match(r"^\s*test\s*[.(]", line):
            m = re.match(r'^test\(("(?:[^"\\]|\\.)*"),\s*', line)
            require(m, f"Unbekannte Node-Testdeklaration in Zeile {i}")
            end = next((j for j in range(i, len(lines)) if lines[j] == "});"), None)
            require(end is not None, f"Testende fehlt in Zeile {i}")
            yield json.loads(m[1]), i, end + 1


def scan():
    symbols, tests = {}, {}
    for base in (COMPONENT, ROOT / "examples", ROOT / "scripts", ROOT / "tests"):
        for path in sorted(base.rglob("*")):
            if path.suffix not in {".mjs", ".js", ".py"} or "__pycache__" in path.parts:
                continue
            text = regular(path).read_text()
            rel = relative(path)
            is_test = base.name == "tests"
            if path.suffix == ".py":
                definitions = python_symbols(text)
            else:
                definitions = node_tests(text) if is_test else js_symbols(text)
            lines = text.splitlines()
            for name, first, last in definitions:
                key = rel + "::" + name
                if is_test and (path.suffix != ".py" or name.split(".")[-1].startswith("test_")):
                    require(key not in tests, f"Doppelter Test {key}")
                    tests[key] = {"line": first, "hash": digest("\n".join(lines[first-1:last]))}
                elif not is_test:
                    symbols[key] = first
    return symbols, tests


def collect(tests):
    """Compare actual pytest cases (including parametrizations) against static definitions."""
    result = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "tests"],
        cwd=ROOT, text=True, capture_output=True, check=False,
    )
    require(result.returncode == 0, "pytest-Sammlung fehlgeschlagen: " + (result.stdout + result.stderr)[-800:])
    cases = {}
    for line in result.stdout.splitlines():
        if line.startswith("tests/") and "::" in line:
            path, spec = line.split("::", 1)
            key = path + "::" + spec.partition("[")[0].replace("::", ".")
            cases.setdefault(key, []).append(line)
    py = {k for k in tests if k.partition("::")[0].endswith(".py")}
    require(py == cases.keys(), f"pytest und Register unterscheiden sich: {sorted(py ^ cases.keys())}")
    return cases
