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


def test_help_lists_rate_model_and_initial_oxide() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "fabsim", "--help"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert "--rate-model" in result.stdout
    assert "--initial-oxide-nm" in result.stdout


def test_cli_arrhenius_dry_1000_prints_3_17_h(
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(
        [
            "--ambient",
            "dry",
            "--temperature-c",
            "1000",
            "--orientation",
            "100",
            "--rate-model",
            "arrhenius",
            "--thickness-nm",
            "100",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    assert "Time: 3.17 h" in out
    assert "D04 s16 Table 6.2" in out


def test_cli_arrhenius_wet_1100_prints_0_64_h(
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(
        [
            "--ambient",
            "wet",
            "--temperature-c",
            "1100",
            "--orientation",
            "100",
            "--rate-model",
            "arrhenius",
            "--thickness-nm",
            "500",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    assert "Time: 0.64 h" in out
    assert "tau: 0 h" in out


def test_cli_initial_oxide_overrides_tabulated_tau(
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(
        [
            "--ambient",
            "dry",
            "--temperature-c",
            "1000",
            "--orientation",
            "100",
            "--initial-oxide-nm",
            "20",
            "--thickness-nm",
            "100",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    assert "tau: 0.508034 h" in out
    assert "Time: 2.72 h" in out


def test_cli_arrhenius_out_of_range_returns_two(
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(
        [
            "--ambient",
            "dry",
            "--temperature-c",
            "600",
            "--orientation",
            "100",
            "--rate-model",
            "arrhenius",
            "--thickness-nm",
            "100",
        ]
    )
    captured = capsys.readouterr()
    assert rc == 2
    assert "error:" in captured.err
    assert "valid from 700 to 1200 C" in captured.err
