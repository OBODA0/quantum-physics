"""High-level optical microscope simulation orchestrator and image metrics."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .optics import (
    CAMERA_PIXELS,
    DISTANCE_MAX_CM,
    DISTANCE_MIN_CM,
    REFERENCE_WAVELENGTH_NM,
    SUPPORTED_MAGNIFICATIONS,
    SUPPORTED_NAS,
    WORKING_DISTANCE_CM,
    abbe_resolution_um,
    circle_of_confusion_radius_um,
    collection_half_angle_deg,
    depth_of_field_um,
    field_of_view_um,
    image_monochromatic_field,
    object_pixel_size_um,
    rayleigh_resolution_um,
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
        if self.particle_diameter_um <= 0.0:
            raise ValueError("particle_diameter_um must be positive")


@dataclass(frozen=True)
class MicroscopeResult:
    """Full output of a simulated bright-field microscope camera frame."""

    inputs: MicroscopeInputs
    rgb_image: np.ndarray  # (H, W, 3) float in [0, 1] sRGB
    luminance: np.ndarray  # (H, W) relative bright-field luminance (background ~ 1.0)
    x_um: np.ndarray  # (W,) 1D object-plane coordinate axis in um
    y_um: np.ndarray  # (H,) 1D object-plane coordinate axis in um
    center_profile: np.ndarray  # (W,) horizontal luminance profile through particle center
    fov_um: float
    pixel_size_um: float
    working_distance_cm: float
    defocus_um: float
    abbe_limit_um: float
    rayleigh_limit_um: float
    dof_um: float
    half_angle_deg: float
    coc_radius_um: float
    michelson_contrast: float
    weber_dark_contrast: float
    extinction_cross_section_um2: float
    focus_sharpness: float
    max_phase_rad_550nm: float


def simulate_microscope(
    inputs: MicroscopeInputs,
    n_pixels: int = CAMERA_PIXELS,
    wavelengths_nm: np.ndarray = DEFAULT_WAVELENGTHS_NM,
) -> MicroscopeResult:
    """Run the full polychromatic Fourier-optics bright-field microscope simulation."""
    fov = field_of_view_um(inputs.magnification)
    dx = object_pixel_size_um(inputs.magnification, n_pixels=n_pixels)

    coords = (np.arange(n_pixels) - 0.5 * (n_pixels - 1)) * dx
    X, Y = np.meshgrid(coords, coords)

    wd_cm = WORKING_DISTANCE_CM[inputs.magnification]
    defocus_um = (inputs.distance_cm - wd_cm) * 1e4  # 1 cm = 10,000 um

    stack = np.empty((len(wavelengths_nm), n_pixels, n_pixels), dtype=float)
    for idx, lam_nm in enumerate(wavelengths_nm):
        obj_t = dielectric_sphere_transmission(
            X,
            Y,
            wavelength_nm=float(lam_nm),
            n_particle=inputs.refractive_index,
            diameter_um=inputs.particle_diameter_um,
            n_medium=inputs.medium_index,
            supersample=2,
        )
        stack[idx] = image_monochromatic_field(
            obj_t,
            dx_um=dx,
            wavelength_nm=float(lam_nm),
            na=inputs.na,
            defocus_um=defocus_um,
            n_medium=inputs.medium_index,
            particle_diameter_um=inputs.particle_diameter_um,
        )

    if inputs.add_shot_noise:
        rng = np.random.default_rng(inputs.seed)
        # Higher NA collects more photons (proportional to NA^2)
        photons_bg = 12000.0 * (inputs.na / 0.50) ** 2
        stack = rng.poisson(np.clip(stack, 0.0, None) * photons_bg) / photons_bg

    rgb = spectral_stack_to_srgb(
        stack,
        wavelengths_nm=wavelengths_nm,
        temperature_k=inputs.lamp_temp_k,
    )

    # Relative luminance normalized to background = 1.0 (green/photopic channel weights)
    luminance = np.mean(stack, axis=0)
    center_row = n_pixels // 2
    profile = luminance[center_row, :]

    # Quantitative image metrics
    bg_val = float(np.median(luminance[0:8, 0:8]))
    i_min = float(np.min(luminance))
    i_max = float(np.max(luminance))
    denom = i_max + i_min
    michelson = (i_max - i_min) / denom if denom > 1e-12 else 0.0
    weber_dark = max(0.0, (bg_val - i_min) / bg_val) if bg_val > 1e-12 else 0.0
    # Apparent bright-field extinction cross-section (flux lost outside objective NA)
    extinction_um2 = float(np.sum(np.maximum(0.0, bg_val - luminance)) * (dx * dx))

    # Tenengrad focus sharpness metric (mean squared gradient magnitude)
    gy, gx = np.gradient(luminance, dx)
    focus_sharpness = float(np.sqrt(np.mean(gx * gx + gy * gy)))

    # Maximum center optical phase delay at 550 nm
    max_phase = (
        (2.0 * np.pi / (REFERENCE_WAVELENGTH_NM * 1e-3))
        * (inputs.refractive_index - inputs.medium_index)
        * inputs.particle_diameter_um
    )

    return MicroscopeResult(
        inputs=inputs,
        rgb_image=rgb,
        luminance=luminance,
        x_um=coords,
        y_um=coords,
        center_profile=profile,
        fov_um=fov,
        pixel_size_um=dx,
        working_distance_cm=wd_cm,
        defocus_um=defocus_um,
        abbe_limit_um=abbe_resolution_um(inputs.na),
        rayleigh_limit_um=rayleigh_resolution_um(inputs.na),
        dof_um=depth_of_field_um(inputs.na, n_medium=inputs.medium_index),
        half_angle_deg=collection_half_angle_deg(inputs.na, n_medium=inputs.medium_index),
        coc_radius_um=circle_of_confusion_radius_um(defocus_um, inputs.na, inputs.medium_index),
        michelson_contrast=michelson,
        weber_dark_contrast=weber_dark,
        extinction_cross_section_um2=extinction_um2,
        focus_sharpness=focus_sharpness,
        max_phase_rad_550nm=max_phase,
    )
