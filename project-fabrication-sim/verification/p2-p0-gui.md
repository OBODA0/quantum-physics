# Phase 0B GUI quick wins (#251)

State on 2026-12-29, branch `work/p2-p0-gui` in a scratch worktree at
`/home/oboda/.hermes/cache/scratch/w251`, with `uv 0.14.0` and Python 3.14.9.
No physics constant or equation changed. `report/report-submitted.docx`,
`report/` and `presentation/` were not touched.

## What changed

- `fabsim/gui.py`: result card with the headline thickness and one sentence,
  folded Details row for sources and constants, validity and citation line in
  all four panels, failed compute clears old outputs, per-field conversion
  errors, clean `TclError` exit, version in the title, Return to Compute,
  focused first input, Presets and Load example menus, Reset, Copy report
  wired to `format_report`, Help menu with Quick start, Shortcuts and About,
  input tooltips, Ctrl+plus and Ctrl+minus font scale with raised base fonts,
  menubar accelerators, `ttk.Label` for plain labels, and the rate-model
  selector.
- `tests/test_gui_quickwins.py`: 13 headless/Xvfb tests.
- `verification/p2-p0-gui.png`: Xvfb screenshot of the default run.

## Tests

Command:

```bash
uv run pytest -q
```

Exact output:

```text
246 passed, 12 skipped in 1.69s
```

The 12 skipped tests are the Tk widget tests, which skip cleanly when no
display is available. The existing 245 tests still pass.

Command:

```bash
xvfb-run -a uv run pytest -q
```

Exact output:

```text
258 passed in 3.30s
```

Command:

```bash
xvfb-run -a uv run pytest -q tests/test_gui_quickwins.py
```

Exact output:

```text
13 passed in 1.98s
```

The Xvfb tests cover widget and menu presence, the result card, Details row
and validity lines, Return triggering Compute, failed compute clearing old
outputs, per-field number errors, the rate-model selector matching CLI
behavior, all three presets, Reset, Copy report text matching `format_report`,
About showing the version and sources, Quick start and Shortcuts text, font
scale changes, and the clean one-line launch error without a display.

Command without a display:

```bash
env -u DISPLAY uv run python -m fabsim --gui
```

Exact output, exit status 1:

```text
error: cannot open GUI display: no display name and no $DISPLAY environment variable
```

## Screenshot

Command:

```bash
xvfb-run -a -s "-screen 0 1360x940x24" bash -c '
.venv/bin/python -c "from fabsim.gui import launch_gui; raise SystemExit(launch_gui())" &
PID=$!
sleep 3
import -window root verification/p2-p0-gui.png
kill $PID 2>/dev/null
wait $PID 2>/dev/null
'
```

`file verification/p2-p0-gui.png` reports PNG image data, 1360 x 940, 4-bit
colormap. The image shows the result card, Details row, four panels with
validity lines, input groups and menus. The screenshot is under
`verification/` because `figures/gui_screenshot.png` is referenced by
`README.md`.

## Notes and limits

- The dry 100 nm preset uses 2.8539 h and the wet 500 nm preset uses 0.6714 h,
  the unrounded times behind `constants.md` sections 4.1 and 4.2. They compute
  100.0 nm and 500.0 nm.
- The Deck 05 preset maps the two thermal legs to the sequence field as
  `dry 900 0.1666667; dry 1100 1` with species B, C_B = 1e16 cm^-3 and the
  Arrhenius rate model, because 900 C is not a tabulated D04 s13 row. The GUI
  has no separate predeposition and drive-in temperature fields, so this preset
  loads the thermal legs and the GUI's existing predeposition path; it does not
  display the Gaussian drive-in junction from Deck 05.
- Copy report uses the existing `format_report` output unchanged. The validity
  lines are added in the four GUI panels and are not part of `format_report`.
- Interactive mouse editing, tooltip hover rendering, Windows and macOS
  fonts, and themes other than the Xvfb default were not run. The Xvfb Tk
  font fallback may differ from the DejaVu fonts on the desktop.
