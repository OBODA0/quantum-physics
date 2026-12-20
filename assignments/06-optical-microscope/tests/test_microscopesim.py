"""Unit and physics verification tests for the Basic Optical Microscope Simulator."""

from __future__ import annotations

import math
import pathlib

import numpy as np
import pytest

from microscopesim import (
    CAMERA_PIXELS,
    CAMERA_SENSOR_WIDTH_UM,
    DEFAULT_COHERENCE_RATIO,
    DEFAULT_CONDENSER_R2_MAX,
    HALOGEN_TEMP_K,
    MIN_WAVELENGTH_NM,
    PARTICLE_DIAMETER_UM,
    SUPPORTED_MAGNIFICATIONS,
    SUPPORTED_NAS,
    WATER_REFRACTIVE_INDEX,
    WORKING_DISTANCE_CM,
    MicroscopeInputs,
    abbe_resolution_um,
    anomalous_diffraction_q_ext,
    bhmie_sphere,
    camera_nyquist_resolution_um,
    cie1931_cmf,
    circle_of_confusion_radius_um,
    collection_half_angle_deg,
    cutoff_radius_comparison,
    depth_of_field_um,
    dielectric_sphere_transmission,
    effective_abbe_resolution_um,
    field_of_view_um,
    fresnel_two_surface_transmittance,
    halogen_rgb_weights,
    kohler_disk_offsets,
    linear_to_srgb,
    nonparaxial_depth_of_field_um,
    object_pixel_size_um,
    paraxial_ball_lens_bfl_um,
    paraxial_ball_lens_efl_um,
    photopic_luminance_weights,
    planck_spectral_radiance,
    polychromatic_mie_q_ext,
    rayleigh_resolution_um,
    resolution_regime,
    simulate_microscope,
    snell_deflection_angle_rad,
    sphere_chord_thickness_um,
    thin_lens_ball_focus_um,
)
from microscopesim.cli import main as cli_main
from microscopesim.optics import image_monochromatic_field


# ---------------------------------------------------------------------------
# 1. Halogen source & colorimetry tests
# ---------------------------------------------------------------------------

def test_planck_halogen_peaks_in_near_ir_and_rises_across_visible() -> None:
    """At T = 3200 K (Wien peak ~906 nm), spectral radiance increases from blue to red."""
    lam = np.array([435.0, 550.0, 660.0])
    rad = planck_spectral_radiance(lam, HALOGEN_TEMP_K)
    assert np.all(rad > 0.0)
    assert rad[0] < rad[1] < rad[2]


def test_cie1931_cmf_non_negative_and_peaks_near_555nm() -> None:
    lam = np.linspace(400.0, 700.0, 301)
    x_bar, y_bar, z_bar = cie1931_cmf(lam)
    assert np.all(y_bar >= 0.0)
    assert np.all(z_bar >= 0.0)
    peak_y_nm = lam[int(np.argmax(y_bar))]
    assert 550.0 <= peak_y_nm <= 565.0


def test_halogen_background_is_warm_white_in_srgb() -> None:
    weights = halogen_rgb_weights()
    bg_linear = np.sum(weights, axis=0)
    bg_srgb = linear_to_srgb(bg_linear)
    assert bg_srgb.shape == (3,)
    assert np.all((bg_srgb > 0.7) & (bg_srgb < 1.0))
    # Warm halogen white: R > G > B
    assert bg_srgb[0] > bg_srgb[1] > bg_srgb[2]


# ---------------------------------------------------------------------------
# 2. Sample dielectric sphere physics tests
# ---------------------------------------------------------------------------

def test_sphere_chord_thickness_geometry() -> None:
    r = np.array([0.0, 1.5, 2.5, 3.0])
    h = sphere_chord_thickness_um(r, radius_um=2.5)
    assert math.isclose(h[0], 5.0, rel_tol=1e-12)
    assert math.isclose(h[1], 4.0, rel_tol=1e-12)
    assert h[2] == 0.0 and h[3] == 0.0


def test_index_matching_gives_unit_transmission_and_zero_deflection() -> None:
    r = np.linspace(0.0, 2.49, 50)
    t_f = fresnel_two_surface_transmittance(r, 2.5, n_particle=1.33, n_medium=1.33)
    delta = snell_deflection_angle_rad(r, 2.5, n_particle=1.33, n_medium=1.33)
    assert np.allclose(t_f, 1.0, rtol=0.0, atol=1e-12)
    assert np.allclose(delta, 0.0, rtol=0.0, atol=1e-12)


def test_fresnel_transmittance_drops_toward_rim_and_with_higher_n() -> None:
    r = np.array([0.0, 1.25, 2.4])
    t_low = fresnel_two_surface_transmittance(r, 2.5, n_particle=1.46)
    t_high = fresnel_two_surface_transmittance(r, 2.5, n_particle=2.00)
    # Normal incidence reflectance is tiny; grazing incidence reflectance is larger
    assert t_low[0] > t_low[2]
    assert t_high[0] > t_high[2]
    # Higher index contrast => lower transmittance
    assert np.all(t_high < t_low)


# ---------------------------------------------------------------------------
# 3. Objective optics & scaling law tests
# ---------------------------------------------------------------------------

def test_magnification_fov_and_pixel_pitch_scale_inversely() -> None:
    fov_5 = field_of_view_um(5)
    fov_20 = field_of_view_um(20)
    fov_40 = field_of_view_um(40)
    assert math.isclose(fov_5 / fov_20, 4.0, rel_tol=1e-12)
    assert math.isclose(fov_5 / fov_40, 8.0, rel_tol=1e-12)
    assert math.isclose(fov_40, CAMERA_SENSOR_WIDTH_UM / 40.0, rel_tol=1e-12)
    assert math.isclose(object_pixel_size_um(40), fov_40 / CAMERA_PIXELS, rel_tol=1e-12)


def test_abbe_rayleigh_and_dof_scaling_with_na() -> None:
    # Abbe and Rayleigh scale as 1/NA; DOF scales as 1/NA^2
    assert math.isclose(abbe_resolution_um(0.25) / abbe_resolution_um(0.50), 2.0, rel_tol=1e-12)
    assert math.isclose(abbe_resolution_um(0.25) / abbe_resolution_um(1.00), 4.0, rel_tol=1e-12)
    assert math.isclose(rayleigh_resolution_um(0.50) / rayleigh_resolution_um(1.00), 2.0, rel_tol=1e-12)
    assert math.isclose(depth_of_field_um(0.25) / depth_of_field_um(0.50), 4.0, rel_tol=1e-12)
    assert math.isclose(depth_of_field_um(0.25) / depth_of_field_um(1.00), 16.0, rel_tol=1e-12)


def test_na_1_00_water_immersion_half_angle_is_physical() -> None:
    angle = collection_half_angle_deg(1.00, n_medium=WATER_REFRACTIVE_INDEX)
    expected = math.degrees(math.asin(1.00 / 1.33))
    assert math.isclose(angle, expected, rel_tol=1e-9)
    assert 48.0 < angle < 49.5


def test_circle_of_confusion_zero_at_focus_and_linear_with_defocus() -> None:
    assert circle_of_confusion_radius_um(0.0, 0.50) == 0.0
    r1 = circle_of_confusion_radius_um(10.0, 0.50)
    r2 = circle_of_confusion_radius_um(-20.0, 0.50)
    assert math.isclose(r2 / r1, 2.0, rel_tol=1e-12)


# ---------------------------------------------------------------------------
# 4. Full polychromatic microscope simulation tests
# ---------------------------------------------------------------------------

def test_index_matched_particle_is_completely_invisible() -> None:
    """At n_p = 1.33 (water), the dielectric particle must produce zero contrast."""
    res = simulate_microscope(
        MicroscopeInputs(magnification=40, na=1.00, distance_cm=0.50, refractive_index=1.33)
    )
    assert res.michelson_contrast < 1e-10
    assert res.weber_dark_contrast < 1e-10
    assert res.max_phase_rad_550nm == 0.0
    assert np.allclose(res.luminance, 1.0, rtol=0.0, atol=1e-12)


def test_contrast_and_extinction_increase_with_refractive_index() -> None:
    """Contrast ramps sharply in the weak-phase regime; extinction grows monotonically to n=2.0."""
    weak_contrasts = [
        simulate_microscope(
            MicroscopeInputs(magnification=40, na=0.50, distance_cm=0.50, refractive_index=n_p)
        ).michelson_contrast
        for n_p in (1.33, 1.35, 1.38, 1.46)
    ]
    assert weak_contrasts[0] < 1e-10
    assert weak_contrasts[0] < weak_contrasts[1] < weak_contrasts[2] < weak_contrasts[3]

    extinctions = [
        simulate_microscope(
            MicroscopeInputs(magnification=40, na=0.50, distance_cm=0.50, refractive_index=n_p)
        ).extinction_cross_section_um2
        for n_p in (1.33, 1.46, 1.59, 2.00)
    ]
    assert extinctions[0] < 1e-10
    assert extinctions[0] < extinctions[1] < extinctions[2] < extinctions[3]


def test_focus_sharpness_peaks_near_working_distance_and_decays_far_from_focus() -> None:
    """In-focus image at z = z_0 is sharp; macroscopic defocus at 0 cm or 5 cm blurs away."""
    z0 = WORKING_DISTANCE_CM[40]
    res_focus = simulate_microscope(
        MicroscopeInputs(magnification=40, na=0.50, distance_cm=z0, refractive_index=1.59)
    )
    res_mid = simulate_microscope(
        MicroscopeInputs(magnification=40, na=0.50, distance_cm=z0 + 0.005, refractive_index=1.59)
    )
    res_far = simulate_microscope(
        MicroscopeInputs(magnification=40, na=0.50, distance_cm=5.00, refractive_index=1.59)
    )
    assert res_focus.focus_sharpness > res_mid.focus_sharpness > res_far.focus_sharpness
    # At 5 cm (4.5 cm defocus!), the particle is completely blurred into uniform background
    assert res_far.michelson_contrast < 1e-3
    assert np.allclose(res_far.luminance, 1.0, atol=5e-3)


def test_becke_defocus_asymmetry_for_phase_sphere() -> None:
    """Because a dielectric sphere is a phase object, +dz and -dz produce distinct profiles."""
    z0 = WORKING_DISTANCE_CM[40]
    res_plus = simulate_microscope(
        MicroscopeInputs(magnification=40, na=0.50, distance_cm=z0 + 0.0003, refractive_index=1.59)
    )
    res_minus = simulate_microscope(
        MicroscopeInputs(magnification=40, na=0.50, distance_cm=z0 - 0.0003, refractive_index=1.59)
    )
    # Center intensities should differ between +3 um and -3 um defocus (ball-lens phase effect)
    c_idx = CAMERA_PIXELS // 2
    assert abs(res_plus.luminance[c_idx, c_idx] - res_minus.luminance[c_idx, c_idx]) > 0.05


def test_all_whiteboard_mag_na_combinations_run_cleanly() -> None:
    for mag in SUPPORTED_MAGNIFICATIONS:
        for na in SUPPORTED_NAS:
            res = simulate_microscope(
                MicroscopeInputs(
                    magnification=mag,
                    na=na,
                    distance_cm=WORKING_DISTANCE_CM[mag],
                    refractive_index=1.59,
                )
            )
            assert res.rgb_image.shape == (CAMERA_PIXELS, CAMERA_PIXELS, 3)
            assert np.all(np.isfinite(res.rgb_image))
            assert np.all((res.rgb_image >= 0.0) & (res.rgb_image <= 1.0))
            assert res.michelson_contrast > 0.05


def test_radial_symmetry_of_centered_sphere_image() -> None:
    res = simulate_microscope(
        MicroscopeInputs(magnification=40, na=1.00, distance_cm=0.50, refractive_index=1.59)
    )
    # Symmetrically illuminated sphere must be symmetric under 90-degree rotations (strict rtol=0)
    assert np.allclose(res.luminance, np.rot90(res.luminance), rtol=0.0, atol=1e-12)
    assert np.allclose(res.luminance, np.fliplr(res.luminance), rtol=0.0, atol=1e-12)


def test_shot_noise_toggle_adds_reproducible_variance() -> None:
    clean = simulate_microscope(
        MicroscopeInputs(magnification=40, na=0.50, distance_cm=0.50, refractive_index=1.59, add_shot_noise=False)
    )
    noisy1 = simulate_microscope(
        MicroscopeInputs(magnification=40, na=0.50, distance_cm=0.50, refractive_index=1.59, add_shot_noise=True, seed=7)
    )
    noisy2 = simulate_microscope(
        MicroscopeInputs(magnification=40, na=0.50, distance_cm=0.50, refractive_index=1.59, add_shot_noise=True, seed=7)
    )
    assert np.allclose(noisy1.luminance, noisy2.luminance, rtol=0.0, atol=1e-12)
    assert np.std(noisy1.luminance[:20, :20]) > np.std(clean.luminance[:20, :20])


# ---------------------------------------------------------------------------
# 5. Input validation & CLI tests
# ---------------------------------------------------------------------------

def test_invalid_inputs_raise_value_error() -> None:
    with pytest.raises(ValueError):
        MicroscopeInputs(magnification=10)
    with pytest.raises(ValueError):
        MicroscopeInputs(na=0.75)
    with pytest.raises(ValueError):
        MicroscopeInputs(distance_cm=5.5)
    with pytest.raises(ValueError):
        MicroscopeInputs(distance_cm=-0.1)
    with pytest.raises(ValueError):
        MicroscopeInputs(refractive_index=1.20)
    with pytest.raises(ValueError):
        MicroscopeInputs(refractive_index=2.10)


def test_cli_runs_and_saves_outputs(tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    img_out = tmp_path / "cam.png"
    csv_out = tmp_path / "profile.csv"
    rc = cli_main(
        [
            "--mag", "20",
            "--na", "0.50",
            "--distance-cm", "1.00",
            "--refractive-index", "1.59",
            "--save-image", str(img_out),
            "--save-csv", str(csv_out),
        ]
    )
    assert rc == 0
    out = capsys.readouterr().out
    assert "Basic Optical Microscope Simulator" in out
    assert "Abbe limit" in out
    assert img_out.exists() and img_out.stat().st_size > 10_000
    assert csv_out.exists() and csv_out.stat().st_size > 1_000


# ---------------------------------------------------------------------------
# 6. Numerical convergence, condenser quadrature, & focus-physics tests
# ---------------------------------------------------------------------------

def test_simulation_grid_satisfies_nyquist_criterion_for_all_mag_na() -> None:
    """Every (mag, NA) combination must satisfy dx_sim <= lambda_min / (4 * NA)."""
    for mag in SUPPORTED_MAGNIFICATIONS:
        for na in SUPPORTED_NAS:
            res = simulate_microscope(
                MicroscopeInputs(
                    magnification=mag,
                    na=na,
                    distance_cm=WORKING_DISTANCE_CM[mag],
                    refractive_index=1.59,
                )
            )
            dx_nyquist = (MIN_WAVELENGTH_NM * 1e-3) / (4.0 * na)
            assert res.sim_grid_dx_um <= dx_nyquist + 1e-12


def test_grid_refinement_convergence_under_2_percent() -> None:
    """Refining the oversampled simulation grid by 2x must change metrics by < 2%."""
    for mag, na in ((40, 0.50), (20, 1.00), (5, 0.50)):
        inp = MicroscopeInputs(
            magnification=mag,
            na=na,
            distance_cm=WORKING_DISTANCE_CM[mag],
            refractive_index=1.59,
        )
        r1 = simulate_microscope(inp, refine_factor=1)
        r2 = simulate_microscope(inp, refine_factor=2)
        assert r2.oversample_k == 2 * r1.oversample_k
        assert abs(r2.michelson_contrast - r1.michelson_contrast) / r2.michelson_contrast < 0.02
        assert abs(r2.extinction_cross_section_um2 - r1.extinction_cross_section_um2) / r2.extinction_cross_section_um2 < 0.02
        assert abs(r2.focus_sharpness - r1.focus_sharpness) / r2.focus_sharpness < 0.02


def test_condenser_disk_density_symmetry_and_convergence_under_2_percent() -> None:
    """Condenser disk has >= 37 points, C_4v orbit acceleration is exact, and 37 vs 69 pts < 2%."""
    pts_37 = kohler_disk_offsets(0.50, r2_max=DEFAULT_CONDENSER_R2_MAX)
    pts_69 = kohler_disk_offsets(0.50, r2_max=20)
    assert len(pts_37) >= 37
    assert len(pts_69) > len(pts_37)

    # Verify C_4v symmetry orbit shortcut matches brute-force 37-point sum to < 1e-12 (strict rtol=0)
    dx = 0.15
    coords = (np.arange(128) - 63.5) * dx
    X, Y = np.meshgrid(coords, coords)
    obj_t = dielectric_sphere_transmission(X, Y, 550.0, 1.59)
    i_sym, _, _ = image_monochromatic_field(obj_t, dx, 550.0, 0.50, 2.0, symmetric_object=True)
    i_full, _, _ = image_monochromatic_field(obj_t, dx, 550.0, 0.50, 2.0, symmetric_object=False)
    max_abs_diff = float(np.max(np.abs(i_sym - i_full)))
    assert max_abs_diff < 1e-12
    assert np.allclose(i_sym, i_full, rtol=0.0, atol=1e-12)

    # Verify 37-point vs 69-point disk convergence (< 2% across metrics)
    inp = MicroscopeInputs(magnification=40, na=0.50, distance_cm=0.50, refractive_index=1.59)
    r37 = simulate_microscope(inp, condenser_r2_max=12)
    r69 = simulate_microscope(inp, condenser_r2_max=20)
    assert r37.condenser_points == 37 and r69.condenser_points == 69
    assert abs(r69.michelson_contrast - r37.michelson_contrast) / r69.michelson_contrast < 0.02
    assert abs(r69.extinction_cross_section_um2 - r37.extinction_cross_section_um2) / r69.extinction_cross_section_um2 < 0.02
    assert abs(r69.focus_sharpness - r37.focus_sharpness) / r69.focus_sharpness < 0.02


def test_opaque_disk_peaks_at_dz_zero_while_phase_sphere_peaks_at_ball_focus() -> None:
    """Confirms sharpness peak at +dz for the sphere is ball-lens physics, not a propagator bug."""
    dx = object_pixel_size_um(40, 256)
    coords = (np.arange(256) - 127.5) * dx
    X, Y = np.meshgrid(coords, coords)
    R = np.hypot(X, Y)
    t_disk = np.where(R <= 2.5, 0.2, 1.0).astype(np.complex128)
    t_sphere = dielectric_sphere_transmission(X, Y, 550.0, 1.59)

    dzs = np.linspace(-10.0, 10.0, 21)
    s_disk, s_sphere = [], []
    for dz in dzs:
        i_d, _, _ = image_monochromatic_field(t_disk, dx, 550.0, 0.50, float(dz), symmetric_object=True)
        i_s, _, _ = image_monochromatic_field(t_sphere, dx, 550.0, 0.50, float(dz), symmetric_object=True)
        gy, gx = np.gradient(i_d, dx)
        s_disk.append(float(np.sqrt(np.mean(gx * gx + gy * gy))))
        gy, gx = np.gradient(i_s, dx)
        s_sphere.append(float(np.sqrt(np.mean(gx * gx + gy * gy))))

    assert dzs[int(np.argmax(s_disk))] == 0.0
    peak_sphere_dz = dzs[int(np.argmax(s_sphere))]
    f_ball = thin_lens_ball_focus_um(1.59)
    assert 0.0 < peak_sphere_dz <= f_ball + 2.0


def test_flux_balanced_extinction_conserved_near_focus() -> None:
    """Flux-balanced extinction sigma_ext = sum((I_bg - I)/I_bg)*dA is invariant under small defocus."""
    z0 = WORKING_DISTANCE_CM[40]
    r0 = simulate_microscope(MicroscopeInputs(magnification=40, na=0.50, distance_cm=z0, refractive_index=1.59))
    r_def = simulate_microscope(MicroscopeInputs(magnification=40, na=0.50, distance_cm=z0 + 0.0003, refractive_index=1.59))
    assert r0.extinction_cross_section_um2 > 1.0
    assert abs(r_def.extinction_cross_section_um2 - r0.extinction_cross_section_um2) / r0.extinction_cross_section_um2 < 0.05


# ---------------------------------------------------------------------------
# 7. Independent validation tests (T1, T3, T4, T7, T10)
# ---------------------------------------------------------------------------

def test_effective_abbe_resolution_and_camera_regime() -> None:
    """Check d_eff = lambda / (NA_o + NA_c) and camera-vs-optics resolution classification."""
    assert math.isclose(effective_abbe_resolution_um(0.25, 0.45, 550.0), 0.55 / (1.45 * 0.25), rel_tol=1e-12)
    assert math.isclose(effective_abbe_resolution_um(0.50, 0.45, 550.0), 0.55 / (1.45 * 0.50), rel_tol=1e-12)
    assert math.isclose(effective_abbe_resolution_um(1.00, 0.45, 550.0), 0.55 / (1.45 * 1.00), rel_tol=1e-12)
    # 5x has camera Nyquist = 2 * 0.690 = 1.38 um -> camera-limited at NA 0.50 and 1.00
    assert resolution_regime(5, 0.25) == "Optics-limited"
    assert resolution_regime(5, 0.50) == "Camera-limited"
    assert resolution_regime(5, 1.00) == "Camera-limited"
    # 40x has camera Nyquist = 0.1725 um -> optics-limited for all whiteboard NAs
    for na in SUPPORTED_NAS:
        assert resolution_regime(40, na) == "Optics-limited"


def test_ball_lens_efl_bfl_and_nonparaxial_dof_formulas() -> None:
    """Verify exact thick-sphere paraxial EFL, BFL, thin-screen focus, and non-paraxial DOF."""
    efl = paraxial_ball_lens_efl_um(1.59, 5.0, 1.33)
    bfl = paraxial_ball_lens_bfl_um(1.59, 5.0, 1.33)
    f_thin = thin_lens_ball_focus_um(1.59, 5.0, 1.33)
    assert math.isclose(efl, 1.59 * 2.5 / (2.0 * 0.26), rel_tol=1e-12)
    assert math.isclose(bfl, efl - 2.5, rel_tol=1e-12)
    assert math.isclose(f_thin, 1.33 * 2.5 / (2.0 * 0.26), rel_tol=1e-12)
    # Non-paraxial DOF approaches paraxial DOF at low NA and diverges downward at high NA = 1.00
    assert abs(nonparaxial_depth_of_field_um(0.25) - depth_of_field_um(0.25)) / depth_of_field_um(0.25) < 0.02
    assert nonparaxial_depth_of_field_um(1.00) < depth_of_field_um(1.00)


def test_photopic_luminance_weights_and_extinction_efficiency() -> None:
    w = photopic_luminance_weights()
    assert math.isclose(float(np.sum(w)), 1.0, rel_tol=1e-12)
    assert np.all(w >= 0.0)
    res = simulate_microscope(MicroscopeInputs(40, 0.50, 0.50, 1.59))
    geom_area = math.pi * (0.5 * PARTICLE_DIAMETER_UM) ** 2
    assert math.isclose(res.extinction_efficiency_q, res.extinction_cross_section_um2 / geom_area, rel_tol=1e-12)


def test_condenser_coherence_ratio_study() -> None:
    """Opening the condenser from sigma = 0.25 to 1.00 reduces phase-object dark-rim contrast."""
    contrasts = [
        simulate_microscope(
            MicroscopeInputs(40, 0.50, 0.50, 1.59, coherence_ratio=sig)
        ).michelson_contrast
        for sig in (0.25, 0.45, 0.70, 1.00)
    ]
    assert contrasts[0] > contrasts[2] > contrasts[3]


def test_bohren_huffman_mie_scattering_and_anomalous_diffraction() -> None:
    """Validate Bohren-Huffman BHMIE against energy conservation, index matching, and ADA."""
    m0 = bhmie_sphere(5.0, 550.0, 1.33, 1.33)
    assert m0.q_ext == 0.0 and m0.q_sca == 0.0 and m0.q_ext_ada == 0.0

    m_ps = bhmie_sphere(5.0, 550.0, 1.59, 1.33)
    # Non-absorbing dielectric sphere: Q_abs == 0 (Q_ext == Q_sca)
    assert m_ps.q_abs < 1e-10
    assert math.isclose(m_ps.q_ext, m_ps.q_sca, rel_tol=1e-10)
    # Size parameter x = 2*pi*2.5*1.33/0.55 ~= 37.98 -> extinction paradox Q_ext ~ 2
    assert 37.5 < m_ps.size_parameter_x < 38.5
    assert 1.4 < m_ps.q_ext < 2.8
    assert 1.5 < m_ps.q_ext_ada < 2.5

    q_mie_poly, q_ada_poly = polychromatic_mie_q_ext(1.59)
    assert 1.5 < q_mie_poly < 2.6
    assert 1.5 < q_ada_poly < 2.5


def test_edge_spread_resolution_scales_inversely_with_na() -> None:
    """10%-90% edge-spread width of a step edge scales inversely with NA (proportional to d_eff)."""
    dx = 0.025  # fine 25 nm grid for accurate edge width measurement
    n = 512
    x = (np.arange(n) - 0.5 * (n - 1)) * dx
    X, _ = np.meshgrid(x, x)
    # Periodic-safe wide opaque bar (width 6 um) so the edge at x = -3 um is isolated
    obj_bar = np.where(np.abs(X) <= 3.0, 0.0, 1.0).astype(np.complex128)

    widths: list[float] = []
    for na in SUPPORTED_NAS:
        img, _, _ = image_monochromatic_field(
            obj_bar,
            dx_um=dx,
            wavelength_nm=550.0,
            na=na,
            defocus_um=0.0,
            coherence_ratio=DEFAULT_COHERENCE_RATIO,
            symmetric_object=False,
        )
        prof = img[n // 2, :]
        # Inspect right edge rising from 0 -> 1 around x = +3.0 um
        mask = (x >= 1.0) & (x <= 5.0)
        xs, ps = x[mask], prof[mask]
        x10 = float(np.interp(0.10, ps, xs))
        x90 = float(np.interp(0.90, ps, xs))
        widths.append(x90 - x10)

    # Doubling NA halves the 10%-90% edge-spread width
    assert 1.80 < (widths[0] / widths[1]) < 2.20
    assert 1.80 < (widths[1] / widths[2]) < 2.20


def test_airy_disk_first_zero_in_coherent_limit() -> None:
    """A sub-resolution pinhole reproduces the Airy first zero at r_1 = 0.61 * lambda / NA."""
    dx = 0.03
    n = 512
    coords = (np.arange(n) - 0.5 * (n - 1)) * dx
    X, Y = np.meshgrid(coords, coords)
    R = np.hypot(X, Y)
    pinhole = np.where(R <= 0.04, 1.0, 0.0).astype(np.complex128)

    na = 0.50
    lam_nm = 550.0
    # r2_max = 0 -> single on-axis coherent plane wave (exact coherent PSF = Airy pattern)
    img, _, _ = image_monochromatic_field(
        pinhole,
        dx_um=dx,
        wavelength_nm=lam_nm,
        na=na,
        defocus_um=0.0,
        condenser_r2_max=0,
        symmetric_object=True,
    )
    prof = img[n // 2, n // 2 :]
    r_axis = coords[n // 2 :]
    # Locate first local minimum after central Airy peak
    first_min_idx = int(np.argmin(prof[: int(1.2 / dx)]))
    r_first_zero = float(r_axis[first_min_idx])
    expected_r1 = rayleigh_resolution_um(na, lam_nm)  # 0.61 * 0.55 / 0.50 = 0.671 um
    assert abs(r_first_zero - expected_r1) <= 1.5 * dx


def test_snell_vs_phase_gradient_cutoff_comparison() -> None:
    pg_match, sn_match = cutoff_radius_comparison(0.50, 1.33)
    assert pg_match == 1.0 and sn_match == 1.0
    pg_low, sn_low = cutoff_radius_comparison(0.25, 1.59)
    pg_hi, sn_hi = cutoff_radius_comparison(1.00, 1.59)
    assert 0.0 < pg_low < pg_hi < 1.0
    assert 0.0 < sn_low < sn_hi < 1.0
