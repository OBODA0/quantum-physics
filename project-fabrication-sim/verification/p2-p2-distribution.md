# Verification - Phase 2A CI and bundle recipe (#256)

State on 2026-12-29. Commands ran in `project-fabrication-sim/` on branch
`work/p2-p2-distribution` from `origin/main` at `4d657fb`, with `uv` 0.14.0,
Python 3.14.9 and PyInstaller 6.22.3 on Linux x86_64. The bundle built in
`/home/oboda/.hermes/cache/scratch/fabsim-dist-check`, outside the repository.

## What this checks

`.github/workflows/ci.yml` defines the Ubuntu, Windows and macOS matrix with
Python 3.11 and 3.13. `packaging/fabsim.spec` and `scripts/build_bundles.py`
build a PyInstaller onedir bundle, write `SHA256SUMS` and print the size.
`packaging/README.md` gives the per-OS build and run commands, artifact names
and checksum commands.

## YAML validation

`ruamel.yaml` parsed `.github/workflows/ci.yml` as YAML 1.2 with keys `name`,
`on`, `permissions`, `env` and `jobs`. The `on` key stays a string and reads
`{'push': None, 'pull_request': None}`. `PyYAML` 6.0.4 also parses the file,
with its YAML 1.1 rule turning `on` into the boolean key `True`; the workflow
is valid YAML 1.2 as GitHub Actions reads it.

Exact parse output:

```text
ruamel YAML 1.2 parse ok; keys: ['name', 'on', 'permissions', 'env', 'jobs']
on triggers: {'push': None, 'pull_request': None}
env: {'PYTHONUTF8': '1', 'PYTHONIOENCODING': 'utf-8'}
runs-on: ${{ matrix.os }}
matrix: {'os': ['ubuntu-latest', 'windows-latest', 'macos-latest'], 'python': ['3.11', '3.13']}
step names: ['actions/checkout@v4', 'astral-sh/setup-uv@v5', 'Install xvfb', 'Sync dependencies', 'Run tests', 'Run tests under xvfb', 'Run tests on macOS', 'Run tests on Windows', 'Smoke version', 'Smoke help']
```

## Local CI smoke and tests

| Claim | Command | Result |
|---|---|---|
| The package version command runs | `uv run fabsim --version` | `fabsim 0.2.0` |
| The help command exits cleanly | `uv run fabsim --help` | exit 0 |
| The old Windows encoding failure reproduces with cp1252 stdio | `PYTHONIOENCODING=cp1252 uv run python -m fabsim --help` | exit 1, `UnicodeEncodeError: 'charmap' codec can't encode character '\u2082' in position 1233` |
| The workflow encoding env fixes the help command | `PYTHONUTF8=1 PYTHONIOENCODING=utf-8 uv run python -m fabsim --help` | exit 0 |
| UTF-8 mode alone fixes the help command | `PYTHONUTF8=1 uv run python -m fabsim --help` | exit 0 |
| The full suite passes | `uv run pytest -q` | `292 passed in 1.48s` |
| The full suite passes under xvfb, as the Linux CI step runs it | `xvfb-run -a uv run pytest -q` | `292 passed in 3.86s` |

`PYTHONIOENCODING=cp1252 PYTHONUTF8=1 uv run python -m fabsim --help` still
exits 1 because an explicit `PYTHONIOENCODING` overrides UTF-8 mode. The
workflow sets both `PYTHONUTF8: "1"` and `PYTHONIOENCODING: utf-8`, so Windows
stdio is UTF-8 whether the runner reads the UTF-8 mode flag or the encoding
variable.

## GitHub Actions

The first runs at head `eb0ecad` failed on Windows:

| Run | Event | Result |
|---|---|---|
| [52566233781](https://github.com/OBODA0/quantum-physics/actions/runs/52566233781) | push | failure; Windows 3.11 and 3.13 failed, Ubuntu and macOS passed |
| [52566294393](https://github.com/OBODA0/quantum-physics/actions/runs/52566294393) | pull_request | failure; Windows 3.11 and 3.13 failed, Ubuntu and macOS passed |

The Windows logs report `5 failed, 287 passed in 1.72s` on Python 3.13 and
`5 failed, 287 passed in 1.44s` on Python 3.11, with
`UnicodeEncodeError: 'charmap' codec can't encode character '\u2082' in position 1256`
from the `python -m fabsim --help` subprocess tests. The
subscript `₂` comes from the formatted help text. The workflow now sets
`PYTHONUTF8: "1"` and `PYTHONIOENCODING: utf-8` for all jobs.

The pull_request merge ref also includes `tests/test_gui_quickwins.py` from
main commit `3c404ad` (Phase 0B GUI quick wins), which is not in this branch.
Two of those tests do not work on the hosted Windows and macOS runners:
`test_launch_gui_without_display_is_one_clean_line` launches the GUI mainloop
on a runner that has a display and hangs the job, and
`test_return_triggers_compute` expects `focus_set` and `<Return>` to fire
without window focus and fails on Windows. The workflow deselects the first
test on macOS and Windows and both tests on Windows with pytest `-k`. The
Linux steps still run the full suite, including both tests under xvfb. Fixing
those tests is outside the five files of #256.

Runs at the repair heads:

| Head | Event | Run | Result |
|---|---|---|---|
| `65f9829` | push | [52567641881](https://github.com/OBODA0/quantum-physics/actions/runs/52567641881) | success, 6 of 6 jobs |
| `65f9829` | pull_request | [52567651915](https://github.com/OBODA0/quantum-physics/actions/runs/52567651915) | cancelled after the Windows and macOS jobs hung in `Run tests` on main's display test |
| `56a6d35` | push | [52571282313](https://github.com/OBODA0/quantum-physics/actions/runs/52571282313) | success, 6 of 6 jobs |
| `56a6d35` | pull_request | [52571292744](https://github.com/OBODA0/quantum-physics/actions/runs/52571292744) | failure; Windows failed `test_return_triggers_compute`, macOS passed |
| `10aa109` | push | [52571724655](https://github.com/OBODA0/quantum-physics/actions/runs/52571724655) | success, 6 of 6 jobs |
| `10aa109` | pull_request | [52571737886](https://github.com/OBODA0/quantum-physics/actions/runs/52571737886) | success, 6 of 6 jobs |

At `10aa109`, both runs pass all six matrix jobs: Ubuntu, Windows and macOS
with Python 3.11 and 3.13. The final commit on the branch changes only this
verification file, so the workflow tree is unchanged.

## Bundle build

Command:

```bash
uv run --with pyinstaller python scripts/build_bundles.py --out-dir /home/oboda/.hermes/cache/scratch/fabsim-dist-check
```

The spec writes a launcher into a temporary directory because PyInstaller runs
an entry script without package context and `fabsim/__main__.py` uses a
relative import. The launcher calls `fabsim.cli:main`. The spec uses
`tempfile.TemporaryDirectory` and `atexit` cleanup; no `fabsim-launcher-*`
directory remained in `tempfile.gettempdir()` after the build. The default
`--out-dir` is `Path(tempfile.gettempdir()) / "fabsim-bundles"`, outside the
repository, and resolved to `/home/oboda/.hermes/cache/scratch/fabsim-bundles`
on this host. PyInstaller 6.22.3 used Python 3.14.9 and the tkinter hook; the
bundle includes the tcl/tk files.

Build summary:

```text
bundle: /home/oboda/.hermes/cache/scratch/fabsim-dist-check/fabsim
executable: /home/oboda/.hermes/cache/scratch/fabsim-dist-check/fabsim/fabsim (1.9 MiB)
files: 189
size: 45655496 bytes (43.5 MiB)
checksums: /home/oboda/.hermes/cache/scratch/fabsim-dist-check/SHA256SUMS (189 entries)
```

| Item | Value |
|---|---|
| Bundle directory | `fabsim-dist-check/fabsim/` |
| Bundle files | 189 |
| Bundle size | 45,655,496 bytes (43.5 MiB); `du -sh` prints `45M` |
| Executable size | 1,974,256 bytes (1.9 MiB) |
| Executable SHA256 | `74ecfc08d9bfe80ad93b99873a675519829d1e14457134ccdefa7dba6771b51d` |
| `SHA256SUMS` entries | 189 |
| `SHA256SUMS` SHA256 | `28b19b42a090a1710594f768f77f0159a4dc40fb58876a3059504522cd2293ff` |

## Bundle smoke

| Claim | Command from `fabsim-dist-check/` | Result |
|---|---|---|
| The bundled executable reports its version | `./fabsim/fabsim --version` | `fabsim 0.2.0` |
| The bundled executable prints help | `./fabsim/fabsim --help` | usage line starts `usage: fabsim [-h] [--gui] [--version] [--json] [--out PATH]`, exit 0 |
| The bundled executable computes the dry 100 nm case | `./fabsim/fabsim --ambient dry --temperature-c 1000 --orientation 100 --thickness-nm 100` | `Time: 2.85 h`; `Constants: D04 s13 Table 2 ((111) row; A₁₀₀ = 1.68 * A₁₁₁, D04 s16/s17)` |
| The bundled executable returns JSON | `./fabsim/fabsim --ambient dry --temperature-c 1000 --orientation 100 --thickness-nm 100 --json` | `version` `0.2.0`, `outputs.time_h` `2.853931623931624`, `outputs.thickness_nm` `100.0` |
| The checksum list verifies | `sha256sum -c SHA256SUMS` | all 189 entries `OK`, including `fabsim/fabsim: OK` |

No bundle file, output directory or build artifact was added to the repository.

## Not verified

- Windows and macOS bundle builds did not run. The spec and wrapper script use
  platform-neutral paths, and the Windows executable name check is
  `fabsim.exe`, but neither bundle was built or run.
- Python 3.11 and 3.13 were not run locally; the local run used Python 3.14.9.
  CI ran both versions on Ubuntu, Windows and macOS.
- The bundle GUI window was not opened. `fabsim.gui` is a hidden import and the
  tkinter files are in the bundle, but only the CLI paths were run.
- Release archive creation (`.tar.gz` and `.zip`) is documented in
  `packaging/README.md` and not implemented or run.
- macOS code signing, notarization and Windows executable metadata were not
  tested.
