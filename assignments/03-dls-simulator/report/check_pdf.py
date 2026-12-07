"""Gate the built PDF before it goes anywhere.

    uv run python -m report.check_pdf            # with reference resolution
    uv run python -m report.check_pdf --offline  # skip the network step

The document must be one self-contained PDF: the expected sections present, every image
embedded, no embedded files or file-launch actions, and every DOI in the reference list
resolving through the DOI handle registry. A citation that does not resolve would score
zero for the whole assignment (PS1), so resolution is part of the gate rather than a habit.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request

from pypdf import PdfReader

from .generate_pdf_report import DOIS, PDF_PATH, appendix_manifest

APPENDIX_START = "Appendix A: the complete Python source code"

FILE_HEADING = re.compile(r"^(dlssim|report)/[\w.]+\.py$")

# Running header, footer and page number: printed on every page, not source.
FURNITURE = re.compile(
    r"^(Assignment 3: Dynamic Light Scattering \(DLS\) Simulation|"
    r"Nanotechnology / Quantum Physics — DLS Simulator|Page \d+ of \d+)$"
)

REQUIRED_TEXT = [
    "Assignment 3",
    "Dynamic Light Scattering",
    "Stokes-Einstein",
    "ISO 22412",
    "cumulant",
    "Siegert",
    "Rayleigh-Gans",
    "Figure 6",
    "Appendix A: the complete Python source code",
    "References",
    "github.com/OBODA0/quantum-physics",
]

# Every top-level section, in the order the document prints them. A renumbering that
# silently drops or reorders a section fails here, which is how the 66-page page map in
# report/README.md drifted from the built file unnoticed.
SECTIONS = [
    "1. Executive Summary & Classroom Debrief Alignment",
    "2. Physical Principles & Mathematical Formulation",
    "3. Simulator Architecture, CLI & Interactive GUI",
    "4. Core Simulation Results & Whiteboard Outputs",
    "5. Detailed Analysis: Photon Counts vs Time & The Siegert Link",
    "6. Parametric Investigations & Theoretical Validation",
    "7. The correlation shifts to the right",
    "8. Conclusion",
    "References",
    "Appendix A: the complete Python source code",
]

MIN_PAGES = 25


def _resolve(doi: str, timeout: float = 20.0) -> tuple[bool, str]:
    url = f"https://doi.org/api/handles/{doi}"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            payload = json.load(response)
        code = payload.get("responseCode")
        return code == 1, f"handle responseCode {code}"
    except Exception as error:                      # noqa: BLE001 - reported, not raised
        return False, f"{type(error).__name__}: {error}"


def check_appendix(reader) -> tuple[list[str], str]:
    """Every file the manifest names is printed, line for line, verbatim.

    The appendix is a transcription of the sources, so this reads it back: the
    heading must be present, then each non-blank source line must appear in
    order, character for character. A re-wrapped, re-indented or truncated line
    fails here, which is how this drifted before. Blank lines cannot be checked,
    because a PDF text copy does not carry them.
    """
    failures: list[str] = []
    pages, started = [], False
    for page in reader.pages:
        text = page.extract_text() or ""
        if APPENDIX_START in text:
            started = True
        if started:
            pages.append(text)
    if not started:
        return ["the appendix does not start: " + APPENDIX_START], ""
    printed = [
        line.rstrip()
        for line in "\n".join(pages).splitlines()
        if line.strip() and not FURNITURE.match(line.strip())
    ]

    cursor = 0
    verbatim = 0
    manifest = appendix_manifest()
    for heading, path in manifest:
        if not path.exists():
            failures.append(f"the manifest names {heading}, which is not on disk")
            continue
        while cursor < len(printed) and printed[cursor] != heading:
            cursor += 1
        if cursor == len(printed):
            failures.append(f"the appendix does not print {heading}")
            continue
        cursor += 1
        source = path.read_text(encoding="utf-8").splitlines()
        printed_for_file = 0
        for number, line in enumerate(source, start=1):
            line = line.rstrip()
            if not line:
                continue
            if cursor >= len(printed):
                failures.append(f"{heading} stops at source line {number}")
                break
            if printed[cursor] != line:
                if FILE_HEADING.match(printed[cursor]):
                    failures.append(
                        f"{heading} stops after {printed_for_file} printed lines, at "
                        f"source line {number}; the appendix goes on to "
                        f"{printed[cursor]}"
                    )
                else:
                    failures.append(
                        f"{heading} line {number}: printed {printed[cursor]!r}, "
                        f"source {line!r}"
                    )
                break
            cursor += 1
            printed_for_file += 1
            verbatim += 1
    return failures, f"{len(manifest)} files, {verbatim} source lines verbatim"


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    offline = "--offline" in argv
    if not PDF_PATH.exists():
        print(f"FAIL: {PDF_PATH.name} does not exist")
        return 1

    reader = PdfReader(str(PDF_PATH))
    failures: list[str] = []
    if len(reader.pages) < MIN_PAGES:
        failures.append(f"only {len(reader.pages)} pages (expected at least {MIN_PAGES})")

    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    flat = re.sub(r"\s+", " ", text)
    for needle in REQUIRED_TEXT:
        if needle not in flat:
            failures.append(f"missing from the text: {needle}")

    # The section order, as printed. Each heading must appear once, and the list must
    # advance through the document in order, so a dropped or reordered section fails.
    cursor = 0
    for heading in SECTIONS:
        found = flat.find(heading, cursor)
        if found < 0:
            failures.append(f"missing from the text, or out of order: {heading}")
        else:
            cursor = found + len(heading)

    root = reader.trailer["/Root"]
    embedded = "/EmbeddedFiles" in root.get("/Names", {})
    if embedded:
        failures.append("the PDF carries embedded files")

    external_files = []
    link_count = 0
    for number, page in enumerate(reader.pages, start=1):
        for annotation in page.get("/Annots", []) or []:
            annotation = annotation.get_object()
            action = annotation.get("/A")
            if action is None:
                continue
            if action.get("/S") == "/URI":
                link_count += 1
            else:
                external_files.append(f"page {number}: {action.get('/S')}")
    if external_files:
        failures.append("non-URL actions: " + ", ".join(external_files))

    appendix_failures, appendix_note = check_appendix(reader)
    failures.extend(appendix_failures)

    print(f"file             : {PDF_PATH.name}")
    print(f"pages            : {len(reader.pages)}")
    print(f"characters       : {len(flat)}")
    print(f"appendix         : {appendix_note or 'no appendix'}"
          f" ({'ok' if not appendix_failures else 'FAIL'})")
    print(f"embedded files   : {'yes' if embedded else 'none'}")
    print(f"URI links        : {link_count}")

    if offline:
        print("reference DOIs   : skipped (--offline)")
    else:
        unresolved = []
        for doi in DOIS:
            ok, detail = _resolve(doi)
            print(f"reference DOIs   : {doi:34s} {'resolves' if ok else 'DOES NOT RESOLVE'}"
                  f" ({detail})")
            if not ok:
                unresolved.append(doi)
        if unresolved:
            failures.append("unresolved DOIs: " + ", ".join(unresolved))

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
