# Verification - Phase 2A CI and bundle recipe (#256)

State on 2026-12-29. Commands ran in `project-fabrication-sim/` on branch
`work/p2-p2-distribution` from `origin/main` at `4d657fb`, with `uv` 0.14.0,
Python 3.14.9 and PyInstaller 6.22.3 on Linux x86_64. The bundle built in
`/home/oboda/.hermes/cache/scratch/fabsim-dist`, outside the repository.

## What this checks

`.github/workflows/ci.yml` defines the Ubuntu, Windows and macOS matrix with
Python 3.11 and 3.13. `packaging/fabsim.spec` and `scripts/build_bundles.py`
build a PyInstaller onedir bundle, write `SHA256SUMS` and print the size.
`packaging/README.md` gives the per-OS build and run commands, artifact names
and checksum commands.

## YAML validation

`ruamel.yaml` parsed `.github/workflows/ci.yml` as YAML 1.2 with keys `name`,
`on`, `permissions` and `jobs`. The `on` key stays a string and reads
`{'push': None, 'pull_request': None}`. `PyYAML` 6.0.4 also parses the file,
with its YAML 1.1 rule turning `on` into the boolean key `True`; the workflow
is valid YAML 1.2 as GitHub Actions reads it.

Exact parse output:

```text
ruamel YAML 1.2 parse ok; keys: ['name', 'on', 'permissions', 'jobs']
on triggers: {'push': None, 'pull_request': None}
runs-on: ${{ matrix.os }}
matrix: {'os': ['ubuntu-latest', 'windows-latest', 'macos-latest'], 'python': ['3.11', '3.13']}
step names: ['actions/checkout@v4', 'astral-sh/setup-uv@v5', 'Install xvfb', 'Sync dependencies', 'Run tests', 'Run tests under xvfb', 'Smoke version', 'Smoke help']
```

## Local CI smoke and tests

| Claim | Command | Result |
|---|---|---|
| The package version command runs | `uv run fabsim --version` | `fabsim 0.2.0` |
| The help command exits cleanly | `uv run fabsim --help` | exit 0 |
| The full suite passes | `uv run pytest -q` | `292 passed in 1.42s` |
| The full suite passes under xvfb, as the Linux CI step runs it | `xvfb-run -a uv run pytest -q` | `292 passed in 1.46s` |

## Bundle build

Command:

```bash
uv run --with pyinstaller python scripts/build_bundles.py --out-dir /home/oboda/.hermes/cache/scratch/fabsim-dist
```

The spec writes a launcher into a temporary directory because PyInstaller runs
an entry script without package context and `fabsim/__main__.py` uses a
relative import. The launcher calls `fabsim.cli:main`. PyInstaller 6.22.3 used
Python 3.14.9 and the tkinter hook; the bundle includes the tcl/tk files.

Build summary:

```text
bundle: /home/oboda/.hermes/cache/scratch/fabsim-dist/fabsim
executable: /home/oboda/.hermes/cache/scratch/fabsim-dist/fabsim/fabsim (1.9 MiB)
files: 189
size: 45655496 bytes (43.5 MiB)
checksums: /home/oboda/.hermes/cache/scratch/fabsim-dist/SHA256SUMS (189 entries)
```

| Item | Value |
|---|---|
| Bundle directory | `fabsim-dist/fabsim/` |
| Bundle files | 189 |
| Bundle size | 45,655,496 bytes (43.5 MiB); `du -sh` prints `45M` |
| Executable size | 1,974,256 bytes (1.9 MiB) |
| Executable SHA256 | `74ecfc08d9bfe80ad93b99873a675519829d1e14457134ccdefa7dba6771b51d` |
| `SHA256SUMS` entries | 189 |
| `SHA256SUMS` SHA256 | `d8593af897aefc01375bcf9fb3c14b9a3d2de891863718455e44a82f22819354` |

## Bundle smoke

| Claim | Command from `fabsim-dist/` | Result |
|---|---|---|
| The bundled executable reports its version | `./fabsim/fabsim --version` | `fabsim 0.2.0` |
| The bundled executable prints help | `./fabsim/fabsim --help` | usage line starts `usage: fabsim [-h] [--gui] [--version] [--json] [--out PATH]`, exit 0 |
| The bundled executable computes the dry 100 nm case | `./fabsim/fabsim --ambient dry --temperature-c 1000 --orientation 100 --thickness-nm 100` | `Time: 2.85 h`; `Constants: D04 s13 Table 2 ((111) row; A₁₀₀ = 1.68 * A₁₁₁, D04 s16/s17)` |
| The bundled executable returns JSON | `./fabsim/fabsim --ambient dry --temperature-c 1000 --orientation 100 --thickness-nm 100 --json` | `version` `0.2.0`, `outputs.time_h` `2.853931623931624`, `outputs.thickness_nm` `100.0` |
| The checksum list verifies | `sha256sum -c SHA256SUMS` | all 189 entries `OK`, including `fabsim/fabsim: OK` |

No bundle file, `dist/` directory or build artifact was added to the repository.

## Not verified

- Windows and macOS bundle builds did not run. The spec and wrapper script use
  platform-neutral paths, and the Windows executable name check is
  `fabsim.exe`, but neither bundle was built or run.
- No GitHub Actions run has executed `.github/workflows/ci.yml` yet. The
  matrix, `astral-sh/setup-uv@v5`, xvfb install and Windows/macOS steps were
  checked by YAML parse and local Linux smoke only.
- Python 3.11 and 3.13 were not run locally; the local run used Python 3.14.9.
- The bundle GUI window was not opened. `fabsim.gui` is a hidden import and the
  tkinter files are in the bundle, but only the CLI paths were run.
- Release archive creation (`.tar.gz` and `.zip`) is documented in
  `packaging/README.md` and not implemented or run.
- macOS code signing, notarization and Windows executable metadata were not
  tested.
