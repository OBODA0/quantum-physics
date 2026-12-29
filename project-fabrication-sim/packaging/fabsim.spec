# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for the fabsim onedir bundle.

PyInstaller runs an entry script as top-level `__main__`, so the package's
`fabsim/__main__.py` relative import has no package context. The spec writes a
small launcher that imports `fabsim.cli.main` absolutely, then builds a
console onedir bundle from it.
"""

import atexit
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(SPECPATH).resolve().parent
_LAUNCHER_TMP = tempfile.TemporaryDirectory(prefix="fabsim-launcher-")
atexit.register(_LAUNCHER_TMP.cleanup)
LAUNCHER_DIR = Path(_LAUNCHER_TMP.name)
LAUNCHER = LAUNCHER_DIR / "fabsim_entry.py"
LAUNCHER.write_text(
    "import sys\n\n"
    "from fabsim.cli import main\n\n"
    "if __name__ == \"__main__\":\n"
    "    raise SystemExit(main(sys.argv[1:]))\n",
    encoding="utf-8",
)

a = Analysis(
    [str(LAUNCHER)],
    pathex=[str(PROJECT_ROOT)],
    binaries=[],
    datas=[],
    hiddenimports=["fabsim", "fabsim.cli", "fabsim.gui"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["numpy", "matplotlib", "pytest", "PIL"],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="fabsim",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="fabsim",
)
