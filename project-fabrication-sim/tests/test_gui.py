"""Tests for the Tkinter GUI compute path and `--gui` CLI wiring."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

import fabsim.gui as gui
from fabsim.cli import main
from fabsim.diffusion import predeposition
from fabsim.drivein import thermal_budget
from fabsim.gui import (
    PREDEPOSITION_SURFACE_CONCENTRATION_CM3,
    GuiInputs,
    compute,
    format_report,
    format_sections,
)
from fabsim.oxidation import NM_PER_UM, oxidize_step

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_cli_help_lists_gui_flag_without_display() -> None:
    env = dict(os.environ)
    env.pop("DISPLAY", None)
    result = subprocess.run(
        [sys.executable, "-m", "fabsim", "--help"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )
    assert result.returncode == 0
    assert "--gui" in result.stdout


def test_cli_gui_flag_calls_launch_gui(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    called = []
    monkeypatch.setattr(gui, "launch_gui", lambda: called.append(True) or 0)
    rc = main(["--gui"])
    assert rc == 0
    assert called == [True]


def test_compute_default_matches_oxidation_diffusion_and_budget() -> None:
    result = compute()
    expected_ox = oxidize_step(
        ambient="dry",
        temperature_c=1000.0,
        duration_h=1.0,
        orientation="100",
        rate_model="table",
    ).end_thickness_um
    assert result.thickness_nm == pytest.approx(expected_ox * NM_PER_UM)
    assert result.thickness_nm == pytest.approx(49.1, abs=0.1)

    expected_budget = thermal_budget("B", [(1000.0, 3600.0)])
    assert result.thermal_dt_cm2 == pytest.approx(expected_budget.Dt_cm2)
    assert result.thermal_diffusion_length_nm == pytest.approx(
        expected_budget.diffusion_length_cm * 1.0e7
    )

    expected_predep = predeposition(
        1000.0, 3600.0, "B", PREDEPOSITION_SURFACE_CONCENTRATION_CM3
    )
    assert result.junction_depth_nm == pytest.approx(
        expected_predep.profile.junction_depth_cm(1.0e16) * 1.0e7
    )
    assert result.junction_depth_nm == pytest.approx(398.5, abs=0.1)
    assert len(result.profile) == 9


def test_compute_sequence_reproduces_d04_wet_dry_cycle() -> None:
    result = compute(
        GuiInputs(
            ambient="wet",
            orientation="100",
            sequence="wet 920 1; dry 1000 1",
        )
    )
    assert result.thickness_nm == pytest.approx(213.0, abs=0.1)
    assert result.total_time_h == pytest.approx(2.0)
    assert len(result.oxidation_steps) == 2
    assert "196.0" in result.oxidation_steps[0]
    assert "213.0" in result.oxidation_steps[1]


def test_compute_table_rejects_untabulated_temperature() -> None:
    with pytest.raises(ValueError) as excinfo:
        compute(
            GuiInputs(
                temperature_c=1050.0,
                duration_h=1.0,
                ambient="dry",
                orientation="100",
                initial_oxide_nm=0.0,
            )
        )
    message = str(excinfo.value)
    assert "1050" in message
    assert "arrhenius" in message


def test_compute_arrhenius_computes_at_untabulated_temperature() -> None:
    result = compute(
        GuiInputs(
            temperature_c=1050.0,
            duration_h=1.0,
            ambient="dry",
            orientation="100",
            rate_model="arrhenius",
            initial_oxide_nm=0.0,
        )
    )
    expected_ox = oxidize_step(
        ambient="dry",
        temperature_c=1050.0,
        duration_h=1.0,
        orientation="100",
        rate_model="arrhenius",
        initial_thickness_um=0.0,
    ).end_thickness_um
    assert result.thickness_nm == pytest.approx(expected_ox * NM_PER_UM)
    assert "D04 s16 Table 6.2" in result.oxidation_source


def test_compute_initial_oxide_sets_tau_and_thickens_oxide() -> None:
    bare = compute(GuiInputs(initial_oxide_nm=0.0))
    seeded = compute(GuiInputs(initial_oxide_nm=20.0))
    expected_ox = oxidize_step(
        ambient="dry",
        temperature_c=1000.0,
        duration_h=1.0,
        orientation="100",
        rate_model="table",
        initial_thickness_um=20.0 / NM_PER_UM,
    ).end_thickness_um
    assert seeded.thickness_nm == pytest.approx(expected_ox * NM_PER_UM)
    assert seeded.thickness_nm > bare.thickness_nm


def test_compute_tau_input_overrides_tabulated_tau() -> None:
    result = compute(GuiInputs(tau_h=0.0, initial_oxide_nm=None))
    bare_table = compute(GuiInputs(initial_oxide_nm=0.0))
    assert result.thickness_nm == pytest.approx(bare_table.thickness_nm)


def test_format_sections_has_four_outputs() -> None:
    result = compute()
    sections = format_sections(result)
    assert list(sections) == [
        "Oxide thickness",
        "Dopant profile",
        "Junction depth",
        "Thermal budget",
    ]
    report = format_report(result)
    for heading in sections:
        assert heading in report
    assert "nm after 1 h" in sections["Oxide thickness"]
    assert "Species: B" in sections["Dopant profile"]
    assert "398.5" in sections["Junction depth"]
    assert "sqrt((Dt)ₑff)" in sections["Thermal budget"]


def test_typeset_text_maps_ascii_notation() -> None:
    assert gui.typeset_text("C_B = 1e16 cm^-3") == "Cʙ = 1e16 cm⁻³"
    assert gui.typeset_text("x_j = 41.8 nm; C_s = 1.3e20 cm^-3") == (
        "xⱼ = 41.8 nm; Cₛ = 1.3e20 cm⁻³"
    )
    assert gui.typeset_text("(Dt)_eff = sum D(T_i) t_i") == (
        "(Dt)ₑff = sum D(Tᵢ) tᵢ"
    )
    assert gui.typeset_text("x_i^2 + A x_i; tau; um^2/h; 1000 C") == (
        "xᵢ² + A xᵢ; τ; µm²/h; 1000 °C"
    )
    assert gui.typeset_text("T_max, D_0, E_A") == "Tₘₐₓ, D₀, Eᴀ"


def test_format_report_has_no_raw_underscore_or_caret() -> None:
    report = format_report(compute())
    assert "_" not in report
    assert "^" not in report
    assert "Cₛ = 1.300e+20 cm⁻³" in report
    assert "Cʙ = 1.000e+16 cm⁻³" in report
    assert "(Dt)ₑff = " in report


def test_profile_at_junction_equals_background() -> None:
    result = compute()
    # Nine samples span 0 to 2*x_j, so the middle sample sits at x_j.
    middle = result.profile[len(result.profile) // 2]
    assert middle.x_nm == pytest.approx(result.junction_depth_nm)
    assert middle.concentration_cm3 == pytest.approx(1.0e16, rel=1e-5)
    concentrations = [sample.concentration_cm3 for sample in result.profile]
    assert concentrations == sorted(concentrations, reverse=True)


@pytest.mark.parametrize(
    ("inputs", "message"),
    [
        (
            GuiInputs(initial_oxide_nm=10.0, tau_h=0.1),
            "either initial oxide x_i or tau",
        ),
        (
            GuiInputs(background_cm3=2.0e20),
            "no junction",
        ),
        (
            GuiInputs(sequence="dry 1000"),
            "sequence must list",
        ),
        (
            GuiInputs(duration_h=-1.0),
            "duration_h must be finite and nonnegative",
        ),
    ],
)
def test_compute_rejects_invalid_inputs(inputs: GuiInputs, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        compute(inputs)


def test_compute_path_imports_when_tkinter_is_blocked() -> None:
    code = (
        "import importlib.abc, sys\n"
        "class Block(importlib.abc.MetaPathFinder):\n"
        "    def find_spec(self, fullname, path, target=None):\n"
        "        if fullname == 'tkinter' or fullname.startswith('tkinter.'):\n"
        "            raise ImportError('blocked tkinter')\n"
        "        return None\n"
        "sys.meta_path.insert(0, Block())\n"
        "from fabsim.gui import compute\n"
        "print(f'{compute().thickness_nm:.1f}')\n"
    )
    env = dict(os.environ)
    env.pop("DISPLAY", None)
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "49.1"


def test_launch_gui_reports_missing_tkinter(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(gui, "tk", None)
    monkeypatch.setattr(gui, "ttk", None)
    rc = gui.launch_gui()
    assert rc == 2
    assert "tkinter is not available" in capsys.readouterr().err
