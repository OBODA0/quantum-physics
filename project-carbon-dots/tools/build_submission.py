#!/usr/bin/env python3
"""Merge the compiled article and supporting information into one submission PDF.

Takes paper/main.pdf and paper/supporting-information.pdf, reports both page counts
from pdfinfo, merges them article-first into paper/submission.pdf (pdfunite, or
qpdf --empty --pages when pdfunite is unavailable), and prints the output page
count and sha256. Exits non-zero if an input is missing or a tool fails.
Standard library only; shells out to pdfinfo, pdfunite or qpdf, and sha256sum.
"""

from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
PAPER = PROJECT / "paper"
MAIN = PAPER / "main.pdf"
SI = PAPER / "supporting-information.pdf"
OUT = PAPER / "submission.pdf"


def find_tool(name: str) -> str | None:
    found = shutil.which(name)
    if found:
        return found
    for folder in ("/usr/sbin", "/usr/bin", "/bin"):
        candidate = Path(folder) / name
        if candidate.is_file():
            return str(candidate)
    return None


def page_count(pdf: Path) -> int:
    pdfinfo = find_tool("pdfinfo")
    if pdfinfo is None:
        raise RuntimeError("pdfinfo not found")
    result = subprocess.run([pdfinfo, str(pdf)], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"pdfinfo failed on {pdf}: {result.stderr.strip()}")
    match = re.search(r"^Pages:\s+(\d+)$", result.stdout, re.M)
    if not match:
        raise RuntimeError(f"no Pages line from pdfinfo on {pdf}")
    return int(match.group(1))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def merge(inputs: list[Path], out: Path) -> None:
    pdfunite = find_tool("pdfunite")
    if pdfunite is not None:
        cmd = [pdfunite, *[str(p) for p in inputs], str(out)]
    else:
        qpdf = find_tool("qpdf")
        if qpdf is None:
            raise RuntimeError("neither pdfunite nor qpdf is available")
        cmd = [qpdf, "--empty", "--pages", *[str(p) for p in inputs], "--", str(out)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"{Path(cmd[0]).name} failed: {result.stderr.strip()}")


def main() -> int:
    for pdf in (MAIN, SI):
        if not pdf.is_file():
            print(f"missing input: {pdf}", file=sys.stderr)
            return 1

    try:
        main_pages = page_count(MAIN)
        si_pages = page_count(SI)
        print(f"main.pdf: {main_pages} pages")
        print(f"supporting-information.pdf: {si_pages} pages")
        merge([MAIN, SI], OUT)
        out_pages = page_count(OUT)
        if out_pages != main_pages + si_pages:
            print(
                f"page count mismatch: {out_pages} != {main_pages} + {si_pages}",
                file=sys.stderr,
            )
            return 1
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(f"submission.pdf: {out_pages} pages")
    print(f"sha256: {sha256(OUT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
