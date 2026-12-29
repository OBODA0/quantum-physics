"""Tests for package version, kernel exports and packaging entry points."""

from __future__ import annotations

import subprocess
import sys
import tomllib
from pathlib import Path

import fabsim
import fabsim.cli
import fabsim.gui

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_version_matches_pyproject() -> None:
    data = tomllib.loads((PROJECT_ROOT / "pyproject.toml").read_text())
    assert fabsim.__version__ == "0.2.0"
    assert data["project"]["version"] == "0.2.0"


def test_packaging_metadata_declares_backend_scripts_and_report_extra() -> None:
    data = tomllib.loads((PROJECT_ROOT / "pyproject.toml").read_text())
    assert data["build-system"]["build-backend"] in {
        "hatchling.build",
        "setuptools.build_meta",
    }
    assert data.get("tool", {}).get("uv", {}).get("package", True) is not False
    assert data["project"]["scripts"]["fabsim"] == "fabsim.cli:main"
    assert data["project"]["gui-scripts"]["fabsim-gui"] == "fabsim.gui:main"
    report_extra = data["project"]["optional-dependencies"]["report"]
    joined = " ".join(report_extra)
    for package in ("python-docx", "pypdf", "python-pptx"):
        assert package in joined
    runtime = " ".join(data["project"]["dependencies"])
    for package in ("python-docx", "pypdf", "python-pptx"):
        assert package not in runtime


def test_all_kernels_are_exported() -> None:
    expected = (
        "oxidize_step",
        "run_oxidation_sequence",
        "lookup_constants",
        "thickness_after_time_h",
        "time_to_thickness_h",
        "diffusivity",
        "predeposition",
        "drivein",
        "thermal_budget",
    )
    for name in expected:
        assert name in fabsim.__all__
        assert hasattr(fabsim, name)


def test_entry_point_callables_exist() -> None:
    assert callable(fabsim.cli.main)
    assert callable(fabsim.gui.main)


def test_python_m_fabsim_version() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "fabsim", "--version"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout.strip() == "fabsim 0.2.0"
