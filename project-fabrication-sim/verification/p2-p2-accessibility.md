# Phase 2C accessibility and theming (#260)

State on 2026-12-29, branch `work/p2-p2-accessibility` based on `main` at
`383e36c`, worktree `/home/oboda/.hermes/cache/scratch/w260`, with `uv 0.14.0`
and Python 3.14.9. No report, presentation, physics or packaging file changed.

## What changed

- `fabsim/palette.py`: light and dark palettes with named colour tokens, WCAG
  contrast helpers, platform config path, theme preference load and save with
  graceful fallback, and system theme detection.
- `fabsim/gui.py`: ttk.Style theme mapping for light, dark and system, a
  toolbar Theme button, View > Theme menu and Ctrl+Shift+T cycle, saved choice
  in the user config file, 100/125/150 percent font scale menu, scrollable
  input panel, scrollbars on the four output panels, Ctrl+A select all,
  Ctrl+O/S/E/R shortcuts, F1/F2 Help and About, focus return after dialogs,
  readable `accessible_name` attributes, focus rings on entry, combobox and
  button styles, `ttk.Label` for plain labels, and the three rich labels kept
  only where subscripts or superscripts are needed.
- `tests/test_accessibility.py`: 21 headless/Xvfb tests.
- `verification/p2-p2-accessibility-100.png`,
  `verification/p2-p2-accessibility-125.png`,
  `verification/p2-p2-accessibility-150.png`: 1280x800 screenshots.
- `docs/user-guide.md`: short theme, font scale, tab order and shortcut note.

## Tests

Command:

```bash
uv run pytest -q
```

Exact output:

```text
346 passed, 35 skipped in 11.11s
```

The 35 skipped tests are the Tk display tests. This change adds 12 headless
tests that pass and 9 Xvfb tests that skip without a display.

Command:

```bash
xvfb-run -a uv run pytest -q
```

Exact output:

```text
381 passed in 23.89s
```

Command:

```bash
xvfb-run -a uv run pytest tests/test_accessibility.py -v --no-header
```

Exact output:

```text
tests/test_accessibility.py::test_wcag_aa_text_contrast_for_both_palettes[light] PASSED
tests/test_accessibility.py::test_wcag_aa_text_contrast_for_both_palettes[dark] PASSED
tests/test_accessibility.py::test_wcag_non_text_contrast_for_both_palettes[light] PASSED
tests/test_accessibility.py::test_wcag_non_text_contrast_for_both_palettes[dark] PASSED
tests/test_accessibility.py::test_contrast_ratio_reference_values PASSED
tests/test_accessibility.py::test_theme_config_round_trip_preserves_unrelated_keys PASSED
tests/test_accessibility.py::test_theme_config_falls_back_on_invalid_or_malformed_file PASSED
tests/test_accessibility.py::test_theme_config_write_failure_is_graceful PASSED
tests/test_accessibility.py::test_config_path_uses_xdg_config_home PASSED
tests/test_accessibility.py::test_resolve_theme_uses_system_detector PASSED
tests/test_accessibility.py::test_detect_system_theme_falls_back_to_light PASSED
tests/test_accessibility.py::test_palette_module_imports_without_tkinter PASSED
tests/test_accessibility.py::test_theme_switch_applies_ttk_tokens_and_remembers_choice PASSED
tests/test_accessibility.py::test_theme_menu_toolbar_and_keyboard_cycle PASSED
tests/test_accessibility.py::test_corrupt_theme_config_falls_back_in_gui PASSED
tests/test_accessibility.py::test_font_scale_no_clipping_at_two_resolutions PASSED
tests/test_accessibility.py::test_ttk_labels_accessible_names_and_focus_ring PASSED
tests/test_accessibility.py::test_tab_order_matches_documented_order PASSED
tests/test_accessibility.py::test_keyboard_journey_quick_sanity_compute PASSED
tests/test_accessibility.py::test_keyboard_journey_load_recipe_and_compute PASSED
tests/test_accessibility.py::test_keyboard_journey_export_json_csv_help_about PASSED

21 passed in 5.09s
```

## Contrast numbers

Measured with `fabsim.palette.contrast_ratio`; WCAG 2.1 AA requires 4.5:1 for
normal text, 3:1 for large text, and 3:1 for focus and other non-text
indicators. Every pair passes in both palettes.

| Pair | Light | Dark | Requirement |
|---|---:|---:|---:|
| body on window | 16.10 | 17.06 | 4.5 |
| body on panel | 17.74 | 15.70 | 4.5 |
| body on text field | 17.74 | 15.70 | 4.5 |
| muted on window | 9.35 | 11.74 | 4.5 |
| muted on panel | 10.31 | 10.80 | 4.5 |
| error on window | 5.97 | 8.27 | 4.5 |
| error on panel | 6.57 | 7.62 | 4.5 |
| button label | 14.33 | 12.09 | 4.5 |
| button active label | 12.11 | 10.16 | 4.5 |
| accent text on panel | 8.40 | 8.04 | 4.5 |
| on accent | 8.40 | 8.84 | 4.5 |
| selection | 8.40 | 8.84 | 4.5 |
| menu label | 17.74 | 15.70 | 4.5 |
| menu active label | 8.40 | 8.84 | 4.5 |
| tooltip label | 14.68 | 17.06 | 4.5 |
| disabled label | 6.36 | 7.73 | 4.5 |
| headline on panel | 17.74 | 15.70 | 3.0 (large) |
| focus ring on window | 6.05 | 9.69 | 3.0 (non-text) |
| focus ring on panel | 6.67 | 8.92 | 3.0 (non-text) |
| border on window | 4.39 | 6.10 | 3.0 (non-text) |
| border on panel | 4.83 | 5.62 | 3.0 (non-text) |

## Font scale and no clipping

The test `test_font_scale_no_clipping_at_two_resolutions` checks 100, 125 and
150 percent at 1280x800 and 1920x1080. It asserts the scaled Tk font sizes,
that no mapped widget is allocated less than its requested width or height,
that the right result panel stays inside the window, and that the scrollable
input region covers its full content. The input panel scrolls vertically at
every tested size; the output panels have vertical scrollbars.

The uv Python 3.14.9 build bundles Tk 9.0.4, which lists only the core `fixed`
family under Xvfb and does not change glyph metrics with the point size. The
geometry was therefore also measured with `/usr/bin/python3` (Tk 8.6.16 with
Xft fonts and 708 families). Exact output at both resolutions:

```text
1280x800 100%: ui=11pt clipping=0 right_req_h=474<=right_h=745 inputs_scroll_h=1154>710
1280x800 125%: ui=14pt clipping=0 right_req_h=592<=right_h=740 inputs_scroll_h=1296>700
1280x800 150%: ui=17pt clipping=0 right_req_h=719<=right_h=736 inputs_scroll_h=1415>692
1920x1080 100%: ui=11pt clipping=0 right_req_h=436<=right_h=1025 inputs_scroll_h=1154>990
1920x1080 125%: ui=14pt clipping=0 right_req_h=544<=right_h=1020 inputs_scroll_h=1296>980
1920x1080 150%: ui=17pt clipping=0 right_req_h=635<=right_h=1016 inputs_scroll_h=1415>972
```

## Keyboard journeys

All three journeys are driven only with Tk key events in Xvfb; the file
dialogs are stubbed to return temporary paths.

- `test_keyboard_journey_quick_sanity_compute`: focus starts in Temperature,
  Ctrl+A types 1000, Tab to Rate model, Tab to Duration, Ctrl+A types 2.8539,
  Return computes. Result `100.0 nm`, no error.
- `test_keyboard_journey_load_recipe_and_compute`: Ctrl+O loads the wet 500 nm
  preset recipe, result `500.0 nm`; Return recomputes the same value.
- `test_keyboard_journey_export_json_csv_help_about`: Ctrl+O loads an
  Arrhenius dry recipe, Ctrl+Shift+R opens Sweep, Return runs 10 rows,
  Ctrl+Shift+E exports `sweep.csv` and `manifest.json`, Escape returns focus
  to Temperature, Ctrl+E exports run JSON, F1 opens Quick start, Escape
  closes it, F2 opens About with the version and sources, Escape closes it.

## Tab order

Documented in `docs/user-guide.md` and asserted by
`test_tab_order_matches_documented_order`:

Theme toggle, Temperature, Rate model, Duration, Sequence, step 1 ambient,
step 1 temperature, step 1 time, Remove oxidation step 1, Add oxidation step,
Include predeposition, predeposition species, temperature, time, surface
concentration, Include drive-in, drive-in temperature, drive-in time, Ambient,
Crystal orientation, Dopant species, Background C_B, Initial oxide x_i, Time
shift tau, Compute, Reset, Copy report, then back to Theme toggle. Frames,
labels, scrollbars and read-only output text are not tab stops.

## Screenshots

Generated with `/usr/bin/python3` under Xvfb at 1280x800, light theme, using
ImageMagick `import`:

```bash
for pct in 100 125 150; do
  xvfb-run -a -s "-screen 0 1280x800x24" /usr/bin/python3 /tmp/make_access_shot.py "$pct" "verification/p2-p2-accessibility-$pct.png"
done
```

The temporary script imported `fabsim.gui`, built `FabricationGUI`, set the
window to `1280x800+0+0`, selected light theme and the requested font scale,
called `root.update()`, then ran `import -window root` and destroyed the root.

The files are 1280x800 RGB PNG. The 100 percent image shows the result card,
four output panels, input scrollbar and visible blue focus ring on the
Temperature entry. The 125 and 150 percent images show larger type, the input
scrollbar and the output panel scrollbars without clipped widgets.
`figures/gui_screenshot.png` was not overwritten.

## Notes and limits

- This is an automated contrast, layout and keyboard test pass, not a human
  assistive-technology audit. No screen reader (Orca, NVDA or VoiceOver) was
  run. Tk's native AT-SPI bridge is not verified; `accessible_name` attributes
  and widget text are present for tests and future toolkit work, but a real
  audit remains human work.
- Focus ring visibility was verified through style lookup and the screenshot,
  not by measuring rendered pixels in every state. Hover, active and disabled
  states were not screenshot.
- The committed screenshots are light theme only. Dark theme was checked by
  style lookups, contrast tests and an inspected temporary screenshot, not by a
  committed dark image.
- Linux system theme detection reads `GTK_THEME` and `gsettings`; only the
  fallback and GTK_THEME paths were unit tested, not a live GNOME session.
  Windows registry and macOS `defaults` detection paths were not run.
- The Windows and macOS config paths were not run. The Windows path uses
  `APPDATA`; macOS uses `~/Library/Application Support/fabsim/config.json`.
- Interactive mouse scrolling, real desktop DPI scaling and non-Xvfb display
  servers were not tested.
