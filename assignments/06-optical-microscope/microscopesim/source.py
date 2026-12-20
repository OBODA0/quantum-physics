"""Halogen white-light source spectrum and CIE 1931 -> sRGB colorimetry.

Models a tungsten-halogen microscope illuminator as an ideal Planck blackbody
radiator at T = 3200 K (ignoring tungsten's mild wavelength-dependent emissivity
as a gray body and optional external color-balancing filters). Multi-wavelength
camera irradiance stacks are converted into:
1. Photopic-weighted relative luminance using Planck(lambda, T) * CIE y_bar(lambda)
   weights (used for quantitative contrast and extinction metrics).
2. Partially white-balanced sRGB images via the CIE 1931 2-degree color-matching
   functions (Wyman et al., 2013) and the IEC 61966-2-1 linear-XYZ-to-sRGB matrix.

Note: ``warm_tint_strength = 0.28`` and ``background_level = 0.88`` are display
rendering choices for a comfortable warm bright-field background, not physical
radiometric quantities.
"""

from __future__ import annotations

import numpy as np

# Physical constants (CODATA 2018 / SI exact definitions)
H_PLANCK = 6.62607015e-34  # J s
C_LIGHT = 2.99792458e8  # m / s
K_BOLTZMANN = 1.380649e-23  # J / K

HALOGEN_TEMP_K = 3200.0  # Nominal tungsten-halogen microscope filament temperature
DEFAULT_WAVELENGTHS_NM = np.array(
    [435.0, 475.0, 515.0, 550.0, 585.0, 620.0, 660.0], dtype=float
)

# Display rendering choices (explicitly not physical lamp constants)
DEFAULT_WARM_TINT_STRENGTH = 0.28
DEFAULT_BACKGROUND_LEVEL = 0.88

# IEC 61966-2-1 linear XYZ -> linear sRGB matrix (D65 reference white)
XYZ_TO_SRGB_MATRIX = np.array(
    [
        [3.2406, -1.5372, -0.4986],
        [-0.9689, 1.8758, 0.0415],
        [0.0557, -0.2040, 1.0570],
    ],
    dtype=float,
)


def planck_spectral_radiance(
    wavelength_nm: np.ndarray | float,
    temperature_k: float = HALOGEN_TEMP_K,
) -> np.ndarray:
    """Spectral radiance B(lambda, T) in W sr^-1 m^-3 for a blackbody radiator."""
    lam_m = np.asarray(wavelength_nm, dtype=float) * 1e-9
    exponent = (H_PLANCK * C_LIGHT) / (lam_m * K_BOLTZMANN * temperature_k)
    exponent = np.clip(exponent, 1e-12, 700.0)
    radiance = (2.0 * H_PLANCK * C_LIGHT**2) / (lam_m**5 * np.expm1(exponent))
    return radiance


def cie1931_cmf(wavelength_nm: np.ndarray | float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Piecewise-Gaussian analytical fit to CIE 1931 2-deg color matching functions.

    Reference: C. Wyman, P.-P. Sloan, and P. Shirley, "Simple Analytic
    Approximations to the CIE XYZ Color Matching Functions," JCGT 2(2), 2013.
    """
    lam = np.asarray(wavelength_nm, dtype=float)

    t1 = (lam - 442.0) * np.where(lam < 442.0, 0.0624, 0.0374)
    t2 = (lam - 599.8) * np.where(lam < 599.8, 0.0264, 0.0323)
    t3 = (lam - 501.1) * np.where(lam < 501.1, 0.0490, 0.0382)
    x_bar = (
        0.362 * np.exp(-0.5 * t1 * t1)
        + 1.056 * np.exp(-0.5 * t2 * t2)
        - 0.065 * np.exp(-0.5 * t3 * t3)
    )

    u1 = (lam - 568.8) * np.where(lam < 568.8, 0.0213, 0.0247)
    u2 = (lam - 530.9) * np.where(lam < 530.9, 0.0613, 0.0322)
    y_bar = 0.821 * np.exp(-0.5 * u1 * u1) + 0.286 * np.exp(-0.5 * u2 * u2)

    v1 = (lam - 437.0) * np.where(lam < 437.0, 0.0845, 0.0278)
    v2 = (lam - 459.0) * np.where(lam < 459.0, 0.0385, 0.0725)
    z_bar = 1.217 * np.exp(-0.5 * v1 * v1) + 0.681 * np.exp(-0.5 * v2 * v2)

    return x_bar, y_bar, z_bar


def photopic_luminance_weights(
    wavelengths_nm: np.ndarray = DEFAULT_WAVELENGTHS_NM,
    temperature_k: float = HALOGEN_TEMP_K,
) -> np.ndarray:
    """Normalized Planck(lambda, T) * CIE y_bar(lambda) spectral luminance weights.

    Summing ``intensity_stack * weights[:, None, None]`` produces the photopic
    bright-field luminance (background = 1.0) consistent with the CIE 1931 Y
    tristimulus channel used for RGB color rendering.
    """
    lam = np.asarray(wavelengths_nm, dtype=float)
    spd = planck_spectral_radiance(lam, temperature_k)
    _, y_bar, _ = cie1931_cmf(lam)
    raw = np.maximum(0.0, spd * y_bar)
    total = float(np.sum(raw))
    if total <= 0.0:
        return np.full_like(lam, 1.0 / len(lam))
    return raw / total


def halogen_rgb_weights(
    wavelengths_nm: np.ndarray = DEFAULT_WAVELENGTHS_NM,
    temperature_k: float = HALOGEN_TEMP_K,
    warm_tint_strength: float = DEFAULT_WARM_TINT_STRENGTH,
    background_level: float = DEFAULT_BACKGROUND_LEVEL,
) -> np.ndarray:
    """Compute per-wavelength linear-sRGB weights for halogen white light.

    ``warm_tint_strength`` (default 0.28) and ``background_level`` (default 0.88)
    are display rendering choices interpolating between neutral D65 white
    balance (0.0) and unbalanced 3200 K blackbody chromaticity (1.0).
    """
    lam = np.asarray(wavelengths_nm, dtype=float)
    spd = planck_spectral_radiance(lam, temperature_k)
    spd = spd / np.sum(spd)

    x_bar, y_bar, z_bar = cie1931_cmf(lam)
    xyz_per_band = np.stack([x_bar, y_bar, z_bar], axis=-1) * spd[:, None]
    rgb_per_band = np.clip(xyz_per_band @ XYZ_TO_SRGB_MATRIX.T, 0.0, None)

    raw_totals = np.sum(rgb_per_band, axis=0)
    raw_totals = np.where(raw_totals > 0, raw_totals, 1.0)
    raw_chroma = raw_totals / np.max(raw_totals)

    target_bg = background_level * (
        (1.0 - warm_tint_strength) * np.ones(3) + warm_tint_strength * raw_chroma
    )

    scale = target_bg / raw_totals
    return rgb_per_band * scale[None, :]


def linear_to_srgb(rgb_linear: np.ndarray) -> np.ndarray:
    """Apply IEC 61966-2-1 sRGB gamma encoding to linear RGB in [0, 1]."""
    lin = np.clip(rgb_linear, 0.0, 1.0)
    return np.where(
        lin <= 0.0031308,
        12.92 * lin,
        1.055 * np.power(np.maximum(lin, 1e-12), 1.0 / 2.4) - 0.055,
    )


def spectral_stack_to_srgb(
    intensity_stack: np.ndarray,
    wavelengths_nm: np.ndarray = DEFAULT_WAVELENGTHS_NM,
    temperature_k: float = HALOGEN_TEMP_K,
    warm_tint_strength: float = DEFAULT_WARM_TINT_STRENGTH,
    background_level: float = DEFAULT_BACKGROUND_LEVEL,
) -> np.ndarray:
    """Convert a spectral intensity stack (N_lam, H, W) to an sRGB image (H, W, 3)."""
    weights = halogen_rgb_weights(
        wavelengths_nm=wavelengths_nm,
        temperature_k=temperature_k,
        warm_tint_strength=warm_tint_strength,
        background_level=background_level,
    )
    rgb_linear = np.tensordot(intensity_stack, weights, axes=([0], [0]))
    return linear_to_srgb(rgb_linear)
