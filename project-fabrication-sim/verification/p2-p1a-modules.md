# Phase 1A recipe and study modules (#253)

Ticket #253 adds `fabsim/recipe.py` and `fabsim/study.py` as pure modules over the existing oxidation, diffusion and drive-in kernels. No existing kernel, CLI, GUI, packaging or report file changed. The worktree was `/home/oboda/.hermes/cache/scratch/w253` on branch `work/p2-p1-recipe-study` from `origin/main` at `189efbf` (the claim commit), then rebased onto `origin/main` at `15999de` after #250 merged, with `uv` and Python 3.14.9.

## Commands and outputs

Run from `project-fabrication-sim/` on the rebased head (`origin/main` `15999de`, which includes #250):

```text
$ uv run pytest -q
........................................................................ [ 24%]
........................................................................ [ 49%]
........................................................................ [ 73%]
........................................................................ [ 98%]
....                                                                     [100%]
292 passed in 1.54s

$ uv run pytest -q tests/test_recipe.py tests/test_study.py
...............................................                          [100%]
47 passed in 0.12s
```

`origin/main` at `15999de` has 245 passed before this branch. The new tests add 47, for 292 total. The full-suite run includes every existing test file unchanged.

Before #250 merged, the same branch was also run on `origin/main` at `189efbf` with the 220-test base: `uv run pytest -q` gave `267 passed in 1.07s` and the two new test files gave `47 passed in 0.13s`. The new modules do not import `fabsim.format` or any #250-only module, so they pass on both bases.

## Preset values and sources

The three recipes in `fabsim.recipe.presets()` use inputs already recorded in the repository. `run_recipe` produced the tool values below.

| Preset | Inputs and source | Tool output | Hand-check or report value |
|---|---|---|---|
| `dry_100nm_1000c` | dry, 1000 C, 2.8539 h, (100), table model. constants.md section 4.1 on `research/p2-constants`; `tests/test_handcheck_oxidation.py:24-65`; `report/tables/table_handcheck.md` row 1 | final oxide 99.999225 nm, time 2.8539 h, source `D04 s13 Table 2 ((111) row; A_100 = 1.68 * A_111, D04 s16/s17)` | analytic 100 nm at 2.8539 h (2.85 h quoted); report tool value 2.854 h |
| `wet_500nm_1100c` | wet, 1100 C, 0.6714 h, (100), table model. constants.md section 4.2; `tests/test_handcheck_oxidation.py:68-109`; `report/tables/table_handcheck.md` row 2 | final oxide 500.011816 nm, time 0.6714 h, source `D04 s13 Table 1 ((111) row; A_100 = 1.68 * A_111, D04 s16/s17)` | analytic 500 nm at 0.6714 h (0.67 h quoted); report tool value 0.6714 h |
| `deck05_boron` | B predep 900 C / 600 s, C_s = 1.3e20 cm^-3; drive-in 1100 C / 3600 s; C_B = 1e16 cm^-3. constants.md sections 4.7-4.9; `tests/test_handcheck_diffusion.py:53-120`; `report/tables/table_handcheck.md` rows 3-6; `report/tables/table_parameters.md` Deck 05 rows | predep D 9.308356e-16 cm^2/s, Q 1.096252320e14 cm^-2, x_j 41.786949 nm; drive-in D 1.439343e-13 cm^2/s, C(0,t) 2.717078e18 cm^-3, x_j 1.077806 um; thermal budget sqrt((Dt)_eff) 227.754693 nm | analytic 41.8 nm, 1.1e14 cm^-2, 1.076 um, 227 nm; report tool values 41.79 nm, 1.096e14 cm^-2, 1.078 um, 227.8 nm |

The input values match the preset assertions in `tests/test_recipe.py::test_presets_match_sourced_handcheck_inputs`. The output checks are in `tests/test_study.py::test_run_recipe_dry_preset_matches_handcheck`, `test_run_recipe_wet_preset_matches_handcheck` and `test_run_recipe_deck05_preset_matches_handcheck_and_report`. The preset docstring names constants.md sections 4.1, 4.2 and 4.7-4.9, and the module docstring names the same sources plus the report tables.

## JSON round-trip

Each preset was saved with `Recipe.save`, loaded with `Recipe.load`, and compared with `Recipe.to_dict` by the largest absolute numeric difference over the whole tree:

```text
dry_100nm_1000c: max_numeric_diff=0.000e+00 equal=True
wet_500nm_1100c: max_numeric_diff=0.000e+00 equal=True
deck05_boron: max_numeric_diff=0.000e+00 equal=True
```

`tests/test_recipe.py::test_roundtrip_dict_and_json_files` enforces a 1e-9 bound and also checks that two saves produce identical JSON text. Unknown keys at the recipe, oxidation leg, predeposition and drive-in levels raise `ValueError` naming the key and location; unsupported `schema_version` values and missing required keys also raise `ValueError`.

## 100-point sweep timing

The timing run used the dry preset with `rate_model="arrhenius"` and swept `oxidation_temperature_c` over 100 evenly spaced values from 900 to 1200 C:

```text
rows=100 times_s=[0.014226, 0.011306, 0.010716] min_s=0.010716
first_nm=25.6884 last_nm=327.9487
```

`tests/test_study.py::test_100_point_sweep_timing_bound` asserts 100 rows, a monotonic thickness series and an elapsed time below 1.0 s. The measured compute time is about 0.011 s.

## CSV samples

`write_csv` sorts the union of row keys, uses LF line endings and produces identical text from dictionaries with different insertion orders. The golden sample is:

```csv
a,b,value
x,2.0,1.5
y,3.0,2.5
```

A default sweep CSV for `wet_500nm_1100c` over `oxidation_time_h` values 0.2 and 0.5 is:

```csv
oxidation.final_thickness_nm,oxidation.legs.0.A_um,oxidation.legs.0.B_um2_per_h,oxidation.legs.0.elapsed_h,oxidation.legs.0.start_thickness_nm,oxidation.legs.0.tau_h,oxidation.legs.0.temperature_c,oxidation.legs.0.thickness_nm,oxidation.legs.0.time_h,oxidation.total_time_h,oxidation.total_time_s,target,value
240.07219432608196,0.1848,0.51,0.2,0.0,0.0,1100.0,240.07219432608196,0.2,0.2,720.0,oxidation_time_h,0.2
420.95928938707243,0.1848,0.51,0.5,0.0,0.0,1100.0,420.95928938707243,0.5,0.5,1800.0,oxidation_time_h,0.5
```

`tests/test_study.py::test_write_csv_golden_and_deterministic` and `test_write_csv_sweep_rows_and_validation` check both samples and the deterministic rewrite.

## Compare sample

`compare(run_recipe(wet_0.6714h), run_recipe(wet_0.8h))` returned:

```text
identical False
changed ['oxidation.final_thickness_nm', 'oxidation.legs.0.elapsed_h', 'oxidation.legs.0.thickness_nm', 'oxidation.legs.0.time_h', 'oxidation.total_time_h', 'oxidation.total_time_s']
entry_final_nm {"a": 500.01181622246526, "b": 552.9973659692143, "diff": 52.985549746749086, "relative_diff": 0.10596859519650782}
max_abs_diff 462.96000000000004
same_identical True same_max_abs_diff 0.0
```

The `diff` field is b minus a; `relative_diff` is `diff / abs(a)`. `tests/test_study.py::test_compare_numeric_and_relative_diffs` checks these values, identical runs with different timestamps, and a comparison across recipes with different output sections.

## Not verified

- CLI and GUI wiring for recipes, presets, sweep and compare is Phase 1 CLI and GUI work; this ticket was restricted to the two new pure modules, their tests and this evidence file.
- No Matplotlib, plot or PDF export was added or tested.
- `VERSION` imports `fabsim.__version__` when present. The rebased base `15999de` exposes `0.2.0`; on the earlier `189efbf` base without `__version__` the same code used the documented `0.1.0` fallback.
- The table rate model only supports the tabulated temperatures in the existing kernel. A sweep across untabulated temperatures must use `rate_model="arrhenius"`, which the existing kernel limits to 700-1200 C.
- A recipe with a predeposition and no `surface_cm3` validates and reports `dose_cm2` and `junction_depth_nm` as `None`; validation rejects a drive-in without a predeposition surface concentration because the inherited dose is unavailable.
- Sweep rows are written to CSV only; no JSON manifest or provenance bundle is written in this ticket.
- No report, presentation, PDF or submitted document was changed.
