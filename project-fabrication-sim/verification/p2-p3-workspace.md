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
  validity lines and shortcuts. Notebook packing and tab content widths are
  capped so the requested width fits 1280 px at 100, 125 and 150 percent font
  scale. The Sweep tab adds target, range, steps,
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
- `project-fabrication-sim/tests/test_bundle.py` (new, 10 headless tests):
  saved-run save/list/load/compare, plain result and recipe loading, XDG path
  and fallback, CLI bundle round trip with manifest hash verification, byte
  determinism for a fixed timestamp, manifest-only difference across
  timestamps, tampered-member rejection through the API and CLI, missing-member
  rejection, extra-member rejection, read-only open and sweep plot export.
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
356 passed, 39 skipped in 51.26s
```

The 39 skipped tests are Tk display tests on the headless run.

Command:

```bash
xvfb-run -a uv run pytest -q
```

Exact output:

```text
395 passed in 45.43s
```

New tests only, headless:

```bash
uv run pytest -q tests/test_bundle.py
```

```text
10 passed in 14.73s
```

New tests only, Xvfb:

```bash
xvfb-run -a uv run pytest -q tests/test_bundle.py tests/test_workspace_gui.py
```

```text
14 passed in 19.72s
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

## Notebook geometry probe

The notebook packs with `padx=0`, the Recipe panels use `padx=6` (pady 4),
input labels wrap at 240 or 250 px, rich Text labels cap near 240 px and
refit on font-scale changes, Compare and Report combos use width 28, the
Compute and Reset buttons stack, and the result and details wraplength is
capped at 780 px. Probe under `xvfb-run -a uv run python`:

```text
1280x800 scale=100 notebook_alloc=1280x763 notebook_req=1167x408 margin=113
1280x800 scale=125 notebook_alloc=1280x763 notebook_req=1167x408 margin=113
1280x800 scale=150 notebook_alloc=1280x763 notebook_req=1167x408 margin=113
1920x1080 scale=100 notebook_alloc=1920x1043 notebook_req=1167x408 margin=753
1920x1080 scale=125 notebook_alloc=1920x1043 notebook_req=1167x408 margin=753
1920x1080 scale=150 notebook_alloc=1920x1043 notebook_req=1167x408 margin=753
```

A second probe with the system Python's Tk 8.6 and DejaVu Sans (the CI
Ubuntu font setup, where Tk 9's local fallback font does not scale) gives:

```text
1280x800 scale=100 notebook_alloc=1280x757 notebook_req=1150x508 margin=130
1280x800 scale=125 notebook_alloc=1280x752 notebook_req=1149x618 margin=131
1280x800 scale=150 notebook_alloc=1280x748 notebook_req=1181x707 margin=99
1920x1080 scale=100 notebook_alloc=1920x1037 notebook_req=1150x508 margin=770
1920x1080 scale=125 notebook_alloc=1920x1032 notebook_req=1149x618 margin=771
1920x1080 scale=150 notebook_alloc=1920x1028 notebook_req=1181x707 margin=739
```

The existing `tests/test_accessibility.py::test_font_scale_no_clipping_at_two_resolutions`
passes at all six geometry and scale combinations on both Tk builds.

## Extra-member rejection probe

Adding `evil.txt` to a valid bundle and running `fabsim open-bundle`:

```text
exit=2
error: bundle .../extra_member.zip has members absent from manifest.json: evil.txt
```

`verify_bundle` and `open_bundle` raise `ValueError` for the same archive, and
`tests/test_bundle.py::test_bundle_rejects_member_absent_from_manifest` covers
both the API and the CLI.

## CI

Workflow `ci` on head `87dde9055a6feb51c2de0d137b69f6b5af4b54e3`:

- Run 52598496102 (push), ubuntu-latest / Python 3.11 pass, ubuntu-latest /
  Python 3.13 pass. Ubuntu pytest lines: `356 passed, 39 skipped in 10.56s`
  then `395 passed in 15.15s` (Python 3.11); `356 passed, 39 skipped in 10.13s`
  then `395 passed in 14.34s` (Python 3.13).
- Run 52598506212 (pull_request), ubuntu-latest / Python 3.11 pass and
  ubuntu-latest / Python 3.13 pass.
- macOS and Windows jobs remain red on the same platform-specific tests as the
  base branch (`test_detect_system_theme_falls_back_to_light`,
  `test_font_scale_no_clipping_at_two_resolutions` where the runner clamps the
  root window to 1024 px, and keyboard focus tests). `ci.yml` was not edited.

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
