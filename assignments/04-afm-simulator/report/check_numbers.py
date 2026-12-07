#!/usr/bin/env python3
"""Gate: every number the report prints in text is the number the committed code computes.

One question: is this PDF still true of ``afmsim`` and ``report/tables.py``? Run it against
the built report, or against the assembled submission once #53 exists:

    python report/check_numbers.py                    # the committed report
    python report/check_numbers.py path/to/other.pdf  # any candidate

It recomputes every registered value through ``report/numbers_source.py``, looks for each
one in the PDF's text layer, and then refuses any number in the report body that no
registration explains. Two failure modes, both non-zero:

* a registered value that is absent  - the PDF was built from a different model;
* a number no registration explains  - the text types a value the code does not produce.

The audit covers the body, from section 1 to the References heading. It does not cover
the cover page (a date and two student numbers), the references (bibliographic metadata,
resolved by ``check_pdf.py``) or Appendix A (verbatim source, exercised by pytest). It
cannot reach numbers typeset as LaTeX math: ``report/mathrender.py`` turns those into
images, so they leave no characters in the text layer. ``VERIFICATION.md`` lists that gap
and what falls in it.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys

from pypdf import PdfReader

from .numbers_source import all_numbers

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_PDF = HERE / "Assignment_4_AFM_Simulator_Report.pdf"

BODY_START = "1. Executive Summary & Design Assignment Alignment"
BODY_END = "References"

# Numbers in the body that are not claims about the model. Each rule is a class, so a
# new citation or a renumbered section widens the exemption instead of failing the gate.
# They are applied to the raw text layer, where lines and the markers' own spacing are
# still intact, and only then is the text normalized for matching.
EXEMPTIONS: tuple[tuple[str, str], ...] = (
    (r"Page \d+ of \d+", "page footer"),
    (r"\[(?:\d+)(?:\s*[,–-]\s*\d+)*\]", "citation marker"),
    (r"(?:Tables?|Figures?|Figs?\.|Eq\.|Equations?|Appendix)\s+\d+"
     r"(?:[,\s]+(?:and\s+)?\d+)*", "cross-reference"),
    (r"Assignment\s+\d+", "assignment label"),
    (r"(?m)^\s*\d+(?:\.\d+)*\.?\s+(?=[A-Z])",
     "section number, or a table row label its cell already carries"),
    (r"(?<![\d.])\(\d{1,2}\)(?![\d.])", "equation number"),
    (r"\(N[-−]1\)", "grid arithmetic in the Table 2 caption"),
)

# A numeral is a run of ASCII digits that stands alone: 'Win32' and 'SiO2' are names,
# '25-seed' and '4.76 nm' are numbers.
TOKEN = re.compile(r"(?<![A-Za-z0-9.])\d+(?:\.\d+)?(?![A-Za-z0-9])")


def normalize(text: str) -> str:
    """Collapse every whitespace run to one space, so a reflowed line still matches."""
    return re.sub(r"\s+", " ", text).strip()


def report_body(text: str) -> str:
    """The raw text layer from section 1 to the References heading."""
    start = text.find(BODY_START)
    if start < 0:
        raise ValueError(f"the PDF does not carry the heading {BODY_START!r}")
    end = text.find(BODY_END, start)
    if end < 0:
        raise ValueError(f"the PDF does not carry the {BODY_END!r} heading")
    return text[start:end]


def strip_exemptions(raw: str) -> str:
    """Remove the classes of number that are not model claims, keeping surrounding text."""
    for pattern, _reason in EXEMPTIONS:
        raw = re.sub(pattern, " ", raw)
    return raw


def value_failures(raw_body: str, numbers: dict[str, str]) -> list[str]:
    """Every registered value the report body does not print."""
    body = normalize(raw_body)
    return [f"{name}: {value!r} is not printed in the report body"
            for name, value in numbers.items() if normalize(value) not in body]


def context(body: str, token: str, width: int = 46) -> str:
    """The text around the first unregistered token, for the failure line."""
    match = TOKEN.search(body)
    while match is not None and match.group(0) != token:
        match = TOKEN.search(body, match.end())
    if match is None:
        return token
    left = body[max(0, match.start() - width):match.start()]
    right = body[match.end():match.end() + width]
    return f"...{left}[{token}]{right}..."


def token_failures(raw_body: str, numbers: dict[str, str]) -> list[str]:
    """Every number in the body that no registered value explains.

    The registered values are tokenized the same way, so a table cell '+4.15 ± 0.28'
    explains both of its numbers and nothing else.
    """
    explained = set()
    for value in numbers.values():
        explained.update(TOKEN.findall(value))
    body = normalize(strip_exemptions(raw_body))
    unregistered = [token for token in TOKEN.findall(body) if token not in explained]
    seen: list[str] = []
    failures = []
    for token in unregistered:
        if token in seen:
            continue
        seen.append(token)
        failures.append(f"{token!r} appears in the report body but no registration "
                        f"recomputes it: {context(body, token)}")
    return failures


def check(text: str, numbers: dict[str, str]) -> list[str]:
    """Every failure for a given text layer; empty means the PDF matches the code."""
    body = report_body(text)
    return value_failures(body, numbers) + token_failures(body, numbers)


def pdf_text(path: pathlib.Path) -> str:
    return "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pdf", nargs="?", type=pathlib.Path, default=DEFAULT_PDF,
                        help="the PDF to check (default: the committed report)")
    args = parser.parse_args(argv)

    if not args.pdf.exists():
        print(f"FAIL: {args.pdf} does not exist; build it with python -m report.generate_pdf_report")
        return 1

    numbers = all_numbers()
    failures = check(pdf_text(args.pdf), numbers)
    for failure in failures:
        print(f"FAIL: {failure}")
    if failures:
        print(f"FAIL: {len(failures)} of {len(numbers)} registered numbers could not be "
              f"accounted for in {args.pdf.name}")
        return 1
    print(f"PASS: {len(numbers)} registered numbers are printed in {args.pdf.name} "
          f"and every other number in the body is one of them")
    return 0


if __name__ == "__main__":
    sys.exit(main())
