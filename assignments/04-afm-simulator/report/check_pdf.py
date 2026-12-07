#!/usr/bin/env python3
"""Integrity gate for the Assignment 4 AFM report PDF.

One question: is this one self-contained file, with every section and every
citation intact? Run it against the built PDF before the PDF is trusted, and
against the merged PDF later:

    python report/check_pdf.py                    # the committed report
    python report/check_pdf.py path/to/other.pdf  # any candidate

It prints one line per check, the page count, and exits non-zero if any check
fails. Coverage and limits are in the docstring of ``check`` below.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_PDF = HERE / "Assignment_4_AFM_Simulator_Report.pdf"

# Every heading the report must carry, matched against one whole line of the
# text layer after whitespace is collapsed. A heading that is present but
# reflowed into the previous line is a failure here, on purpose: the line
# structure is what a marker sees.
REQUIRED_SECTIONS = (
    "1. Executive Summary & Design Assignment Alignment",
    "2. Physical Principles & Mathematical Formulation",
    "3. Simulator Interfaces: Live PowerShell CLI & Tkinter GUI",
    "4. Core Simulation Outputs: Real, Measured & Difference Maps",
    "5. Independent Verification, Convergence & Parametric Studies",
    "6. Limitations, Scope & Practical AFM Considerations",
    "7. Conclusion",
    "References",
    "Appendix A: Complete Runnable afmsim Package & Verification Suite",
)

EXPECTED_DOIS = 9
EXPECTED_ISBN = "978-0-12-391927-4"  # Israelachvili; the one reference without a DOI
RESOLVER = "https://doi.org/api/handles/"

# A DOI body: 10.<registrant>/<suffix>. Suffixes may contain parentheses
# (10.1016/0020-7225(65)90019-4), so the character class is wide and the
# trailing punctuation is trimmed by hand.
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"'<>|\\]+")
TRAILING = ".,;:"


def trim_doi(raw: str) -> str:
    """Drop punctuation that the layout put after a DOI, not inside it."""
    out = raw.rstrip(TRAILING)
    while out.endswith(")") and out.count(")") > out.count("("):
        out = out[:-1].rstrip(TRAILING)
    return out


def extract_text(reader) -> tuple[str, list[int]]:
    """Return the whole text layer and the per-page character counts."""
    pages = [(page.extract_text() or "") for page in reader.pages]
    return "\n".join(pages), [len(text.strip()) for text in pages]


def plural(count: int, word: str) -> str:
    """'1 page' / '39 pages', so the output reads like a sentence."""
    return word if count == 1 else word + "s"


def normalize_line(line: str) -> str:
    return re.sub(r"\s+", " ", line).strip()


def find_sections(text: str) -> tuple[list[str], list[str]]:
    """Return (present, missing) required headings, matched against whole lines."""
    lines = {normalize_line(line) for line in text.splitlines()}
    present = [heading for heading in REQUIRED_SECTIONS if heading in lines]
    missing = [heading for heading in REQUIRED_SECTIONS if heading not in lines]
    return present, missing


def find_dois(text: str) -> list[str]:
    """Distinct DOIs in the text layer, in order of first appearance."""
    found: list[str] = []
    for match in DOI_RE.finditer(text):
        doi = trim_doi(match.group(0))
        if doi and doi not in found:
            found.append(doi)
    return found


def embedded_files(reader) -> list[str]:
    """Every embedded file / attachment the document declares, by any route.

    Covers the three places a PDF can carry one: the ``/EmbeddedFiles`` name
    tree, the ``/AF`` associated-files arrays on the catalog and on pages, and
    any ``/Filespec``/``/EmbeddedFile`` object reachable from the file.
    """
    from pypdf.generic import IndirectObject

    found: list[str] = []

    def walk_names(node) -> None:
        node = node.get_object()
        for kid in node.get("/Kids", []) or []:
            walk_names(kid)
        names = node.get("/Names")
        names = names.get_object() if names is not None else {}
        if isinstance(names, list):
            for index in range(0, len(names) - 1, 2):
                found.append(f"name tree entry {names[index]}")
        elif isinstance(names, dict):
            for key in names:
                found.append(f"name tree entry {key}")

    root = reader.trailer["/Root"]
    names = root.get("/Names")
    if names:
        tree = names.get_object().get("/EmbeddedFiles")
        if tree:
            walk_names(tree)
    for holder in [root, *reader.pages]:
        for ref in holder.get("/AF", []) or []:
            found.append(f"/AF entry {ref}")

    size = int(reader.trailer.get("/Size", 0))
    for number in range(1, size):
        try:
            obj = IndirectObject(number, 0, reader).get_object()
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue
        kind = obj.get("/Type")
        if kind == "/Filespec" and "/EF" in obj:
            found.append(f"filespec {obj.get('/F', '?')}")
        elif kind == "/EmbeddedFile":
            found.append(f"embedded file stream {number}")

    for name in getattr(reader, "attachments", {}) or {}:
        found.append(f"attachment {name}")
    return sorted(set(found))


def image_count(reader) -> int:
    """Number of image XObjects referenced by the pages (figures inside the file)."""
    total = 0
    for page in reader.pages:
        resources = page.get("/Resources")
        resources = resources.get_object() if resources is not None else {}
        xobjects = resources.get("/XObject") or {}
        for ref in xobjects.values():
            if ref.get_object().get("/Subtype") == "/Image":
                total += 1
    return total


def resolve_doi(doi: str, timeout: float) -> tuple[bool, str]:
    """Ask the DOI handle resolver for the bare DOI. Success is 200 and code 1."""
    url = RESOLVER + doi
    last = "no attempt"
    for attempt in (1, 2):
        try:
            request = urllib.request.Request(
                url, headers={"Accept": "application/json", "User-Agent": "check_pdf/1"}
            )
            with urllib.request.urlopen(request, timeout=timeout) as response:
                body = json.loads(response.read().decode("utf-8", "replace"))
                code = body.get("responseCode")
                if response.status == 200 and code == 1:
                    return True, f"200 code={code}"
                last = f"{response.status} code={code}"
        except urllib.error.HTTPError as error:
            last = f"HTTP {error.code}"
        except Exception as error:  # network down, DNS, TLS, timeout
            last = f"{type(error).__name__}: {error}"
        if attempt == 1:
            continue
    return False, last


def check(pdf_path: pathlib.Path, offline: bool = False, timeout: float = 25.0) -> int:
    """Run every check and return a shell exit status.

    Covers: the file opens and its page count; a text layer on every page; the
    required headings as whole lines; nine distinct DOIs and the ISBN-only
    reference in the text; each DOI resolving at doi.org; no embedded files;
    figures present as image objects.

    Does not cover: whether the prose, numbers or figures are correct, whether
    the PDF was built from the committed sources, or whether a landed DOI
    points at the right paper.
    """
    try:
        import pypdf
    except ImportError as error:
        print(f"FAIL  import pypdf: {error}")
        print("      run inside the assignment venv: assignments/04-afm-simulator/.venv")
        return 2

    failures: list[str] = []
    skipped: list[str] = []

    print(f"PDF:   {pdf_path}")
    if not pdf_path.is_file():
        print("FAIL  file exists: not found")
        print("RESULT: FAIL (1 check)")
        return 1

    try:
        reader = pypdf.PdfReader(str(pdf_path))
        page_count = len(reader.pages)
    except Exception as error:
        print(f"FAIL  readable PDF: {type(error).__name__}: {error}")
        print("RESULT: FAIL (1 check)")
        return 1
    print(f"PASS  readable PDF: {page_count} {plural(page_count, 'page')}")

    text, per_page = extract_text(reader)

    empty = [number for number, count in enumerate(per_page, start=1) if count == 0]
    if empty:
        print(f"FAIL  text layer: {len(empty)} page(s) without one: {empty}")
        failures.append("text layer")
    else:
        print(
            f"PASS  text layer: {len(text)} characters, "
            f"all {page_count} {plural(page_count, 'page')}"
        )

    present, missing = find_sections(text)
    if missing:
        print(f"FAIL  sections: {len(present)}/{len(REQUIRED_SECTIONS)} present")
        for heading in missing:
            print(f"      missing: {heading}")
        failures.append("sections")
    else:
        print(f"PASS  sections: {len(present)}/{len(REQUIRED_SECTIONS)} present")

    dois = find_dois(text)
    has_isbn = EXPECTED_ISBN in re.sub(r"\s+", "", text)
    if len(dois) != EXPECTED_DOIS or not has_isbn:
        print(
            f"FAIL  citations: {len(dois)} distinct DOI(s) in the text "
            f"(expected {EXPECTED_DOIS}), ISBN {EXPECTED_ISBN} "
            f"{'present' if has_isbn else 'MISSING'}"
        )
        for doi in dois:
            print(f"      found: {doi}")
        failures.append("citations")
    else:
        print(
            f"PASS  citations: {len(dois)} distinct DOIs and ISBN {EXPECTED_ISBN} "
            f"in the text"
        )

    if offline:
        skipped.append("doi resolution")
        print("SKIP  doi resolution: --offline")
    else:
        bad = []
        for doi in dois:
            ok, detail = resolve_doi(doi, timeout)
            print(f"      {'ok  ' if ok else 'FAIL'} {doi} -> {detail}")
            if not ok:
                bad.append(doi)
        if bad or len(dois) != EXPECTED_DOIS:
            print(f"FAIL  doi resolution: {len(dois) - len(bad)}/{len(dois)} resolved")
            failures.append("doi resolution")
        else:
            print(f"PASS  doi resolution: {len(dois)}/{len(dois)} resolve 200 at doi.org")

    found_files = embedded_files(reader)
    if found_files:
        print(f"FAIL  embedded files: {len(found_files)} found")
        for name in found_files:
            print(f"      {name}")
        failures.append("embedded files")
    else:
        print("PASS  embedded files: none")

    images = image_count(reader)
    if images == 0:
        print("FAIL  figures embedded: no image objects on any page")
        failures.append("figures")
    else:
        print(f"PASS  figures embedded: {images} image object(s)")

    checks = 6 + (0 if offline else 1)
    if failures:
        print(f"RESULT: FAIL ({len(failures)} of {checks} checks){'' if not skipped else ' [skipped: ' + ', '.join(skipped) + ']'}")
        return 1
    print(
        f"RESULT: PASS ({checks} checks){'' if not skipped else ' [skipped: ' + ', '.join(skipped) + ']'}"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "pdf", nargs="?", type=pathlib.Path, default=DEFAULT_PDF,
        help=f"PDF to check (default: {DEFAULT_PDF.name})",
    )
    parser.add_argument(
        "--offline", action="store_true",
        help="skip DOI resolution and say so; the result then reports the skip",
    )
    parser.add_argument(
        "--timeout", type=float, default=25.0,
        help="seconds per DOI resolve attempt (default: 25)",
    )
    args = parser.parse_args(argv)
    return check(args.pdf, offline=args.offline, timeout=args.timeout)


if __name__ == "__main__":
    sys.exit(main())
