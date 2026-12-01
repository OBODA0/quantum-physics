#!/usr/bin/env python3
"""The Project I gate: the checks AGENTS.md lists. Standard library only.

Run from anywhere:  python3 project-carbon-dots/tools/check_paper.py
Exits non-zero if any check fails. The page count is not checked here: there is no TeX on
this machine, so it comes from the Overleaf build and is recorded in VERIFICATION.md.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
PAPER = PROJECT / "paper"
LITERATURE = PROJECT / "literature"
TEX = PAPER / "main.tex"
BIB = PAPER / "references.bib"
AUDIT = LITERATURE / "AUDIT.md"
TABLES = PAPER / "tables"

PLACEHOLDERS = ("⟨FILL", "⟨MEASURE", "TODO")
REQUIRED_SECTIONS = {
    "introduction": r"intro",
    "experimental methods": r"experiment|method",
    "results and discussion": r"result",
    "conclusions": r"conclusion",
}

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))


def tex_files() -> list[Path]:
    return sorted(PAPER.rglob("*.tex")) if PAPER.is_dir() else []


def strip_latex(text: str) -> str:
    text = re.sub(r"(?m)%.*$", " ", text)
    for _ in range(4):
        text = re.sub(r"\\[a-zA-Z@]+\*?(\[[^\]]*\])?(\{[^{}]*\})?", " ", text)
    text = re.sub(r"[{}$\\&_^~]", " ", text)
    return text


def check_placeholders() -> None:
    hits: list[str] = []
    for path in tex_files() + sorted(LITERATURE.rglob("*.md")):
        if path == AUDIT:
            continue
        text = path.read_text(errors="replace")
        for token in PLACEHOLDERS:
            count = text.count(token)
            if count:
                hits.append(f"{path.relative_to(PROJECT)}:{count} {token}")
    check("placeholders", not hits, "; ".join(hits) if hits else "0 open")


def check_abstract() -> None:
    if not TEX.is_file():
        check("abstract", False, "paper/main.tex missing")
        return
    text = TEX.read_text(errors="replace")
    match = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.S)
    if not match:
        check("abstract", False, "no abstract environment")
        return
    words = strip_latex(match.group(1)).split()
    check("abstract", 1 <= len(words) <= 50, f"{len(words)} words (limit 50)")


def cite_keys() -> set[str]:
    keys: set[str] = set()
    for path in tex_files():
        for group in re.findall(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}", path.read_text(errors="replace")):
            keys.update(k.strip() for k in group.split(",") if k.strip())
    return keys


def bib_entries() -> dict[str, str]:
    if not BIB.is_file():
        return {}
    text = BIB.read_text(errors="replace")
    entries: dict[str, str] = {}
    for match in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        start = match.start()
        nxt = text.find("\n@", match.end())
        entries[match.group(2)] = text[start : nxt if nxt != -1 else len(text)]
    return entries


def check_citations() -> None:
    cited, entries = cite_keys(), bib_entries()
    missing = sorted(cited - entries.keys())
    check("citations", not missing, "missing from references.bib: " + ", ".join(missing) if missing else f"{len(cited)} cited keys resolve")


def check_bib() -> None:
    entries = bib_entries()
    if not entries:
        check("bib entries", False, "no references.bib entries")
        return
    audit = AUDIT.read_text(errors="replace") if AUDIT.is_file() else ""
    bad: list[str] = []
    for key, body in entries.items():
        if not re.search(r"(?im)^\s*(doi|url)\s*=", body):
            bad.append(f"{key}: no doi/url")
        if key not in audit:
            bad.append(f"{key}: no audit row")
    check("bib entries", not bad, "; ".join(bad) if bad else f"{len(entries)} entries with doi/url and audit row")


def check_sections() -> None:
    if not TEX.is_file():
        check("sections", False, "paper/main.tex missing")
        return
    text = TEX.read_text(errors="replace")
    titles = [t.strip().lower() for t in re.findall(r"\\section\*?\{([^}]*)\}", text)]
    missing = [name for name, pattern in REQUIRED_SECTIONS.items() if not any(re.search(pattern, t) for t in titles)]
    has_refs = bool(re.search(r"\\bibliography\{|\\begin\{thebibliography\}", text))
    if not has_refs:
        missing.append("references")
    check("sections", not missing, "missing: " + ", ".join(missing) if missing else f"{len(titles)} sections")


def check_tables() -> None:
    if not TABLES.is_dir():
        check("tables", True, "no generated tables yet")
        return
    bad: list[str] = []
    for path in sorted(TABLES.glob("*.tex")):
        match = re.search(r"(?m)^\s*%\s*source:\s*(\S+)", path.read_text(errors="replace"))
        if not match:
            bad.append(f"{path.name}: no '% source:' line")
        elif not (PROJECT.parent / match.group(1)).exists() and not (PROJECT / match.group(1)).exists():
            bad.append(f"{path.name}: source {match.group(1)} does not exist")
    check("tables", not bad, "; ".join(bad) if bad else "every table names an existing source")


def main() -> int:
    for fn in (check_placeholders, check_abstract, check_citations, check_bib, check_sections, check_tables):
        fn()
    width = max(len(name) for name, _, _ in results)
    for name, ok, detail in results:
        print(f"{name:<{width}}  {'ok  ' if ok else 'FAIL'}  {detail}")
    failed = [name for name, ok, _ in results if not ok]
    print()
    if failed:
        print(f"{len(failed)} check(s) failed; the page count is verified on Overleaf, not here.")
        return 1
    print("all checks passed; verify the page count from the compiled PDF (VERIFICATION.md).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
