"""High-level Kretschmer SPR biosensor simulator and analysis sweeps."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from .biosensor import (
    ANTIBODY_PAIR_NAME,
    ANTIBODY_THICKNESS_NM,
    DEFAULT_KD_NM,
    IMMOBILIZED_REFRACTIVE_INDEX,
    IMMOBILIZED_THICKNESS_NM,
    BiolayerState,
    antibody_layer_state,
)
from .materials import (
    WAVELENGTH_MAX_NM,
    WAVELENGTH_MIN_NM,
    gold_permittivity,
    pbs_buffer_refractive_index,
    sf10_refractive_index,
)
from .optics import (
    analytic_spp_angle_deg,
    critical_angle_deg,
    evanescent_penetration_depth_nm,
    transfer_matrix_reflectance,
)

DEFAULT_WAVELENGTH_NM = 633.0
DEFAULT_ANGLE_MIN_DEG = 48.0
DEFAULT_ANGLE_MAX_DEG = 68.0
DEFAULT_ANGLE_POINTS = 2001
DEFAULT_GOLD_THICKNESS_NM = 50.0
DEFAULT_CONCENTRATIONS_NM = (0.0, 10.0, 25.0, 50.0, 100.0, 250.0, 500.0)


@dataclass(frozen=True)
class SPRInputs:
    """User-configurable inputs matching the Assignment 7 whiteboard spec."""

    wavelength_nm: float = DEFAULT_WAVELENGTH_NM
    angle_min_deg: float = DEFAULT_ANGLE_MIN_DEG
    angle_max_deg: float = DEFAULT_ANGLE_MAX_DEG
    angle_points: int = DEFAULT_ANGLE_POINTS
    concentrations_nm: tuple[float, ...] = DEFAULT_CONCENTRATIONS_NM
    gold_thickness_nm: float = DEFAULT_GOLD_THICKNESS_NM
    kd_nm: float = DEFAULT_KD_NM

    def validate(self) -> None:
        if not (WAVELENGTH_MIN_NM <= self.wavelength_nm <= WAVELENGTH_MAX_NM):
            raise ValueError(
                f"wavelength_nm={self.wavelength_nm} must be in "
                f"[{WAVELENGTH_MIN_NM}, {WAVELENGTH_MAX_NM}] nm"
            )
        if not (0.0 < self.angle_min_deg < self.angle_max_deg < 90.0):
            raise ValueError(
                f"Angle range [{self.angle_min_deg}, {self.angle_max_deg}] must "
                "satisfy 0 < angle_min < angle_max < 90 deg."
            )
        if self.angle_points < 51:
            raise ValueError(f"angle_points must be >= 51, got {self.angle_points}")
        if len(self.concentrations_nm) == 0:
            raise ValueError("concentrations_nm must contain at least one value.")
        if any(c < 0.0 for c in self.concentrations_nm):
            raise ValueError("All antibody concentrations must be >= 0 nM.")
        if not (10.0 <= self.gold_thickness_nm <= 120.0):
            raise ValueError("gold_thickness_nm must be in [10, 120] nm.")
        if self.kd_nm <= 0.0:
            raise ValueError("kd_nm must be > 0 nM.")


@dataclass(frozen=True)
class SPRCurveResult:
    """Reflectance spectrum and extracted SPR valley metrics for one concentration."""

    concentration_nm: float
    biolayer: BiolayerState
    angles_deg: np.ndarray
    reflectance_p: np.ndarray
    reflectance_s: np.ndarray
    theta_sp_deg: float
    delta_theta_sp_deg: float
    r_min: float
    valley_depth: float
    fwhm_deg: float
    penetration_depth_nm: float


@dataclass(frozen=True)
class SPRSimulationResult:
    """Complete Kretschmer SPR simulation across an antibody concentration range."""

    inputs: SPRInputs
    antibody_pair: str
    n_prism: float
    eps_gold: complex
    n_buffer: float
    critical_angle_deg: float
    analytic_spp_bare_deg: float
    theta_sp_zero_deg: float
    max_shift_deg: float
    curves: tuple[SPRCurveResult, ...]


def _extract_valley_metrics(
    angles_deg: np.ndarray, reflectance_p: np.ndarray, theta_c_deg: float
) -> tuple[float, float, float]:
    """Extract (theta_sp_deg, r_min, fwhm_deg) above the critical angle."""
    mask = angles_deg > theta_c_deg
    if not np.any(mask):
        mask = np.ones_like(angles_deg, dtype=bool)
    sub_idx = np.flatnonzero(mask)
    local_min = int(np.argmin(reflectance_p[sub_idx]))
    idx = int(sub_idx[local_min])

    # Parabolic sub-grid refinement for smooth, resolution-independent theta_sp
    if 0 < idx < len(angles_deg) - 1:
        y_m, y_0, y_p = (
            float(reflectance_p[idx - 1]),
            float(reflectance_p[idx]),
            float(reflectance_p[idx + 1]),
        )
        denom = y_m - 2.0 * y_0 + y_p
        if denom > 1e-15:
            delta = 0.5 * (y_m - y_p) / denom
            delta = float(np.clip(delta, -0.5, 0.5))
            step = float(angles_deg[idx + 1] - angles_deg[idx])
            theta_sp = float(angles_deg[idx] + delta * step)
            r_min = float(y_0 - 0.25 * (y_m - y_p) * delta)
            r_min = max(0.0, min(r_min, y_0))
        else:
            theta_sp = float(angles_deg[idx])
            r_min = float(reflectance_p[idx])
    else:
        theta_sp = float(angles_deg[idx])
        r_min = float(reflectance_p[idx])

    # FWHM measured at half-depth between local baseline plateau and r_min
    r_baseline = float(np.max(reflectance_p[sub_idx]))
    half_level = r_min + 0.5 * (r_baseline - r_min)

    left_deg = float("nan")
    for k in range(idx, int(sub_idx[0]), -1):
        if reflectance_p[k - 1] >= half_level >= reflectance_p[k]:
            frac = (half_level - reflectance_p[k]) / max(
                reflectance_p[k - 1] - reflectance_p[k], 1e-15
            )
            left_deg = float(angles_deg[k] - frac * (angles_deg[k] - angles_deg[k - 1]))
            break

    right_deg = float("nan")
    for k in range(idx, int(sub_idx[-1])):
        if reflectance_p[k] <= half_level <= reflectance_p[k + 1]:
            frac = (half_level - reflectance_p[k]) / max(
                reflectance_p[k + 1] - reflectance_p[k], 1e-15
            )
            right_deg = float(angles_deg[k] + frac * (angles_deg[k + 1] - angles_deg[k]))
            break

    fwhm_deg = (
        float(right_deg - left_deg)
        if np.isfinite(left_deg) and np.isfinite(right_deg)
        else float("nan")
    )
    return theta_sp, r_min, fwhm_deg


def simulate_spr(inputs: SPRInputs) -> SPRSimulationResult:
    """Run the 5-layer Kretschmer SPR simulation across all requested concentrations."""
    inputs.validate()
    angles = np.linspace(inputs.angle_min_deg, inputs.angle_max_deg, inputs.angle_points)
    n_prism = sf10_refractive_index(inputs.wavelength_nm)
    eps_au = gold_permittivity(inputs.wavelength_nm)
    n_buf = pbs_buffer_refractive_index(inputs.wavelength_nm)
    theta_c = critical_angle_deg(n_prism, n_buf)
    analytic_bare = analytic_spp_angle_deg(n_prism, eps_au, n_buf)

    # Compute zero-concentration baseline theta_sp for delta_theta reference
    bio_zero = antibody_layer_state(0.0, n_buf, kd_nm=inputs.kd_nm)
    eps_zero = (
        n_prism * n_prism,
        eps_au,
        bio_zero.n_immobilized ** 2,
        bio_zero.n_antibody ** 2,
        n_buf * n_buf,
    )
    thick = (
        inputs.gold_thickness_nm,
        bio_zero.d_immobilized_nm,
        bio_zero.d_antibody_nm,
    )
    rp_zero = transfer_matrix_reflectance(
        angles, inputs.wavelength_nm, eps_zero, thick, polarization="p"
    )
    theta_sp_zero, _, _ = _extract_valley_metrics(angles, rp_zero, theta_c)

    curves: list[SPRCurveResult] = []
    for conc in inputs.concentrations_nm:
        bio = antibody_layer_state(conc, n_buf, kd_nm=inputs.kd_nm)
        eps_stack = (
            n_prism * n_prism,
            eps_au,
            bio.n_immobilized ** 2,
            bio.n_antibody ** 2,
            n_buf * n_buf,
        )
        rp = transfer_matrix_reflectance(
            angles, inputs.wavelength_nm, eps_stack, thick, polarization="p"
        )
        rs = transfer_matrix_reflectance(
            angles, inputs.wavelength_nm, eps_stack, thick, polarization="s"
        )
        theta_sp, r_min, fwhm = _extract_valley_metrics(angles, rp, theta_c)
        pen_nm = evanescent_penetration_depth_nm(
            theta_sp, inputs.wavelength_nm, n_prism, n_buf
        )
        curves.append(
            SPRCurveResult(
                concentration_nm=float(conc),
                biolayer=bio,
                angles_deg=angles,
                reflectance_p=rp,
                reflectance_s=rs,
                theta_sp_deg=theta_sp,
                delta_theta_sp_deg=theta_sp - theta_sp_zero,
                r_min=r_min,
                valley_depth=1.0 - r_min,
                fwhm_deg=fwhm,
                penetration_depth_nm=pen_nm,
            )
        )

    max_shift = max(c.delta_theta_sp_deg for c in curves)
    return SPRSimulationResult(
        inputs=inputs,
        antibody_pair=ANTIBODY_PAIR_NAME,
        n_prism=n_prism,
        eps_gold=eps_au,
        n_buffer=n_buf,
        critical_angle_deg=theta_c,
        analytic_spp_bare_deg=analytic_bare,
        theta_sp_zero_deg=theta_sp_zero,
        max_shift_deg=max_shift,
        curves=tuple(curves),
    )


def sweep_wavelengths(
    wavelengths_nm: Sequence[float],
    concentration_nm: float = 0.0,
    angle_min_deg: float = 48.0,
    angle_max_deg: float = 78.0,
    angle_points: int = 3001,
    gold_thickness_nm: float = DEFAULT_GOLD_THICKNESS_NM,
    kd_nm: float = DEFAULT_KD_NM,
) -> list[SPRSimulationResult]:
    """Run SPR simulations across multiple optical wavelengths."""
    results: list[SPRSimulationResult] = []
    for wl in wavelengths_nm:
        inp = SPRInputs(
            wavelength_nm=float(wl),
            angle_min_deg=angle_min_deg,
            angle_max_deg=angle_max_deg,
            angle_points=angle_points,
            concentrations_nm=(0.0, float(concentration_nm))
            if concentration_nm > 0.0
            else (0.0,),
            gold_thickness_nm=gold_thickness_nm,
            kd_nm=kd_nm,
        )
        results.append(simulate_spr(inp))
    return results
