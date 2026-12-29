"""Lazy-imported Matplotlib plot exports for `fabsim`.

No module in this package imports Matplotlib at import time.  The two plot
kinds are an oxidation curve (oxide thickness against time for the first
oxidation leg) and a dopant profile (concentration against depth).  When
Matplotlib is not installed the exporter writes a plain-text table next to
the requested path and returns that `.txt` path instead.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any

from .diffusion import predeposition
from .drivein import drivein
from .recipe import Recipe
from .study import sweep

PLOT_KINDS = ("oxidation", "profile")
FALLBACK_SUFFIX = ".txt"


def matplotlib_available() -> bool:
    """Return True when Matplotlib can be imported, without importing it now."""
    try:
        import matplotlib  # noqa: F401
    except ImportError:
        return False
    return True


def oxidation_curve_data(
    recipe: Recipe,
    *,
    samples: int = 40,
) -> tuple[list[float], list[float], str]:
    """Return (time_h, thickness_nm, label) for the first oxidation leg."""
    if not recipe.oxidation_steps:
        raise ValueError("oxidation plot needs at least one oxidation step")
    if samples < 2:
        raise ValueError("samples must be at least 2")
    first = recipe.oxidation_steps[0]
    start = max(first.time_h / 50.0, 1.0e-9)
    stop = first.time_h * 1.5
    values = [
        start + (stop - start) * index / (samples - 1)
        for index in range(samples)
    ]
    rows = sweep(recipe, "oxidation_time_h", values)
    times = [row["value"] for row in rows]
    thickness = [row["oxidation.final_thickness_nm"] for row in rows]
    label = f"{first.ambient} at {first.temperature_c:g} C, ({recipe.orientation})"
    return times, thickness, label


def profile_curve_data(
    recipe: Recipe,
    *,
    samples: int = 200,
) -> tuple[list[float], list[float], str]:
    """Return (depth_nm, concentration_cm3, label) for the final dopant profile."""
    if samples < 2:
        raise ValueError("samples must be at least 2")
    predep_step = recipe.predeposition
    if predep_step is None:
        raise ValueError("profile plot needs a predeposition step")
    if predep_step.surface_cm3 is None:
        raise ValueError(
            "profile plot needs predeposition.surface_cm3 to build a profile"
        )
    predep_result = predeposition(
        predep_step.temperature_c,
        predep_step.time_s,
        predep_step.species,
        predep_step.surface_cm3,
    )
    if recipe.drivein is not None:
        drive_result = drivein(
            recipe.drivein.temperature_c,
            recipe.drivein.time_s,
            predep_step.species,
            predep_result.Q_cm2,
        )
        profile = drive_result.profile
        label = "Gaussian drive-in"
    else:
        profile = predep_result.profile
        label = "erfc predeposition"
    try:
        junction_cm = profile.junction_depth_cm(recipe.background_cm3)
        x_max_nm = max(2.0 * junction_cm * 1.0e7, 100.0)
    except ValueError:
        x_max_nm = max(
            2.0 * profile.diffusion_length_cm * 1.0e7,
            100.0,
        )
    depths = [x_max_nm * index / (samples - 1) for index in range(samples)]
    concentrations = [
        profile.concentration_at(depth * 1.0e-7) for depth in depths
    ]
    return depths, concentrations, label


def fallback_text(recipe: Recipe, kind: str, *, samples: int | None = None) -> str:
    """Return a plain-text table of the requested curve."""
    if kind == "oxidation":
        times, values, label = oxidation_curve_data(
            recipe, samples=samples or 20
        )
        lines = [
            f"fabsim oxidation curve: {recipe.name}",
            f"Series: {label}",
            "time_h,thickness_nm",
        ]
        lines.extend(f"{time:.6g},{value:.6f}" for time, value in zip(times, values))
        return "\n".join(lines) + "\n"
    if kind == "profile":
        depths, values, label = profile_curve_data(
            recipe, samples=samples or 40
        )
        lines = [
            f"fabsim dopant profile: {recipe.name}",
            f"Series: {label}",
            "depth_nm,concentration_cm3",
        ]
        lines.extend(
            f"{depth:.6g},{value:.6e}" for depth, value in zip(depths, values)
        )
        return "\n".join(lines) + "\n"
    raise ValueError(f"plot kind must be one of {PLOT_KINDS}; got {kind!r}")


def _import_pyplot() -> Any:
    import matplotlib

    try:
        matplotlib.use("Agg", force=True)
    except Exception:  # pragma: no cover - backend already fixed
        pass
    import matplotlib.pyplot as plt

    return plt


def export_plot(
    recipe: Recipe,
    kind: str,
    path: str | Path,
    *,
    samples: int | None = None,
    dpi: int = 150,
) -> Path:
    """Export an oxidation or profile plot as PNG/PDF, or text without Matplotlib.

    PNG and PDF files are deterministic for the same inputs and library
    version: the figure size, DPI and metadata are fixed and no timestamp is
    written into the file.  If Matplotlib cannot be imported, a `.txt` table
    is written at the requested path with a `.txt` suffix and that path is
    returned.
    """
    if not isinstance(recipe, Recipe):
        raise ValueError(
            f"recipe must be a fabsim.recipe.Recipe; got {type(recipe).__name__}"
        )
    if kind not in PLOT_KINDS:
        raise ValueError(f"plot kind must be one of {PLOT_KINDS}; got {kind!r}")
    target = Path(path)
    suffix = target.suffix.lower()
    if suffix not in {".png", ".pdf"}:
        raise ValueError(f"plot export path must end in .png or .pdf; got {target}")
    try:
        plt = _import_pyplot()
    except ImportError:
        fallback = target.with_suffix(FALLBACK_SUFFIX)
        fallback.parent.mkdir(parents=True, exist_ok=True)
        fallback.write_text(
            fallback_text(recipe, kind, samples=samples), encoding="utf-8"
        )
        return fallback

    if target.parent and not target.parent.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
    figure, axis = plt.subplots(figsize=(6.4, 4.0), dpi=dpi)
    try:
        if kind == "oxidation":
            times, values, label = oxidation_curve_data(
                recipe, samples=samples or 40
            )
            axis.plot(times, values, color="#1f4e79", linewidth=1.8)
            axis.set_xlabel("Time (h)")
            axis.set_ylabel("Oxide thickness (nm)")
            axis.set_title(f"Oxidation: {recipe.name}")
            axis.grid(True, alpha=0.3)
            axis.legend([label], loc="best")
        else:
            depths, values, label = profile_curve_data(
                recipe, samples=samples or 200
            )
            axis.semilogy(depths, values, color="#7a3e00", linewidth=1.8)
            axis.set_xlabel("Depth (nm)")
            axis.set_ylabel("Concentration (cm^-3)")
            axis.set_title(f"Dopant profile: {recipe.name}")
            axis.grid(True, which="both", alpha=0.3)
            axis.legend([label], loc="best")
        figure.tight_layout()
        if suffix == ".pdf":
            metadata = {
                "Creator": "fabsim",
                "Producer": "fabsim",
                "CreationDate": None,
            }
        else:
            metadata = {"Software": "fabsim"}
        figure.savefig(target, format=suffix[1:], dpi=dpi, metadata=metadata)
    finally:
        plt.close(figure)
    return target


__all__ = [
    "FALLBACK_SUFFIX",
    "PLOT_KINDS",
    "export_plot",
    "fallback_text",
    "matplotlib_available",
    "oxidation_curve_data",
    "profile_curve_data",
]
