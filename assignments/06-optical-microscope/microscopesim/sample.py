"""Dielectric microparticle sample model in water.

Models a spherical dielectric particle of diameter d = 5.0 um suspended in
water (n_water = 1.33, wavelength dispersion neglected) with selectable
refractive index n_p in [1.33, 2.00] (also dispersion-free). Computes:
- Geometric chord thickness h(r) = 2 * sqrt(a^2 - r^2)
- Unpolarized two-interface Fresnel transmittance T_F(r)
- Complex thin-phase-screen transmission t(x, y; lambda) with sub-pixel
  anti-aliasing restricted to the exact particle bounding box
- Geometric Snell ray deflection delta(r) and comparison against the
  thin-phase-screen phase-gradient cutoff radius.
"""

from __future__ import annotations

import math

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

    At index matching (n_particle == n_medium), R == 0 and T_F == 1 everywhere.
    """
    t_f = np.ones_like(r_um, dtype=float)
    if abs(n_particle - n_medium) < 1e-12:
        return t_f

    inside = r_um < radius_um
    if not np.any(inside):
        return t_f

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

    Uses ``supersample x supersample`` sub-pixel averaging restricted to the
    exact bounding box covering the sphere (outside |x|, |y| > a + dx, the
    transmission is identically 1 + 0j).
    """
    radius_um = 0.5 * diameter_um
    lam_um = wavelength_nm * 1e-3
    delta_n = n_particle - n_medium

    if abs(delta_n) < 1e-12:
        return np.ones(x_um.shape, dtype=np.complex128)

    dx = float(abs(x_um[0, 1] - x_um[0, 0]))
    dy = float(abs(y_um[1, 0] - y_um[0, 0]))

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
    """Geometric Snell ray deflection angle delta(r) through a dielectric sphere."""
    delta = np.zeros_like(r_um, dtype=float)
    inside = r_um < radius_um
    if not np.any(inside) or abs(n_particle - n_medium) < 1e-12:
        return delta
    sin_t1 = np.clip(r_um[inside] / radius_um, 0.0, 0.9995)
    sin_t2 = np.clip((n_medium / n_particle) * sin_t1, 0.0, 0.999999)
    delta[inside] = 2.0 * (np.arcsin(sin_t1) - np.arcsin(sin_t2))
    return delta


def cutoff_radius_comparison(
    na: float,
    n_particle: float,
    diameter_um: float = PARTICLE_DIAMETER_UM,
    n_medium: float = WATER_REFRACTIVE_INDEX,
) -> tuple[float, float]:
    """Compare fractional sphere radius (r/a) where rays exit the objective NA cone.

    Returns ``(r_over_a_phase_grad, r_over_a_snell)``:
    - ``r_over_a_phase_grad``: thin-phase-screen local spatial-frequency cutoff
      where |d(phi)/dr| / (2*pi) = NA / lambda, i.e., 2*Delta_n*(r/a)/sqrt(1-(r/a)^2) = NA.
    - ``r_over_a_snell``: exact geometric Snell deflection cutoff where
      delta(r) = theta_max = arcsin(NA / n_medium).
    """
    dn = n_particle - n_medium
    if dn <= 1e-12:
        return 1.0, 1.0
    ratio_pg = na / math.sqrt(na * na + 4.0 * dn * dn)

    theta_max = math.asin(min(na / n_medium, 1.0))
    r_grid = np.linspace(0.0, 0.9994, 4000) * (0.5 * diameter_um)
    deltas = snell_deflection_angle_rad(r_grid, 0.5 * diameter_um, n_particle, n_medium)
    exceeds = np.where(deltas >= theta_max)[0]
    ratio_snell = float(r_grid[exceeds[0]] / (0.5 * diameter_um)) if len(exceeds) > 0 else 1.0
    return ratio_pg, ratio_snell
