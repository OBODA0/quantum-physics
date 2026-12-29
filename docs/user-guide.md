# fabsim user guide

`fabsim` is the Project II silicon thermal-budget simulator. It runs Deal-Grove thermal oxidation and two-step dopant diffusion from a versioned recipe, sweeps one parameter, compares two recipes or runs, and exports CSV, JSON, PNG, PDF or text results.

Run the commands below from `project-fabrication-sim/` unless stated otherwise.

## Install

```bash
uv sync
uv run fabsim --version
uv run fabsim --help
uv run fabsim-gui
```

`uv sync` installs the `fabsim` and `fabsim-gui` entry points. The simulator needs Python 3.11 or later, NumPy and Matplotlib. The Tkinter GUI needs Python built with Tk support. The report extra adds `python-docx`, `pypdf` and `python-pptx` for report builds:

```bash
uv sync --extra report
```

`python -m fabsim` and `python -m fabsim --gui` work as alternatives to the scripts.

## Quick start

Export the three worked recipes, run one, and sweep one parameter:

```bash
uv run fabsim presets
uv run fabsim presets dry_100nm_1000c --out /tmp/dry.json
uv run fabsim run /tmp/dry.json
uv run fabsim run /tmp/dry.json --json --out /tmp/dry-result.json
uv run fabsim sweep /tmp/dry.json --sweep oxidation_time_h:0.5:1.5:5 --out /tmp/dry-sweep
uv run fabsim compare /tmp/dry.json /tmp/dry-result.json
```

The three presets are `dry_100nm_1000c`, `wet_500nm_1100c` and `deck05_boron`. Their inputs and sources are recorded in `fabsim/recipe.py` and `constants.md`.

## Recipes

A recipe is a JSON object with `schema_version: 1`. The dataclasses in `fabsim/recipe.py` are frozen, so a loaded recipe cannot change by accident. Units are fixed:

| Field | Unit |
|---|---|
| oxidation temperature | degrees Celsius |
| oxidation time | hours |
| predeposition and drive-in temperature | degrees Celsius |
| predeposition and drive-in time | seconds |
| background and surface concentration | cm^-3 |
| initial oxide thickness | nanometres |
| optional tau override | hours |

Example recipe:

```json
{
  "schema_version": 1,
  "name": "wet_dry_cycle",
  "oxidation_steps": [
    {"ambient": "wet", "temperature_c": 920.0, "time_h": 1.0},
    {"ambient": "dry", "temperature_c": 1000.0, "time_h": 1.0}
  ],
  "predeposition": null,
  "drivein": null,
  "background_cm3": 1e16,
  "orientation": "100",
  "rate_model": "table",
  "initial_oxide_nm": 0.0,
  "tau_override_h": null
}
```

Required keys are `schema_version`, `name` and `background_cm3`. `orientation` defaults to `"100"`, `rate_model` to `"table"`, `initial_oxide_nm` to `0.0`, and `tau_override_h` to `null`. A recipe needs at least one oxidation leg, a predeposition or a drive-in.

Validation rules:

- `ambient` is `"dry"` or `"wet"`.
- `orientation` is `"100"` or `"111"`.
- `rate_model` is `"table"` or `"arrhenius"`.
- `species` is `"B"`, `"P"` or `"As"`.
- temperatures and times are finite and positive.
- `initial_oxide_nm` and `tau_override_h` cannot both be set.
- a drive-in needs a predeposition with `surface_cm3` because the inherited dose comes from it.
- `background_cm3` must be below `predeposition.surface_cm3` so a junction exists.
- unknown keys and unsupported schema versions raise `ValueError`.

## Command line

All earlier oxidation, sequence, dopant, thermal-budget, `--json`, `--out`, `--version` and `--gui` flags keep working. The recipe workflow adds these commands:

```bash
fabsim run RECIPE.json [--json] [--out PATH]
fabsim sweep RECIPE.json --sweep TARGET:START:STOP:STEPS --out DIR [--json]
fabsim compare A.json B.json [--json] [--out PATH]
fabsim presets [NAME] [--json] [--out PATH]
fabsim plot RECIPE.json --kind oxidation|profile --out PATH [--samples N]
fabsim bundle RECIPE.json --sweep TARGET:START:STOP:STEPS --out BUNDLE.zip [--json]
fabsim open-bundle BUNDLE.zip [--json]
```

`run` prints a text summary with inputs, outputs, rate model, version, UTC timestamp and sources. With `--json` it prints the full result object. `--out` writes the same JSON to a file and creates parent directories.

`sweep` evaluates `STEPS` evenly spaced values from `START` to `STOP`, inclusive. It writes two files in `DIR`: `sweep.csv` and `manifest.json`. Documented sweep targets are:

- `oxidation_temperature_c` and `oxidation_time_h`
- `predep_temperature_c`, `predep_time_s` and `surface_cm3`
- `drivein_temperature_c` and `drivein_time_s`
- `background_cm3`

Aliases such as `surface` are accepted and stored under the canonical target name. A target that needs a section the recipe does not contain raises an error.

`compare` accepts either recipe JSON or a saved run result JSON for each argument. It reports per-output `a`, `b`, `diff` as `b - a`, and `relative_diff` as `diff / abs(a)`, plus `changed`, `identical` and `max_abs_diff`. Metadata and timestamps are excluded from the numeric comparison.

`presets` lists the three worked recipes. With a name it prints that recipe JSON. With `--out` it writes one recipe or all presets to a file.

`plot` exports a PNG or PDF curve. `oxidation` sweeps the first leg's time; `profile` plots the final erfc predeposition or Gaussian drive-in profile.

`bundle` writes a reproducible study bundle ZIP with the recipe, sweep CSV, report block, figures and a manifest with SHA-256 hashes. `open-bundle` verifies every member hash against the manifest and prints the read-only bundle summary. A missing or modified member raises an error and exits with status 2.

## Graphical interface

Start the window with `uv run fabsim-gui` or `uv run python -m fabsim --gui`.

The workspace has four tabs: Recipe, Sweep, Compare and Report. The toolbar and menus stay above the tabs. Switching tabs keeps the current recipe and result.

### Recipe tab

The Recipe tab keeps the original single-window workflow. The left panel keeps the original six input groups and adds two workflow groups:

- `2b. Oxidation step table` has one editable row per oxidation leg with ambient, temperature and time, plus Add and remove controls. Editing a row switches Compute to the recipe path. The sequence box and the step table edit the same leg list: a valid sequence edit replaces the table rows and a row edit rewrites the sequence text. Clearing the sequence box returns the table to the single-step temperature, duration and ambient fields. An invalid sequence text reports a parse error instead of running the stale rows.
- `2c. Predeposition and drive-in` has explicit include checkboxes and rows for species, temperature, time and surface concentration, and for drive-in temperature and time.

The right panel keeps the result card, details row and four output panels: oxide thickness, dopant profile, junction depth and thermal budget. The existing Presets, Load example, View font controls, Copy report and Help dialogs still work.

### Sweep tab

The Sweep tab has target, start, stop and steps controls, Run sweep, a progress bar, a status line and a results table. The sweep runs in a background thread and shows every row in the table. Export CSV... writes `sweep.csv` and `manifest.json`. Export PNG... and Export PDF... write the sweep curve, choosing the plotted series automatically from the sweep outputs. Export study bundle... writes the current recipe and sweep as a bundle. The File > Sweep... dialog and Ctrl+Shift+R shortcut remain available.

### Compare tab

The Compare tab compares two saved runs, two recipe or run JSON files, or the current recipe. The Run A and Run B lists show saved runs from the local store. Load A file... and Load B file... accept recipe or run JSON files. Compare selected shows every numeric output side by side with `a`, `b`, `diff` (`b - a`) and `relative_diff` (`diff / abs(a)`), plus the changed output count and maximum absolute difference.

### Report tab

The Report tab shows the formatted report block for the current result. Copy report copies it to the clipboard and Export JSON... writes the run JSON. The Saved runs section has Save current run, a Recent runs list, Load selected and Refresh. Export study bundle... writes a bundle for the current recipe and sweep. Import study bundle... verifies the manifest hashes and shows the bundle read-only in the Report tab.

### Saved runs

Saved runs live in the user config directory under `fabsim/runs`: `~/.config/fabsim/runs` on Linux (or `$XDG_CONFIG_HOME/fabsim/runs`), `%APPDATA%\fabsim\runs` on Windows and `~/Library/Application Support/fabsim/runs` on macOS. If that directory cannot be created or written, `fabsim` falls back to `~/.fabsim/runs` and then `./.fabsim-runs`.

Each saved run is JSON with `kind: "fabsim.saved_run"`, the `recipe`, the `result` and a `provenance` block with version, timestamp, rate model, model description, units and sources. File > Save run stores the current run. `fabsim.study` exposes `save_run`, `load_run`, `list_runs` and `compare_saved_runs` for headless use.

### Study bundle

`fabsim bundle RECIPE.json --sweep TARGET:START:STOP:STEPS --out BUNDLE.zip` writes a ZIP with:

- `recipe.json` and `sweep.csv`;
- `report.txt`, the plain-text report block;
- `figures/oxidation.png` and `.pdf`, `figures/profile.png` and `.pdf` when the recipe has those steps, and `figures/sweep.png` and `.pdf`;
- `manifest.json` with schema and bundle version, tool version, UTC timestamp, inputs (recipe and sweep), model description and units, source strings, row count, columns, and each member's path, byte size and SHA-256 hash.

Zip member dates, permissions and compression are fixed, plot metadata has no timestamp, and `report.txt` points at `manifest.json` for the timestamp, so the archive contents are deterministic apart from `manifest.json`'s `timestamp_utc` field. `fabsim open-bundle BUNDLE.zip` and GUI Import study bundle... verify every member hash before showing the recipe, sweep rows and report block read-only. A missing or changed member fails with a hash mismatch error.

### Themes, font scale and keyboard use

`View > Theme` offers Light, Dark and System. The Theme button in the toolbar and Ctrl+Shift+T cycle the three choices. The selection is stored in `~/.config/fabsim/config.json` (`%APPDATA%\fabsim\config.json` on Windows, `~/Library/Application Support/fabsim/config.json` on macOS). A missing, malformed or unwritable config file falls back to System without blocking the window.

`View > Font scale` sets 100%, 125% or 150%. Ctrl++ and Ctrl+- step one point at a time. The input panel scrolls vertically when the window is short or the scale is large, and each output panel has a scrollbar.

Tab order starts at the toolbar Theme toggle, then Temperature, Rate model, Duration, Sequence, the step table row controls (ambient, temperature, time, remove), Add oxidation step, Include predeposition, predeposition species, temperature, time and surface concentration, Include drive-in, drive-in temperature and time, Ambient, Crystal orientation, Dopant species, Background C_B, Initial oxide x_i, Time shift tau, Compute, Reset and Copy report. Frames, labels and read-only output text are not tab stops.

Keyboard shortcuts: Return computes; Ctrl+A selects all text in a field; Ctrl+O loads a recipe; Ctrl+S saves a recipe; Ctrl+E exports JSON; Ctrl+Shift+R opens Sweep; Ctrl+Shift+E exports sweep CSV from the sweep dialog; Ctrl+R resets; Ctrl++ and Ctrl+- change font size; Ctrl+Shift+T cycles the theme; F1 opens Quick start; F2 opens About; Escape closes a dialog.

The workspace tabs keep the theme, font scale, validity lines, result card and dialog shortcuts.

Both palettes meet WCAG 2.1 AA contrast (4.5:1 normal text, 3:1 large text and focus indicators). Measured ratios and the human assistive-technology audit note are in `project-fabrication-sim/verification/p2-p2-accessibility.md`.

File menu workflow actions:

- `Save recipe...` and `Load recipe...` write and read schema version 1 recipe JSON.
- `Copy JSON` and `Export JSON...` produce the same result object as `fabsim run --json`.
- `Export oxidation plot...` and `Export profile plot...` save PNG or PDF, or a `.txt` table when Matplotlib is unavailable.
- `Sweep...` opens a dialog with target, start, stop, steps, a progress bar and `Export CSV...`. The sweep runs in a background thread, so the window keeps responding. Export writes `sweep.csv` and `manifest.json`.
- `Compare recipes...` asks for two recipe or run JSON files and shows the same text diff as the CLI.

Help menu `About` and `Provenance` show version, UTC timestamp, inputs, model description and source strings for the current recipe.

## Export formats

- `sweep.csv` uses the Python `csv` module, LF line endings and sorted column names. Rows are one per swept value. Numbers are written with Python `str`.
- `manifest.json` uses sorted keys and two-space indentation. It contains `schema_version`, `version`, `timestamp_utc`, `inputs` with the recipe and sweep block, `model` with description, rate model and units, `sources`, `row_count`, `columns` and `files`.
- Run JSON contains `version`, `timestamp_utc`, `rate_model`, `inputs` and `outputs`.
- Recipe JSON uses sorted keys and two-space indentation and is byte-identical across saves.
- PNG and PDF plots use a fixed figure size and DPI and fixed metadata, so repeated exports are byte-identical. No timestamp is written into the plot file.
- Study bundle ZIP members are sorted, use a fixed 1980-01-01 00:00:00 date, mode 0644 and deflate compression. Only `manifest.json` carries the UTC timestamp. Each manifest file entry has `path`, `sha256` and `bytes`.
- The text fallback uses `.txt` with a header and comma-separated columns.

## Python API

```python
from fabsim.recipe import Recipe, presets
from fabsim.study import run_recipe, sweep, compare, write_csv
from fabsim.study import save_run, list_runs, load_run, compare_saved_runs
from fabsim.plotting import export_plot
from fabsim.bundle import create_bundle, open_bundle

recipe = presets()["wet_500nm_1100c"]
recipe.save("/tmp/wet.json")
loaded = Recipe.load("/tmp/wet.json")

result = run_recipe(loaded)
rows = sweep(loaded, "oxidation_time_h", [0.2, 0.5, 0.8])
write_csv(rows, "/tmp/wet-sweep.csv")

other = run_recipe(presets()["dry_100nm_1000c"])
diff = compare(result, other)
export_plot(loaded, "oxidation", "/tmp/wet.png")

saved = save_run(loaded, result, store_dir="/tmp/fabsim-runs")
recent = list_runs("/tmp/fabsim-runs")
document = load_run(saved)
diff_saved = compare_saved_runs(saved, saved)

bundle = create_bundle(
    loaded,
    "/tmp/wet-study.zip",
    sweep="oxidation_time_h:0.2:0.8:3",
)
opened = open_bundle(bundle)
```

`run_recipe` returns a dictionary with `version`, `timestamp_utc`, `rate_model`, `inputs` and `outputs`. The outputs sections are `oxidation`, `predeposition`, `drivein` and `thermal_budget`, with `None` where the recipe has no such step. `fabsim.study` and `fabsim.plotting` do not import Tkinter; `fabsim.plotting` imports Matplotlib only when an export runs. `open_bundle` verifies every member hash before returning the read-only contents and raises `ValueError` on a missing or unexpected member or a hash mismatch.

## Troubleshooting

- `not tabulated` error: the `table` rate model only accepts tabulated temperatures. Use `"rate_model": "arrhenius"` for untabulated temperatures in the 700 to 1200 C range.
- `drivein requires predeposition.surface_cm3`: give the predeposition a surface concentration or remove the drive-in.
- `background_cm3 must be below predeposition.surface_cm3`: lower `background_cm3` so a junction exists.
- `no junction`: the background concentration is at or above the surface concentration.
- `cannot open GUI display`: run `fabsim-gui` on a machine with a display, or use `xvfb-run` for tests.
- `tkinter is not available`: install a Python build with Tk support.
- Matplotlib is missing: `export_plot` writes a `.txt` table next to the requested path and prints that path. The CLI and GUI report the fallback.
- A sweep target fails with `requires recipe.oxidation_steps` or `requires recipe.predeposition`: choose a target present in that recipe.
- Edited the GUI step table or sequence and the headline did not change: press Compute or Return. Row and sequence edits mark the table dirty and the next Compute runs the recipe path.
- Old JSON recipe fails with `unsupported schema_version`: this build reads schema version 1 only.
- `hash mismatch for ...` or `bundle missing member ...`: a bundle member changed or is missing; re-export the bundle. `open-bundle` and GUI import refuse to show unverified content.
- Saved run store is not writable: `fabsim` falls back to `~/.fabsim/runs` and then `./.fabsim-runs`.
- Full test run: `uv run pytest -q` on a headless machine skips the Tk tests. `xvfb-run -a uv run pytest -q` runs them.
