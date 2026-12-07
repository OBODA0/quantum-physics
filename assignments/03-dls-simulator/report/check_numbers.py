"""Check that the numbers quoted in the PDF and printed on Figure 6 still match the model.

The report takes every quoted number from ``numbers_source.py``; this gate recomputes them
the same way and refuses a PDF whose text does not contain them, so a stale build cannot
pass. The builder and the gate import the same module, so the two cannot drift.

The figure leg is separate. Figure 6 prints its block into the PNG (the ``ShiftNumbers``
text chunk); the gate recomputes that block and compares it byte for byte, so a PNG drawn
from an older model fails even when the PDF is untouched. It runs independently of the PDF
leg: a figure drawn today can pass while a PDF left over from an older build does not.
"""

from __future__ import annotations

import re
import sys

from pypdf import PdfReader

from .generate_pdf_report import PDF_PATH
from .numbers_source import figure_numbers, quoted_numbers, quoted_shift_numbers, shift_table
from .shift_figure import FIGURE_PATH, printed_block


def pdf_failures() -> list[str]:
    """Every quoted number that the built PDF does not contain."""
    if not PDF_PATH.exists():
        return [f"{PDF_PATH.name} does not exist"]
    text = re.sub(r"\s+", " ",
                  "\n".join(page.extract_text() or "" for page in PdfReader(str(PDF_PATH)).pages))
    return [f"{name}: {value!r} is not in the PDF text"
            for name, value in quoted_numbers().items() if value not in text]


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
    pdf = pdf_failures()
    figure = figure_failures()
    for failure in pdf:
        print(f"FAIL: {failure}")
    for failure in figure:
        print(f"FAIL: {failure}")
    numbers = quoted_numbers()
    shift = figure_numbers()
    if not pdf:
        print(f"PASS: {len(numbers)} quoted numbers match the model")
    else:
        print(f"FAIL: {len(pdf)} of {len(numbers)} quoted numbers are missing from the PDF")
    if not figure:
        print(f"PASS: Figure 6 prints {len(shift)} numbers that match the model")
    else:
        print(f"FAIL: {len(figure)} Figure 6 number(s) do not match the model")
    return 1 if pdf or figure else 0


if __name__ == "__main__":
    sys.exit(main())
