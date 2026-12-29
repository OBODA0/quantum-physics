"""Xvfb/Tk tests for the Phase 1B workflow GUI wiring."""

from __future__ import annotations

import json
import math
import threading
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

import fabsim
import fabsim.gui as gui
from fabsim.gui import (
    DECK05_NAME,
    StepRow,
    build_recipe,
    compute,
    run_gui_recipe,
)
from fabsim.recipe import (
    DriveIn,
    OxidationLeg,
    Predeposition,
    Recipe,
    presets,
)
from fabsim.study import flatten_outputs, run_recipe


@pytest.fixture
def tk_root():
    tk = pytest.importorskip("tkinter")
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        pytest.skip(f"no display for Tk: {exc}")
    try:
        yield root
    finally:
        try:
            root.destroy()
        except tk.TclError:
            pass


def _make_gui(root):
    window = gui.FabricationGUI(root)
    root.update_idletasks()
    return window


def _max_numeric_diff(a: Any, b: Any) -> float:
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            return math.inf
        return max((_max_numeric_diff(a[key], b[key]) for key in a), default=0.0)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            return math.inf
        return max(
            (_max_numeric_diff(x, y) for x, y in zip(a, b)), default=0.0
        )
    if isinstance(a, bool) or isinstance(b, bool):
        return 0.0 if a == b else math.inf
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b))
    return 0.0 if a == b else math.inf


def test_step_table_is_editable_and_drives_recipe_run(tk_root) -> None:
    window = _make_gui(tk_root)
    assert len(window.oxidation_rows) == 1
    assert window.get_oxidation_rows() == (StepRow("dry", 1000.0, 1.0),)

    window.add_oxidation_row("wet", "920", "1")
    window.update_outputs()
    assert window.error_var.get() == ""
    result = window.last_run_result
    assert result is not None
    expected = run_recipe(
        build_recipe(
            name="gui_recipe",
            oxidation_steps=(
                StepRow("dry", 1000.0, 1.0),
                StepRow("wet", 920.0, 1.0),
            ),
            background_cm3=1.0e16,
            orientation="100",
            rate_model="table",
        )
    )
    assert result["outputs"]["oxidation"]["final_thickness_nm"] == pytest.approx(
        expected["outputs"]["oxidation"]["final_thickness_nm"], rel=1e-12
    )
    assert "Step 2" in window.section_texts["Oxide thickness"].get("1.0", "end")
    assert len(window.get_oxidation_rows()) == 2

    window.remove_oxidation_row(1)
    window.update_outputs()
    assert len(window.oxidation_rows) == 1
    assert window.last_run_result is not None
    assert window.last_run_result["outputs"]["oxidation"]["total_time_h"] == pytest.approx(1.0)

    window.oxidation_rows[0]["temp_var"].set("1100")
    window.update_outputs()
    expected_1100 = run_recipe(
        build_recipe(
            name="gui_recipe",
            oxidation_steps=(StepRow("dry", 1100.0, 1.0),),
            background_cm3=1.0e16,
        )
    )
    assert window.last_run_result["outputs"]["oxidation"][
        "final_thickness_nm"
    ] == pytest.approx(
        expected_1100["outputs"]["oxidation"]["final_thickness_nm"], rel=1e-12
    )


def test_sequence_edit_after_load_updates_table_and_compute(tk_root) -> None:
    window = _make_gui(tk_root)
    loaded = Recipe(
        name="two_leg",
        oxidation_steps=(
            OxidationLeg("wet", 920.0, 1.0),
            OxidationLeg("dry", 1000.0, 1.0),
        ),
        predeposition=None,
        drivein=None,
        background_cm3=1.0e16,
    )
    window.apply_recipe(loaded)
    window.update_outputs()
    assert window.sequence_var.get() == "wet 920 1; dry 1000 1"
    assert len(window.oxidation_rows) == 2

    window.sequence_var.set("dry 1100 2")
    window.update_outputs()
    assert window.error_var.get() == ""
    assert window.sequence_var.get() == "dry 1100 2"
    assert window.get_oxidation_rows() == (StepRow("dry", 1100.0, 2.0),)
    assert len(window.oxidation_rows) == 1
    result = window.last_run_result
    assert result is not None
    legs = result["outputs"]["oxidation"]["legs"]
    assert [
        (leg["ambient"], leg["temperature_c"], leg["time_h"]) for leg in legs
    ] == [("dry", 1100.0, 2.0)]
    assert result["outputs"]["oxidation"]["total_time_h"] == pytest.approx(2.0)
    expected = run_recipe(
        Recipe(
            name="two_leg",
            oxidation_steps=(OxidationLeg("dry", 1100.0, 2.0),),
            predeposition=None,
            drivein=None,
            background_cm3=1.0e16,
        )
    )
    assert result["outputs"]["oxidation"][
        "final_thickness_nm"
    ] == pytest.approx(
        expected["outputs"]["oxidation"]["final_thickness_nm"], rel=1e-12
    )


def test_row_edit_after_load_updates_sequence_and_compute(tk_root) -> None:
    window = _make_gui(tk_root)
    loaded = Recipe(
        name="two_leg",
        oxidation_steps=(
            OxidationLeg("wet", 920.0, 1.0),
            OxidationLeg("dry", 1000.0, 1.0),
        ),
        predeposition=None,
        drivein=None,
        background_cm3=1.0e16,
    )
    window.apply_recipe(loaded)
    window.update_outputs()

    window.oxidation_rows[1]["temp_var"].set("1100")
    window.update_outputs()
    assert window.error_var.get() == ""
    assert window.sequence_var.get() == "wet 920 1; dry 1100 1"
    assert window.get_oxidation_rows() == (
        StepRow("wet", 920.0, 1.0),
        StepRow("dry", 1100.0, 1.0),
    )
    result = window.last_run_result
    assert result is not None
    legs = result["outputs"]["oxidation"]["legs"]
    assert [
        (leg["ambient"], leg["temperature_c"], leg["time_h"]) for leg in legs
    ] == [("wet", 920.0, 1.0), ("dry", 1100.0, 1.0)]
    expected = run_recipe(
        Recipe(
            name="two_leg",
            oxidation_steps=(
                OxidationLeg("wet", 920.0, 1.0),
                OxidationLeg("dry", 1100.0, 1.0),
            ),
            predeposition=None,
            drivein=None,
            background_cm3=1.0e16,
        )
    )
    assert result["outputs"]["oxidation"][
        "final_thickness_nm"
    ] == pytest.approx(
        expected["outputs"]["oxidation"]["final_thickness_nm"], rel=1e-12
    )


def test_preset_sequence_edit_then_row_edit_no_silent_discard(tk_root) -> None:
    window = _make_gui(tk_root)
    window.apply_preset(DECK05_NAME)
    window.update_outputs()
    assert window.sequence_var.get() == "dry 900 0.1666667; dry 1100 1"
    assert len(window.oxidation_rows) == 2

    window.sequence_var.set("dry 1000 1")
    window.update_outputs()
    assert window.error_var.get() == ""
    assert window.sequence_var.get() == "dry 1000 1"
    assert len(window.oxidation_rows) == 1
    assert window.get_oxidation_rows() == (StepRow("dry", 1000.0, 1.0),)
    result = window.last_run_result
    assert result is not None
    assert result["outputs"]["oxidation"]["total_time_h"] == pytest.approx(1.0)
    assert [
        (leg["ambient"], leg["temperature_c"], leg["time_h"])
        for leg in result["outputs"]["oxidation"]["legs"]
    ] == [("dry", 1000.0, 1.0)]

    window.oxidation_rows[0]["temp_var"].set("1100")
    window.update_outputs()
    assert window.error_var.get() == ""
    assert window.sequence_var.get() == "dry 1100 1"
    assert window.get_oxidation_rows() == (StepRow("dry", 1100.0, 1.0),)
    result = window.last_run_result
    assert result is not None
    assert [
        (leg["ambient"], leg["temperature_c"], leg["time_h"])
        for leg in result["outputs"]["oxidation"]["legs"]
    ] == [("dry", 1100.0, 1.0)]


def test_invalid_sequence_blocks_compute_until_fixed(tk_root) -> None:
    window = _make_gui(tk_root)
    window.apply_recipe(
        Recipe(
            name="two_leg",
            oxidation_steps=(
                OxidationLeg("wet", 920.0, 1.0),
                OxidationLeg("dry", 1000.0, 1.0),
            ),
            predeposition=None,
            drivein=None,
            background_cm3=1.0e16,
        )
    )
    window.update_outputs()

    window.sequence_var.set("dry 1100")
    window.update_outputs()
    assert "sequence must list" in window.error_var.get()
    assert window.last_run_result is None
    assert len(window.oxidation_rows) == 2

    window.sequence_var.set("dry 1100 2")
    window.update_outputs()
    assert window.error_var.get() == ""
    assert window.get_oxidation_rows() == (StepRow("dry", 1100.0, 2.0),)
    assert window.last_run_result is not None


def test_clearing_sequence_returns_to_single_step_fields(tk_root) -> None:
    window = _make_gui(tk_root)
    window.sequence_var.set("wet 920 1; dry 1000 1")
    window.update_outputs()
    assert len(window.oxidation_rows) == 2
    assert window.last_run_result is not None

    window.sequence_var.set("")
    window.update_outputs()
    assert window.error_var.get() == ""
    assert window.sequence_var.get() == ""
    assert window.get_oxidation_rows() == (StepRow("dry", 1000.0, 1.0),)
    assert window.last_result is not None
    assert window.headline_var.get() == "49.1 nm"


def test_explicit_predeposition_and_drivein_rows(tk_root) -> None:
    window = _make_gui(tk_root)
    window.apply_preset(DECK05_NAME)
    window.update_outputs()
    assert window.error_var.get() == ""
    assert window.predep_enabled_var.get() is True
    assert window.drivein_enabled_var.get() is True
    assert len(window.oxidation_rows) == 2
    result = window.last_run_result
    assert result is not None
    assert result["outputs"]["predeposition"]["species"] == "B"
    assert result["outputs"]["drivein"]["junction_depth_nm"] == pytest.approx(
        1077.806, abs=0.01
    )
    assert "Drive-in" in window.section_texts["Junction depth"].get("1.0", "end")
    assert "Q =" in window.section_texts["Dopant profile"].get("1.0", "end")


def test_save_and_load_recipe_round_trip(tk_root, tmp_path: Path) -> None:
    window = _make_gui(tk_root)
    recipe = Recipe(
        name="saved_mixed",
        oxidation_steps=(
            OxidationLeg("wet", 920.0, 1.0),
            OxidationLeg("dry", 1000.0, 1.0),
        ),
        predeposition=Predeposition("B", 950.0, 900.0, 1.0e20),
        drivein=DriveIn(1150.0, 7200.0),
        background_cm3=5.0e15,
        orientation="111",
        rate_model="arrhenius",
    )
    window.apply_recipe(recipe)
    window.update_outputs()
    assert window.error_var.get() == ""
    path = window.save_recipe(tmp_path / "saved.json")
    assert path is not None and path.exists()
    loaded_file = Recipe.load(path)
    assert _max_numeric_diff(recipe.to_dict(), loaded_file.to_dict()) <= 1e-9

    window.reset_inputs()
    assert window.table_dirty is False
    restored = window.load_recipe(path)
    assert restored is not None
    assert len(window.oxidation_rows) == 2
    assert window.predep_enabled_var.get() is True
    assert window.drivein_enabled_var.get() is True
    assert window.orientation_var.get() == "111"
    assert window.rate_model_var.get() == "arrhenius"
    current = window.current_recipe()
    assert _max_numeric_diff(recipe.to_dict(), current.to_dict()) <= 1e-9
    assert window.last_run_result is not None


def test_sweep_dialog_runs_in_thread_and_exports_csv(
    tk_root, tmp_path: Path
) -> None:
    window = _make_gui(tk_root)
    recipe = replace(presets()["dry_100nm_1000c"], rate_model="arrhenius")
    dialog = window.open_sweep_dialog(recipe)
    tk_root.update_idletasks()
    assert dialog.window.winfo_exists()
    assert window.sweep_dialog is dialog
    dialog.target_var.set("oxidation_temperature_c")
    dialog.start_var.set("900")
    dialog.stop_var.set("1200")
    dialog.steps_var.set("5")
    dialog.run()
    assert isinstance(dialog._thread, threading.Thread)
    assert dialog._thread.daemon is True
    dialog.wait(5.0)
    assert dialog.error is None
    assert dialog.done is True
    assert dialog.rows is not None
    assert len(dialog.rows) == 5
    assert dialog.progress_var.get() == pytest.approx(100.0)
    assert "5 rows" in dialog.status_var.get()
    assert "Done" in dialog.result_text.get("1.0", "end") or "Rows: 5" in dialog.result_text.get("1.0", "end")

    out_dir = dialog.export_csv(tmp_path / "sweep_export")
    assert out_dir is not None
    csv_path = out_dir / "sweep.csv"
    manifest_path = out_dir / "manifest.json"
    assert csv_path.exists() and manifest_path.exists()
    assert len(csv_path.read_text(encoding="utf-8").splitlines()) == 6
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["row_count"] == 5
    assert manifest["inputs"]["sweep"]["target"] == "oxidation_temperature_c"
    assert manifest["inputs"]["sweep"]["steps"] == 5
    assert manifest["inputs"]["sweep"]["start"] == pytest.approx(900.0)
    assert manifest["inputs"]["sweep"]["stop"] == pytest.approx(1200.0)
    assert manifest["files"] == ["sweep.csv", "manifest.json"]


def test_compare_view_of_two_recipes(tk_root, tmp_path: Path) -> None:
    window = _make_gui(tk_root)
    base = presets()["wet_500nm_1100c"]
    changed = replace(
        base,
        oxidation_steps=(replace(base.oxidation_steps[0], time_h=0.8),),
    )
    a_path = base.save(tmp_path / "a.json")
    b_path = changed.save(tmp_path / "b.json")
    diff = window.compare_files(a_path, b_path)
    tk_root.update_idletasks()
    assert diff["identical"] is False
    assert "oxidation.final_thickness_nm" in diff["changed"]
    assert window.dialog is not None and window.dialog.winfo_exists()
    text = window.dialog_text_widget.cget("text")
    assert "Compare A vs B" in text
    assert "Identical: False" in text
    assert "oxidation.final_thickness_nm" in text
    assert "changed outputs" in window.status_var.get()

    same = window.compare_files(a_path, a_path)
    assert same["identical"] is True
    assert "No output differences" in window.dialog_text_widget.cget("text")


def test_export_json_copy_json_and_provenance(
    tk_root, tmp_path: Path
) -> None:
    window = _make_gui(tk_root)
    recipe = presets()["deck05_boron"]
    window.apply_recipe(recipe)
    window.update_outputs()
    out_path = window.export_json(tmp_path / "run.json")
    assert out_path is not None and out_path.exists()
    data = json.loads(out_path.read_text(encoding="utf-8"))
    assert data["version"] == fabsim.__version__
    assert data["timestamp_utc"].endswith("Z")
    assert _max_numeric_diff(data["inputs"], recipe.to_dict()) <= 1e-9
    assert data["outputs"]["drivein"]["junction_depth_nm"] == pytest.approx(
        1077.806, abs=0.01
    )

    window.copy_json()
    copied = json.loads(tk_root.clipboard_get())
    assert copied["inputs"]["name"] == "deck05_boron"
    assert "copied" in window.status_var.get()

    dialog = window.show_provenance()
    tk_root.update_idletasks()
    assert dialog.winfo_exists()
    text = window.dialog_text_widget.cget("text")
    assert fabsim.__version__ in text
    assert "Timestamp (UTC):" in text
    assert "Inputs:" in text
    assert "Model:" in text
    assert "Sources:" in text
    assert "D05" in text

    window.show_about()
    about = window.dialog_text_widget.cget("text")
    assert "Deal & Grove" in about
    assert "Current provenance:" in about


def test_export_plots_from_gui(tk_root, tmp_path: Path) -> None:
    window = _make_gui(tk_root)
    window.apply_recipe(presets()["dry_100nm_1000c"])
    png = window.export_plot("oxidation", tmp_path / "oxidation.png")
    assert png is not None and png.exists() and png.stat().st_size > 0
    window.apply_recipe(presets()["deck05_boron"])
    pdf = window.export_plot("profile", tmp_path / "profile.pdf")
    assert pdf is not None and pdf.exists() and pdf.stat().st_size > 0
    assert pdf.read_bytes().startswith(b"%PDF")


GUI_PARITY_CASES = [
    presets()["dry_100nm_1000c"],
    presets()["wet_500nm_1100c"],
    presets()["deck05_boron"],
    Recipe(
        name="dry_1000_1h",
        oxidation_steps=(OxidationLeg("dry", 1000.0, 1.0),),
        predeposition=None,
        drivein=None,
        background_cm3=1.0e16,
    ),
    Recipe(
        name="wet_1100_0p5h_111",
        oxidation_steps=(OxidationLeg("wet", 1100.0, 0.5),),
        predeposition=None,
        drivein=None,
        background_cm3=1.0e16,
        orientation="111",
    ),
    Recipe(
        name="untabulated_dry_1050",
        oxidation_steps=(OxidationLeg("dry", 1050.0, 1.0),),
        predeposition=None,
        drivein=None,
        background_cm3=1.0e16,
        rate_model="arrhenius",
    ),
    Recipe(
        name="untabulated_wet_1050_111",
        oxidation_steps=(OxidationLeg("wet", 1050.0, 1.0),),
        predeposition=None,
        drivein=None,
        background_cm3=1.0e16,
        orientation="111",
        rate_model="arrhenius",
    ),
    Recipe(
        name="multi_leg_table",
        oxidation_steps=(
            OxidationLeg("wet", 920.0, 1.0),
            OxidationLeg("dry", 1000.0, 1.0),
        ),
        predeposition=None,
        drivein=None,
        background_cm3=1.0e16,
    ),
    Recipe(
        name="multi_leg_arrhenius",
        oxidation_steps=(
            OxidationLeg("dry", 1050.0, 1.0),
            OxidationLeg("wet", 920.0, 1.0),
        ),
        predeposition=None,
        drivein=None,
        background_cm3=1.0e16,
        rate_model="arrhenius",
    ),
    Recipe(
        name="mixed_all_sections",
        oxidation_steps=(OxidationLeg("dry", 1000.0, 1.0),),
        predeposition=Predeposition("B", 950.0, 900.0, 1.0e20),
        drivein=DriveIn(1150.0, 7200.0),
        background_cm3=5.0e15,
        orientation="111",
        rate_model="table",
    ),
]


def test_gui_step_table_parity_with_study_over_ten_cases(tk_root) -> None:
    window = _make_gui(tk_root)
    assert len(GUI_PARITY_CASES) == 10
    for recipe in GUI_PARITY_CASES:
        window.apply_recipe(recipe)
        window.update_outputs()
        assert window.error_var.get() == "", recipe.name
        gui_result = window.last_run_result
        assert gui_result is not None
        expected = run_recipe(recipe)
        flat_gui = flatten_outputs(gui_result)
        flat_expected = flatten_outputs(expected)
        assert set(flat_gui) == set(flat_expected)
        for key in flat_expected:
            assert flat_gui[key] == pytest.approx(
                flat_expected[key], rel=1e-12, abs=1e-12
            ), (recipe.name, key)


def test_existing_legacy_compute_still_works(tk_root) -> None:
    window = _make_gui(tk_root)
    assert window.headline_var.get() == "49.1 nm"
    assert window.last_result is not None
    window.temperature_var.set("1100")
    window.duration_var.set("1")
    window.update_outputs()
    expected = compute(
        gui.GuiInputs(temperature_c=1100.0, duration_h=1.0)
    ).thickness_nm
    assert window.headline_var.get() == f"{expected:.1f} nm"
