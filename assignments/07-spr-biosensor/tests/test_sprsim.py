"""Comprehensive verification test suite for the Kretschmer SPR simulator (sprsim)."""

from __future__ import annotations

import pathlib

import numpy as np
import pytest

from sprsim import (
    ANTIBODY_THICKNESS_NM,
    ASSUMED_ANGLE_NOISE_DEG,
    DEFAULT_KD_NM,
    DN_DC_CM3_G,
    SPRInputs,
    analytic_spp_angle_deg,
    antibody_layer_state,
    critical_angle_deg,
    de_feijter_surface_mass_ng_mm2,
    evanescent_penetration_depth_nm,
    gold_optical_constants,
    gold_permittivity,
    langmuir_coverage,
    optimize_gold_thickness,
    pbs_buffer_refractive_index,
    sf10_refractive_index,
    simulate_spr,
    sweep_wavelengths,
    transfer_matrix_reflectance,
    water_refractive_index,
)
from sprsim.cli import main as cli_main


def test_sf10_sellmeier_catalog_values() -> None:
    n_d = sf10_refractive_index(587.56)
    assert abs(n_d - 1.72825) < 5e-4
    assert (
        sf10_refractive_index(550.0)
        > sf10_refractive_index(632.8)
        > sf10_refractive_index(850.0)
        > 1.70
    )


def test_water_and_pbs_dispersion() -> None:
    n_w = water_refractive_index(589.3)
    assert abs(n_w - 1.3330) < 5e-4
    assert abs((pbs_buffer_refractive_index(589.3) - n_w) - 0.0015) < 1e-12


def test_johnson_christy_exact_knots_and_633nm_permittivity() -> None:
    # Exact reproduction of published Johnson & Christy (1972) knots
    n_616, k_616 = gold_optical_constants(616.8)
    assert abs(n_616 - 0.21) < 1e-4
    assert abs(k_616 - 3.272) < 1e-3

    n_659, k_659 = gold_optical_constants(659.5)
    assert abs(n_659 - 0.14) < 1e-4
    assert abs(k_659 - 3.697) < 1e-3

    # Canonical Johnson & Christy value at He-Ne 632.8 nm (~ -11.75 + 1.25j)
    eps_633 = gold_permittivity(632.8)
    assert -12.1 < eps_633.real < -11.4
    assert 1.10 < eps_633.imag < 1.40


def test_fresnel_brewster_and_tir_limits() -> None:
    n0 = sf10_refractive_index(633.0)
    n1 = water_refractive_index(633.0)
    theta_b = float(np.rad2deg(np.arctan(n1 / n0)))
    theta_c = critical_angle_deg(n0, n1)

    angles = np.array([0.0, theta_b, theta_c + 2.0, theta_c + 15.0])
    rp = transfer_matrix_reflectance(angles, 633.0, (n0**2, n1**2), (), polarization="p")
    rs = transfer_matrix_reflectance(angles, 633.0, (n0**2, n1**2), (), polarization="s")

    r0_exact = ((n0 - n1) / (n0 + n1)) ** 2
    assert abs(rp[0] - r0_exact) < 1e-12
    assert abs(rs[0] - r0_exact) < 1e-12
    assert rp[1] < 1e-12
    assert rs[1] > 0.05
    assert np.allclose(rp[2:], 1.0, atol=1e-12)
    assert np.allclose(rs[2:], 1.0, atol=1e-12)


def test_energy_conservation_all_angles() -> None:
    res = simulate_spr(SPRInputs(wavelength_nm=633.0, angle_min_deg=10.0, angle_max_deg=85.0))
    for curve in res.curves:
        assert np.all(curve.reflectance_p >= -1e-12)
        assert np.all(curve.reflectance_p <= 1.0 + 1e-12)
        assert np.all(curve.reflectance_s >= -1e-12)
        assert np.all(curve.reflectance_s <= 1.0 + 1e-12)


def test_tm_excites_spr_while_te_does_not() -> None:
    res = simulate_spr(SPRInputs(wavelength_nm=633.0, concentrations_nm=(0.0,)))
    c0 = res.curves[0]
    assert c0.valid_resonance
    assert c0.r_min < 0.03
    assert c0.valley_depth > 0.85
    idx_sp = int(np.argmin(np.abs(c0.angles_deg - c0.theta_sp_deg)))
    assert c0.reflectance_s[idx_sp] > 0.85


def test_published_benchmark_sf10_50nm_au_water_633nm() -> None:
    # Published Kretschmer benchmark: SF10 prism / 50 nm Au (J&C) / pure water at 632.8 nm
    # Expected resonance angle ~ 57.0-57.4 deg (Homola 2008 / Raether 1988)
    wl = 632.8
    n_p = sf10_refractive_index(wl)
    eps_au = gold_permittivity(wl)
    n_w = water_refractive_index(wl)

    angles = np.linspace(52.0, 64.0, 2401)
    rp = transfer_matrix_reflectance(
        angles, wl, (n_p**2, eps_au, n_w**2), (50.0,), polarization="p"
    )
    theta_tmm = float(angles[int(np.argmin(rp))])
    assert 56.8 < theta_tmm < 57.6


def test_thick_film_limit_converges_to_analytic_spp() -> None:
    # 1. Real lossy J&C gold at 50 nm agrees with single-interface analytic SPP within ~0.2 deg
    wl = 633.0
    n_p = sf10_refractive_index(wl)
    eps_au = gold_permittivity(wl)
    n_buf = pbs_buffer_refractive_index(wl)
    theta_analytic = analytic_spp_angle_deg(n_p, eps_au, n_buf)

    angles = np.linspace(54.0, 62.0, 8001)
    rp_50 = transfer_matrix_reflectance(
        angles, wl, (n_p**2, eps_au, n_buf**2), (50.0,), polarization="p"
    )
    theta_50 = float(angles[int(np.argmin(rp_50))])
    assert abs(theta_50 - theta_analytic) < 0.25

    # 2. In the low-loss thick-film limit (Im(eps) -> 0.02, d = 120 nm),
    # TMM converges to the exact single-interface analytic SPP angle (< 0.005 deg).
    eps_low_loss = complex(eps_au.real, 0.02)
    theta_analytic_ll = analytic_spp_angle_deg(n_p, eps_low_loss, n_buf)
    rp_thick = transfer_matrix_reflectance(
        angles, wl, (n_p**2, eps_low_loss, n_buf**2), (120.0,), polarization="p"
    )
    theta_thick = float(angles[int(np.argmin(rp_thick))])
    assert abs(theta_thick - theta_analytic_ll) < 0.005


def test_window_invariance_of_valley_metrics() -> None:
    # FWHM, theta_sp, r_min, S, and FOM must be identical regardless of display angle window
    r_narrow = simulate_spr(
        SPRInputs(wavelength_nm=633.0, angle_min_deg=52.0, angle_max_deg=64.0, concentrations_nm=(0.0, 500.0))
    )
    r_default = simulate_spr(
        SPRInputs(wavelength_nm=633.0, angle_min_deg=48.0, angle_max_deg=68.0, concentrations_nm=(0.0, 500.0))
    )
    r_wide = simulate_spr(
        SPRInputs(wavelength_nm=633.0, angle_min_deg=48.0, angle_max_deg=89.0, concentrations_nm=(0.0, 500.0))
    )
    for c_n, c_d, c_w in zip(r_narrow.curves, r_default.curves, r_wide.curves):
        assert c_n.theta_sp_deg == c_d.theta_sp_deg == c_w.theta_sp_deg
        assert c_n.r_min == c_d.r_min == c_w.r_min
        assert c_n.fwhm_deg == c_d.fwhm_deg == c_w.fwhm_deg
        assert c_n.bulk_sensitivity_deg_per_riu == c_d.bulk_sensitivity_deg_per_riu == c_w.bulk_sensitivity_deg_per_riu
        assert c_n.fom_per_riu == c_d.fom_per_riu == c_w.fom_per_riu


def test_invalid_resonance_detection_flag() -> None:
    # An optically opaque 115 nm gold film suppresses coupling below the depth threshold
    res = simulate_spr(
        SPRInputs(wavelength_nm=633.0, gold_thickness_nm=115.0, concentrations_nm=(0.0,))
    )
    c0 = res.curves[0]
    assert not c0.valid_resonance
    assert np.isnan(c0.fwhm_deg)
    assert "No valid resonance" in c0.warning


def test_de_feijter_surface_mass_and_langmuir_isotherm() -> None:
    assert langmuir_coverage(0.0, DEFAULT_KD_NM) == 0.0
    assert abs(langmuir_coverage(DEFAULT_KD_NM, DEFAULT_KD_NM) - 0.5) < 1e-12
    assert langmuir_coverage(1e6, DEFAULT_KD_NM) > 0.999

    n_buf = pbs_buffer_refractive_index(633.0)
    st0 = antibody_layer_state(0.0, n_buf)
    st_hi = antibody_layer_state(500.0, n_buf)
    assert st0.surface_mass_ng_mm2 == 0.0
    expected_mass = de_feijter_surface_mass_ng_mm2(
        ANTIBODY_THICKNESS_NM, st_hi.n_antibody, n_buf, DN_DC_CM3_G
    )
    assert abs(st_hi.surface_mass_ng_mm2 - expected_mass) < 1e-12
    assert 5.5 < st_hi.surface_mass_ng_mm2 < 6.5


def test_bulk_sensitivity_fom_and_lod_metrics() -> None:
    res = simulate_spr(SPRInputs(wavelength_nm=633.0, concentrations_nm=(0.0, 25.0, 500.0)))
    c0 = res.curves[0]
    # Standard SF10 / 50 nm Au / PBS at 633 nm has S ~ 55-75 deg/RIU, FOM ~ 12-25 RIU^-1
    assert 45.0 < c0.bulk_sensitivity_deg_per_riu < 85.0
    assert abs(c0.fom_per_riu - c0.bulk_sensitivity_deg_per_riu / c0.fwhm_deg) < 1e-9
    assert abs(c0.lod_ri_riu - (3.0 * ASSUMED_ANGLE_NOISE_DEG / c0.bulk_sensitivity_deg_per_riu)) < 1e-12
    assert res.low_conc_sensitivity_deg_per_nm > 0.01
    assert 0.01 < res.lod_conc_nm < 1.0


def test_antibody_concentration_monotonically_redshifts_valley_with_saturation() -> None:
    concs = (0.0, 10.0, 25.0, 50.0, 100.0, 250.0, 500.0)
    res = simulate_spr(SPRInputs(wavelength_nm=633.0, concentrations_nm=concs))
    thetas = [c.theta_sp_deg for c in res.curves]
    shifts = [c.delta_theta_sp_deg for c in res.curves]

    for a, b in zip(thetas, thetas[1:]):
        assert b > a
    assert 0.5 < shifts[-1] < 1.5
    assert (shifts[2] - shifts[0]) > 5.0 * (shifts[-1] - shifts[-2])


def test_wavelength_sweep_physics_and_gold_optimization() -> None:
    wls = [550.0, 580.0, 633.0, 680.0, 750.0, 850.0]
    fixed_res = sweep_wavelengths(wls, concentration_nm=500.0, gold_thickness_nm=50.0)
    opt_res = sweep_wavelengths(wls, concentration_nm=500.0, gold_thickness_nm=None)

    thetas = [r.curves[0].theta_sp_deg for r in fixed_res]
    fwhms = [r.curves[0].fwhm_deg for r in fixed_res]
    pens = [r.curves[0].penetration_depth_nm for r in fixed_res]
    foms = [r.curves[0].fom_per_riu for r in fixed_res]

    for a, b in zip(thetas, thetas[1:]):
        assert b < a
    for a, b in zip(fwhms, fwhms[1:]):
        assert b < a
    for a, b in zip(pens, pens[1:]):
        assert b > a
    assert foms[-1] > 3.0 * foms[0]

    # Re-optimized gold thickness must achieve R_min <= fixed 50 nm at every wavelength
    for r_fix, r_opt in zip(fixed_res, opt_res):
        assert r_opt.curves[0].r_min <= r_fix.curves[0].r_min + 1e-4
        assert r_opt.curves[0].r_min < 0.01


def test_optimize_gold_thickness_bounds() -> None:
    d_550 = optimize_gold_thickness(550.0)
    d_633 = optimize_gold_thickness(633.0)
    assert 35.0 < d_550 < 52.0
    assert 42.0 < d_633 < 55.0


def test_evanescent_penetration_depth_limits() -> None:
    n_p = sf10_refractive_index(633.0)
    n_b = pbs_buffer_refractive_index(633.0)
    tc = critical_angle_deg(n_p, n_b)
    assert np.isinf(evanescent_penetration_depth_nm(tc - 1.0, 633.0, n_p, n_b))
    d_near = evanescent_penetration_depth_nm(tc + 1.0, 633.0, n_p, n_b)
    d_far = evanescent_penetration_depth_nm(tc + 10.0, 633.0, n_p, n_b)
    assert d_near > d_far > 20.0


def test_input_validation_errors() -> None:
    # 520-540 nm rejected (outside validated 550-900 nm SPR range)
    with pytest.raises(ValueError):
        simulate_spr(SPRInputs(wavelength_nm=530.0))
    with pytest.raises(ValueError):
        simulate_spr(SPRInputs(angle_min_deg=70.0, angle_max_deg=60.0))
    with pytest.raises(ValueError):
        simulate_spr(SPRInputs(concentrations_nm=(-5.0,)))
    with pytest.raises(ValueError):
        transfer_matrix_reflectance(np.array([50.0]), 633.0, (2.9, 1.8), (), polarization="x")


def test_cli_runs_and_saves_figure(tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    out_png = tmp_path / "spr_cli_test.png"
    rc = cli_main(
        [
            "--wavelength-nm",
            "633",
            "--angle-min",
            "48",
            "--angle-max",
            "68",
            "--conc-min",
            "0",
            "--conc-max",
            "500",
            "--conc-steps",
            "5",
            "--save",
            str(out_png),
        ]
    )
    assert rc == 0
    captured = capsys.readouterr().out
    assert "Human IgG (antigen) / Anti-Human IgG (antibody)" in captured
    assert "S(deg/RIU)" in captured
    assert "FOM(/RIU)" in captured
    assert out_png.exists() and out_png.stat().st_size > 10_000
