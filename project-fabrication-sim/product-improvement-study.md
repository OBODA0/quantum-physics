# fabsim product-improvement study

Issue #246. Research on `origin/main` at `9c39e90`, 2026-12-29, in worktree `/home/oboda/.hermes/cache/scratch/w246`. This study covers looks, workflow, expected functions, speed, trust, architecture, onboarding, distribution and accessibility. It builds on the readiness assessment (#244, `readiness-assessment.md` on `research/p2-readiness`) and does not repeat its physics, calibration or model-coverage gap list. No production code changed.

## Evidence base and scope

Evidence comes from `fabsim/gui.py`, `fabsim/cli.py`, the kernels, `tests/`, `pyproject.toml`, `README.md`, `plan.md`, `VERIFICATION.md`, `verification/*.md`, `figures/gui_screenshot.png`, `report/manuscript.md` and `presentation/deck.pptx`. The screenshot was inspected at full size; the deck text was read with `python-pptx`.

Live checks on this host, Linux, Python 3.14.9, Tk 9.0:

- `uv run pytest -q`: `220 passed in 0.95s`.
- `uv run python -m fabsim --help`: median wall time 0.122 s over five runs.
- `.venv/bin/python -m fabsim` dry oxidation: median 0.110 s over five runs, `Time: 2.85 h`.
- 10,000 default `compute()` calls: 1.20 s median over five runs, about 0.12 ms per call.
- `.venv` is 170 MB; `uv.lock` names 25 packages.
- `python -m fabsim --gui` with `DISPLAY` unset raises a Python traceback and exits 1.

The GUI window was not opened. Interactive mouse editing, Windows or macOS font rendering, and first-time-user sessions were not run. Effort scale: S under one day, M one to five days, L one to four weeks, XL over one month. Impact and risk are High, Medium or Low. Risk is delivery risk from regressions, maintenance burden or adoption friction.

## 1. Look and feel

Current state. The window is a fixed 1280x820 Tk frame (`fabsim/gui.py:495`) with a narrow left `Inputs` `LabelFrame` holding six numbered groups and a Compute button (`fabsim/gui.py:539-637`). The right side is a 2x2 grid of equal `LabelFrame` panels, each a disabled monospace `Text` widget (`fabsim/gui.py:639-671`). Fonts are 9 pt with 7 pt sub/superscripts (`fabsim/gui.py:506-514`). The code sets no palette, icons, menubar or spacing scale; the only colour override is red error text (`fabsim/gui.py:632-637`). The committed screenshot (`figures/gui_screenshot.png`, 1320x900 grayscale) shows a dense input column, four mostly empty white boxes and a long constants string wrapping mid-panel. All four outputs have equal weight: `49.1 nm`, the profile table, `398.50 nm` and `5.0793e-11 cm2`. In the first ten seconds an engineer sees a generic grey form and Compute. The default run mixes an oxidation result with a boron erfc profile at fixed `C_s = 1.3e20` and a 398.5 nm junction from the same leg (`fabsim/gui.py:51-54`, `339-378`), without saying which model produced which number.

An engineer would love the answer first: a headline result in process language, a step timeline, a profile plot and provenance folded into a details row.

| Rank | Recommendation | Effort | Impact | Risk |
|---|---|---|---|---|
| Quick win | Add a top result card with the primary number, units, regime and one sentence on what was computed. Move source strings to a details row. | S | High | Low |
| Medium | Replace the 2x2 text grid with a task view: oxidation summary and step table, profile plot on a Matplotlib canvas with a text fallback, and separate diffusion labels. | M | High | Medium |
| Big bet | Build a Tk theme system with light and dark palettes, spacing tokens, icons, ttk styles and Xvfb screenshot regression tests. | L | High | Medium |

## 2. Interaction and workflow

Current state. Quick sanity check is short: launch, edit `T` and `t`, click Compute. The CLI equivalent starts in about 0.11 s. Friction starts with no Return binding (no `.bind` call in `fabsim/gui.py`), no presets, no reset and no undo. GUI and CLI disagree on untabulated temperature: the GUI falls back to Arrhenius (`fabsim/gui.py:297-308`), while the CLI `table` default rejects 1050 C (`fabsim/cli.py:120-128`; measured). `--gui` without a display raises a raw Tcl traceback (`fabsim/gui.py:713-725`; measured exit 1).

Recipe sizing is text-heavy. The GUI sequence is free text such as `wet 920 1; dry 1000 1`, parsed only on Compute (`fabsim/gui.py:252-294`, `554-564`). The CLI uses repeatable `--step AMBIENT:TEMPERATURE:HOURS` (`fabsim/cli.py:154-165`) plus 11 dopant flags for a full predeposition and drive-in. The GUI has no separate predeposition and drive-in temperature or time fields; it derives both from the oxidation leg list (`fabsim/gui.py:339-378`). A sweep needs direct Python imports in `figures/make_oxidation.py:40` and `figures/make_diffusion.py:50-51`, though `plan.md:28` promises a CLI for sweeps and export. Comparing runs has no entry point. Getting numbers into a report uses `format_report` (`fabsim/gui.py:481-484`), which is not wired to a Copy or Save control; the CLI prints text only.

An engineer would love to treat the calculator as a recipe workbench: pick a preset or edit step rows, press Enter, save the recipe, sweep one parameter, compare two runs, copy a report block.

| Rank | Recommendation | Effort | Impact | Risk |
|---|---|---|---|---|
| Quick win | Bind Return to Compute, focus the first field, add a preset menu with the three worked cases, and wire Copy report and Reset buttons. | S | High | Low |
| Medium | Replace the sequence box with an editable step table for oxidation legs plus explicit predeposition and drive-in rows. Add recipe JSON save and load, a one-parameter sweep dialog with CSV export, and a compare view. | M | High | Medium |
| Big bet | Turn the window into a tabbed project workspace: Recipe, Sweep, Compare, Report, with saved runs and a number and plot diff. | L | High | Medium |

## 3. Functions engineers expect

Current state. The CLI exposes oxidation with table or Arrhenius constants, orientation, initial oxide and multi-step chains, plus predeposition, drive-in, standalone dose and repeatable budget steps (`fabsim/cli.py:82-242`). The GUI exposes dry or wet, orientation, species, `C_B`, `x_i` or `tau` and a sequence, but hides the rate-model choice and has no surface-concentration field; `1.3e20` is fixed in `fabsim/gui.py:51-54`. There is no recipe save or load, batch or sweep mode, CSV, JSON, PNG, PDF or plot export, compare, unit selector, solid-solubility lookup or in-app plot. CLI units mix hours for oxidation and seconds for diffusion flags (`fabsim/cli.py:151`, `198-218`, `232-240`). `fabsim/__init__.py:3-20` exports oxidation only, and the README has no API example. The deck shows plots and sweeps produced by scripts, not by the GUI (`presentation/deck.pptx` slides 7, 9, 10).

An engineer would love scriptable recipe files, deterministic exports, plots that match the report, a compare button and a documented Python call that returns the same objects as the CLI and GUI.

| Rank | Recommendation | Effort | Impact | Risk |
|---|---|---|---|---|
| Quick win | Add `--version`, `--json` and `--out PATH` to the CLI, a Copy block and Export CSV or JSON button to the GUI, and a rate-model selector in the GUI. | S | High | Low |
| Medium | Add a versioned `Recipe` JSON schema shared by CLI, GUI and scripts. Add `fabsim sweep`, `fabsim compare`, presets, one CSV writer, PNG and PDF plot export, and a unit selector. | M | High | Medium |
| Big bet | Add a study engine that runs grids, writes report-ready tables, figures and a reproducibility manifest, and reopens the bundle in the GUI. Document the Python API with tested examples. | L | High | Medium |

## 4. Efficiency and performance

Current state. Compute and startup are fast. The kernels import only the standard library (`fabsim/oxidation.py:60-65`, `fabsim/diffusion.py:13-16`, `fabsim/drivein.py:15-19`). Startup is 0.11 to 0.12 s and 10,000 `compute()` calls take 1.20 s. The costs sit around the app. `.venv` is 170 MB, `uv.lock` holds 25 packages, and main dependencies include report libraries `python-docx`, `pypdf` and `python-pptx` beside `numpy` and `matplotlib` (`pyproject.toml:6-12`). `fabsim/` never imports NumPy, Matplotlib or the report stack. `pyproject.toml:14-15` sets `package = false`, so there is no wheel, console command or light install. The Linux launcher calls `uv run` on every start (`fabsim.desktop:8`), and `Terminal=false` hides a startup error. GUI window startup was not measured.

An engineer would love a desktop launch that opens immediately, an install that does not pull document tooling, and plots that load only when requested.

| Rank | Recommendation | Effort | Impact | Risk |
|---|---|---|---|---|
| Quick win | Import Matplotlib only inside plot actions, move `python-docx`, `pypdf` and `python-pptx` into an optional `report` extra, and add a startup and compute benchmark. | S | High | Low |
| Medium | Add console and GUI scripts so launch skips `uv run`. Add an Xvfb startup smoke test with a one-second budget after interpreter start, and remove the CLI import of `fabsim.gui.typeset_text` (`fabsim/cli.py:12`). | M | Medium | Low |
| Big bet | Build standalone Linux, Windows and macOS bundles with PyInstaller (onedir default, onefile optional) and gate releases on startup and bundle-size budgets [3]. | L | High | Medium |

## 5. Trust and safety

Current state. Kernel validation raises `ValueError` for ranges, finite values, junction branches and table gaps (`fabsim/oxidation.py:208-217`, `255-275`; `fabsim/diffusion.py:93-105`; `fabsim/drivein.py:148-163`). The CLI catches it and returns status 2 (`fabsim/cli.py:489-513`). The GUI shows a red `error:` line (`fabsim/gui.py:632-637`, `697-703`). Five product holes remain. A failed GUI compute leaves the previous panels on screen because `update_outputs` returns before clearing them (`fabsim/gui.py:697-703`). Number conversion surfaces raw Python text such as `could not convert string to float` from `current_inputs` (`fabsim/gui.py:673-695`). A missing display crashes `--gui` with a traceback (`fabsim/gui.py:713-725`; measured). CLI and GUI pick different rate models at an untabulated temperature (measured). Provenance is partial and code-like: the GUI shows the oxidation constants source but not the diffusion or budget source (`fabsim/gui.py:227-242`, `423-470`); source strings read `D04 s13 Table 2` rather than a followable citation. There is no `--version`, no version in the title (`fabsim/gui.py:494`) and no exported record of inputs, version and sources. Physics limits and calibration stay in #244; the product fix is to show every limit and source at the point of use.

An engineer would love a validity line beside every number, warnings before using a result, stale outputs clearly marked, and an exported record that makes a calculation reproducible.

| Rank | Recommendation | Effort | Impact | Risk |
|---|---|---|---|---|
| Quick win | Clear or dim outputs when Compute fails, map conversion errors to field messages, catch `TclError` in `launch_gui`, add `--version` and a title version, and add a validity line with assumptions to each panel. | S | High | Low |
| Medium | Attach provenance to every result: tool version, inputs, model name, constants source, citation key and UTC timestamp. Export it with JSON and show it in an About or Provenance dialog. Make CLI and GUI rate-model behavior identical. | M | High | Medium |
| Big bet | Add a reproducible study manifest with input and output hashes, golden-number regression tests against Table II, and a UI contract for the calibration and uncertainty fields that #244 defines. | L | High | Medium |

## 6. Architecture and extensibility

Current state. The kernels are small, pure and documented with dataclasses, type hints and source strings (`fabsim/oxidation.py:1-58`, `fabsim/diffusion.py:1-11`, `fabsim/drivein.py:1-13`). The product layer is mixed. `fabsim/gui.py` is 725 lines of typography, compute orchestration, formatting and Tk widgets (`fabsim/gui.py:94-725`). `fabsim/cli.py` is 516 lines of hand-written dispatch and imports `typeset_text` from the GUI module (`fabsim/cli.py:12`, `489-516`), so a headless CLI depends on a GUI file. `GuiInputs` (`fabsim/gui.py:197-209`), the argparse namespace and `OxidationStep` are three input shapes with no shared `Recipe`. `fabsim/__init__.py:3-20` exports oxidation only. Scripts duplicate CSV writing (`figures/make_oxidation.py:205-212`, `figures/make_diffusion.py:370-375`) and hard-code recipes. Tests cover kernels, CLI output and headless GUI compute (`tests/test_gui.py`), but no test drives widgets or keyboard behavior; `.github/workflows` has only `tracker-labels.yml`.

A new model should need one recipe schema, one result schema, pure formatters and a registry carrying name, units, validity range and sources. CLI, GUI and scripts would be thin adapters.

| Rank | Recommendation | Effort | Impact | Risk |
|---|---|---|---|---|
| Quick win | Move typography and formatting into pure `fabsim/format.py`, remove the CLI to GUI import, export every kernel from `fabsim/__init__.py`, and add `fabsim.__version__`. | S | Medium | Low |
| Medium | Add `fabsim/recipe.py` (frozen dataclasses, JSON load and save, validation) and `fabsim/study.py` (sweep, compare, CSV writer). Route CLI, GUI and scripts through both. | M | High | Medium |
| Big bet | Add a model and constants registry with units, ranges, assumptions and citations, generate simple forms from it, expose a plugin entry point group, and add API docs plus Xvfb interaction tests [4]. | L | High | Medium |

## 7. Onboarding and docs

Current state. `README.md` is 113 lines organised around the course brief and folder map. It has three quick-start commands (`README.md:58-66`), the six input groups and a GUI screenshot (`README.md:73-92`) and launcher notes (`README.md:109-113`). It has no install prerequisites, troubleshooting, API reference, recipe format, unit table or user journeys. The window has no Help or About menu and no tooltips. Labels such as `x_i`, `tau` and `C_B` carry one short line each (`fabsim/gui.py:595-625`). Error text states the violated condition but rarely the next action (`fabsim/oxidation.py:266-274`, `fabsim/diffusion.py:100-105`). The report, deck and defence sheet target a grader, not a user. `constants.md` and `references.md` are referenced by code and README but live on research branches, not `main` (`README.md:68-70`; #244).

An engineer would love a first run that loads a known good recipe, tooltips that define every symbol and unit, a Help menu with shortcuts, and a guide covering install, one CLI run, one GUI run, one sweep and one export.

| Rank | Recommendation | Effort | Impact | Risk |
|---|---|---|---|---|
| Quick win | Add a Help menu with Quick start, Shortcuts and About (version, model sources), input tooltips, and a Load example menu for dry oxidation, wet oxidation and Deck 05 boron. Ship the constants and references files inside the package. | S | High | Low |
| Medium | Write `docs/user-guide.md` with install, CLI, GUI, recipes, sweeps, export formats, API example, troubleshooting and screenshots. Add suggested next actions to common errors. | M | High | Low |
| Big bet | Add a guided in-app walkthrough with runnable examples and a versioned documentation site built from the same Markdown, with tested snippets. | L | Medium | Medium |

## 8. Cross-platform and distribution

Current state. The Linux launcher `fabsim.desktop` hard-codes `Exec` to `/home/oboda/Projects/Nano capsule/quantum-physics/project-fabrication-sim` (`fabsim.desktop:8`), so each user edits it and copies it to `~/.local/share/applications/` (`README.md:111-113`). `desktop-file-validate` returns a category hint (`verification/p2-launchers.md:18-33`). `fabsim.bat` tries `uv`, then `python`, and pauses on failure (`fabsim.bat:6-17`); it was not run because no Windows host was available (`verification/p2-launchers.md:69-70`). macOS has no launcher or notes. `pyproject.toml` has no build system, entry points, license or changelog; the only version is `0.1.0` (`pyproject.toml:3`) and packaging is disabled (`pyproject.toml:14-15`). The screenshot work records a rendering split: the uv CPython 3.14.9 Tk 9.0.4 build exposed only the `fixed` font under Xvfb, so the committed screenshot used `/usr/bin/python3` with Tk 8.6.16 for DejaVu glyphs (`verification/p2-sim-typography.md:28-31`, `382-383`). The same code can look different depending on the user's Python and Tk build.

An engineer would love one install command, a visible app entry on every desktop, the same typography on every OS, and no repository path to find.

| Rank | Recommendation | Effort | Impact | Risk |
|---|---|---|---|---|
| Quick win | Add a build backend, `[project.scripts]` with `fabsim` and a `gui_scripts` entry `fabsim-gui`, a license, a changelog, `--version` and per-OS install notes naming the Tk requirement [4]. | S | High | Low |
| Medium | Split `plots` and `report` extras, add a CI matrix for Ubuntu, Windows and macOS running pytest, `--help`, a compute command and a Tk import check, and ship a launcher installer that writes the current path. | M | High | Medium |
| Big bet | Build signed, checksummed standalone bundles for Linux, Windows and macOS with PyInstaller, publish a versioned release page and capture per-OS screenshots to prove fonts and layout. | L | High | Medium |

## 9. Accessibility

Current state. Font sizes are fixed at 9 pt for UI and monospace text and 7 pt for sub/superscripts (`fabsim/gui.py:511-514`), with no zoom. There is no menubar, accelerator or `.bind` call in the GUI module; Compute needs a click or Tab then Space. Input labels are disabled `Text` widgets with `takefocus=0` (`fabsim/gui.py:158-194`), not `ttk.Label` controls linked to their entries, so assistive technology has little to attach to. The error signal uses red text with an `error:` prefix (`fabsim/gui.py:632-637`), so it is not colour-only. The default theme is light; no contrast ratio was measured. WCAG 2.1 AA asks for 4.5:1 for normal text and 3:1 for large text [1]. The 7 pt subscripts and disabled-text rendering are the first places to verify.

An engineer would love to resize text, run the whole tool from the keyboard, see a clear focus ring, switch to a dark or high-contrast theme, and have labels exposed to assistive tools.

| Rank | Recommendation | Effort | Impact | Risk |
|---|---|---|---|---|
| Quick win | Add a font scale control with Ctrl+plus and Ctrl+minus, raise the base UI size, add a menubar with accelerators, bind Return to Compute and focus the first field, and use `ttk.Label` where rich sub/superscripts are not needed. | S | High | Low |
| Medium | Add light, dark and system themes on `ttk.Style` tokens [2], automated contrast checks at 4.5:1 and 3:1, a documented tab order and a keyboard-only Xvfb test for the three main journeys. | M | High | Medium |
| Big bet | Audit with assistive technology and real users. If Tk cannot expose names, roles and state, evaluate a toolkit with an accessibility tree and fund migration only after the audit. | L | Medium | High |

## Phased roadmap

Phase 0, one week, quick wins only. Fix stale outputs and raw errors, catch `TclError`, add `--version`, unify CLI and GUI rate-model behavior, add Return, presets, Copy report, Help, About, font scale and menubar. Extract `fabsim/format.py`, lazy import Matplotlib, move report dependencies to an extra, add build backend, entry points, license and changelog, and ship the constants files in the package. Exit gate: all quick-win rows merged, tests green, and a fresh install runs `fabsim --version` and opens the GUI from a menu entry with no path editing.

Phase 1, two to three weeks, workflow and trust. Add the recipe schema, step table, JSON save and load, sweep CLI and dialog, compare view, provenance, validity lines, plot canvas, user guide, troubleshooting and the three-OS test matrix. Exit gate: the definition-of-done journeys pass with no help, and CLI and GUI match on a ten-case matrix.

Phase 2, three to four weeks, distribution and extension. Build standalone bundles, add the model and constants registry, API docs, Xvfb keyboard and screenshot tests, accessibility checks and a release page with checksums. Exit gate: one artefact per OS passes the smoke suite, and a new model can be added without editing window layout.

Phase 3, later, big bets. Ship the tabbed workspace, the reproducible study bundle and any toolkit change the accessibility audit justifies. Do not start Phase 3 before Phase 1 metrics are recorded. Physics and calibration stay with #244.

## Definition of done

The bar is that an engineer opens fabsim, gets a useful answer without reading the README, and wants to keep it open. Each item has a check.

- [ ] Launch to a visible headline result takes 10 s or less from the installed menu entry, showing the active recipe, version and source. Check: timed run and Xvfb smoke test.
- [ ] Quick sanity takes three actions or fewer from launch to `Time: 2.85 h` for 100 nm dry oxide at 1000 C on (100). Check: keyboard test and one CLI command.
- [ ] A two-step oxidation and a predeposition plus drive-in recipe save, reload and reproduce to 1e-9. Check: JSON round-trip test.
- [ ] CLI and GUI agree on values and rate model over ten cases, including an untabulated temperature. Check: parity test.
- [ ] Every panel shows assumptions and a citation; invalid input clears or marks old outputs stale. Check: widget test and screenshot.
- [ ] Failed computes show one plain sentence naming the field and range; no Python traceback for no display, bad numbers or missing Tk. Check: exit-code tests.
- [ ] Export writes CSV or JSON in one flag or two clicks, with inputs, results, version, UTC time and sources. Check: golden file diff.
- [ ] A 100-point sweep takes under 1 s of compute without freezing the window. Check: benchmark; current `compute()` is about 0.12 ms per call.
- [ ] Oxidation and profile plots render in the window and export PNG and PDF matching the report figures. Check: size and axis labels.
- [ ] Keyboard-only use completes edit, compute, save, export and Help with visible focus. Check: recorded Xvfb key sequence.
- [ ] Text contrast meets WCAG AA, 4.5:1 normal and 3:1 large, in light and dark themes, and fonts scale to 100, 125 and 150 percent with no clipping at 1280x800 or 1920x1080. Check: palette test and screenshot set [1].
- [ ] README installs and runs on fresh Ubuntu, Windows and macOS hosts; troubleshooting covers missing Tk, no display, table gaps and no junction. Check: fresh-host checklist.
- [ ] One command installs a wheel and creates `fabsim` and `fabsim-gui`; launchers need no hard-coded path; three OS bundles ship with checksums. Check: release log.
- [ ] `uv run pytest -q` includes recipe, parity, formatter, error-text and Xvfb interaction tests in a CI matrix. Check: CI status at the release candidate.
- [ ] Three first-time engineers complete quick sanity, recipe sizing and export unaided in under two minutes each and rate the experience 4 or higher out of 5. Check: written notes.

## Outside sources

Fetched 2026-12-29.

[1] W3C Web Accessibility Initiative, "Understanding Success Criterion 1.4.3: Contrast (Minimum)," WCAG 2.1. https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html

[2] Python Software Foundation, "tkinter.ttk: Tk themed widgets," Python 3 documentation. https://docs.python.org/3/library/tkinter.ttk.html

[3] PyInstaller Development Team, "Using PyInstaller," PyInstaller 6.22.3 documentation. https://pyinstaller.org/en/stable/usage.html

[4] Python Packaging Authority, "Entry points specification," Python Packaging User Guide. https://packaging.python.org/en/latest/specifications/entry-points/
