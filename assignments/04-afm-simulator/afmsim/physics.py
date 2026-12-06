"""Contact-mode and non-contact-mode AFM tip-sample physics models.

- Contact mode: Hertzian spherical elastic indentation for F <= F_t, with a
  value-continuous piecewise approximation to Sneddon's conical asymptote for
  F > F_t, heuristic local-curvature coupling 1/R_eff = 1/R_tip + kappa, peak
  contact pressure yield check p0 vs sigma_y, and Villarrubia tip dilation.
- Non-contact mode: Zero-indentation attractive van der Waals imaging under
  constant force-gradient feedback. The equilibrium separation scales with the
  combined Hamaker constant as d_eq = d * (A_12 / A_12,ref)^(1/3), coupled into
  a phenomenological lateral footprint model d_eff = sqrt(d_eq^2 + c*R*d_eq).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import convolve, gaussian_filter

from .materials import (
    REFERENCE_HAMAKER_J,
    SILICON_TIP,
    SurfaceMaterial,
    TipMaterial,
    effective_hamaker_j,
    reduced_modulus_pa,
)
from .tip import dilate_surface_with_tip


@dataclass(frozen=True)
class ContactDiagnostics:
    """Analytical and spatial diagnostics for contact-mode AFM."""

    reduced_modulus_gpa: float
    normal_force_nn: float
    transition_force_nn: float
    flat_indentation_nm: float
    mean_indentation_nm: float
    max_indentation_nm: float
    contact_radius_nm: float
    a_over_r_ratio: float
    peak_pressure_mpa: float
    yield_strength_mpa: float
    exceeds_yield: bool
    regime_label: str
    indentation_map_nm: np.ndarray


@dataclass(frozen=True)
class NonContactDiagnostics:
    """Analytical and spatial diagnostics for non-contact-mode AFM."""

    reduced_modulus_gpa: float
    effective_hamaker_j: float
    nominal_distance_nm: float
    equilibrium_distance_nm: float
    vdw_force_nn: float
    vdw_gradient_n_m: float
    lateral_scale_nm: float
    nc_coupling_c: float


def hertz_transition_force_nn(
    tip_radius_nm: float,
    e_star_pa: float,
    cone_half_angle_deg: float = 18.0,
) -> float:
    """Load F_t (nN) where spherical contact reaches the cone tangency r_t.

    At a = r_t = R * cos(theta_c), F_t = (4/3) * E* * R^2 * cos^3(theta_c).
    """
    r_m = float(tip_radius_nm) * 1.0e-9
    cos_t = math.cos(math.radians(float(cone_half_angle_deg)))
    f_n = (4.0 / 3.0) * float(e_star_pa) * (r_m ** 2) * (cos_t ** 3)
    return float(f_n * 1.0e9)


def hertz_sneddon_indentation_nm(
    force_nn: float,
    tip_radius_nm: float,
    e_star_pa: float,
    cone_half_angle_deg: float = 18.0,
) -> tuple[float, float, str]:
    """Compute indentation delta (nm), contact radius a (nm), and regime.

    Uses Hertz (1882) / Johnson (1985) spherical contact for F <= F_t, and a
    value-continuous piecewise approximation to Sneddon (1965) conical
    indentation for deep loads F > F_t (note: slope is discontinuous at F_t).
    """
    if force_nn <= 0.0:
        return 0.0, 0.0, "Zero load"

    f_n = float(force_nn) * 1.0e-9
    r_m = float(tip_radius_nm) * 1.0e-9
    theta = math.radians(float(cone_half_angle_deg))
    cos_t = math.cos(theta)
    tan_t = math.tan(theta)

    f_t_n = (4.0 / 3.0) * float(e_star_pa) * (r_m ** 2) * (cos_t ** 3)
    if f_n <= f_t_n:
        a_m = ((3.0 * f_n * r_m) / (4.0 * e_star_pa)) ** (1.0 / 3.0)
        delta_m = (a_m * a_m) / r_m
        ratio = a_m / r_m
        if ratio < 0.40:
            regime = "Hertz small-strain (a0/R < 0.4)"
        else:
            regime = "Hertz moderate-strain (a0/R >= 0.4)"
        return float(delta_m * 1.0e9), float(a_m * 1.0e9), regime

    delta_t_m = r_m * (cos_t ** 2)
    extra_delta_m = math.sqrt((math.pi * (f_n - f_t_n)) / (2.0 * e_star_pa * tan_t))
    delta_m = delta_t_m + extra_delta_m
    a_m = r_m * cos_t + (2.0 / math.pi) * extra_delta_m * tan_t
    return (
        float(delta_m * 1.0e9),
        float(a_m * 1.0e9),
        "Approx. Sneddon conical (F > F_t)",
    )


def hertz_indentation_nm(
    force_nn: float,
    tip_radius_nm: float,
    e_star_pa: float,
) -> float:
    """Pure analytical Hertz elastic indentation depth delta in nm."""
    if force_nn <= 0.0:
        return 0.0
    f_n = float(force_nn) * 1.0e-9
    r_m = float(tip_radius_nm) * 1.0e-9
    delta_m = ((9.0 * f_n * f_n) / (16.0 * r_m * e_star_pa * e_star_pa)) ** (1.0 / 3.0)
    return float(delta_m * 1.0e9)


def hertz_contact_radius_nm(
    force_nn: float,
    tip_radius_nm: float,
    e_star_pa: float,
) -> float:
    """Pure analytical Hertz contact circle radius a in nm."""
    if force_nn <= 0.0:
        return 0.0
    f_n = float(force_nn) * 1.0e-9
    r_m = float(tip_radius_nm) * 1.0e-9
    a_m = ((3.0 * f_n * r_m) / (4.0 * e_star_pa)) ** (1.0 / 3.0)
    return float(a_m * 1.0e9)


def hertz_peak_pressure_mpa(force_nn: float, contact_radius_nm: float) -> float:
    """Peak Hertzian contact pressure p0 = 3 F / (2 pi a^2) in MPa.

    Valid only in the spherical Hertz regime (F <= F_t).
    """
    if force_nn <= 0.0 or contact_radius_nm <= 0.0:
        return 0.0
    f_n = float(force_nn) * 1.0e-9
    a_m = float(contact_radius_nm) * 1.0e-9
    p0_pa = (3.0 * f_n) / (2.0 * math.pi * a_m * a_m)
    return float(p0_pa * 1.0e-6)


def vdw_sphere_plane_force_nn(
    hamaker_j: float,
    tip_radius_nm: float,
    distance_nm: float,
) -> float:
    """Attractive van der Waals force magnitude |F_vdW| in nN."""
    r_m = float(tip_radius_nm) * 1.0e-9
    d_m = max(float(distance_nm), 0.3) * 1.0e-9
    force_n = float(hamaker_j) * r_m / (6.0 * d_m * d_m)
    return float(force_n * 1.0e9)


def vdw_sphere_plane_gradient_n_m(
    hamaker_j: float,
    tip_radius_nm: float,
    distance_nm: float,
) -> float:
    """Attractive van der Waals force gradient |dF/dz| in N/m."""
    r_m = float(tip_radius_nm) * 1.0e-9
    d_m = max(float(distance_nm), 0.3) * 1.0e-9
    return float(float(hamaker_j) * r_m / (3.0 * (d_m ** 3)))


def simulate_contact_mode(
    height_nm: np.ndarray,
    pixel_size_nm: float,
    surface: SurfaceMaterial,
    force_nn: float,
    tip_radius_nm: float,
    cone_half_angle_deg: float = 18.0,
    tip: TipMaterial = SILICON_TIP,
    enable_curvature: bool = True,
) -> tuple[np.ndarray, ContactDiagnostics]:
    """Simulate contact-mode AFM topography with Hertz/Sneddon + dilation.

    When enable_curvature is True, uses a heuristic local-curvature coupling
    (1/R_eff = 1/R_tip + kappa after tip-scale Gaussian pre-smoothing).
    Set enable_curvature=False for pure uniform flat-plane Hertz indentation.
    """
    if force_nn < 0.0:
        raise ValueError("force_nn must be non-negative.")

    z_real = np.asarray(height_nm, dtype=float)
    e_star = reduced_modulus_pa(surface, tip)
    f_t_nn = hertz_transition_force_nn(tip_radius_nm, e_star, cone_half_angle_deg)
    delta_flat, a_contact, regime = hertz_sneddon_indentation_nm(
        force_nn, tip_radius_nm, e_star, cone_half_angle_deg
    )
    # Peak Hertz pressure p0 is undefined in conical Sneddon contact (singular)
    if force_nn <= f_t_nn:
        p0_mpa = hertz_peak_pressure_mpa(force_nn, a_contact)
        # Johnson (1985) initial subsurface yield threshold: p0 ~ 1.6 * sigma_y
        exceeds_yield = bool(p0_mpa > 1.6 * surface.yield_strength_mpa)
    else:
        p0_mpa = float("nan")
        exceeds_yield = True

    if enable_curvature:
        sigma_px = max(0.8, 0.5 * tip_radius_nm / max(pixel_size_nm, 1.0e-9))
        z_smooth = gaussian_filter(z_real, sigma=sigma_px, mode="nearest")
        d2z_dy2 = np.gradient(
            np.gradient(z_smooth, pixel_size_nm, axis=0), pixel_size_nm, axis=0
        )
        d2z_dx2 = np.gradient(
            np.gradient(z_smooth, pixel_size_nm, axis=1), pixel_size_nm, axis=1
        )
        kappa_nm_inv = -0.5 * (d2z_dx2 + d2z_dy2)
        inv_r_tip = 1.0 / float(tip_radius_nm)
        inv_r_eff = np.clip(inv_r_tip + kappa_nm_inv, 0.25 * inv_r_tip, 2.5 * inv_r_tip)
        r_eff_m = (1.0 / inv_r_eff) * 1.0e-9
    else:
        r_eff_m = np.full_like(z_real, float(tip_radius_nm) * 1.0e-9)

    if force_nn > 0.0:
        f_n = float(force_nn) * 1.0e-9
        theta = math.radians(float(cone_half_angle_deg))
        cos_t = math.cos(theta)
        tan_t = math.tan(theta)
        f_t_local = (4.0 / 3.0) * e_star * (r_eff_m ** 2) * (cos_t ** 3)

        hertz_m = ((9.0 * f_n * f_n) / (16.0 * r_eff_m * e_star * e_star)) ** (1.0 / 3.0)
        excess_f = np.maximum(f_n - f_t_local, 0.0)
        sneddon_m = r_eff_m * (cos_t ** 2) + np.sqrt(
            (math.pi * excess_f) / (2.0 * e_star * tan_t)
        )
        delta_map_nm = np.where(f_n <= f_t_local, hertz_m, sneddon_m) * 1.0e9
    else:
        delta_map_nm = np.zeros_like(z_real)

    z_deformed = z_real - delta_map_nm
    z_measured = dilate_surface_with_tip(
        height_nm=z_deformed,
        pixel_size_nm=pixel_size_nm,
        tip_radius_nm=tip_radius_nm,
        cone_half_angle_deg=cone_half_angle_deg,
    )

    diag = ContactDiagnostics(
        reduced_modulus_gpa=e_star * 1.0e-9,
        normal_force_nn=float(force_nn),
        transition_force_nn=f_t_nn,
        flat_indentation_nm=delta_flat,
        mean_indentation_nm=float(np.mean(delta_map_nm)),
        max_indentation_nm=float(np.max(delta_map_nm)),
        contact_radius_nm=a_contact,
        a_over_r_ratio=a_contact / max(float(tip_radius_nm), 1.0e-9),
        peak_pressure_mpa=p0_mpa,
        yield_strength_mpa=surface.yield_strength_mpa,
        exceeds_yield=exceeds_yield,
        regime_label=regime,
        indentation_map_nm=delta_map_nm,
    )
    return z_measured, diag


def _vdw_lateral_kernel(pixel_size_nm: float, d_eff_nm: float) -> np.ndarray:
    """Normalized 2D van der Waals force-gradient lateral averaging kernel.

    K(r) = (3 * d_eff^3) / [2 * pi * (r^2 + d_eff^2)^(5/2)]
    """
    half_px = int(math.ceil(3.5 * d_eff_nm / max(pixel_size_nm, 1.0e-9)))
    half_px = max(1, min(half_px, 64))
    coords = np.arange(-half_px, half_px + 1, dtype=float) * float(pixel_size_nm)
    ux, uy = np.meshgrid(coords, coords, indexing="xy")
    r2 = ux * ux + uy * uy
    raw = (d_eff_nm ** 3) / ((r2 + d_eff_nm * d_eff_nm) ** 2.5)
    return raw / float(np.sum(raw))


def simulate_noncontact_mode(
    height_nm: np.ndarray,
    pixel_size_nm: float,
    surface: SurfaceMaterial,
    distance_nm: float,
    tip_radius_nm: float,
    cone_half_angle_deg: float = 18.0,
    tip: TipMaterial = SILICON_TIP,
    nc_coupling_c: float = 0.5,
) -> tuple[np.ndarray, NonContactDiagnostics]:
    """Simulate non-contact AFM under constant force-gradient feedback.

    A constant force-gradient setpoint k_set = A_12,ref * R / (3 d^3) sets the
    material-dependent equilibrium separation d_eq = d * (A_12 / A_12,ref)^(1/3).
    The phenomenological lateral footprint d_eff = sqrt(d_eq^2 + c * R * d_eq)
    then governs clearance dilation and spatial vdW averaging with zero indent.
    """
    if distance_nm <= 0.0:
        raise ValueError("distance_nm must be strictly positive in non-contact mode.")

    z_real = np.asarray(height_nm, dtype=float)
    e_star = reduced_modulus_pa(surface, tip)
    a_12 = effective_hamaker_j(surface, tip)

    # Constant force-gradient feedback couples Hamaker constant A_12 into d_eq
    d_eq_nm = float(distance_nm) * ((a_12 / REFERENCE_HAMAKER_J) ** (1.0 / 3.0))
    f_vdw_nn = vdw_sphere_plane_force_nn(a_12, tip_radius_nm, d_eq_nm)
    grad_vdw = vdw_sphere_plane_gradient_n_m(a_12, tip_radius_nm, d_eq_nm)

    c = float(nc_coupling_c)
    z_clear = dilate_surface_with_tip(
        height_nm=z_real,
        pixel_size_nm=pixel_size_nm,
        tip_radius_nm=float(tip_radius_nm) + c * d_eq_nm,
        cone_half_angle_deg=cone_half_angle_deg,
    )

    d_eff_nm = math.sqrt(d_eq_nm ** 2 + c * float(tip_radius_nm) * d_eq_nm)
    kernel = _vdw_lateral_kernel(pixel_size_nm, d_eff_nm)
    z_measured = np.asarray(convolve(z_clear, kernel, mode="nearest"), dtype=float)

    diag = NonContactDiagnostics(
        reduced_modulus_gpa=e_star * 1.0e-9,
        effective_hamaker_j=a_12,
        nominal_distance_nm=float(distance_nm),
        equilibrium_distance_nm=d_eq_nm,
        vdw_force_nn=f_vdw_nn,
        vdw_gradient_n_m=grad_vdw,
        lateral_scale_nm=d_eff_nm,
        nc_coupling_c=c,
    )
    return z_measured, diag
