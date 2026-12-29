# Packaging the fabsim bundle

`packaging/fabsim.spec` builds a PyInstaller onedir bundle for `fabsim`.
`scripts/build_bundles.py` runs PyInstaller, writes `SHA256SUMS` and prints the bundle size.
The bundle runs without a Python installation on the target machine.

## What the bundle contains

PyInstaller builds a console executable from a generated launcher that calls `fabsim.cli:main`.
`fabsim` uses only the Python standard library, so the bundle contains the Python runtime and the
`fabsim` modules. `fabsim.gui` is a hidden import. The GUI works when the build Python has Tkinter
and reports the normal CLI error when it does not. The spec excludes `numpy`, `matplotlib`, `pytest`
and `PIL`.

The spec writes the launcher to a temporary directory at build time because `fabsim/__main__.py`
uses a relative import and PyInstaller runs an entry script without package context. The spec
removes that directory when the build process exits.

## Prerequisites

- Python 3.11 or newer with Tk support if the GUI is needed.
- `uv` or `pip` to fetch PyInstaller.
- Build on the target operating system and architecture. PyInstaller does not cross-compile.

## Build

Run from `project-fabrication-sim/`.

Linux and macOS:

```bash
uv run --with pyinstaller python scripts/build_bundles.py --out-dir /tmp/fabsim-dist
```

Windows PowerShell:

```powershell
uv run --with pyinstaller python scripts\build_bundles.py --out-dir $env:TEMP\fabsim-dist
```

Options:

- `--out-dir PATH` sets the output directory. The default is `<tempdir>/fabsim-bundles`, outside the repository.
- `--work-dir PATH` sets the PyInstaller work directory.
- `--keep-work` keeps the temporary work directory when `--work-dir` is not given.

Do not commit the output directory, the work directory or any bundle file. The default output
directory is outside the repository.

## Output and artifact naming

```text
<out-dir>/
  fabsim/
    fabsim            Linux and macOS executable
    fabsim.exe        Windows executable
    _internal/        PyInstaller runtime and libraries
  SHA256SUMS
```

Name a release archive from `fabsim.__version__` (currently `0.2.0`), the operating system and the
architecture:

- `fabsim-0.2.0-linux-x86_64.tar.gz`
- `fabsim-0.2.0-macos-arm64.tar.gz`
- `fabsim-0.2.0-windows-x86_64.zip`

Put the `fabsim/` directory and `SHA256SUMS` in the archive together.

## Run

Linux and macOS:

```bash
./<out-dir>/fabsim/fabsim --version
./<out-dir>/fabsim/fabsim --help
./<out-dir>/fabsim/fabsim --ambient dry --temperature-c 1000 --orientation 100 --thickness-nm 100
./<out-dir>/fabsim/fabsim --ambient dry --temperature-c 1000 --orientation 100 --thickness-nm 100 --json
./<out-dir>/fabsim/fabsim --gui
```

Windows:

```powershell
& "<out-dir>\fabsim\fabsim.exe" --version
& "<out-dir>\fabsim\fabsim.exe" --help
& "<out-dir>\fabsim\fabsim.exe" --ambient dry --temperature-c 1000 --orientation 100 --thickness-nm 100
```

## Checksums

`build_bundles.py` writes one line per bundle file to `<out-dir>/SHA256SUMS` in `sha256sum`
format. Paths are relative to `<out-dir>`.

Verify from `<out-dir>`:

```bash
sha256sum -c SHA256SUMS            # Linux
shasum -a 256 -c SHA256SUMS        # macOS
```

Windows PowerShell:

```powershell
Get-FileHash <out-dir>\fabsim\fabsim.exe -Algorithm SHA256
```

Compare the printed hash with the `fabsim/fabsim.exe` line in `SHA256SUMS`.

## CI

`.github/workflows/ci.yml` runs `uv sync`, `uv run pytest -q`, an xvfb pytest pass on Linux, and the
`--version` and `--help` smoke commands on Ubuntu, Windows and macOS with Python 3.11 and 3.13.
CI does not build bundles. Build each release bundle on its target operating system.
