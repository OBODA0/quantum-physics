"""Generate publication-quality figures for the Assignment 5 PDF report."""

from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ramansim import (
    SUPPORTED_LASERS_NM,
    RamanInputs,
    notch_filter_transmission,
    simulate_raman,
    stokes_delta_lambda_nm,
    whiteboard_verification,
)

HERE = pathlib.Path(__file__).resolve().parent
FIG_DIR = HERE / "figures"
DPI = 280


def make_fig1_optical_conversion() -> None:
    """Figure 1: Stokes wavelength shift vs. Raman shift + Rayleigh filter."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0), dpi=DPI)
    shifts = np.linspace(200.0, 3500.0, 800)

    colors = {500.0: "#dc2626", 514.5: "#d97706", 532.0: "#059669", 632.8: "#2563eb"}
    for lam in SUPPORTED_LASERS_NM:
        dlam = stokes_delta_lambda_nm(lam, shifts)
        ax1.plot(shifts, dlam, lw=1.8, color=colors[lam], label=rf"$\lambda_0 = {lam:.1f}$ nm")

    wb = whiteboard_verification()
    ax1.scatter(
        [wb["shift_cm1"]],
        [wb["delta_lambda_nm"]],
        color="#111827",
        s=52,
        zorder=6,
        label=f"Whiteboard check ({wb['delta_lambda_nm']:.2f} nm)",
    )
    ax1.annotate(
        f"500 nm, 1000 cm$^{{-1}}$\n$\\Delta\\lambda = 10^4/380 = {wb['delta_lambda_nm']:.2f}$ nm",
        xy=(wb["shift_cm1"], wb["delta_lambda_nm"]),
        xytext=(1280.0, 22.0),
        fontsize=8.0,
        arrowprops=dict(arrowstyle="->", color="#111827", lw=1.0),
        bbox=dict(boxstyle="round,pad=0.3", fc="#fef3c7", ec="#d97706"),
    )
    ax1.set_xlabel(r"Raman shift $\Delta\tilde{\nu}$ ($\mathrm{cm}^{-1}$)", fontsize=9.5)
    ax1.set_ylabel(r"Stokes shift $\Delta\lambda = \lambda' - \lambda_0$ (nm)", fontsize=9.5)
    ax1.set_title("Stokes Wavelength Conversion Across Lasers", fontsize=10.0)
    ax1.grid(True, ls="--", alpha=0.35)
    ax1.legend(loc="upper left", fontsize=8.0, framealpha=0.9)

    # Panel B: Rayleigh filter response near 0-400 cm^-1
    low_shift = np.linspace(0.0, 450.0, 500)
    trans = notch_filter_transmission(low_shift)
    ax2.plot(low_shift, trans * 100.0, color="#1d4ed8", lw=2.0, label="Edge/Notch filter")
    ax2.axvspan(0.0, 200.0, color="#fee2e2", alpha=0.45, label="Rayleigh rejection zone")
    ax2.axvline(200.0, color="#dc2626", ls="--", lw=1.2, label="Window start (200 cm$^{-1}$)")
    ax2.set_xlim(0.0, 450.0)
    ax2.set_ylim(-2.0, 106.0)
    ax2.set_xlabel(r"Raman shift $\Delta\tilde{\nu}$ ($\mathrm{cm}^{-1}$)", fontsize=9.5)
    ax2.set_ylabel("Filter transmission (%)", fontsize=9.5)
    ax2.set_title("Rayleigh Blocking Filter Response", fontsize=10.0)
    ax2.grid(True, ls="--", alpha=0.35)
    ax2.legend(loc="lower right", fontsize=8.0, framealpha=0.9)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_optical_conversion.png", dpi=DPI, bbox_inches="tight")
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

    # Panel A: Stacked spectra normalized to G peak
    for idx, (n, col) in enumerate(zip(selected, palette)):
        res = simulate_raman(RamanInputs(layers=n))
        y_norm = res.intensity / float(res.components["G"].max())
        offset = idx * 2.8
        ax_spec.plot(res.shift_cm1, y_norm + offset, color=col, lw=1.5, label=f"{n}L")
        ax_spec.text(3050, offset + 0.35, f"{n}L", color=col, fontsize=8.5, fontweight="bold")
    ax_spec.set_xlim(1200.0, 3200.0)
    ax_spec.set_xlabel(r"Raman shift ($\mathrm{cm}^{-1}$)", fontsize=9.0)
    ax_spec.set_ylabel("Normalized intensity (offset)", fontsize=9.0)
    ax_spec.set_title("Pristine Bernal Graphene (G-Normalized)", fontsize=9.8)
    ax_spec.grid(True, ls="--", alpha=0.35)

    # Panel B: 2D lineshape comparison (normalized to 2D peak)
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
    ax_2d.legend(loc="upper left", fontsize=7.6, framealpha=0.9)

    # Panels C & D: Quantitative metrics across all N = 1..10
    layers_all = list(range(1, 11))
    all_res = [simulate_raman(RamanInputs(layers=n)) for n in layers_all]
    i2d_ig = [r.metrics.i_2d_i_g for r in all_res]
    fwhm_2d = [r.metrics.fwhm_2d_cm1 for r in all_res]
    omega_g = [r.metrics.omega_g_cm1 for r in all_res]
    omega_2d = [r.metrics.omega_2d_cm1 for r in all_res]

    ax_ratio.plot(layers_all, i2d_ig, "o-", color="#2563eb", lw=1.8, label=r"$I_{2D}/I_G$")
    ax_ratio.set_xlabel("Number of graphene layers $N$", fontsize=9.0)
    ax_ratio.set_ylabel(r"$I_{2D}/I_G$ peak ratio", color="#2563eb", fontsize=9.0)
    ax_ratio.tick_params(axis="y", labelcolor="#2563eb")
    ax_ratio.set_xticks(layers_all)
    ax_ratio.grid(True, ls="--", alpha=0.35)
    ax_ratio_r = ax_ratio.twinx()
    ax_ratio_r.plot(layers_all, fwhm_2d, "s--", color="#dc2626", lw=1.6, label="FWHM$_{2D}$")
    ax_ratio_r.set_ylabel(r"$\mathrm{FWHM}_{2D}$ ($\mathrm{cm}^{-1}$)", color="#dc2626", fontsize=9.0)
    ax_ratio_r.tick_params(axis="y", labelcolor="#dc2626")
    ax_ratio.set_title(r"$I_{2D}/I_G$ Ratio and 2D Width vs. Layers", fontsize=9.8)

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
    ax_pos.set_title(r"G-Band Redshift and 2D-Band Blueshift", fontsize=9.8)

    fig.savefig(FIG_DIR / "fig2_layer_evolution.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def make_fig3_vacancy_lucchese() -> None:
    """Figure 3: Vacancy sweep spectra + Lucchese Stage 1 -> Stage 2 curve."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.3), dpi=DPI)

    vac_levels = [0.0, 0.05, 0.25, 1.0, 3.0, 10.0]
    cols = ["#111827", "#2563eb", "#059669", "#d97706", "#dc2626", "#7c3aed"]
    for idx, (vp, col) in enumerate(zip(vac_levels, cols)):
        res = simulate_raman(RamanInputs(layers=1, vacancy_pct=vp))
        y_norm = res.intensity / float(res.components["G"].max())
        offset = idx * 3.1
        ax1.plot(res.shift_cm1, y_norm + offset, color=col, lw=1.4)
        ax1.text(2150.0, offset + 0.45, f"Vac = {vp:.2f}%", color=col, fontsize=8.0, fontweight="bold")
    ax1.set_xlim(1050.0, 3150.0)
    ax1.set_xlabel(r"Raman shift ($\mathrm{cm}^{-1}$)", fontsize=9.2)
    ax1.set_ylabel("G-normalized intensity (offset)", fontsize=9.2)
    ax1.set_title("Monolayer Graphene vs. Vacancy Percentage", fontsize=9.8)
    ax1.grid(True, ls="--", alpha=0.35)

    # Panel B: Lucchese Stage 1 -> Stage 2 across laser wavelengths
    pct_grid = np.geomspace(0.005, 10.0, 200)
    l_colors = {500.0: "#dc2626", 532.0: "#059669", 632.8: "#2563eb"}
    for lam, col in l_colors.items():
        id_ig = [
            simulate_raman(RamanInputs(layers=1, vacancy_pct=float(p), laser_nm=lam)).metrics.i_d_i_g
            for p in pct_grid
        ]
        ax2.semilogx(pct_grid, id_ig, lw=1.9, color=col, label=rf"$\lambda_0 = {lam:.1f}$ nm")

    ax2.axvline(0.29, color="#475569", ls=":", lw=1.2)
    ax2.text(0.03, 5.1, "Stage 1\n($L_D > 3$ nm)", fontsize=8.2, color="#334155")
    ax2.text(1.4, 5.1, "Stage 2\n($L_D < 3$ nm)", fontsize=8.2, color="#334155")
    ax2.set_xlabel("Vacancy defect percentage (%)", fontsize=9.2)
    ax2.set_ylabel(r"$I_D / I_G$ peak ratio", fontsize=9.2)
    ax2.set_title(r"Lucchese Turnover & Cancado $E_L^{-4}$ Scaling", fontsize=9.8)
    ax2.grid(True, which="both", ls="--", alpha=0.35)
    ax2.legend(loc="lower left", fontsize=8.0, framealpha=0.9)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_vacancy_lucchese.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def make_fig4_vacancy_vs_impurity() -> None:
    """Figure 4: Direct comparison of Vacancy vs. Large Impurity signatures."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.3), dpi=DPI)

    r_vac = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.25))
    r_imp = simulate_raman(RamanInputs(layers=1, impurity_pct=0.25))
    r_mix = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.25, impurity_pct=0.25))

    mask = (r_vac.shift_cm1 >= 1200.0) & (r_vac.shift_cm1 <= 1720.0)
    ax1.plot(r_vac.shift_cm1[mask], r_vac.intensity[mask], color="#dc2626", lw=1.8, label="0.25% Vacancy")
    ax1.plot(r_imp.shift_cm1[mask], r_imp.intensity[mask], color="#2563eb", lw=1.8, label="0.25% Large Impurity")
    ax1.plot(
        r_mix.shift_cm1[mask],
        r_mix.intensity[mask],
        color="#059669",
        ls="--",
        lw=1.5,
        label="0.25% Vac + 0.25% Imp",
    )
    ax1.set_xlim(1200.0, 1720.0)
    ax1.set_xlabel(r"Raman shift ($\mathrm{cm}^{-1}$)", fontsize=9.2)
    ax1.set_ylabel("Intensity (arb. units)", fontsize=9.2)
    ax1.set_title("D / G / D' Contrast: Vacancy vs. Large Impurity", fontsize=9.8)
    ax1.grid(True, ls="--", alpha=0.35)
    ax1.legend(loc="upper right", fontsize=8.0, framealpha=0.9)

    # Panel B: G-band position shift across 0-10% for both defect types
    pcts = np.linspace(0.0, 10.0, 60)
    wg_vac = [simulate_raman(RamanInputs(layers=1, vacancy_pct=float(p))).metrics.omega_g_cm1 for p in pcts]
    wg_imp = [simulate_raman(RamanInputs(layers=1, impurity_pct=float(p))).metrics.omega_g_cm1 for p in pcts]
    ax2.plot(pcts, wg_vac, color="#dc2626", lw=2.0, label=r"Vacancy ($I_D/I_{D'} \approx 7.0$)")
    ax2.plot(pcts, wg_imp, color="#2563eb", lw=2.0, label=r"Large impurity ($I_D/I_{D'} \approx 3.5$)")
    ax2.axhline(wg_vac[0], color="#64748b", ls=":", lw=1.1, label="Pristine 1L $\\omega_G$")
    ax2.set_xlabel("Defect percentage (%)", fontsize=9.2)
    ax2.set_ylabel(r"G-band center $\omega_G$ ($\mathrm{cm}^{-1}$)", fontsize=9.2)
    ax2.set_title("G-Band Shift: Softening vs. Impurity Stiffening", fontsize=9.8)
    ax2.grid(True, ls="--", alpha=0.35)
    ax2.legend(loc="lower left", fontsize=8.0, framealpha=0.9)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_vacancy_vs_impurity.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def make_fig5_laser_dispersion() -> None:
    """Figure 5: Laser dispersion in cm^-1 vs. Stokes wavelength Delta_lambda."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.1), dpi=DPI)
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
    ax1.legend(loc="upper right", fontsize=8.0, framealpha=0.9)

    ax2.set_xlim(30.0, 155.0)
    ax2.set_xlabel(r"Stokes shift $\Delta\lambda = \lambda' - \lambda_0$ (nm)", fontsize=9.2)
    ax2.set_ylabel("Intensity (arb. units)", fontsize=9.2)
    ax2.set_title("Same Spectra on Spectrometer Wavelength Axis", fontsize=9.8)
    ax2.grid(True, ls="--", alpha=0.35)
    ax2.legend(loc="upper right", fontsize=8.0, framealpha=0.9)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig5_laser_dispersion.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    make_fig1_optical_conversion()
    make_fig2_layer_evolution()
    make_fig3_vacancy_lucchese()
    make_fig4_vacancy_vs_impurity()
    make_fig5_laser_dispersion()
    print(f"Generated all 5 scientific figures in {FIG_DIR}")


if __name__ == "__main__":
    main()
