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
    antistokes_delta_lambda_nm,
    antistokes_to_stokes_ratio,
    laser_energy_ev,
    notch_filter_transmission,
    raman_shift_to_antistokes_nm,
    raman_shift_to_stokes_nm,
    simulate_raman,
    stokes_delta_lambda_nm,
    stokes_nm_to_raman_shift,
    whiteboard_verification,
)
from ramansim.cli import main as cli_main
from ramansim.plot import plot_raman_dashboard


def test_whiteboard_optical_conversion_exact() -> None:
    """Verify exact whiteboard numbers (Stokes + anti-Stokes) at 500 nm, 1000 cm^-1."""
    wb = whiteboard_verification()
    assert math.isclose(wb["nu0_cm1"], 20000.0, rel_tol=1e-12)
    assert math.isclose(wb["nu_prime_cm1"], 19000.0, rel_tol=1e-12)
    assert math.isclose(wb["k0_cm1"], 2.0 * math.pi * 20000.0, rel_tol=1e-12)
    assert math.isclose(wb["k_prime_cm1"], 2.0 * math.pi * 19000.0, rel_tol=1e-12)
    assert math.isclose(wb["lambda_prime_nm"], 1.0e4 / 19.0, rel_tol=1e-12)
    assert math.isclose(wb["delta_lambda_nm"], 1.0e4 / (20.0 * 19.0), rel_tol=1e-12)
    assert math.isclose(wb["lambda_as_nm"], 1.0e4 / 21.0, rel_tol=1e-12)
    assert math.isclose(wb["delta_lambda_as_nm"], -1.0e4 / (20.0 * 21.0), rel_tol=1e-12)


@pytest.mark.parametrize("laser_nm", SUPPORTED_LASERS_NM)
def test_stokes_and_antistokes_round_trip(laser_nm: float) -> None:
    """Forward and inverse wavelength conversions agree for both Stokes & anti-Stokes."""
    shifts = np.linspace(-RAMAN_MAX_CM1, RAMAN_MAX_CM1, 500)
    lam = raman_shift_to_stokes_nm(laser_nm, shifts)
    recovered = stokes_nm_to_raman_shift(laser_nm, lam)
    assert np.allclose(recovered, shifts, rtol=1e-11, atol=1e-10)

    pos = np.linspace(RAMAN_MIN_CM1, RAMAN_MAX_CM1, 200)
    lam_as = raman_shift_to_antistokes_nm(laser_nm, pos)
    dlam_as = antistokes_delta_lambda_nm(laser_nm, pos)
    assert np.all(lam_as < laser_nm)
    assert np.all(dlam_as < 0.0)
    assert np.allclose(dlam_as, lam_as - laser_nm, rtol=1e-12)


def test_antistokes_boltzmann_and_nu4_ratio() -> None:
    """Verify I_AS/I_S increases with T, decreases with dnu, and matches exact formula."""
    r_300 = float(antistokes_to_stokes_ratio(532.0, 1587.0, temperature_k=300.0))
    r_600 = float(antistokes_to_stokes_ratio(532.0, 1587.0, temperature_k=600.0))
    r_low_shift = float(antistokes_to_stokes_ratio(532.0, 500.0, temperature_k=300.0))
    assert 0.0 < r_300 < r_600 < 1.0
    assert r_low_shift > r_300

    # Check exact numerical value at 532 nm, 1587 cm^-1, 300 K
    nu0 = 1.0e7 / 532.0
    expected = ((nu0 + 1587.0) / (nu0 - 1587.0)) ** 4 * math.exp(
        -1.4387768775 * 1587.0 / 300.0
    )
    assert math.isclose(r_300, expected, rel_tol=1e-6)


def test_rayleigh_line_and_notch_filter_suppression() -> None:
    """Rayleigh line at 0 cm^-1: T(0) ~ 1.2e-6, T(200) > 0.998."""
    t_zero = float(notch_filter_transmission(np.array([0.0]))[0])
    t_200 = float(notch_filter_transmission(np.array([200.0]))[0])
    t_window = notch_filter_transmission(np.linspace(200.0, 3500.0, 200))
    assert 1.0e-6 <= t_zero <= 1.5e-6
    assert t_200 > 0.998
    assert float(np.min(t_window)) > 0.998

    res = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.2, temperature_k=300.0))
    idx_zero = int(np.argmin(np.abs(res.full_shift_cm1)))
    assert res.full_unfiltered[idx_zero] > 1.0e4
    assert res.full_filtered[idx_zero] < res.full_unfiltered[idx_zero] * 2.0e-6
    # Signed delta_lambda spans negative (anti-Stokes) through 0 to positive (Stokes)
    assert float(res.full_delta_lambda_nm.min()) < -50.0
    assert float(res.full_delta_lambda_nm.max()) > 50.0


def test_pristine_monolayer_signature() -> None:
    """Pristine 1L graphene at 532 nm: sharp 2D, I_2D/I_G > 2, D/D' not detectable."""
    res = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.0, impurity_pct=0.0))
    m = res.metrics
    assert m.stage == "Pristine"
    assert m.metrics_source == "noise-free model components"
    assert math.isinf(m.l_d_nm)
    assert m.i_d_i_g is None
    assert m.i_dp_i_g is None
    assert m.omega_d_cm1 is None
    assert m.omega_dp_cm1 is None
    assert m.i_d_i_dp is None
    assert m.i_2d_i_g is not None and m.i_2d_i_g > 2.0
    assert m.fwhm_2d_cm1 is not None and 22.0 <= m.fwhm_2d_cm1 <= 30.0
    assert m.omega_g_cm1 is not None and 1585.0 <= m.omega_g_cm1 <= 1589.0
    assert m.omega_2d_cm1 is not None and 2670.0 <= m.omega_2d_cm1 <= 2686.0


@pytest.mark.parametrize("noise_level", [0.005, 0.02, 0.05])
def test_pristine_noisy_no_false_d_or_dp_detection(noise_level: float) -> None:
    """Pristine graphene under noise must never report false D or D' detections."""
    for seed in range(25):
        res = simulate_raman(
            RamanInputs(layers=1, noise_level=noise_level, seed=seed)
        )
        m = res.metrics
        assert m.omega_d_cm1 is None
        assert m.omega_dp_cm1 is None
        assert m.i_d_i_g is None
        assert m.i_dp_i_g is None
        assert m.i_d_i_dp is None


@pytest.mark.parametrize("vacancy_pct", [0.25, 1.0, 3.0])
@pytest.mark.parametrize("noise_level", [0.005, 0.02, 0.05])
def test_noisy_template_id_idp_matches_noisefree_within_5pct(
    vacancy_pct: float, noise_level: float
) -> None:
    """Median noisy template-projected I_D/I_D' stays within 5% of noise-free."""
    ref = simulate_raman(RamanInputs(layers=1, vacancy_pct=vacancy_pct)).metrics.i_d_i_dp
    assert ref is not None
    vals = []
    for seed in range(60):
        m = simulate_raman(
            RamanInputs(layers=1, vacancy_pct=vacancy_pct, noise_level=noise_level, seed=seed)
        ).metrics
        if m.i_d_i_dp is not None:
            vals.append(m.i_d_i_dp)
    assert len(vals) >= 30
    median_val = float(np.median(vals))
    assert abs(median_val - ref) / ref <= 0.05


def test_layer_count_trends_1_to_10_monotonic_fwhm() -> None:
    """Across 1-10L: I_2D/I_G drops, omega_G redshifts, FWHM_2D grows monotonically."""
    results = [simulate_raman(RamanInputs(layers=n)) for n in range(1, 11)]
    i2d_ig = [r.metrics.i_2d_i_g for r in results]
    omega_g = [r.metrics.omega_g_cm1 for r in results]
    omega_2d = [r.metrics.omega_2d_cm1 for r in results]
    fwhm_2d = [r.metrics.fwhm_2d_cm1 for r in results]

    assert all(x is not None for x in omega_g + omega_2d + fwhm_2d)
    assert all(i2d_ig[i] > i2d_ig[i + 1] for i in range(9))
    assert all(omega_g[i] > omega_g[i + 1] for i in range(9))
    assert all(fwhm_2d[i] < fwhm_2d[i + 1] for i in range(9))

    assert len(results[1].layer_model.two_d_components) == 4
    assert 48.0 <= fwhm_2d[1] <= 56.0
    assert omega_2d[-1] > omega_2d[0] + 40.0
    assert i2d_ig[-1] < 0.5


def test_laser_dispersion_and_constant_cs() -> None:
    """2D/D disperse with E_L; pristine G does not; Stage-1 I_D/I_G ~ E_L^-4; C_S fixed."""
    r_500 = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.1, laser_nm=500.0))
    r_532 = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.1, laser_nm=532.0))
    r_633 = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.1, laser_nm=632.8))

    assert (
        r_500.metrics.omega_2d_cm1
        > r_532.metrics.omega_2d_cm1
        > r_633.metrics.omega_2d_cm1
    )
    assert r_500.metrics.omega_d_cm1 > r_532.metrics.omega_d_cm1 > r_633.metrics.omega_d_cm1
    assert math.isclose(r_500.metrics.omega_g_cm1, r_633.metrics.omega_g_cm1, abs_tol=1e-9)

    de = laser_energy_ev(500.0) - laser_energy_ev(632.8)
    slope_2d = (r_500.metrics.omega_2d_cm1 - r_633.metrics.omega_2d_cm1) / de
    assert 95.0 <= slope_2d <= 105.0
    assert r_633.metrics.i_d_i_g > r_532.metrics.i_d_i_g > r_500.metrics.i_d_i_g

    # Deep Stage 2 (10% vacancy): C_S is held constant across lasers (no sqrt scaling)
    d_500 = simulate_raman(RamanInputs(layers=1, vacancy_pct=10.0, laser_nm=500.0))
    d_633 = simulate_raman(RamanInputs(layers=1, vacancy_pct=10.0, laser_nm=632.8))
    assert math.isclose(d_500.metrics.i_d_i_g, d_633.metrics.i_d_i_g, rel_tol=0.02)


def test_lucchese_stage1_to_stage2_turnover_and_detectability() -> None:
    """I_D/I_G peaks near L_D ~ 3 nm; heavily damped 2D at 10% reports None."""
    pcts = [0.0, 0.05, 0.25, 1.0, 4.0, 10.0]
    res_list = [simulate_raman(RamanInputs(layers=1, vacancy_pct=p)) for p in pcts]
    ratios = [r.metrics.i_d_i_g for r in res_list]
    assert ratios[0] is None
    assert ratios[2] > ratios[1] > 0.0
    assert ratios[2] > ratios[3] > ratios[4] > ratios[5]
    # At 10% vacancy, 2D band is below detectability threshold
    assert res_list[-1].metrics.omega_2d_cm1 is None
    assert res_list[-1].metrics.fwhm_2d_cm1 is None
    assert res_list[-1].metrics.i_2d_i_g is None


def test_vacancy_vs_large_impurity_and_footprint_sensitivity() -> None:
    """Eckmann I_D/I_D', G-shift contrast, and m_imp=4 vs m_imp=1 sensitivity."""
    r_pristine = simulate_raman(RamanInputs(layers=1))
    r_vac_s1 = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.2))
    r_imp_s1 = simulate_raman(RamanInputs(layers=1, impurity_pct=0.2))
    r_mix_s1 = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.2, impurity_pct=0.8))

    assert r_vac_s1.metrics.i_d_i_dp is not None
    assert r_imp_s1.metrics.i_d_i_dp is not None
    assert r_mix_s1.metrics.i_d_i_dp is not None
    assert 6.2 <= r_vac_s1.metrics.i_d_i_dp <= 7.2
    assert 3.2 <= r_imp_s1.metrics.i_d_i_dp <= 3.8
    assert r_imp_s1.metrics.i_d_i_dp < r_mix_s1.metrics.i_d_i_dp < r_vac_s1.metrics.i_d_i_dp

    r_vac_hi = simulate_raman(RamanInputs(layers=1, vacancy_pct=5.0))
    r_imp_hi = simulate_raman(RamanInputs(layers=1, impurity_pct=5.0))
    assert r_imp_hi.metrics.omega_g_cm1 > r_pristine.metrics.omega_g_cm1 + 5.0
    assert r_vac_hi.metrics.omega_g_cm1 < r_pristine.metrics.omega_g_cm1 - 4.0

    # Footprint sensitivity: m_imp=1.0 gives 4x defect density (0.5x L_D) vs m_imp=4.0
    r_m4 = simulate_raman(
        RamanInputs(layers=1, impurity_pct=0.4, impurity_footprint_sites=4.0)
    )
    r_m1 = simulate_raman(
        RamanInputs(layers=1, impurity_pct=0.4, impurity_footprint_sites=1.0)
    )
    assert math.isclose(
        r_m1.metrics.defect_density_cm2, 4.0 * r_m4.metrics.defect_density_cm2, rel_tol=1e-12
    )
    assert math.isclose(r_m1.metrics.l_d_nm, 0.5 * r_m4.metrics.l_d_nm, rel_tol=1e-12)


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
        {"temperature_k": 0.0},
        {"impurity_footprint_sites": 0.0},
    ],
)
def test_invalid_inputs_raise_value_error(kwargs: dict) -> None:
    with pytest.raises(ValueError):
        simulate_raman(RamanInputs(**kwargs))


def test_noise_metrics_source_and_signed_plotting(tmp_path: pathlib.Path) -> None:
    """Noisy runs report total-spectrum source; both plot modes render cleanly."""
    r1 = simulate_raman(RamanInputs(layers=2, vacancy_pct=0.3, noise_level=0.02, seed=7))
    r2 = simulate_raman(RamanInputs(layers=2, vacancy_pct=0.3, noise_level=0.02, seed=7))
    assert np.array_equal(r1.intensity, r2.intensity)
    assert r1.metrics.metrics_source == "total (noisy) spectrum"

    fig1 = plot_raman_dashboard(r1, show_signed_dlambda=False)
    p1 = tmp_path / "stokes.png"
    fig1.savefig(p1, dpi=100)
    plt.close(fig1)

    fig2 = plot_raman_dashboard(r1, show_signed_dlambda=True, log_scale=True)
    p2 = tmp_path / "signed_log.png"
    fig2.savefig(p2, dpi=100)
    plt.close(fig2)
    assert p1.exists() and p1.stat().st_size > 10_000
    assert p2.exists() and p2.stat().st_size > 10_000


def test_cli_export_csv_and_plot(tmp_path: pathlib.Path) -> None:
    """CLI must run end-to-end and export both CSV and signed-dlambda PNG."""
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
            "--temperature-k",
            "300",
            "--whiteboard-check",
            "--signed-dlambda",
            "--log-scale",
            "--export-csv",
            str(csv_path),
            "--save-plot",
            str(png_path),
        ]
    )
    signed_csv = tmp_path / "spec_signed.csv"
    assert rc == 0
    assert csv_path.exists() and csv_path.stat().st_size > 10_000
    assert signed_csv.exists() and signed_csv.stat().st_size > 10_000
    signed_text = signed_csv.read_text(encoding="utf-8")
    assert "signed_raman_shift_cm1" in signed_text
    assert "-3500.0000" in signed_text
    assert png_path.exists() and png_path.stat().st_size > 10_000


def test_source_and_test_line_length_limit() -> None:
    """All ramansim/*.py and tests/*.py files stay <= 94 chars/line for Appendices."""
    root = pathlib.Path(__file__).resolve().parents[1]
    offenders = []
    for folder in ("ramansim", "tests"):
        for py_file in sorted((root / folder).glob("*.py")):
            lines = py_file.read_text(encoding="utf-8").splitlines()
            for lineno, line in enumerate(lines, 1):
                if len(line) > 94:
                    offenders.append((f"{folder}/{py_file.name}", lineno, len(line)))
    assert offenders == []
