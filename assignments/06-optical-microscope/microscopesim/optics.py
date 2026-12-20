"""Fourier-optics bright-field microscope model with oversampled padded grids.

Implements:
- Discrete whiteboard objective magnifications: 5x, 20x, 40x
- Discrete whiteboard numerical apertures: 0.25, 0.50, 1.00
- Industrial CMOS camera sensor model (256 x 256 ROI, 3.45 um pixel pitch)
- Oversampled simulation grid enforcing dx_sim <= lambda_min / (6 * NA)
  (< lambda_min / (4 * NA)) with spatial padding to suppress periodic FFT
  wrap-around, followed by exact k x k pixel area integration onto the
  256 x 256 camera pixels
- Double-precision (complex128) FFT path and dense Kohler condenser disk
  quadrature (>= 37 uniform disk points, C_4v symmetric) with exact C_4v
  symmetry acceleration for centered radial objects
- Non-paraxial angular-spectrum defocus propagator near z_0 transitioning to
  a variance-matched Gaussian OTF approximation (sigma = R_coc / 2) of a
  uniform geometric blur disk plus a heuristic FOV-loss attenuation factor at
  macroscopic defocus over z in [0, 5 cm].
"""

from __future__ import annotations

import math

import numpy as np

from .sample import PARTICLE_DIAMETER_UM, WATER_REFRACTIVE_INDEX
from .source import DEFAULT_WAVELENGTHS_NM

SUPPORTED_MAGNIFICATIONS: tuple[int, ...] = (5, 20, 40)
SUPPORTED_NAS: tuple[float, ...] = (0.25, 0.50, 1.00)

DISTANCE_MIN_CM = 0.0
DISTANCE_MAX_CM = 5.0

# Model working distances z_0 (cm) inside [0, 5 cm] where the objective
# focuses on the equatorial geometric plane (dz = 0) of the 5 um sphere.
WORKING_DISTANCE_CM: dict[int, float] = {
    5: 2.00,  # 20.0 mm
    20: 1.00,  # 10.0 mm
    40: 0.50,  # 5.0 mm
}

# Industrial CMOS camera sensor parameters (3.45 um pixel pitch; sCMOS sensors
# typically use larger ~6.5 um pixels)
CAMERA_PIXELS = 256
CAMERA_PIXEL_PITCH_UM = 3.45
CAMERA_SENSOR_WIDTH_UM = CAMERA_PIXELS * CAMERA_PIXEL_PITCH_UM  # 883.2 um
REFERENCE_WAVELENGTH_NM = 550.0
MIN_WAVELENGTH_NM = float(np.min(DEFAULT_WAVELENGTHS_NM))  # 435.0 nm

# Default Kohler condenser coherence ratio sigma = NA_c / NA_o
DEFAULT_COHERENCE_RATIO = 0.45

# Default condenser disk radius^2 threshold on integer lattice:
# i^2 + j^2 <= 12 yields 37 uniformly spaced points (C_4v symmetric).
DEFAULT_CONDENSER_R2_MAX = 12


def field_of_view_um(magnification: int) -> float:
    """Object-plane field of view width (um) = sensor_width / M."""
    return CAMERA_SENSOR_WIDTH_UM / float(magnification)


def object_pixel_size_um(magnification: int, n_pixels: int = CAMERA_PIXELS) -> float:
    """Object-plane CMOS camera pixel pitch (um/pixel)."""
    return field_of_view_um(magnification) / float(n_pixels)


def camera_nyquist_resolution_um(magnification: int, n_pixels: int = CAMERA_PIXELS) -> float:
    """Camera Nyquist spatial resolution limit = 2 * object_pixel_size (um)."""
    return 2.0 * object_pixel_size_um(magnification, n_pixels=n_pixels)


def abbe_resolution_um(na: float, wavelength_nm: float = REFERENCE_WAVELENGTH_NM) -> float:
    """Matched-condenser (sigma = 1) Abbe limit d_Abbe = lambda / (2 * NA) in um."""
    return (wavelength_nm * 1e-3) / (2.0 * na)


def effective_abbe_resolution_um(
    na: float,
    coherence_ratio: float = DEFAULT_COHERENCE_RATIO,
    wavelength_nm: float = REFERENCE_WAVELENGTH_NM,
) -> float:
    """Partially coherent Abbe limit d_eff = lambda / (NA_o + NA_c) in um."""
    na_c = coherence_ratio * na
    return (wavelength_nm * 1e-3) / (na + na_c)


def rayleigh_resolution_um(na: float, wavelength_nm: float = REFERENCE_WAVELENGTH_NM) -> float:
    """Self-luminous incoherent Rayleigh point-source limit r_Airy = 0.61 * lambda / NA (um)."""
    return 0.61 * (wavelength_nm * 1e-3) / na


def resolution_regime(
    magnification: int,
    na: float,
    coherence_ratio: float = DEFAULT_COHERENCE_RATIO,
    wavelength_nm: float = REFERENCE_WAVELENGTH_NM,
    n_pixels: int = CAMERA_PIXELS,
) -> str:
    """Classify whether camera Nyquist (2 * dx_cam) or diffraction (d_eff) limits resolution."""
    nyq = camera_nyquist_resolution_um(magnification, n_pixels=n_pixels)
    d_eff = effective_abbe_resolution_um(na, coherence_ratio=coherence_ratio, wavelength_nm=wavelength_nm)
    return "Camera-limited" if nyq > d_eff else "Optics-limited"


def depth_of_field_um(
    na: float,
    wavelength_nm: float = REFERENCE_WAVELENGTH_NM,
    n_medium: float = WATER_REFRACTIVE_INDEX,
) -> float:
    """Paraxial wave-optical depth of field DOF = lambda * n_medium / NA^2 in um."""
    return (wavelength_nm * 1e-3) * n_medium / (na * na)


def nonparaxial_depth_of_field_um(
    na: float,
    wavelength_nm: float = REFERENCE_WAVELENGTH_NM,
    n_medium: float = WATER_REFRACTIVE_INDEX,
) -> float:
    """Non-paraxial axial wave-optical focal depth DOF_np = lambda / (n_m - sqrt(n_m^2 - NA^2)).

    In the paraxial limit NA << n_m, n_m - sqrt(n_m^2 - NA^2) ~= NA^2 / (2*n_m),
    so 0.5 * DOF_np recovers lambda * n_m / NA^2. Here we report the full
    1-wave axial OPD span lambda / (n_m - sqrt(n_m^2 - NA^2)) / 2 so that it
    matches the paraxial formula lambda * n_m / NA^2 as NA -> 0.
    """
    denom = 2.0 * (n_medium - math.sqrt(max(n_medium * n_medium - na * na, 1e-12)))
    return (wavelength_nm * 1e-3) / denom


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


def thin_lens_ball_focus_um(
    n_particle: float,
    diameter_um: float = PARTICLE_DIAMETER_UM,
    n_medium: float = WATER_REFRACTIVE_INDEX,
) -> float:
    """Paraxial focal distance of the thin-phase-screen sphere model in medium n_m.

    Expanding h(r) = 2*sqrt(a^2 - r^2) ~= 2a - r^2/a gives quadratic phase
    phi(r) ~= phi_0 - k*(n_p - n_m)*r^2/a, equivalent to a thin lens in medium
    n_m with focal length f_thin = n_m * R / (2 * (n_p - n_m)).
    """
    dn = n_particle - n_medium
    if dn <= 1e-12:
        return math.inf
    return n_medium * (0.5 * diameter_um) / (2.0 * dn)


def paraxial_ball_lens_efl_um(
    n_particle: float,
    diameter_um: float = PARTICLE_DIAMETER_UM,
    n_medium: float = WATER_REFRACTIVE_INDEX,
) -> float:
    """Exact thick-sphere paraxial effective focal length from sphere center in medium n_m.

    From the thick-lens formula for a sphere of radius R and index n_p in medium n_m:
        f_EFL = n_p * R / (2 * (n_p - n_m)).
    """
    dn = n_particle - n_medium
    if dn <= 1e-12:
        return math.inf
    return n_particle * (0.5 * diameter_um) / (2.0 * dn)


def paraxial_ball_lens_bfl_um(
    n_particle: float,
    diameter_um: float = PARTICLE_DIAMETER_UM,
    n_medium: float = WATER_REFRACTIVE_INDEX,
) -> float:
    """Paraxial back focal distance from the rear sphere surface: f_BFL = f_EFL - R."""
    efl = paraxial_ball_lens_efl_um(n_particle, diameter_um, n_medium)
    if math.isinf(efl):
        return math.inf
    return efl - 0.5 * diameter_um


def oversampling_factor(
    magnification: int,
    na: float,
    min_wavelength_nm: float = MIN_WAVELENGTH_NM,
    n_pixels: int = CAMERA_PIXELS,
    refine_factor: int = 1,
) -> int:
    """Integer sub-pixel factor k ensuring dx_sim = dx_cam / k <= lambda_min / (6 * NA).

    Using 6 * NA (stricter than the 4 * NA intensity-Nyquist bound) provides
    headroom for the condenser-shifted pupil (NA + NA_c) and the steep phase
    gradient at the dielectric sphere rim.
    """
    dx_cam = object_pixel_size_um(magnification, n_pixels=n_pixels)
    dx_max = (min_wavelength_nm * 1e-3) / (6.0 * na)
    base_k = max(1, int(math.ceil(dx_cam / dx_max)))
    return base_k * max(1, int(refine_factor))


def simulation_grid_geometry(
    magnification: int,
    na: float,
    n_pixels: int = CAMERA_PIXELS,
    min_wavelength_nm: float = MIN_WAVELENGTH_NM,
    refine_factor: int = 1,
) -> tuple[int, int, int, float]:
    """Return (k_oversample, n_roi_cam, pad_cam, dx_sim_um) for padded simulation."""
    k = oversampling_factor(
        magnification=magnification,
        na=na,
        min_wavelength_nm=min_wavelength_nm,
        n_pixels=n_pixels,
        refine_factor=refine_factor,
    )
    dx_cam = object_pixel_size_um(magnification, n_pixels=n_pixels)
    dx_sim = dx_cam / float(k)

    if magnification == 40:
        n_roi_cam = n_pixels  # full 22.08 um FOV
        pad_cam = 32  # +2.76 um each side -> 27.60 um total
    elif magnification == 20:
        if k == 1:
            n_roi_cam = n_pixels  # full 44.16 um FOV
            pad_cam = 32  # +5.52 um each side -> 55.20 um total
        else:
            n_roi_cam = min(n_pixels, 128)  # 22.08 um central ROI
            pad_cam = 32  # +5.52 um each side -> 33.12 um total
    else:  # 5x
        n_roi_cam = min(n_pixels, 48)  # 33.12 um central ROI around 5 um sphere
        pad_cam = 16  # +11.04 um each side -> 55.20 um total

    return k, n_roi_cam, pad_cam, dx_sim


def kohler_disk_offsets(
    na_objective: float,
    coherence_ratio: float = DEFAULT_COHERENCE_RATIO,
    r2_max: int = DEFAULT_CONDENSER_R2_MAX,
) -> list[tuple[float, float, float]]:
    """Dense uniform disk quadrature (weight, sx_na, sy_na) for Kohler condenser.

    - r2_max = 12 -> 37 points (default)
    - r2_max = 20 -> 69 points
    - r2_max = 37 -> 121 points
    """
    r_max_int = int(math.floor(math.sqrt(r2_max)))
    pts = [
        (i, j)
        for i in range(-r_max_int, r_max_int + 1)
        for j in range(-r_max_int, r_max_int + 1)
        if i * i + j * j <= r2_max
    ]
    r_norm = math.sqrt(max(i * i + j * j for i, j in pts)) if len(pts) > 1 else 1.0
    na_c = coherence_ratio * na_objective
    weight = 1.0 / float(len(pts))
    return [(weight, (i / r_norm) * na_c, (j / r_norm) * na_c) for i, j in pts]


def _kohler_c4v_orbits(
    na_objective: float,
    coherence_ratio: float = DEFAULT_COHERENCE_RATIO,
    r2_max: int = DEFAULT_CONDENSER_R2_MAX,
) -> list[tuple[str, float, float, float]]:
    """Group the C_4v-symmetric condenser disk into unique irreducible orbits."""
    r_max_int = int(math.floor(math.sqrt(r2_max)))
    all_pts = [
        (i, j)
        for i in range(-r_max_int, r_max_int + 1)
        for j in range(-r_max_int, r_max_int + 1)
        if i * i + j * j <= r2_max
    ]
    r_norm = math.sqrt(max(i * i + j * j for i, j in all_pts)) if len(all_pts) > 1 else 1.0
    na_c = coherence_ratio * na_objective
    n_total = float(len(all_pts))

    orbits: list[tuple[str, float, float, float]] = []
    for i in range(0, r_max_int + 1):
        for j in range(0, i + 1):
            if i * i + j * j > r2_max:
                continue
            sx = (i / r_norm) * na_c
            sy = (j / r_norm) * na_c
            if i == 0 and j == 0:
                orbits.append(("origin", 1.0 / n_total, sx, sy))
            elif j == 0 or i == j:
                orbits.append(("rot4", 4.0 / n_total, sx, sy))
            else:
                orbits.append(("d4", 8.0 / n_total, sx, sy))
    return orbits


def _symmetrize_orbit(img: np.ndarray, kind: str) -> np.ndarray:
    """Average an orbit's intensity over its C_4v symmetry group."""
    if kind == "origin":
        return img
    if kind == "rot4":
        return 0.25 * (img + np.rot90(img, 1) + np.rot90(img, 2) + np.rot90(img, 3))
    s4 = img + np.rot90(img, 1) + np.rot90(img, 2) + np.rot90(img, 3)
    t = img.T
    s4_t = t + np.rot90(t, 1) + np.rot90(t, 2) + np.rot90(t, 3)
    return 0.125 * (s4 + s4_t)


def image_monochromatic_field(
    obj_transmission: np.ndarray,
    dx_um: float,
    wavelength_nm: float,
    na: float,
    defocus_um: float,
    n_medium: float = WATER_REFRACTIVE_INDEX,
    particle_diameter_um: float = PARTICLE_DIAMETER_UM,
    coherence_ratio: float = DEFAULT_COHERENCE_RATIO,
    condenser_r2_max: int = DEFAULT_CONDENSER_R2_MAX,
    symmetric_object: bool = False,
    apply_excess_blur: bool = True,
) -> tuple[np.ndarray, float, float]:
    """Compute 2D bright-field intensity for one wavelength channel in complex128.

    Uses partially coherent Abbe integration over a dense Kohler condenser disk
    (>= 37 points by default) with the non-paraxial angular-spectrum defocus
    propagator. Coherent phase defocus is capped at R_coc_cap = 0.30 * L_sim
    to avoid FFT phase wrap-around; excess macroscopic defocus is returned as
    ``r_coc_extra`` (and applied via ``apply_macroscopic_defocus`` if requested).
    """
    ny, nx = obj_transmission.shape
    span_um = nx * dx_um
    lam_um = wavelength_nm * 1e-3

    fx = np.fft.fftfreq(nx, d=dx_um)
    fy = np.fft.fftfreq(ny, d=dx_um)
    FX, FY = np.meshgrid(fx, fy)

    tan_theta = na / math.sqrt(max(n_medium * n_medium - na * na, 1e-6))
    r_coc = abs(defocus_um) * tan_theta
    r_coc_cap = 0.30 * span_um

    if r_coc <= r_coc_cap:
        dz_wave = defocus_um
        r_coc_extra = 0.0
    else:
        dz_wave = math.copysign(r_coc_cap / tan_theta, defocus_um)
        r_coc_extra = math.sqrt(max(0.0, r_coc * r_coc - r_coc_cap * r_coc_cap))

    obj_fft = np.fft.fft2(np.asarray(obj_transmission, dtype=np.complex128))
    intensity = np.zeros((ny, nx), dtype=np.float64)
    na2 = na * na
    nm2 = n_medium * n_medium
    k_dz = (2.0 * np.pi / lam_um) * dz_wave

    if symmetric_object:
        for kind, weight, sx_na, sy_na in _kohler_c4v_orbits(na, coherence_ratio, condenser_r2_max):
            ux = lam_um * FX + sx_na
            uy = lam_um * FY + sy_na
            u2 = ux * ux + uy * uy
            pupil = u2 <= na2
            H = np.zeros_like(u2, dtype=np.complex128)
            if abs(k_dz) < 1e-15:
                H[pupil] = 1.0
            else:
                kz_diff = np.sqrt(np.maximum(0.0, nm2 - u2[pupil])) - n_medium
                H[pupil] = np.exp(1j * k_dz * kz_diff)
            img_field = np.fft.ifft2(obj_fft * H)
            raw_i = img_field.real * img_field.real + img_field.imag * img_field.imag
            intensity += weight * _symmetrize_orbit(raw_i, kind)
    else:
        for weight, sx_na, sy_na in kohler_disk_offsets(na, coherence_ratio, condenser_r2_max):
            ux = lam_um * FX + sx_na
            uy = lam_um * FY + sy_na
            u2 = ux * ux + uy * uy
            pupil = u2 <= na2
            H = np.zeros_like(u2, dtype=np.complex128)
            if abs(k_dz) < 1e-15:
                H[pupil] = 1.0
            else:
                kz_diff = np.sqrt(np.maximum(0.0, nm2 - u2[pupil])) - n_medium
                H[pupil] = np.exp(1j * k_dz * kz_diff)
            img_field = np.fft.ifft2(obj_fft * H)
            intensity += weight * (img_field.real * img_field.real + img_field.imag * img_field.imag)

    if apply_excess_blur and r_coc_extra > 0.0:
        intensity = apply_macroscopic_defocus(
            intensity=intensity,
            dx_um=dx_um,
            r_coc=r_coc,
            r_coc_cap=r_coc_cap,
            r_coc_extra=r_coc_extra,
            particle_diameter_um=particle_diameter_um,
        )

    return np.maximum(intensity, 0.0), r_coc_cap, r_coc_extra


def apply_macroscopic_defocus(
    intensity: np.ndarray,
    dx_um: float,
    r_coc: float,
    r_coc_cap: float,
    r_coc_extra: float,
    particle_diameter_um: float = PARTICLE_DIAMETER_UM,
) -> np.ndarray:
    """Apply variance-matched Gaussian geometric blur + heuristic FOV-loss dilution.

    1. Convolves the capped wave-optics intensity with a Gaussian OTF whose
       spatial standard deviation sigma_blur = r_coc_extra / 2 matches the
       second moment (variance = R^2 / 4) of a uniform geometric blur disk.
    2. Applies the heuristic attenuation factor (r_coc_cap^2 + a^2)/(r_coc^2 + a^2)
       to emulate the spread of the particle's light deficit outside the finite
       camera field of view when R_coc >> FOV (this is a heuristic model, not
       an exact flux-conserving diffraction propagator).
    """
    if r_coc_extra <= 0.0:
        return intensity
    ny, nx = intensity.shape
    fx = np.fft.fftfreq(nx, d=dx_um)
    fy = np.fft.fftfreq(ny, d=dx_um)
    FX, FY = np.meshgrid(fx, fy)
    fr2 = FX * FX + FY * FY
    sigma_blur = 0.5 * r_coc_extra
    otf_extra = np.exp(-2.0 * (np.pi * sigma_blur) ** 2 * fr2)
    blurred = np.fft.ifft2(np.fft.fft2(intensity) * otf_extra).real
    a_um = 0.5 * particle_diameter_um
    dilution = (r_coc_cap**2 + a_um**2) / (r_coc**2 + a_um**2)
    return np.maximum(1.0 + dilution * (blurred - 1.0), 0.0)
