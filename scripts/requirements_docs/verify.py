"""Offline checks for links, source boundaries and immutable outputs."""
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

from .inventory import DOC, ROOT, relative, require, regular

PUBLIC = re.compile(
    r"(?i)(?:/(?:home|mnt|users)/[^\s]+/|[A-Z]:\\Users\\|"
    r"\b(?:10\.\d+|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d+\.\d+\b|"
    r"\b(?:bearer\s+[A-Za-z0-9._-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|eyJ[\w-]{10,}\.\S+)|"
    r"(?:^|[\s(\"'])(?:\.\./)*(?:docs/references/local|docs/planung|private|\.storage|\.codex-artifacts)/|"
    r"\b(?:sensor|switch|number|climate|binary_sensor|weather)\.[a-z0-9_]+\b)"
)


def public_text(path, text):
    hit = PUBLIC.search(text)
    require(not hit, f"{path}: möglicher privater Inhalt, Fundstelle lokal prüfen")


def anchors(text):
    result = set(re.findall(r'<a id="([^"]+)"></a>', text))
    for title in re.findall(r"^#+ (.+)$", text, re.M):
        result.add(re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-"))
    return result


def links(files, pending=()):
    cache = {p: anchors(text) for p,text in files.items()}
    for path, text in files.items():
        for dest in re.findall(r"\]\(([^)\n]+)\)", text):
            uri = urlsplit(dest)
            if uri.scheme:
                require(uri.scheme in {"http","https"} and uri.hostname and not uri.username,
                        f"{path}: ungültiger externer Verweis")
                continue
            require(not uri.netloc, f"{path}: unzulässiges Linkziel")
            target = (path.parent / unquote(uri.path)).resolve() if uri.path else path
            require(target.is_relative_to(ROOT) and (target in pending or target in files or target.exists()),
                    f"{path}: fehlender Link {dest}")
            if uri.fragment:
                if target not in cache:
                    raw = regular(target).read_text()
                    cache[target] = anchors(raw) if target.suffix == ".md" else {
                        f"L{i}" for i in range(1,len(raw.splitlines()) + 1)}
                require(unquote(uri.fragment) in cache[target], f"{path}: fehlendes Ziel {dest}")


def check_outputs(outputs):
    for path, text in outputs.items():
        require(path.is_file() and path.read_bytes() == text.encode(),
                f"Veraltete oder fehlende Ausgabe: {path.name}")


def boundaries(outputs):
    for p in (DOC, DOC/"register", DOC/"generiert"):
        require(p.resolve() == p, f"Umleitung unzulässig: {p}")
    for path, text in outputs.items():
        require(path.resolve() == path, f"Umleitung unzulässig: {path.name}")
        public_text(path.name, text)
    files = {path:text for path,text in outputs.items() if path.suffix==".md"}
    for path in [ROOT/"README.md", *sorted((ROOT/"docs/entwicklung").glob("*.md")), *sorted(DOC.rglob("*"))]:
        if path.is_dir() or path in outputs:
            continue
        require(path.suffix in {".md",".csv",".json"} and path.parent != DOC/"generiert",
                f"Unerwartete Datei {path}")
        content = regular(path).read_text()
        if path.is_relative_to(DOC):
            public_text(relative(path), content)
        if path.suffix == ".md":
            files[path] = content
    links(files, outputs)
