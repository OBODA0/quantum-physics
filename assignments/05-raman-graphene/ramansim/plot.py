"""Matplotlib plotting helpers for the graphene Raman simulator."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from .optics import raman_shift_to_stokes_nm, stokes_delta_lambda_nm, stokes_nm_to_raman_shift
from .spectrum import RamanResult

BAND_COLORS = {
    "D": "#dc2626",
    "G": "#2563eb",
    "D'": "#d97706",
    "2D": "#059669",
    "D+D'": "#7c3aed",
}


def plot_raman_dashboard(result: RamanResult, fig: Figure | None = None) -> Figure:
    """Render a 3-panel Raman spectroscopy dashboard on ``fig``.

    Top panel: full 200-3500 cm^-1 spectrum with top Stokes Delta_lambda axis.
    Bottom-left: zoomed D / G / D' region (1200-1720 cm^-1).
    Bottom-right: zoomed 2D / D+D' region (2520-3060 cm^-1) + metrics box.
    """
    if fig is None:
        fig = plt.figure(figsize=(10.5, 6.8), dpi=130)
    else:
        fig.clear()

    gs = fig.add_gridspec(2, 2, height_ratios=[1.2, 1.0], hspace=0.40, wspace=0.26)
    ax_full = fig.add_subplot(gs[0, :])
    ax_dg = fig.add_subplot(gs[1, 0])
    ax_2d = fig.add_subplot(gs[1, 1])

    x = result.shift_cm1
    y = result.intensity
    inp = result.inputs
    m = result.metrics

    # Top panel: full spectrum
    ax_full.plot(x, y, color="#111827", lw=1.6, label="Total Raman spectrum")
    for name, curve in result.components.items():
        if float(curve.max()) > 1e-3:
            ax_full.fill_between(
                x, 0.0, curve, color=BAND_COLORS[name], alpha=0.14, label=f"{name} band"
            )

    y_max = max(float(y.max()), 1.0)
    ax_full.set_xlim(inp.shift_min_cm1, inp.shift_max_cm1)
    ax_full.set_ylim(0.0, y_max * 1.18)
    ax_full.set_xlabel(r"Raman shift $\Delta\tilde{\nu}$ ($\mathrm{cm}^{-1}$)", fontsize=9.5)
    ax_full.set_ylabel("Intensity (arb. units)", fontsize=9.5)
    ax_full.grid(True, ls="--", alpha=0.35)

    # Secondary top x-axis in Stokes wavelength shift Delta_lambda (nm)
    laser = inp.laser_nm

    def fwd(shift_val):
        return stokes_delta_lambda_nm(laser, shift_val)

    def inv(dlam_val):
        return stokes_nm_to_raman_shift(laser, laser + dlam_val)

    secax = ax_full.secondary_xaxis("top", functions=(fwd, inv))
    secax.set_xlabel(
        rf"Stokes shift $\Delta\lambda = \lambda' - \lambda_0$ (nm) "
        rf"at $\lambda_0 = {laser:.1f}$ nm",
        fontsize=8.8,
        color="#334155",
    )
    secax.tick_params(labelsize=8.2, colors="#334155")

    # Annotate visible peaks
    peak_notes = [
        ("D", m.omega_d_cm1, float(result.components["D"].max())),
        ("G", m.omega_g_cm1, float(result.components["G"].max())),
        ("D'", m.omega_dp_cm1, float(result.components["D'"].max())),
        ("2D", m.omega_2d_cm1, float(result.components["2D"].max())),
        ("D+D'", m.omega_d_dp_cm1, float(result.components["D+D'"].max())),
    ]
    for label, pos, amp in peak_notes:
        if amp >= 0.04 * y_max:
            ax_full.annotate(
                label,
                xy=(pos, amp),
                xytext=(pos, amp + 0.06 * y_max),
                ha="center",
                va="bottom",
                fontsize=8.5,
                fontweight="bold",
                color=BAND_COLORS[label],
            )

    ax_full.legend(loc="upper left", fontsize=7.8, ncol=3, framealpha=0.88)
    title_str = (
        f"Graphene Raman Spectrum — {inp.layers}L Bernal | "
        f"Vacancy: {inp.vacancy_pct:.2f}% | Large Impurity: {inp.impurity_pct:.2f}% | "
        f"$\\lambda_0$ = {inp.laser_nm:.1f} nm"
    )
    fig.suptitle(title_str, fontsize=10.8, fontweight="bold", y=0.985)

    # Bottom-left: D, G, D' zoom
    mask_dg = (x >= 1180.0) & (x <= 1740.0)
    ax_dg.plot(x[mask_dg], y[mask_dg], color="#111827", lw=1.6, label="Total")
    for name in ("D", "G", "D'"):
        curve = result.components[name]
        if float(curve.max()) > 1e-3:
            ax_dg.plot(
                x[mask_dg],
                curve[mask_dg],
                ls="--",
                lw=1.2,
                color=BAND_COLORS[name],
                label=name,
            )
    ax_dg.set_xlim(1180.0, 1740.0)
    ax_dg.set_ylim(0.0, max(float(y[mask_dg].max()), 0.5) * 1.18)
    ax_dg.set_xlabel(r"Raman shift ($\mathrm{cm}^{-1}$)", fontsize=9.0)
    ax_dg.set_ylabel("Intensity (arb. units)", fontsize=9.0)
    ax_dg.set_title("D / G / D' Region (Defect & Phonon Modes)", fontsize=9.5)
    ax_dg.grid(True, ls="--", alpha=0.35)
    ax_dg.legend(loc="upper left", fontsize=8.0, framealpha=0.88)

    # Bottom-right: 2D and D+D' zoom + metrics card
    mask_2d = (x >= 2520.0) & (x <= 3080.0)
    ax_2d.plot(x[mask_2d], y[mask_2d], color="#111827", lw=1.6, label="Total")
    for name in ("2D", "D+D'"):
        curve = result.components[name]
        if float(curve.max()) > 1e-3:
            ax_2d.plot(
                x[mask_2d],
                curve[mask_2d],
                ls="--",
                lw=1.2,
                color=BAND_COLORS[name],
                label=name,
            )
    ax_2d.set_xlim(2520.0, 3080.0)
    ax_2d.set_ylim(0.0, max(float(y[mask_2d].max()), 0.5) * 1.24)
    ax_2d.set_xlabel(r"Raman shift ($\mathrm{cm}^{-1}$)", fontsize=9.0)
    ax_2d.set_ylabel("Intensity (arb. units)", fontsize=9.0)
    ax_2d.set_title("2D / D+D' Region (Layer Count & Disorder)", fontsize=9.5)
    ax_2d.grid(True, ls="--", alpha=0.35)
    ax_2d.legend(loc="upper left", fontsize=8.0, framealpha=0.88)

    ld_str = "inf" if math.isinf(m.l_d_nm) else f"{m.l_d_nm:.2f} nm"
    id_idp_str = "N/A" if m.i_d_i_dp <= 0.0 else f"{m.i_d_i_dp:.2f}"
    stokes_g = float(raman_shift_to_stokes_nm(laser, m.omega_g_cm1))
    summary = (
        f"Stage: {m.stage}\n"
        f"I_2D / I_G = {m.i_2d_i_g:.2f}\n"
        f"I_D / I_G  = {m.i_d_i_g:.2f}\n"
        f"I_D / I_D' = {id_idp_str}\n"
        f"w_G  = {m.omega_g_cm1:.1f} cm^-1\n"
        f"w_2D = {m.omega_2d_cm1:.1f} cm^-1\n"
        f"FWHM_2D = {m.fwhm_2d_cm1:.1f} cm^-1\n"
        f"L_D = {ld_str}\n"
        f"lam'_G = {stokes_g:.2f} nm"
    )
    ax_2d.text(
        0.97,
        0.96,
        summary,
        transform=ax_2d.transAxes,
        ha="right",
        va="top",
        fontsize=7.6,
        family="monospace",
        bbox=dict(
            boxstyle="round,pad=0.38",
            facecolor="#dcfce7",
            edgecolor="#16a34a",
            alpha=0.92,
        ),
    )

    fig.subplots_adjust(left=0.075, right=0.975, top=0.84, bottom=0.09)
    return fig
