"""Layer-dependent Raman band parameters for AB-stacked Bernal graphene (1-10L).

Grounded in Ferrari et al. (PRL 2006), Graf et al. (Nano Lett. 2007), H. Wang
et al. (J. Raman Spectrosc. 2009), Malard et al. (Phys. Rep. 2009), and Ferrari
& Basko (Nat. Nanotechnol. 2013). Phenomenological 2D sub-component weights and
widths for N = 2..10 are calibrated to match the monotonic 2D broadening trend
reported in Ferrari (2006), Graf (2007), and Malard (2009), and are explicitly
labeled as model assumptions in the report.
"""

from __future__ import annotations

from dataclasses import dataclass

from .optics import DEFAULT_LASER_NM, laser_energy_ev

# Reference excitation energy at 532 nm (~2.3305 eV)
E_REF_EV = laser_energy_ev(DEFAULT_LASER_NM)

# Experimental dispersion slopes (cm^-1 / eV), Malard et al. (2009) & Ferrari (2013)
DISPERSION_2D_CM1_PER_EV = 100.0
DISPERSION_D_CM1_PER_EV = 50.0
DISPERSION_DP_CM1_PER_EV = 10.0


@dataclass(frozen=True)
class SubPeak:
    """Single Lorentzian/Voigt sub-component of a Raman band."""

    center_cm1: float
    fwhm_cm1: float
    weight: float
    label: str = ""


@dataclass(frozen=True)
class LayerBandModel:
    """Pristine G and 2D band parameters for N-layer AB-stacked graphene."""

    layers: int
    omega_g_cm1: float
    fwhm_g_cm1: float
    g_scale: float
    two_d_components: tuple[SubPeak, ...]
    target_i2d_ig: float


def pristine_g_position_cm1(layers: int) -> float:
    """G-band center frequency (cm^-1) for N-layer graphene.

    Uses the relation from H. Wang et al., J. Raman Spectrosc. 40, 1791 (2009)
    (doi:10.1002/jrs.2321), a theoretical calculation compared with experiment:
        omega_G(N) = 1581.6 + 11.0 / (1 + N^1.6)
    Yields 1587.10 cm^-1 (1L), 1584.33 cm^-1 (2L), and converges toward
    bulk graphite (~1581.87 cm^-1 at 10L).
    """
    return 1581.6 + 11.0 / (1.0 + float(layers) ** 1.6)


def pristine_g_fwhm_cm1(layers: int) -> float:
    """Pristine G-band FWHM (cm^-1), narrowing slightly from 1L to graphite."""
    return 13.8 + 1.7 / float(layers)


def pristine_g_scale(layers: int) -> float:
    """Relative G-band peak height scaling with layer count N (1-10L).

    Phenomenological saturation curve representing optical interference
    enhancement of the G peak across 1-10 layers on a SiO2/Si substrate.
    """
    n = float(layers)
    return 1.0 + 0.58 * (n - 1.0) / (1.0 + 0.14 * (n - 1.0))


def pristine_i2d_ig_ratio(layers: int) -> float:
    """Target pristine peak-height ratio I_2D / I_G vs. layer count N.

    1L: ~2.60 (monolayer signature > 2)
    2L: ~1.15 (bilayer)
    3L: ~0.78 (trilayer)
    4L..10L: decays smoothly toward bulk HOPG graphite (~0.42 at 10L).
    """
    table = {
        1: 2.60,
        2: 1.15,
        3: 0.78,
        4: 0.64,
        5: 0.56,
        6: 0.51,
        7: 0.48,
        8: 0.45,
        9: 0.43,
        10: 0.42,
    }
    return table[layers]


def pristine_2d_components(
    layers: int,
    laser_nm: float = DEFAULT_LASER_NM,
) -> tuple[SubPeak, ...]:
    """Return 2D-band Lorentzian sub-components for N-layer AB graphene.

    Calibrated so overall 2D FWHM increases monotonically across 1L -> 10L:
      1L: ~26 cm^-1 (single sharp Lorentzian)
      2L: ~52 cm^-1 (4 Bernal sub-peaks per Ferrari et al. 2006; Graf 2007)
      3L: ~57 cm^-1 (broadened asymmetric envelope)
      4L..10L: ~60 -> 66 cm^-1 (converging to graphite 2D_1 + 2D_2 doublet).
    """
    delta_e = laser_energy_ev(laser_nm) - E_REF_EV
    base_2d = 2678.0 + DISPERSION_2D_CM1_PER_EV * delta_e

    if layers == 1:
        return (SubPeak(center_cm1=base_2d, fwhm_cm1=26.0, weight=1.0, label="2D"),)

    if layers == 2:
        # Four Bernal bilayer sub-peaks: 2D_1B, 2D_1A, 2D_2A, 2D_2B
        # Central pair dominates, yielding overall FWHM ~ 52 cm^-1 (Graf 2007).
        return (
            SubPeak(base_2d - 16.0, 23.0, 0.16, "2D_1B"),
            SubPeak(base_2d + 2.0, 24.0, 0.52, "2D_1A"),
            SubPeak(base_2d + 19.0, 24.0, 0.46, "2D_2A"),
            SubPeak(base_2d + 34.0, 23.0, 0.15, "2D_2B"),
        )

    if layers == 3:
        # Six allowed trilayer transitions represented by 4 effective sub-peaks
        # yielding overall FWHM ~ 57 cm^-1.
        return (
            SubPeak(base_2d - 10.0, 25.0, 0.18, "2D_1"),
            SubPeak(base_2d + 8.0, 26.0, 0.44, "2D_2"),
            SubPeak(base_2d + 27.0, 26.0, 0.50, "2D_3"),
            SubPeak(base_2d + 44.0, 25.0, 0.20, "2D_4"),
        )

    # N = 4..10: smooth convergence toward bulk graphite 2D_1 (shoulder) + 2D_2
    # Overall FWHM increases smoothly from ~60 cm^-1 (4L) to ~66 cm^-1 (10L).
    alpha = (float(layers) - 4.0) / 6.0
    c_low = base_2d + 9.0 + 4.0 * alpha
    c_mid = base_2d + 28.0 + 3.0 * alpha
    c_high = base_2d + 44.0 + 6.0 * alpha
    w_low = 0.44 + 0.04 * alpha
    w_mid = 0.22 * (1.0 - alpha)
    w_high = 0.56 + 0.10 * alpha
    fwhm_low = 32.0 + 3.0 * alpha
    fwhm_high = 31.0 + 3.0 * alpha

    peaks = [
        SubPeak(c_low, fwhm_low, w_low, "2D_1"),
        SubPeak(c_high, fwhm_high, w_high, "2D_2"),
    ]
    if w_mid > 0.01:
        peaks.insert(1, SubPeak(c_mid, 28.0, w_mid, "2D_mid"))
    return tuple(peaks)


def get_layer_model(layers: int, laser_nm: float = DEFAULT_LASER_NM) -> LayerBandModel:
    """Build pristine layer-dependent G and 2D model for N in 1..10."""
    if not isinstance(layers, int) or layers < 1 or layers > 10:
        raise ValueError("layers must be an integer between 1 and 10")
    return LayerBandModel(
        layers=layers,
        omega_g_cm1=pristine_g_position_cm1(layers),
        fwhm_g_cm1=pristine_g_fwhm_cm1(layers),
        g_scale=pristine_g_scale(layers),
        two_d_components=pristine_2d_components(layers, laser_nm=laser_nm),
        target_i2d_ig=pristine_i2d_ig_ratio(layers),
    )
