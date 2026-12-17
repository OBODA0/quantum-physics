"""Plotting helpers for rendering simulated microscope camera images."""

from __future__ import annotations

import pathlib

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np

from .simulator import MicroscopeResult


def choose_scale_bar_um(fov_um: float) -> float:
    """Pick a clean round scale-bar length (~20-25% of field of view)."""
    for candidate in (50.0, 25.0, 20.0, 10.0, 5.0, 2.0, 1.0):
        if candidate <= 0.28 * fov_um:
            return candidate
    return 1.0


def add_scale_bar(ax: plt.Axes, fov_um: float, bar_um: float | None = None) -> None:
    """Draw a clean high-contrast microscope scale bar in the lower-right corner."""
    if bar_um is None:
        bar_um = choose_scale_bar_um(fov_um)
    half = 0.5 * fov_um
    margin = 0.06 * fov_um
    x_end = half - margin
    x_start = x_end - bar_um
    y_pos = -half + margin
    bar_h = 0.022 * fov_um

    rect = patches.Rectangle(
        (x_start, y_pos),
        bar_um,
        bar_h,
        linewidth=0.8,
        edgecolor="#0f172a",
        facecolor="#0f172a",
        zorder=10,
    )
    ax.add_patch(rect)
    ax.text(
        0.5 * (x_start + x_end),
        y_pos + bar_h + 0.018 * fov_um,
        f"{bar_um:.0f} μm",
        color="#0f172a",
        fontsize=8.5,
        fontweight="bold",
        ha="center",
        va="bottom",
        zorder=11,
        bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.72),
    )


def save_camera_figure(result: MicroscopeResult, out_path: pathlib.Path) -> None:
    """Save a 2-panel camera image + horizontal luminance profile PNG."""
    fig, (ax_img, ax_prof) = plt.subplots(
        1, 2, figsize=(10.2, 4.5), gridspec_kw={"width_ratios": [1.15, 1.0]}
    )
    half = 0.5 * result.fov_um
    ax_img.imshow(
        result.rgb_image,
        extent=[-half, half, -half, half],
        origin="lower",
        interpolation="nearest",
    )
    add_scale_bar(ax_img, result.fov_um)
    ax_img.set_xlabel("x (μm)")
    ax_img.set_ylabel("y (μm)")
    ax_img.set_title(
        f"Camera View: {result.inputs.magnification}x | NA {result.inputs.na:.2f} | "
        f"n = {result.inputs.refractive_index:.2f} | z = {result.inputs.distance_cm:.4f} cm"
    )

    ax_prof.plot(result.x_um, result.center_profile, color="#1d4ed8", lw=1.8, label="Center profile I(x)")
    ax_prof.axhline(1.0, color="#64748b", ls="--", lw=1.0, label="Bright-field background")
    r_p = 0.5 * result.inputs.particle_diameter_um
    ax_prof.axvline(-r_p, color="#dc2626", ls=":", lw=1.1, label="5 μm particle edge")
    ax_prof.axvline(r_p, color="#dc2626", ls=":", lw=1.1)
    ax_prof.set_xlim(-half, half)
    ax_prof.set_ylim(0.0, max(1.45, float(np.max(result.center_profile)) * 1.12))
    ax_prof.set_xlabel("x (μm)")
    ax_prof.set_ylabel("Normalized Bright-Field Intensity")
    ax_prof.set_title(
        f"Intensity Profile (Δz = {result.defocus_um:+.1f} μm, "
        f"C_M = {result.michelson_contrast:.3f})"
    )
    ax_prof.grid(alpha=0.3)
    ax_prof.legend(loc="lower right", fontsize=8)

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
