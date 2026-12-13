"""Automated text and visual audit for Assignment_5_Raman_Graphene_Report.pdf."""

from __future__ import annotations

import pathlib
import re

import pymupdf

HERE = pathlib.Path(__file__).resolve().parent
PDF_PATH = HERE / "Assignment_5_Raman_Graphene_Report.pdf"
PREVIEW_DIR = HERE / "_pdf_previews"

TURKISH_CHARS = set("çğıİöşüÇĞÖŞÜ")
RAW_LATEX_PATTERNS = (
    r"\\frac\b",
    r"\\Delta\b",
    r"\\tilde\b",
    r"\\lambda\b",
    r"\\omega\b",
    r"\\approx\b",
    r"\\mathrm\b",
)
PLACEHOLDER_PATTERNS = (
    r"\bTODO\b",
    r"\bTBD\b",
    r"\bFIXME\b",
    r"⟨FILL",
    r"⟨MEASURE",
)


def audit_pdf() -> None:
    if not PDF_PATH.exists():
        raise SystemExit(f"FAIL: PDF not found at {PDF_PATH}")

    doc = pymupdf.open(str(PDF_PATH))
    n_pages = len(doc)
    print(f"PDF pages: {n_pages} | Size: {PDF_PATH.stat().st_size / 1024:.1f} KB")

    turkish_hits: list[tuple[int, str]] = []
    latex_hits: list[tuple[int, str]] = []
    placeholder_hits: list[tuple[int, str]] = []

    for pno in range(n_pages):
        text = doc[pno].get_text("text")
        page_num = pno + 1
        # Allow "Abdullah Gül University" on cover page (page 1) only
        check_text = text.replace("Abdullah Gül University", "") if page_num == 1 else text

        found_tr = sorted(ch for ch in TURKISH_CHARS if ch in check_text)
        if found_tr:
            turkish_hits.append((page_num, "".join(found_tr)))

        # Appendix A contains Python source code with matplotlib r"$\lambda_0$" strings;
        # enforce zero raw LaTeX on all report prose pages (pages 1..8 before Appendix A)
        if "Appendix A:" not in text and page_num <= 8:
            for pat in RAW_LATEX_PATTERNS:
                if re.search(pat, text):
                    latex_hits.append((page_num, pat))

        for pat in PLACEHOLDER_PATTERNS:
            if re.search(pat, text):
                placeholder_hits.append((page_num, pat))

    # Render key pages (1..8 + first Appendix A page) for visual inspection
    PREVIEW_DIR.mkdir(exist_ok=True)
    for pno in range(min(n_pages, 9)):
        pix = doc[pno].get_pixmap(dpi=130)
        pix.save(str(PREVIEW_DIR / f"page_{pno + 1:02d}.png"))

    doc.close()

    print("Turkish char hits (outside cover AGU):", turkish_hits)
    print("Raw LaTeX hits (report body):", latex_hits)
    print("Placeholder hits:", placeholder_hits)

    if turkish_hits or latex_hits or placeholder_hits:
        raise SystemExit("FAIL: PDF audit detected issues.")
    print("PASS: PDF audit clean (0 Turkish chars, 0 raw LaTeX, 0 placeholders).")


if __name__ == "__main__":
    audit_pdf()
