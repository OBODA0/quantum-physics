"""Tests for the pure `fabsim.format` module and the CLI import boundary."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from fabsim import format as fmt
from fabsim.gui import compute

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_format_module_does_not_import_tkinter_or_gui() -> None:
    code = (
        "import sys\n"
        "import fabsim.format\n"
        "print('tkinter' in sys.modules)\n"
        "print('fabsim.gui' in sys.modules)\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["False", "False"]


def test_cli_does_not_import_gui_module() -> None:
    code = (
        "import sys\n"
        "import fabsim.cli\n"
        "print('fabsim.gui' in sys.modules)\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "False"


def test_gui_reexports_format_helpers() -> None:
    import fabsim.gui as gui

    assert gui.typeset_text is fmt.typeset_text
    assert gui.format_sections is fmt.format_sections
    assert gui.format_report is fmt.format_report


def test_format_sections_raw_and_report_shape() -> None:
    result = compute()
    raw = fmt.format_sections_raw(result)
    assert list(raw) == [
        "Oxide thickness",
        "Dopant profile",
        "Junction depth",
        "Thermal budget",
    ]
    report = fmt.format_report(result)
    assert "Oxide thickness" in report
    assert "_" not in report
    assert "^" not in report
