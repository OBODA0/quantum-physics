"""Full Raman spectrum synthesis and peak-metric extraction for graphene."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .defects import DefectResponse, compute_defect_response
from .layers import LayerBandModel, get_layer_model
from .optics import (
    DEFAULT_LASER_NM,
    RAMAN_MAX_CM1,
    RAMAN_MIN_CM1,
    notch_filter_transmission,
    raman_shift_to_stokes_nm,
    stokes_delta_lambda_nm,
)


@dataclass(frozen=True)
class RamanInputs:
    """User-configurable inputs for the graphene Raman simulator."""

    layers: int = 1
    vacancy_pct: float = 0.0
    impurity_pct: float = 0.0
    laser_nm: float = DEFAULT_LASER_NM
    shift_min_cm1: float = RAMAN_MIN_CM1
    shift_max_cm1: float = RAMAN_MAX_CM1
    n_points: int = 3301
    noise_level: float = 0.0
    seed: int | None = None

    def validate(self) -> None:
        if not isinstance(self.layers, int) or not (1 <= self.layers <= 10):
            raise ValueError("layers must be an integer in [1, 10]")
        if not (0.0 <= self.vacancy_pct <= 10.0):
            raise ValueError("vacancy_pct must be in [0, 10]")
        if not (0.0 <= self.impurity_pct <= 10.0):
            raise ValueError("impurity_pct must be in [0, 10]")
        if self.laser_nm <= 0.0:
            raise ValueError("laser_nm must be positive")
        if self.shift_min_cm1 <= 0.0 or self.shift_max_cm1 <= self.shift_min_cm1:
            raise ValueError("shift range must satisfy 0 < shift_min < shift_max")
        if self.n_points < 200:
            raise ValueError("n_points must be at least 200")
        if self.noise_level < 0.0:
            raise ValueError("noise_level must be non-negative")


@dataclass(frozen=True)
class BandMetrics:
    """Key spectral observables extracted from the simulated Raman spectrum."""

    omega_d_cm1: float
    omega_g_cm1: float
    omega_dp_cm1: float
    omega_2d_cm1: float
    omega_d_dp_cm1: float
    fwhm_g_cm1: float
    fwhm_2d_cm1: float
    i_2d_i_g: float
    i_d_i_g: float
    i_dp_i_g: float
    i_d_i_dp: float
    l_d_nm: float
    defect_density_cm2: float
    stage: str
    delta_lambda_g_nm: float
    delta_lambda_2d_nm: float


@dataclass(frozen=True)
class RamanResult:
    """Complete simulation output: axes, total/component spectra, and metrics."""

    inputs: RamanInputs
    shift_cm1: np.ndarray
    stokes_nm: np.ndarray
    delta_lambda_nm: np.ndarray
    intensity: np.ndarray
    clean_intensity: np.ndarray
    components: dict[str, np.ndarray]
    metrics: BandMetrics
    layer_model: LayerBandModel
    defect_response: DefectResponse


def pseudo_voigt(
    x: np.ndarray,
    center: float,
    fwhm: float,
    amplitude: float,
    eta: float = 0.0,
) -> np.ndarray:
    """Unit-peak pseudo-Voigt profile with exact peak height ``amplitude``.

    eta = 0.0 gives a pure Lorentzian (pristine graphene phonons);
    eta > 0 blends a Gaussian component of the same FWHM for inhomogeneous
    disorder broadening.
    """
    if amplitude <= 0.0 or fwhm <= 0.0:
        return np.zeros_like(x, dtype=float)
    half_w = 0.5 * fwhm
    dx = (x - center) / half_w
    lorentz = 1.0 / (1.0 + dx * dx)
    if eta <= 0.0:
        return amplitude * lorentz
    gauss = np.exp(-math.log(2.0) * dx * dx)
    return amplitude * ((1.0 - eta) * lorentz + eta * gauss)


def measure_fwhm(x: np.ndarray, y: np.ndarray) -> float:
    """Compute exact full-width at half-maximum (FWHM) of a single-band curve."""
    peak_val = float(np.max(y))
    if peak_val <= 0.0:
        return 0.0
    half_val = 0.5 * peak_val
    peak_idx = int(np.argmax(y))

    # Walk left from peak
    left_x = float(x[0])
    for i in range(peak_idx, 0, -1):
        if y[i - 1] <= half_val <= y[i]:
            frac = (half_val - y[i - 1]) / max(y[i] - y[i - 1], 1e-15)
            left_x = float(x[i - 1] + frac * (x[i] - x[i - 1]))
            break

    # Walk right from peak
    right_x = float(x[-1])
    for i in range(peak_idx, len(x) - 1):
        if y[i] >= half_val >= y[i + 1]:
            frac = (y[i] - half_val) / max(y[i] - y[i + 1], 1e-15)
            right_x = float(x[i] + frac * (x[i + 1] - x[i]))
            break

    return max(0.0, right_x - left_x)


def simulate_raman(inputs: RamanInputs) -> RamanResult:
    """Run the graphene Raman spectroscopy simulation."""
    inputs.validate()
    shift = np.linspace(inputs.shift_min_cm1, inputs.shift_max_cm1, inputs.n_points)
    stokes_nm = np.asarray(raman_shift_to_stokes_nm(inputs.laser_nm, shift), dtype=float)
    delta_lambda_nm = np.asarray(
        stokes_delta_lambda_nm(inputs.laser_nm, shift), dtype=float
    )
    filt = notch_filter_transmission(shift)

    layer_model = get_layer_model(inputs.layers, laser_nm=inputs.laser_nm)
    defect = compute_defect_response(
        inputs.vacancy_pct,
        inputs.impurity_pct,
        laser_nm=inputs.laser_nm,
    )

    eta = defect.gaussian_fraction
    g_amp = layer_model.g_scale
    omega_g = layer_model.omega_g_cm1 + defect.delta_omega_g_cm1
    fwhm_g = layer_model.fwhm_g_cm1 + defect.delta_fwhm_g_cm1

    # G band
    band_g = pseudo_voigt(shift, omega_g, fwhm_g, g_amp, eta=eta)

    # D, D', and D+D' defect-activated bands
    band_d = pseudo_voigt(
        shift,
        defect.omega_d_cm1,
        defect.fwhm_d_cm1,
        g_amp * defect.i_d_i_g,
        eta=eta,
    )
    band_dp = pseudo_voigt(
        shift,
        defect.omega_dp_cm1,
        defect.fwhm_dp_cm1,
        g_amp * defect.i_dp_i_g,
        eta=eta,
    )
    band_d_dp = pseudo_voigt(
        shift,
        defect.omega_d_dp_cm1,
        defect.fwhm_d_dp_cm1,
        g_amp * defect.i_d_dp_i_g,
        eta=eta,
    )

    # 2D band: sum layer-specific sub-peaks, then normalize to target I_2D/I_G
    raw_2d = np.zeros_like(shift)
    for sub in layer_model.two_d_components:
        raw_2d += pseudo_voigt(
            shift,
            sub.center_cm1 + defect.delta_omega_2d_cm1,
            sub.fwhm_cm1 + defect.delta_fwhm_2d_cm1,
            sub.weight,
            eta=eta,
        )
    raw_2d_peak = float(np.max(raw_2d))
    target_2d_amp = g_amp * layer_model.target_i2d_ig * defect.two_d_damping
    band_2d = raw_2d * (target_2d_amp / raw_2d_peak) if raw_2d_peak > 0.0 else raw_2d

    # Apply Rayleigh notch/edge filter
    components = {
        "D": band_d * filt,
        "G": band_g * filt,
        "D'": band_dp * filt,
        "2D": band_2d * filt,
        "D+D'": band_d_dp * filt,
    }
    clean_intensity = sum(components.values())

    if inputs.noise_level > 0.0:
        rng = np.random.default_rng(inputs.seed)
        noise = rng.normal(0.0, inputs.noise_level * g_amp, size=shift.shape)
        intensity = np.maximum(0.0, clean_intensity + noise)
    else:
        intensity = clean_intensity.copy()

    # Extract metrics directly from component curves
    g_peak = float(np.max(components["G"]))
    d_peak = float(np.max(components["D"]))
    dp_peak = float(np.max(components["D'"]))
    two_d_peak = float(np.max(components["2D"]))

    omega_2d_meas = float(shift[int(np.argmax(components["2D"]))])
    fwhm_2d_meas = measure_fwhm(shift, components["2D"])
    fwhm_g_meas = measure_fwhm(shift, components["G"])

    i_2d_i_g = two_d_peak / g_peak if g_peak > 0.0 else 0.0
    i_d_i_g = d_peak / g_peak if g_peak > 0.0 else 0.0
    i_dp_i_g = dp_peak / g_peak if g_peak > 0.0 else 0.0
    i_d_i_dp = d_peak / dp_peak if dp_peak > 1e-12 else 0.0

    metrics = BandMetrics(
        omega_d_cm1=defect.omega_d_cm1,
        omega_g_cm1=omega_g,
        omega_dp_cm1=defect.omega_dp_cm1,
        omega_2d_cm1=omega_2d_meas,
        omega_d_dp_cm1=defect.omega_d_dp_cm1,
        fwhm_g_cm1=fwhm_g_meas,
        fwhm_2d_cm1=fwhm_2d_meas,
        i_2d_i_g=i_2d_i_g,
        i_d_i_g=i_d_i_g,
        i_dp_i_g=i_dp_i_g,
        i_d_i_dp=i_d_i_dp,
        l_d_nm=defect.l_d_nm,
        defect_density_cm2=defect.defect_density_cm2,
        stage=defect.stage,
        delta_lambda_g_nm=float(stokes_delta_lambda_nm(inputs.laser_nm, omega_g)),
        delta_lambda_2d_nm=float(stokes_delta_lambda_nm(inputs.laser_nm, omega_2d_meas)),
    )

    return RamanResult(
        inputs=inputs,
        shift_cm1=shift,
        stokes_nm=stokes_nm,
        delta_lambda_nm=delta_lambda_nm,
        intensity=intensity,
        clean_intensity=clean_intensity,
        components=components,
        metrics=metrics,
        layer_model=layer_model,
        defect_response=defect,
    )
