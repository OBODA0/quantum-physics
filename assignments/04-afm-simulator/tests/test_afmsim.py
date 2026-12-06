"""Unit and physics verification tests for the Assignment 4 AFM Simulator."""

from __future__ import annotations

import math

import numpy as np
import pytest

from afmsim.cli import format_terminal_report, main as cli_main
from afmsim.materials import (
    SILICON_TIP,
    SURFACES,
    effective_hamaker_j,
    get_surface_material,
    reduced_modulus_pa,
)
from afmsim.physics import (
    hertz_contact_radius_nm,
    hertz_indentation_nm,
    hertz_sneddon_indentation_nm,
    hertz_transition_force_nn,
    vdw_sphere_plane_force_nn,
    vdw_sphere_plane_gradient_n_m,
)
from afmsim.simulator import AFMInputs, simulate_afm
from afmsim.surface import generate_random_surface
from afmsim.tip import dilate_surface_with_tip, tip_profile_nm


def test_random_surface_exact_roughness_and_reproducibility():
    s1 = generate_random_surface(roughness_ra_nm=14.5, grid_n=128, seed=101)
    s2 = generate_random_surface(roughness_ra_nm=14.5, grid_n=128, seed=101)
    s3 = generate_random_surface(roughness_ra_nm=14.5, grid_n=128, seed=102)

    assert s1.ra_nm == pytest.approx(14.5, rel=1e-9)
    assert float(np.mean(s1.height_nm)) == pytest.approx(0.0, abs=1e-9)
    assert np.allclose(s1.height_nm, s2.height_nm)
    assert not np.allclose(s1.height_nm, s3.height_nm)
    assert s1.rq_nm >= s1.ra_nm
    assert s1.rt_nm > s1.rq_nm


def test_tip_profile_continuity_and_tangency():
    r_tip = 15.0
    theta_deg = 18.0
    r_tan = r_tip * math.cos(math.radians(theta_deg))
    eps = 1.0e-5
    t_left = float(tip_profile_nm(np.array([r_tan - eps]), r_tip, theta_deg)[0])
    t_right = float(tip_profile_nm(np.array([r_tan + eps]), r_tip, theta_deg)[0])
    assert t_left == pytest.approx(t_right, abs=1e-4)
    assert float(tip_profile_nm(np.array([0.0]), r_tip, theta_deg)[0]) == 0.0

    radii = np.linspace(0.0, 50.0, 100)
    prof = tip_profile_nm(radii, r_tip, theta_deg)
    assert np.all(np.diff(prof) >= 0.0)


def test_independent_analytical_sphere_on_sphere_dilation_and_convergence():
    """Independent validation: dilating a hemisphere R_s by tip R_t yields R_s + R_t."""
    r_s = 40.0
    r_t = 20.0
    errors = []
    for n in (128, 256, 512):
        scan = 300.0
        coords = np.linspace(-0.5 * scan, 0.5 * scan, n)
        dx = float(coords[1] - coords[0])
        xx, yy = np.meshgrid(coords, coords, indexing="xy")
        rr = np.hypot(xx, yy)
        sphere = np.where(rr <= r_s, np.sqrt(np.maximum(r_s ** 2 - rr ** 2, 0.0)), 0.0)
        dil = dilate_surface_with_tip(sphere, pixel_size_nm=dx, tip_radius_nm=r_t)

        # Analytical dilated cap: z = sqrt((R_s + R_t)^2 - r^2) - R_t over cap zone
        r_cap = (r_s + r_t) * math.cos(math.radians(18.0))
        mask = rr <= 0.75 * r_cap
        exact = np.maximum(
            0.0, np.sqrt(np.maximum((r_s + r_t) ** 2 - rr ** 2, 0.0)) - r_t
        )
        rmse = float(np.sqrt(np.mean((dil[mask] - exact[mask]) ** 2)))
        errors.append(rmse)

    assert errors[2] < errors[1] < errors[0]
    assert errors[2] < 0.05  # sub-0.05 nm error at 512x512


def test_hertz_sneddon_validity_and_power_laws():
    e_hard = reduced_modulus_pa(get_surface_material("hard"), SILICON_TIP)
    e_soft = reduced_modulus_pa(get_surface_material("soft"), SILICON_TIP)
    assert 50.0e9 < e_hard < 53.0e9
    assert 140.0e6 < e_soft < 150.0e6

    # Exact F^(2/3) scaling for Hertz indentation and F^(1/3) for contact radius
    d1 = hertz_indentation_nm(2.0, 15.0, e_soft)
    d8 = hertz_indentation_nm(16.0, 15.0, e_soft)
    assert d8 / d1 == pytest.approx(8.0 ** (2.0 / 3.0), rel=1e-9)

    a1 = hertz_contact_radius_nm(2.0, 15.0, e_soft)
    a8 = hertz_contact_radius_nm(16.0, 15.0, e_soft)
    assert a8 / a1 == pytest.approx(8.0 ** (1.0 / 3.0), rel=1e-9)

    # Benchmark soft contact (5 nN, R=15 nm) is strictly within Hertz validity (a < R)
    d_bench, a_bench, reg = hertz_sneddon_indentation_nm(5.0, 15.0, e_soft)
    assert a_bench < 15.0
    assert d_bench < 15.0
    assert "Hertz" in reg

    # Deep load above F_t transitions continuously to Sneddon conical regime
    f_t = hertz_transition_force_nn(15.0, e_soft)
    d_below, _, _ = hertz_sneddon_indentation_nm(f_t - 1e-6, 15.0, e_soft)
    d_above, _, reg_hi = hertz_sneddon_indentation_nm(f_t + 1e-6, 15.0, e_soft)
    assert d_above == pytest.approx(d_below, abs=1e-2)
    assert "Sneddon" in reg_hi


def test_hamaker_combining_rule_and_vdw_power_laws():
    soft = SURFACES["soft"]
    a_12 = effective_hamaker_j(soft, SILICON_TIP)
    assert a_12 == pytest.approx(math.sqrt(SILICON_TIP.hamaker_j * soft.hamaker_j))

    f2 = vdw_sphere_plane_force_nn(a_12, 15.0, 2.0)
    f6 = vdw_sphere_plane_force_nn(a_12, 15.0, 6.0)
    assert f2 / f6 == pytest.approx(9.0, rel=1e-9)

    g2 = vdw_sphere_plane_gradient_n_m(a_12, 15.0, 2.0)
    g6 = vdw_sphere_plane_gradient_n_m(a_12, 15.0, 6.0)
    assert g2 / g6 == pytest.approx(27.0, rel=1e-9)


def test_contact_soft_vs_hard_and_noncontact_preservation():
    out_hc = simulate_afm(
        AFMInputs(surface="hard", mode="contact", force_nn=12.0, tip_radius_nm=15.0)
    )
    out_sc = simulate_afm(
        AFMInputs(surface="soft", mode="contact", force_nn=12.0, tip_radius_nm=15.0)
    )
    out_snc = simulate_afm(
        AFMInputs(surface="soft", mode="noncontact", distance_nm=4.0, tip_radius_nm=15.0)
    )
    assert out_hc.contact_diag is not None and out_sc.contact_diag is not None
    assert out_sc.contact_diag.a_over_r_ratio < 0.70

    e_hard = reduced_modulus_pa(get_surface_material("hard"), SILICON_TIP)
    e_soft = reduced_modulus_pa(get_surface_material("soft"), SILICON_TIP)
    ratio = (e_hard / e_soft) ** (2.0 / 3.0)
    flat_ratio = (
        out_sc.contact_diag.flat_indentation_nm / out_hc.contact_diag.flat_indentation_nm
    )
    assert flat_ratio == pytest.approx(ratio, rel=1e-9)
    assert out_sc.contact_diag.mean_indentation_nm > 45.0 * out_hc.contact_diag.mean_indentation_nm
    assert out_sc.errors.mean_bias_nm < 0.0
    assert out_snc.errors.mean_bias_nm > 0.0
    assert out_snc.noncontact_diag is not None


def test_monotonic_tip_force_distance_roughness_and_sensitivity():
    # Tip radius
    r_sharp = simulate_afm(
        AFMInputs(surface="hard", mode="contact", force_nn=5.0, tip_radius_nm=3.0)
    ).errors.rmse_nm
    r_blunt = simulate_afm(
        AFMInputs(surface="hard", mode="contact", force_nn=5.0, tip_radius_nm=40.0)
    ).errors.rmse_nm
    assert r_blunt > r_sharp

    # Contact force on soft surface
    f_lo = simulate_afm(
        AFMInputs(surface="soft", mode="contact", force_nn=1.0, tip_radius_nm=15.0)
    ).errors.rmse_nm
    f_hi = simulate_afm(
        AFMInputs(surface="soft", mode="contact", force_nn=25.0, tip_radius_nm=15.0)
    ).errors.rmse_nm
    assert f_hi > f_lo

    # Non-contact hover distance
    d_lo = simulate_afm(
        AFMInputs(surface="soft", mode="noncontact", distance_nm=2.0, tip_radius_nm=15.0)
    )
    d_hi = simulate_afm(
        AFMInputs(surface="soft", mode="noncontact", distance_nm=20.0, tip_radius_nm=15.0)
    )
    assert d_hi.errors.rmse_nm > d_lo.errors.rmse_nm
    assert d_hi.errors.roughness_ratio < d_lo.errors.roughness_ratio

    # Input roughness Ra sweep
    ra_lo = simulate_afm(
        AFMInputs(surface="hard", roughness_ra_nm=2.0, mode="contact", tip_radius_nm=15.0)
    ).errors.rmse_nm
    ra_hi = simulate_afm(
        AFMInputs(surface="hard", roughness_ra_nm=25.0, mode="contact", tip_radius_nm=15.0)
    ).errors.rmse_nm
    assert ra_hi > ra_lo

    # Non-contact phenomenological sensitivity c in {0.3, 0.5, 1.0}
    c_rmses = [
        simulate_afm(
            AFMInputs(
                surface="soft", mode="noncontact", distance_nm=6.0,
                tip_radius_nm=15.0, nc_coupling_c=c, grid_n=128,
            )
        ).errors.rmse_nm
        for c in (0.3, 0.5, 1.0)
    ]
    assert c_rmses[0] < c_rmses[1] < c_rmses[2]


def test_difference_map_identity_and_cli_execution(tmp_path):
    out = simulate_afm(AFMInputs(surface="hard", mode="contact", force_nn=5.0))
    assert np.allclose(
        out.difference_map_nm,
        out.measured_height_nm - out.real_surface.height_nm,
        atol=1e-12,
    )
    text = format_terminal_report(out)
    assert "WHITEBOARD INPUTS" in text
    assert "WHITEBOARD OUTPUTS" in text
    assert "Rt =" in text

    png = tmp_path / "dash.png"
    rc = cli_main([
        "--surface", "soft",
        "--roughness-nm", "10",
        "--mode", "noncontact",
        "--distance-nm", "4",
        "--tip-radius-nm", "15",
        "--out", str(png),
    ])
    assert rc == 0
    assert png.exists() and png.stat().st_size > 10_000
