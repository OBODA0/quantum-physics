# Phase 3 workspace, saved runs and study bundle (#262)

State on 2026-12-29, branch `work/p2-p3-workspace` based on `origin/main` at
`27daf71` (claim commit after `0baf1da`), worktree
`/home/oboda/.hermes/cache/scratch/w262`, with `uv 0.14.0` and Python 3.14.9.
No report, presentation, packaging, constants or reference file changed.

## What changed

- `project-fabrication-sim/fabsim/gui.py`: four workspace tabs (Recipe, Sweep,
  Compare, Report) in a `ttk.Notebook`. The Recipe tab keeps the original
  inputs, step table, predeposition and drive-in rows, Compute, result card,
  details row, four output panels, presets, Help and About, themes, font scale,
  validity lines and shortcuts. The Sweep tab adds target, range, steps,
  background-thread progress, table, CSV export and PNG/PDF sweep export. The
  Compare tab compares two saved runs, recipe or run JSON files, or the current
  recipe with numeric `a`, `b`, `diff` and `relative_diff`. The Report tab shows
  the formatted report block, Copy report, Export JSON, saved-run controls,
  study bundle export and verified read-only bundle import. File menu adds Save
  run, Export study bundle and Import study bundle. The existing Sweep dialog
  and Ctrl+Shift+R shortcut remain for compatibility.
- `project-fabrication-sim/fabsim/study.py`: saved-run helpers `default_runs_dir`,
  `runs_dir`, `save_run`, `load_run`, `list_runs` and `compare_saved_runs`. The
  store defaults to `fabsim/runs` under the user config directory and falls back
  to `~/.fabsim/runs` and `./.fabsim-runs` when that path is not writable.
- `project-fabrication-sim/fabsim/bundle.py` (new): deterministic study bundle
  writer `create_bundle`, manifest hash verifier `verify_bundle`, read-only
  opener `open_bundle`, bundle summary text and deterministic sweep plot export
  `export_sweep_plot`. Bundle members are `recipe.json`, `manifest.json`,
  `sweep.csv`, `report.txt`, and `figures/*.png` plus `.pdf` for available
  oxidation, profile and sweep curves. Member dates, mode, compression and plot
  metadata are fixed. Only `manifest.json` carries the UTC timestamp.
- `project-fabrication-sim/fabsim/cli.py`: `fabsim bundle RECIPE.json --sweep
  TARGET:START:STOP:STEPS --out BUNDLE.zip [--json]` and `fabsim open-bundle
  BUNDLE.zip [--json]`.
- `project-fabrication-sim/tests/test_bundle.py` (new, 9 headless tests):
  saved-run save/list/load/compare, plain result and recipe loading, XDG path
  and fallback, CLI bundle round trip with manifest hash verification, byte
  determinism for a fixed timestamp, manifest-only difference across
  timestamps, tampered-member rejection through the API and CLI, missing-member
  rejection, read-only open and sweep plot export.
- `project-fabrication-sim/tests/test_workspace_gui.py` (new, 4 Xvfb tests):
  tab switching with preserved Recipe workflow and quick wins, sweep in the
  Sweep tab with CSV/PNG/PDF export, saved-run save/list/load/compare in the
  Compare tab, and GUI bundle export plus verified read-only import including a
  tampered bundle failure.
- `docs/user-guide.md`: tabs, saved runs, study bundle, new CLI commands, export
  format details, Python API example and troubleshooting lines.

## Tests

Command:

```bash
uv run pytest -q
```

Exact output:

```text
355 passed, 39 skipped in 39.85s
```

The 39 skipped tests are Tk display tests on the headless run.

Command:

```bash
xvfb-run -a uv run pytest -q
```

Exact output:

```text
394 passed in 73.99s (0:01:13)
```

New tests only, headless:

```bash
uv run pytest -q tests/test_bundle.py
```

```text
9 passed in 28.20s
```

New tests only, Xvfb:

```bash
xvfb-run -a uv run pytest -q tests/test_bundle.py tests/test_workspace_gui.py
```

```text
13 passed in 40.85s
```

## Bundle round-trip hash check

Command on a temporary directory (no PDF or bundle committed):

```bash
tmp=$(mktemp -d)
uv run fabsim presets dry_100nm_1000c --out "$tmp/recipe.json"
uv run fabsim bundle "$tmp/recipe.json" --sweep oxidation_time_h:1:3:3 --out "$tmp/bundle.zip"
uv run fabsim open-bundle "$tmp/bundle.zip"
```

First lines of `open-bundle`:

```text
fabsim study bundle (read-only, hashes verified)
Path: .../bundle.zip
Version: 0.2.0
Timestamp (UTC): 2026-12-29T18:59:59.898935Z
Recipe: dry_100nm_1000c
Sweep: oxidation_time_h from 1.0 to 3.0 in 3 steps
Files: 7 (hashes verified)
Members: figures/oxidation.pdf, figures/oxidation.png, figures/sweep.pdf, figures/sweep.png, manifest.json, recipe.json, report.txt, sweep.csv
```

Hash check script over the same archive:

```text
members: 8
hashed files: 7
all hashes match: True
manifest sha256: 5114e954ab0ddaf0ca6a6f6a7c861d993ae3eb45796226ffe57b9556b4c6ec62
```

The `test_bundle_deterministic_apart_from_timestamp` test builds two bundles
with the same fixed timestamp and asserts byte-identical ZIP files. A third
bundle with a different timestamp has byte-identical recipe, sweep, report and
figure members, and its manifest differs only in `timestamp_utc`.

## Not run or not verified

- No human visual inspection of the new tabs. The GUI was exercised only under
  Xvfb through Tk widget assertions, not on a physical desktop.
- No Windows or macOS run. The saved-run fallback path was exercised on Linux
  with `XDG_CONFIG_HOME` and a monkeypatched home directory.
- No interactive check of the file dialogs. Tests call the underlying methods
  with explicit paths; the dialogs keep the same `filedialog` calls as the
  existing GUI actions.
- No manual edit of a bundle in an external zip editor beyond the tampered and
  missing member cases in the tests.
- The existing `SweepDialog` and its Ctrl+Shift+R shortcut were not removed.
  Both the dialog and the Sweep tab work.
