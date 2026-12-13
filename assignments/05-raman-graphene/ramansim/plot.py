"""Matplotlib plotting helpers for the graphene Raman simulator."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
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


def _fmt_opt(val: float | None, fmt: str = ".1f", suffix: str = "") -> str:
    if val is None:
        return "not detectable"
    return f"{val:{fmt}}{suffix}"


def plot_signed_dlambda_spectrum(
    result: RamanResult,
    fig: Figure | None = None,
    log_scale: bool = True,
) -> Figure:
    """Plot full signed Delta_lambda spectrum (anti-Stokes, Rayleigh, Stokes).

    Shows spectra before and after the Rayleigh-blocking notch filter vs.
    signed wavelength shift Delta_lambda = lambda' - lambda_0 (nm).
    """
    if fig is None:
        fig = plt.figure(figsize=(10.5, 6.4), dpi=130)
    else:
        fig.clear()

    ax = fig.add_subplot(111)
    dlam = result.full_delta_lambda_nm
    y_before = result.full_unfiltered
    y_after = result.full_filtered
    inp = result.inputs
    m = result.metrics

    if log_scale:
        floor = 1.0e-7
        ax.semilogy(
            dlam,
            np.maximum(y_before, floor),
            color="#94a3b8",
            lw=1.3,
            ls="--",
            label="Before filter (Rayleigh + Stokes + anti-Stokes)",
        )
        ax.semilogy(
            dlam,
            np.maximum(y_after, floor),
            color="#0f172a",
            lw=1.7,
            label="After Rayleigh notch filter (OD 6)",
        )
        ax.set_ylim(floor, max(float(y_before.max()) * 3.0, 10.0))
    else:
        ax.plot(
            dlam,
            y_before,
            color="#94a3b8",
            lw=1.3,
            ls="--",
            label="Before filter (Rayleigh dominates)",
        )
        ax.plot(
            dlam,
            y_after,
            color="#0f172a",
            lw=1.7,
            label="After Rayleigh notch filter",
        )
        ax.set_ylim(0.0, max(float(y_after.max()) * 1.25, 1.0))

    ax.axvline(0.0, color="#dc2626", ls=":", lw=1.1, label=r"Rayleigh ($\Delta\lambda = 0$)")
    ax.set_xlim(float(dlam.min()), float(dlam.max()))
    ax.set_xlabel(
        rf"Signed wavelength shift $\Delta\lambda = \lambda' - \lambda_0$ (nm) "
        rf"at $\lambda_0 = {inp.laser_nm:.1f}$ nm",
        fontsize=9.5,
    )
    ax.set_ylabel("Intensity (arb. units)", fontsize=9.5)
    scale_tag = "Log Scale" if log_scale else "Linear Scale"
    ax.set_title(
        f"Anti-Stokes, Rayleigh & Stokes Spectrum ({inp.layers}L, "
        f"Vac={inp.vacancy_pct:.2f}%, Imp={inp.impurity_pct:.2f}%, "
        f"T={inp.temperature_k:.0f} K — {scale_tag})",
        fontsize=10.2,
        fontweight="bold",
    )
    ax.grid(True, which="both", ls="--", alpha=0.35)
    ax.legend(loc="upper right", fontsize=8.2, framealpha=0.92)

    info = (
        f"T = {inp.temperature_k:.0f} K\n"
        f"I_AS / I_S (G) = {m.i_as_i_s_g:.3e}\n"
        f"Rayleigh/G (raw) = {inp.rayleigh_ratio:.0e}\n"
        f"Metrics: {m.metrics_source}"
    )
    ax.text(
        0.02,
        0.96,
        info,
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=8.0,
        family="monospace",
        bbox=dict(boxstyle="round,pad=0.35", fc="#dcfce7", ec="#16a34a", alpha=0.92),
    )
    fig.subplots_adjust(left=0.09, right=0.97, top=0.91, bottom=0.11)
    return fig


def plot_raman_dashboard(
    result: RamanResult,
    fig: Figure | None = None,
    show_signed_dlambda: bool = False,
    log_scale: bool = False,
) -> Figure:
    """Render either the 3-panel Stokes dashboard or signed Delta_lambda view."""
    if show_signed_dlambda:
        return plot_signed_dlambda_spectrum(result, fig=fig, log_scale=log_scale)

    if fig is None:
        fig = plt.figure(figsize=(10.5, 6.8), dpi=130)
    else:
        fig.clear()

    gs = fig.add_gridspec(2, 2, height_ratios=[1.18, 1.0], hspace=0.44, wspace=0.28)
    ax_full = fig.add_subplot(gs[0, :])
    ax_dg = fig.add_subplot(gs[1, 0])
    ax_2d = fig.add_subplot(gs[1, 1])

    x = result.shift_cm1
    y = result.intensity
    inp = result.inputs
    m = result.metrics

    # Top panel: full Stokes spectrum
    if log_scale:
        floor = 1.0e-3
        ax_full.semilogy(x, np.maximum(y, floor), color="#111827", lw=1.6, label="Total")
        ax_full.set_ylim(floor, max(float(y.max()), 1.0) * 2.5)
    else:
        ax_full.plot(x, y, color="#111827", lw=1.6, label="Total Raman spectrum")
        for name, curve in result.components.items():
            if float(curve.max()) > 1e-3:
                ax_full.fill_between(
                    x, 0.0, curve, color=BAND_COLORS[name], alpha=0.14, label=f"{name} band"
                )
        ax_full.set_ylim(0.0, max(float(y.max()), 1.0) * 1.20)

    y_max = max(float(y.max()), 1.0)
    ax_full.set_xlim(inp.shift_min_cm1, inp.shift_max_cm1)
    ax_full.set_xlabel(r"Raman shift $\Delta\tilde{\nu}$ ($\mathrm{cm}^{-1}$)", fontsize=9.2)
    ax_full.set_ylabel("Intensity (arb. units)", fontsize=9.2)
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
        fontsize=8.6,
        color="#334155",
    )
    secax.tick_params(labelsize=8.0, colors="#334155")

    # Annotate detectable peaks (non-overlapping vertical offsets)
    peak_notes = [
        ("D", m.omega_d_cm1, float(result.components["D"].max())),
        ("G", m.omega_g_cm1, float(result.components["G"].max())),
        ("D'", m.omega_dp_cm1, float(result.components["D'"].max())),
        ("2D", m.omega_2d_cm1, float(result.components["2D"].max())),
        ("D+D'", m.omega_d_dp_cm1, float(result.components["D+D'"].max())),
    ]
    if not log_scale:
        for label, pos, amp in peak_notes:
            if pos is not None and amp >= 0.04 * y_max:
                x_off = 32.0 if label == "D'" else (-18.0 if label == "G" else 0.0)
                ax_full.annotate(
                    label,
                    xy=(pos, amp),
                    xytext=(pos + x_off, amp + 0.06 * y_max),
                    ha="center",
                    va="bottom",
                    fontsize=8.3,
                    fontweight="bold",
                    color=BAND_COLORS[label],
                )

    ax_full.legend(loc="upper right", fontsize=7.4, ncol=2, framealpha=0.9)
    title_str = (
        f"Graphene Raman ({inp.layers}L Bernal) | "
        f"Vac: {inp.vacancy_pct:.2f}% | Imp: {inp.impurity_pct:.2f}% | "
        f"$\\lambda_0$={inp.laser_nm:.1f} nm, T={inp.temperature_k:.0f} K"
    )
    fig.suptitle(title_str, fontsize=9.6, fontweight="bold", y=0.985)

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
    ax_dg.set_xlabel(r"Raman shift ($\mathrm{cm}^{-1}$)", fontsize=8.8)
    ax_dg.set_ylabel("Intensity (arb. units)", fontsize=8.8)
    ax_dg.set_title("D / G / D' Region (Defect & Phonon Modes)", fontsize=9.2)
    ax_dg.grid(True, ls="--", alpha=0.35)
    ax_dg.legend(loc="upper left", fontsize=7.8, framealpha=0.9)

    # Bottom-right: 2D and D+D' zoom + compact metrics card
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
    ax_2d.set_ylim(0.0, max(float(y[mask_2d].max()), 0.5) * 1.48)
    ax_2d.set_xlabel(r"Raman shift ($\mathrm{cm}^{-1}$)", fontsize=8.8)
    ax_2d.set_ylabel("Intensity (arb. units)", fontsize=8.8)
    ax_2d.set_title("2D / D+D' Region (Layer Count & Disorder)", fontsize=9.2)
    ax_2d.grid(True, ls="--", alpha=0.35)
    ax_2d.legend(loc="upper left", fontsize=7.6, framealpha=0.9)

    ld_str = "inf" if math.isinf(m.l_d_nm) else f"{m.l_d_nm:.2f} nm"
    i2d_str = _fmt_opt(m.i_2d_i_g, ".2f")
    id_str = _fmt_opt(m.i_d_i_g, ".2f")
    id_idp_str = _fmt_opt(m.i_d_i_dp, ".2f")
    stokes_g = (
        f"{float(raman_shift_to_stokes_nm(laser, m.omega_g_cm1)):.1f}nm"
        if m.omega_g_cm1 is not None
        else "not detectable"
    )
    summary = (
        f"{m.stage}\n"
        f"I_2D/I_G={i2d_str} | I_D/I_G={id_str}\n"
        f"I_D/I_D'={id_idp_str} | L_D={ld_str}\n"
        f"w_G={_fmt_opt(m.omega_g_cm1)}, w_2D={_fmt_opt(m.omega_2d_cm1)}\n"
        f"FWHM_2D={_fmt_opt(m.fwhm_2d_cm1)} | lam'_G={stokes_g}"
    )
    ax_2d.text(
        0.98,
        0.97,
        summary,
        transform=ax_2d.transAxes,
        ha="right",
        va="top",
        fontsize=6.8,
        family="monospace",
        bbox=dict(
            boxstyle="round,pad=0.28",
            facecolor="#dcfce7",
            edgecolor="#16a34a",
            alpha=0.92,
        ),
    )

    fig.subplots_adjust(left=0.075, right=0.975, top=0.83, bottom=0.09)
    return fig
