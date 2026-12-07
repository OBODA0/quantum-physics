#!/usr/bin/env python3
"""Prove that report/check_pdf.py can fail.

    python report/check_pdf_selftest.py [--offline]

A checker that has only ever printed PASS proves nothing. This builds broken
copies of the report, one defect at a time, and asserts the checker rejects
each of them for the right reason, then passes the real file again. Every run
prints one line per case and exits non-zero if the checker missed a defect or
rejected the real PDF.

    case                     defect injected                  expected failure
    no-text-layer            page 1 replaced by a blank page   text layer
    missing-section          page 9 (7. Conclusion) blanked    sections: 7. Conclusion
    truncated                first 8 of 39 pages kept          sections + citations
    attached-file            a text file embedded in the PDF   embedded files
    missing-file             path that does not exist          readable PDF
    bad-doi-in-text          an unresolvable DOI in a valid PDF doi resolution
    bogus-doi                DOI that does not exist           doi resolution
"""

from __future__ import annotations

import argparse
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
CHECKER = HERE / "check_pdf.py"
REPORT = HERE / "Assignment_4_AFM_Simulator_Report.pdf"
CONCLUSION_HEADING = "7. Conclusion"


def run_checker(pdf: pathlib.Path, offline: bool) -> tuple[int, str]:
    command = [sys.executable, str(CHECKER), str(pdf)]
    if offline:
        command.append("--offline")
    result = subprocess.run(command, capture_output=True, text=True)
    return result.returncode, result.stdout + result.stderr


def blank_page(source: pathlib.Path, target: pathlib.Path, index: int) -> None:
    """Copy the report, replacing page ``index`` (0-based) with a blank page."""
    import pypdf

    reader = pypdf.PdfReader(str(source))
    writer = pypdf.PdfWriter()
    for number, page in enumerate(reader.pages):
        if number == index:
            box = page.mediabox
            writer.add_blank_page(width=float(box.width), height=float(box.height))
        else:
            writer.add_page(page)
    with target.open("wb") as handle:
        writer.write(handle)


def truncate(source: pathlib.Path, target: pathlib.Path, keep: int) -> None:
    import pypdf

    reader = pypdf.PdfReader(str(source))
    writer = pypdf.PdfWriter()
    for page in reader.pages[:keep]:
        writer.add_page(page)
    with target.open("wb") as handle:
        writer.write(handle)


def attach_file(source: pathlib.Path, target: pathlib.Path) -> None:
    import pypdf

    reader = pypdf.PdfReader(str(source))
    writer = pypdf.PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.add_attachment("scribble.txt", "an embedded file the checker must catch")
    with target.open("wb") as handle:
        writer.write(handle)


def page_with(source: pathlib.Path, needle: str) -> int:
    import pypdf
    import re

    reader = pypdf.PdfReader(str(source))
    for number, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        lines = {re.sub(r"\s+", " ", line).strip() for line in text.splitlines()}
        if needle in lines:
            return number
    raise SystemExit(f"selftest: no page carries the heading {needle!r}")


def import_checker():
    sys.path.insert(0, str(HERE))
    import check_pdf  # noqa: PLC0415 — deliberate late import of the sibling module

    return check_pdf


def synthetic_document(target: pathlib.Path, doi_lines: list[str]) -> None:
    """A minimal PDF carrying the required headings and the given DOI lines.

    Used to put a DOI that does not resolve inside a document whose structure
    is otherwise valid, so the resolution check — not the section check — is
    the thing under test.
    """
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas

    checker = import_checker()
    lines = list(checker.REQUIRED_SECTIONS) + [f"doi:{doi}" for doi in doi_lines]
    lines.append(f"ISBN {checker.EXPECTED_ISBN}")
    document = canvas.Canvas(str(target), pagesize=letter)
    document.setFont("Helvetica", 6)
    y = letter[1] - 20
    for line in lines:
        document.drawString(20, y, line)
        y -= 9
    document.save()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--offline", action="store_true",
        help="skip the network pass of the real PDF (DOI resolution)",
    )
    args = parser.parse_args(argv)

    if not REPORT.is_file():
        print(f"selftest: the report is missing: {REPORT}")
        return 2

    cases: list[tuple[str, bool, str]] = []
    work = pathlib.Path(tempfile.mkdtemp(prefix="check-pdf-selftest-"))
    try:
        code, output = run_checker(REPORT, args.offline)
        expected = 0
        ok = code == expected and "RESULT: PASS" in output
        cases.append(("real-report", ok, f"exit {code}, expected {expected}"))
        if not ok:
            print(output)

        mutant = work / "no-text-layer.pdf"
        blank_page(REPORT, mutant, 0)
        code, output = run_checker(mutant, True)
        ok = code != 0 and "FAIL  text layer" in output
        cases.append(("no-text-layer", ok, f"exit {code}, expected non-zero + text layer"))

        mutant = work / "missing-section.pdf"
        blank_page(REPORT, mutant, page_with(REPORT, CONCLUSION_HEADING))
        code, output = run_checker(mutant, True)
        ok = code != 0 and f"missing: {CONCLUSION_HEADING}" in output
        cases.append(
            ("missing-section", ok, f"exit {code}, expected non-zero + {CONCLUSION_HEADING}")
        )

        mutant = work / "truncated.pdf"
        truncate(REPORT, mutant, 8)
        code, output = run_checker(mutant, True)
        ok = code != 0 and "FAIL  sections" in output and "FAIL  citations" in output
        cases.append(
            ("truncated", ok, f"exit {code}, expected non-zero + sections + citations")
        )

        mutant = work / "attached-file.pdf"
        attach_file(REPORT, mutant)
        code, output = run_checker(mutant, True)
        ok = (
            code != 0
            and "FAIL  embedded files" in output
            and "PASS  sections: 9/9" in output
        )
        cases.append(
            ("attached-file", ok, f"exit {code}, expected non-zero + embedded files only")
        )

        if args.offline:
            print("skip bad-doi-in-text: it needs the network")
        else:
            checker = import_checker()
            import pypdf

            reader = pypdf.PdfReader(str(REPORT))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
            dois = checker.find_dois(text)[: checker.EXPECTED_DOIS - 1]
            dois.append("10.9999/not-a-real-doi-selftest")
            mutant = work / "bad-doi-in-text.pdf"
            synthetic_document(mutant, dois)
            code, output = run_checker(mutant, False)
            ok = code != 0 and f"FAIL  doi resolution: {len(dois) - 1}/{len(dois)}" in output
            cases.append(
                (
                    "bad-doi-in-text",
                    ok,
                    f"exit {code}, expected non-zero + doi resolution "
                    f"{len(dois) - 1}/{len(dois)}",
                )
            )

        code, output = run_checker(work / "does-not-exist.pdf", True)
        ok = code != 0 and "FAIL  file exists" in output
        cases.append(("missing-file", ok, f"exit {code}, expected non-zero + file exists"))

        checker = import_checker()
        resolved, detail = checker.resolve_doi("10.9999/not-a-real-doi-selftest", 25.0)
        cases.append(
            ("bogus-doi", not resolved, f"resolver said {detail!r}, expected failure")
        )
    finally:
        shutil.rmtree(work, ignore_errors=True)

    width = max(len(name) for name, _, _ in cases)
    for name, ok, note in cases:
        print(f"{'ok  ' if ok else 'FAIL'} {name:<{width}}  {note}")
    failures = [name for name, ok, _ in cases if not ok]
    print(
        f"RESULT: {len(cases) - len(failures)}/{len(cases)} cases behaved as expected"
        + (f"; unexpected: {', '.join(failures)}" if failures else "")
    )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
