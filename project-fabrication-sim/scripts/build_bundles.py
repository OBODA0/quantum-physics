#!/usr/bin/env python3
"""Build the fabsim PyInstaller onedir bundle, write SHA256SUMS and print its size."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = PROJECT_ROOT / "packaging" / "fabsim.spec"
BUNDLE_NAME = "fabsim"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _tree_files(root: Path) -> list[Path]:
    return sorted(path for path in root.rglob("*") if path.is_file())


def _dir_size(path: Path) -> int:
    return sum(item.stat().st_size for item in _tree_files(path))


def _human_size(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    value = float(size)
    for unit in ("KiB", "MiB", "GiB"):
        value /= 1024.0
        if value < 1024.0 or unit == "GiB":
            return f"{value:.1f} {unit}"
    return f"{size} B"


def _pyinstaller_command() -> list[str] | None:
    if importlib.util.find_spec("PyInstaller") is not None:
        return [sys.executable, "-m", "PyInstaller"]
    executable = shutil.which("pyinstaller")
    if executable:
        return [executable]
    return None


def build(out_dir: Path, work_dir: Path | None, keep_work: bool) -> int:
    pyinstaller = _pyinstaller_command()
    if pyinstaller is None:
        print(
            "error: PyInstaller is not installed for this interpreter.\n"
            "run: uv run --with pyinstaller python scripts/build_bundles.py",
            file=sys.stderr,
        )
        return 2

    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    created_work = work_dir is None
    if work_dir is None:
        work_dir = Path(tempfile.mkdtemp(prefix="fabsim-pyinstaller-"))
    else:
        work_dir = work_dir.resolve()
        work_dir.mkdir(parents=True, exist_ok=True)

    command = [
        *pyinstaller,
        "--noconfirm",
        "--clean",
        "--distpath",
        str(out_dir),
        "--workpath",
        str(work_dir),
        str(SPEC_PATH),
    ]
    print("running:", " ".join(command))
    try:
        result = subprocess.run(command, cwd=PROJECT_ROOT, check=False)
        if result.returncode != 0:
            print(
                f"error: PyInstaller exited with status {result.returncode}",
                file=sys.stderr,
            )
            return result.returncode

        bundle_dir = out_dir / BUNDLE_NAME
        if not bundle_dir.is_dir():
            print(
                f"error: expected bundle directory {bundle_dir} was not created",
                file=sys.stderr,
            )
            return 1

        executable_name = BUNDLE_NAME + (".exe" if sys.platform == "win32" else "")
        executable = bundle_dir / executable_name
        if not executable.is_file():
            print(
                f"error: expected executable {executable} was not created",
                file=sys.stderr,
            )
            return 1

        files = _tree_files(bundle_dir)
        sums_path = out_dir / "SHA256SUMS"
        lines = [
            f"{_sha256(path)}  {path.relative_to(out_dir).as_posix()}"
            for path in files
        ]
        sums_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

        bundle_size = _dir_size(bundle_dir)
        print(f"bundle: {bundle_dir}")
        print(f"executable: {executable} ({_human_size(executable.stat().st_size)})")
        print(f"files: {len(files)}")
        print(f"size: {bundle_size} bytes ({_human_size(bundle_size)})")
        print(f"checksums: {sums_path} ({len(lines)} entries)")
        return 0
    finally:
        if created_work and not keep_work:
            shutil.rmtree(work_dir, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path(tempfile.gettempdir()) / "fabsim-bundles",
        help="directory for the bundle and SHA256SUMS (default: <tempdir>/fabsim-bundles)",
    )
    parser.add_argument(
        "--work-dir",
        type=Path,
        default=None,
        help="PyInstaller work directory (default: a temporary directory outside the repo)",
    )
    parser.add_argument(
        "--keep-work",
        action="store_true",
        help="keep the temporary work directory when --work-dir is not given",
    )
    args = parser.parse_args(argv)
    return build(args.out_dir, args.work_dir, args.keep_work)


if __name__ == "__main__":
    raise SystemExit(main())
