"""Tests for lazy Matplotlib plot exports and the text fallback."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from fabsim.plotting import (
    export_plot,
    fallback_text,
    matplotlib_available,
    oxidation_curve_data,
    profile_curve_data,
)
from fabsim.recipe import presets

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_plotting_module_does_not_import_matplotlib_at_import() -> None:
    code = (
        "import sys\n"
        "import fabsim.plotting\n"
        "print('matplotlib' in sys.modules)\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "False"


def test_oxidation_and_profile_plot_data() -> None:
    dry = presets()["dry_100nm_1000c"]
    times, thickness, label = oxidation_curve_data(dry, samples=12)
    assert len(times) == len(thickness) == 12
    assert "dry" in label
    assert thickness == sorted(thickness)
    assert all(value > 0.0 for value in thickness)

    deck = presets()["deck05_boron"]
    depths, concentrations, label = profile_curve_data(deck, samples=25)
    assert len(depths) == len(concentrations) == 25
    assert "Gaussian" in label
    assert depths[0] == 0.0
    assert concentrations[0] > concentrations[-1] > 0.0


def test_export_png_and_pdf_are_deterministic(tmp_path: Path) -> None:
    dry = presets()["dry_100nm_1000c"]
    deck = presets()["deck05_boron"]
    for kind, recipe in (("oxidation", dry), ("profile", deck)):
        for suffix in (".png", ".pdf"):
            first = export_plot(recipe, kind, tmp_path / f"{kind}-a{suffix}")
            second = export_plot(recipe, kind, tmp_path / f"{kind}-b{suffix}")
            assert first.exists() and second.exists()
            assert first.stat().st_size > 0
            assert first.read_bytes() == second.read_bytes()
            assert first.read_bytes().startswith(
                b"\x89PNG" if suffix == ".png" else b"%PDF"
            )


def test_export_rejects_unknown_kind_or_suffix(tmp_path: Path) -> None:
    dry = presets()["dry_100nm_1000c"]
    with pytest.raises(ValueError, match="plot kind"):
        export_plot(dry, "nonsense", tmp_path / "x.png")
    with pytest.raises(ValueError, match="must end in"):
        export_plot(dry, "oxidation", tmp_path / "x.jpg")
    with pytest.raises(ValueError, match="oxidation step"):
        export_plot(presets()["deck05_boron"], "oxidation", tmp_path / "x.png")
    with pytest.raises(ValueError, match="predeposition step"):
        export_plot(dry, "profile", tmp_path / "x.png")


def test_text_fallback_when_matplotlib_missing(tmp_path: Path) -> None:
    code = (
        "import importlib.abc, sys\n"
        "class Block(importlib.abc.MetaPathFinder):\n"
        "    def find_spec(self, fullname, path, target=None):\n"
        "        if fullname == 'matplotlib' or fullname.startswith('matplotlib.'):\n"
        "            raise ImportError('blocked matplotlib')\n"
        "        return None\n"
        "sys.meta_path.insert(0, Block())\n"
        "from fabsim.plotting import export_plot\n"
        "from fabsim.recipe import presets\n"
        f"p = export_plot(presets()['dry_100nm_1000c'], 'oxidation', {str(tmp_path / 'plot.png')!r})\n"
        "print(p.name)\n"
        "print(p.read_text().splitlines()[0])\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    lines = result.stdout.strip().splitlines()
    assert lines[0] == "plot.txt"
    assert lines[1] == "fabsim oxidation curve: dry_100nm_1000c"
    fallback = tmp_path / "plot.txt"
    assert fallback.exists()
    text = fallback.read_text(encoding="utf-8")
    assert "time_h,thickness_nm" in text
    assert len(text.splitlines()) > 5


def test_fallback_text_profile() -> None:
    text = fallback_text(presets()["deck05_boron"], "profile", samples=10)
    assert "depth_nm,concentration_cm3" in text
    assert "Gaussian drive-in" in text
    assert len(text.splitlines()) == 13


def test_matplotlib_available_reports_bool() -> None:
    assert isinstance(matplotlib_available(), bool)
