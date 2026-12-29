"""Xvfb/Tk tests for the Phase 3 tabbed workspace, saved runs and bundle."""

from __future__ import annotations

import json
import zipfile
from dataclasses import replace
from pathlib import Path

import pytest

import fabsim
import fabsim.gui as gui
from fabsim.gui import FabricationGUI
from fabsim.recipe import (
    DriveIn,
    OxidationLeg,
    Predeposition,
    Recipe,
    presets,
)
from fabsim.study import list_runs, load_run, run_recipe


@pytest.fixture
def gui_window(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg-config"))
    tk = pytest.importorskip("tkinter")
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        pytest.skip(f"no display for Tk: {exc}")
    window = FabricationGUI(root)
    root.update_idletasks()
    root.update()
    try:
        yield root, window
    finally:
        try:
            root.destroy()
        except tk.TclError:
            pass


def _mixed_recipe() -> Recipe:
    return Recipe(
        name="mixed_study",
        oxidation_steps=(OxidationLeg("dry", 1000.0, 1.0),),
        predeposition=Predeposition("B", 950.0, 900.0, 1.0e20),
        drivein=DriveIn(1150.0, 7200.0),
        background_cm3=5.0e15,
        orientation="111",
        rate_model="table",
    )


def test_tabs_exist_and_switch_preserving_recipe_workflow(
    gui_window, tmp_path: Path
) -> None:
    root, window = gui_window
    assert tuple(
        window.notebook.tab(tab, "text") for tab in window.notebook.tabs()
    ) == ("Recipe", "Sweep", "Compare", "Report")
    assert window.current_tab_name() == "Recipe"
    assert window.headline_var.get() == "49.1 nm"
    assert "Valid:" in window.section_texts["Oxide thickness"].get("1.0", "end")
    assert len(window.rich_labels) == 3
    assert window.tooltips
    assert window.theme_toggle_button.winfo_exists()
    assert window.font_scale_label.winfo_exists()
    assert window.root.bind("<Return>")
    assert window.root.bind("<Control-Shift-T>")

    window.select_tab("Sweep")
    assert window.current_tab_name() == "Sweep"
    assert window.sweep_target_combo.winfo_exists()
    window.select_tab("Compare")
    assert window.current_tab_name() == "Compare"
    assert window.compare_text.winfo_exists()
    window.select_tab("Report")
    assert window.current_tab_name() == "Report"
    report = window.report_text.get("1.0", "end")
    assert "Oxide thickness" in report
    assert "49.1 nm" in report

    window.select_tab("Recipe")
    assert window.current_tab_name() == "Recipe"
    assert window.headline_var.get() == "49.1 nm"
    assert window.temperature_var.get() == "1000"
    assert window.error_var.get() == ""

    # Report tab Copy and Export JSON actions keep working.
    window.select_tab("Report")
    window.copy_report()
    copied = root.clipboard_get()
    assert "Oxide thickness" in copied
    out_path = window.export_json(tmp_path / "report-run.json")
    assert out_path is not None and out_path.exists()
    data = json.loads(out_path.read_text(encoding="utf-8"))
    assert data["inputs"]["name"] == "gui_recipe"

    # Themes and font scale still work after tab switching.
    base_size = int(window.ui_font.cget("size"))
    assert window.increase_font() == base_size + 1
    assert window.decrease_font() == base_size
    assert window.cycle_theme() in {"light", "dark", "system"}


def test_sweep_tab_runs_and_exports_csv_png_pdf(
    gui_window, tmp_path: Path
) -> None:
    root, window = gui_window
    recipe = replace(presets()["dry_100nm_1000c"], rate_model="arrhenius")
    window.apply_recipe(recipe)
    window.update_outputs()
    window.select_tab("Sweep")
    assert window.current_tab_name() == "Sweep"
    window.sweep_target_var.set("oxidation_temperature_c")
    window.sweep_start_var.set("900")
    window.sweep_stop_var.set("1200")
    window.sweep_steps_var.set("5")
    window.run_sweep_tab()
    window.wait_for_sweep(10.0)
    assert window.sweep_tab_error is None
    assert window.sweep_tab_done is True
    assert window.sweep_rows is not None and len(window.sweep_rows) == 5
    assert window.sweep_progress_var.get() == pytest.approx(100.0)
    assert "5 rows" in window.sweep_status_var.get()
    table = window.sweep_table_text.get("1.0", "end")
    assert "oxidation.final_thickness_nm" in table
    assert "1200.0" in table

    out_dir = window.export_sweep_csv(tmp_path / "sweep_out")
    assert out_dir is not None
    assert (out_dir / "sweep.csv").exists()
    manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["row_count"] == 5
    assert manifest["inputs"]["sweep"]["target"] == "oxidation_temperature_c"

    png = window.export_sweep_plot("png", tmp_path / "sweep.png")
    pdf = window.export_sweep_plot("pdf", tmp_path / "sweep.pdf")
    assert png is not None and png.exists() and png.stat().st_size > 0
    assert pdf is not None and pdf.exists() and pdf.read_bytes().startswith(b"%PDF")
    if png.suffix.lower() == ".png":
        assert png.read_bytes().startswith(b"\x89PNG")


def test_saved_runs_save_list_load_and_compare_in_tabs(
    gui_window, tmp_path: Path
) -> None:
    root, window = gui_window
    window.runs_store_dir = tmp_path / "runs"
    base = presets()["wet_500nm_1100c"]
    changed = replace(
        base,
        oxidation_steps=(replace(base.oxidation_steps[0], time_h=0.8),),
    )
    window.apply_recipe(base)
    window.update_outputs()
    window.select_tab("Report")
    first = window.save_current_run()
    assert first is not None and first.exists()

    window.apply_recipe(changed)
    window.update_outputs()
    second = window.save_current_run()
    assert second is not None and second.exists()

    entries = window.refresh_saved_runs()
    assert len(entries) == 2
    assert len(list_runs(window.runs_store_dir)) == 2
    assert len(window.recent_runs_combo.cget("values")) == 2
    document = load_run(second)
    assert document["recipe"]["name"] == "wet_500nm_1100c"
    assert document["provenance"]["sources"]

    window.select_tab("Compare")
    labels = [window._run_label(entry) for entry in window.saved_runs]
    assert len(labels) == 2
    assert set(window.compare_a_combo.cget("values")) == {
        "Current Recipe tab",
        *labels,
    }
    window.compare_a_var.set(labels[0])
    window.compare_b_var.set(labels[1])
    diff = window.compare_selected()
    assert diff is not None
    assert diff["identical"] is False
    assert "oxidation.final_thickness_nm" in diff["changed"]
    text = window.compare_text.get("1.0", "end")
    assert "relative_diff" in text
    assert "oxidation.final_thickness_nm" in text
    assert "changed outputs" in window.compare_summary_var.get()

    direct = window.compare_saved_runs(first, second)
    assert direct["identical"] is False
    assert "oxidation.final_thickness_nm" in direct["changed"]

    loaded = window.load_selected_run(second)
    assert loaded is not None
    assert loaded.name == "wet_500nm_1100c"
    assert window.last_run_result is not None
    assert window.last_run_result["outputs"]["oxidation"][
        "final_thickness_nm"
    ] == pytest.approx(
        run_recipe(changed)["outputs"]["oxidation"]["final_thickness_nm"],
        rel=1e-12,
    )


def test_bundle_export_and_reopen_round_trip_in_gui(
    gui_window, tmp_path: Path
) -> None:
    root, window = gui_window
    recipe = _mixed_recipe()
    window.apply_recipe(recipe)
    window.update_outputs()
    window.select_tab("Sweep")
    window.sweep_target_var.set("oxidation_time_h")
    window.sweep_start_var.set("0.5")
    window.sweep_stop_var.set("1.5")
    window.sweep_steps_var.set("3")
    window.run_sweep_tab()
    window.wait_for_sweep(10.0)
    assert window.sweep_tab_error is None

    bundle_path = window.export_study_bundle(tmp_path / "study.zip")
    assert bundle_path is not None and bundle_path.exists()
    with zipfile.ZipFile(bundle_path) as archive:
        names = set(archive.namelist())
        assert "recipe.json" in names
        assert "manifest.json" in names
        assert "sweep.csv" in names
        assert "report.txt" in names
        assert "figures/oxidation.png" in names
        assert "figures/oxidation.pdf" in names
        assert "figures/profile.png" in names
        assert "figures/profile.pdf" in names
        assert "figures/sweep.png" in names
        assert "figures/sweep.pdf" in names

    # Change the form, then reopen the bundle read-only for inspection.
    window.apply_recipe(presets()["dry_100nm_1000c"])
    window.update_outputs()
    opened = window.import_bundle(bundle_path)
    assert opened is not None
    assert opened["verified"] is True
    assert opened["read_only"] is True
    assert window.last_bundle is opened
    assert window.current_tab_name() == "Report"
    report = window.report_text.get("1.0", "end")
    assert "read-only, hashes verified" in report
    assert "mixed_study" in report
    assert "hashes verified" in window.status_var.get()
    assert window.temperature_var.get() == "1000"

    # A tampered member is rejected by GUI import as well.
    tampered = tmp_path / "tampered.zip"
    with zipfile.ZipFile(bundle_path) as reader:
        members = {name: reader.read(name) for name in reader.namelist()}
    members["recipe.json"] = b'{"tampered": true}\n'
    with zipfile.ZipFile(tampered, "w", compression=zipfile.ZIP_DEFLATED) as writer:
        for name in sorted(members):
            writer.writestr(name, members[name])
    assert window.import_bundle(tampered) is None
    assert "hash mismatch" in window.error_var.get()
