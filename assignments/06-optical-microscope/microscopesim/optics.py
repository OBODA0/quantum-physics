"""Fourier-optics bright-field microscope model with alias-free focusing.

Implements:
- Discrete whiteboard objective magnifications: 5x, 20x, 40x
- Discrete whiteboard numerical apertures: 0.25, 0.50, 1.00
- Realistic scientific CMOS camera sensor (256 x 256 ROI, 3.45 um pixel pitch)
- Non-paraxial angular-spectrum pupil transfer function with Köhler partially
  coherent illumination (Abbe source integration over the focused condenser cone)
- Smooth, alias-free transition from exact wave-optical defocus near the
  objective working distance z_0 to geometric circle-of-confusion blur across
  the full whiteboard slider range z in [0, 5 cm].
"""

from __future__ import annotations

import math

import numpy as np

from .sample import PARTICLE_DIAMETER_UM, WATER_REFRACTIVE_INDEX

SUPPORTED_MAGNIFICATIONS: tuple[int, ...] = (5, 20, 40)
SUPPORTED_NAS: tuple[float, ...] = (0.25, 0.50, 1.00)

DISTANCE_MIN_CM = 0.0
DISTANCE_MAX_CM = 5.0

# Realistic objective working distances z_0 (cm) inside [0, 5 cm]
WORKING_DISTANCE_CM: dict[int, float] = {
    5: 2.00,  # 20.0 mm long-working-distance 5x objective
    20: 1.00,  # 10.0 mm 20x objective
    40: 0.50,  # 5.0 mm 40x objective
}

# Scientific CMOS camera sensor parameters (Sony IMX-class 3.45 um pixel pitch)
CAMERA_PIXELS = 256
CAMERA_PIXEL_PITCH_UM = 3.45
CAMERA_SENSOR_WIDTH_UM = CAMERA_PIXELS * CAMERA_PIXEL_PITCH_UM  # 883.2 um
REFERENCE_WAVELENGTH_NM = 550.0


def field_of_view_um(magnification: int) -> float:
    """Object-plane field of view width (um) = sensor_width / M."""
    return CAMERA_SENSOR_WIDTH_UM / float(magnification)


def object_pixel_size_um(magnification: int, n_pixels: int = CAMERA_PIXELS) -> float:
    """Object-plane sampling pitch (um/pixel)."""
    return field_of_view_um(magnification) / float(n_pixels)


def abbe_resolution_um(na: float, wavelength_nm: float = REFERENCE_WAVELENGTH_NM) -> float:
    """Abbe diffraction resolution limit d_Abbe = lambda / (2 * NA) in um."""
    return (wavelength_nm * 1e-3) / (2.0 * na)


def rayleigh_resolution_um(na: float, wavelength_nm: float = REFERENCE_WAVELENGTH_NM) -> float:
    """Rayleigh two-point resolution limit r_Airy = 0.61 * lambda / NA in um."""
    return 0.61 * (wavelength_nm * 1e-3) / na


def depth_of_field_um(
    na: float,
    wavelength_nm: float = REFERENCE_WAVELENGTH_NM,
    n_medium: float = WATER_REFRACTIVE_INDEX,
) -> float:
    """Wave-optical depth of field DOF = lambda * n_medium / NA^2 in um."""
    return (wavelength_nm * 1e-3) * n_medium / (na * na)


def collection_half_angle_deg(na: float, n_medium: float = WATER_REFRACTIVE_INDEX) -> float:
    """Objective acceptance cone half-angle theta_max = arcsin(NA / n_medium) in degrees."""
    ratio = min(na / n_medium, 1.0)
    return math.degrees(math.asin(ratio))


def circle_of_confusion_radius_um(
    defocus_um: float,
    na: float,
    n_medium: float = WATER_REFRACTIVE_INDEX,
) -> float:
    """Geometric circle-of-confusion radius R_coc = |dz| * NA / sqrt(n_m^2 - NA^2)."""
    tan_theta = na / math.sqrt(max(n_medium * n_medium - na * na, 1e-6))
    return abs(defocus_um) * tan_theta


def _kohler_source_offsets(na_objective: float, coherence_ratio: float = 0.45) -> list[tuple[float, float, float]]:
    """5-point symmetric Abbe condenser source distribution (weight, s_x, s_y).

    Normalized spatial-frequency shifts are expressed in NA units (lambda * f),
    filling a focused condenser cone of NA_c = coherence_ratio * NA_o.
    """
    r = coherence_ratio * na_objective
    return [
        (0.36, 0.0, 0.0),
        (0.16, r, 0.0),
        (0.16, -r, 0.0),
        (0.16, 0.0, r),
        (0.16, 0.0, -r),
    ]


def image_monochromatic_field(
    obj_transmission: np.ndarray,
    dx_um: float,
    wavelength_nm: float,
    na: float,
    defocus_um: float,
    n_medium: float = WATER_REFRACTIVE_INDEX,
    particle_diameter_um: float = PARTICLE_DIAMETER_UM,
    coherence_ratio: float = 0.45,
) -> np.ndarray:
    """Compute the 2D bright-field camera intensity for one wavelength channel.

    Uses partially coherent Abbe integration over the focused Köhler condenser
    cone with the exact non-paraxial angular-spectrum defocus propagator:

        H(f; dz) = P(f) * exp(i * (2*pi / lam) * dz * (sqrt(n_m^2 - (lam*|f|)^2) - n_m))

    To prevent FFT phase wrap-around (aliasing) when the user drags the
    distance slider millimeters or centimeters away from z_0, the coherent phase
    defocus is capped at the alias-free limit (R_coc <= 0.30 * FOV) and any
    excess geometric defocus applies an analytical Gaussian OTF roll-off plus
    flux-conserving DC dilution toward uniform bright-field illumination.
    """
    ny, nx = obj_transmission.shape
    fov_um = nx * dx_um
    lam_um = wavelength_nm * 1e-3

    fx = np.fft.fftfreq(nx, d=dx_um)
    fy = np.fft.fftfreq(ny, d=dx_um)
    FX, FY = np.meshgrid(fx, fy)

    # Alias-free wave-optics defocus cap: R_coc_cap = 0.30 * FOV
    tan_theta = na / math.sqrt(max(n_medium * n_medium - na * na, 1e-6))
    r_coc = abs(defocus_um) * tan_theta
    r_coc_cap = 0.30 * fov_um

    if r_coc <= r_coc_cap:
        dz_wave = defocus_um
        r_coc_extra = 0.0
    else:
        dz_wave = math.copysign(r_coc_cap / tan_theta, defocus_um)
        r_coc_extra = math.sqrt(max(0.0, r_coc * r_coc - r_coc_cap * r_coc_cap))

    # Object spectrum
    obj_fft = np.fft.fft2(obj_transmission)
    intensity = np.zeros((ny, nx), dtype=float)

    for weight, sx_na, sy_na in _kohler_source_offsets(na, coherence_ratio):
        # Shifted pupil coordinates in NA units: u = lam * (f + f_source)
        ux = lam_um * FX + sx_na
        uy = lam_um * FY + sy_na
        u2 = ux * ux + uy * uy
        pupil = u2 <= (na * na)

        # Non-paraxial angular-spectrum phase factor inside pupil
        kz_diff = np.zeros_like(u2)
        kz_diff[pupil] = np.sqrt(np.maximum(0.0, n_medium * n_medium - u2[pupil])) - n_medium
        H = np.zeros_like(u2, dtype=np.complex128)
        H[pupil] = np.exp(1j * (2.0 * np.pi / lam_um) * dz_wave * kz_diff[pupil])

        img_field = np.fft.ifft2(obj_fft * H)
        intensity += weight * (img_field.real**2 + img_field.imag**2)

    # Apply analytical excess geometric-defocus blur when |dz| exceeds FFT wave cap
    if r_coc_extra > 0.0:
        fr2 = FX * FX + FY * FY
        sigma_blur = 0.5 * r_coc_extra
        otf_extra = np.exp(-2.0 * (np.pi * sigma_blur) ** 2 * fr2)
        intensity = np.fft.ifft2(np.fft.fft2(intensity) * otf_extra).real

        # When the geometric circle of confusion expands far beyond the FOV,
        # the particle's light deficit spreads over pi * R_coc^2 >> FOV^2,
        # smoothly approaching uniform bright-field illumination (1.0).
        a_um = 0.5 * particle_diameter_um
        dilution = (r_coc_cap**2 + a_um**2) / (r_coc**2 + a_um**2)
        intensity = 1.0 + dilution * (intensity - 1.0)

    return np.clip(intensity, 0.0, 2.5)
