"""Generate all publication-quality tables for Assignment 4 (AFM Simulator)."""

from __future__ import annotations

import math

import numpy as np

from afmsim.materials import (
    SILICON_TIP,
    SURFACES,
    effective_hamaker_j,
    reduced_modulus_pa,
)
from afmsim.physics import simulate_contact_mode, simulate_noncontact_mode
from afmsim.simulator import AFMInputs, simulate_afm
from afmsim.surface import generate_random_surface
from afmsim.tip import dilate_surface_with_tip, sharpness_label


def table_material_properties() -> list[list[str]]:
    """Table 1: Mechanical, yield, and combined Hamaker parameters."""
    header = [
        "Component",
        "Reference Material",
        "Modulus E",
        "Poisson ν",
        "E* (GPa)",
        "Yield σ_y",
        "Aᵢᵢ / A₁₂ (10⁻²⁰ J)",
    ]
    rows = [header]
    rows.append([
        "AFM Tip",
        "Poly-Si (isotropic) [7]",
        "160.0 GPa",
        f"{SILICON_TIP.poissons_ratio:.2f}",
        "—",
        "—",
        f"{SILICON_TIP.hamaker_j * 1e20:.2f} / —",
    ])
    for key in ["hard", "soft"]:
        mat = SURFACES[key]
        e_star = reduced_modulus_pa(mat, SILICON_TIP) * 1.0e-9
        a_12 = effective_hamaker_j(mat, SILICON_TIP) * 1.0e20
        e_str = (
            f"{mat.youngs_modulus_gpa:.1f} GPa"
            if mat.youngs_modulus_gpa >= 1.0
            else f"{mat.youngs_modulus_mpa:.1f} MPa"
        )
        y_str = (
            f"{mat.yield_strength_mpa / 1000.0:.1f} GPa"
            if mat.yield_strength_mpa >= 1000.0
            else f"{mat.yield_strength_mpa:.0f} MPa"
        )
        rows.append([
            f"{key.capitalize()} Surface",
            mat.reference_material,
            e_str,
            f"{mat.poissons_ratio:.2f}",
            f"{e_star:.4f}",
            y_str,
            f"{mat.hamaker_j * 1e20:.1f} / {a_12:.2f}",
        ])
    return rows


def table_independent_validation_and_convergence() -> list[list[str]]:
    """Table 2: Independent sphere dilation & downsampled 512->256->128 rough check.

    Both benchmarks use the exact same 500 nm domain and identical pixel spacing.
    For the rough surface, ONE 512x512 master surface (seed=42) is generated and
    downsampled via striding (::2, ::4) so every grid evaluates the exact same
    underlying physical topography.
    """
    header = [
        "Grid (N × N)",
        "Pixel Δx (nm)",
        "Sphere Dilation RMSE (nm)",
        "Sphere Max |Err| (nm)",
        "Same-Surface Hard Contact RMSE vs 512 (nm)",
        "Same-Surface Soft NC RMSE vs 512 (nm)",
    ]
    rows = [header]
    r_s, r_t = 40.0, 20.0
    r_cap = (r_s + r_t) * math.cos(math.radians(18.0))

    # Build ONE high-resolution 512x512 master rough surface on 500 nm domain
    master = generate_random_surface(
        roughness_ra_nm=10.0, scan_size_nm=500.0, grid_n=512, seed=42
    )
    z_hc_512, _ = simulate_contact_mode(
        master.height_nm, master.pixel_size_nm, SURFACES["hard"], 2.5, 15.0
    )
    z_nc_512, _ = simulate_noncontact_mode(
        master.height_nm, master.pixel_size_nm, SURFACES["soft"], 4.0, 15.0
    )

    for n, stride in ((128, 4), (256, 2), (512, 1)):
        # 1. Analytical sphere-on-sphere dilation on identical 500 nm domain
        coords = np.linspace(-250.0, 250.0, n)
        dx = float(coords[1] - coords[0])
        xx, yy = np.meshgrid(coords, coords, indexing="xy")
        rr = np.hypot(xx, yy)
        sphere = np.where(rr <= r_s, np.sqrt(np.maximum(r_s ** 2 - rr ** 2, 0.0)), 0.0)
        dil = dilate_surface_with_tip(sphere, pixel_size_nm=dx, tip_radius_nm=r_t)
        mask = rr <= 0.75 * r_cap
        exact = np.maximum(
            0.0, np.sqrt(np.maximum((r_s + r_t) ** 2 - rr ** 2, 0.0)) - r_t
        )
        diff = dil[mask] - exact[mask]
        sp_rmse = float(np.sqrt(np.mean(diff ** 2)))
        sp_max = float(np.max(np.abs(diff)))

        # 2. Same physical rough surface downsampled to N x N vs 512 reference
        z_sub = master.height_nm[::stride, ::stride]
        dx_sub = master.pixel_size_nm * stride
        if stride == 1:
            hc_err_str = "0.000 (ref)"
            nc_err_str = "0.000 (ref)"
        else:
            z_hc_sub, _ = simulate_contact_mode(
                z_sub, dx_sub, SURFACES["hard"], 2.5, 15.0
            )
            z_nc_sub, _ = simulate_noncontact_mode(
                z_sub, dx_sub, SURFACES["soft"], 4.0, 15.0
            )
            hc_ref = z_hc_512[::stride, ::stride]
            nc_ref = z_nc_512[::stride, ::stride]
            hc_err = float(np.sqrt(np.mean((z_hc_sub - hc_ref) ** 2)))
            nc_err = float(np.sqrt(np.mean((z_nc_sub - nc_ref) ** 2)))
            hc_err_str = f"{hc_err:.3f}"
            nc_err_str = f"{nc_err:.3f}"

        dx_label = f"{dx:.2f}" if stride == 1 else f"{dx:.2f} ({dx_sub:.2f}*)"
        rows.append([
            f"{n} × {n}",
            dx_label,
            f"{sp_rmse:.4f}",
            f"{sp_max:.4f}",
            hc_err_str,
            nc_err_str,
        ])
    return rows


def table_multiseed_benchmark(n_seeds: int = 25) -> list[list[str]]:
    """Table 3: 25-seed mean ± std benchmark including Leveled RMSE & d_eq."""
    header = [
        "Case (Rₐ = 10 nm, R_tip = 15 nm)",
        "Setting / d_eq",
        "Mean Bias (nm)",
        "Raw RMSE (nm)",
        "Leveled RMSE (nm)",
        "Rₐ,meas / Rₐ,real",
    ]
    cases = [
        ("Hard — Contact", "hard", "contact", 2.5, 4.0, "F = 2.5 nN"),
        ("Hard — Non-Contact", "hard", "noncontact", 2.5, 4.0, "d_eq = 4.00 nm"),
        ("Soft — Contact (small-strain)", "soft", "contact", 2.5, 4.0, "F = 2.5 nN"),
        ("Soft — Contact (moderate)", "soft", "contact", 12.0, 4.0, "F = 12.0 nN"),
        ("Soft — Non-Contact", "soft", "noncontact", 2.5, 4.0, "d_eq = 3.83 nm"),
    ]
    rows = [header]
    store: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = {}
    for label, surf, mode, force, dist, setting in cases:
        biases, rmses, levs, ratios = [], [], [], []
        for s in range(n_seeds):
            out = simulate_afm(
                AFMInputs(
                    surface=surf, roughness_ra_nm=10.0, mode=mode,
                    force_nn=force, distance_nm=dist, tip_radius_nm=15.0,
                    grid_n=128, seed=s,
                )
            )
            biases.append(out.errors.mean_bias_nm)
            rmses.append(out.errors.rmse_nm)
            levs.append(out.errors.leveled_rmse_nm)
            ratios.append(out.errors.roughness_ratio)
        b_arr, r_arr, l_arr, ra_arr = (
            np.array(biases), np.array(rmses), np.array(levs), np.array(ratios)
        )
        store[label] = (b_arr, r_arr, l_arr, ra_arr)
        rows.append([
            label,
            setting,
            f"{np.mean(b_arr):+.2f} ± {np.std(b_arr):.2f}",
            f"{np.mean(r_arr):.2f} ± {np.std(r_arr):.2f}",
            f"{np.mean(l_arr):.2f} ± {np.std(l_arr):.2f}",
            f"{np.mean(ra_arr):.3f} ± {np.std(ra_arr):.3f}",
        ])

    # Paired Hard NC - Soft NC difference across the exact same 25 seeds
    hb, hr, hl, hra = store["Hard — Non-Contact"]
    sb, sr, sl, sra = store["Soft — Non-Contact"]
    rows.append([
        "Paired Δ (Hard NC − Soft NC)",
        "Δd_eq = +0.17 nm",
        f"{np.mean(hb - sb):+.3f} ± {np.std(hb - sb):.3f}",
        f"{np.mean(hr - sr):+.3f} ± {np.std(hr - sr):.3f}",
        f"{np.mean(hl - sl):+.3f} ± {np.std(hl - sl):.3f}",
        f"{np.mean(hra - sra):+.4f} ± {np.std(hra - sra):.4f}",
    ])
    return rows


def table_tip_sharpness_sweep() -> list[list[str]]:
    """Table 4: Effect of tip radius R_tip on Hard Contact (F=2.5 nN, 256x256)."""
    header = [
        "R_tip (nm)",
        "Sharpness Class",
        "Meas Rₐ (nm)",
        "Mean Bias (nm)",
        "Raw RMSE (nm)",
        "Leveled RMSE (nm)",
        "Pearson r",
    ]
    rows = [header]
    for r_tip in [3.0, 6.0, 10.0, 15.0, 25.0, 40.0, 50.0]:
        out = simulate_afm(
            AFMInputs(
                surface="hard", roughness_ra_nm=10.0, mode="contact",
                force_nn=2.5, tip_radius_nm=r_tip, grid_n=256, seed=42,
            )
        )
        e = out.errors
        rows.append([
            f"{r_tip:.1f}",
            sharpness_label(r_tip),
            f"{out.measured_ra_nm:.2f}",
            f"{e.mean_bias_nm:+.2f}",
            f"{e.rmse_nm:.2f}",
            f"{e.leveled_rmse_nm:.2f}",
            f"{e.pearson_r:.4f}",
        ])
    return rows


def table_force_sweep_soft() -> list[list[str]]:
    """Table 5: Contact force sweep on Soft Surface with flat/mean delta & kappa=0."""
    header = [
        "Force F (nN)",
        "a₀ / R_tip",
        "Flat δ₀ / Mean δ (nm)",
        "Hertz p₀ (MPa)",
        "Contact Regime",
        "Lev RMSE: κ≠0 / κ=0",
    ]
    rows = [header]
    for force_nn in [1.0, 2.5, 6.0, 12.0, 20.0, 35.0, 45.0]:
        out = simulate_afm(
            AFMInputs(
                surface="soft", roughness_ra_nm=10.0, mode="contact",
                force_nn=force_nn, tip_radius_nm=15.0, grid_n=256, seed=42,
            )
        )
        out_u = simulate_afm(
            AFMInputs(
                surface="soft", roughness_ra_nm=10.0, mode="contact",
                force_nn=force_nn, tip_radius_nm=15.0, enable_curvature=False,
                grid_n=256, seed=42,
            )
        )
        cd = out.contact_diag
        assert cd is not None
        e = out.errors
        if "Sneddon" in cd.regime_label:
            short_reg = "Approx. Sneddon"
        elif "small-strain" in cd.regime_label:
            short_reg = "Hertz (small-strain)"
        else:
            short_reg = "Hertz (moderate)"
        p0_str = (
            "N/A (conical)"
            if math.isnan(cd.peak_pressure_mpa)
            else f"{cd.peak_pressure_mpa:.1f}"
        )
        rows.append([
            f"{force_nn:.1f}",
            f"{cd.a_over_r_ratio:.3f}",
            f"{cd.flat_indentation_nm:.2f} / {cd.mean_indentation_nm:.2f}",
            p0_str,
            short_reg,
            f"{e.leveled_rmse_nm:.2f} / {out_u.errors.leveled_rmse_nm:.2f} nm",
        ])
    return rows


def table_roughness_sweep() -> list[list[str]]:
    """Table 6: Parametric sweep of whiteboard input average roughness Rₐ."""
    header = [
        "Input Rₐ (nm)",
        "Hard Contact Lev RMSE",
        "Soft Contact Lev RMSE",
        "Soft NC Lev RMSE",
        "Hard Contact Rₐ,meas/Rₐ",
        "Soft NC Rₐ,meas/Rₐ",
    ]
    rows = [header]
    for ra in [2.0, 5.0, 10.0, 15.0, 25.0, 35.0]:
        hc = simulate_afm(
            AFMInputs(
                surface="hard", roughness_ra_nm=ra, mode="contact",
                force_nn=2.5, tip_radius_nm=15.0, grid_n=256, seed=42,
            )
        )
        sc = simulate_afm(
            AFMInputs(
                surface="soft", roughness_ra_nm=ra, mode="contact",
                force_nn=2.5, tip_radius_nm=15.0, grid_n=256, seed=42,
            )
        )
        snc = simulate_afm(
            AFMInputs(
                surface="soft", roughness_ra_nm=ra, mode="noncontact",
                distance_nm=4.0, tip_radius_nm=15.0, grid_n=256, seed=42,
            )
        )
        rows.append([
            f"{ra:.1f}",
            f"{hc.errors.leveled_rmse_nm:.2f} nm",
            f"{sc.errors.leveled_rmse_nm:.2f} nm",
            f"{snc.errors.leveled_rmse_nm:.2f} nm",
            f"{hc.errors.roughness_ratio:.3f}",
            f"{snc.errors.roughness_ratio:.3f}",
        ])
    return rows


def table_noncontact_distance_and_sensitivity() -> list[list[str]]:
    """Table 7: Non-contact distance sweep + phenomenological c sensitivity."""
    header = [
        "d (nm) / c",
        "d_eq (nm)",
        "|F_vdW| (nN)",
        "|∂F/∂z| (N/m)",
        "d_eff (nm)",
        "Lev RMSE (nm)",
        "Rₐ,meas / Rₐ",
    ]
    rows = [header]
    configs = [
        (2.0, 0.5),
        (4.0, 0.5),
        (8.0, 0.5),
        (12.0, 0.5),
        (18.0, 0.5),
        (25.0, 0.5),
        (4.0, 0.3),
        (4.0, 1.0),
        (12.0, 0.3),
        (12.0, 1.0),
    ]
    for dist_nm, c_val in configs:
        out = simulate_afm(
            AFMInputs(
                surface="soft", roughness_ra_nm=10.0, mode="noncontact",
                distance_nm=dist_nm, tip_radius_nm=15.0, nc_coupling_c=c_val,
                grid_n=256, seed=42,
            )
        )
        nc = out.noncontact_diag
        assert nc is not None
        e = out.errors
        tag = f"{dist_nm:.1f} (c={c_val:.1f})"
        rows.append([
            tag,
            f"{nc.equilibrium_distance_nm:.2f}",
            f"{nc.vdw_force_nn:.4f}",
            f"{nc.vdw_gradient_n_m:.2e}",
            f"{nc.lateral_scale_nm:.2f}",
            f"{e.leveled_rmse_nm:.2f}",
            f"{e.roughness_ratio:.3f}",
        ])
    return rows
