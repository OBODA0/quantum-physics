"""Comprehensive verification test suite for the Kretschmer SPR simulator (sprsim)."""

from __future__ import annotations

import pathlib

import numpy as np
import pytest

from sprsim import (
    DEFAULT_KD_NM,
    SPRInputs,
    analytic_spp_angle_deg,
    antibody_layer_state,
    critical_angle_deg,
    evanescent_penetration_depth_nm,
    gold_optical_constants,
    gold_permittivity,
    langmuir_coverage,
    pbs_buffer_refractive_index,
    sf10_refractive_index,
    simulate_spr,
    sweep_wavelengths,
    transfer_matrix_reflectance,
    water_refractive_index,
)
from sprsim.cli import main as cli_main


def test_sf10_sellmeier_catalog_values() -> None:
    # Schott SF10 catalog: n_d (587.56 nm) = 1.72825, normal dispersion
    n_d = sf10_refractive_index(587.56)
    assert abs(n_d - 1.72825) < 5e-4
    n_550 = sf10_refractive_index(550.0)
    n_633 = sf10_refractive_index(632.8)
    n_850 = sf10_refractive_index(850.0)
    assert n_550 > n_633 > n_850 > 1.70


def test_water_and_pbs_dispersion() -> None:
    n_w = water_refractive_index(589.3)
    assert abs(n_w - 1.3330) < 5e-4
    n_pbs = pbs_buffer_refractive_index(589.3)
    assert abs((n_pbs - n_w) - 0.0015) < 1e-12


def test_gold_permittivity_plasmonic_regime() -> None:
    for wl in (550.0, 633.0, 750.0, 850.0):
        n_au, k_au = gold_optical_constants(wl)
        eps = gold_permittivity(wl)
        assert n_au > 0.0 and k_au > 1.5
        assert eps.real < -4.0
        assert eps.imag > 0.0
    # More negative Re(eps) at longer wavelengths (Drude-like tail)
    assert gold_permittivity(850.0).real < gold_permittivity(633.0).real < gold_permittivity(550.0).real


def test_fresnel_brewster_and_tir_limits() -> None:
    # Two-layer lossless dielectric stack (SF10 -> water) must reproduce exact Fresnel laws
    n0 = sf10_refractive_index(633.0)
    n1 = water_refractive_index(633.0)
    theta_b = float(np.rad2deg(np.arctan(n1 / n0)))
    theta_c = critical_angle_deg(n0, n1)

    angles = np.array([0.0, theta_b, theta_c + 2.0, theta_c + 15.0])
    rp = transfer_matrix_reflectance(angles, 633.0, (n0**2, n1**2), (), polarization="p")
    rs = transfer_matrix_reflectance(angles, 633.0, (n0**2, n1**2), (), polarization="s")

    # Normal incidence Fresnel reflection R0 = ((n0 - n1)/(n0 + n1))^2
    r0_exact = ((n0 - n1) / (n0 + n1)) ** 2
    assert abs(rp[0] - r0_exact) < 1e-12
    assert abs(rs[0] - r0_exact) < 1e-12
    # Exact Brewster angle: Rp = 0, Rs > 0
    assert rp[1] < 1e-12
    assert rs[1] > 0.05
    # Total internal reflection above theta_c: Rp = Rs = 1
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
    # Strong SPR valley in p-polarization (TM)
    assert c0.r_min < 0.02
    assert c0.valley_depth > 0.98
    # No SPR valley in s-polarization (TE) at theta_SP
    idx_sp = int(np.argmin(np.abs(c0.angles_deg - c0.theta_sp_deg)))
    assert c0.reflectance_s[idx_sp] > 0.85


def test_bare_gold_tmm_matches_analytic_spp_dispersion() -> None:
    wl = 633.0
    n_p = sf10_refractive_index(wl)
    eps_au = gold_permittivity(wl)
    n_buf = pbs_buffer_refractive_index(wl)
    theta_analytic = analytic_spp_angle_deg(n_p, eps_au, n_buf)

    angles = np.linspace(50.0, 66.0, 3201)
    rp = transfer_matrix_reflectance(
        angles, wl, (n_p**2, eps_au, n_buf**2), (50.0,), polarization="p"
    )
    theta_tmm = float(angles[int(np.argmin(rp))])
    # Finite 50 nm gold film has small radiative-damping shift (< 0.6 deg) from semi-infinite limit
    assert abs(theta_tmm - theta_analytic) < 0.6


def test_langmuir_binding_isotherm_properties() -> None:
    assert langmuir_coverage(0.0, DEFAULT_KD_NM) == 0.0
    assert abs(langmuir_coverage(DEFAULT_KD_NM, DEFAULT_KD_NM) - 0.5) < 1e-12
    assert langmuir_coverage(1e6, DEFAULT_KD_NM) > 0.999
    st0 = antibody_layer_state(0.0, 1.3336)
    st_hi = antibody_layer_state(500.0, 1.3336)
    assert abs(st0.n_antibody - 1.3336) < 1e-12
    assert st_hi.n_antibody > st0.n_antibody
    assert st_hi.surface_mass_ng_mm2 > 6.0


def test_antibody_concentration_monotonically_redshifts_valley_with_saturation() -> None:
    concs = (0.0, 10.0, 25.0, 50.0, 100.0, 250.0, 500.0)
    res = simulate_spr(SPRInputs(wavelength_nm=633.0, concentrations_nm=concs))
    thetas = [c.theta_sp_deg for c in res.curves]
    shifts = [c.delta_theta_sp_deg for c in res.curves]

    # Strictly monotonic increase with concentration
    for a, b in zip(thetas, thetas[1:]):
        assert b > a

    # Total shift at 500 nM is physically realistic (~0.8-1.2 deg for IgG monolayer)
    assert 0.6 < shifts[-1] < 1.5

    # Langmuir saturation: shift from 0->25 nM exceeds shift from 250->500 nM
    shift_0_25 = shifts[2] - shifts[0]
    shift_250_500 = shifts[-1] - shifts[-2]
    assert shift_0_25 > 5.0 * shift_250_500


def test_wavelength_sweep_physics_trends() -> None:
    wls = [550.0, 580.0, 633.0, 680.0, 750.0, 850.0]
    results = sweep_wavelengths(wls, concentration_nm=500.0)

    thetas = [r.curves[0].theta_sp_deg for r in results]
    fwhms = [r.curves[0].fwhm_deg for r in results]
    pens = [r.curves[0].penetration_depth_nm for r in results]
    shifts = [r.curves[1].delta_theta_sp_deg for r in results]
    foms = [s / w for s, w in zip(shifts, fwhms)]

    # Longer wavelength -> smaller theta_SP, narrower FWHM, deeper evanescent field, higher FOM
    for a, b in zip(thetas, thetas[1:]):
        assert b < a
    for a, b in zip(fwhms, fwhms[1:]):
        assert b < a
    for a, b in zip(pens, pens[1:]):
        assert b > a
    assert foms[-1] > 2.5 * foms[0]


def test_evanescent_penetration_depth_limits() -> None:
    n_p = sf10_refractive_index(633.0)
    n_b = pbs_buffer_refractive_index(633.0)
    tc = critical_angle_deg(n_p, n_b)
    assert np.isinf(evanescent_penetration_depth_nm(tc - 1.0, 633.0, n_p, n_b))
    d_near = evanescent_penetration_depth_nm(tc + 1.0, 633.0, n_p, n_b)
    d_far = evanescent_penetration_depth_nm(tc + 10.0, 633.0, n_p, n_b)
    assert d_near > d_far > 20.0


def test_input_validation_errors() -> None:
    with pytest.raises(ValueError):
        simulate_spr(SPRInputs(wavelength_nm=400.0))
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
    assert "Max resonance shift" in captured
    assert out_png.exists() and out_png.stat().st_size > 10_000
