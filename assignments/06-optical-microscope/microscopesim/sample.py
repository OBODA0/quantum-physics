"""Dielectric microparticle sample model in water.

Models a spherical dielectric particle of diameter d = 5.0 um suspended in
water (n_water = 1.33) with selectable refractive index n_p in [1.33, 2.00].
Computes the spatially varying chord thickness, unpolarized two-interface
Fresnel transmittance, optical path difference phase shift, and complex
transmission function t(x, y; lambda) using 2x2 sub-pixel anti-aliasing.
"""

from __future__ import annotations

import numpy as np

WATER_REFRACTIVE_INDEX = 1.33
PARTICLE_DIAMETER_UM = 5.0
REFRACTIVE_INDEX_MIN = 1.33
REFRACTIVE_INDEX_MAX = 2.00

MATERIAL_PRESETS: dict[str, float] = {
    "Water (Index-Matched)": 1.33,
    "Silica (SiO2)": 1.46,
    "Polystyrene (PS)": 1.59,
    "Sapphire (Al2O3)": 1.77,
    "High-Index Glass": 2.00,
}


def sphere_chord_thickness_um(r_um: np.ndarray, radius_um: float) -> np.ndarray:
    """Geometric chord thickness h(r) = 2 * sqrt(a^2 - r^2) for a sphere."""
    inside = r_um < radius_um
    h = np.zeros_like(r_um, dtype=float)
    h[inside] = 2.0 * np.sqrt(np.maximum(0.0, radius_um**2 - r_um[inside] ** 2))
    return h


def fresnel_two_surface_transmittance(
    r_um: np.ndarray,
    radius_um: float,
    n_particle: float,
    n_medium: float = WATER_REFRACTIVE_INDEX,
) -> np.ndarray:
    """Unpolarized Fresnel transmittance T_F(r) across entry and exit interfaces.

    For a ray parallel to the optical axis hitting a sphere of radius a at radial
    distance r < a, the incidence angle is theta_1 = arcsin(r / a). Because
    n_particle >= n_medium >= 1.33, Snell's law gives sin(theta_2) =
    (n_medium / n_particle) * sin(theta_1), with no total internal reflection.
    By symmetry, the exit interface has the same Fresnel reflectance R, so the
    two-surface transmittance is (1 - R)^2.

    At index matching (n_particle == n_medium), R == 0 and T_F == 1 everywhere.
    """
    t_f = np.ones_like(r_um, dtype=float)
    if abs(n_particle - n_medium) < 1e-12:
        return t_f

    inside = r_um < radius_um
    if not np.any(inside):
        return t_f

    # Cap sin(theta_1) at 0.9995 to avoid singular grazing-incidence division
    sin_t1 = np.clip(r_um[inside] / radius_um, 0.0, 0.9995)
    cos_t1 = np.sqrt(1.0 - sin_t1**2)

    sin_t2 = np.clip((n_medium / n_particle) * sin_t1, 0.0, 0.999999)
    cos_t2 = np.sqrt(1.0 - sin_t2**2)

    rs_num = n_medium * cos_t1 - n_particle * cos_t2
    rs_den = n_medium * cos_t1 + n_particle * cos_t2
    r_s = (rs_num / rs_den) ** 2

    rp_num = n_medium * cos_t2 - n_particle * cos_t1
    rp_den = n_medium * cos_t2 + n_particle * cos_t1
    r_p = (rp_num / rp_den) ** 2

    r_avg = 0.5 * (r_s + r_p)
    t_f[inside] = (1.0 - r_avg) ** 2
    return t_f


def dielectric_sphere_transmission(
    x_um: np.ndarray,
    y_um: np.ndarray,
    wavelength_nm: float,
    n_particle: float,
    diameter_um: float = PARTICLE_DIAMETER_UM,
    n_medium: float = WATER_REFRACTIVE_INDEX,
    supersample: int = 2,
) -> np.ndarray:
    """Complex optical transmission t(x, y; lambda) of a dielectric sphere in water.

    Uses ``supersample x supersample`` sub-pixel averaging so the 5 um sphere
    remains accurately anti-aliased even at low (5x) magnification.
    """
    radius_um = 0.5 * diameter_um
    lam_um = wavelength_nm * 1e-3
    delta_n = n_particle - n_medium

    if abs(delta_n) < 1e-12:
        return np.ones(x_um.shape, dtype=np.complex128)

    dx = float(abs(x_um[0, 1] - x_um[0, 0]))
    dy = float(abs(y_um[1, 0] - y_um[0, 0]))

    # Restrict sub-pixel quadrature to the exact bounding box covering the sphere
    # (outside |x|, |y| > radius_um + dx, transmission is identically 1 + 0j).
    out = np.ones(x_um.shape, dtype=np.complex128)
    lim_x = radius_um + dx
    lim_y = radius_um + dy
    col_mask = np.abs(x_um[0, :]) <= lim_x
    row_mask = np.abs(y_um[:, 0]) <= lim_y
    if not (np.any(col_mask) and np.any(row_mask)):
        return out

    x_sub = x_um[np.ix_(row_mask, col_mask)]
    y_sub = y_um[np.ix_(row_mask, col_mask)]

    offsets = (np.arange(supersample) + 0.5) / supersample - 0.5
    accum = np.zeros(x_sub.shape, dtype=np.complex128)

    for ox in offsets:
        for oy in offsets:
            r_sub = np.hypot(x_sub + ox * dx, y_sub + oy * dy)
            h_sub = sphere_chord_thickness_um(r_sub, radius_um)
            t_f = fresnel_two_surface_transmittance(r_sub, radius_um, n_particle, n_medium)
            phase = (2.0 * np.pi / lam_um) * delta_n * h_sub
            accum += np.sqrt(t_f) * np.exp(1j * phase)

    out[np.ix_(row_mask, col_mask)] = accum / (supersample * supersample)
    return out


def snell_deflection_angle_rad(
    r_um: np.ndarray,
    radius_um: float,
    n_particle: float,
    n_medium: float = WATER_REFRACTIVE_INDEX,
) -> np.ndarray:
    """Geometric ray deflection angle delta(r) through a dielectric sphere."""
    delta = np.zeros_like(r_um, dtype=float)
    inside = r_um < radius_um
    if not np.any(inside) or abs(n_particle - n_medium) < 1e-12:
        return delta
    sin_t1 = np.clip(r_um[inside] / radius_um, 0.0, 0.9995)
    sin_t2 = np.clip((n_medium / n_particle) * sin_t1, 0.0, 0.999999)
    delta[inside] = 2.0 * (np.arcsin(sin_t1) - np.arcsin(sin_t2))
    return delta
