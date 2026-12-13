"""Physics and unit verification suite for the graphene Raman simulator."""

from __future__ import annotations

import math
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pytest

from ramansim import (
    RAMAN_MAX_CM1,
    RAMAN_MIN_CM1,
    SUPPORTED_LASERS_NM,
    RamanInputs,
    laser_energy_ev,
    notch_filter_transmission,
    raman_shift_to_stokes_nm,
    simulate_raman,
    stokes_delta_lambda_nm,
    stokes_nm_to_raman_shift,
    whiteboard_verification,
)
from ramansim.cli import main as cli_main
from ramansim.plot import plot_raman_dashboard


def test_whiteboard_optical_conversion_exact() -> None:
    """Verify exact whiteboard numbers: lambda_0=500 nm, Delta_nu=1000 cm^-1."""
    wb = whiteboard_verification()
    assert math.isclose(wb["nu0_cm1"], 20000.0, rel_tol=1e-12)
    assert math.isclose(wb["nu_prime_cm1"], 19000.0, rel_tol=1e-12)
    assert math.isclose(wb["k0_cm1"], 2.0 * math.pi * 20000.0, rel_tol=1e-12)
    assert math.isclose(wb["k_prime_cm1"], 2.0 * math.pi * 19000.0, rel_tol=1e-12)
    assert math.isclose(wb["lambda_prime_nm"], 1.0e4 / 19.0, rel_tol=1e-12)
    assert math.isclose(wb["delta_lambda_nm"], 1.0e4 / (20.0 * 19.0), rel_tol=1e-12)
    assert math.isclose(wb["lambda_prime_nm"], 526.3157894736842, rel_tol=1e-12)
    assert math.isclose(wb["delta_lambda_nm"], 26.31578947368421, rel_tol=1e-12)


@pytest.mark.parametrize("laser_nm", SUPPORTED_LASERS_NM)
def test_stokes_round_trip_conversion(laser_nm: float) -> None:
    """Forward and inverse Stokes conversions must agree to machine precision."""
    shifts = np.linspace(RAMAN_MIN_CM1, RAMAN_MAX_CM1, 500)
    stokes = raman_shift_to_stokes_nm(laser_nm, shifts)
    recovered = stokes_nm_to_raman_shift(laser_nm, stokes)
    assert np.allclose(recovered, shifts, rtol=1e-11, atol=1e-10)
    dlam = stokes_delta_lambda_nm(laser_nm, shifts)
    assert np.allclose(dlam, stokes - laser_nm, rtol=1e-12)
    assert np.all(np.diff(dlam) > 0.0)


def test_notch_filter_blocks_rayleigh_and_passes_raman_window() -> None:
    """Rayleigh filter must block 0 cm^-1 and transmit >99% across 200-3500 cm^-1."""
    t_zero = float(notch_filter_transmission(np.array([0.0]))[0])
    t_window = notch_filter_transmission(np.linspace(200.0, 3500.0, 200))
    assert t_zero < 0.01
    assert float(np.min(t_window)) > 0.99


def test_pristine_monolayer_signature() -> None:
    """Pristine 1L graphene at 532 nm: sharp 2D, I_2D/I_G > 2, no D band."""
    res = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.0, impurity_pct=0.0))
    m = res.metrics
    assert m.stage == "Pristine"
    assert math.isinf(m.l_d_nm)
    assert m.i_d_i_g == 0.0
    assert m.i_dp_i_g == 0.0
    assert m.i_2d_i_g > 2.0
    assert 22.0 <= m.fwhm_2d_cm1 <= 30.0
    assert 1585.0 <= m.omega_g_cm1 <= 1589.0
    assert 2670.0 <= m.omega_2d_cm1 <= 2686.0


def test_layer_count_trends_1_to_10() -> None:
    """Across 1-10L: I_2D/I_G decreases, omega_G redshifts, 2D broadens & blueshifts."""
    results = [simulate_raman(RamanInputs(layers=n)) for n in range(1, 11)]
    i2d_ig = [r.metrics.i_2d_i_g for r in results]
    omega_g = [r.metrics.omega_g_cm1 for r in results]
    omega_2d = [r.metrics.omega_2d_cm1 for r in results]
    fwhm_2d = [r.metrics.fwhm_2d_cm1 for r in results]

    # Strictly monotonic I_2D/I_G drop and G-band redshift toward bulk graphite
    assert all(i2d_ig[i] > i2d_ig[i + 1] for i in range(9))
    assert all(omega_g[i] > omega_g[i + 1] for i in range(9))

    # Bilayer 2D must have 4 sub-peaks and substantially broader FWHM than 1L
    assert len(results[1].layer_model.two_d_components) == 4
    assert fwhm_2d[1] > fwhm_2d[0] + 18.0

    # 10L graphite-like 2D must be blueshifted and broader than 1L
    assert omega_2d[-1] > omega_2d[0] + 35.0
    assert fwhm_2d[-1] > fwhm_2d[0] + 30.0
    assert i2d_ig[-1] < 0.5


def test_laser_dispersion_and_cancado_scaling() -> None:
    """2D and D bands disperse with E_L; pristine G does not; I_D/I_G ~ E_L^-4."""
    r_500 = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.1, laser_nm=500.0))
    r_532 = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.1, laser_nm=532.0))
    r_633 = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.1, laser_nm=632.8))

    # Higher photon energy -> higher D and 2D wavenumbers
    assert r_500.metrics.omega_2d_cm1 > r_532.metrics.omega_2d_cm1 > r_633.metrics.omega_2d_cm1
    assert r_500.metrics.omega_d_cm1 > r_532.metrics.omega_d_cm1 > r_633.metrics.omega_d_cm1
    assert math.isclose(r_500.metrics.omega_g_cm1, r_633.metrics.omega_g_cm1, abs_tol=1e-9)

    # Check 2D dispersion slope ~ 100 cm^-1/eV
    de = laser_energy_ev(500.0) - laser_energy_ev(632.8)
    slope_2d = (r_500.metrics.omega_2d_cm1 - r_633.metrics.omega_2d_cm1) / de
    assert 95.0 <= slope_2d <= 105.0

    # Cançado E_L^-4 scaling: lower photon energy -> larger I_D/I_G in Stage 1
    assert r_633.metrics.i_d_i_g > r_532.metrics.i_d_i_g > r_500.metrics.i_d_i_g


def test_lucchese_stage1_to_stage2_turnover() -> None:
    """I_D/I_G must rise in Stage 1, peak near L_D ~ 3 nm, then fall in Stage 2."""
    pcts = [0.0, 0.05, 0.25, 1.0, 4.0, 10.0]
    ratios = [simulate_raman(RamanInputs(layers=1, vacancy_pct=p)).metrics.i_d_i_g for p in pcts]
    assert ratios[0] == 0.0
    assert ratios[2] > ratios[1] > ratios[0]
    assert ratios[2] > ratios[3] > ratios[4] > ratios[5]


def test_vacancy_vs_large_impurity_discrimination() -> None:
    """Eckmann I_D/I_D' and G-band shift must clearly distinguish defect types."""
    r_pristine = simulate_raman(RamanInputs(layers=1))
    r_vac_s1 = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.2))
    r_imp_s1 = simulate_raman(RamanInputs(layers=1, impurity_pct=0.2))
    r_mix_s1 = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.2, impurity_pct=0.8))

    # Eckmann I_D/I_D' signature: vacancy ~ 7 vs. large impurity ~ 3.5
    assert 6.2 <= r_vac_s1.metrics.i_d_i_dp <= 7.2
    assert 3.2 <= r_imp_s1.metrics.i_d_i_dp <= 3.8
    assert r_imp_s1.metrics.i_d_i_dp < r_mix_s1.metrics.i_d_i_dp < r_vac_s1.metrics.i_d_i_dp

    # High-concentration G-band shift contrast:
    # large impurities upshift G; high vacancies soften G in Stage 2
    r_vac_hi = simulate_raman(RamanInputs(layers=1, vacancy_pct=5.0))
    r_imp_hi = simulate_raman(RamanInputs(layers=1, impurity_pct=5.0))
    assert r_imp_hi.metrics.omega_g_cm1 > r_pristine.metrics.omega_g_cm1 + 5.0
    assert r_vac_hi.metrics.omega_g_cm1 < r_pristine.metrics.omega_g_cm1 - 4.0

    # Both defects damp 2D and broaden G
    assert r_vac_hi.metrics.i_2d_i_g < r_pristine.metrics.i_2d_i_g * 0.2
    assert r_imp_hi.metrics.i_2d_i_g < r_pristine.metrics.i_2d_i_g * 0.2
    assert r_vac_hi.metrics.fwhm_g_cm1 > r_pristine.metrics.fwhm_g_cm1 + 30.0
    assert r_imp_hi.metrics.fwhm_g_cm1 > r_pristine.metrics.fwhm_g_cm1 + 35.0


@pytest.mark.parametrize(
    "kwargs",
    [
        {"layers": 0},
        {"layers": 11},
        {"vacancy_pct": -0.1},
        {"vacancy_pct": 10.5},
        {"impurity_pct": -1.0},
        {"impurity_pct": 12.0},
        {"laser_nm": 0.0},
    ],
)
def test_invalid_inputs_raise_value_error(kwargs: dict) -> None:
    with pytest.raises(ValueError):
        simulate_raman(RamanInputs(**kwargs))


def test_noise_reproducibility_and_plotting(tmp_path: pathlib.Path) -> None:
    """Noise with a fixed seed is reproducible; dashboard plot renders cleanly."""
    r1 = simulate_raman(RamanInputs(layers=2, vacancy_pct=0.3, noise_level=0.02, seed=7))
    r2 = simulate_raman(RamanInputs(layers=2, vacancy_pct=0.3, noise_level=0.02, seed=7))
    assert np.array_equal(r1.intensity, r2.intensity)
    assert not np.array_equal(r1.intensity, r1.clean_intensity)

    fig = plot_raman_dashboard(r1)
    out_png = tmp_path / "dashboard.png"
    fig.savefig(out_png, dpi=100)
    plt.close(fig)
    assert out_png.exists() and out_png.stat().st_size > 10_000


def test_cli_export_csv_and_plot(tmp_path: pathlib.Path) -> None:
    """CLI must run end-to-end and export both CSV and PNG artifacts."""
    csv_path = tmp_path / "spec.csv"
    png_path = tmp_path / "spec.png"
    rc = cli_main(
        [
            "--layers",
            "3",
            "--vacancy-pct",
            "0.4",
            "--impurity-pct",
            "0.2",
            "--laser-nm",
            "500",
            "--whiteboard-check",
            "--export-csv",
            str(csv_path),
            "--save-plot",
            str(png_path),
        ]
    )
    assert rc == 0
    assert csv_path.exists() and csv_path.stat().st_size > 10_000
    assert png_path.exists() and png_path.stat().st_size > 10_000


def test_package_source_line_length_limit() -> None:
    """All ramansim/*.py files must stay <= 94 chars/line for clean Appendix A."""
    pkg_dir = pathlib.Path(__file__).resolve().parents[1] / "ramansim"
    offenders = []
    for py_file in sorted(pkg_dir.glob("*.py")):
        for lineno, line in enumerate(py_file.read_text(encoding="utf-8").splitlines(), 1):
            if len(line) > 94:
                offenders.append((py_file.name, lineno, len(line)))
    assert offenders == []
