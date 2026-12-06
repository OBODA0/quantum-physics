"""Publication-grade Matplotlib visualizations for the AFM Simulator."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from .materials import SURFACES, reduced_modulus_pa
from .physics import (
    hertz_indentation_nm,
    vdw_sphere_plane_force_nn,
    vdw_sphere_plane_gradient_n_m,
)
from .simulator import AFMInputs, AFMOutputs, simulate_afm
from .tip import sharpness_label, tip_profile_nm


def _save_if_requested(fig: Figure, out_path: str | Path | None, dpi: int = 200) -> None:
    if out_path:
        path = Path(out_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=dpi, bbox_inches="tight")


def plot_afm_dashboard(
    outputs: AFMOutputs,
    out_path: str | Path | None = None,
    fig: Figure | None = None,
) -> Figure:
    """Create the 4-panel AFM dashboard containing all 3 whiteboard outputs.

    Panels:
      (a) Output 1: Real input topography z_real(x, y)
      (b) Output 2: AFM-measured topography z_meas(x, y)
      (c) Output 3: Difference map Delta z(x, y) = z_meas - z_real
      (d) 1D midline cross-section overlay & quantitative diagnostics
    """
    if fig is None:
        fig = plt.figure(figsize=(12.2, 8.6), dpi=160)
    else:
        fig.clf()

    gs = fig.add_gridspec(2, 2, wspace=0.28, hspace=0.32)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, 0])
    ax4 = fig.add_subplot(gs[1, 1])

    inp = outputs.inputs
    surf = outputs.real_surface
    z_real = surf.height_nm
    z_meas = outputs.measured_height_nm
    diff = outputs.difference_map_nm
    extent = [0.0, surf.scan_size_nm, 0.0, surf.scan_size_nm]

    # Shared height scale between Real and Measured so offsets/flattening show clearly
    vmin = float(min(np.min(z_real), np.min(z_meas)))
    vmax = float(max(np.max(z_real), np.max(z_meas)))
    mid_row = z_real.shape[0] // 2
    y_mid = float(surf.y_nm[mid_row])

    # Panel (a): Real topography
    im1 = ax1.imshow(
        z_real, origin="lower", extent=extent, cmap="afmhot", vmin=vmin, vmax=vmax
    )
    ax1.axhline(y_mid, color="#00e5ff", ls="--", lw=1.1, alpha=0.9)
    ax1.set_title(
        f"(a) Output 1: Real Topography (Ra = {surf.ra_nm:.2f} nm, "
        f"Rq = {surf.rq_nm:.2f} nm)",
        fontsize=9.6,
        fontweight="bold",
    )
    ax1.set_xlabel("x (nm)", fontsize=8.8)
    ax1.set_ylabel("y (nm)", fontsize=8.8)
    cb1 = fig.colorbar(im1, ax=ax1, fraction=0.046, pad=0.04)
    cb1.set_label("Height z (nm)", fontsize=8.4)

    # Panel (b): AFM-measured topography
    mode_tag = (
        f"Contact, F={inp.force_nn:.1f} nN"
        if inp.mode == "contact"
        else f"Non-Contact, d={inp.distance_nm:.1f} nm"
    )
    im2 = ax2.imshow(
        z_meas, origin="lower", extent=extent, cmap="afmhot", vmin=vmin, vmax=vmax
    )
    ax2.axhline(y_mid, color="#00e5ff", ls="--", lw=1.1, alpha=0.9)
    ax2.set_title(
        f"(b) Output 2: AFM Measured ({mode_tag}, Ra = {outputs.measured_ra_nm:.2f} nm)",
        fontsize=9.6,
        fontweight="bold",
    )
    ax2.set_xlabel("x (nm)", fontsize=8.8)
    ax2.set_ylabel("y (nm)", fontsize=8.8)
    cb2 = fig.colorbar(im2, ax=ax2, fraction=0.046, pad=0.04)
    cb2.set_label("Measured Height z (nm)", fontsize=8.4)

    # Panel (c): Difference map (diverging colormap centered at 0)
    dmax = max(float(np.max(np.abs(diff))), 0.25)
    im3 = ax3.imshow(
        diff, origin="lower", extent=extent, cmap="RdBu_r", vmin=-dmax, vmax=dmax
    )
    ax3.axhline(y_mid, color="#222222", ls="--", lw=1.0, alpha=0.8)
    ax3.set_title(
        f"(c) Output 3: Difference Map (z_meas - z_real) | "
        f"RMSE = {outputs.errors.rmse_nm:.2f} nm",
        fontsize=9.6,
        fontweight="bold",
    )
    ax3.set_xlabel("x (nm)", fontsize=8.8)
    ax3.set_ylabel("y (nm)", fontsize=8.8)
    cb3 = fig.colorbar(im3, ax=ax3, fraction=0.046, pad=0.04)
    cb3.set_label("Height Error Delta z (nm)", fontsize=8.4)

    # Panel (d): 1D cross-section profile + diagnostic summary box
    x = surf.x_nm
    ax4.plot(x, z_real[mid_row, :], color="#1b365d", lw=1.8, label="Real surface z_real")
    ax4.plot(
        x,
        z_meas[mid_row, :],
        color="#d62728",
        lw=1.6,
        ls="--",
        label="AFM measured z_meas",
    )
    ax4.fill_between(
        x,
        z_real[mid_row, :],
        z_meas[mid_row, :],
        color="#ff7f0e",
        alpha=0.22,
        label="Error Delta z",
    )
    ax4.set_title(
        f"(d) Midline Profile (y = {y_mid:.0f} nm) & Error Summary",
        fontsize=9.6,
        fontweight="bold",
    )
    ax4.set_xlabel("x (nm)", fontsize=8.8)
    ax4.set_ylabel("Height z (nm)", fontsize=8.8)
    ax4.grid(True, alpha=0.3)
    ax4.legend(loc="upper right", fontsize=8.0, framealpha=0.92)

    # Add headroom at bottom for compact diagnostic card
    ylo, yhi = ax4.get_ylim()
    span = max(yhi - ylo, 1.0)
    ax4.set_ylim(ylo - 0.34 * span, yhi + 0.08 * span)

    err = outputs.errors
    if outputs.contact_diag is not None:
        cd = outputs.contact_diag
        mech_line = (
            f"Contact: F={cd.normal_force_nn:.1f} nN, E*={cd.reduced_modulus_gpa:.3f} GPa, "
            f"mean indent={cd.mean_indentation_nm:.2f} nm"
        )
    else:
        nc = outputs.noncontact_diag
        assert nc is not None
        mech_line = (
            f"Non-contact: d={nc.hover_distance_nm:.1f} nm, "
            f"|F_vdW|={nc.vdw_force_nn:.3f} nN, d_eff={nc.lateral_scale_nm:.1f} nm"
        )

    summary = (
        f"Surface: {outputs.surface_material.key.upper()} "
        f"(E={outputs.surface_material.youngs_modulus_mpa:.0f} MPa) | "
        f"Tip R={inp.tip_radius_nm:.1f} nm ({sharpness_label(inp.tip_radius_nm)})\n"
        f"{mech_line}\n"
        f"Bias={err.mean_bias_nm:+.2f} nm | RMSE={err.rmse_nm:.2f} nm | "
        f"MAE={err.mae_nm:.2f} nm | r={err.pearson_r:.3f} | "
        f"Ra_meas/Ra_real={err.roughness_ratio:.2f}"
    )
    ax4.text(
        0.02,
        0.03,
        summary,
        transform=ax4.transAxes,
        fontsize=7.6,
        family="monospace",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.35", fc="#f4f7fb", ec="#2c5282", lw=0.9),
    )

    fig.suptitle(
        f"Atomic Force Microscopy (AFM) Simulator — "
        f"{outputs.surface_material.label} | {mode_tag} | R_tip = {inp.tip_radius_nm:.1f} nm",
        fontsize=11.5,
        fontweight="bold",
        y=0.985,
    )
    _save_if_requested(fig, out_path, dpi=200)
    return fig


def plot_mode_and_surface_comparison(
    out_path: str | Path | None = None,
    seed: int = 42,
) -> Figure:
    """Compare Hard vs Soft, Contact vs Non-Contact, Tip Sharpness, and Distance/Force."""
    fig, axes = plt.subplots(2, 2, figsize=(12.0, 8.2), dpi=180)
    ax_a, ax_b, ax_c, ax_d = axes.ravel()

    # (a) Cross-section: Hard vs Soft in Contact Mode vs Non-Contact Mode on Soft
    base_hard_c = simulate_afm(
        AFMInputs(surface="hard", roughness_ra_nm=12.0, mode="contact",
                  force_nn=15.0, tip_radius_nm=10.0, seed=seed)
    )
    base_soft_c = simulate_afm(
        AFMInputs(surface="soft", roughness_ra_nm=12.0, mode="contact",
                  force_nn=15.0, tip_radius_nm=10.0, seed=seed)
    )
    base_soft_nc = simulate_afm(
        AFMInputs(surface="soft", roughness_ra_nm=12.0, mode="noncontact",
                  distance_nm=4.0, tip_radius_nm=10.0, seed=seed)
    )
    row = base_hard_c.real_surface.height_nm.shape[0] // 2
    x = base_hard_c.real_surface.x_nm
    ax_a.plot(x, base_hard_c.real_surface.height_nm[row], "k-", lw=2.0, label="Real surface")
    ax_a.plot(x, base_hard_c.measured_height_nm[row], color="#1f77b4", lw=1.5,
              label=f"Hard Contact 15 nN (RMSE={base_hard_c.errors.rmse_nm:.2f} nm)")
    ax_a.plot(x, base_soft_nc.measured_height_nm[row], color="#2ca02c", lw=1.5, ls="-.",
              label=f"Soft Non-Contact d=4 nm (RMSE={base_soft_nc.errors.rmse_nm:.2f} nm)")
    ax_a.plot(x, base_soft_c.measured_height_nm[row], color="#d62728", lw=1.6, ls="--",
              label=f"Soft Contact 15 nN (RMSE={base_soft_c.errors.rmse_nm:.2f} nm)")
    ax_a.set_title("(a) Hard vs Soft Surface: Contact & Non-Contact Profiles",
                   fontsize=9.5, fontweight="bold")
    ax_a.set_xlabel("x (nm)", fontsize=8.8)
    ax_a.set_ylabel("Height z (nm)", fontsize=8.8)
    ax_a.grid(True, alpha=0.3)
    ax_a.legend(fontsize=7.6, loc="lower left")

    # (b) Tip sharpness sweep (R_tip = 2 to 60 nm) on Hard Contact & Soft Non-Contact
    radii = [2.0, 5.0, 10.0, 20.0, 35.0, 50.0]
    rmse_hard_c, rmse_soft_nc = [], []
    for r in radii:
        o_hc = simulate_afm(
            AFMInputs(surface="hard", roughness_ra_nm=12.0, mode="contact",
                      force_nn=10.0, tip_radius_nm=r, seed=seed)
        )
        o_snc = simulate_afm(
            AFMInputs(surface="soft", roughness_ra_nm=12.0, mode="noncontact",
                      distance_nm=4.0, tip_radius_nm=r, seed=seed)
        )
        rmse_hard_c.append(o_hc.errors.rmse_nm)
        rmse_soft_nc.append(o_snc.errors.rmse_nm)
    ax_b.plot(radii, rmse_hard_c, "o-", color="#1f77b4", lw=1.8,
              label="Hard, Contact (F = 10 nN)")
    ax_b.plot(radii, rmse_soft_nc, "s--", color="#2ca02c", lw=1.8,
              label="Soft, Non-Contact (d = 4 nm)")
    ax_b.set_title("(b) Effect of Tip Sharpness (Apex Radius R_tip)",
                   fontsize=9.5, fontweight="bold")
    ax_b.set_xlabel("Tip Radius R_tip (nm)  [smaller = sharper]", fontsize=8.8)
    ax_b.set_ylabel("Topography RMSE (nm)", fontsize=8.8)
    ax_b.grid(True, alpha=0.3)
    ax_b.legend(fontsize=8.2)

    # (c) Contact Force sweep: Hard vs Soft surface
    forces = [1.0, 5.0, 10.0, 15.0, 25.0, 40.0]
    rmse_f_hard, rmse_f_soft = [], []
    for f in forces:
        o_h = simulate_afm(
            AFMInputs(surface="hard", roughness_ra_nm=12.0, mode="contact",
                      force_nn=f, tip_radius_nm=10.0, seed=seed)
        )
        o_s = simulate_afm(
            AFMInputs(surface="soft", roughness_ra_nm=12.0, mode="contact",
                      force_nn=f, tip_radius_nm=10.0, seed=seed)
        )
        rmse_f_hard.append(o_h.errors.rmse_nm)
        rmse_f_soft.append(o_s.errors.rmse_nm)
    ax_c.plot(forces, rmse_f_hard, "o-", color="#1f77b4", lw=1.8, label="Hard Surface (72 GPa)")
    ax_c.plot(forces, rmse_f_soft, "D-", color="#d62728", lw=1.8, label="Soft Surface (50 MPa)")
    ax_c.set_title("(c) Contact Mode: Effect of Normal Force F",
                   fontsize=9.5, fontweight="bold")
    ax_c.set_xlabel("Normal Force F (nN)", fontsize=8.8)
    ax_c.set_ylabel("Topography RMSE (nm)", fontsize=8.8)
    ax_c.grid(True, alpha=0.3)
    ax_c.legend(fontsize=8.2)

    # (d) Non-Contact Distance sweep: RMSE and Roughness Recovery Ratio
    distances = [2.0, 4.0, 8.0, 12.0, 18.0, 25.0]
    rmse_d, ratio_d = [], []
    for d in distances:
        o_d = simulate_afm(
            AFMInputs(surface="soft", roughness_ra_nm=12.0, mode="noncontact",
                      distance_nm=d, tip_radius_nm=10.0, seed=seed)
        )
        rmse_d.append(o_d.errors.rmse_nm)
        ratio_d.append(o_d.errors.roughness_ratio)
    ax_d.plot(distances, rmse_d, "o-", color="#9467bd", lw=1.8, label="RMSE (nm)")
    ax_d.set_title("(d) Non-Contact Mode: Effect of Tip-Surface Distance d",
                   fontsize=9.5, fontweight="bold")
    ax_d.set_xlabel("Hover Distance d (nm)", fontsize=8.8)
    ax_d.set_ylabel("Topography RMSE (nm)", color="#9467bd", fontsize=8.8)
    ax_d.tick_params(axis="y", labelcolor="#9467bd")
    ax_d.grid(True, alpha=0.3)

    ax_d2 = ax_d.twinx()
    ax_d2.plot(distances, ratio_d, "s--", color="#ff7f0e", lw=1.7,
               label="Ra_meas / Ra_real")
    ax_d2.set_ylabel("Roughness Ratio (Ra_meas / Ra_real)", color="#ff7f0e", fontsize=8.8)
    ax_d2.tick_params(axis="y", labelcolor="#ff7f0e")
    ax_d2.set_ylim(0.0, 1.1)

    lines1, labels1 = ax_d.get_legend_handles_labels()
    lines2, labels2 = ax_d2.get_legend_handles_labels()
    ax_d.legend(lines1 + lines2, labels1 + labels2, fontsize=8.0, loc="center right")

    fig.suptitle(
        "Parametric AFM Study: Surface Stiffness, Mode, Tip Sharpness, Force & Distance",
        fontsize=11.5,
        fontweight="bold",
        y=0.985,
    )
    fig.tight_layout(rect=[0.0, 0.0, 1.0, 0.96])
    _save_if_requested(fig, out_path, dpi=200)
    return fig


def plot_tip_and_mechanics_verification(
    out_path: str | Path | None = None,
) -> Figure:
    """Three-panel physical verification: tip geometry, Hertz law, and vdW curves."""
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12.6, 3.9), dpi=180)

    # (a) Tip profiles t(r)
    r = np.linspace(-55.0, 55.0, 400)
    for rad, col in [(3.0, "#1f77b4"), (10.0, "#2ca02c"), (30.0, "#d62728")]:
        t = tip_profile_nm(r, tip_radius_nm=rad, cone_half_angle_deg=18.0)
        ax1.plot(r, t, lw=1.8, color=col, label=f"R_tip = {rad:.0f} nm")
    ax1.set_title("(a) AFM Tip Profiles (18 deg half-angle)", fontsize=9.3, fontweight="bold")
    ax1.set_xlabel("Lateral Offset r (nm)", fontsize=8.6)
    ax1.set_ylabel("Tip Height Above Apex t(r) (nm)", fontsize=8.6)
    ax1.set_ylim(-2.0, 85.0)
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=8.0)

    # (b) Hertz indentation vs Force (log-log)
    forces = np.logspace(-0.5, 2.0, 80)
    e_hard = reduced_modulus_pa(SURFACES["hard"])
    e_soft = reduced_modulus_pa(SURFACES["soft"])
    d_hard = [hertz_indentation_nm(f, 10.0, e_hard) for f in forces]
    d_soft = [hertz_indentation_nm(f, 10.0, e_soft) for f in forces]
    ax2.loglog(forces, d_soft, color="#d62728", lw=2.0, label="Soft (50 MPa)")
    ax2.loglog(forces, d_hard, color="#1f77b4", lw=2.0, label="Hard (72 GPa)")
    ax2.set_title("(b) Hertz Indentation vs Force (R=10 nm)", fontsize=9.3, fontweight="bold")
    ax2.set_xlabel("Normal Force F (nN)", fontsize=8.6)
    ax2.set_ylabel("Elastic Indentation delta (nm)", fontsize=8.6)
    ax2.grid(True, which="both", alpha=0.3)
    ax2.legend(fontsize=8.0)

    # (c) van der Waals force and gradient vs distance d
    dists = np.linspace(1.5, 25.0, 120)
    a_h = SURFACES["hard"].hamaker_j
    f_vdw = [vdw_sphere_plane_force_nn(a_h, 10.0, d) for d in dists]
    g_vdw = [vdw_sphere_plane_gradient_n_m(a_h, 10.0, d) for d in dists]
    ax3.semilogy(dists, f_vdw, color="#1f77b4", lw=1.9, label="|F_vdW| (nN)")
    ax3.semilogy(dists, g_vdw, color="#9467bd", lw=1.9, ls="--", label="|dF/dz| (N/m)")
    ax3.set_title("(c) van der Waals Interaction (R=10 nm)", fontsize=9.3, fontweight="bold")
    ax3.set_xlabel("Tip-Surface Distance d (nm)", fontsize=8.6)
    ax3.set_ylabel("Magnitude (nN or N/m)", fontsize=8.6)
    ax3.grid(True, which="both", alpha=0.3)
    ax3.legend(fontsize=8.0)

    fig.tight_layout()
    _save_if_requested(fig, out_path, dpi=200)
    return fig
