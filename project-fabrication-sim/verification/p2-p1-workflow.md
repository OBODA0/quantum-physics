# Phase 1B workflow wiring (#252)

State on 2026-12-29. Worktree `/home/oboda/.hermes/cache/scratch/w252`, branch `work/p2-p1-workflow` from `origin/main` at `3c404ad` plus claim commit `b4b0bd2`. Python 3.14.9, Matplotlib 3.11.2, `uv`. No physics constant, kernel equation, report file, presentation file or submitted document changed.

## Test runs

From `project-fabrication-sim/`:

```text
$ uv run pytest -q
319 passed, 21 skipped in 7.32s

$ xvfb-run -a uv run pytest -q
340 passed in 13.37s
```

The 21 skipped tests are the Tk GUI tests, which skip cleanly without a display. The Xvfb run executes all 340 tests. The 305 tests on `origin/main` at `3c404ad` still pass; the branch adds 35 tests.

New test files:

- `tests/test_workflow_cli.py`: round-trip, CLI run/sweep/compare/presets/plot, error exits, 10-case CLI/GUI parity, 100-point benchmark.
- `tests/test_workflow_plot.py`: lazy Matplotlib import, PNG/PDF determinism, text fallback without Matplotlib, curve data.
- `tests/test_workflow_gui.py`: Xvfb tests for step table, predeposition and drive-in rows, save/load, threaded sweep dialog, compare view, JSON export, copy JSON, provenance/About, plots, 10-case GUI parity and legacy compute.

## JSON round-trip

Each preset was saved with `Recipe.save`, loaded with `Recipe.load`, and compared through `to_dict` by the largest absolute numeric difference:

```text
dry_100nm_1000c: max_numeric_diff=0.000e+00 equal=True
wet_500nm_1100c: max_numeric_diff=0.000e+00 equal=True
deck05_boron: max_numeric_diff=0.000e+00 equal=True
```

`tests/test_workflow_cli.py::test_json_round_trip_all_presets_to_1e9` enforces the 1e-9 bound for the three presets and a custom mixed recipe, and checks that `run_recipe(loaded)["inputs"]` matches the recipe dictionary. The existing `tests/test_recipe.py` round-trip tests also pass.

## CLI and GUI parity

Ten recipes were run through `fabsim run RECIPE.json --json` and through the GUI recipe builder `fabsim.gui.build_recipe` plus `run_gui_recipe`. The Xvfb test `test_gui_step_table_parity_with_study_over_ten_cases` repeats the same ten cases through the loaded GUI step table and compares flattened outputs.

| Case | Key output | Value | Max abs diff |
|---|---|---|---|
| preset_dry | oxidation.final_thickness_nm | 99.999225 | 0.000e+00 |
| preset_wet | oxidation.final_thickness_nm | 500.011816 | 0.000e+00 |
| preset_deck05 | drivein.junction_depth_nm | 1077.806137 | 0.000e+00 |
| dry_1000_1h_table | oxidation.final_thickness_nm | 49.120430 | 0.000e+00 |
| wet_1100_0p5h_111_table | oxidation.final_thickness_nm | 452.961613 | 0.000e+00 |
| untabulated_dry_1050_1h_arrhenius | oxidation.final_thickness_nm | 65.662043 | 0.000e+00 |
| untabulated_wet_1050_1h_111_arrhenius | oxidation.final_thickness_nm | 567.054593 | 0.000e+00 |
| multi_leg_table | oxidation.final_thickness_nm | 213.005948 | 0.000e+00 |
| multi_leg_arrhenius_untabulated | oxidation.final_thickness_nm | 227.818783 | 0.000e+00 |
| mixed_all_sections | oxidation.final_thickness_nm | 68.613368 | 0.000e+00 |

The two untabulated cases use `rate_model="arrhenius"` at 1050 C. The existing table-model rejection tests for untabulated temperatures in `tests/test_parity.py` still pass.

## Sweep benchmark

Dry preset with `rate_model="arrhenius"`, 100 evenly spaced values from 900 to 1200 C for `oxidation_temperature_c`:

```text
rows=100 times_s=[0.011405, 0.013143, 0.0145] min_s=0.011405 first_nm=25.6884 last_nm=327.9487
```

The minimum compute time is 0.011 s, below the 1 s bound asserted by `test_100_point_sweep_benchmark_under_one_second` and `tests/test_study.py::test_100_point_sweep_timing_bound`.

## Export golden diff

Two identical `fabsim sweep` runs on `wet_500nm_1100c` with `--sweep oxidation_time_h:0.2:0.5:2`:

```text
csv_diff_exit=0
timestamps 2026-12-29T16:53:11.426436Z 2026-12-29T16:53:11.575175Z
manifest_equal_apart_from_timestamp True
row_count 2 target oxidation_time_h values [0.2, 0.5]
sources 1
```

The `sweep.csv` golden content is:

```csv
oxidation.final_thickness_nm,oxidation.legs.0.A_um,oxidation.legs.0.B_um2_per_h,oxidation.legs.0.elapsed_h,oxidation.legs.0.start_thickness_nm,oxidation.legs.0.tau_h,oxidation.legs.0.temperature_c,oxidation.legs.0.thickness_nm,oxidation.legs.0.time_h,oxidation.total_time_h,oxidation.total_time_s,target,value
240.07219432608196,0.1848,0.51,0.2,0.0,0.0,1100.0,240.07219432608196,0.2,0.2,720.0,oxidation_time_h,0.2
420.95928938707243,0.1848,0.51,0.5,0.0,0.0,1100.0,420.95928938707243,0.5,0.5,1800.0,oxidation_time_h,0.5
```

`tests/test_workflow_cli.py::test_cli_sweep_export_golden_diff` checks this exact CSV and manifest equality after removing `timestamp_utc`.

Plot exports were repeated and compared byte for byte:

```text
oxidation.png: bytes=42150 sha256=9cf366dc5e5dfabd repeat_equal=True
oxidation.pdf: bytes=13473 sha256=862401a4aa3f6c99 repeat_equal=True
profile.png: bytes=47909 sha256=7cd9c47ffd9d89ce repeat_equal=True
profile.pdf: bytes=16286 sha256=a74a018d1ba2c438 repeat_equal=True
fallback_path fallback.txt lines 23
fabsim oxidation curve: dry_100nm_1000c
```

The fallback run blocked `matplotlib` imports and produced `fallback.txt` with 23 lines. `tests/test_workflow_plot.py` checks the same fallback in a subprocess and checks that importing `fabsim.plotting` does not import Matplotlib.

## Xvfb GUI checks

Command:

```text
$ xvfb-run -a uv run pytest -q tests/test_workflow_gui.py -v
9 passed in 4.40s
```

Tests cover:

- `test_step_table_is_editable_and_drives_recipe_run`: add, remove and edit oxidation rows, then compare with `run_recipe`.
- `test_explicit_predeposition_and_drivein_rows`: Deck 05 preset through the explicit predeposition and drive-in controls, junction 1077.806 nm.
- `test_save_and_load_recipe_round_trip`: save, reset, load and compare within 1e-9.
- `test_sweep_dialog_runs_in_thread_and_exports_csv`: background thread, 5 rows, progress 100, CSV and manifest export.
- `test_compare_view_of_two_recipes`: changed and identical diffs in the Compare dialog.
- `test_export_json_copy_json_and_provenance`: run JSON export, clipboard JSON, Provenance and About dialogs.
- `test_export_plots_from_gui`: PNG oxidation export and PDF profile export.
- `test_gui_step_table_parity_with_study_over_ten_cases`: 10 recipes through the GUI table.
- `test_existing_legacy_compute_still_works`: result card and legacy compute path unchanged.

The existing `tests/test_gui_quickwins.py` and `tests/test_gui.py` also pass under Xvfb.

## Not verified

- No interactive desktop session or screenshot was taken; all GUI checks ran under `xvfb-run`.
- The GUI uses export-only plots; no embedded Matplotlib canvas was added.
- Windows and macOS launchers were not run.
- The sweep dialog's progress was observed through the final 100 percent value and status text; intermediate frames were not captured as images.
- Matplotlib version differences can change PNG/PDF bytes; determinism is checked for the same installed version.
- No report, presentation, submitted docx or PDF was modified or committed. No branch merge was performed.
