"""Plotting utilities for the Kretschmer SPR biosensor simulator."""

from __future__ import annotations

import pathlib

import matplotlib.pyplot as plt
import numpy as np

from .simulator import SPRSimulationResult


def plot_spr_result(
    result: SPRSimulationResult,
    save_path: str | pathlib.Path | None = None,
    show: bool = False,
) -> plt.Figure:
    """Render a 2-panel SPR output figure: R(theta) curves and binding shift."""
    fig, (ax_r, ax_c) = plt.subplots(
        1, 2, figsize=(11.2, 4.6), dpi=150, gridspec_kw={"width_ratios": [1.45, 1.0]}
    )

    cmap = plt.get_cmap("viridis")
    n_curves = len(result.curves)
    colors = [
        cmap(0.12 + 0.78 * (i / max(n_curves - 1, 1))) for i in range(n_curves)
    ]

    # Plot s-polarization reference for C = 0
    c0 = result.curves[0]
    ax_r.plot(
        c0.angles_deg,
        c0.reflectance_s,
        color="#94a3b8",
        linestyle="--",
        linewidth=1.2,
        label="s-pol (TE, no SPR)",
    )

    for curve, col in zip(result.curves, colors):
        label = (
            f"{curve.concentration_nm:g} nM "
            f"($\\theta_{{SP}}$={curve.theta_sp_deg:.2f}$^\\circ$)"
        )
        ax_r.plot(
            curve.angles_deg,
            curve.reflectance_p,
            color=col,
            linewidth=1.8,
            label=label,
        )

    ax_r.axvline(
        result.critical_angle_deg,
        color="#dc2626",
        linestyle=":",
        linewidth=1.1,
        label=f"$\\theta_c$ = {result.critical_angle_deg:.2f}$^\\circ$",
    )
    ax_r.set_xlabel("Incident Angle $\\theta$ (deg)", fontsize=10)
    ax_r.set_ylabel("Reflectance $R$", fontsize=10)
    ax_r.set_ylim(-0.02, 1.05)
    ax_r.set_xlim(result.inputs.angle_min_deg, result.inputs.angle_max_deg)
    ax_r.set_title(
        f"Kretschmer SPR Reflectance ($\\lambda$ = {result.inputs.wavelength_nm:g} nm, "
        f"Au = {result.inputs.gold_thickness_nm:g} nm)",
        fontsize=10.5,
        fontweight="bold",
    )
    ax_r.grid(True, alpha=0.3)
    ax_r.legend(fontsize=7.8, loc="lower left", framealpha=0.92)

    # Right panel: Resonance shift vs. Antibody Concentration (Langmuir binding)
    concs = np.array([c.concentration_nm for c in result.curves], dtype=float)
    shifts = np.array([c.delta_theta_sp_deg for c in result.curves], dtype=float)

    ax_c.plot(
        concs,
        shifts,
        color="#1d4ed8",
        marker="o",
        linewidth=2.0,
        markersize=5.5,
        label="Simulated $\\Delta\\theta_{\\mathrm{SP}}$",
    )
    if np.max(concs) >= result.inputs.kd_nm:
        ax_c.axvline(
            result.inputs.kd_nm,
            color="#d97706",
            linestyle="--",
            linewidth=1.2,
            label=f"$K_D$ = {result.inputs.kd_nm:g} nM (50% cov.)",
        )
    ax_c.set_xlabel("Anti-Human IgG Concentration $C$ (nM)", fontsize=10)
    ax_c.set_ylabel("SPR Angle Shift $\\Delta\\theta_{\\mathrm{SP}}$ (deg)", fontsize=10)
    ax_c.set_title(
        "Antibody Binding Calibration Curve",
        fontsize=10.5,
        fontweight="bold",
    )
    ax_c.grid(True, alpha=0.3)
    ax_c.legend(fontsize=8.5, loc="lower right", framealpha=0.92)

    fig.suptitle(
        f"SPR Biosensor Output — {result.antibody_pair}",
        fontsize=11.5,
        fontweight="bold",
        y=0.99,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.95])

    if save_path is not None:
        out = pathlib.Path(save_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=180, bbox_inches="tight")
    if show:
        plt.show()
    return fig
