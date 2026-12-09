"""Tests for report/submission.py — assembling the one file Canvas accepts.

The ticket's acceptance is a property of the builder, not of a run: the same
inputs must give the same bytes, the merge must not touch anything Mert
committed, and the cover must be page 1 with a footer that names the whole
document's total. Each of those is a small, fast test here; the full 42-page
rebuild and its md5 are the builder's own ``verify`` command, because a
two-and-a-half-minute build has no place in the unit suite.

The pypdf behaviour that stopped Assignment 3's rebuild is pinned by name too:
``_prepend_cover`` merges the cover on these copies without the pypdf 7
``DeprecationError`` since #57 attached the page to a writer first, and this
module's replacement must keep doing the same job with the whole document's
total.
"""

from __future__ import annotations

import json
import pathlib
import sys
import tempfile

import pypdf
import pytest
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

ASSIGNMENT_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ASSIGNMENT_ROOT))

from report import generate_pdf_report as base_report  # noqa: E402
from report import submission as builder  # noqa: E402

BASE_REFERENCE = ASSIGNMENT_ROOT / "report" / "Assignment_4_AFM_Simulator_Report.pdf"
_HIS_CANVAS = base_report.NumberedCanvas  # before any build patches it


def write_pdf(path: pathlib.Path, pages: tuple[str, ...]) -> pathlib.Path:
    """A plain PDF whose pages say one word each, no fonts to register."""
    pdf = canvas.Canvas(str(path), pagesize=letter)
    for label in pages:
        pdf.drawString(72, 720, label)
        pdf.showPage()
    pdf.save()
    return path


def footer_lines(path: pathlib.Path) -> list[str]:
    return [builder.footer_of(page.extract_text() or "")
            for page in pypdf.PdfReader(str(path)).pages]


@pytest.fixture(autouse=True)
def dejavu() -> None:
    """The overlay's font. Another module in the suite registered it; a file run alone did not."""
    base_report._register_fonts()


@pytest.fixture()
def copies(tmp_path: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path]:
    """A body and a cover to merge, in a temporary directory not this tree."""
    body = write_pdf(tmp_path / "body.pdf", ("body one", "body two", "body three"))
    cover = write_pdf(tmp_path / "cover.pdf", ("cover",))
    return body, cover


# ---------------------------------------------------------------------------
# the merge
# ---------------------------------------------------------------------------


def test_assign_cover_puts_the_cover_first_and_stamps_the_total(copies, tmp_path):
    body, cover = copies
    builder.assign_cover(body, cover, total=4)
    pages = [(page.extract_text() or "") for page in pypdf.PdfReader(str(body)).pages]
    assert len(pages) == 4
    assert "cover" in pages[0]
    assert "body one" in pages[1]
    assert builder.footer_of(pages[0]) == "Page 1 of 4"
    # only the cover is stamped here; the body's footers are the generator's
    assert [builder.footer_of(page) for page in pages[1:]] == ["", "", ""]


def test_assign_cover_does_not_touch_the_inputs_it_was_handed(copies, tmp_path):
    body, cover = copies
    before_body, before_cover = builder.md5(body), builder.md5(cover)
    builder.assign_cover(body, cover, total=4)
    assert builder.md5(cover) == before_cover, "the cover is an input, not a scratch file"
    assert builder.md5(body) != before_body, "the body is replaced by the merged file"


def test_the_generators_own_cover_merge_works_on_the_locked_pypdf(copies, tmp_path):
    """#57 attached the cover to a writer first, so the generator merges by itself now.

    On pypdf 7.3.0 before that change this call raised ``DeprecationError``
    (``merge_page`` on a page no writer owned), which is the failure this module
    was written around.
    """
    body, cover = copies
    scratch = tmp_path / "generator.pdf"
    scratch.write_bytes(body.read_bytes())
    base_report._prepend_cover(scratch, cover, 4)
    assert len(pypdf.PdfReader(str(scratch)).pages) == 4
    # and the replacement this module uses does the same job, with its own total
    builder.assign_cover(body, cover, total=4)
    assert len(pypdf.PdfReader(str(body)).pages) == 4


@pytest.fixture(scope="module")
def staged_base(tmp_path_factory):
    """One real build of the 39-page base into a staging directory.

    Slow by design — about 80 s, the generator's own layout — but it is the
    only way to test the three attributes this module replaces: the out path,
    the cover merge and the footer total all show up in the bytes.
    """
    before = builder.md5(BASE_REFERENCE)
    out = tmp_path_factory.mktemp("base") / "base.pdf"
    pages = builder.build_base(out, total_pages=43)
    return out, pages, before


def test_the_committed_base_is_never_the_output(staged_base):
    """build_base writes where it is told, and his file's md5 is unchanged."""
    out, pages, before = staged_base
    assert out.is_file() and pages == 39
    assert builder.md5(BASE_REFERENCE) == before
    assert base_report.PDF_PATH == BASE_REFERENCE, "the module attribute is restored"
    assert base_report.NumberedCanvas is _HIS_CANVAS, "and so is the canvas class"


def test_the_footer_total_is_the_one_asked_for(staged_base):
    out, pages, _ = staged_base
    readings = footer_lines(out)
    assert len(readings) == pages
    assert readings[0] == "Page 1 of 43"
    assert readings[-1] == f"Page {pages} of 43"


# ---------------------------------------------------------------------------
# the record's section spans
# ---------------------------------------------------------------------------


def test_spans_end_where_the_next_section_starts():
    sections = [
        {"heading": "A", "first_page": 1},
        {"heading": "B", "first_page": 4},
        {"heading": "C", "first_page": 9},
    ]
    builder._spans(sections, total_pages=12)
    assert [(entry["first_page"], entry["last_page"]) for entry in sections] == [
        (1, 3), (4, 8), (9, 12)
    ]


def test_spans_never_run_backwards_when_two_sections_share_a_page():
    sections = [
        {"heading": "6. Limitations", "first_page": 9},
        {"heading": "7. Conclusion", "first_page": 9},
    ]
    builder._spans(sections, total_pages=9)
    assert [(entry["first_page"], entry["last_page"]) for entry in sections] == [(9, 9), (9, 9)]


def test_footer_total_is_normalised_before_pages_are_compared():
    assert builder.without_footer_total("text Page 3 of 39") == builder.without_footer_total(
        "text Page 3 of 42"
    )
    assert builder.footer_of("nothing here") == ""


# ---------------------------------------------------------------------------
# the record and the check
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def record() -> dict:
    path = builder.RECORD
    if not path.is_file():
        pytest.skip("no committed submission_record.json: run the builder first")
    return json.loads(path.read_text(encoding="utf-8"))


def test_the_record_names_a_path_that_exists(record):
    artifact = pathlib.Path(ASSIGNMENT_ROOT) / record["artifact"]["path"]
    assert artifact.is_file()
    assert record["artifact"]["pages"] == record["artifact"]["pdfinfo_pages"]
    assert record["artifact"]["md5"] == builder.md5(artifact)


def test_the_recorded_sections_cover_the_whole_document(record):
    sections = record["sections"]
    assert [entry["order"] for entry in sections] == list(range(1, len(sections) + 1))
    assert sections[0]["first_page"] == 1 or sections[0]["first_page"] == 2
    assert sections[-1]["last_page"] == record["artifact"]["pages"]
    firsts = [entry["first_page"] for entry in sections]
    assert firsts == sorted(firsts)


def test_check_passes_on_the_committed_artefact():
    """The nine checks, on the file as committed."""
    if not builder.SUBMITTED_PDF.is_file():
        pytest.skip("no committed submitted PDF: run the builder first")
    assert builder.check() == 0


def test_check_fails_when_a_page_is_missing(tmp_path):
    """A check that cannot fail proves nothing: drop the last page and watch."""
    if not builder.SUBMITTED_PDF.is_file():
        pytest.skip("no committed submitted PDF: run the builder first")
    doctored = tmp_path / "doctored.pdf"
    writer = pypdf.PdfWriter()
    for page in pypdf.PdfReader(str(builder.SUBMITTED_PDF)).pages[:-1]:
        writer.add_page(page)
    with doctored.open("wb") as handle:
        writer.write(handle)

    assert builder.check(doctored) == 1


def test_a_record_pointing_at_the_wrong_md5_fails(tmp_path, record):
    if not builder.SUBMITTED_PDF.is_file():
        pytest.skip("no committed submitted PDF: run the builder first")
    doctored = tmp_path / "record.json"
    altered = json.loads(json.dumps(record))
    altered["artifact"]["md5"] = "0" * 32
    doctored.write_text(json.dumps(altered), encoding="utf-8")
    assert builder.check(builder.SUBMITTED_PDF, doctored) == 1


def test_a_build_in_a_staging_directory_leaves_the_tree_alone(tmp_path):
    """No build path writes a committed PDF: the four inputs keep their md5."""
    inputs = [
        BASE_REFERENCE,
        ASSIGNMENT_ROOT / "report" / "cover.pdf",
        ASSIGNMENT_ROOT / "report" / "broken_tip_appendix.pdf",
    ]
    before = {path.name: builder.md5(path) for path in inputs if path.is_file()}
    with tempfile.TemporaryDirectory() as scratch:
        builder.build_base(pathlib.Path(scratch) / "base.pdf")
    after = {path.name: builder.md5(path) for path in inputs if path.is_file()}
    assert before == after
