"""Tests for the `python -m fabsim` CLI."""

from __future__ import annotations

import json
import re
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
    assert "A: 0.2772 µm" in out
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
    assert "τ: 0 h" in out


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
    assert "τ: 0.508034 h" in out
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
    assert "valid from 700 to 1200 °C" in captured.err


def test_help_lists_all_six_parameter_groups() -> None:
    """Acceptance: --help exposes every parameter flag and its group."""
    result = subprocess.run(
        [sys.executable, "-m", "fabsim", "--help"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    for heading in (
        "oxidation parameters",
        "multi-step oxidation sequence",
        "dopant diffusion parameters",
        "thermal budget",
    ):
        assert heading in result.stdout
    for option in (
        "--ambient",
        "--temperature-c",
        "--orientation",
        "--rate-model",
        "--initial-oxide-nm",
        "--thickness-nm",
        "--time-h",
        "--step",
        "--species",
        "--background-cm3",
        "--surface-cm3",
        "--predep-temp-c",
        "--predep-time-s",
        "--drivein-temp-c",
        "--drivein-time-s",
        "--budget-step",
    ):
        assert option in result.stdout


def test_cli_sequence_wet_dry_chain(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(
        [
            "--step",
            "wet:920:1",
            "--step",
            "dry:1000:1",
            "--orientation",
            "100",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    assert "Deal-Grove oxidation (sequence)" in out
    assert "Step 1: wet H₂O at 920 °C for 1 h, start 0.0 nm, end 196.0 nm" in out
    assert "Step 2: dry O₂ at 1000 °C for 1 h, start 196.0 nm, end 213.0 nm" in out
    assert "Final thickness: 213.0 nm" in out
    assert "Total time: 2 h" in out


def test_cli_orientation_111_uses_111_constants(
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(
        [
            "--ambient",
            "dry",
            "--temperature-c",
            "1000",
            "--orientation",
            "111",
            "--thickness-nm",
            "100",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    assert "Orientation: (111)" in out
    assert "A: 0.165 µm" in out
    assert "Time: 1.89 h" in out


def test_cli_predep_and_drivein_junction(
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(
        [
            "--species",
            "B",
            "--background-cm3",
            "1e16",
            "--surface-cm3",
            "1.3e20",
            "--predep-temp-c",
            "900",
            "--predep-time-s",
            "600",
            "--drivein-temp-c",
            "1100",
            "--drivein-time-s",
            "3600",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    assert "Species: B" in out
    assert "Background Cʙ: 1e+16 cm⁻³" in out
    assert "D: 9.308e-16 cm²/s" in out
    assert "Q: 1.096e+14 cm⁻²" in out
    assert "Predep junction xⱼ: 41.8 nm" in out
    assert "C(0,t): 2.717e+18 cm⁻³" in out
    assert "Drive-in junction xⱼ: 1.0778 µm" in out


def test_cli_thermal_budget_accumulates_steps(
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(
        [
            "--species",
            "B",
            "--budget-step",
            "900:600",
            "--budget-step",
            "1100:3600",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    assert "Thermal budget: 2 steps" in out
    assert "D*t = 5.585e-13 cm²" in out
    assert "D*t = 5.182e-10 cm²" in out
    assert "(Dt)ₑff: 5.187e-10 cm²" in out
    assert "Diffusion length sqrt((Dt)ₑff): 227.8 nm" in out


def test_cli_standalone_drivein_uses_dose_flag(
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(
        [
            "--species",
            "P",
            "--background-cm3",
            "1e16",
            "--dose-cm2",
            "1.1e14",
            "--drivein-temp-c",
            "1100",
            "--drivein-time-s",
            "3600",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    assert "Species: P" in out
    assert "Drive-in: 1100 °C for 3600 s, Q = 1.100e+14 cm⁻²" in out
    assert "Drive-in junction xⱼ:" in out
    assert "Predeposition:" not in out


def test_cli_help_and_output_have_no_raw_typography_markers(
    capsys: pytest.CaptureFixture[str],
) -> None:
    help_result = subprocess.run(
        [sys.executable, "-m", "fabsim", "--help"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert help_result.returncode == 0
    assert "_" not in help_result.stdout
    assert "^" not in help_result.stdout
    rc = main(
        [
            "--species",
            "B",
            "--background-cm3",
            "1e16",
            "--surface-cm3",
            "1.3e20",
            "--predep-temp-c",
            "900",
            "--predep-time-s",
            "600",
            "--budget-step",
            "900:600",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    assert "_" not in out
    assert "^" not in out


def test_cli_sequence_rejects_single_step_flags(
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(["--step", "wet:920:1", "--ambient", "wet"])
    captured = capsys.readouterr()
    assert rc == 2
    assert "error:" in captured.err
    assert "sequence mode takes ambient and temperature" in captured.err


def test_cli_budget_requires_species(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["--budget-step", "900:600"])
    captured = capsys.readouterr()
    assert rc == 2
    assert "--species is required" in captured.err


def test_cli_drivein_requires_dose_or_predep(
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(
        [
            "--species",
            "B",
            "--drivein-temp-c",
            "1100",
            "--drivein-time-s",
            "3600",
        ]
    )
    captured = capsys.readouterr()
    assert rc == 2
    assert "standalone drive-in needs --dose-cm2" in captured.err


def test_cli_version_subprocess() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "fabsim", "--version"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout.strip() == "fabsim 0.2.0"


def test_cli_json_single_oxidation_has_required_keys(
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
            "--time-h",
            "1",
            "--json",
        ]
    )
    captured = capsys.readouterr()
    assert rc == 0
    payload = json.loads(captured.out)
    for key in (
        "version",
        "timestamp_utc",
        "mode",
        "model",
        "rate_model",
        "inputs",
        "outputs",
    ):
        assert key in payload
    assert payload["version"] == "0.2.0"
    assert payload["mode"] == "single_oxidation"
    assert payload["rate_model"] == "table"
    assert payload["inputs"]["ambient"] == "dry"
    assert payload["inputs"]["temperature_c"] == 1000.0
    assert payload["outputs"]["thickness_nm"] == pytest.approx(49.1, abs=0.1)
    assert payload["outputs"]["source"].startswith("D04 s13 Table 2")
    assert re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", payload["timestamp_utc"]
    )


def test_cli_json_sequence_and_dopant_payloads(
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(
        [
            "--step",
            "wet:920:1",
            "--step",
            "dry:1000:1",
            "--orientation",
            "100",
            "--json",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    payload = json.loads(out)
    assert payload["mode"] == "sequence"
    assert payload["outputs"]["final_thickness_nm"] == pytest.approx(213.0, abs=0.1)
    assert len(payload["outputs"]["steps"]) == 2

    rc = main(
        [
            "--species",
            "B",
            "--background-cm3",
            "1e16",
            "--surface-cm3",
            "1.3e20",
            "--predep-temp-c",
            "900",
            "--predep-time-s",
            "600",
            "--drivein-temp-c",
            "1100",
            "--drivein-time-s",
            "3600",
            "--json",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    payload = json.loads(out)
    assert payload["mode"] == "dopant"
    assert payload["outputs"]["predeposition"]["Q_cm2"] == pytest.approx(
        1.096e14, rel=1e-2
    )
    assert "drivein" in payload["outputs"]
    assert payload["outputs"]["drivein"]["junction_depth_nm"] == pytest.approx(
        1078.0, abs=5.0
    )


def test_cli_out_writes_json_and_keeps_text_output(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    out_path = tmp_path / "nested" / "dir" / "result.json"
    rc = main(
        [
            "--ambient",
            "dry",
            "--temperature-c",
            "1000",
            "--orientation",
            "100",
            "--thickness-nm",
            "100",
            "--out",
            str(out_path),
        ]
    )
    captured = capsys.readouterr()
    assert rc == 0
    assert "Time: 2.85 h" in captured.out
    assert out_path.exists()
    payload = json.loads(out_path.read_text())
    assert payload["version"] == "0.2.0"
    assert payload["outputs"]["time_h"] == pytest.approx(2.8539, abs=0.01)


def test_cli_json_and_out_write_identical_content(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    out_path = tmp_path / "a" / "b" / "result.json"
    rc = main(
        [
            "--ambient",
            "dry",
            "--temperature-c",
            "1000",
            "--orientation",
            "100",
            "--thickness-nm",
            "100",
            "--json",
            "--out",
            str(out_path),
        ]
    )
    captured = capsys.readouterr()
    assert rc == 0
    assert captured.out == out_path.read_text()
    assert json.loads(captured.out)["outputs"]["time_h"] == pytest.approx(
        2.8539, abs=0.01
    )
