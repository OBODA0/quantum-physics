"""AFM probe tip geometry and Villarrubia morphological dilation.

Models an axisymmetric spherical-apex conical AFM tip characterized by its
apex radius of curvature R_tip (tip sharpness) and cone half-angle theta_c,
and computes exact morphological tip-sample dilation.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.ndimage import grey_dilation


def tip_profile_nm(
    r_nm: np.ndarray,
    tip_radius_nm: float,
    cone_half_angle_deg: float = 18.0,
) -> np.ndarray:
    """Return vertical tip profile t(r) >= 0 above apex for radial offset r.

    The tip consists of a spherical apex of radius R smoothly tangent to a
    conical shank of half-angle theta_c (measured from the vertical axis).
    """
    if tip_radius_nm <= 0.0:
        raise ValueError("tip_radius_nm must be strictly positive.")
    if not (2.0 <= cone_half_angle_deg <= 60.0):
        raise ValueError("cone_half_angle_deg must be in [2, 60].")

    r = np.abs(np.asarray(r_nm, dtype=float))
    theta = math.radians(float(cone_half_angle_deg))
    r_tan = float(tip_radius_nm) * math.cos(theta)
    t_tan = float(tip_radius_nm) * (1.0 - math.sin(theta))
    slope = 1.0 / math.tan(theta)

    inside = r <= r_tan
    t = np.empty_like(r, dtype=float)
    r_cap = np.minimum(r[inside], float(tip_radius_nm))
    t[inside] = float(tip_radius_nm) - np.sqrt(
        np.maximum(float(tip_radius_nm) ** 2 - r_cap ** 2, 0.0)
    )
    t[~inside] = t_tan + (r[~inside] - r_tan) * slope
    return t


def build_tip_kernel(
    pixel_size_nm: float,
    tip_radius_nm: float,
    cone_half_angle_deg: float = 18.0,
    max_height_span_nm: float = 150.0,
    max_half_pixels: int = 32,
) -> np.ndarray:
    """Construct a 2D discrete structuring kernel t(u, v) >= 0 in nm."""
    theta = math.radians(float(cone_half_angle_deg))
    r_tan = float(tip_radius_nm) * math.cos(theta)
    t_tan = float(tip_radius_nm) * (1.0 - math.sin(theta))
    if max_height_span_nm <= t_tan:
        r_max = math.sqrt(
            max(2.0 * tip_radius_nm * max_height_span_nm - max_height_span_nm ** 2, 0.0)
        )
    else:
        r_max = r_tan + (max_height_span_nm - t_tan) * math.tan(theta)

    half_px = int(math.ceil(r_max / max(pixel_size_nm, 1.0e-9)))
    half_px = max(1, min(half_px, int(max_half_pixels)))
    coords = np.arange(-half_px, half_px + 1, dtype=float) * float(pixel_size_nm)
    ux, uy = np.meshgrid(coords, coords, indexing="xy")
    r = np.hypot(ux, uy)
    kernel = tip_profile_nm(r, tip_radius_nm, cone_half_angle_deg)
    # Guarantee exact zero at the apex center
    kernel[half_px, half_px] = 0.0
    return kernel


def dilate_surface_with_tip(
    height_nm: np.ndarray,
    pixel_size_nm: float,
    tip_radius_nm: float,
    cone_half_angle_deg: float = 18.0,
) -> np.ndarray:
    """Compute exact Villarrubia morphological dilation of a 2D surface.

    z_dilated(x, y) = max_{u, v} [ z_surf(x + u, y + v) - t(u, v) ]
    """
    z = np.asarray(height_nm, dtype=float)
    span = float(np.max(z) - np.min(z)) + 10.0
    kernel = build_tip_kernel(
        pixel_size_nm=pixel_size_nm,
        tip_radius_nm=tip_radius_nm,
        cone_half_angle_deg=cone_half_angle_deg,
        max_height_span_nm=span,
    )
    # scipy grey_dilation computes max(z(x-u, y-v) + structure(u, v)).
    # Because our tip kernel is symmetric, passing -kernel yields exact dilation.
    return np.asarray(
        grey_dilation(z, structure=-kernel, mode="nearest"),
        dtype=float,
    )


def sharpness_label(tip_radius_nm: float) -> str:
    """Return a concise human-readable label for tip sharpness."""
    if tip_radius_nm <= 5.0:
        return "Ultra-sharp"
    if tip_radius_nm <= 12.0:
        return "Sharp (standard Si)"
    if tip_radius_nm <= 25.0:
        return "Moderate"
    return "Blunt / worn"
