"""Headless/Xvfb tests for the Phase 0B GUI quick wins (#251)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

import fabsim
import fabsim.gui as gui
from fabsim.gui import (
    DECK05_NAME,
    DRY_100NM_NAME,
    WET_500NM_NAME,
    GuiInputs,
    compute,
    format_report,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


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


def _focus(root, widget, purpose: str):
    widget.focus_set()
    root.update()
    focused = root.focus_get()
    if focused is None:
        pytest.skip(
            "Tk focus_get() is None: hosted runner has no focusable desktop "
            f"for {purpose}"
        )
    assert focused is widget
    return focused


def test_gui_widgets_and_menus_exist(tk_root) -> None:
    window = _make_gui(tk_root)
    assert window.headline_label.winfo_exists()
    assert window.details_label.winfo_exists()
    assert window.rate_model_combo.winfo_exists()
    assert window.reset_button.winfo_exists()
    assert window.copy_button.winfo_exists()
    assert set(window.menus) == {
        "File",
        "Presets",
        "Load example",
        "View",
        "Help",
    }
    assert window.menus["File"].entrycget(0, "accelerator") == "Return"
    assert window.menus["File"].entrycget(1, "accelerator") == "Ctrl+Shift+C"
    assert window.menus["Presets"].index("end") + 1 == 3
    assert window.menus["Help"].entrycget(0, "label") == "Quick start"
    assert window.menus["Help"].entrycget(2, "label") == "About"
    assert len(window.tooltips) >= 10
    assert "Temperature" in window.temperature_entry.tooltip_text


def test_result_card_details_and_validity_lines(tk_root) -> None:
    window = _make_gui(tk_root)
    assert window.headline_var.get() == "49.1 nm"
    assert "oxide" in window.sentence_var.get()
    assert "1000" in window.sentence_var.get()
    assert "D04 s13" in window.details_var.get()
    assert "D05" in window.details_var.get()

    panels = {
        heading: text.get("1.0", "end")
        for heading, text in window.section_texts.items()
    }
    assert "Constants:" not in panels["Oxide thickness"]
    assert "49.1 nm" in panels["Oxide thickness"]
    for heading in panels:
        assert "Valid:" in panels[heading]
    assert "Deal & Grove" in panels["Oxide thickness"]
    assert "Plummer" in panels["Dopant profile"]
    assert "Plummer" in panels["Junction depth"]
    assert "Plummer" in panels["Thermal budget"]


def test_return_triggers_compute(tk_root) -> None:
    window = _make_gui(tk_root)
    assert window.headline_var.get() == "49.1 nm"
    window.temperature_var.set("1100")
    window.duration_var.set("1")
    _focus(tk_root, window.temperature_entry, "Return compute shortcut")
    tk_root.event_generate("<Return>")
    tk_root.update()
    expected = compute(
        GuiInputs(temperature_c=1100.0, duration_h=1.0)
    ).thickness_nm
    assert window.headline_var.get() == f"{expected:.1f} nm"
    assert window.headline_var.get() != "49.1 nm"


def test_failed_compute_clears_old_outputs(tk_root) -> None:
    window = _make_gui(tk_root)
    assert "49.1 nm" in window.section_texts["Oxide thickness"].get(
        "1.0", "end"
    )
    window.temperature_var.set("not-a-number")
    window.update_outputs()
    assert "Temperature T" in window.error_var.get()
    assert "must be a number" in window.error_var.get()
    assert "could not convert string to float" not in window.error_var.get()
    assert window.headline_var.get() == "—"
    assert "No current result" in window.sentence_var.get()
    assert window.details_var.get() == ""
    for text in window.section_texts.values():
        assert text.get("1.0", "end").strip() == ""
    assert window.last_result is None
    assert "cleared" in window.status_var.get()


def test_domain_error_also_clears_outputs(tk_root) -> None:
    window = _make_gui(tk_root)
    window.temperature_var.set("1050")
    window.rate_model_var.set("table")
    window.update_outputs()
    assert "1050" in window.error_var.get()
    assert "arrhenius" in window.error_var.get()
    assert window.headline_var.get() == "—"
    assert window.section_texts["Oxide thickness"].get("1.0", "end").strip() == ""


def test_rate_model_selector_matches_cli_behavior(tk_root) -> None:
    window = _make_gui(tk_root)
    window.temperature_var.set("1050")
    window.rate_model_var.set("arrhenius")
    window.update_outputs()
    assert window.error_var.get() == ""
    assert window.headline_var.get() != "—"
    assert "D04 s16 Table 6.2" in window.details_var.get()


def test_presets_load_worked_cases(tk_root) -> None:
    window = _make_gui(tk_root)
    window.apply_preset(DRY_100NM_NAME)
    assert window.headline_var.get() == "100.0 nm"
    assert window.temperature_var.get() == "1000"
    assert window.duration_var.get() == "2.8539"
    assert window.ambient_var.get() == "dry"
    assert window.orientation_var.get() == "100"

    window.apply_preset(WET_500NM_NAME)
    assert window.headline_var.get() == "500.0 nm"
    assert window.temperature_var.get() == "1100"
    assert window.ambient_var.get() == "wet"

    window.apply_preset(DECK05_NAME)
    assert window.sequence_var.get() == "dry 900 0.1666667; dry 1100 1"
    assert window.species_var.get() == "B"
    assert window.background_var.get() == "1e16"
    assert window.rate_model_var.get() == "arrhenius"
    assert window.error_var.get() == ""
    assert window.headline_var.get() != "—"


def test_reset_restores_defaults(tk_root) -> None:
    window = _make_gui(tk_root)
    window.temperature_var.set("1100")
    window.duration_var.set("2")
    window.ambient_var.set("wet")
    window.sequence_var.set("wet 920 1; dry 1000 1")
    window.reset_inputs()
    assert window.temperature_var.get() == "1000"
    assert window.duration_var.get() == "1"
    assert window.ambient_var.get() == "dry"
    assert window.sequence_var.get() == ""
    assert window.headline_var.get() == "49.1 nm"


def test_copy_report_copies_format_report_text(tk_root) -> None:
    window = _make_gui(tk_root)
    window.copy_report()
    copied = tk_root.clipboard_get()
    assert copied == format_report(window.last_result)
    assert "Oxide thickness" in copied
    assert "Dopant profile" in copied
    assert "copied" in window.status_var.get()


def test_about_shows_version_and_sources(tk_root) -> None:
    window = _make_gui(tk_root)
    dialog = window.show_about()
    tk_root.update_idletasks()
    assert dialog.winfo_exists()
    text = window.dialog_text_widget.cget("text")
    assert fabsim.__version__ in text
    assert "Deal & Grove" in text
    assert "Plummer" in text
    assert "D05" in text
    assert fabsim.__version__ in tk_root.title()


def test_help_dialogs_have_content(tk_root) -> None:
    window = _make_gui(tk_root)
    window.show_quick_start()
    assert "Presets" in window.dialog_text_widget.cget("text")
    window.show_shortcuts()
    shortcuts = window.dialog_text_widget.cget("text")
    assert "Return" in shortcuts
    assert "Ctrl+Shift+C" in shortcuts
    assert "Ctrl++" in shortcuts


def test_font_scale_changes_font(tk_root) -> None:
    window = _make_gui(tk_root)
    base = int(window.ui_font.cget("size"))
    mono_base = int(window.mono_font.cget("size"))
    assert base >= 10
    assert window.increase_font() == base + 1
    assert int(window.ui_font.cget("size")) == base + 1
    assert int(window.mono_font.cget("size")) == mono_base + 1
    assert window.decrease_font() == base
    assert int(window.ui_font.cget("size")) == base
    assert tk_root.bind("<Control-plus>")
    assert tk_root.bind("<Control-minus>")


def test_launch_gui_without_display_is_one_clean_line() -> None:
    if sys.platform != "linux":
        pytest.skip(
            f"no-display startup is Linux/X11-specific; {sys.platform} "
            "runners provide a window server so unsetting DISPLAY cannot "
            "simulate a missing display"
        )
    env = dict(os.environ)
    env.pop("DISPLAY", None)
    result = subprocess.run(
        [sys.executable, "-m", "fabsim", "--gui"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )
    assert result.returncode != 0
    assert "Traceback" not in result.stderr
    lines = [line for line in result.stderr.splitlines() if line.strip()]
    assert len(lines) == 1
    assert lines[0].startswith("error: cannot open GUI display")
