"""Check that the numbers printed in the PDF and on Figure 6 still match the model.

The report takes every number it quotes from ``numbers_source.py`` and every table cell
from ``report/tables.py``; this gate recomputes all of them and refuses a PDF whose text
does not contain them, so a stale build cannot pass. The builder and the gate import the
same modules, so the two cannot drift.

The figure leg is separate. Figure 6 prints its block into the PNG (the ``ShiftNumbers``
text chunk); the gate recomputes that block and compares it byte for byte, so a PNG drawn
from an older model fails even when the PDF is untouched. It runs independently of the PDF
leg: a figure drawn today can pass while a PDF left over from an older build does not.

What the PDF leg cannot see: text inside a figure's pixels. Figures 1-5 are static renders
and captures, so a number that appears only on one of them is not checked here by
construction; the numbers their captions quote are, because a caption is text.
"""

from __future__ import annotations

import re
import sys

from pypdf import PdfReader

from .generate_pdf_report import PDF_PATH
from .numbers_source import figure_numbers, quoted_numbers, quoted_shift_numbers, shift_table
from .shift_figure import FIGURE_PATH, printed_block
from .tables import (table_aggregation_study, table_size_variation,
                     table_solvents_properties, table_stokes_einstein_validation,
                     table_temperature_dependence)

TABLE_BUILDERS = (
    ("Table 1", table_solvents_properties),
    ("Table 2", table_stokes_einstein_validation),
    ("Table 3", table_size_variation),
    ("Table 4", table_aggregation_study),
    ("Table 5", table_temperature_dependence),
)


def table_cells() -> dict[str, list[str]]:
    """Every non-header cell of every table the PDF typesets, recomputed now."""
    return {name: [cell for row in builder()[1:] for cell in row]
            for name, builder in TABLE_BUILDERS}


def pdf_text() -> str:
    return re.sub(r"\s+", " ",
                  "\n".join(page.extract_text() or "" for page in PdfReader(str(PDF_PATH)).pages))


def pdf_failures() -> tuple[list[str], int]:
    """Every quoted number and table cell that the built PDF does not contain."""
    if not PDF_PATH.exists():
        return [f"{PDF_PATH.name} does not exist"], 0
    text = pdf_text()
    numbers = {**quoted_numbers(), **quoted_shift_numbers()}
    failures = [f"{name}: {value!r} is not in the PDF text"
                for name, value in numbers.items() if value not in text]
    cells = table_cells()
    checked = 0
    for name, values in cells.items():
        for value in values:
            checked += 1
            if value not in text:
                failures.append(f"{name}: cell {value!r} is not in the PDF text")
    return failures, len(numbers) + checked


def figure_failures() -> list[str]:
    """Figure 6's printed block, compared with a fresh recomputation."""
    if not FIGURE_PATH.exists():
        return [f"{FIGURE_PATH.name} does not exist; run python -m report.shift_figure"]
    block = printed_block(FIGURE_PATH)
    expected = "\n".join(shift_table())
    if block != expected:
        drawn = block.splitlines()
        fresh = expected.splitlines()
        line = next((i for i, (a, b) in enumerate(zip(drawn, fresh)) if a != b),
                    min(len(drawn), len(fresh)))
        old = drawn[line] if line < len(drawn) else "<missing>"
        new = fresh[line] if line < len(fresh) else "<missing>"
        return [f"{FIGURE_PATH.name}: the printed block is stale at line {line + 1}: "
                f"{old!r} in the PNG, {new!r} from the model"]
    return [f"{name}: {value!r} is not in the figure's printed block"
            for name, value in figure_numbers().items() if value not in block]


def main() -> int:
    pdf, checked = pdf_failures()
    figure = figure_failures()
    for failure in pdf:
        print(f"FAIL: {failure}")
    for failure in figure:
        print(f"FAIL: {failure}")
    if not pdf:
        print(f"PASS: {checked} quoted numbers and table cells match the model")
    else:
        print(f"FAIL: {len(pdf)} of {checked} quoted numbers and table cells "
              f"are missing from the PDF")
    if not figure:
        print(f"PASS: Figure 6 prints {len(figure_numbers())} numbers that match the model")
    else:
        print(f"FAIL: {len(figure)} Figure 6 number(s) do not match the model")
    return 1 if pdf or figure else 0


if __name__ == "__main__":
    sys.exit(main())
