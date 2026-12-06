"""Contact-mode and non-contact-mode AFM tip-sample physics models.

- Contact mode: Hertzian elastic indentation with local surface curvature
  coupling, followed by Villarrubia morphological tip dilation.
- Non-contact mode: Attractive van der Waals force-gradient imaging at
  hover separation distance d, combining geometric clearance dilation and
  long-range lateral vdW spatial averaging (plus tiny attractive pull-up).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import convolve, gaussian_filter

from .materials import SILICON_TIP, SurfaceMaterial, TipMaterial, reduced_modulus_pa
from .tip import dilate_surface_with_tip


@dataclass(frozen=True)
class ContactDiagnostics:
    """Analytical and spatial diagnostics for contact-mode AFM."""

    reduced_modulus_gpa: float
    normal_force_nn: float
    flat_indentation_nm: float
    mean_indentation_nm: float
    max_indentation_nm: float
    contact_radius_nm: float
    indentation_map_nm: np.ndarray


@dataclass(frozen=True)
class NonContactDiagnostics:
    """Analytical and spatial diagnostics for non-contact-mode AFM."""

    reduced_modulus_gpa: float
    hover_distance_nm: float
    vdw_force_nn: float
    vdw_gradient_n_m: float
    lateral_scale_nm: float
    vdw_pullup_nm: float


def hertz_indentation_nm(
    force_nn: float,
    tip_radius_nm: float,
    e_star_pa: float,
) -> float:
    """Analytical Hertz elastic indentation depth delta in nm.

    delta = [ (9 * F^2) / (16 * R * E*^2) ]^(1/3)
    """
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
    """Analytical Hertz contact circle radius a in nm.

    a = [ (3 * F * R) / (4 * E*) ]^(1/3)
    """
    if force_nn <= 0.0:
        return 0.0
    f_n = float(force_nn) * 1.0e-9
    r_m = float(tip_radius_nm) * 1.0e-9
    a_m = ((3.0 * f_n * r_m) / (4.0 * e_star_pa)) ** (1.0 / 3.0)
    return float(a_m * 1.0e9)


def vdw_sphere_plane_force_nn(
    hamaker_j: float,
    tip_radius_nm: float,
    distance_nm: float,
) -> float:
    """Attractive van der Waals force magnitude |F_vdW| in nN.

    F_vdW(d) = - A_H * R_tip / (6 * d^2)
    """
    r_m = float(tip_radius_nm) * 1.0e-9
    d_m = max(float(distance_nm), 0.3) * 1.0e-9
    force_n = float(hamaker_j) * r_m / (6.0 * d_m * d_m)
    return float(force_n * 1.0e9)


def vdw_sphere_plane_gradient_n_m(
    hamaker_j: float,
    tip_radius_nm: float,
    distance_nm: float,
) -> float:
    """Attractive van der Waals force gradient |dF/dz| in N/m.

    dF_vdW / dz = A_H * R_tip / (3 * d^3)
    """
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
) -> tuple[np.ndarray, ContactDiagnostics]:
    """Simulate contact-mode AFM topography with Hertzian indentation + dilation."""
    if force_nn < 0.0:
        raise ValueError("force_nn must be non-negative.")

    z_real = np.asarray(height_nm, dtype=float)
    e_star = reduced_modulus_pa(surface, tip)
    delta_flat = hertz_indentation_nm(force_nn, tip_radius_nm, e_star)
    a_contact = hertz_contact_radius_nm(force_nn, tip_radius_nm, e_star)

    # Local mean curvature kappa = -0.5 * Laplacian(z), smoothed at tip scale
    sigma_px = max(0.8, 0.5 * tip_radius_nm / max(pixel_size_nm, 1.0e-9))
    z_smooth = gaussian_filter(z_real, sigma=sigma_px, mode="nearest")
    d2z_dy2 = np.gradient(np.gradient(z_smooth, pixel_size_nm, axis=0), pixel_size_nm, axis=0)
    d2z_dx2 = np.gradient(np.gradient(z_smooth, pixel_size_nm, axis=1), pixel_size_nm, axis=1)
    kappa_nm_inv = -0.5 * (d2z_dx2 + d2z_dy2)

    # Effective radius 1/R_eff = 1/R_tip + kappa (peaks compress more than valleys)
    inv_r_tip = 1.0 / float(tip_radius_nm)
    inv_r_eff = np.clip(inv_r_tip + kappa_nm_inv, 0.25 * inv_r_tip, 3.0 * inv_r_tip)
    r_eff_nm = 1.0 / inv_r_eff

    if force_nn > 0.0:
        f_n = float(force_nn) * 1.0e-9
        r_eff_m = r_eff_nm * 1.0e-9
        delta_map_nm = (
            ((9.0 * f_n * f_n) / (16.0 * r_eff_m * e_star * e_star)) ** (1.0 / 3.0)
        ) * 1.0e9
    else:
        delta_map_nm = np.zeros_like(z_real)

    # Deformed topography under normal load, then scanned by finite tip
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
        flat_indentation_nm=delta_flat,
        mean_indentation_nm=float(np.mean(delta_map_nm)),
        max_indentation_nm=float(np.max(delta_map_nm)),
        contact_radius_nm=a_contact,
        indentation_map_nm=delta_map_nm,
    )
    return z_measured, diag


def _vdw_lateral_kernel(pixel_size_nm: float, d_eff_nm: float) -> np.ndarray:
    """Normalized 2D van der Waals force-gradient lateral averaging kernel.

    K(r) = (3 * d_eff^3) / [2 * pi * (r^2 + d_eff^2)^(5/2)]
    """
    half_px = int(math.ceil(3.5 * d_eff_nm / max(pixel_size_nm, 1.0e-9)))
    half_px = max(1, min(half_px, 32))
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
) -> tuple[np.ndarray, NonContactDiagnostics]:
    """Simulate non-contact AFM topography via vdW force-gradient tracking.

    At hover separation d, the tip avoids mechanical contact (zero contact
    indentation). Its apparent topography reflects:
    1. Geometric clearance envelope for effective radius R_tip + d.
    2. Long-range lateral averaging over the attractive vdW sensing footprint
       d_eff = sqrt(d^2 + 0.5 * R_tip * d).
    3. Subtle elastic attractive pull-up from F_vdW (negligible on hard
       surfaces and sub-nm on soft polymers at d >= 2 nm).
    """
    if distance_nm <= 0.0:
        raise ValueError("distance_nm must be strictly positive in non-contact mode.")

    z_real = np.asarray(height_nm, dtype=float)
    e_star = reduced_modulus_pa(surface, tip)
    f_vdw_nn = vdw_sphere_plane_force_nn(surface.hamaker_j, tip_radius_nm, distance_nm)
    grad_vdw = vdw_sphere_plane_gradient_n_m(surface.hamaker_j, tip_radius_nm, distance_nm)

    # Subtle attractive elastic pull-up (upward toward tip)
    pullup_nm = hertz_indentation_nm(f_vdw_nn, tip_radius_nm, e_star)

    # 1. Geometric clearance envelope at hover distance d
    z_clear = dilate_surface_with_tip(
        height_nm=z_real + pullup_nm,
        pixel_size_nm=pixel_size_nm,
        tip_radius_nm=float(tip_radius_nm) + 0.5 * float(distance_nm),
        cone_half_angle_deg=cone_half_angle_deg,
    )

    # 2. Long-range van der Waals force-gradient lateral averaging
    d_eff_nm = math.sqrt(
        float(distance_nm) ** 2 + 0.5 * float(tip_radius_nm) * float(distance_nm)
    )
    kernel = _vdw_lateral_kernel(pixel_size_nm, d_eff_nm)
    z_measured = np.asarray(convolve(z_clear, kernel, mode="nearest"), dtype=float)

    diag = NonContactDiagnostics(
        reduced_modulus_gpa=e_star * 1.0e-9,
        hover_distance_nm=float(distance_nm),
        vdw_force_nn=f_vdw_nn,
        vdw_gradient_n_m=grad_vdw,
        lateral_scale_nm=d_eff_nm,
        vdw_pullup_nm=pullup_nm,
    )
    return z_measured, diag
