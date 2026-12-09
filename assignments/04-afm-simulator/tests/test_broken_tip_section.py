"""Tests for report/broken_tip_section.py — the appendix pages and their audit.

The point of these tests is not that a PDF exists. It is that the pages say what
the study's table says: every number printed is registered with a source, every
registration is still printed, and the sections land in the merged document in
the order the section map claims. A check that cannot fail proves nothing, so
each negative case is exercised on a doctored copy before it is trusted on the
real one.
"""

from __future__ import annotations

import csv
import json
import pathlib
import re
import sys

import pypdf
import pytest

ASSIGNMENT_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ASSIGNMENT_ROOT))

from report import broken_tip_section as section  # noqa: E402

BASE_PDF = ASSIGNMENT_ROOT / "report" / "Assignment_4_AFM_Simulator_Report.pdf"
STUDY_CSV = ASSIGNMENT_ROOT / "report" / "tables" / "broken_tip.csv"


def page_texts(pdf_path: pathlib.Path) -> list[str]:
    return [(page.extract_text() or "") for page in pypdf.PdfReader(str(pdf_path)).pages]


@pytest.fixture(scope="module")
def built(tmp_path_factory) -> pathlib.Path:
    path = tmp_path_factory.mktemp("appendix") / "appendix.pdf"
    return section.build_pages(path)


@pytest.fixture(scope="module")
def appendix_text(built) -> str:
    return "\n".join(page_texts(built))


# --------------------------------------------------------------------------
# the study the appendix reads
# --------------------------------------------------------------------------


def test_study_table_holds_the_six_runs():
    runs = section.load_study()
    assert set(runs) == {(mode, radius) for mode in section.MODES for radius in section.study.RADII_NM}
    assert len(runs) == 6
    for run in runs.values():
        assert run.label  # the classifier's own word, carried into the table


def test_study_relations_are_checked_not_assumed(tmp_path):
    """A table whose Ra does not fall must stop the build, not be narrated."""
    rows = list(csv.DictReader(STUDY_CSV.open(newline="", encoding="utf-8")))
    doctored = tmp_path / "broken_tip.csv"
    with doctored.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=section.CSV_FIELDS, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            if row["mode"] == "contact" and row["R_tip_nm"] == "80":
                row["Ra_meas_nm"] = "9.50"  # Ra now rises with radius
            writer.writerow(row)
    with pytest.raises(SystemExit):
        section.load_study(doctored)


def test_a_missing_study_is_not_a_rendered_appendix(tmp_path):
    with pytest.raises(SystemExit):
        section.load_study(tmp_path / "absent.csv")


def test_every_registered_value_is_the_studys_own():
    """Each model claim is the CSV cell, formatted the same way; none is typed."""
    ledger = section._ledger(section.load_study())
    rows = {
        (row["mode"], row["R_tip_nm"]): row
        for row in csv.DictReader(STUDY_CSV.open(newline="", encoding="utf-8"))
    }
    fields = {
        "R": ("R_tip_nm", 0),
        "Ra": ("Ra_meas_nm", 2),
        "Rt": ("Rt_meas_nm", 2),
        "bias": ("dz_bias_nm", 2),
        "rmse": ("dz_rmse_nm", 2),
        "feature": ("min_feature_nm", 1),
    }
    checked = 0
    for claim in ledger.claims:
        parts = claim.claim_id.split("/")
        if len(parts) != 3 or parts[2] not in fields:
            continue
        mode, radius = parts[0], parts[1]
        column, decimals = fields[parts[2]]
        cell = rows[(mode, radius)][column]
        assert float(claim.token) == round(float(cell), decimals)
        assert claim.kind == "model" and claim.source.startswith("broken_tip.csv")
        checked += 1
    assert checked == 36  # six runs x six columns


# --------------------------------------------------------------------------
# the pages
# --------------------------------------------------------------------------


def test_pages_build_standalone(built):
    reader = pypdf.PdfReader(str(built))
    assert len(reader.pages) >= 3
    for text in page_texts(built):
        assert text.strip(), "a page with no text layer is not a page a reader can search"
    assert reader.pages[0].mediabox == pypdf.PdfReader(str(BASE_PDF)).pages[0].mediabox


def test_footer_numbers_run_from_one(built):
    texts = page_texts(built)
    total = len(texts)
    for index, text in enumerate(texts, start=1):
        assert f"Page {index} of {total}" in text


def test_every_number_on_the_page_is_a_registered_claim(built, appendix_text):
    problems = section.audit(appendix_text, section._ledger(section.load_study()))
    assert problems == []


def test_the_audit_catches_a_number_nobody_registered(appendix_text):
    ledger = section._ledger(section.load_study())
    doctored = appendix_text.replace("8.93", "9.99", 1)
    problems = section.audit(doctored, ledger)
    assert any("9.99" in problem and "not registered" in problem for problem in problems)


def test_the_audit_catches_a_registered_number_that_left_the_page(appendix_text):
    ledger = section._ledger(section.load_study())
    assert "54.7" in appendix_text
    doctored = appendix_text.replace("54.7", "54.0")
    problems = section.audit(doctored, ledger)
    assert any("54.7" in problem and "registered but not printed" in problem for problem in problems)


def test_the_audit_catches_a_unit_that_changed(appendix_text):
    ledger = section._ledger(section.load_study())
    doctored = appendix_text.replace("8.93 nm", "8.93 um")
    problems = section.audit(doctored, ledger)
    assert any("without its unit" in problem for problem in problems)


def test_check_passes_on_the_built_pages(built, capsys):
    assert section.check(built) == 0
    assert "ok" in capsys.readouterr().out


def test_check_fails_on_a_pdf_without_the_appendix():
    cover = ASSIGNMENT_ROOT / "report" / "cover.pdf"
    if not cover.exists():
        pytest.skip("cover.pdf not present")
    assert section.check(cover) == 1


def test_the_clause_is_quoted_from_the_record(appendix_text):
    clause, source = section.clause_text()
    assert source == "docs/brief_intake.md"
    assert clause.startswith("-(5p) to discuss")
    assert re.sub(r"\s+", " ", clause) in re.sub(r"\s+", " ", appendix_text)


def test_the_omissions_and_the_split_are_declared(appendix_text):
    for phrase in ("Asymmetric break", "Double-tip ghosting", "Wear over time"):
        assert phrase in appendix_text
    assert "Model output" in appendix_text
    assert "Literature expectation" in appendix_text


def test_the_two_citations_are_the_reports_own(appendix_text):
    flat = re.sub(r"\s+", " ", appendix_text)
    assert "[Villarrubia, the report's third reference]" in flat  # the dilation model
    assert "[Johnson, the report's second reference]" in flat  # the Hertzian contact


# --------------------------------------------------------------------------
# the flow into the report
# --------------------------------------------------------------------------


@pytest.fixture(scope="module")
def merged(tmp_path_factory) -> tuple[pathlib.Path, dict]:
    out = tmp_path_factory.mktemp("merged") / "merged.pdf"
    record = section.flow(section.BASE_PDF, out, out.with_suffix(".json"))
    return out, record


def test_merge_appends_the_appendix_after_appendix_a(merged):
    out, record = merged
    texts = page_texts(out)
    base_pages = record["base"]["pages"]
    assert len(texts) == base_pages + record["appendix"]["page_count"]
    assert section.APPENDIX_TITLE in texts[base_pages], "the appendix does not start on the first page after the report"
    appendix_a = next(i + 1 for i, text in enumerate(texts) if "Appendix A: Complete" in text)
    assert appendix_a < base_pages + 1


def test_footers_continue_the_reports_numbering(merged):
    out, record = merged
    texts = page_texts(out)
    total = len(texts)
    first_appendix_page = record["appendix"]["first_page"]
    assert f"Page {first_appendix_page} of {total}" in texts[first_appendix_page - 1]


def test_the_section_map_matches_the_pages(merged):
    out, record = merged
    texts = page_texts(out)
    sections = record["sections"]
    assert [entry["order"] for entry in sections] == list(range(1, len(sections) + 1))
    for entry in sections:
        page_text = re.sub(r"\s+", " ", texts[entry["first_page"] - 1])
        assert entry["heading"] in page_text, f"{entry['heading']} not on page {entry['first_page']}"
    assert sections[-1]["last_page"] == len(texts)
    appendix = next(entry for entry in sections if entry["heading"] == section.APPENDIX_TITLE)
    assert appendix["first_page"] == record["base"]["pages"] + 1


def test_the_section_map_is_committed_for_the_merge_ticket(merged):
    _, record = merged
    committed = json.loads(section.SECTION_MAP.read_text(encoding="utf-8"))
    assert committed["base"]["pages"] == record["base"]["pages"]
    assert committed["appendix"]["page_count"] == record["appendix"]["page_count"]
    assert [entry["heading"] for entry in committed["sections"]] == [
        entry["heading"] for entry in record["sections"]
    ]


def test_the_audit_passes_inside_the_merged_document(merged):
    out, _ = merged
    assert section.check(out) == 0


def test_two_builds_are_byte_identical(tmp_path):
    """reportlab runs invariant, so the committed PDF can be checked by md5."""
    first = section.build_pages(tmp_path / "one.pdf")
    second = section.build_pages(tmp_path / "two.pdf")
    assert section.md5(first) == section.md5(second)
