"""Unit and physics verification tests for the Assignment 4 AFM Simulator."""

from __future__ import annotations

import math

import numpy as np
import pytest

from afmsim.cli import format_terminal_report, main as cli_main
from afmsim.materials import SILICON_TIP, SURFACES, get_surface_material, reduced_modulus_pa
from afmsim.physics import (
    hertz_contact_radius_nm,
    hertz_indentation_nm,
    vdw_sphere_plane_force_nn,
    vdw_sphere_plane_gradient_n_m,
)
from afmsim.simulator import AFMInputs, simulate_afm
from afmsim.surface import generate_random_surface
from afmsim.tip import dilate_surface_with_tip, tip_profile_nm


def test_random_surface_exact_roughness_and_reproducibility():
    s1 = generate_random_surface(roughness_ra_nm=14.5, seed=101)
    s2 = generate_random_surface(roughness_ra_nm=14.5, seed=101)
    s3 = generate_random_surface(roughness_ra_nm=14.5, seed=102)

    assert s1.ra_nm == pytest.approx(14.5, rel=1e-9)
    assert float(np.mean(s1.height_nm)) == pytest.approx(0.0, abs=1e-9)
    assert np.allclose(s1.height_nm, s2.height_nm)
    assert not np.allclose(s1.height_nm, s3.height_nm)
    assert s1.rq_nm >= s1.ra_nm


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


def test_morphological_dilation_flat_and_spike_invariants():
    flat = np.full((64, 64), 7.5)
    dilated_flat = dilate_surface_with_tip(flat, pixel_size_nm=4.0, tip_radius_nm=12.0)
    assert np.allclose(dilated_flat, 7.5, atol=1e-12)

    # Single delta spike: dilation must equal max(0, H - t(r))
    spike = np.zeros((65, 65))
    spike[32, 32] = 40.0
    dx = 4.0
    dil = dilate_surface_with_tip(spike, pixel_size_nm=dx, tip_radius_nm=12.0)
    assert dil[32, 32] == pytest.approx(40.0, abs=1e-12)
    # Check 3 pixels away (r = 12 nm)
    expected = max(0.0, 40.0 - float(tip_profile_nm(np.array([3 * dx]), 12.0)[0]))
    assert dil[32, 35] == pytest.approx(expected, rel=1e-6)
    assert np.all(dil >= spike - 1e-12)


def test_hertz_analytical_power_laws_and_material_contrast():
    e_hard = reduced_modulus_pa(get_surface_material("hard"), SILICON_TIP)
    e_soft = reduced_modulus_pa(get_surface_material("soft"), SILICON_TIP)

    # Hard surface: 1 / E* = (1 - 0.17^2)/72e9 + (1 - 0.22^2)/169e9 -> E* ~ 52.3 GPa
    assert 50.0e9 < e_hard < 55.0e9
    # Soft surface: dominated by 50 MPa / (1 - 0.45^2) ~ 62.7 MPa
    assert 60.0e6 < e_soft < 65.0e6

    # Check exact F^(2/3) scaling for indentation and F^(1/3) for contact radius
    d1 = hertz_indentation_nm(5.0, 10.0, e_soft)
    d8 = hertz_indentation_nm(40.0, 10.0, e_soft)
    assert d8 / d1 == pytest.approx(8.0 ** (2.0 / 3.0), rel=1e-9)

    a1 = hertz_contact_radius_nm(5.0, 10.0, e_soft)
    a8 = hertz_contact_radius_nm(40.0, 10.0, e_soft)
    assert a8 / a1 == pytest.approx(8.0 ** (1.0 / 3.0), rel=1e-9)

    # Physical contrast at 15 nN: hard < 0.2 nm, soft > 10 nm
    assert hertz_indentation_nm(15.0, 10.0, e_hard) < 0.2
    assert hertz_indentation_nm(15.0, 10.0, e_soft) > 10.0


def test_vdw_inverse_power_laws():
    a_h = SURFACES["hard"].hamaker_j
    f2 = vdw_sphere_plane_force_nn(a_h, 10.0, 2.0)
    f6 = vdw_sphere_plane_force_nn(a_h, 10.0, 6.0)
    assert f2 / f6 == pytest.approx(9.0, rel=1e-9)

    g2 = vdw_sphere_plane_gradient_n_m(a_h, 10.0, 2.0)
    g6 = vdw_sphere_plane_gradient_n_m(a_h, 10.0, 6.0)
    assert g2 / g6 == pytest.approx(27.0, rel=1e-9)


def test_contact_mode_indents_soft_surface_far_more_than_hard():
    out_hard = simulate_afm(
        AFMInputs(surface="hard", roughness_ra_nm=12.0, mode="contact",
                  force_nn=15.0, tip_radius_nm=10.0, seed=42)
    )
    out_soft = simulate_afm(
        AFMInputs(surface="soft", roughness_ra_nm=12.0, mode="contact",
                  force_nn=15.0, tip_radius_nm=10.0, seed=42)
    )
    assert out_hard.contact_diag is not None
    assert out_soft.contact_diag is not None
    e_hard = reduced_modulus_pa(get_surface_material("hard"), SILICON_TIP)
    e_soft = reduced_modulus_pa(get_surface_material("soft"), SILICON_TIP)
    expected_ratio = (e_hard / e_soft) ** (2.0 / 3.0)
    assert out_soft.contact_diag.mean_indentation_nm / out_hard.contact_diag.mean_indentation_nm == pytest.approx(
        expected_ratio, rel=1e-6
    )
    assert out_soft.errors.mean_bias_nm < -10.0
    assert out_soft.errors.rmse_nm > out_hard.errors.rmse_nm * 3.0


def test_noncontact_preserves_soft_surface_better_than_contact():
    out_contact = simulate_afm(
        AFMInputs(surface="soft", roughness_ra_nm=12.0, mode="contact",
                  force_nn=15.0, tip_radius_nm=10.0, seed=42)
    )
    out_noncontact = simulate_afm(
        AFMInputs(surface="soft", roughness_ra_nm=12.0, mode="noncontact",
                  distance_nm=4.0, tip_radius_nm=10.0, seed=42)
    )
    assert out_noncontact.noncontact_diag is not None
    assert out_noncontact.errors.rmse_nm < out_contact.errors.rmse_nm
    assert abs(out_noncontact.errors.mean_bias_nm) < abs(out_contact.errors.mean_bias_nm)


def test_monotonic_tip_sharpness_force_and_distance_trends():
    # Blunter tip -> higher RMSE on hard contact
    rmse_sharp = simulate_afm(
        AFMInputs(surface="hard", mode="contact", force_nn=10.0, tip_radius_nm=3.0)
    ).errors.rmse_nm
    rmse_blunt = simulate_afm(
        AFMInputs(surface="hard", mode="contact", force_nn=10.0, tip_radius_nm=40.0)
    ).errors.rmse_nm
    assert rmse_blunt > rmse_sharp

    # Higher force -> deeper indentation and higher RMSE on soft contact
    rmse_low_f = simulate_afm(
        AFMInputs(surface="soft", mode="contact", force_nn=2.0, tip_radius_nm=10.0)
    ).errors.rmse_nm
    rmse_high_f = simulate_afm(
        AFMInputs(surface="soft", mode="contact", force_nn=30.0, tip_radius_nm=10.0)
    ).errors.rmse_nm
    assert rmse_high_f > rmse_low_f

    # Larger hover distance -> lower roughness recovery & higher RMSE in non-contact
    nc_near = simulate_afm(
        AFMInputs(surface="soft", mode="noncontact", distance_nm=2.0, tip_radius_nm=10.0)
    )
    nc_far = simulate_afm(
        AFMInputs(surface="soft", mode="noncontact", distance_nm=20.0, tip_radius_nm=10.0)
    )
    assert nc_far.errors.rmse_nm > nc_near.errors.rmse_nm
    assert nc_far.errors.roughness_ratio < nc_near.errors.roughness_ratio


def test_difference_map_identity_and_cli_execution(tmp_path):
    out = simulate_afm(AFMInputs(surface="hard", mode="contact", force_nn=10.0))
    assert np.allclose(
        out.difference_map_nm,
        out.measured_height_nm - out.real_surface.height_nm,
        atol=1e-12,
    )
    text = format_terminal_report(out)
    assert "WHITEBOARD INPUTS" in text
    assert "WHITEBOARD OUTPUTS" in text

    png = tmp_path / "dash.png"
    rc = cli_main([
        "--surface", "soft",
        "--roughness-nm", "12",
        "--mode", "noncontact",
        "--distance-nm", "5",
        "--tip-radius-nm", "10",
        "--out", str(png),
    ])
    assert rc == 0
    assert png.exists() and png.stat().st_size > 10_000
