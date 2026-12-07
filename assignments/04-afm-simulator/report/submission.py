"""The single file Canvas 3126 accepts: Mert's report and Appendix B, merged (#53).

Canvas takes one PDF. Two halves exist and neither alone answers the brief:
``generate_pdf_report.py`` lays out the 38 body pages and prepends Mert's
cover, and ``broken_tip_section.py`` (ticket #51) builds the 3 pages that
answer the broken-tip clause. This module puts them in one file and records
what it produced:

    report/Assignment_4_AFM_Simulator_Report_Submitted.pdf   42 pages
    report/submission_record.json                            path, page count, md5, sections

Commands, run from ``assignments/04-afm-simulator``:

    uv run python report/submission.py build
        Build both halves into a staging directory, write the single file and
        its record. No committed PDF is written to: the base is rebuilt from
        ``generate_pdf_report.py`` into the staging directory and the appendix
        is rendered there, which is the "merge on a copy" this ticket asks for.

    uv run python report/submission.py check [--pdf PATH]
        Read the committed file back, without rebuilding: its md5 against the
        record, ``pdfinfo``'s page count, the footer of every page, every
        recorded heading as a whole line and in order, the base's 39 pages
        against Mert's committed PDF, and ``report/check_pdf.py`` over the
        whole file.

    uv run python report/submission.py verify
        Rebuild into a staging directory and compare the md5 with the recorded
        one. This is "same inputs, same md5", and it is what ticket #57's
        clean-room clone runs.

Why the base is rebuilt instead of copied
-----------------------------------------
``generate_pdf_report._prepend_cover`` calls ``PageObject.merge_page`` on a
page that is not attached to a writer, and pypdf 7.0.0 removed that
(``pypdf.errors.DeprecationError``). So ``uv run python
report/generate_pdf_report.py`` writes the 38 body pages and then dies in the
cover merge — the same failure that stops Assignment 3's rebuild. His file is
his, so this module does not edit it. For the length of one build it replaces
four module attributes on the imported module:

    PDF_PATH        the staging path, never his committed file
    _prepend_cover  the writer-attached merge (``PdfWriter.add_page`` first),
                    and the cover footer carries the full document's total
    NumberedCanvas  the same footer, with "of 42" instead of "of 39"

Everything else about the layout is his. The rebuilt base is text-identical to
his committed 39-page PDF on all 39 pages once the footer total is normalised,
and ``check`` re-asserts that on the merged file. The bytes differ: this host's
reportlab is not the one that built his file.

The appendix is not re-implemented here either: ``broken_tip_section.flow``
renders its pages with the report's numbering continuing, merges them after
Appendix A, and returns the section map this module records.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import traceback

HERE = pathlib.Path(__file__).resolve().parent
ASSIGNMENT_ROOT = HERE.parent
if str(ASSIGNMENT_ROOT) not in sys.path:  # runnable as a plain script
    sys.path.insert(0, str(ASSIGNMENT_ROOT))

# Importing the generator sets rl_config.invariant, registers the DejaVu fonts
# and makes reportlab's output reproducible: two builds are byte-identical.
from report import broken_tip_section as appendix  # noqa: E402
from report import generate_pdf_report as base_report  # noqa: E402

from pypdf import PdfReader, PdfWriter  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.pagesizes import letter  # noqa: E402
from reportlab.pdfgen import canvas  # noqa: E402

COVER_PDF = base_report.COVER_PDF
BASE_REFERENCE = HERE / "Assignment_4_AFM_Simulator_Report.pdf"
SUBMITTED_PDF = HERE / "Assignment_4_AFM_Simulator_Report_Submitted.pdf"
RECORD = HERE / "submission_record.json"

FOOTER_RE = re.compile(r"Page (\d+) of (\d+)")


# ---------------------------------------------------------------------------
# small facts about a file
# ---------------------------------------------------------------------------


def md5(path: pathlib.Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def md5sum_line(path: pathlib.Path) -> str:
    """The line ``md5sum`` prints, so the record can quote the command's output."""
    try:
        out = subprocess.run(
            ["md5sum", str(path)], capture_output=True, text=True, check=True
        ).stdout.strip()
        return out
    except (OSError, subprocess.CalledProcessError):
        return f"{md5(path)}  {path}  (md5sum not available; hashlib.md5 used)"


def pdfinfo(path: pathlib.Path) -> dict:
    """``pdfinfo``'s answers, with the line they were read from.

    Falls back to pypdf when poppler is not installed, and says so.
    """
    try:
        out = subprocess.run(
            ["pdfinfo", str(path)], capture_output=True, text=True, check=True
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        pages = len(PdfReader(str(path)).pages)
        return {
            "tool": "pypdf (pdfinfo not installed)",
            "pages": pages,
            "pages_line": f"{pages} pages read by pypdf",
            "page_size": None,
        }
    fields = {}
    for line in out.splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
    return {
        "tool": "pdfinfo",
        "pages": int(fields["Pages"]),
        "pages_line": f"Pages:           {fields['Pages']}",
        "page_size": fields.get("Page size"),
        "producer": fields.get("Producer"),
    }


def page_texts(path: pathlib.Path) -> list[str]:
    return [page.extract_text() or "" for page in PdfReader(str(path)).pages]


def footer_of(text: str) -> str:
    found = FOOTER_RE.search(text)
    return found.group(0) if found else ""


def without_footer_total(text: str) -> str:
    """The page's words with the footer's total normalised: "of 42" -> "of N".

    The base is rebuilt with a different total than Mert's file carried, so
    this is what the two are compared on.
    """
    return FOOTER_RE.sub("Page N of N", text)


def whole_lines(text: str) -> set[str]:
    return {re.sub(r"\s+", " ", line).strip() for line in text.splitlines()}


# ---------------------------------------------------------------------------
# the three attributes this module replaces for the length of one build
# ---------------------------------------------------------------------------


def _footer_overlay(total: int):
    """The cover's one-page overlay: the report's own footer, stamped page 1."""
    buffer = io.BytesIO()
    overlay = canvas.Canvas(buffer, pagesize=letter)
    overlay.setFont("DejaVuSans", 8)
    overlay.setFillColor(colors.HexColor("#555555"))
    overlay.drawString(50, 34, base_report.FOOTER_TITLE)
    overlay.drawRightString(8.5 * 72 - 50, 34, f"Page 1 of {total}")
    overlay.setStrokeColor(colors.HexColor("#dddddd"))
    overlay.setLineWidth(0.6)
    overlay.line(50, 46, 8.5 * 72 - 50, 46)
    overlay.showPage()
    overlay.save()
    buffer.seek(0)
    return PdfReader(buffer).pages[0]


def assign_cover(report_path: pathlib.Path, cover_path: pathlib.Path, total: int) -> None:
    """Put the cover in front of the body, with a footer that names the total.

    The cover page is attached to the writer before it is merged: that is the
    step pypdf 7 requires, and the step ``generate_pdf_report._prepend_cover``
    skips.
    """
    writer = PdfWriter()
    writer.add_page(PdfReader(str(cover_path)).pages[0])
    writer.pages[0].merge_page(_footer_overlay(total))
    for page in PdfReader(str(report_path)).pages:
        writer.add_page(page)
    temporary = report_path.with_suffix(".cover.pdf")
    with temporary.open("wb") as handle:
        writer.write(handle)
    temporary.replace(report_path)


def numbered_canvas(total_pages: int):
    """``NumberedCanvas`` with this document's total, not the report's own."""

    class _SubmissionCanvas(base_report.NumberedCanvas):
        def _draw_footer(self, total: int) -> None:  # noqa: ARG002 - his count
            super()._draw_footer(total_pages)

    return _SubmissionCanvas


def build_base(out_path: pathlib.Path, total_pages: int | None = None) -> int:
    """Build the 39-page base to ``out_path``; return its page count.

    With ``total_pages`` None the footer carries the report's own total (what
    his generator prints); with a value, every footer names that total.
    """
    saved = {
        "PDF_PATH": base_report.PDF_PATH,
        "COVER_PDF": base_report.COVER_PDF,
        "NumberedCanvas": base_report.NumberedCanvas,
        "_prepend_cover": base_report._prepend_cover,
    }

    def prepend(report_path: pathlib.Path, cover_path: pathlib.Path, his_total: int) -> None:
        assign_cover(report_path, cover_path, total_pages or his_total)

    try:
        base_report.PDF_PATH = out_path
        base_report.COVER_PDF = COVER_PDF
        base_report._prepend_cover = prepend  # ty: ignore[invalid-assignment] - deliberate, restored below
        if total_pages is not None:
            base_report.NumberedCanvas = numbered_canvas(total_pages)
        base_report.build()
    finally:
        for name, value in saved.items():
            setattr(base_report, name, value)
    return len(PdfReader(str(out_path)).pages)


# ---------------------------------------------------------------------------
# assemble
# ---------------------------------------------------------------------------

COMMANDS = {
    "build": "uv run python report/submission.py build",
    "check": "uv run python report/submission.py check",
    "verify": "uv run python report/submission.py verify",
}


def _spans(sections: list[dict], total_pages: int) -> list[dict]:
    """First page from the heading, last page from where the next one starts."""
    for current, following in zip(sections, sections[1:]):
        current["last_page"] = max(current["first_page"], following["first_page"] - 1)
    sections[-1]["last_page"] = total_pages
    return sections


def assemble(workdir: pathlib.Path) -> dict:
    """Build, merge, and write the submitted PDF and its record."""
    workdir.mkdir(parents=True, exist_ok=True)

    # 1. The appendix's page count does not depend on where it starts, so it is
    #    known before the base is laid out. 3 pages today.
    standalone = workdir / "appendix_standalone.pdf"
    appendix.build_pages(standalone)
    appendix_pages = len(PdfReader(str(standalone)).pages)

    # 2. Lay the base out once to learn how many pages his story takes. The
    #    count includes the cover, because the cover is page 1 of the file.
    body = workdir / "base.pdf"
    base_pages = build_base(body)
    total_pages = base_pages + appendix_pages
    print(f"base lays out as {base_pages} pages, appendix {appendix_pages}, total {total_pages}")

    # 3. Rebuild it with footers that name that total: "Page 1 of 42" ... "of 42".
    rebuilt = build_base(body, total_pages=total_pages)
    if rebuilt != base_pages:  # a footer cannot move the page count, so this is a bug
        raise RuntimeError(f"base rebuilt at {rebuilt} pages, laid out at {base_pages}")

    # 4. Appendix B, numbered to continue, merged after Appendix A.
    merged = workdir / "submitted.pdf"
    section_map = workdir / "sections.json"
    appendix.flow(base_pdf=body, out_pdf=merged, section_map=section_map)

    # 5. The recorded artefact.
    SUBMITTED_PDF.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(merged, SUBMITTED_PDF)

    info = pdfinfo(SUBMITTED_PDF)
    pages = len(PdfReader(str(SUBMITTED_PDF)).pages)
    texts = page_texts(SUBMITTED_PDF)
    map_record = json.loads(section_map.read_text(encoding="utf-8"))
    sections = _spans([dict(entry) for entry in map_record["sections"]], pages)
    for entry in sections:  # say which module produced the page, not which file it looked like
        entry["source"] = (
            "report/generate_pdf_report.py (rebuilt base)"
            if entry["source"].endswith("Report.pdf")
            else "report/broken_tip_section.py"
        )

    # the base's 39 pages against Mert's committed file, footer aside
    reference_texts = page_texts(BASE_REFERENCE)
    base_texts = texts[: len(reference_texts)]
    identical = sum(
        1
        for old, new in zip(reference_texts, base_texts)
        if without_footer_total(old).strip() == without_footer_total(new).strip()
    )

    record = {
        "artifact": {
            "path": _display(SUBMITTED_PDF),
            "pages": pages,
            "pdfinfo_pages": info["pages"],
            "pdfinfo_pages_line": info["pages_line"],
            "page_size": info["page_size"],
            "bytes": SUBMITTED_PDF.stat().st_size,
            "md5": md5(SUBMITTED_PDF),
            "md5sum_line": md5sum_line(SUBMITTED_PDF).replace(str(ASSIGNMENT_ROOT) + "/", ""),
        },
        "numbering": {
            "rule": "Page n of N on every page, N = the merged document's total",
            "cover_page": footer_of(texts[0]),
            "last_page": footer_of(texts[-1]),
            "appendix_pages": f"{footer_of(texts[base_pages])} .. {footer_of(texts[-1])}",
        },
        "parts": {
            "cover": {"path": _display(COVER_PDF), "pages": 1, "md5": md5(COVER_PDF)},
            "base": {
                "source": "report/generate_pdf_report.py",
                "pages": base_pages,
                "body_pages": base_pages - 1,
                "footer_total": total_pages,
                "md5_of_build": md5(body),
                "note": "rebuilt into a staging directory; his committed file is not written to",
            },
            "base_reference": {
                "path": _display(BASE_REFERENCE),
                "pages": len(reference_texts),
                "md5": md5(BASE_REFERENCE),
                "text_identical_pages": f"{identical}/{len(reference_texts)}",
                "convention": "page text compared with the footer total normalised",
            },
            "appendix": {
                "source": "report/broken_tip_section.py",
                "first_page": base_pages + 1,
                "pages": appendix_pages,
                "headings": [entry["heading"] for entry in sections
                             if entry["heading"].startswith(("Appendix B", "B."))],
            },
        },
        "sections": sections,
        "environment": {
            "python": sys.version.split()[0],
            "reportlab": __import__("reportlab").Version,
            "pypdf": __import__("pypdf").__version__,
            "pdfinfo": info["tool"],
            "deterministic": "reportlab.rl_config.invariant = 1, set by generate_pdf_report on import",
        },
        "commands": COMMANDS,
    }
    RECORD.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")

    print(f"wrote {_display(SUBMITTED_PDF)}")
    print(f"  {info['pages_line']}  ({pages} pages read by pypdf)")
    print(f"  {record['artifact']['md5sum_line']}")
    print(f"  footer: {record['numbering']['cover_page']} .. {record['numbering']['last_page']}")
    print(f"  base: {identical}/{len(reference_texts)} pages text-identical to Mert's committed PDF")
    print(f"wrote {_display(RECORD)} ({len(sections)} sections recorded)")
    for entry in sections:
        print(f"  {entry['order']:>2}. p{entry['first_page']}-{entry['last_page']}  {entry['heading']}")
    return record


# ---------------------------------------------------------------------------
# check: read the committed file back, without rebuilding
# ---------------------------------------------------------------------------


def _display(path: pathlib.Path) -> str:
    try:
        return str(path.relative_to(ASSIGNMENT_ROOT))
    except ValueError:
        return str(path)


def check(pdf_path: pathlib.Path = SUBMITTED_PDF, record_path: pathlib.Path = RECORD,
          offline: bool = True) -> int:
    """Every property the record claims, re-read from the file.

    Covers: the file, its md5 and page count against the record; every page's
    footer, numbered 1..N with N constant; every recorded section as a whole
    line, in order; the appendix's own headings; the base's pages against
    Mert's committed PDF; and ``check_pdf.check`` over the whole file.

    Does not cover: whether the prose, numbers or figures are right, or that
    the DOI resolution check passed on the network (``--online`` to run it).
    """
    failures: list[str] = []
    checks = 0

    def one(name: str, ok: bool, detail: str) -> None:
        nonlocal checks
        checks += 1
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
        if not ok:
            failures.append(name)

    print(f"PDF:   {_display(pdf_path)}")
    if not pdf_path.is_file():
        one("file exists", False, "not found")
        print(f"RESULT: FAIL ({len(failures)} of {checks} checks)")
        return 1
    one("file exists", True, f"{pdf_path.stat().st_size} bytes")

    record = json.loads(record_path.read_text(encoding="utf-8")) if record_path.is_file() else {}
    artifact = record.get("artifact", {})

    checksum = md5(pdf_path)
    one("md5 against the record", checksum == artifact.get("md5"),
        f"{checksum}" + ("" if checksum == artifact.get("md5") else f" != {artifact.get('md5')}"))

    info = pdfinfo(pdf_path)
    pages = len(PdfReader(str(pdf_path)).pages)
    one("pdfinfo page count", info["pages"] == pages == artifact.get("pages"),
        f"{info['pages_line']}, {pages} read by pypdf, record says {artifact.get('pages')}")

    texts = page_texts(pdf_path)
    numbers = []
    totals = set()
    for text in texts:
        match = FOOTER_RE.search(text)
        if match:
            numbers.append(int(match.group(1)))
            totals.add(int(match.group(2)))
        else:
            numbers.append(0)
    footer_ok = numbers == list(range(1, pages + 1)) and totals == {pages}
    one("footer on every page", footer_ok,
        f"{len(numbers)}/{pages} pages carry one, numbers 1..{pages}, totals {sorted(totals)}")

    lines_per_page = [whole_lines(text) for text in texts]
    recorded = record.get("sections", [])
    missing = [entry["heading"] for entry in recorded
               if not any(entry["heading"] in lines for lines in lines_per_page)]
    located = []
    for entry in recorded:
        page = next((number for number, lines in enumerate(lines_per_page, start=1)
                     if entry["heading"] in lines), None)
        if page is not None:
            located.append(page)
    in_order = located == sorted(located)
    one("sections as whole lines, in order", not missing and in_order,
        f"{len(recorded) - len(missing)}/{len(recorded)} present, order {'monotone' if in_order else 'out of order'}"
        + (f", missing {missing}" if missing else ""))

    appendix_headings = [entry["heading"] for entry in recorded
                         if entry["heading"].startswith(("Appendix B", "B."))]
    one("Appendix B carries its headings", len(appendix_headings) >= 9,
        f"{len(appendix_headings)} headings: " + ", ".join(item.split(" ")[0] for item in appendix_headings))

    reference_texts = page_texts(BASE_REFERENCE) if BASE_REFERENCE.is_file() else []
    identical = sum(
        1
        for old, new in zip(reference_texts, texts)
        if without_footer_total(old).strip() == without_footer_total(new).strip()
    )
    one("base against Mert's committed PDF",
        bool(reference_texts) and identical == len(reference_texts),
        f"{identical}/{len(reference_texts)} pages text-identical (footer total normalised)")

    status = appendix.check(pdf_path)
    one("broken_tip_section audit", status == 0, "the appendix's 54 registered numbers are on the pages")

    from report import check_pdf

    status = check_pdf.check(pdf_path, offline=offline)
    one("check_pdf gate", status == 0,
        "sections, DOIs, embedded files, figures" + (" (DOI resolution skipped)" if offline else ""))

    if failures:
        print(f"RESULT: FAIL ({len(failures)} of {checks} checks)")
        return 1
    print(f"RESULT: PASS ({checks} checks)")
    return 0


def verify(record_path: pathlib.Path = RECORD) -> int:
    """Rebuild and compare: the same inputs must give the same md5."""
    record = json.loads(record_path.read_text(encoding="utf-8"))
    expected = record["artifact"]["md5"]
    with tempfile.TemporaryDirectory(prefix="a4-submission-") as scratch:
        rebuilt = assemble(pathlib.Path(scratch))
    got = rebuilt["artifact"]["md5"]
    print(f"recorded md5 {expected}")
    print(f"rebuilt  md5 {got}")
    if got != expected:
        print("RESULT: FAIL (the rebuild is not byte-identical to the recorded artefact)")
        return 1
    if rebuilt["sections"] != record["sections"]:
        print("RESULT: FAIL (same bytes, but the section map moved)")
        return 1
    print(f"RESULT: PASS (same bytes, {record['artifact']['pages']} pages, "
          f"{len(record['sections'])} sections)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    build_cmd = sub.add_parser("build", help="build the single file and its record")
    build_cmd.add_argument("--workdir", type=pathlib.Path, default=None,
                           help="staging directory (default: a temporary one, removed after)")

    check_cmd = sub.add_parser("check", help="read the committed file back against its record")
    check_cmd.add_argument("--pdf", type=pathlib.Path, default=SUBMITTED_PDF)
    check_cmd.add_argument("--record", type=pathlib.Path, default=RECORD)
    check_cmd.add_argument("--online", action="store_true",
                           help="also resolve the nine DOIs through doi.org")

    verify_cmd = sub.add_parser("verify", help="rebuild and compare md5 with the record")
    verify_cmd.add_argument("--record", type=pathlib.Path, default=RECORD)

    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            if args.workdir is None:
                with tempfile.TemporaryDirectory(prefix="a4-submission-") as scratch:
                    assemble(pathlib.Path(scratch))
                return 0
            assemble(args.workdir)
            return 0
        if args.command == "check":
            return check(args.pdf, args.record, offline=not args.online)
        return verify(args.record)
    except Exception:  # a build that dies must not look like a check that passed
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
