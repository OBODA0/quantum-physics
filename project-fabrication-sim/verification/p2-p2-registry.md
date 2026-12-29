# Phase 2B model/constants registry, plugin seam and API docs (#258)

State on 2026-12-29. Worktree `/home/oboda/.hermes/cache/scratch/w258`, branch `work/p2-p2-registry` from `origin/main` at `de679ad` (claim commit on top of `07b4780`, Phase 1B workflow). Python 3.14.9, pytest 9.2.0, `uv`. No kernel file, report file, presentation file, `pyproject.toml`, `uv.lock`, `README.md`, existing test or `gui.py` changed. No PDFs.

## Test runs

From `project-fabrication-sim/`:

```text
$ uv run pytest -q
334 passed, 26 skipped in 7.76s

$ xvfb-run -a uv run pytest -q
360 passed in 13.49s
```

The 26 skipped tests are the Tk GUI tests, which skip cleanly without a display. The Xvfb run executes all 360 tests. The baseline on `07b4780` was `319 passed, 26 skipped` headless and `345 passed` under Xvfb. This branch adds 15 tests in two new files:

- `tests/test_registry.py`: 12 tests for registry completeness, kernel golden values, CLI `models` / `constants --json`, validation and the example plugin.
- `tests/test_api_docs.py`: 3 tests for the docs sections, execution of all 7 Python snippets and the package-root exports.

## Registry summary

`fabsim.registry` holds 7 models, 71 constants and 7 citation keys. The constant values are read from `fabsim.oxidation.RATE_TABLE`, `fabsim.oxidation.ARRHENIUS_TABLE`, `fabsim.diffusion.DIFFUSIVITY_TABLE` and the remaining rows of `project-fabrication-sim/constants.md`.

| Model | Implemented | Constants linked | Citation keys |
|---|---:|---:|---|
| `deal_grove_table` | yes | 33 | DECK04, DG65, PLUMMER |
| `deal_grove_arrhenius` | yes | 16 | DECK04, PLUMMER, DECK05 |
| `diffusivity_arrhenius` | yes | 9 | DECK05, PLUMMER, FAIR81 |
| `predeposition_erfc` | yes | 9 | DECK05, PLUMMER |
| `drivein_gaussian` | yes | 9 | DECK05, PLUMMER |
| `thermal_budget` | yes | 9 | DECK05, PLUMMER |
| `solid_solubility_reference` | no | 11 | PLUMMER, DECK05 |

| Constant group | Count | Source in `constants.md` |
|---|---:|---|
| Universal (`k`, `T0`, SI `k_B`) | 3 | section 1.1 |
| Deal-Grove Arrhenius dry and wet | 8 | section 1.2, D04 s16 Table 6.2 |
| Deal-Grove Arrhenius wet O2 alternative | 4 | section 1.2, marked not implemented |
| Deal-Grove table rows (`A111`, `B`, `tau`) | 28 | sections 1.2 and 3.2, D04 s13 Tables 1-2 |
| Orientation factors and silicon-consumption fractions | 5 | section 1.2, includes 110 factor 1.45 marked not implemented |
| Dopant diffusivity `D0` and `Ea` for B, P, As | 6 | section 1.3, D05 s20 and Plummer Table 7.3 |
| Intrinsic carrier reference `C < n_i` | 1 | section 1.3, value null because no numeric `n_i` is sourced |
| Solid solubility `C_s` table values | 11 | section 1.3, Plummer Fig. 7.4 |
| Oxide properties for report prose | 5 | section 1.4, marked not implemented |
| **Total** | **71** | |

Twelve constants are marked `implemented=False`: the 4 wet O2 rows, the 1.45 (110) orientation factor, the SI form of `k_B`, the `n_i` reference, the 5 oxide prose properties, and the `solid_solubility_reference` model is marked not implemented as a model. The registry exposes the tabulated 110 factor and notes that `lookup_constants` accepts only `100` and `111`.

## Result-unchanged check

`fabsim/oxidation.py`, `fabsim/diffusion.py` and `fabsim/drivein.py` are unchanged against `origin/main`. `tests/test_registry.py::test_kernel_results_unchanged_to_1e_12` checks the existing kernel outputs to `rel=1e-12, abs=0.0`:

| Kernel path | Golden value |
|---|---:|
| dry 100 nm at 1000 C on (100), table | 2.853931623931624 h |
| wet 500 nm at 1100 C on (100), table | 0.6713725490196077 h |
| dry 1050 C 1 h on (100), Arrhenius | 0.06566204286633122 um |
| wet 1050 C 1 h on (111), Arrhenius | 0.5670545931603274 um |
| wet 920 C 1 h then dry 1000 C 1 h, (100) | 0.2130059481324096 um |
| B diffusivity at 900 C and 1100 C | 9.308355844597517e-16 and 1.439343059904154e-13 cm^2/s |
| Deck 05 boron predeposition `Q` | 109625232006219.94 cm^-2 |
| Deck 05 boron predeposition junction | 4.178694870247519e-06 cm |
| Deck 05 boron drive-in junction | 0.0001077806136875145 cm |
| Deck 05 boron thermal-budget length | 2.2775469323730108e-05 cm |

`tests/test_registry.py::test_registry_values_match_kernel_tables` also checks every registry value against the kernel tables directly. The two suites pass:

```text
$ uv run pytest -q tests/test_registry.py::test_kernel_results_unchanged_to_1e_12 \
    tests/test_registry.py::test_registry_completeness_against_constants_md \
    tests/test_api_docs.py -v
5 passed in 0.12s
```

## Snippet test output

`tests/test_api_docs.py::test_api_doc_python_snippets_execute` extracts every fenced `python` block in `docs/api.md` and executes it in a fresh namespace. All 7 blocks ran with no exception. Their output:

```text
python_blocks 7
--- block 1 ---
0.2.0 7 71
--- block 2 ---
0.2772 um, tau 0.37 h, time 2.8539 h
0.213006 um after 2 h
--- block 3 ---
D=9.308e-16 cm^2/s, Q=1.096e+14 cm^-2
predep x_j=41.8 nm
drive-in x_j=1077.8 nm
budget sqrt(Dt)=227.8 nm
--- block 4 ---
500.0118 nm, 2 sweep rows, csv exists True
--- block 5 ---
identical=True final=99.9992 nm
json exists True, text lines 13
--- block 6 ---
7 DECK04 1.68 dimensionless
['assumptions', 'citation_keys', 'constants', 'equation', 'implemented', 'name', 'source', 'title', 'units', 'validity'] 71
--- block 7 ---
EXAMPLE 1.5
```

## CLI and plugin checks

```text
$ uv run fabsim models --json
keys ['entry_point_group', 'models', 'plugins', 'schema_version'], 7 models

$ uv run fabsim constants --json
keys ['citations', 'constants', 'entry_point_group', 'plugins', 'schema_version'], 71 constants, 7 citations
```

`tests/test_registry.py::test_example_plugin_entry_point_not_installed_globally` writes two temporary plugin modules and a `.dist-info` directory under `tmp_path`, prepends that path to `sys.path` for the test only, and loads entry points in the `fabsim.models` group. One entry point targets a callable `register(registry)` and one targets a module with a `register` attribute. The test checks `plugins == ["example", "example_module"]`, the added model and constant metadata, the CLI JSON views, and that both plugins disappear once the temporary path leaves `sys.path`. Nothing is installed globally.

## Honest notes

- The kernels were not rewritten to read their constants through the registry. The registry reads the kernel tables instead, which the issue allows as the "expose registry views without changing existing signatures" option. This keeps every kernel signature and result byte-identical and avoids a circular import.
- The `references.md` keys `PLUMMER`, `DG65`, `DECK04`, `DECK05`, `ICW4` and `FAIR81` are copied into `CITATIONS`. `constants.md` uses the short source keys `D04`, `D05`, `P` and `ICW4`; the registry source strings keep those short keys and the citation keys use the `references.md` names. `SI_DEF` is an internal citation for the exact SI `k_B` value and is not a report reference.
- `n_i` has no numeric value in `constants.md` or `references.md`, so `diffusion_intrinsic_carrier_reference` carries `value: null`, units `cm^-3` and `implemented: false`. No number was invented.
- The `C_s` table is exposed as constants and a reference model only. No solid-solubility lookup function was added, and the unsourced As points below 1100 C are absent rather than extrapolated.
- The plugin test uses a hand-built `.dist-info` directory on `sys.path`, not a built wheel installed by pip. It proves entry point discovery and registration, not packaging through a build backend.
- `fabsim models` and `fabsim constants` are routed through the existing workflow subparser in `fabsim/cli.py`; the older single-oxidation argument parser is unchanged.
- No report, presentation, submitted document or PDF was changed. `report/report-submitted.docx` was not touched.
