"""Full Raman spectrum synthesis (Stokes, anti-Stokes, Rayleigh) and metrics."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .defects import IMPURITY_FOOTPRINT_SITES, DefectResponse, compute_defect_response
from .layers import LayerBandModel, get_layer_model
from .optics import (
    DEFAULT_LASER_NM,
    DEFAULT_TEMP_K,
    RAMAN_MAX_CM1,
    RAMAN_MIN_CM1,
    antistokes_to_stokes_ratio,
    notch_filter_transmission,
    raman_shift_to_stokes_nm,
    stokes_delta_lambda_nm,
)

# Minimum detectable peak height relative to G peak (and minimum SNR when noisy)
DETECT_RATIO_MIN = 0.02
DETECT_SNR_MIN = 3.0


@dataclass(frozen=True)
class RamanInputs:
    """User-configurable inputs for the graphene Raman simulator."""

    layers: int = 1
    vacancy_pct: float = 0.0
    impurity_pct: float = 0.0
    laser_nm: float = DEFAULT_LASER_NM
    temperature_k: float = DEFAULT_TEMP_K
    impurity_footprint_sites: float = IMPURITY_FOOTPRINT_SITES
    rayleigh_ratio: float = 1.0e5
    rayleigh_fwhm_cm1: float = 12.0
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
        if self.temperature_k <= 0.0:
            raise ValueError("temperature_k must be positive")
        if self.impurity_footprint_sites <= 0.0:
            raise ValueError("impurity_footprint_sites must be positive")
        if self.rayleigh_ratio < 0.0 or self.rayleigh_fwhm_cm1 <= 0.0:
            raise ValueError("rayleigh_ratio must be >= 0 and rayleigh_fwhm_cm1 > 0")
        if self.shift_min_cm1 <= 0.0 or self.shift_max_cm1 <= self.shift_min_cm1:
            raise ValueError("shift range must satisfy 0 < shift_min < shift_max")
        if self.n_points < 200:
            raise ValueError("n_points must be at least 200")
        if self.noise_level < 0.0:
            raise ValueError("noise_level must be non-negative")


@dataclass(frozen=True)
class BandMetrics:
    """Spectral observables; undetectable bands report None ('not detectable')."""

    omega_d_cm1: float | None
    omega_g_cm1: float | None
    omega_dp_cm1: float | None
    omega_2d_cm1: float | None
    omega_d_dp_cm1: float | None
    fwhm_g_cm1: float | None
    fwhm_2d_cm1: float | None
    i_2d_i_g: float | None
    i_d_i_g: float | None
    i_dp_i_g: float | None
    i_d_i_dp: float | None
    i_as_i_s_g: float
    l_d_nm: float
    defect_density_cm2: float
    stage: str
    delta_lambda_g_nm: float | None
    delta_lambda_2d_nm: float | None
    metrics_source: str


@dataclass(frozen=True)
class RamanResult:
    """Complete simulation output: Stokes window, full signed spectrum, metrics."""

    inputs: RamanInputs
    shift_cm1: np.ndarray
    stokes_nm: np.ndarray
    delta_lambda_nm: np.ndarray
    intensity: np.ndarray
    clean_intensity: np.ndarray
    unfiltered_intensity: np.ndarray
    components: dict[str, np.ndarray]
    full_shift_cm1: np.ndarray
    full_wavelength_nm: np.ndarray
    full_delta_lambda_nm: np.ndarray
    full_unfiltered: np.ndarray
    full_filtered: np.ndarray
    full_rayleigh: np.ndarray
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
    """Unit-peak pseudo-Voigt profile with exact peak height ``amplitude``."""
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

    left_x = float(x[0])
    for i in range(peak_idx, 0, -1):
        if y[i - 1] <= half_val <= y[i]:
            frac = (half_val - y[i - 1]) / max(y[i] - y[i - 1], 1e-15)
            left_x = float(x[i - 1] + frac * (x[i] - x[i - 1]))
            break

    right_x = float(x[-1])
    for i in range(peak_idx, len(x) - 1):
        if y[i] >= half_val >= y[i + 1]:
            frac = (y[i] - half_val) / max(y[i] - y[i + 1], 1e-15)
            right_x = float(x[i] + frac * (x[i + 1] - x[i]))
            break

    return max(0.0, right_x - left_x)


def _eval_stokes_bands(
    x_pos: np.ndarray,
    layer_model: LayerBandModel,
    defect: DefectResponse,
) -> dict[str, np.ndarray]:
    """Evaluate all 5 graphene Stokes bands on an arbitrary wavenumber grid."""
    eta = defect.gaussian_fraction
    g_amp = layer_model.g_scale
    omega_g = layer_model.omega_g_cm1 + defect.delta_omega_g_cm1
    fwhm_g = layer_model.fwhm_g_cm1 + defect.delta_fwhm_g_cm1

    band_g = pseudo_voigt(x_pos, omega_g, fwhm_g, g_amp, eta=eta)
    band_d = pseudo_voigt(
        x_pos, defect.omega_d_cm1, defect.fwhm_d_cm1, g_amp * defect.i_d_i_g, eta=eta
    )
    band_dp = pseudo_voigt(
        x_pos, defect.omega_dp_cm1, defect.fwhm_dp_cm1, g_amp * defect.i_dp_i_g, eta=eta
    )
    band_d_dp = pseudo_voigt(
        x_pos,
        defect.omega_d_dp_cm1,
        defect.fwhm_d_dp_cm1,
        g_amp * defect.i_d_dp_i_g,
        eta=eta,
    )

    raw_2d = np.zeros_like(x_pos, dtype=float)
    for sub in layer_model.two_d_components:
        raw_2d += pseudo_voigt(
            x_pos,
            sub.center_cm1 + defect.delta_omega_2d_cm1,
            sub.fwhm_cm1 + defect.delta_fwhm_2d_cm1,
            sub.weight,
            eta=eta,
        )
    raw_2d_peak = float(np.max(raw_2d))
    target_2d_amp = g_amp * layer_model.target_i2d_ig * defect.two_d_damping
    band_2d = raw_2d * (target_2d_amp / raw_2d_peak) if raw_2d_peak > 0.0 else raw_2d

    return {
        "D": band_d,
        "G": band_g,
        "D'": band_dp,
        "2D": band_2d,
        "D+D'": band_d_dp,
    }


def _template_amplitude(
    intensity: np.ndarray,
    clean_intensity: np.ndarray,
    component: np.ndarray,
) -> float:
    """Estimate band height from noisy spectrum via template projection.

    Subtracts all other noise-free components from the noisy total spectrum
    and projects the residual onto the unit-peak band template.
    """
    comp_max = float(np.max(component))
    if comp_max <= 0.0:
        return 0.0
    other_sum = clean_intensity - component
    residual = intensity - other_sum
    template = component / comp_max
    denom = float(np.dot(template, template))
    if denom <= 0.0:
        return 0.0
    return max(0.0, float(np.dot(residual, template)) / denom)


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
        impurity_footprint_sites=inputs.impurity_footprint_sites,
    )

    g_amp = layer_model.g_scale
    omega_g_model = layer_model.omega_g_cm1 + defect.delta_omega_g_cm1

    # Stokes window [shift_min, shift_max]
    raw_comps = _eval_stokes_bands(shift, layer_model, defect)
    rayleigh_stokes = pseudo_voigt(
        shift, 0.0, inputs.rayleigh_fwhm_cm1, inputs.rayleigh_ratio * g_amp, eta=1.0
    )
    unfiltered_intensity = sum(raw_comps.values()) + rayleigh_stokes
    components = {name: curve * filt for name, curve in raw_comps.items()}
    clean_intensity = sum(components.values()) + rayleigh_stokes * filt

    if inputs.noise_level > 0.0:
        rng = np.random.default_rng(inputs.seed)
        noise_sigma = inputs.noise_level * g_amp
        noise = rng.normal(0.0, noise_sigma, size=shift.shape)
        intensity = np.maximum(0.0, clean_intensity + noise)
    else:
        noise_sigma = 0.0
        intensity = clean_intensity.copy()

    # Full signed spectrum [-shift_max, +shift_max]: Anti-Stokes + Rayleigh + Stokes
    full_shift = np.linspace(-inputs.shift_max_cm1, inputs.shift_max_cm1, 3501)
    full_wavelength_nm = np.asarray(
        raman_shift_to_stokes_nm(inputs.laser_nm, full_shift), dtype=float
    )
    full_delta_lambda_nm = np.asarray(
        stokes_delta_lambda_nm(inputs.laser_nm, full_shift), dtype=float
    )
    full_filt = notch_filter_transmission(full_shift)

    pos_mask = full_shift > 0.0
    neg_mask = full_shift < 0.0
    full_stokes = np.zeros_like(full_shift)
    full_antistokes = np.zeros_like(full_shift)

    stokes_pos_comps = _eval_stokes_bands(full_shift[pos_mask], layer_model, defect)
    full_stokes[pos_mask] = sum(stokes_pos_comps.values())

    as_shifts = -full_shift[neg_mask]
    as_comps = _eval_stokes_bands(as_shifts, layer_model, defect)
    as_thermal = np.asarray(
        antistokes_to_stokes_ratio(inputs.laser_nm, as_shifts, inputs.temperature_k),
        dtype=float,
    )
    full_antistokes[neg_mask] = sum(as_comps.values()) * as_thermal

    full_rayleigh = pseudo_voigt(
        full_shift, 0.0, inputs.rayleigh_fwhm_cm1, inputs.rayleigh_ratio * g_amp, eta=1.0
    )
    full_unfiltered = full_stokes + full_antistokes + full_rayleigh
    full_filtered = full_unfiltered * full_filt

    # Model-assisted detectability: require both measured and noise-free peaks
    # to exceed threshold (prevents false D/D' triggers from G-tail or noise).
    g_peak_clean = float(np.max(components["G"]))
    d_peak_clean = float(np.max(components["D"]))
    dp_peak_clean = float(np.max(components["D'"]))
    two_d_peak_clean = float(np.max(components["2D"]))
    ddp_peak_clean = float(np.max(components["D+D'"]))
    detect_thresh = max(DETECT_RATIO_MIN * g_peak_clean, DETECT_SNR_MIN * noise_sigma)

    # Positions and widths are reported as noise-free model values in all modes.
    omega_g_m = omega_g_model
    omega_d_m = defect.omega_d_cm1
    omega_dp_m = defect.omega_dp_cm1
    omega_2d_m = float(shift[int(np.argmax(components["2D"]))])
    omega_ddp_m = defect.omega_d_dp_cm1
    fwhm_g_val = measure_fwhm(shift, components["G"])
    fwhm_2d_val = measure_fwhm(shift, components["2D"])

    if inputs.noise_level > 0.0:
        metrics_source = "total (noisy) spectrum"
        g_peak = _template_amplitude(intensity, clean_intensity, components["G"])
        d_peak = _template_amplitude(intensity, clean_intensity, components["D"])
        dp_peak = _template_amplitude(intensity, clean_intensity, components["D'"])
        two_d_peak = _template_amplitude(intensity, clean_intensity, components["2D"])
        ddp_peak = _template_amplitude(intensity, clean_intensity, components["D+D'"])
    else:
        metrics_source = "noise-free model components"
        g_peak = g_peak_clean
        d_peak = d_peak_clean
        dp_peak = dp_peak_clean
        two_d_peak = two_d_peak_clean
        ddp_peak = ddp_peak_clean

    det_g = g_peak >= detect_thresh and g_peak_clean >= detect_thresh
    det_d = d_peak >= detect_thresh and d_peak_clean >= detect_thresh
    det_dp = dp_peak >= detect_thresh and dp_peak_clean >= detect_thresh
    det_2d = two_d_peak >= detect_thresh and two_d_peak_clean >= detect_thresh
    det_ddp = ddp_peak >= detect_thresh and ddp_peak_clean >= detect_thresh

    omega_g_out = omega_g_m if det_g else None
    omega_d_out = omega_d_m if det_d else None
    omega_dp_out = omega_dp_m if det_dp else None
    omega_2d_out = omega_2d_m if det_2d else None
    omega_ddp_out = omega_ddp_m if det_ddp else None
    fwhm_g_out = fwhm_g_val if det_g else None
    fwhm_2d_out = fwhm_2d_val if det_2d else None

    i_2d_i_g = (two_d_peak / g_peak) if (det_g and det_2d) else None
    i_d_i_g = (d_peak / g_peak) if (det_g and det_d) else None
    i_dp_i_g = (dp_peak / g_peak) if (det_g and det_dp) else None
    i_d_i_dp = (d_peak / dp_peak) if (det_d and det_dp) else None

    i_as_i_s_g = float(
        antistokes_to_stokes_ratio(inputs.laser_nm, omega_g_model, inputs.temperature_k)
    )
    dlam_g = (
        float(stokes_delta_lambda_nm(inputs.laser_nm, omega_g_out))
        if omega_g_out is not None
        else None
    )
    dlam_2d = (
        float(stokes_delta_lambda_nm(inputs.laser_nm, omega_2d_out))
        if omega_2d_out is not None
        else None
    )

    metrics = BandMetrics(
        omega_d_cm1=omega_d_out,
        omega_g_cm1=omega_g_out,
        omega_dp_cm1=omega_dp_out,
        omega_2d_cm1=omega_2d_out,
        omega_d_dp_cm1=omega_ddp_out,
        fwhm_g_cm1=fwhm_g_out,
        fwhm_2d_cm1=fwhm_2d_out,
        i_2d_i_g=i_2d_i_g,
        i_d_i_g=i_d_i_g,
        i_dp_i_g=i_dp_i_g,
        i_d_i_dp=i_d_i_dp,
        i_as_i_s_g=i_as_i_s_g,
        l_d_nm=defect.l_d_nm,
        defect_density_cm2=defect.defect_density_cm2,
        stage=defect.stage,
        delta_lambda_g_nm=dlam_g,
        delta_lambda_2d_nm=dlam_2d,
        metrics_source=metrics_source,
    )

    return RamanResult(
        inputs=inputs,
        shift_cm1=shift,
        stokes_nm=stokes_nm,
        delta_lambda_nm=delta_lambda_nm,
        intensity=intensity,
        clean_intensity=clean_intensity,
        unfiltered_intensity=unfiltered_intensity,
        components=components,
        full_shift_cm1=full_shift,
        full_wavelength_nm=full_wavelength_nm,
        full_delta_lambda_nm=full_delta_lambda_nm,
        full_unfiltered=full_unfiltered,
        full_filtered=full_filtered,
        full_rayleigh=full_rayleigh,
        metrics=metrics,
        layer_model=layer_model,
        defect_response=defect,
    )
