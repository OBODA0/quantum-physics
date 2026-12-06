"""Publication-grade Matplotlib visualizations for the AFM Simulator."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from .materials import SURFACES, effective_hamaker_j, reduced_modulus_pa
from .physics import (
    hertz_sneddon_indentation_nm,
    hertz_transition_force_nn,
    vdw_sphere_plane_force_nn,
    vdw_sphere_plane_gradient_n_m,
)
from .simulator import AFMInputs, AFMOutputs, simulate_afm
from .tip import tip_profile_nm


def _save_if_requested(
    fig: Figure, out_path: str | Path | None, dpi: int = 200
) -> None:
    if out_path:
        path = Path(out_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=dpi, bbox_inches="tight")


def plot_afm_dashboard(
    outputs: AFMOutputs,
    out_path: str | Path | None = None,
    fig: Figure | None = None,
) -> Figure:
    """Create the 4-panel AFM dashboard containing all 3 whiteboard outputs."""
    if fig is None:
        fig = plt.figure(figsize=(12.6, 8.4), dpi=160)
    else:
        fig.clf()

    gs = fig.add_gridspec(
        2, 2, wspace=0.38, hspace=0.36, left=0.07, right=0.94, top=0.90, bottom=0.07
    )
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

    vmin = float(min(np.min(z_real), np.min(z_meas)))
    vmax = float(max(np.max(z_real), np.max(z_meas)))
    mid_row = z_real.shape[0] // 2
    y_mid = float(surf.y_nm[mid_row])

    im1 = ax1.imshow(
        z_real, origin="lower", extent=extent, cmap="afmhot", vmin=vmin, vmax=vmax
    )
    ax1.axhline(y_mid, color="#00e5ff", ls="--", lw=1.1, alpha=0.9)
    ax1.set_title(
        f"(a) Real Topography (Ra={surf.ra_nm:.2f}, Rq={surf.rq_nm:.2f} nm)",
        fontsize=9.2,
        fontweight="bold",
        pad=6,
    )
    ax1.set_xlabel("x (nm)", fontsize=8.5)
    ax1.set_ylabel("y (nm)", fontsize=8.5)
    cb1 = fig.colorbar(im1, ax=ax1, fraction=0.046, pad=0.04)
    cb1.set_label("Height z (nm)", fontsize=8.0)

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
        f"(b) AFM Measured ({mode_tag}, Ra={outputs.measured_ra_nm:.2f} nm)",
        fontsize=9.2,
        fontweight="bold",
        pad=6,
    )
    ax2.set_xlabel("x (nm)", fontsize=8.5)
    ax2.set_ylabel("y (nm)", fontsize=8.5)
    cb2 = fig.colorbar(im2, ax=ax2, fraction=0.046, pad=0.04)
    cb2.set_label("Measured z (nm)", fontsize=8.0)

    dmax = max(float(np.max(np.abs(diff))), 0.25)
    im3 = ax3.imshow(
        diff, origin="lower", extent=extent, cmap="RdBu_r", vmin=-dmax, vmax=dmax
    )
    ax3.axhline(y_mid, color="#222222", ls="--", lw=1.0, alpha=0.8)
    ax3.set_title(
        f"(c) Difference Map | RMSE={outputs.errors.rmse_nm:.2f}, "
        f"Lev={outputs.errors.leveled_rmse_nm:.2f} nm",
        fontsize=9.1,
        fontweight="bold",
        pad=6,
    )
    ax3.set_xlabel("x (nm)", fontsize=8.5)
    ax3.set_ylabel("y (nm)", fontsize=8.5)
    cb3 = fig.colorbar(im3, ax=ax3, fraction=0.046, pad=0.04)
    cb3.set_label("Error Delta z (nm)", fontsize=8.0)

    x = surf.x_nm
    ax4.plot(x, z_real[mid_row, :], color="#1b365d", lw=1.8, label="Real z_real")
    ax4.plot(
        x, z_meas[mid_row, :], color="#d62728", lw=1.6, ls="--", label="AFM z_meas"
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
        f"(d) Midline Profile (y={y_mid:.0f} nm) & Metrics",
        fontsize=9.2,
        fontweight="bold",
        pad=6,
    )
    ax4.set_xlabel("x (nm)", fontsize=8.5)
    ax4.set_ylabel("Height z (nm)", fontsize=8.5)
    ax4.grid(True, alpha=0.3)
    ax4.legend(loc="upper right", fontsize=7.6, framealpha=0.92)

    ylo, yhi = ax4.get_ylim()
    span = max(yhi - ylo, 1.0)
    ax4.set_ylim(ylo - 0.38 * span, yhi + 0.08 * span)

    err = outputs.errors
    if outputs.contact_diag is not None:
        cd = outputs.contact_diag
        mech_line = (
            f"F={cd.normal_force_nn:.1f} nN | indent={cd.mean_indentation_nm:.2f} nm"
            f" | a0/R={cd.a_over_r_ratio:.2f}"
        )
    else:
        nc = outputs.noncontact_diag
        assert nc is not None
        mech_line = (
            f"d_eq={nc.equilibrium_distance_nm:.2f} nm | "
            f"d_eff={nc.lateral_scale_nm:.1f} nm | 0 indent"
        )

    summary = (
        f"{outputs.surface_material.key.upper()} "
        f"(E={outputs.surface_material.youngs_modulus_mpa:.0f} MPa) | "
        f"R_tip={inp.tip_radius_nm:.1f} nm\n"
        f"{mech_line}\n"
        f"Bias={err.mean_bias_nm:+.2f} | RMSE={err.rmse_nm:.2f} | "
        f"Lev={err.leveled_rmse_nm:.2f} nm"
    )
    ax4.text(
        0.02,
        0.03,
        summary,
        transform=ax4.transAxes,
        fontsize=7.0,
        family="monospace",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.30", fc="#f4f7fb", ec="#2c5282", lw=0.8),
    )

    fig.suptitle(
        f"AFM Simulator — {outputs.surface_material.key.upper()} Surface | "
        f"{mode_tag} | R_tip={inp.tip_radius_nm:.1f} nm ({inp.grid_n}x{inp.grid_n})",
        fontsize=10.8,
        fontweight="bold",
        y=0.975,
    )
    _save_if_requested(fig, out_path, dpi=200)
    return fig


def plot_mode_and_surface_comparison(
    out_path: str | Path | None = None,
    seed: int = 42,
) -> Figure:
    """Compare Hard/Soft, Tip Sharpness, Force, and Roughness Ra."""
    fig, axes = plt.subplots(2, 2, figsize=(12.2, 7.8), dpi=180)
    ax_a, ax_b, ax_c, ax_d = axes.ravel()

    e_soft = reduced_modulus_pa(SURFACES["soft"])
    f_t_soft = hertz_transition_force_nn(15.0, e_soft)

    o_hc = simulate_afm(
        AFMInputs(
            surface="hard", roughness_ra_nm=10.0, mode="contact",
            force_nn=2.5, tip_radius_nm=15.0, seed=seed,
        )
    )
    o_sc = simulate_afm(
        AFMInputs(
            surface="soft", roughness_ra_nm=10.0, mode="contact",
            force_nn=2.5, tip_radius_nm=15.0, seed=seed,
        )
    )
    o_sc_hi = simulate_afm(
        AFMInputs(
            surface="soft", roughness_ra_nm=10.0, mode="contact",
            force_nn=12.0, tip_radius_nm=15.0, seed=seed,
        )
    )
    o_snc = simulate_afm(
        AFMInputs(
            surface="soft", roughness_ra_nm=10.0, mode="noncontact",
            distance_nm=4.0, tip_radius_nm=15.0, seed=seed,
        )
    )
    row = o_hc.real_surface.height_nm.shape[0] // 2
    x = o_hc.real_surface.x_nm
    ax_a.plot(x, o_hc.real_surface.height_nm[row], "k-", lw=2.0, label="Real surface")
    ax_a.plot(
        x, o_hc.measured_height_nm[row], color="#1f77b4", lw=1.4,
        label=f"Hard Contact 2.5 nN (Lev={o_hc.errors.leveled_rmse_nm:.2f})",
    )
    ax_a.plot(
        x, o_snc.measured_height_nm[row], color="#2ca02c", lw=1.4, ls="-.",
        label=f"Soft Non-Contact d=4 nm (Lev={o_snc.errors.leveled_rmse_nm:.2f})",
    )
    ax_a.plot(
        x, o_sc.measured_height_nm[row], color="#ff7f0e", lw=1.4, ls=":",
        label=f"Soft Contact 2.5 nN (Bias={o_sc.errors.mean_bias_nm:+.2f})",
    )
    ax_a.plot(
        x, o_sc_hi.measured_height_nm[row], color="#d62728", lw=1.5, ls="--",
        label=f"Soft Contact 12 nN (Bias={o_sc_hi.errors.mean_bias_nm:+.2f})",
    )
    ax_a.set_title(
        "(a) Hard vs Soft Surface: Contact & Non-Contact Profiles",
        fontsize=9.3,
        fontweight="bold",
    )
    ax_a.set_xlabel("x (nm)", fontsize=8.5)
    ax_a.set_ylabel("Height z (nm)", fontsize=8.5)
    ax_a.grid(True, alpha=0.3)
    ax_a.legend(fontsize=7.0, loc="lower left")

    # (b) Tip sharpness sweep (R_tip = 3 to 50 nm)
    radii = [3.0, 6.0, 10.0, 15.0, 25.0, 40.0, 50.0]
    rmse_hc, rmse_snc = [], []
    for r in radii:
        a = simulate_afm(
            AFMInputs(
                surface="hard", roughness_ra_nm=10.0, mode="contact",
                force_nn=2.5, tip_radius_nm=r, seed=seed,
            )
        )
        b = simulate_afm(
            AFMInputs(
                surface="soft", roughness_ra_nm=10.0, mode="noncontact",
                distance_nm=4.0, tip_radius_nm=r, seed=seed,
            )
        )
        rmse_hc.append(a.errors.leveled_rmse_nm)
        rmse_snc.append(b.errors.leveled_rmse_nm)
    ax_b.plot(
        radii, rmse_hc, "o-", color="#1f77b4", lw=1.8, label="Hard Contact (2.5 nN)"
    )
    ax_b.plot(
        radii, rmse_snc, "s--", color="#2ca02c", lw=1.8, label="Soft Non-Contact (4 nm)"
    )
    ax_b.set_title(
        "(b) Effect of Tip Sharpness (Leveled RMSE vs R_tip)",
        fontsize=9.3,
        fontweight="bold",
    )
    ax_b.set_xlabel("Tip Radius R_tip (nm)  [smaller = sharper]", fontsize=8.5)
    ax_b.set_ylabel("Leveled Shape RMSE (nm)", fontsize=8.5)
    ax_b.grid(True, alpha=0.3)
    ax_b.legend(fontsize=7.8)

    # (c) Contact Force sweep: Raw RMSE & Mean Indentation on Soft vs Hard
    forces = [1.0, 2.5, 6.0, 12.0, 20.0, 35.0, 45.0]
    rmse_fh, rmse_fs, ind_fs = [], [], []
    for f in forces:
        a = simulate_afm(
            AFMInputs(
                surface="hard", roughness_ra_nm=10.0, mode="contact",
                force_nn=f, tip_radius_nm=15.0, seed=seed,
            )
        )
        b = simulate_afm(
            AFMInputs(
                surface="soft", roughness_ra_nm=10.0, mode="contact",
                force_nn=f, tip_radius_nm=15.0, seed=seed,
            )
        )
        assert b.contact_diag is not None
        rmse_fh.append(a.errors.rmse_nm)
        rmse_fs.append(b.errors.rmse_nm)
        ind_fs.append(b.contact_diag.mean_indentation_nm)
    ax_c.plot(forces, rmse_fh, "o-", color="#1f77b4", lw=1.7, label="Hard Raw RMSE")
    ax_c.plot(forces, rmse_fs, "D-", color="#d62728", lw=1.7, label="Soft Raw RMSE")
    ax_c.plot(
        forces, ind_fs, "^--", color="#9467bd", lw=1.6, label="Soft Mean Indentation"
    )
    ax_c.axvline(
        f_t_soft, color="#555555", ls=":", lw=1.2,
        label=f"Approx. F_t = {f_t_soft:.1f} nN",
    )
    ax_c.set_title(
        "(c) Contact Mode: Normal Force Sweep (R_tip = 15 nm)",
        fontsize=9.3,
        fontweight="bold",
    )
    ax_c.set_xlabel("Normal Force F (nN)", fontsize=8.5)
    ax_c.set_ylabel("Error / Indentation (nm)", fontsize=8.5)
    ax_c.grid(True, alpha=0.3)
    ax_c.legend(fontsize=7.3)

    # (d) Average Roughness Ra sweep
    ra_vals = [2.0, 5.0, 10.0, 15.0, 25.0, 35.0]
    lev_hc, lev_sc, lev_snc = [], [], []
    for ra in ra_vals:
        r1 = simulate_afm(
            AFMInputs(
                surface="hard", roughness_ra_nm=ra, mode="contact",
                force_nn=2.5, tip_radius_nm=15.0, seed=seed,
            )
        )
        r2 = simulate_afm(
            AFMInputs(
                surface="soft", roughness_ra_nm=ra, mode="contact",
                force_nn=2.5, tip_radius_nm=15.0, seed=seed,
            )
        )
        r3 = simulate_afm(
            AFMInputs(
                surface="soft", roughness_ra_nm=ra, mode="noncontact",
                distance_nm=4.0, tip_radius_nm=15.0, seed=seed,
            )
        )
        lev_hc.append(r1.errors.leveled_rmse_nm)
        lev_sc.append(r2.errors.leveled_rmse_nm)
        lev_snc.append(r3.errors.leveled_rmse_nm)
    ax_d.plot(ra_vals, lev_hc, "o-", color="#1f77b4", lw=1.7, label="Hard Contact")
    ax_d.plot(ra_vals, lev_sc, "D-", color="#d62728", lw=1.7, label="Soft Contact")
    ax_d.plot(
        ra_vals, lev_snc, "s--", color="#2ca02c", lw=1.7, label="Soft Non-Contact"
    )
    ax_d.set_title(
        "(d) Effect of Input Average Roughness Ra (Leveled RMSE)",
        fontsize=9.3,
        fontweight="bold",
    )
    ax_d.set_xlabel("Input Average Roughness Ra (nm)", fontsize=8.5)
    ax_d.set_ylabel("Leveled Shape RMSE (nm)", fontsize=8.5)
    ax_d.grid(True, alpha=0.3)
    ax_d.legend(fontsize=7.8)

    fig.suptitle(
        "Parametric AFM Study: Stiffness, Mode, Tip Sharpness, Force & Roughness Ra",
        fontsize=11.0,
        fontweight="bold",
        y=0.985,
    )
    fig.tight_layout(rect=[0.0, 0.0, 1.0, 0.96])
    _save_if_requested(fig, out_path, dpi=200)
    return fig


def plot_tip_and_mechanics_verification(
    out_path: str | Path | None = None,
) -> Figure:
    """Three-panel verification: tip geometry, Hertz-Sneddon law, and vdW curves."""
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12.6, 3.7), dpi=180)

    r = np.linspace(-55.0, 55.0, 400)
    for rad, col in [(3.0, "#1f77b4"), (15.0, "#2ca02c"), (35.0, "#d62728")]:
        t = tip_profile_nm(r, tip_radius_nm=rad, cone_half_angle_deg=18.0)
        ax1.plot(r, t, lw=1.8, color=col, label=f"R_tip = {rad:.0f} nm")
    ax1.set_title("(a) AFM Tip Profiles (18 deg cone)", fontsize=9.1, fontweight="bold")
    ax1.set_xlabel("Lateral Offset r (nm)", fontsize=8.4)
    ax1.set_ylabel("Tip Height Above Apex t(r) (nm)", fontsize=8.4)
    ax1.set_ylim(-2.0, 85.0)
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=7.6)

    forces = np.logspace(-0.5, 2.0, 90)
    e_hard = reduced_modulus_pa(SURFACES["hard"])
    e_soft = reduced_modulus_pa(SURFACES["soft"])
    f_t_soft = hertz_transition_force_nn(15.0, e_soft)
    d_hard = [hertz_sneddon_indentation_nm(f, 15.0, e_hard)[0] for f in forces]
    d_soft = [hertz_sneddon_indentation_nm(f, 15.0, e_soft)[0] for f in forces]
    ax2.loglog(forces, d_soft, color="#d62728", lw=2.0, label="Soft (120 MPa)")
    ax2.loglog(forces, d_hard, color="#1f77b4", lw=2.0, label="Hard (72 GPa)")
    ax2.axvline(
        f_t_soft, color="#555555", ls=":", lw=1.1, label=f"Soft F_t={f_t_soft:.1f} nN"
    )
    ax2.set_title("(b) Hertz-Sneddon Approx. (R=15 nm)", fontsize=9.1, fontweight="bold")
    ax2.set_xlabel("Normal Force F (nN)", fontsize=8.4)
    ax2.set_ylabel("Elastic Indentation delta (nm)", fontsize=8.4)
    ax2.grid(True, which="both", alpha=0.3)
    ax2.legend(fontsize=7.4)

    dists = np.linspace(1.5, 25.0, 120)
    a_hard = effective_hamaker_j(SURFACES["hard"])
    a_soft = effective_hamaker_j(SURFACES["soft"])
    f_h = [vdw_sphere_plane_force_nn(a_hard, 15.0, d) for d in dists]
    f_s = [vdw_sphere_plane_force_nn(a_soft, 15.0, d) for d in dists]
    g_h = [vdw_sphere_plane_gradient_n_m(a_hard, 15.0, d) for d in dists]
    ax3.semilogy(dists, f_h, color="#1f77b4", lw=1.8, label="|F_vdW| Hard (A_12)")
    ax3.semilogy(dists, f_s, color="#d62728", lw=1.6, ls="-.", label="|F_vdW| Soft (A_12)")
    ax3.semilogy(dists, g_h, color="#9467bd", lw=1.6, ls="--", label="|dF/dz| Hard (N/m)")
    ax3.set_title("(c) vdW Interaction (Combined A_12)", fontsize=9.1, fontweight="bold")
    ax3.set_xlabel("Tip-Surface Distance d (nm)", fontsize=8.4)
    ax3.set_ylabel("Magnitude (nN or N/m)", fontsize=8.4)
    ax3.grid(True, which="both", alpha=0.3)
    ax3.legend(fontsize=7.2)

    fig.tight_layout()
    _save_if_requested(fig, out_path, dpi=200)
    return fig
