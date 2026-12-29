# fabsim Phase 0A foundation (#249)

State on 2026-12-29. Commands ran in `project-fabrication-sim/` on branch
`work/p2-p0-foundation`, in a scratch worktree at
`/home/oboda/.hermes/cache/scratch/w249`, with `uv 0.14.0` and Python 3.14.9.
No physics constant or equation changed. `report/report-submitted.docx` was
not touched.

## What this checks

- `fabsim.__version__` and the pyproject version are both `0.2.0`.
- `fabsim/__init__.py` exports the oxidation, diffusion and drive-in kernels.
- Typography and report formatting live in pure `fabsim/format.py`, and
  `fabsim/cli.py` does not import `fabsim.gui`.
- The CLI has `--version`, `--json` and `--out`, and the text output without
  those flags is unchanged.
- CLI and GUI rate-model behavior match for tabulated and untabulated
  temperatures.
- Packaging has a build backend, `fabsim` and `fabsim-gui` entry points, and a
  `report` optional dependency group.
- `constants.md` and `references.md` on this branch match the research
  branches byte for byte.

## Tests

Command:

```bash
uv run pytest -q
```

Exact output:

```text
245 passed in 1.29s
```

The 220 pre-existing tests still pass. One GUI test changed on purpose: the
old fallback to Arrhenius at 1050 C became two tests, one for the table model
rejecting 1050 C and one for the Arrhenius model computing it. New tests cover
the format module, CLI flags, packaging metadata and CLI/GUI parity.

## Version

Command:

```bash
uv run fabsim --version
```

Exact output:

```text
fabsim 0.2.0
```

`uv run python -m fabsim --version` prints the same line.

## JSON output

Command:

```bash
uv run fabsim --ambient dry --temperature-c 1000 --orientation 100 \
  --thickness-nm 100 --json
```

Top-level keys and values printed by a JSON parser:

```text
['version', 'timestamp_utc', 'mode', 'model', 'rate_model', 'inputs', 'outputs']
['ambient', 'temperature_c', 'orientation', 'rate_model', 'initial_oxide_nm', 'thickness_nm', 'time_h']
['B_um2_per_h', 'A_um', 'tau_h', 'source', 'time_h', 'thickness_nm']
0.2.0 single_oxidation table 2.853931623931624 2026-12-29T16:17:07Z
```

The same payload is built for `sequence` mode with per-step results and for
`dopant` mode with `predeposition`, `drivein` and `thermal_budget` blocks.
`tests/test_cli.py` checks all three modes.

## `--out` file and text output

Command:

```bash
uv run fabsim --ambient dry --temperature-c 1000 --orientation 100 \
  --thickness-nm 100 --json --out /home/oboda/.hermes/cache/scratch/w249-out.json \
  > /home/oboda/.hermes/cache/scratch/w249-stdout.json
diff -u /home/oboda/.hermes/cache/scratch/w249-stdout.json \
  /home/oboda/.hermes/cache/scratch/w249-out.json
echo "diff_exit=$?"
```

Exact output:

```text
diff_exit=0
```

The output file had a parent directory that did not exist, and the command
created it. `--out` without `--json` still prints the normal text output.
The same dry 100 nm case without new flags printed:

```text
Deal-Grove oxidation (single step)
Ambient: dry O₂
Temperature: 1000 °C
Orientation: (100)
Target thickness: 100 nm
B: 0.0117 µm²/h
A: 0.2772 µm
τ: 0.37 h
Constants: D04 s13 Table 2 ((111) row; A₁₀₀ = 1.68 * A₁₁₁, D04 s16/s17)
Time: 2.85 h
```

## CLI and GUI rate-model parity

Command:

```bash
uv run pytest -q tests/test_parity.py -v
```

Result:

```text
tests/test_parity.py ..........                                          [100%]
============================== 10 passed in 0.09s ==============================
```

Matrix covered by the 10 tests:

| Case | Model | CLI | GUI |
|---|---|---|---|
| dry 1000 C, (100), tabulated | table | computes 49.1 nm, table source | same thickness and source |
| wet 1100 C, (111), tabulated | table | computes, table source | same thickness and source |
| dry 1050 C, (100), untabulated | arrhenius | computes | same thickness and source |
| wet 1050 C, (111), untabulated | arrhenius | computes | same thickness and source |
| dry 1050 C, (100), untabulated | table | exit 2, error names 1050 and suggests arrhenius | ValueError names 1050 and suggests arrhenius |
| wet 1050 C, (111), untabulated | table | exit 2, error names 1050 and suggests arrhenius | ValueError names 1050 and suggests arrhenius |
| sequence dry 1000 1; wet 920 1, (100) | table | computes final thickness | same final thickness |
| sequence wet 920 1; dry 1000 1, (111) | table | computes final thickness | same final thickness |
| sequence dry 1050 1; wet 920 1, (100) | arrhenius | computes final thickness | same final thickness |
| sequence dry 1050 1; wet 920 1, (100) | table | exit 2, error names 1050 and suggests arrhenius | ValueError names 1050 and suggests arrhenius |

Single-step CLI and GUI thickness values agree to `rel=1e-12`. The GUI now
takes `GuiInputs.rate_model` (default `table`) and no longer falls back to
Arrhenius by itself. Both paths share the same error suffix: `choose rate
model 'arrhenius' or a tabulated temperature`.

## Entry points and build

Commands:

```bash
uv build
ls -l dist/
```

Exact output:

```text
Successfully built dist/fabrication_simulator-0.2.0.tar.gz
Successfully built dist/fabrication_simulator-0.2.0-py3-none-any.whl
```

Clean virtual environment check in `/home/oboda/.hermes/cache/scratch/w249-venv`:

```bash
uv venv /home/oboda/.hermes/cache/scratch/w249-venv
uv pip install --python /home/oboda/.hermes/cache/scratch/w249-venv/bin/python \
  dist/fabrication_simulator-0.2.0-py3-none-any.whl
/home/oboda/.hermes/cache/scratch/w249-venv/bin/fabsim --version
ls /home/oboda/.hermes/cache/scratch/w249-venv/bin/fabsim*
/home/oboda/.hermes/cache/scratch/w249-venv/bin/fabsim --ambient dry \
  --temperature-c 1000 --orientation 100 --thickness-nm 100 | tail -1
```

Exact output:

```text
fabsim 0.2.0
/home/oboda/.hermes/cache/scratch/w249-venv/bin/fabsim
/home/oboda/.hermes/cache/scratch/w249-venv/bin/fabsim-gui
Time: 2.85 h
```

The wheel installed 12 packages with numpy and matplotlib. The report packages
were not installed because they are in the `report` extra. `dist/` and the
scratch virtual environment were deleted after this check, so no wheel is
committed.

## Constants and references copies

Commands:

```bash
sha256sum constants.md references.md
git show origin/research/p2-constants:project-fabrication-sim/constants.md | sha256sum
git show origin/research/p2-references:project-fabrication-sim/references.md | sha256sum
```

Exact output:

```text
51d8ec875df1d19d6b6fc521f9a10726dde116dc7cecca3d75031ee36530321b  constants.md
7cee483fc29a4817c4cd4c6117d8fb6c9ce40bd84f4e5837544c9bb9747589e5  references.md
51d8ec875df1d19d6b6fc521f9a10726dde116dc7cecca3d75031ee36530321b  -
7cee483fc29a4817c4cd4c6117d8fb6c9ce40bd84f4e5837544c9bb9747589e5  -
```

Both hashes match the source branches.

## Not verified

- The Tkinter window was not opened because this host has no display. The
  `fabsim-gui` script exists in the installed wheel and points to
  `fabsim.gui:main`, and `fabsim.gui.main` is covered by a callable test.
- `fabsim-gui` with no display was not exercised in this ticket. The study
  notes that `tk.Tk()` still raises a Tcl traceback without a display; the GUI
  error handling belongs to the Phase 0 GUI ticket.
- `uv sync --extra report` was not run and the report build scripts were not
  run. The lockfile resolves the `report` extra, and the packaging test checks
  that `python-docx`, `pypdf` and `python-pptx` moved out of runtime
  dependencies.
- Windows and macOS launchers and fonts were not tested.
