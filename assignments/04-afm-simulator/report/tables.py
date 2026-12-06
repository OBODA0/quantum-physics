"""Generate all publication-quality tables for Assignment 4 (AFM Simulator)."""

from __future__ import annotations

import math

from afmsim.materials import SILICON_TIP, SURFACES, get_surface_material, reduced_modulus_pa
from afmsim.physics import (
    hertz_contact_radius_nm,
    simulate_contact_mode,
)
from afmsim.simulator import AFMInputs, simulate_afm


def table_material_properties() -> list[list[str]]:
    """Table 1: Mechanical and van der Waals parameters for tip and surfaces."""
    header = [
        "Component",
        "Reference Material",
        "Young's Modulus E",
        "Poisson nu",
        "Reduced E* (GPa)",
        "Hamaker A_H (10^-20 J)",
    ]
    rows = [header]
    rows.append([
        "AFM Tip",
        "Single-crystal Si <110>",
        "169.0 GPa",
        f"{SILICON_TIP.poissons_ratio:.2f}",
        "--",
        "--",
    ])
    for key in ["hard", "soft"]:
        mat = SURFACES[key]
        e_star = reduced_modulus_pa(mat, SILICON_TIP) * 1.0e-9
        e_str = (
            f"{mat.youngs_modulus_gpa:.1f} GPa"
            if mat.youngs_modulus_gpa >= 1.0
            else f"{mat.youngs_modulus_mpa:.1f} MPa"
        )
        rows.append([
            f"{key.capitalize()} Surface",
            mat.reference_material,
            e_str,
            f"{mat.poissons_ratio:.2f}",
            f"{e_star:.4f}",
            f"{mat.hamaker_j * 1.0e20:.1f}",
        ])
    return rows


def table_hertz_validation() -> list[list[str]]:
    """Table 2: End-to-end 2D flat-plane contact simulator vs. analytical Hertz law."""
    import numpy as np

    header = [
        "Surface",
        "Force F (nN)",
        "Theory delta_0 (nm)",
        "2D Sim -mean(z) (nm)",
        "Contact Radius a_0 (nm)",
        "Relative Error (%)",
    ]
    rows = [header]
    r_tip = 10.0
    flat_grid = np.zeros((32, 32), dtype=float)
    for surface_key in ["hard", "soft"]:
        mat = get_surface_material(surface_key)
        e_star = reduced_modulus_pa(mat, SILICON_TIP)
        for force_nn in [1.0, 5.0, 15.0, 40.0]:
            f_n = force_nn * 1.0e-9
            r_m = r_tip * 1.0e-9
            theory_delta = (
                ((9.0 * f_n * f_n) / (16.0 * r_m * e_star * e_star)) ** (1.0 / 3.0)
            ) * 1.0e9
            z_meas, _ = simulate_contact_mode(
                height_nm=flat_grid,
                pixel_size_nm=4.0,
                surface=mat,
                force_nn=force_nn,
                tip_radius_nm=r_tip,
            )
            sim_delta = float(-np.mean(z_meas))
            a0 = hertz_contact_radius_nm(force_nn, r_tip, e_star)
            rel_err = abs(sim_delta - theory_delta) / max(theory_delta, 1.0e-15) * 100.0
            rows.append([
                surface_key.capitalize(),
                f"{force_nn:.1f}",
                f"{theory_delta:.4f}",
                f"{sim_delta:.4f}",
                f"{a0:.3f}",
                f"{rel_err:.4f} %",
            ])
    return rows


def table_mode_surface_benchmark() -> list[list[str]]:
    """Table 3: 2x2 benchmark across Hard/Soft and Contact/Non-Contact (seed=42)."""
    header = [
        "Case (Ra=12 nm, R=10 nm)",
        "Setting",
        "Meas Ra (nm)",
        "Mean Bias (nm)",
        "RMSE (nm)",
        "Pearson r",
        "Ra_meas / Ra_real",
    ]
    cases = [
        ("Hard - Contact", "hard", "contact", 15.0, 4.0, "F = 15.0 nN"),
        ("Hard - Non-Contact", "hard", "noncontact", 15.0, 4.0, "d = 4.0 nm"),
        ("Soft - Contact", "soft", "contact", 15.0, 4.0, "F = 15.0 nN"),
        ("Soft - Non-Contact", "soft", "noncontact", 15.0, 4.0, "d = 4.0 nm"),
    ]
    rows = [header]
    for label, surf, mode, force, dist, setting in cases:
        out = simulate_afm(
            AFMInputs(
                surface=surf,
                roughness_ra_nm=12.0,
                mode=mode,
                force_nn=force,
                distance_nm=dist,
                tip_radius_nm=10.0,
                seed=42,
            )
        )
        e = out.errors
        rows.append([
            label,
            setting,
            f"{out.measured_ra_nm:.2f}",
            f"{e.mean_bias_nm:+.2f}",
            f"{e.rmse_nm:.2f}",
            f"{e.pearson_r:.4f}",
            f"{e.roughness_ratio:.3f}",
        ])
    return rows


def table_tip_sharpness_sweep() -> list[list[str]]:
    """Table 4: Effect of tip radius R_tip on Hard Contact (F=10 nN, Ra=12 nm)."""
    header = [
        "Tip Radius R_tip (nm)",
        "Sharpness Class",
        "Meas Ra (nm)",
        "Mean Bias (nm)",
        "RMSE (nm)",
        "Max |Err| (nm)",
        "Pearson r",
    ]
    rows = [header]
    from afmsim.tip import sharpness_label

    for r_tip in [2.0, 5.0, 10.0, 20.0, 35.0, 50.0]:
        out = simulate_afm(
            AFMInputs(
                surface="hard",
                roughness_ra_nm=12.0,
                mode="contact",
                force_nn=10.0,
                tip_radius_nm=r_tip,
                seed=42,
            )
        )
        e = out.errors
        rows.append([
            f"{r_tip:.1f}",
            sharpness_label(r_tip),
            f"{out.measured_ra_nm:.2f}",
            f"{e.mean_bias_nm:+.2f}",
            f"{e.rmse_nm:.2f}",
            f"{e.max_abs_error_nm:.2f}",
            f"{e.pearson_r:.4f}",
        ])
    return rows


def table_force_sweep_soft() -> list[list[str]]:
    """Table 5: Contact force sweep on Soft Surface (Ra=12 nm, R_tip=10 nm)."""
    header = [
        "Normal Force F (nN)",
        "Mean Indent (nm)",
        "Max Indent (nm)",
        "Meas Ra (nm)",
        "Mean Bias (nm)",
        "RMSE (nm)",
    ]
    rows = [header]
    for force_nn in [1.0, 5.0, 10.0, 15.0, 25.0, 40.0]:
        out = simulate_afm(
            AFMInputs(
                surface="soft",
                roughness_ra_nm=12.0,
                mode="contact",
                force_nn=force_nn,
                tip_radius_nm=10.0,
                seed=42,
            )
        )
        cd = out.contact_diag
        assert cd is not None
        e = out.errors
        rows.append([
            f"{force_nn:.1f}",
            f"{cd.mean_indentation_nm:.2f}",
            f"{cd.max_indentation_nm:.2f}",
            f"{out.measured_ra_nm:.2f}",
            f"{e.mean_bias_nm:+.2f}",
            f"{e.rmse_nm:.2f}",
        ])
    return rows


def table_noncontact_distance_sweep() -> list[list[str]]:
    """Table 6: Non-contact hover distance sweep on Soft Surface (Ra=12 nm, R=10 nm)."""
    header = [
        "Distance d (nm)",
        "|F_vdW| (nN)",
        "|dF/dz| (N/m)",
        "d_eff (nm)",
        "Meas Ra (nm)",
        "RMSE (nm)",
        "Ra_meas / Ra_real",
    ]
    rows = [header]
    for dist_nm in [2.0, 4.0, 8.0, 12.0, 18.0, 25.0]:
        out = simulate_afm(
            AFMInputs(
                surface="soft",
                roughness_ra_nm=12.0,
                mode="noncontact",
                distance_nm=dist_nm,
                tip_radius_nm=10.0,
                seed=42,
            )
        )
        nc = out.noncontact_diag
        assert nc is not None
        e = out.errors
        rows.append([
            f"{dist_nm:.1f}",
            f"{nc.vdw_force_nn:.4f}",
            f"{nc.vdw_gradient_n_m:.2e}",
            f"{nc.lateral_scale_nm:.2f}",
            f"{out.measured_ra_nm:.2f}",
            f"{e.rmse_nm:.2f}",
            f"{e.roughness_ratio:.3f}",
        ])
    return rows
