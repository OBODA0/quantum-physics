"""Generate publication-quality figures for the Assignment 5 PDF report."""

from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np

from ramansim import (
    SUPPORTED_LASERS_NM,
    RamanInputs,
    antistokes_delta_lambda_nm,
    notch_filter_transmission,
    simulate_raman,
    stokes_delta_lambda_nm,
    whiteboard_verification,
)

HERE = pathlib.Path(__file__).resolve().parent
FIG_DIR = HERE / "figures"
DPI = 280


def make_fig0_optical_diagram() -> None:
    """Figure 0: Clean optical chain block diagram matching the whiteboard."""
    fig, ax = plt.subplots(figsize=(10.5, 2.75), dpi=DPI)
    ax.set_xlim(0.0, 12.6)
    ax.set_ylim(0.0, 3.1)
    ax.axis("off")

    blocks = [
        (0.2, 1.05, 1.55, 1.15, "#dbeafe", "#1d4ed8", "Laser\n$\\lambda_0, k_0=2\\pi/\\lambda_0$"),
        (2.2, 1.15, 1.30, 0.95, "#f1f5f9", "#475569", "Excitation\nObjective"),
        (3.95, 1.00, 1.85, 1.25, "#dcfce7", "#15803d", "Graphene Sample\n1-10L Bernal\nVac / Imp (0-10%)"),
        (6.25, 1.15, 1.30, 0.95, "#f1f5f9", "#475569", "Collection\nObjective"),
        (8.0, 1.00, 1.85, 1.25, "#fee2e2", "#b91c1c", "Notch Filter\nBlocks $\\lambda_0$\n(OD 6 Rayleigh)"),
        (10.3, 1.00, 2.05, 1.25, "#ede9fe", "#6d28d9", "Spectrometer\n$I$ vs $\\Delta\\lambda=\\lambda'-\\lambda_0$\n(Stokes + Anti-Stokes)"),
    ]
    for x, y, w, h, fc, ec, text in blocks:
        box = patches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.12",
            facecolor=fc, edgecolor=ec, lw=1.6,
        )
        ax.add_patch(box)
        ax.text(x + w / 2.0, y + h / 2.0, text, ha="center", va="center", fontsize=8.1, color="#0f172a")

    arrows = [
        (1.78, 2.17, "$\\lambda_0$"),
        (3.53, 3.92, "$\\lambda_0$"),
        (5.83, 6.22, "$\\lambda_0, \\lambda_0\\pm\\Delta\\lambda$"),
        (7.58, 7.97, "$\\lambda_0, \\lambda_0\\pm\\Delta\\lambda$"),
        (9.88, 10.27, "$\\lambda_0-\\Delta\\lambda$\n$\\lambda_0+\\Delta\\lambda$"),
    ]
    for x0, x1, lbl in arrows:
        ax.annotate(
            "", xy=(x1, 1.62), xytext=(x0, 1.62),
            arrowprops=dict(arrowstyle="-|>", color="#1e293b", lw=1.5),
        )
        ax.text((x0 + x1) / 2.0, 2.42, lbl, ha="center", va="bottom", fontsize=7.4, color="#334155")

    ax.text(
        6.3, 0.25,
        "Whiteboard optical chain: elastic Rayleigh line ($\\lambda_0$) is attenuated ~10$^6\\times$ while "
        "anti-Stokes ($\\lambda_0 - |\\Delta\\lambda_{AS}|$) and Stokes ($\\lambda_0 + \\Delta\\lambda_S$) pass >99.8%.",
        ha="center", va="center", fontsize=8.0, style="italic", color="#475569",
    )
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig0_optical_diagram.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def make_fig1_optical_conversion() -> None:
    """Figure 1: Signed Stokes & anti-Stokes wavelength shift + OD-6 filter."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.0), dpi=DPI)
    shifts = np.linspace(200.0, 3500.0, 800)

    colors = {500.0: "#dc2626", 514.5: "#d97706", 532.0: "#059669", 632.8: "#2563eb"}
    for lam in SUPPORTED_LASERS_NM:
        ax1.plot(shifts, stokes_delta_lambda_nm(lam, shifts), lw=1.7, color=colors[lam],
                 label=rf"$\lambda_0 = {lam:.1f}$ nm (Stokes)")
        ax1.plot(shifts, antistokes_delta_lambda_nm(lam, shifts), lw=1.1, ls="--", color=colors[lam])

    wb = whiteboard_verification()
    ax1.scatter([wb["shift_cm1"]], [wb["delta_lambda_nm"]], color="#111827", s=48, zorder=6)
    ax1.scatter([wb["shift_cm1"]], [wb["delta_lambda_as_nm"]], color="#111827", s=48, marker="s", zorder=6)
    ax1.annotate(
        f"Stokes: +{wb['delta_lambda_nm']:.2f} nm\nAnti-Stokes: {wb['delta_lambda_as_nm']:.2f} nm",
        xy=(wb["shift_cm1"], wb["delta_lambda_nm"]),
        xytext=(1450.0, 80.0),
        fontsize=7.8,
        arrowprops=dict(arrowstyle="->", color="#111827", lw=1.0),
        bbox=dict(boxstyle="round,pad=0.3", fc="#fef3c7", ec="#d97706"),
    )
    ax1.axhline(0.0, color="#64748b", lw=0.9)
    ax1.set_xlabel(r"Raman shift magnitude $|\Delta\tilde{\nu}|$ ($\mathrm{cm}^{-1}$)", fontsize=9.2)
    ax1.set_ylabel(r"Signed shift $\Delta\lambda = \lambda' - \lambda_0$ (nm)", fontsize=9.2)
    ax1.set_title("Stokes (+) and Anti-Stokes (-) Wavelength Shifts", fontsize=9.8)
    ax1.grid(True, ls="--", alpha=0.35)
    ax1.legend(loc="lower left", fontsize=7.5, framealpha=0.92)

    low_shift = np.linspace(-350.0, 350.0, 700)
    trans = notch_filter_transmission(low_shift)
    ax2.semilogy(low_shift, trans, color="#1d4ed8", lw=2.0, label="OD-6 Notch Filter")
    ax2.axvspan(-200.0, 200.0, color="#fee2e2", alpha=0.45, label="Rayleigh rejection zone")
    ax2.axhline(1.0e-6, color="#dc2626", ls=":", lw=1.1, label="OD-6 floor ($10^{-6}$)")
    ax2.set_xlim(-350.0, 350.0)
    ax2.set_ylim(3.0e-7, 2.0)
    ax2.set_xlabel(r"Signed Raman shift $\Delta\tilde{\nu}$ ($\mathrm{cm}^{-1}$)", fontsize=9.2)
    ax2.set_ylabel("Transmission (log scale)", fontsize=9.2)
    ax2.set_title("Symmetric Rayleigh-Blocking Notch Filter", fontsize=9.8)
    ax2.grid(True, which="both", ls="--", alpha=0.35)
    ax2.legend(loc="lower right", fontsize=7.8, framealpha=0.92)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_optical_conversion.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def make_fig1b_rayleigh_antistokes() -> None:
    """Figure 1b: Before vs. after Rayleigh filter & anti-Stokes at 300 K vs 600 K."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.1), dpi=DPI)
    r300 = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.2, laser_nm=532.0, temperature_k=300.0))
    r600 = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.2, laser_nm=532.0, temperature_k=600.0))

    floor = 1.0e-7
    ax1.semilogy(r300.full_delta_lambda_nm, np.maximum(r300.full_unfiltered, floor),
                 color="#94a3b8", lw=1.2, ls="--", label="Before filter (300 K)")
    ax1.semilogy(r300.full_delta_lambda_nm, np.maximum(r300.full_filtered, floor),
                 color="#1d4ed8", lw=1.6, label="After filter (300 K)")
    ax1.semilogy(r600.full_delta_lambda_nm, np.maximum(r600.full_filtered, floor),
                 color="#dc2626", lw=1.4, alpha=0.85, label="After filter (600 K)")
    ax1.axvline(0.0, color="#475569", ls=":", lw=1.0)
    ax1.set_ylim(floor, 3.0e5)
    ax1.set_xlabel(r"Signed $\Delta\lambda = \lambda' - \lambda_0$ (nm) at 532 nm", fontsize=9.0)
    ax1.set_ylabel("Intensity (arb. units, log)", fontsize=9.0)
    ax1.set_title("Anti-Stokes, Rayleigh & Stokes (Log Scale)", fontsize=9.8)
    ax1.grid(True, which="both", ls="--", alpha=0.35)
    ax1.legend(loc="upper left", fontsize=7.6, framealpha=0.92)

    # Panel B: Linear view before vs after filter (clipped to show Stokes bands)
    ax2.plot(r300.full_delta_lambda_nm, r300.full_unfiltered, color="#94a3b8", ls="--",
             lw=1.3, label="Before filter (Rayleigh = 10$^5$, off-scale)")
    ax2.plot(r300.full_delta_lambda_nm, r300.full_filtered, color="#0f172a", lw=1.6,
             label="After OD-6 filter (Stokes bands revealed)")
    ax2.axvline(0.0, color="#dc2626", ls=":", lw=1.0)
    ax2.set_xlim(-60.0, 125.0)
    ax2.set_ylim(0.0, 4.6)
    ax2.set_xlabel(r"Signed $\Delta\lambda = \lambda' - \lambda_0$ (nm) at 532 nm", fontsize=9.0)
    ax2.set_ylabel("Intensity (arb. units, linear)", fontsize=9.0)
    ax2.set_title("Linear Scale: Filter Uncovers Raman Spectrum", fontsize=9.8)
    ax2.grid(True, ls="--", alpha=0.35)
    ax2.legend(loc="upper left", fontsize=7.6, framealpha=0.92)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1b_rayleigh_antistokes.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def make_fig2_layer_evolution() -> None:
    """Figure 2: Layer-dependent spectra (1-10L), 2D lineshape, and metrics."""
    fig = plt.figure(figsize=(10.5, 6.4), dpi=DPI)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1.0], hspace=0.40, wspace=0.44)
    ax_spec = fig.add_subplot(gs[0, 0])
    ax_2d = fig.add_subplot(gs[0, 1])
    ax_ratio = fig.add_subplot(gs[1, 0])
    ax_pos = fig.add_subplot(gs[1, 1])

    selected = [1, 2, 3, 5, 10]
    palette = ["#2563eb", "#059669", "#d97706", "#7c3aed", "#dc2626"]

    for idx, (n, col) in enumerate(zip(selected, palette)):
        res = simulate_raman(RamanInputs(layers=n))
        y_norm = res.intensity / float(res.components["G"].max())
        offset = idx * 2.8
        ax_spec.plot(res.shift_cm1, y_norm + offset, color=col, lw=1.5)
        ax_spec.text(3040, offset + 0.35, f"{n}L", color=col, fontsize=8.4, fontweight="bold")
    ax_spec.set_xlim(1200.0, 3200.0)
    ax_spec.set_xlabel(r"Raman shift ($\mathrm{cm}^{-1}$)", fontsize=9.0)
    ax_spec.set_ylabel("Normalized intensity (offset)", fontsize=9.0)
    ax_spec.set_title("Pristine Bernal Graphene (G-Normalized)", fontsize=9.8)
    ax_spec.grid(True, ls="--", alpha=0.35)

    for n, col in zip(selected, palette):
        res = simulate_raman(RamanInputs(layers=n))
        mask = (res.shift_cm1 >= 2580.0) & (res.shift_cm1 <= 2820.0)
        y2d = res.components["2D"][mask]
        ax_2d.plot(
            res.shift_cm1[mask],
            y2d / float(y2d.max()),
            color=col,
            lw=1.7,
            label=f"{n}L (FWHM={res.metrics.fwhm_2d_cm1:.1f})",
        )
    ax_2d.set_xlim(2580.0, 2820.0)
    ax_2d.set_xlabel(r"Raman shift ($\mathrm{cm}^{-1}$)", fontsize=9.0)
    ax_2d.set_ylabel("2D peak (normalized)", fontsize=9.0)
    ax_2d.set_title("2D Band Splitting & Blueshift (1L to 10L)", fontsize=9.8)
    ax_2d.grid(True, ls="--", alpha=0.35)
    ax_2d.legend(loc="upper left", fontsize=7.6, framealpha=0.92)

    layers_all = list(range(1, 11))
    all_res = [simulate_raman(RamanInputs(layers=n)) for n in layers_all]
    i2d_ig = [r.metrics.i_2d_i_g for r in all_res]
    fwhm_2d = [r.metrics.fwhm_2d_cm1 for r in all_res]
    omega_g = [r.metrics.omega_g_cm1 for r in all_res]
    omega_2d = [r.metrics.omega_2d_cm1 for r in all_res]

    ax_ratio.plot(layers_all, i2d_ig, "o-", color="#2563eb", lw=1.8)
    ax_ratio.set_xlabel("Number of graphene layers $N$", fontsize=9.0)
    ax_ratio.set_ylabel(r"$I_{2D}/I_G$ peak ratio", color="#2563eb", fontsize=9.0)
    ax_ratio.tick_params(axis="y", labelcolor="#2563eb")
    ax_ratio.set_xticks(layers_all)
    ax_ratio.grid(True, ls="--", alpha=0.35)
    ax_ratio_r = ax_ratio.twinx()
    ax_ratio_r.plot(layers_all, fwhm_2d, "s--", color="#dc2626", lw=1.6)
    ax_ratio_r.set_ylabel(r"$\mathrm{FWHM}_{2D}$ ($\mathrm{cm}^{-1}$)", color="#dc2626", fontsize=9.0)
    ax_ratio_r.tick_params(axis="y", labelcolor="#dc2626")
    ax_ratio.set_title(r"$I_{2D}/I_G$ Ratio and Monotonic $\mathrm{FWHM}_{2D}$", fontsize=9.8)

    ax_pos.plot(layers_all, omega_g, "o-", color="#059669", lw=1.8)
    ax_pos.set_xlabel("Number of graphene layers $N$", fontsize=9.0)
    ax_pos.set_ylabel(r"$\omega_G$ ($\mathrm{cm}^{-1}$)", color="#059669", fontsize=9.0)
    ax_pos.tick_params(axis="y", labelcolor="#059669")
    ax_pos.set_xticks(layers_all)
    ax_pos.grid(True, ls="--", alpha=0.35)
    ax_pos_r = ax_pos.twinx()
    ax_pos_r.plot(layers_all, omega_2d, "d--", color="#7c3aed", lw=1.6)
    ax_pos_r.set_ylabel(r"$\omega_{2D}$ ($\mathrm{cm}^{-1}$)", color="#7c3aed", fontsize=9.0)
    ax_pos_r.tick_params(axis="y", labelcolor="#7c3aed")
    ax_pos.set_title(r"G-Band Redshift (Wang 2009) & 2D Blueshift", fontsize=9.8)

    fig.savefig(FIG_DIR / "fig2_layer_evolution.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def make_fig3_vacancy_lucchese() -> None:
    """Figure 3: Vacancy sweep spectra + Lucchese Stage 1 -> Stage 2 curve."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.2), dpi=DPI)

    vac_levels = [0.0, 0.05, 0.25, 1.0, 3.0, 10.0]
    cols = ["#111827", "#2563eb", "#059669", "#d97706", "#dc2626", "#7c3aed"]
    for idx, (vp, col) in enumerate(zip(vac_levels, cols)):
        res = simulate_raman(RamanInputs(layers=1, vacancy_pct=vp))
        y_norm = res.intensity / float(res.components["G"].max())
        offset = idx * 3.1
        ax1.plot(res.shift_cm1, y_norm + offset, color=col, lw=1.4)
        ax1.text(2120.0, offset + 0.45, f"Vac = {vp:.2f}%", color=col, fontsize=8.0, fontweight="bold")
    ax1.set_xlim(1050.0, 3150.0)
    ax1.set_xlabel(r"Raman shift ($\mathrm{cm}^{-1}$)", fontsize=9.2)
    ax1.set_ylabel("G-normalized intensity (offset)", fontsize=9.2)
    ax1.set_title("Monolayer Graphene vs. Vacancy Percentage", fontsize=9.8)
    ax1.grid(True, ls="--", alpha=0.35)

    pct_grid = np.geomspace(0.005, 10.0, 180)
    l_colors = {500.0: "#dc2626", 532.0: "#059669", 632.8: "#2563eb"}
    for lam, col in l_colors.items():
        id_ig = [
            simulate_raman(RamanInputs(layers=1, vacancy_pct=float(p), laser_nm=lam)).metrics.i_d_i_g or 0.0
            for p in pct_grid
        ]
        ax2.semilogx(pct_grid, id_ig, lw=1.9, color=col, label=rf"$\lambda_0 = {lam:.1f}$ nm")

    ax2.axvline(0.29, color="#475569", ls=":", lw=1.2)
    ax2.text(0.03, 5.1, "Stage 1\n($L_D > 3$ nm)", fontsize=8.2, color="#334155")
    ax2.text(1.4, 5.1, "Stage 2\n($C_S$ fixed)", fontsize=8.2, color="#334155")
    ax2.set_xlabel("Vacancy defect percentage (%)", fontsize=9.2)
    ax2.set_ylabel(r"$I_D / I_G$ peak ratio", fontsize=9.2)
    ax2.set_title(r"Lucchese Turnover & Cancado $E_L^{-4}$ Scaling", fontsize=9.8)
    ax2.grid(True, which="both", ls="--", alpha=0.35)
    ax2.legend(loc="lower left", fontsize=8.0, framealpha=0.92)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_vacancy_lucchese.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def make_fig4_vacancy_vs_impurity() -> None:
    """Figure 4: Vacancy vs. Large Impurity contrast + m_imp=4 vs m_imp=1 sensitivity."""
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(11.2, 3.8), dpi=DPI)

    r_vac = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.25))
    r_imp = simulate_raman(RamanInputs(layers=1, impurity_pct=0.25))
    r_mix = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.25, impurity_pct=0.25))

    mask = (r_vac.shift_cm1 >= 1200.0) & (r_vac.shift_cm1 <= 1720.0)
    ax1.plot(r_vac.shift_cm1[mask], r_vac.intensity[mask], color="#dc2626", lw=1.6, label="0.25% Vac")
    ax1.plot(r_imp.shift_cm1[mask], r_imp.intensity[mask], color="#2563eb", lw=1.6, label="0.25% Imp")
    ax1.plot(r_mix.shift_cm1[mask], r_mix.intensity[mask], color="#059669", ls="--", lw=1.4, label="Mixed")
    ax1.set_xlim(1200.0, 1720.0)
    ax1.set_xlabel(r"Raman shift ($\mathrm{cm}^{-1}$)", fontsize=8.8)
    ax1.set_ylabel("Intensity (arb. units)", fontsize=8.8)
    ax1.set_title("D / G / D' Contrast (0.25%)", fontsize=9.3)
    ax1.grid(True, ls="--", alpha=0.35)
    ax1.legend(loc="upper right", fontsize=7.4, framealpha=0.92)

    pcts = np.linspace(0.0, 10.0, 50)
    wg_vac = [simulate_raman(RamanInputs(layers=1, vacancy_pct=float(p))).metrics.omega_g_cm1 for p in pcts]
    wg_imp = [simulate_raman(RamanInputs(layers=1, impurity_pct=float(p))).metrics.omega_g_cm1 for p in pcts]
    ax2.plot(pcts, wg_vac, color="#dc2626", lw=1.8, label=r"Vac ($I_D/I_{D'}\approx 7$)")
    ax2.plot(pcts, wg_imp, color="#2563eb", lw=1.8, label=r"Imp ($I_D/I_{D'}\approx 3.5$)")
    ax2.axhline(wg_vac[0], color="#64748b", ls=":", lw=1.0)
    ax2.set_xlabel("Defect percentage (%)", fontsize=8.8)
    ax2.set_ylabel(r"$\omega_G$ ($\mathrm{cm}^{-1}$)", fontsize=8.8)
    ax2.set_title("G-Band Shift Contrast", fontsize=9.3)
    ax2.grid(True, ls="--", alpha=0.35)
    ax2.legend(loc="lower left", fontsize=7.4, framealpha=0.92)

    # Panel C: m_imp = 4 (cluster footprint) vs m_imp = 1 (single-site counting)
    p_grid = np.geomspace(0.01, 10.0, 120)
    id_m4 = [
        simulate_raman(RamanInputs(layers=1, impurity_pct=float(p), impurity_footprint_sites=4.0)).metrics.i_d_i_g or 0.0
        for p in p_grid
    ]
    id_m1 = [
        simulate_raman(RamanInputs(layers=1, impurity_pct=float(p), impurity_footprint_sites=1.0)).metrics.i_d_i_g or 0.0
        for p in p_grid
    ]
    ax3.semilogx(p_grid, id_m4, color="#2563eb", lw=1.9, label=r"$m_{\mathrm{imp}}=4$ (default cluster)")
    ax3.semilogx(p_grid, id_m1, color="#d97706", lw=1.9, ls="--", label=r"$m_{\mathrm{imp}}=1$ (single-site)")
    ax3.set_ylim(0.0, max(max(id_m4), max(id_m1)) * 1.38)
    ax3.set_xlabel("Large impurity percentage (%)", fontsize=8.8)
    ax3.set_ylabel(r"$I_D / I_G$ peak ratio", fontsize=8.8)
    ax3.set_title(r"Impurity Definition ($m_{\mathrm{imp}}$ Sensitivity)", fontsize=9.3)
    ax3.grid(True, which="both", ls="--", alpha=0.35)
    ax3.legend(loc="upper right", fontsize=7.3, framealpha=0.95)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_vacancy_vs_impurity.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def make_fig5_combined_heatmaps() -> None:
    """Figure 5: Combined heatmaps — Layers (1-10) x Vacancy % and Vacancy x Impurity."""
    # Grid A: Layers (1..10) x Vacancy (0..10%) at impurity = 0.25%
    layers_vals = list(range(1, 11))
    vac_vals = np.linspace(0.0, 10.0, 21)
    n_l, n_v = len(layers_vals), len(vac_vals)
    mat_wg = np.full((n_l, n_v), np.nan)
    mat_w2d = np.full((n_l, n_v), np.nan)
    mat_id = np.full((n_l, n_v), np.nan)
    mat_i2d = np.full((n_l, n_v), np.nan)

    for i, lay in enumerate(layers_vals):
        for j, vp in enumerate(vac_vals):
            m = simulate_raman(RamanInputs(layers=lay, vacancy_pct=float(vp), impurity_pct=0.25)).metrics
            if m.omega_g_cm1 is not None:
                mat_wg[i, j] = m.omega_g_cm1
            if m.omega_2d_cm1 is not None:
                mat_w2d[i, j] = m.omega_2d_cm1
            if m.i_d_i_g is not None:
                mat_id[i, j] = m.i_d_i_g
            if m.i_2d_i_g is not None:
                mat_i2d[i, j] = m.i_2d_i_g

    fig, axes = plt.subplots(2, 2, figsize=(10.6, 6.2), dpi=DPI)
    panels = [
        (axes[0, 0], mat_wg, r"G-band $\omega_G$ ($\mathrm{cm}^{-1}$)", "viridis"),
        (axes[0, 1], mat_w2d, r"2D-band $\omega_{2D}$ ($\mathrm{cm}^{-1}$, gray=undetectable)", "plasma"),
        (axes[1, 0], mat_id, r"Defect ratio $I_D / I_G$", "magma"),
        (axes[1, 1], mat_i2d, r"Layer/disorder ratio $I_{2D} / I_G$", "cividis"),
    ]
    for ax, data, title, cmap_name in panels:
        cmap = plt.get_cmap(cmap_name).copy()
        cmap.set_bad(color="#cbd5e1")
        im = ax.imshow(
            data, origin="lower", aspect="auto", cmap=cmap,
            extent=[vac_vals[0], vac_vals[-1], 0.5, 10.5],
        )
        ax.set_yticks(layers_vals)
        ax.set_xlabel("Vacancy percentage (%) [at 0.25% impurity]", fontsize=8.6)
        ax.set_ylabel("Graphene layers $N$", fontsize=8.6)
        ax.set_title(title, fontsize=9.3)
        fig.colorbar(im, ax=ax, pad=0.02, fraction=0.046)

    fig.suptitle(
        "Combined Sweep: Layers (1-10) x Vacancy (0-10%) at 0.25% Large Impurity (532 nm)",
        fontsize=10.4, fontweight="bold", y=0.99,
    )
    fig.tight_layout(rect=[0.0, 0.0, 1.0, 0.96])
    fig.savefig(FIG_DIR / "fig5_combined_heatmaps.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)

    # Grid B: Vacancy (0..10%) x Large Impurity (0..10%) at 1L
    imp_vals = np.linspace(0.0, 10.0, 21)
    m_wg = np.full((len(imp_vals), len(vac_vals)), np.nan)
    m_w2d = np.full((len(imp_vals), len(vac_vals)), np.nan)
    m_id = np.full((len(imp_vals), len(vac_vals)), np.nan)
    m_i2d = np.full((len(imp_vals), len(vac_vals)), np.nan)

    for i, ip in enumerate(imp_vals):
        for j, vp in enumerate(vac_vals):
            m = simulate_raman(RamanInputs(layers=1, vacancy_pct=float(vp), impurity_pct=float(ip))).metrics
            if m.omega_g_cm1 is not None:
                m_wg[i, j] = m.omega_g_cm1
            if m.omega_2d_cm1 is not None:
                m_w2d[i, j] = m.omega_2d_cm1
            m_id[i, j] = m.i_d_i_g if m.i_d_i_g is not None else 0.0
            if m.i_2d_i_g is not None:
                m_i2d[i, j] = m.i_2d_i_g

    fig2, axes2 = plt.subplots(2, 2, figsize=(10.6, 6.2), dpi=DPI)
    panels2 = [
        (axes2[0, 0], m_wg, r"G-band $\omega_G$ ($\mathrm{cm}^{-1}$)", "coolwarm"),
        (axes2[0, 1], m_w2d, r"2D-band $\omega_{2D}$ ($\mathrm{cm}^{-1}$, gray=undetectable)", "plasma"),
        (axes2[1, 0], m_id, r"Defect ratio $I_D / I_G$", "magma"),
        (axes2[1, 1], m_i2d, r"2D attenuation $I_{2D} / I_G$", "cividis"),
    ]
    for ax, data, title, cmap_name in panels2:
        cmap = plt.get_cmap(cmap_name).copy()
        cmap.set_bad(color="#cbd5e1")
        im = ax.imshow(
            data, origin="lower", aspect="auto", cmap=cmap,
            extent=[vac_vals[0], vac_vals[-1], imp_vals[0], imp_vals[-1]],
        )
        ax.set_xlabel("Vacancy percentage (%)", fontsize=8.6)
        ax.set_ylabel("Large impurity percentage (%)", fontsize=8.6)
        ax.set_title(title, fontsize=9.3)
        fig2.colorbar(im, ax=ax, pad=0.02, fraction=0.046)

    fig2.suptitle(
        "Combined Defect Map: Vacancy (0-10%) x Large Impurity (0-10%) for 1L Graphene (532 nm)",
        fontsize=10.4, fontweight="bold", y=0.99,
    )
    fig2.tight_layout(rect=[0.0, 0.0, 1.0, 0.96])
    fig2.savefig(FIG_DIR / "fig6_vac_imp_heatmaps.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig2)


def make_fig7_laser_dispersion() -> None:
    """Figure 7: Laser dispersion in cm^-1 vs. Stokes wavelength Delta_lambda."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.0), dpi=DPI)
    colors = {500.0: "#dc2626", 514.5: "#d97706", 532.0: "#059669", 632.8: "#2563eb"}

    for lam in SUPPORTED_LASERS_NM:
        res = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.2, laser_nm=lam))
        ax1.plot(res.shift_cm1, res.intensity, color=colors[lam], lw=1.4, label=f"{lam:.1f} nm")
        ax2.plot(res.delta_lambda_nm, res.intensity, color=colors[lam], lw=1.4, label=f"{lam:.1f} nm")

    ax1.set_xlim(1200.0, 3050.0)
    ax1.set_xlabel(r"Raman shift $\Delta\tilde{\nu}$ ($\mathrm{cm}^{-1}$)", fontsize=9.2)
    ax1.set_ylabel("Intensity (arb. units)", fontsize=9.2)
    ax1.set_title("Dispersion in Raman Shift (1L, 0.2% Vacancy)", fontsize=9.8)
    ax1.grid(True, ls="--", alpha=0.35)
    ax1.legend(loc="upper right", fontsize=8.0, framealpha=0.92)

    ax2.set_xlim(30.0, 155.0)
    ax2.set_xlabel(r"Stokes shift $\Delta\lambda = \lambda' - \lambda_0$ (nm)", fontsize=9.2)
    ax2.set_ylabel("Intensity (arb. units)", fontsize=9.2)
    ax2.set_title("Same Spectra on Spectrometer Wavelength Axis", fontsize=9.8)
    ax2.grid(True, ls="--", alpha=0.35)
    ax2.legend(loc="upper right", fontsize=8.0, framealpha=0.92)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig7_laser_dispersion.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    make_fig0_optical_diagram()
    make_fig1_optical_conversion()
    make_fig1b_rayleigh_antistokes()
    make_fig2_layer_evolution()
    make_fig3_vacancy_lucchese()
    make_fig4_vacancy_vs_impurity()
    make_fig5_combined_heatmaps()
    make_fig7_laser_dispersion()
    print(f"Generated all 9 scientific figures in {FIG_DIR}")


if __name__ == "__main__":
    main()
