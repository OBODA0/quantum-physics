"""Comprehensive automated QA audit for Assignment 6 (PDF + source files).

Checks:
1. Turkish-character and common Turkish-word scan across the PDF and all source
   files (allowing only proper names "Abdullah Gül University", "AGÜ", student
   names, and verified German optics terms/titles such as "Köhler", "Beiträge",
   "für", "trüber", "Metallösungen", "Über").
2. Citation coverage: every [n] in the report body resolves to a valid entry in
   References, and every listed reference is cited at least once.
3. Single-source-of-truth numeric consistency against report/computed_results.json.
4. Missing glyphs, garbled encoding (U+FFFD / NUL), raw LaTeX, and placeholders.
5. Renders body page previews for visual inspection and writes qa_report.md.
"""

from __future__ import annotations

import json
import pathlib
import re

import pymupdf

HERE = pathlib.Path(__file__).resolve().parent
ASSIGNMENT_DIR = HERE.parent
PDF_PATH = HERE / "Assignment_6_Optical_Microscope_Report.pdf"
RESULTS_JSON = HERE / "computed_results.json"
PREVIEW_DIR = HERE / "_pdf_previews"
QA_REPORT_MD = ASSIGNMENT_DIR / "qa_report.md"

TURKISH_CHARS = set("çğıİöşüÇĞÖŞÜ")
COMMON_TURKISH_WORDS = (
    "veya", "olarak", "görüntü", "mikroskop", "odak", "büyütme",
    "kırılma", "indis", "küre", "rapor", "sonuç", "deney", "ölçüm",
    "şekilde", "için", "örnek", "tablo", "şekil", "kaynak", "yöntem",
)
# Exact allowed non-ASCII proper names and verified German optics titles/terms
ALLOWED_NON_ASCII_TERMS = (
    "Abdullah Gül University",
    "AGÜ",
    "Köhler",
    "Beiträge",
    "für",
    "trüber",
    "Metallösungen",
    "Über",
)
RAW_LATEX_PATTERNS = (
    r"\\frac\b",
    r"\\Delta\b",
    r"\\tilde\b",
    r"\\lambda\b",
    r"\\omega\b",
    r"\\approx\b",
    r"\\mathrm\b",
    r"\\sigma\b",
)
PLACEHOLDER_PATTERNS = (
    r"\bTODO\b",
    r"\bTBD\b",
    r"\bFIXME\b",
    r"⟨FILL",
    r"⟨MEASURE",
)


def _strip_allowed(text: str) -> str:
    cleaned = text
    for term in ALLOWED_NON_ASCII_TERMS:
        cleaned = cleaned.replace(term, "")
    return cleaned


def _scan_turkish(text: str) -> tuple[list[str], list[str]]:
    cleaned = _strip_allowed(text)
    chars = sorted(ch for ch in TURKISH_CHARS if ch in cleaned)
    words = [
        w for w in COMMON_TURKISH_WORDS
        if re.search(rf"\b{re.escape(w)}\b", cleaned, flags=re.IGNORECASE)
    ]
    return chars, words


def run_qa() -> None:
    if not PDF_PATH.exists():
        raise SystemExit(f"FAIL: PDF not found at {PDF_PATH}")
    if not RESULTS_JSON.exists():
        raise SystemExit(f"FAIL: computed_results.json not found at {RESULTS_JSON}")

    data = json.loads(RESULTS_JSON.read_text(encoding="utf-8"))
    doc = pymupdf.open(str(PDF_PATH))
    n_pages = len(doc)

    pdf_tr_hits: list[tuple[int, str, list[str]]] = []
    latex_hits: list[tuple[int, str]] = []
    placeholder_hits: list[tuple[int, str]] = []
    garbled_hits: list[int] = []

    body_text_parts: list[str] = []
    ref_text_parts: list[str] = []
    in_refs = False
    in_appendix = False
    appendix_start = n_pages

    for pno in range(n_pages):
        page_num = pno + 1
        text = doc[pno].get_text("text")
        if "Appendix A:" in text and not in_appendix:
            in_appendix = True
            appendix_start = page_num
        if re.search(r"\b\d+\.\s+References\b", text) and not in_appendix:
            in_refs = True

        chars, words = _scan_turkish(text)
        if chars or words:
            pdf_tr_hits.append((page_num, "".join(chars), words))

        if not in_appendix:
            for pat in RAW_LATEX_PATTERNS:
                if re.search(pat, text):
                    latex_hits.append((page_num, pat))
            if in_refs:
                ref_text_parts.append(text)
            else:
                body_text_parts.append(text)

        for pat in PLACEHOLDER_PATTERNS:
            if re.search(pat, text):
                placeholder_hits.append((page_num, pat))

        if "\ufffd" in text or "\x00" in text:
            garbled_hits.append(page_num)

    # Render all body pages + first Appendix A page for visual inspection
    PREVIEW_DIR.mkdir(exist_ok=True)
    for old in PREVIEW_DIR.glob("page_*.png"):
        old.unlink()
    for pno in range(min(n_pages, appendix_start + 1)):
        pix = doc[pno].get_pixmap(dpi=130)
        pix.save(str(PREVIEW_DIR / f"page_{pno + 1:02d}.png"))

    doc.close()

    # Source-file Turkish scan (all .py files under microscopesim/, tests/, report/ excluding qa_check.py)
    src_tr_hits: list[tuple[str, str, list[str]]] = []
    for folder in ("microscopesim", "tests", "report"):
        for fp in sorted((ASSIGNMENT_DIR / folder).glob("*.py")):
            if fp.name in ("qa_check.py", "check_pdf.py"):
                continue
            txt = fp.read_text(encoding="utf-8", errors="replace")
            chars, words = _scan_turkish(txt)
            if chars or words:
                src_tr_hits.append((str(fp.relative_to(ASSIGNMENT_DIR)), "".join(chars), words))

    # Citation coverage check
    body_text = "\n".join(body_text_parts)
    ref_text = "\n".join(ref_text_parts)
    listed_refs = sorted(set(int(m) for m in re.findall(r"^\[(\d+)\]", ref_text, flags=re.MULTILINE)))
    cited_raw = re.findall(r"\[(\d+(?:,\s*\d+)*)\]", body_text)
    cited_nums: set[int] = set()
    for grp in cited_raw:
        for tok in grp.split(","):
            val = int(tok.strip())
            if val <= 50:  # ignore pytest percentages or array indices
                cited_nums.add(val)

    uncited_refs = [r for r in listed_refs if r not in cited_nums]
    dangling_cites = sorted(c for c in cited_nums if c not in listed_refs)

    # Single-source-of-truth numeric consistency check against computed_results.json
    full_body = body_text + "\n" + ref_text
    missing_numbers: list[str] = []
    for row in data["table1"]:
        for key, fmt in (
            ("effective_abbe_limit_um", "{:.3f}"),
            ("michelson_contrast", "{:.3f}"),
            ("extinction_cross_section_um2", "{:.2f}"),
            ("extinction_efficiency_q", "{:.3f}"),
        ):
            s = fmt.format(row[key])
            if s not in full_body:
                missing_numbers.append(f"Table1 {row['mag']}x/NA{row['na']:.2f} {key}={s}")
    for key in ("thin_screen_focus_um", "paraxial_efl_um", "paraxial_bfl_um"):
        s = f"{data['ball_lens'][key]:.2f}"
        if s not in full_body:
            missing_numbers.append(f"ball_lens.{key}={s}")

    passed = not (
        pdf_tr_hits
        or src_tr_hits
        or latex_hits
        or placeholder_hits
        or garbled_hits
        or uncited_refs
        or dangling_cites
        or missing_numbers
    )

    report_lines = [
        "# Automated QA Report (Assignment 6)",
        "",
        f"- **PDF inspected:** `{PDF_PATH.name}` ({n_pages} pages, {PDF_PATH.stat().st_size / 1024:.1f} KB)",
        f"- **Overall status:** {'**PASS**' if passed else '**FAIL**'}",
        "",
        "## 1. Turkish Character & Word Scan (Hard Rule R3)",
        f"- Allowed proper names / verified German terms: {', '.join(ALLOWED_NON_ASCII_TERMS)}",
        f"- PDF hits outside allowed terms: `{pdf_tr_hits}`",
        f"- Source-file hits outside allowed terms: `{src_tr_hits}`",
        "",
        "## 2. Citation Coverage Check (Task T11)",
        f"- Listed references: `{listed_refs}` ({len(listed_refs)} entries)",
        f"- Cited in report body: `{sorted(cited_nums)}`",
        f"- Uncited listed references: `{uncited_refs}`",
        f"- Dangling / unresolved citations: `{dangling_cites}`",
        "",
        "## 3. Single-Source-of-Truth Numeric Consistency (Task T13)",
        f"- Missing/mismatched computed numbers in PDF text: `{missing_numbers}`",
        "",
        "## 4. Glyph, Encoding, LaTeX, and Placeholder Audit (Task T12)",
        f"- Garbled / missing glyph hits (`U+FFFD` / NUL): `{garbled_hits}`",
        f"- Raw LaTeX hits in report body: `{latex_hits}`",
        f"- Placeholder hits (`TODO`/`TBD`/`FIXME`): `{placeholder_hits}`",
        "",
        "## 5. Items Not Completed / Known Limitations",
        "- Köhler (1893), Goodman (2005), and van de Hulst (1957) were dropped because no Crossref DOI could be verified live (logged in `references_verification.md`).",
        "- Wavelength dispersion of water and particle refractive index is neglected (`n_water = 1.33`, constant `n_p`), disclosed explicitly in the report.",
        "- Thin-phase-screen approximation omits 3D volumetric diffraction, multiple internal reflections, and vector polarization coupling.",
        "",
    ]
    QA_REPORT_MD.write_text("\n".join(report_lines), encoding="utf-8")

    print(f"PDF pages: {n_pages} | Size: {PDF_PATH.stat().st_size / 1024:.1f} KB")
    print(f"PDF Turkish hits: {pdf_tr_hits}")
    print(f"Source Turkish hits: {src_tr_hits}")
    print(f"Listed refs ({len(listed_refs)}): uncited={uncited_refs}, dangling={dangling_cites}")
    print(f"Missing computed numbers: {missing_numbers}")
    print(f"Garbled={garbled_hits}, RawLaTeX={latex_hits}, Placeholders={placeholder_hits}")
    if not passed:
        raise SystemExit("FAIL: QA audit detected one or more issues. See qa_report.md.")
    print("PASS: All automated QA gates succeeded cleanly.")


if __name__ == "__main__":
    run_qa()
