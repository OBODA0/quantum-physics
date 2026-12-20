"""Tests for the `python -m fabsim` CLI."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from fabsim.cli import main

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_help_subprocess() -> None:
    """Acceptance: `python -m fabsim --help` prints usage and every option."""
    result = subprocess.run(
        [sys.executable, "-m", "fabsim", "--help"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert "usage: fabsim" in result.stdout
    for option in (
        "--ambient",
        "--temperature-c",
        "--orientation",
        "--thickness-nm",
        "--time-h",
    ):
        assert option in result.stdout


def test_cli_dry_1000_worked_case(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["--ambient", "dry", "--temperature-c", "1000", "--orientation", "100", "--thickness-nm", "100"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "A: 0.2772 um" in out
    assert "Time: 2.85 h" in out


def test_cli_wet_1100_worked_case(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["--ambient", "wet", "--temperature-c", "1100", "--orientation", "100", "--thickness-nm", "500"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "Time: 0.67 h" in out


def test_cli_time_mode_prints_thickness(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["--ambient", "wet", "--temperature-c", "1100", "--orientation", "100", "--time-h", "0.6714"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "Thickness: 500.0 nm" in out


def test_cli_domain_error_returns_two(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["--ambient", "dry", "--temperature-c", "700", "--thickness-nm", "100"])
    captured = capsys.readouterr()
    assert rc == 2
    assert "error:" in captured.err
    assert "does not print A and B" in captured.err


def test_cli_requires_thickness_or_time() -> None:
    with pytest.raises(SystemExit) as excinfo:
        main(["--ambient", "dry", "--temperature-c", "1000"])
    assert excinfo.value.code == 2
