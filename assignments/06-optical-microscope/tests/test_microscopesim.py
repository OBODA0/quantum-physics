"""Unit and physics verification tests for the Basic Optical Microscope Simulator."""

from __future__ import annotations

import math
import pathlib

import numpy as np
import pytest

from microscopesim import (
    CAMERA_PIXELS,
    CAMERA_SENSOR_WIDTH_UM,
    HALOGEN_TEMP_K,
    PARTICLE_DIAMETER_UM,
    SUPPORTED_MAGNIFICATIONS,
    SUPPORTED_NAS,
    WATER_REFRACTIVE_INDEX,
    WORKING_DISTANCE_CM,
    MicroscopeInputs,
    abbe_resolution_um,
    cie1931_cmf,
    circle_of_confusion_radius_um,
    collection_half_angle_deg,
    depth_of_field_um,
    dielectric_sphere_transmission,
    field_of_view_um,
    fresnel_two_surface_transmittance,
    halogen_rgb_weights,
    linear_to_srgb,
    object_pixel_size_um,
    planck_spectral_radiance,
    rayleigh_resolution_um,
    simulate_microscope,
    snell_deflection_angle_rad,
    sphere_chord_thickness_um,
)
from microscopesim.cli import main as cli_main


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
    assert np.allclose(t_f, 1.0)
    assert np.allclose(delta, 0.0)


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
    assert np.allclose(res.luminance, 1.0, atol=1e-10)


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
    # Symmetrically illuminated sphere must be symmetric under 90-degree rotations
    assert np.allclose(res.luminance, np.rot90(res.luminance), atol=1e-10)
    assert np.allclose(res.luminance, np.fliplr(res.luminance), atol=1e-10)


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
    assert np.allclose(noisy1.luminance, noisy2.luminance)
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
