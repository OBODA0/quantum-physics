#!/usr/bin/env python3
"""One command for every gate in Assignment 4, one line per step, stop at the first failure.

From the repository root:

    python3 assignments/04-afm-simulator/tools/check_all.py
    python3 assignments/04-afm-simulator/tools/check_all.py --offline         # no DOI lookups
    python3 assignments/04-afm-simulator/tools/check_all.py --pdf other.pdf   # a candidate PDF

The steps run in this order, and a step only starts when the one before it passed:

1. ``pytest`` - the simulator's unit and physics tests, plus ``tests/test_model_doc.py``,
   which holds ``docs/model.md`` to the code.
2. ``report/check_numbers.py`` - every number the report prints is the number the code
   computes, and no other number is printed.
3. ``report/check_pdf.py`` - one self-contained PDF: 39 pages of text layer, the nine
   required headings, every DOI resolved, no embedded files, figures as images.

Each step prints one line: result, name, wall time, and the step's own last line. A failure
prints the last ``--tail`` lines of that step's output and nothing after it runs, because a
report whose numbers are wrong is not worth checking for fonts.
"""

from __future__ import annotations

import argparse
import os
import pathlib
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
ASSIGNMENT = HERE.parent
DEFAULT_PDF = ASSIGNMENT / "report" / "Assignment_4_AFM_Simulator_Report.pdf"


def default_python() -> str:
    """The assignment's venv when it exists, otherwise the interpreter running this file."""
    venv = ASSIGNMENT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    return str(venv) if venv.exists() else sys.executable


def relative(path: pathlib.Path) -> str:
    try:
        return path.resolve().relative_to(pathlib.Path.cwd().resolve()).as_posix()
    except ValueError:
        return str(path)


def steps(python: str, pdf: pathlib.Path, offline: bool) -> list[tuple[str, list[str]]]:
    return [
        ("pytest", [python, "-m", "pytest", "-q"]),
        ("numbers", [python, "-m", "report.check_numbers", str(pdf)]),
        ("pdf", [python, "-m", "report.check_pdf", str(pdf)] + (["--offline"] if offline else [])),
    ]


def last_line(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines[-1] if lines else ""


def as_text(value: object) -> str:
    """TimeoutExpired may hand back bytes or str depending on how the child wrote."""
    if isinstance(value, bytes):
        return value.decode("utf-8", "replace")
    if isinstance(value, str):
        return value
    return ""


def run_step(command: list[str], timeout: float) -> tuple[int, str]:
    """Run one step in the assignment directory and return its exit code and combined output."""
    env = dict(os.environ)
    env.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        done = subprocess.run(
            command, cwd=str(ASSIGNMENT), env=env, timeout=timeout,
            capture_output=True, text=True,
        )
    except subprocess.TimeoutExpired as expired:
        output = as_text(expired.stdout) + as_text(expired.stderr)
        return 124, output + f"\n[timed out after {timeout:.0f} s]"
    except FileNotFoundError as missing:
        return 127, f"[cannot run {command[0]}: {missing}]"
    return done.returncode, (done.stdout or "") + (done.stderr or "")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="run every Assignment 4 gate, one line per step, stop at the first failure",
    )
    parser.add_argument("--python", default=default_python(),
                        help="interpreter for the steps (default: the assignment's .venv, else this one)")
    parser.add_argument("--pdf", type=pathlib.Path, default=DEFAULT_PDF,
                        help=f"PDF to check (default: {DEFAULT_PDF.name})")
    parser.add_argument("--offline", action="store_true",
                        help="skip DOI resolution in the PDF check and report the skip")
    parser.add_argument("--tail", type=int, default=15,
                        help="lines of a failing step's output to print (default: 15)")
    parser.add_argument("--timeout", type=float, default=900.0,
                        help="seconds allowed per step (default: 900)")
    args = parser.parse_args(argv)

    pdf = args.pdf if args.pdf.is_absolute() else (pathlib.Path.cwd() / args.pdf)
    plan = steps(args.python, pdf, args.offline)

    print(f"check_all: {relative(ASSIGNMENT)}")
    print(f"python:    {args.python}")
    print(f"pdf:       {pdf}")

    width = max(len(name) for name, _ in plan)
    started = time.monotonic()
    for index, (name, command) in enumerate(plan, start=1):
        step_started = time.monotonic()
        code, output = run_step(command, args.timeout)
        elapsed = time.monotonic() - step_started
        detail = last_line(output) or f"exit {code}"
        if code != 0:
            print(f"FAIL  {name:<{width}}  {elapsed:6.1f}s  {detail}")
            lines = [line for line in output.splitlines() if line.strip()]
            tail = lines[-args.tail:] if args.tail > 0 else []
            for line in tail:
                print(f"      {line}")
            print(f"RESULT: FAIL at step {index} of {len(plan)} ({name}), exit {code}")
            return code if code else 1
        print(f"PASS  {name:<{width}}  {elapsed:6.1f}s  {detail}")

    print(f"RESULT: PASS ({len(plan)} steps) in {time.monotonic() - started:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
