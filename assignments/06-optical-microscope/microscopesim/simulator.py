"""High-level optical microscope simulation orchestrator, caching, and metrics."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import math

import numpy as np

from .optics import (
    CAMERA_PIXELS,
    DEFAULT_COHERENCE_RATIO,
    DEFAULT_CONDENSER_R2_MAX,
    DISTANCE_MAX_CM,
    DISTANCE_MIN_CM,
    REFERENCE_WAVELENGTH_NM,
    SUPPORTED_MAGNIFICATIONS,
    SUPPORTED_NAS,
    WORKING_DISTANCE_CM,
    abbe_resolution_um,
    apply_macroscopic_defocus,
    camera_nyquist_resolution_um,
    circle_of_confusion_radius_um,
    collection_half_angle_deg,
    depth_of_field_um,
    effective_abbe_resolution_um,
    field_of_view_um,
    image_monochromatic_field,
    kohler_disk_offsets,
    nonparaxial_depth_of_field_um,
    object_pixel_size_um,
    paraxial_ball_lens_bfl_um,
    paraxial_ball_lens_efl_um,
    rayleigh_resolution_um,
    resolution_regime,
    simulation_grid_geometry,
    thin_lens_ball_focus_um,
)
from .sample import (
    PARTICLE_DIAMETER_UM,
    REFRACTIVE_INDEX_MAX,
    REFRACTIVE_INDEX_MIN,
    WATER_REFRACTIVE_INDEX,
    dielectric_sphere_transmission,
)
from .source import (
    DEFAULT_WAVELENGTHS_NM,
    HALOGEN_TEMP_K,
    photopic_luminance_weights,
    spectral_stack_to_srgb,
)


@dataclass(frozen=True)
class MicroscopeInputs:
    """Validated user inputs matching the Assignment 6 whiteboard specification."""

    magnification: int = 40
    na: float = 1.00
    distance_cm: float = 0.50
    refractive_index: float = 1.59
    particle_diameter_um: float = PARTICLE_DIAMETER_UM
    medium_index: float = WATER_REFRACTIVE_INDEX
    lamp_temp_k: float = HALOGEN_TEMP_K
    coherence_ratio: float = DEFAULT_COHERENCE_RATIO
    add_shot_noise: bool = False
    seed: int = 42

    def __post_init__(self) -> None:
        if self.magnification not in SUPPORTED_MAGNIFICATIONS:
            raise ValueError(
                f"magnification must be one of {SUPPORTED_MAGNIFICATIONS}, got {self.magnification}"
            )
        if not any(abs(self.na - valid) < 1e-9 for valid in SUPPORTED_NAS):
            raise ValueError(f"na must be one of {SUPPORTED_NAS}, got {self.na}")
        if not (DISTANCE_MIN_CM <= self.distance_cm <= DISTANCE_MAX_CM):
            raise ValueError(
                f"distance_cm must be in [{DISTANCE_MIN_CM}, {DISTANCE_MAX_CM}], got {self.distance_cm}"
            )
        if not (REFRACTIVE_INDEX_MIN - 1e-9 <= self.refractive_index <= REFRACTIVE_INDEX_MAX + 1e-9):
            raise ValueError(
                f"refractive_index must be in [{REFRACTIVE_INDEX_MIN}, {REFRACTIVE_INDEX_MAX}], "
                f"got {self.refractive_index}"
            )
        if not (0.0 < self.coherence_ratio <= 1.0 + 1e-9):
            raise ValueError(
                f"coherence_ratio must be in (0, 1], got {self.coherence_ratio}"
            )
        if self.particle_diameter_um <= 0.0:
            raise ValueError("particle_diameter_um must be positive")


@dataclass(frozen=True)
class MicroscopeResult:
    """Full output of a simulated bright-field microscope camera frame."""

    inputs: MicroscopeInputs
    rgb_image: np.ndarray  # (H, W, 3) float in [0, 1] sRGB
    luminance: np.ndarray  # (H, W) Planck * CIE y_bar photopic luminance (background = 1.0)
    x_um: np.ndarray  # (W,) 1D object-plane camera coordinate axis in um
    y_um: np.ndarray  # (H,) 1D object-plane camera coordinate axis in um
    center_profile: np.ndarray  # (W,) horizontal luminance profile through particle center
    fov_um: float
    pixel_size_um: float
    camera_nyquist_um: float
    sim_grid_dx_um: float
    oversample_k: int
    condenser_points: int
    working_distance_cm: float
    defocus_um: float
    abbe_limit_um: float  # Matched condenser (sigma = 1): lambda / (2 * NA)
    effective_abbe_limit_um: float  # Partial coherence: lambda / (NA_o + NA_c)
    rayleigh_limit_um: float  # Self-luminous point source: 0.61 * lambda / NA
    resolution_regime: str  # "Camera-limited" or "Optics-limited"
    dof_um: float  # Paraxial: lambda * n_m / NA^2
    nonparaxial_dof_um: float  # Non-paraxial: lambda / (2 * (n_m - sqrt(n_m^2 - NA^2)))
    half_angle_deg: float
    coc_radius_um: float
    ball_focus_um: float  # Thin-phase-screen paraxial focus: n_m * R / (2 * (n_p - n_m))
    paraxial_ball_efl_um: float  # Thick-sphere paraxial EFL: n_p * R / (2 * (n_p - n_m))
    paraxial_ball_bfl_um: float  # Thick-sphere paraxial BFL: f_EFL - R
    i_min: float
    i_max: float
    center_intensity: float
    michelson_contrast: float
    weber_dark_contrast: float
    extinction_cross_section_um2: float
    extinction_efficiency_q: float  # Q = sigma_ext / (pi * a^2)
    focus_sharpness: float
    max_phase_rad_550nm: float


@lru_cache(maxsize=256)
def _cached_sphere_transmission(
    n_sim: int,
    dx_sim_um: float,
    wavelength_nm: float,
    n_particle: float,
    diameter_um: float,
    n_medium: float,
) -> np.ndarray:
    """Cache the oversampled complex sphere transmission on the padded grid."""
    coords = (np.arange(n_sim) - 0.5 * (n_sim - 1)) * dx_sim_um
    X, Y = np.meshgrid(coords, coords)
    return dielectric_sphere_transmission(
        X,
        Y,
        wavelength_nm=wavelength_nm,
        n_particle=n_particle,
        diameter_um=diameter_um,
        n_medium=n_medium,
        supersample=4,
    )


@lru_cache(maxsize=64)
def _cached_wave_camera_stack(
    magnification: int,
    na: float,
    dz_wave_um: float,
    refractive_index: float,
    particle_diameter_um: float,
    medium_index: float,
    coherence_ratio: float,
    n_pixels: int,
    wavelengths_tuple: tuple[float, ...],
    refine_factor: int,
    condenser_r2_max: int,
) -> tuple[np.ndarray, float, int, float]:
    """Compute and cache the oversampled, pixel-integrated wave-optics stack at dz_wave."""
    wavelengths_nm = np.array(wavelengths_tuple, dtype=float)
    k, n_roi_cam, pad_cam, dx_sim = simulation_grid_geometry(
        magnification=magnification,
        na=na,
        n_pixels=n_pixels,
        min_wavelength_nm=float(np.min(wavelengths_nm)),
        refine_factor=refine_factor,
    )
    n_sim = (n_roi_cam + 2 * pad_cam) * k
    stack = np.ones((len(wavelengths_nm), n_pixels, n_pixels), dtype=float)

    pad_sub = pad_cam * k
    roi_sub = n_roi_cam * k
    cam_start = (n_pixels - n_roi_cam) // 2
    cam_end = cam_start + n_roi_cam
    r_coc_cap_out = 0.0

    for idx, lam_nm in enumerate(wavelengths_nm):
        obj_t = _cached_sphere_transmission(
            n_sim=n_sim,
            dx_sim_um=dx_sim,
            wavelength_nm=float(lam_nm),
            n_particle=round(refractive_index, 6),
            diameter_um=particle_diameter_um,
            n_medium=medium_index,
        )
        i_sub, r_coc_cap_out, _ = image_monochromatic_field(
            obj_t,
            dx_um=dx_sim,
            wavelength_nm=float(lam_nm),
            na=na,
            defocus_um=dz_wave_um,
            n_medium=medium_index,
            particle_diameter_um=particle_diameter_um,
            coherence_ratio=coherence_ratio,
            condenser_r2_max=condenser_r2_max,
            symmetric_object=True,
            apply_excess_blur=False,
        )
        i_roi_sub = i_sub[pad_sub : pad_sub + roi_sub, pad_sub : pad_sub + roi_sub]
        if k > 1:
            i_roi_cam = i_roi_sub.reshape(n_roi_cam, k, n_roi_cam, k).mean(axis=(1, 3))
        else:
            i_roi_cam = i_roi_sub

        frame = np.ones((n_pixels, n_pixels), dtype=float)
        frame[cam_start:cam_end, cam_start:cam_end] = i_roi_cam
        stack[idx] = frame

    return stack, dx_sim, k, r_coc_cap_out


@lru_cache(maxsize=128)
def _simulate_cached(
    magnification: int,
    na: float,
    distance_cm: float,
    refractive_index: float,
    particle_diameter_um: float,
    medium_index: float,
    lamp_temp_k: float,
    coherence_ratio: float,
    add_shot_noise: bool,
    seed: int,
    n_pixels: int,
    wavelengths_tuple: tuple[float, ...],
    refine_factor: int,
    condenser_r2_max: int,
) -> MicroscopeResult:
    inputs = MicroscopeInputs(
        magnification=magnification,
        na=na,
        distance_cm=distance_cm,
        refractive_index=refractive_index,
        particle_diameter_um=particle_diameter_um,
        medium_index=medium_index,
        lamp_temp_k=lamp_temp_k,
        coherence_ratio=coherence_ratio,
        add_shot_noise=add_shot_noise,
        seed=seed,
    )
    wavelengths_nm = np.array(wavelengths_tuple, dtype=float)
    fov = field_of_view_um(magnification)
    dx_cam = object_pixel_size_um(magnification, n_pixels=n_pixels)
    cam_coords = (np.arange(n_pixels) - 0.5 * (n_pixels - 1)) * dx_cam

    k_geom, n_roi_cam, pad_cam, dx_sim_geom = simulation_grid_geometry(
        magnification=magnification,
        na=na,
        n_pixels=n_pixels,
        min_wavelength_nm=float(np.min(wavelengths_nm)),
        refine_factor=refine_factor,
    )
    span_um = (n_roi_cam + 2 * pad_cam) * k_geom * dx_sim_geom

    wd_cm = WORKING_DISTANCE_CM[magnification]
    defocus_um = (distance_cm - wd_cm) * 1e4  # 1 cm = 10,000 um
    r_coc = circle_of_confusion_radius_um(defocus_um, na, medium_index)
    tan_theta = na / math.sqrt(max(medium_index * medium_index - na * na, 1e-6))
    r_coc_cap = 0.30 * span_um

    if r_coc <= r_coc_cap:
        dz_wave = round(defocus_um, 6)
        r_coc_extra = 0.0
    else:
        dz_wave = round(float(math.copysign(r_coc_cap / tan_theta, defocus_um)), 6)
        r_coc_extra = math.sqrt(max(0.0, r_coc * r_coc - r_coc_cap * r_coc_cap))

    n_cond = len(kohler_disk_offsets(na, coherence_ratio=coherence_ratio, r2_max=condenser_r2_max))
    base_stack, dx_sim, k, r_coc_cap = _cached_wave_camera_stack(
        magnification=magnification,
        na=na,
        dz_wave_um=dz_wave,
        refractive_index=refractive_index,
        particle_diameter_um=particle_diameter_um,
        medium_index=medium_index,
        coherence_ratio=coherence_ratio,
        n_pixels=n_pixels,
        wavelengths_tuple=wavelengths_tuple,
        refine_factor=refine_factor,
        condenser_r2_max=condenser_r2_max,
    )
    stack = base_stack.copy()

    if r_coc_extra > 0.0:
        for idx in range(len(wavelengths_nm)):
            stack[idx] = apply_macroscopic_defocus(
                intensity=stack[idx],
                dx_um=dx_cam,
                r_coc=r_coc,
                r_coc_cap=r_coc_cap,
                r_coc_extra=r_coc_extra,
                particle_diameter_um=particle_diameter_um,
            )

    if add_shot_noise:
        rng = np.random.default_rng(seed)
        # Assumption: background photon count scales with collection solid angle (~NA^2),
        # normalized to 12,000 photoelectrons/pixel at NA = 0.50 (no read noise or QE curve).
        photons_bg = 12000.0 * (na / 0.50) ** 2
        stack = rng.poisson(np.clip(stack, 0.0, None) * photons_bg) / photons_bg

    rgb = spectral_stack_to_srgb(
        stack,
        wavelengths_nm=wavelengths_nm,
        temperature_k=lamp_temp_k,
    )

    # Photopic-weighted luminance: Planck(lambda, T) * CIE y_bar(lambda) weights
    # (consistent with the CIE 1931 Y channel used for color rendering; background = 1.0).
    lum_weights = photopic_luminance_weights(wavelengths_nm, lamp_temp_k)
    luminance = np.tensordot(stack, lum_weights, axes=([0], [0]))

    center_idx = n_pixels // 2
    profile = luminance[center_idx, :]
    center_intensity = float(
        0.25
        * (
            luminance[center_idx - 1, center_idx - 1]
            + luminance[center_idx - 1, center_idx]
            + luminance[center_idx, center_idx - 1]
            + luminance[center_idx, center_idx]
        )
    )

    # Incident bright-field illumination is normalized to I_bg = 1.0.
    bg_val = 1.0
    i_min = float(np.min(luminance))
    i_max = float(np.max(luminance))
    denom = i_max + i_min
    michelson = (i_max - i_min) / denom if denom > 1e-12 else 0.0
    weber_dark = max(0.0, (bg_val - i_min) / bg_val)

    # Flux-balanced bright-field extinction cross-section and efficiency Q = sigma_ext / (pi * a^2)
    extinction_um2 = float(np.sum((bg_val - luminance) / bg_val) * (dx_cam * dx_cam))
    geom_area = math.pi * (0.5 * particle_diameter_um) ** 2
    extinction_q = extinction_um2 / geom_area

    # Tenengrad focus sharpness metric (RMS gradient magnitude on camera luminance)
    gy, gx = np.gradient(luminance, dx_cam)
    focus_sharpness = float(np.sqrt(np.mean(gx * gx + gy * gy)))

    max_phase = (
        (2.0 * np.pi / (REFERENCE_WAVELENGTH_NM * 1e-3))
        * (refractive_index - medium_index)
        * particle_diameter_um
    )

    return MicroscopeResult(
        inputs=inputs,
        rgb_image=rgb,
        luminance=luminance,
        x_um=cam_coords,
        y_um=cam_coords,
        center_profile=profile,
        fov_um=fov,
        pixel_size_um=dx_cam,
        camera_nyquist_um=camera_nyquist_resolution_um(magnification, n_pixels=n_pixels),
        sim_grid_dx_um=dx_sim,
        oversample_k=k,
        condenser_points=n_cond,
        working_distance_cm=wd_cm,
        defocus_um=defocus_um,
        abbe_limit_um=abbe_resolution_um(na),
        effective_abbe_limit_um=effective_abbe_resolution_um(na, coherence_ratio=coherence_ratio),
        rayleigh_limit_um=rayleigh_resolution_um(na),
        resolution_regime=resolution_regime(
            magnification, na, coherence_ratio=coherence_ratio, n_pixels=n_pixels
        ),
        dof_um=depth_of_field_um(na, n_medium=medium_index),
        nonparaxial_dof_um=nonparaxial_depth_of_field_um(na, n_medium=medium_index),
        half_angle_deg=collection_half_angle_deg(na, n_medium=medium_index),
        coc_radius_um=r_coc,
        ball_focus_um=thin_lens_ball_focus_um(refractive_index, particle_diameter_um, medium_index),
        paraxial_ball_efl_um=paraxial_ball_lens_efl_um(
            refractive_index, particle_diameter_um, medium_index
        ),
        paraxial_ball_bfl_um=paraxial_ball_lens_bfl_um(
            refractive_index, particle_diameter_um, medium_index
        ),
        i_min=i_min,
        i_max=i_max,
        center_intensity=center_intensity,
        michelson_contrast=michelson,
        weber_dark_contrast=weber_dark,
        extinction_cross_section_um2=extinction_um2,
        extinction_efficiency_q=extinction_q,
        focus_sharpness=focus_sharpness,
        max_phase_rad_550nm=max_phase,
    )


def simulate_microscope(
    inputs: MicroscopeInputs,
    n_pixels: int = CAMERA_PIXELS,
    wavelengths_nm: np.ndarray = DEFAULT_WAVELENGTHS_NM,
    refine_factor: int = 1,
    condenser_r2_max: int = DEFAULT_CONDENSER_R2_MAX,
) -> MicroscopeResult:
    """Run the polychromatic Fourier-optics microscope simulation (with LRU cache)."""
    return _simulate_cached(
        magnification=inputs.magnification,
        na=round(float(inputs.na), 6),
        distance_cm=round(float(inputs.distance_cm), 7),
        refractive_index=round(float(inputs.refractive_index), 6),
        particle_diameter_um=float(inputs.particle_diameter_um),
        medium_index=float(inputs.medium_index),
        lamp_temp_k=float(inputs.lamp_temp_k),
        coherence_ratio=round(float(inputs.coherence_ratio), 6),
        add_shot_noise=bool(inputs.add_shot_noise),
        seed=int(inputs.seed),
        n_pixels=int(n_pixels),
        wavelengths_tuple=tuple(float(w) for w in wavelengths_nm),
        refine_factor=int(refine_factor),
        condenser_r2_max=int(condenser_r2_max),
    )


def clear_simulation_cache() -> None:
    """Clear sphere transmission, wave-optics, and simulation result LRU caches."""
    _cached_sphere_transmission.cache_clear()
    _cached_wave_camera_stack.cache_clear()
    _simulate_cached.cache_clear()
