"""Generate all publication-quality figures for the Assignment 7 SPR report."""

from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.axes_grid1.inset_locator import inset_axes

from sprsim import (
    DEFAULT_KD_NM,
    SPRInputs,
    gold_permittivity,
    pbs_buffer_refractive_index,
    sf10_refractive_index,
    simulate_spr,
    sweep_wavelengths,
    transfer_matrix_reflectance,
)

HERE = pathlib.Path(__file__).resolve().parent
FIG_DIR = HERE / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def make_fig0_kretschmer_diagram() -> None:
    """Schematic of the 5-layer Kretschmer SPR biosensor architecture."""
    fig, ax = plt.subplots(figsize=(8.6, 4.4), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")

    # Aqueous PBS buffer background above gold
    ax.add_patch(
        patches.Rectangle(
            (1.6, 2.75), 6.8, 2.25, facecolor="#e0f2fe", edgecolor="#38bdf8", lw=1.0
        )
    )
    ax.text(7.35, 4.72, "Aqueous PBS Buffer\n(n = 1.3336 at 633 nm)", fontsize=8.5,
            ha="center", va="top", color="#0369a1", fontweight="bold")

    # SF10 Glass Prism (inverted triangle)
    prism = patches.Polygon(
        [(2.0, 2.45), (8.0, 2.45), (5.0, 0.35)],
        closed=True,
        facecolor="#dbeafe",
        edgecolor="#1e3a8a",
        lw=1.8,
    )
    ax.add_patch(prism)
    ax.text(5.0, 1.52, "SF10 Glass Prism\n(n = 1.7231 at 633 nm)", fontsize=8.8,
            ha="center", va="center", color="#1e3a8a", fontweight="bold")

    # 50 nm Gold Film
    ax.add_patch(
        patches.Rectangle(
            (2.0, 2.45), 6.0, 0.30, facecolor="#f59e0b", edgecolor="#b45309", lw=1.2
        )
    )
    ax.text(8.18, 2.54, "Gold Film (50 nm)", fontsize=8.5, va="center", color="#92400e", fontweight="bold")

    # 11-MUA SAM + Immobilized Human IgG layer
    ax.add_patch(
        patches.Rectangle(
            (2.0, 2.75), 6.0, 0.22, facecolor="#a7f3d0", edgecolor="#047857", lw=0.9
        )
    )
    ax.text(8.18, 3.06, "11-MUA SAM + Human IgG\n(antigen, 6 nm)", fontsize=8, va="center", color="#065f46")

    # Immobilized antigen markers (Y-like / posts) and bound Anti-Human IgG antibodies
    for x in np.linspace(2.6, 7.2, 6):
        # Antigen stem
        ax.plot([x, x], [2.97, 3.25], color="#047857", lw=2.0)
        # Bound Anti-Human IgG (Y-shaped antibody)
        ax.plot([x, x], [3.25, 3.55], color="#1d4ed8", lw=2.0)
        ax.plot([x, x - 0.14], [3.55, 3.74], color="#1d4ed8", lw=2.0)
        ax.plot([x, x + 0.14], [3.55, 3.74], color="#1d4ed8", lw=2.0)
        ax.add_patch(patches.Circle((x, 3.25), 0.06, color="#059669", zorder=5))

    ax.text(2.05, 4.32, "Bound Anti-Human IgG\n(target antibody, 10 nm layer,\nLangmuir coverage)",
            fontsize=8.2, ha="left", va="top", color="#1e40af", fontweight="bold")

    # Evanescent SPP wave along the Au/bio interface
    xw = np.linspace(4.7, 6.9, 120)
    yw = 2.86 + 0.16 * np.exp(-0.7 * (xw - 4.7)) * np.sin(14.0 * (xw - 4.7))
    ax.plot(xw, yw, color="#dc2626", lw=1.6, linestyle="-")
    ax.annotate(
        "Evanescent SPP wave\n(decay ~ 87 nm)",
        xy=(5.6, 2.98),
        xytext=(5.15, 4.05),
        fontsize=8.2,
        color="#b91c1c",
        fontweight="bold",
        arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.2),
    )

    # Incident p-polarized beam
    ax.annotate(
        "",
        xy=(4.8, 2.45),
        xytext=(2.5, 0.75),
        arrowprops=dict(arrowstyle="->", color="#dc2626", lw=2.2),
    )
    ax.text(2.4, 0.65, "p-pol (TM) Light\n(550-850 nm)", fontsize=8.5,
            ha="center", va="top", color="#b91c1c", fontweight="bold")

    # Reflected beam to detector
    ax.annotate(
        "",
        xy=(7.1, 0.75),
        xytext=(4.8, 2.45),
        arrowprops=dict(arrowstyle="->", color="#dc2626", lw=2.2),
    )
    ax.text(7.2, 0.65, "Photodetector\nR(theta)", fontsize=8.5,
            ha="center", va="top", color="#b91c1c", fontweight="bold")

    # Surface normal and incident angle theta
    ax.plot([4.8, 4.8], [1.45, 2.45], color="#475569", lw=1.1, linestyle="--")
    arc = patches.Arc((4.8, 2.45), 1.1, 1.1, theta1=217, theta2=270, color="#1e293b", lw=1.3)
    ax.add_patch(arc)
    ax.text(4.42, 1.82, r"$\theta$", fontsize=11, color="#1e293b", fontweight="bold")

    ax.set_title(
        "Kretschmer-Raether Prism Coupling SPR Biosensor Architecture",
        fontsize=11.5,
        fontweight="bold",
        color="#1a2a40",
        pad=6,
    )
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig0_kretschmer_diagram.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def make_fig1_optical_dispersion() -> None:
    """Gold complex permittivity (Johnson & Christy 1972 PCHIP) and dielectric dispersion."""
    wls = np.linspace(550.0, 900.0, 200)
    eps_re = np.array([gold_permittivity(w).real for w in wls])
    eps_im = np.array([gold_permittivity(w).imag for w in wls])
    n_sf10 = np.array([sf10_refractive_index(w) for w in wls])
    n_pbs = np.array([pbs_buffer_refractive_index(w) for w in wls])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0), dpi=200)

    ax1.plot(wls, eps_re, color="#1d4ed8", lw=2.2, label=r"$\mathrm{Re}(\varepsilon_{\mathrm{Au}})$")
    ax1_r = ax1.twinx()
    ax1_r.plot(wls, eps_im, color="#dc2626", lw=2.0, linestyle="--", label=r"$\mathrm{Im}(\varepsilon_{\mathrm{Au}})$")
    ax1.axvline(633.0, color="#64748b", ls=":", lw=1.1)
    ax1.text(638.0, -6.0, "633 nm\n(He-Ne)", fontsize=8, color="#475569")
    ax1.set_xlabel("Wavelength (nm)", fontsize=9.5)
    ax1.set_ylabel(r"$\mathrm{Re}(\varepsilon_{\mathrm{Au}})$", color="#1d4ed8", fontsize=9.5)
    ax1_r.set_ylabel(r"$\mathrm{Im}(\varepsilon_{\mathrm{Au}})$", color="#dc2626", fontsize=9.5)
    ax1.set_title("Gold Permittivity (Johnson & Christy 1972)", fontsize=10, fontweight="bold")
    ax1.grid(True, alpha=0.3)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax1_r.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="lower left", fontsize=8.5)

    ax2.plot(wls, n_sf10, color="#0f766e", lw=2.2, label="SF10 prism (Sellmeier)")
    ax2.plot(wls, n_pbs, color="#7c3aed", lw=2.2, label="1x PBS buffer (Daimon 2007 + 0.0015)")
    ax2.axvline(633.0, color="#64748b", ls=":", lw=1.1)
    ax2.set_xlabel("Wavelength (nm)", fontsize=9.5)
    ax2.set_ylabel("Refractive Index n", fontsize=9.5)
    ax2.set_title("Prism and Aqueous Buffer Dispersion", fontsize=10, fontweight="bold")
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=8.5, loc="center right")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_optical_dispersion.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def make_fig2_polarization_and_baseline() -> None:
    """Compare TM (p-pol) vs TE (s-pol) and bare Au vs immobilized Human IgG."""
    wl = 633.0
    angles = np.linspace(45.0, 72.0, 2701)
    n_p = sf10_refractive_index(wl)
    eps_au = gold_permittivity(wl)
    n_buf = pbs_buffer_refractive_index(wl)

    rp_bare = transfer_matrix_reflectance(
        angles, wl, (n_p**2, eps_au, n_buf**2), (50.0,), polarization="p"
    )
    res = simulate_spr(
        SPRInputs(
            wavelength_nm=wl,
            angle_min_deg=45.0,
            angle_max_deg=72.0,
            angle_points=2701,
            concentrations_nm=(0.0, 500.0),
        )
    )
    c0, c500 = res.curves[0], res.curves[1]

    fig, ax = plt.subplots(figsize=(8.4, 4.3), dpi=200)
    ax.plot(angles, c0.reflectance_s, color="#94a3b8", ls="--", lw=1.6, label="s-pol (TE, no plasmon coupling)")
    ax.plot(angles, rp_bare, color="#0f766e", ls="-.", lw=1.8, label=f"p-pol: Bare Au / PBS ($\\theta_{{SP}}$ = {angles[np.argmin(rp_bare)]:.2f}$^\\circ$)")
    ax.plot(angles, c0.reflectance_p, color="#1d4ed8", lw=2.1, label=f"p-pol: Immobilized Human IgG, 0 nM ($\\theta_{{SP}}$ = {c0.theta_sp_deg:.2f}$^\\circ$)")
    ax.plot(angles, c500.reflectance_p, color="#dc2626", lw=2.1, label=f"p-pol: +500 nM Anti-Human IgG ($\\theta_{{SP}}$ = {c500.theta_sp_deg:.2f}$^\\circ$)")
    ax.axvline(res.critical_angle_deg, color="#334155", ls=":", lw=1.2, label=f"TIR critical angle $\\theta_c$ = {res.critical_angle_deg:.2f}$^\\circ$")

    ax.set_xlabel("Incident Angle $\\theta$ (deg)", fontsize=10)
    ax.set_ylabel("Reflectance R", fontsize=10)
    ax.set_ylim(-0.02, 1.05)
    ax.set_xlim(45.0, 72.0)
    ax.set_title("Polarization Selection Rule and Immobilization Baseline at 633 nm", fontsize=10.5, fontweight="bold")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8.2, loc="lower left", framealpha=0.94)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_polarization_and_baseline.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def make_fig3_wavelength_analysis() -> None:
    """Analysis Question 1: Wavelength effects (fixed 50 nm Au vs. re-optimized Au)."""
    wls = [550.0, 580.0, 633.0, 680.0, 750.0, 850.0]
    fixed_res = sweep_wavelengths(wls, concentration_nm=500.0, angle_min_deg=48.0, angle_max_deg=76.0, gold_thickness_nm=50.0)
    opt_res = sweep_wavelengths(wls, concentration_nm=500.0, angle_min_deg=48.0, angle_max_deg=76.0, gold_thickness_nm=None)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.5), dpi=200, gridspec_kw={"width_ratios": [1.25, 1.05]})

    colors = ["#7c3aed", "#2563eb", "#059669", "#d97706", "#dc2626", "#7f1d1d"]
    for r_fix, r_opt, col in zip(fixed_res, opt_res, colors):
        c0_f = r_fix.curves[0]
        c0_o = r_opt.curves[0]
        ax1.plot(
            c0_f.angles_deg,
            c0_f.reflectance_p,
            color=col,
            lw=1.9,
            label=f"{r_fix.inputs.wavelength_nm:.0f} nm (50 nm Au: FWHM={c0_f.fwhm_deg:.1f}$^\\circ$)",
        )
        ax1.plot(
            c0_o.angles_deg,
            c0_o.reflectance_p,
            color=col,
            lw=1.2,
            ls="--",
            alpha=0.85,
        )
    ax1.plot([], [], color="#334155", ls="--", lw=1.2, label="Dashed: re-optimized $d_{\\mathrm{Au}}^*(\\lambda)$")
    ax1.set_xlabel("Incident Angle $\\theta$ (deg)", fontsize=9.5)
    ax1.set_ylabel("p-Polarized Reflectance $R_p$", fontsize=9.5)
    ax1.set_xlim(48.0, 76.0)
    ax1.set_ylim(-0.02, 1.05)
    ax1.set_title("SPR Reflection Valley vs. Wavelength (0 nM)", fontsize=10, fontweight="bold")
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=7.2, loc="lower right", framealpha=0.94)

    # Dense wavelength sweep for S (deg/RIU) and canonical FOM = S / FWHM (RIU^-1)
    wls_dense = np.linspace(550.0, 850.0, 16)
    res_fix_d = sweep_wavelengths(wls_dense, concentration_nm=500.0, angle_min_deg=48.0, angle_max_deg=76.0, angle_points=1201, gold_thickness_nm=50.0)
    res_opt_d = sweep_wavelengths(wls_dense, concentration_nm=500.0, angle_min_deg=48.0, angle_max_deg=76.0, angle_points=1201, gold_thickness_nm=None)

    s_fix = [r.curves[0].bulk_sensitivity_deg_per_riu for r in res_fix_d]
    s_opt = [r.curves[0].bulk_sensitivity_deg_per_riu for r in res_opt_d]
    fom_fix = [r.curves[0].fom_per_riu for r in res_fix_d]
    fom_opt = [r.curves[0].fom_per_riu for r in res_opt_d]

    ax2.plot(wls_dense, s_fix, color="#1d4ed8", lw=2.1, label="Bulk S (50 nm Au, deg/RIU)")
    ax2.plot(wls_dense, s_opt, color="#1d4ed8", lw=1.5, ls="--", label="Bulk S (opt. $d_{\\mathrm{Au}}^*$, deg/RIU)")
    ax2_r = ax2.twinx()
    ax2_r.plot(wls_dense, fom_fix, color="#059669", lw=2.1, label="FOM = S/FWHM (50 nm Au)")
    ax2_r.plot(wls_dense, fom_opt, color="#059669", lw=1.5, ls="--", label="FOM = S/FWHM (opt. $d_{\\mathrm{Au}}^*$)")

    ax2.set_xlabel("Wavelength (nm)", fontsize=9.5)
    ax2.set_ylabel("Bulk Sensitivity S (deg/RIU)", color="#1d4ed8", fontsize=9.5)
    ax2_r.set_ylabel("Figure of Merit FOM ($\\mathrm{RIU}^{-1}$)", color="#059669", fontsize=9.5)
    ax2.set_title("Bulk Sensitivity S and FOM vs. Wavelength", fontsize=10, fontweight="bold")
    ax2.grid(True, alpha=0.3)

    l1, lb1 = ax2.get_legend_handles_labels()
    l2, lb2 = ax2_r.get_legend_handles_labels()
    ax2.legend(l1 + l2, lb1 + lb2, fontsize=7.5, loc="upper center", framealpha=0.94)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_wavelength_analysis.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def make_fig4_concentration_analysis() -> None:
    """Analysis Question 2: How antibody concentration affects the SPR valley."""
    concs = (0.0, 10.0, 25.0, 50.0, 100.0, 250.0, 500.0)
    res = simulate_spr(
        SPRInputs(
            wavelength_nm=633.0,
            angle_min_deg=48.0,
            angle_max_deg=68.0,
            angle_points=2501,
            concentrations_nm=concs,
        )
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.5), dpi=200, gridspec_kw={"width_ratios": [1.3, 1.0]})

    cmap = plt.get_cmap("viridis")
    cols = [cmap(0.10 + 0.80 * i / (len(concs) - 1)) for i in range(len(concs))]

    for curve, col in zip(res.curves, cols):
        ax1.plot(
            curve.angles_deg,
            curve.reflectance_p,
            color=col,
            lw=1.8,
            label=f"{curve.concentration_nm:g} nM ($\\Delta\\theta$={curve.delta_theta_sp_deg:+.2f}$^\\circ$)",
        )
    ax1.set_xlabel("Incident Angle $\\theta$ (deg)", fontsize=9.5)
    ax1.set_ylabel("p-Polarized Reflectance $R_p$", fontsize=9.5)
    ax1.set_xlim(48.0, 68.0)
    ax1.set_ylim(-0.02, 1.05)
    ax1.set_title("SPR Valley Shift vs. Anti-Human IgG Concentration (633 nm)", fontsize=10, fontweight="bold")
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=7.5, loc="lower left", framealpha=0.94)

    # Zoomed inset around the SPR valley minimum
    ax_in = inset_axes(
        ax1,
        width="38%",
        height="38%",
        loc="upper right",
        bbox_to_anchor=(0.0, 0.0, 0.98, 0.93),
        bbox_transform=ax1.transAxes,
        borderpad=0.6,
    )
    for curve, col in zip(res.curves, cols):
        ax_in.plot(curve.angles_deg, curve.reflectance_p, color=col, lw=1.5)
    ax_in.set_xlim(57.1, 58.3)
    ax_in.set_ylim(-0.003, 0.08)
    ax_in.set_title("Valley zoom", fontsize=7.5, pad=3)
    ax_in.tick_params(labelsize=7)
    ax_in.grid(True, alpha=0.3)

    # Dense Langmuir curve for right panel
    dense_c = np.linspace(0.0, 500.0, 60)
    res_dense = simulate_spr(
        SPRInputs(
            wavelength_nm=633.0,
            angle_min_deg=54.0,
            angle_max_deg=64.0,
            angle_points=1501,
            concentrations_nm=tuple(float(x) for x in dense_c),
        )
    )
    dense_shifts = [c.delta_theta_sp_deg for c in res_dense.curves]
    dense_cov = [100.0 * c.biolayer.coverage for c in res_dense.curves]

    ax2.plot(dense_c, dense_shifts, color="#1d4ed8", lw=2.2, label=r"Simulated $\Delta\theta_{\mathrm{SP}}(C)$")
    ax2.scatter(
        [c.concentration_nm for c in res.curves],
        [c.delta_theta_sp_deg for c in res.curves],
        color="#dc2626",
        s=32,
        zorder=5,
        label="Sampled concentrations",
    )
    ax2.axvline(DEFAULT_KD_NM, color="#d97706", ls="--", lw=1.2, label=f"$K_D$ = {DEFAULT_KD_NM:g} nM (50% cov.)")
    ax2_r = ax2.twinx()
    ax2_r.plot(dense_c, dense_cov, color="#059669", ls=":", lw=1.6, label="Langmuir coverage (%)")

    ax2.set_xlabel("Anti-Human IgG Concentration C (nM)", fontsize=9.5)
    ax2.set_ylabel(r"SPR Angle Shift $\Delta\theta_{\mathrm{SP}}$ (deg)", color="#1d4ed8", fontsize=9.5)
    ax2_r.set_ylabel("Surface Coverage (%)", color="#059669", fontsize=9.5)
    ax2.set_title("Langmuir Binding Curve and Saturation", fontsize=10, fontweight="bold")
    ax2.grid(True, alpha=0.3)

    l1, lb1 = ax2.get_legend_handles_labels()
    l2, lb2 = ax2_r.get_legend_handles_labels()
    ax2.legend(l1 + l2, lb1 + lb2, fontsize=7.8, loc="lower right", framealpha=0.94)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_concentration_analysis.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def make_fig5_gold_thickness_and_evanescent() -> None:
    """Gold film coupling optimization and evanescent field decay profile."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.1), dpi=200)

    # Panel 1: Gold thickness sweep at 633 nm
    for d_au, col in [(30.0, "#7c3aed"), (40.0, "#2563eb"), (50.0, "#059669"), (60.0, "#d97706"), (70.0, "#dc2626")]:
        r = simulate_spr(
            SPRInputs(
                wavelength_nm=633.0,
                angle_min_deg=50.0,
                angle_max_deg=68.0,
                angle_points=1801,
                concentrations_nm=(0.0,),
                gold_thickness_nm=d_au,
            )
        )
        c0 = r.curves[0]
        ax1.plot(
            c0.angles_deg,
            c0.reflectance_p,
            color=col,
            lw=1.9,
            label=f"d = {d_au:.0f} nm ($R_{{min}}$ = {c0.r_min:.3f})",
        )
    ax1.set_xlabel("Incident Angle $\\theta$ (deg)", fontsize=9.5)
    ax1.set_ylabel("Reflectance $R_p$", fontsize=9.5)
    ax1.set_xlim(50.0, 68.0)
    ax1.set_ylim(-0.02, 1.05)
    ax1.set_title("Gold Thickness Coupling Optimization (633 nm)", fontsize=10, fontweight="bold")
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=8.2, loc="lower right")

    # Panel 2: Evanescent field intensity decay into the sensing medium
    z_nm = np.linspace(0.0, 250.0, 300)
    for wl, col in [(550.0, "#7c3aed"), (633.0, "#059669"), (850.0, "#dc2626")]:
        r = sweep_wavelengths([wl], concentration_nm=0.0)[0]
        pen = r.curves[0].penetration_depth_nm
        ax2.plot(z_nm, np.exp(-z_nm / pen), color=col, lw=2.1, label=f"{wl:.0f} nm ($\\delta_d$ = {pen:.1f} nm)")

    ax2.axvspan(0.0, 6.0, color="#a7f3d0", alpha=0.55, label="Immobilized IgG (0-6 nm)")
    ax2.axvspan(6.0, 16.0, color="#bfdbfe", alpha=0.65, label="Anti-IgG layer (6-16 nm)")
    ax2.axhline(np.exp(-1.0), color="#64748b", ls=":", lw=1.1)
    ax2.text(200.0, 0.39, "1/e level", fontsize=8, color="#475569")
    ax2.set_xlabel("Distance z from Gold Surface (nm)", fontsize=9.5)
    ax2.set_ylabel(r"Normalized Evanescent Intensity $I(z)/I_0$", fontsize=9.5)
    ax2.set_xlim(0.0, 250.0)
    ax2.set_ylim(0.0, 1.05)
    ax2.set_title("Evanescent Field Overlap with Bio-Recognition Layers", fontsize=10, fontweight="bold")
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=7.8, loc="upper right", framealpha=0.94)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig5_gold_thickness_and_evanescent.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    make_fig0_kretschmer_diagram()
    make_fig1_optical_dispersion()
    make_fig2_polarization_and_baseline()
    make_fig3_wavelength_analysis()
    make_fig4_concentration_analysis()
    make_fig5_gold_thickness_and_evanescent()
    print(f"Generated all 6 report figures in {FIG_DIR}")


if __name__ == "__main__":
    main()
