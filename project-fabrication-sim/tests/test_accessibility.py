"""Accessibility, contrast, theme and keyboard journey tests for fabsim.

Headless tests cover the palette module, WCAG contrast and config storage.
Tests that need Tk skip when no display is available; run them with
`xvfb-run -a uv run pytest -q`.
"""

from __future__ import annotations

from dataclasses import replace
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

import fabsim
import fabsim.gui as gui
from fabsim import palette
from fabsim.gui import FabricationGUI
from fabsim.palette import (
    DARK,
    LIGHT,
    NON_TEXT_CONTRAST_PAIRS,
    PALETTES,
    TEXT_CONTRAST_PAIRS,
    THEME_CHOICES,
    config_path,
    contrast_ratio,
    detect_system_theme,
    load_config,
    load_theme_preference,
    meets_wcag_aa,
    resolve_theme,
    save_theme_preference,
)
from fabsim.recipe import presets

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Documented tab order from Temperature through the toolbar theme toggle.
# The toolbar button is created before the inputs, so Tab wraps from Copy
# report to the theme toggle and then back to Temperature.
DOCUMENTED_TAB_ORDER = (
    "Rate model",
    "Duration t in hours",
    "Oxidation sequence",
    "Step 1 ambient",
    "Step 1 temperature in degrees Celsius",
    "Step 1 time in hours",
    "Remove oxidation step 1",
    "Add oxidation step",
    "Include predeposition",
    "Predeposition species",
    "Predeposition temperature in degrees Celsius",
    "Predeposition time in seconds",
    "Predeposition surface concentration in cm^-3",
    "Include drive-in",
    "Drive-in temperature in degrees Celsius",
    "Drive-in time in seconds",
    "Ambient",
    "Crystal orientation",
    "Dopant species",
    "Background concentration C_B in cm^-3",
    "Initial oxide x_i in nm",
    "Time shift tau in hours",
    "Compute",
    "Reset inputs",
    "Copy report",
    "Toggle theme",
)


@pytest.fixture
def tk_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Tk module with an isolated config home and deterministic system theme."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg-config"))
    tk = pytest.importorskip("tkinter")
    monkeypatch.setattr(palette, "detect_system_theme", lambda: "light")
    return tk


def _new_window(
    tk,
    *,
    geometry: str | None = None,
    scale: int | None = None,
):
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        pytest.skip(f"no display for Tk: {exc}")
    window = FabricationGUI(root)
    if geometry is not None:
        root.geometry(f"{geometry}+0+0")
    if scale is not None:
        window.set_font_scale(scale)
    root.update_idletasks()
    root.update()
    return root, window


def _press(widget, sequence: str) -> None:
    widget.event_generate(sequence)
    widget.update()


def _type_text(widget, text: str) -> None:
    names = {".": "period", "-": "minus", "_": "underscore"}
    for char in text:
        _press(widget, f"<KeyPress-{names.get(char, char)}>")


def _focus(root, widget, purpose: str):
    """Set focus and return it, skipping when the runner has no focusable desktop."""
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


def _select_all(widget) -> None:
    """Select an entry's contents without relying on a platform key binding."""
    widget.selection_range(0, "end")
    widget.icursor("end")


def _assert_no_clipping(root) -> None:
    clipped: list[tuple[str, str, int, int, int, int]] = []

    def walk(widget) -> None:
        for child in widget.winfo_children():
            if child.winfo_class() in ("Menu", "Toplevel"):
                continue
            if child.winfo_ismapped():
                width, height = child.winfo_width(), child.winfo_height()
                req_width, req_height = (
                    child.winfo_reqwidth(),
                    child.winfo_reqheight(),
                )
                if width + 1 < req_width or height + 1 < req_height:
                    clipped.append(
                        (
                            str(child),
                            child.winfo_class(),
                            width,
                            req_width,
                            height,
                            req_height,
                        )
                    )
            walk(child)

    walk(root)
    assert clipped == []


# ---------------------------------------------------------------------------
# Headless palette, contrast and config tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("palette_name", ["light", "dark"])
def test_wcag_aa_text_contrast_for_both_palettes(palette_name: str) -> None:
    active = PALETTES[palette_name]
    failures = []
    for label, foreground, background, large in TEXT_CONTRAST_PAIRS:
        ratio = contrast_ratio(
            getattr(active, foreground), getattr(active, background)
        )
        minimum = 3.0 if large else 4.5
        if ratio < minimum:
            failures.append(f"{label}: {ratio:.2f} < {minimum:.1f}")
    assert failures == []


@pytest.mark.parametrize("palette_name", ["light", "dark"])
def test_wcag_non_text_contrast_for_both_palettes(palette_name: str) -> None:
    active = PALETTES[palette_name]
    failures = []
    for label, foreground, background in NON_TEXT_CONTRAST_PAIRS:
        ratio = contrast_ratio(
            getattr(active, foreground), getattr(active, background)
        )
        if ratio < 3.0:
            failures.append(f"{label}: {ratio:.2f} < 3.0")
    assert failures == []


def test_contrast_ratio_reference_values() -> None:
    assert contrast_ratio("#000000", "#ffffff") == pytest.approx(21.0, abs=0.01)
    assert contrast_ratio("#ffffff", "#ffffff") == pytest.approx(1.0)
    assert meets_wcag_aa("#000000", "#ffffff") is True
    assert meets_wcag_aa("#777777", "#ffffff") is False
    assert meets_wcag_aa("#999999", "#ffffff", large=True) is False
    assert meets_wcag_aa("#8a8a8a", "#ffffff", large=True) is True
    assert set(PALETTES) == {"light", "dark"}
    assert LIGHT.name == "light" and DARK.name == "dark"


def test_theme_config_round_trip_preserves_unrelated_keys(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    assert save_theme_preference("dark", path) is True
    assert load_theme_preference(path) == "dark"
    path.write_text(
        json.dumps({"theme": "light", "window": "1280x800"}), encoding="utf-8"
    )
    assert save_theme_preference("system", path) is True
    saved = load_config(path)
    assert saved["theme"] == "system"
    assert saved["window"] == "1280x800"


def test_theme_config_falls_back_on_invalid_or_malformed_file(
    tmp_path: Path,
) -> None:
    missing = tmp_path / "missing.json"
    assert load_config(missing) == {}
    assert load_theme_preference(missing) == "system"
    malformed = tmp_path / "bad.json"
    malformed.write_text("{not json", encoding="utf-8")
    assert load_config(malformed) == {}
    assert load_theme_preference(malformed) == "system"
    wrong_type = tmp_path / "list.json"
    wrong_type.write_text("[]", encoding="utf-8")
    assert load_config(wrong_type) == {}
    invalid = tmp_path / "invalid.json"
    invalid.write_text(json.dumps({"theme": "neon"}), encoding="utf-8")
    assert load_theme_preference(invalid) == "system"
    assert save_theme_preference("neon", invalid) is False
    assert load_theme_preference(invalid) == "system"


def test_theme_config_write_failure_is_graceful(tmp_path: Path) -> None:
    blocker = tmp_path / "not-a-directory"
    blocker.write_text("x", encoding="utf-8")
    path = blocker / "config.json"
    assert save_theme_preference("dark", path) is False
    assert load_theme_preference(path) == "system"


def test_config_path_uses_xdg_config_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "custom"))
    if sys.platform.startswith("linux"):
        assert config_path() == tmp_path / "custom" / "fabsim" / "config.json"
    else:  # pragma: no cover - platform-specific path
        assert config_path().name == "config.json"


def test_resolve_theme_uses_system_detector(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert resolve_theme("light") == "light"
    assert resolve_theme("dark") == "dark"
    monkeypatch.setattr(palette, "detect_system_theme", lambda: "dark")
    assert resolve_theme("system") == "dark"
    monkeypatch.setattr(palette, "detect_system_theme", lambda: "light")
    assert resolve_theme("system") == "light"
    assert resolve_theme("unknown") == "light"
    assert set(THEME_CHOICES) == {"light", "dark", "system"}


def test_detect_system_theme_falls_back_to_light(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    if sys.platform == "win32":
        pytest.skip(
            "detect_system_theme reads AppsUseLightTheme from the Windows "
            "registry; a hosted Windows runner has no controllable desktop theme"
        )

    def fail(*_args, **_kwargs):
        raise OSError("no desktop session")

    monkeypatch.setattr(palette.subprocess, "run", fail)
    monkeypatch.delenv("GTK_THEME", raising=False)
    assert detect_system_theme() == "light"
    monkeypatch.setenv("GTK_THEME", "Adwaita:dark")
    if sys.platform == "darwin":
        assert detect_system_theme() == "light"
    else:
        assert detect_system_theme() == "dark"


def test_palette_module_imports_without_tkinter() -> None:
    code = (
        "import importlib.abc, sys\n"
        "class Block(importlib.abc.MetaPathFinder):\n"
        "    def find_spec(self, fullname, path, target=None):\n"
        "        if fullname == 'tkinter' or fullname.startswith('tkinter.'):\n"
        "            raise ImportError('blocked tkinter')\n"
        "        return None\n"
        "sys.meta_path.insert(0, Block())\n"
        "from fabsim.palette import PALETTES, contrast_ratio\n"
        "print(f\"{contrast_ratio(PALETTES['light'].text_fg, PALETTES['light'].window_bg):.2f}\")\n"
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
    assert result.stdout.strip() == "16.10"


# ---------------------------------------------------------------------------
# Xvfb theme, layout, label and keyboard tests
# ---------------------------------------------------------------------------


def test_theme_switch_applies_ttk_tokens_and_remembers_choice(tk_env) -> None:
    root, window = _new_window(tk_env)
    try:
        assert window.theme_preference == "system"
        assert window.theme_name == "light"
        assert window.palette == LIGHT
        assert window.style.lookup("TFrame", "background") == LIGHT.window_bg
        assert window.style.lookup("TEntry", "fieldbackground") == LIGHT.text_bg
        assert window.style.lookup("TEntry", "bordercolor", ("focus",)) == LIGHT.focus_ring
        assert window.style.lookup("TButton", "focuscolor", ("focus",)) == LIGHT.focus_ring
        assert root.cget("background") == LIGHT.window_bg
        assert str(window.menus["File"].cget("background")) == LIGHT.menu_bg
        assert str(window.section_texts["Oxide thickness"].cget("background")) == LIGHT.text_bg

        window.set_theme("dark")
        root.update_idletasks()
        assert window.theme_preference == "dark"
        assert window.theme_name == "dark"
        assert window.palette == DARK
        assert window.style.lookup("TFrame", "background") == DARK.window_bg
        assert window.style.lookup("TEntry", "fieldbackground") == DARK.text_bg
        assert window.style.lookup("TEntry", "bordercolor", ("focus",)) == DARK.focus_ring
        assert root.cget("background") == DARK.window_bg
        assert str(window.menus["File"].cget("background")) == DARK.menu_bg
        assert str(window.section_texts["Oxide thickness"].cget("background")) == DARK.text_bg
        assert window.theme_toggle_button.cget("text") == "Theme: Dark"
        assert load_theme_preference() == "dark"

        root.destroy()
        root, window = _new_window(tk_env)
        assert window.theme_preference == "dark"
        assert window.theme_name == "dark"
        assert window.palette == DARK
    finally:
        try:
            root.destroy()
        except tk_env.TclError:
            pass


def test_theme_menu_toolbar_and_keyboard_cycle(
    tk_env, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, window = _new_window(tk_env)
    try:
        window.set_theme("light")
        assert window.cycle_theme() == "dark"
        assert window.theme_preference == "dark"
        assert window.theme_toggle_button.cget("text") == "Theme: Dark"
        assert window.cycle_theme() == "light"
        assert window.theme_preference == "system"

        monkeypatch.setattr(palette, "detect_system_theme", lambda: "dark")
        window.set_theme("system")
        assert window.theme_preference == "system"
        assert window.theme_name == "dark"
        assert window.palette == DARK
        assert window.theme_var.get() == "system"

        monkeypatch.setattr(palette, "detect_system_theme", lambda: "light")
        window.set_theme("system")
        assert window.theme_name == "light"
        assert window.palette == LIGHT

        window.set_theme("light")
        focused = _focus(
            root, window.temperature_entry, "theme keyboard shortcut"
        )
        _press(focused, "<Control-Shift-T>")
        assert window.theme_preference == "dark"
        assert window.palette == DARK
    finally:
        try:
            root.destroy()
        except tk_env.TclError:
            pass


def test_corrupt_theme_config_falls_back_in_gui(tk_env) -> None:
    config = config_path()
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text("{broken", encoding="utf-8")
    root, window = _new_window(tk_env)
    try:
        assert window.theme_preference == "system"
        assert window.theme_name == "light"
        assert window.palette == LIGHT
        window.set_theme("dark")
        assert load_theme_preference() == "dark"
    finally:
        try:
            root.destroy()
        except tk_env.TclError:
            pass


def test_font_scale_no_clipping_at_two_resolutions(tk_env) -> None:
    for geometry in ("1280x800", "1920x1080"):
        width, height = (int(part) for part in geometry.split("x"))
        for scale in (100, 125, 150):
            root, window = _new_window(tk_env, geometry=geometry, scale=scale)
            try:
                root.update_idletasks()
                root.update()
                actual_width = root.winfo_width()
                actual_height = root.winfo_height()
                if (actual_width, actual_height) != (width, height):
                    # Hosted macOS and Windows runners have small virtual
                    # desktops; their window manager clamps the requested size.
                    pytest.skip(
                        f"window manager clamped requested {geometry} to "
                        f"{actual_width}x{actual_height} on screen "
                        f"{root.winfo_screenwidth()}x"
                        f"{root.winfo_screenheight()}; hosted runner cannot "
                        "show the requested resolution"
                    )
                assert window.font_scale_percent == scale
                expected_ui = max(6, int(gui.BASE_FONT_SIZES["ui"] * scale / 100.0 + 0.5))
                expected_mono = max(
                    6, int(gui.BASE_FONT_SIZES["mono"] * scale / 100.0 + 0.5)
                )
                assert int(window.ui_font.cget("size")) == expected_ui
                assert int(window.mono_font.cget("size")) == expected_mono
                _assert_no_clipping(root)
                right_bottom = (
                    window.right_frame.winfo_rooty()
                    - root.winfo_rooty()
                    + window.right_frame.winfo_height()
                )
                assert right_bottom <= actual_height + 1
                toolbar_bottom = (
                    window.theme_toggle_button.master.winfo_rooty()
                    - root.winfo_rooty()
                    + window.theme_toggle_button.master.winfo_height()
                )
                assert toolbar_bottom <= actual_height + 1
                bbox = window.inputs_canvas.bbox("all")
                assert bbox is not None
                assert bbox[2] >= window.inputs_inner.winfo_reqwidth()
                assert bbox[3] >= window.inputs_inner.winfo_reqheight()
                assert (
                    window.inputs_inner.winfo_width()
                    >= window.inputs_inner.winfo_reqwidth()
                )
                assert (
                    window.right_frame.winfo_width()
                    >= window.right_frame.winfo_reqwidth()
                )
                assert (
                    window.right_frame.winfo_height()
                    >= window.right_frame.winfo_reqheight()
                )
            finally:
                root.destroy()


def test_ttk_labels_accessible_names_and_focus_ring(tk_env) -> None:
    root, window = _new_window(tk_env)
    try:
        assert len(window.rich_labels) == 3
        assert all(widget.winfo_class() == "Text" for widget in window.rich_labels)
        assert window.temperature_entry.accessible_name.startswith("Temperature")
        interactive = [
            window.theme_toggle_button,
            window.temperature_entry,
            window.rate_model_combo,
            window.duration_entry,
            window.sequence_entry,
            window.add_step_button,
            window.predep_enabled_check,
            window.predep_species_combo,
            window.predep_temp_entry,
            window.predep_time_entry,
            window.predep_surface_entry,
            window.drivein_enabled_check,
            window.drivein_temp_entry,
            window.drivein_time_entry,
            window.ambient_combo,
            window.orientation_combo,
            window.species_combo,
            window.background_entry,
            window.initial_oxide_entry,
            window.tau_entry,
            window.compute_button,
            window.reset_button,
            window.copy_button,
        ]
        for widget in interactive:
            assert getattr(widget, "accessible_name", "").strip()
            assert str(widget.cget("takefocus")) in ("1", "true", "True")
        for label in (
            window.error_label,
            window.status_label,
            window.headline_label,
            window.sentence_label,
            window.details_label,
        ):
            assert label.winfo_class() == "TLabel"
            assert str(label.cget("takefocus")) in ("0", "false", "False")

        for palette_name in ("light", "dark"):
            window.set_theme(palette_name)
            active = window.palette
            assert window.style.lookup("TEntry", "bordercolor", ("focus",)) == active.focus_ring
            assert window.style.lookup("TButton", "bordercolor", ("focus",)) == active.focus_ring
            assert window.style.lookup("TCombobox", "bordercolor", ("focus",)) == active.focus_ring
            assert contrast_ratio(active.focus_ring, active.window_bg) >= 3.0
            assert contrast_ratio(active.focus_ring, active.panel_bg) >= 3.0
            assert str(window.error_label.cget("foreground")) == active.error_fg

        _focus(root, window.temperature_entry, "ttk focus ring")
    finally:
        try:
            root.destroy()
        except tk_env.TclError:
            pass


def test_tab_order_matches_documented_order(tk_env) -> None:
    root, window = _new_window(tk_env)
    try:
        window.temperature_entry.focus_set()
        root.update()
        seen: list[str] = []
        current = window.temperature_entry
        for _ in range(60):
            nxt = str(root.tk.call("tk_focusNext", current._w))
            if not nxt:
                break
            current = root.nametowidget(nxt)
            if current is window.temperature_entry:
                break
            seen.append(getattr(current, "accessible_name", ""))
        assert tuple(seen) == DOCUMENTED_TAB_ORDER
    finally:
        try:
            root.destroy()
        except tk_env.TclError:
            pass


def test_keyboard_journey_quick_sanity_compute(tk_env) -> None:
    root, window = _new_window(tk_env)
    try:
        focused = _focus(
            root, window.temperature_entry, "quick sanity keyboard journey"
        )
        _select_all(focused)
        _type_text(focused, "1000")
        _press(focused, "<Tab>")
        assert root.focus_get() is window.rate_model_combo
        _press(root.focus_get(), "<Tab>")
        assert root.focus_get() is window.duration_entry
        duration = root.focus_get()
        _select_all(duration)
        _type_text(duration, "2.8539")
        assert window.duration_var.get() == "2.8539"
        _press(duration, "<Return>")
        assert window.error_var.get() == ""
        assert window.headline_var.get() == "100.0 nm"
        assert "oxide" in window.sentence_var.get()
    finally:
        try:
            root.destroy()
        except tk_env.TclError:
            pass


def test_keyboard_journey_load_recipe_and_compute(
    tk_env, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    recipe_path = tmp_path / "wet500.json"
    presets()["wet_500nm_1100c"].save(recipe_path)
    monkeypatch.setattr(
        gui.filedialog, "askopenfilename", lambda **_kwargs: str(recipe_path)
    )
    root, window = _new_window(tk_env)
    try:
        focused = _focus(
            root, window.temperature_entry, "load recipe keyboard journey"
        )
        _press(focused, "<Control-o>")
        assert window.headline_var.get() == "500.0 nm"
        assert window.temperature_var.get() == "1100"
        assert window.ambient_var.get() == "wet"
        assert "Loaded recipe" in window.status_var.get()
        _press(root.focus_get(), "<Return>")
        assert window.headline_var.get() == "500.0 nm"
        assert window.error_var.get() == ""
    finally:
        try:
            root.destroy()
        except tk_env.TclError:
            pass


def test_keyboard_journey_export_json_csv_help_about(
    tk_env, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    recipe = replace(presets()["dry_100nm_1000c"], rate_model="arrhenius")
    recipe_path = tmp_path / "arrhenius.json"
    recipe.save(recipe_path)
    json_path = tmp_path / "run.json"
    sweep_dir = tmp_path / "sweep-export"
    monkeypatch.setattr(
        gui.filedialog, "askopenfilename", lambda **_kwargs: str(recipe_path)
    )
    monkeypatch.setattr(
        gui.filedialog, "asksaveasfilename", lambda **_kwargs: str(json_path)
    )
    monkeypatch.setattr(
        gui.filedialog, "askdirectory", lambda **_kwargs: str(sweep_dir)
    )
    root, window = _new_window(tk_env)
    try:
        focused = _focus(
            root,
            window.temperature_entry,
            "export and help keyboard journey",
        )
        _press(focused, "<Control-o>")
        assert window.rate_model_var.get() == "arrhenius"

        _press(root.focus_get(), "<Control-Shift-R>")
        root.update()
        dialog = window.sweep_dialog
        assert dialog is not None
        assert root.focus_get() is dialog.target_combo
        _press(root.focus_get(), "<Return>")
        dialog.wait(10.0)
        assert dialog.error is None
        assert dialog.done is True
        assert len(dialog.rows or []) == 10
        _press(root.focus_get(), "<Control-e>")
        assert (sweep_dir / "sweep.csv").exists()
        assert (sweep_dir / "manifest.json").exists()
        manifest = json.loads(
            (sweep_dir / "manifest.json").read_text(encoding="utf-8")
        )
        assert manifest["row_count"] == 10
        assert manifest["inputs"]["sweep"]["target"] == "oxidation_temperature_c"
        _press(root.focus_get(), "<Escape>")
        root.update()
        assert root.focus_get() is window.temperature_entry

        _press(root.focus_get(), "<Control-e>")
        assert json_path.exists()
        exported = json.loads(json_path.read_text(encoding="utf-8"))
        assert exported["version"] == fabsim.__version__
        assert exported["inputs"]["name"] == "dry_100nm_1000c"

        _press(root.focus_get(), "<F1>")
        root.update()
        assert window.dialog is not None
        assert window.dialog.title() == "Quick start"
        assert "Presets" in window.dialog_text_widget.cget("text")
        _press(window.dialog, "<Escape>")
        root.update()
        assert root.focus_get() is window.temperature_entry

        _press(root.focus_get(), "<F2>")
        root.update()
        assert window.dialog is not None
        assert window.dialog.title() == "About fabsim"
        about = window.dialog_text_widget.cget("text")
        assert fabsim.__version__ in about
        assert "Deal & Grove" in about
        assert "Plummer" in about
        _press(window.dialog, "<Escape>")
        root.update()
        assert root.focus_get() is window.temperature_entry
    finally:
        try:
            root.destroy()
        except tk_env.TclError:
            pass
