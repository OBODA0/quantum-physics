"""High-level Kretschmer SPR biosensor simulator and performance analysis sweeps.

Window-independent valley metrics:
- All resonance metrics (theta_sp, r_min, fwhm_deg, bulk sensitivity S, FOM, LOD)
  are extracted on a fixed internal canonical angle grid spanning [theta_c, 89.0] deg
  at 0.005 deg resolution, completely independent of the user's display window.
- FWHM baseline definition: half-depth relative to the left-hand TIR plateau
  R_TIR = max_{theta in [theta_c, theta_sp]} R_p(theta), i.e.,
      R_half = R_min + 0.5 * (R_TIR - R_min).
- Bulk sensitivity S = d(theta_sp)/d(n_buf) perturbs n_buf by +/-0.001 RIU AND
  recomputes the solution-filled antibody adlayer refractive index
      n_ab'(n_buf') = n_buf' + coverage * (n_sat(n_buf') - n_buf')
  while keeping the immobilized 6 nm antigen layer fixed. At C = 0 (coverage = 0),
  the 5-layer stack reduces identically to a 4-layer stack without the antibody slab.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from .biosensor import (
    ANTIBODY_PAIR_NAME,
    DEFAULT_ANTIGEN_MASS_NG_MM2,
    DEFAULT_KD_NM,
    DEFAULT_STOICHIOMETRY,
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

# Canonical internal metric grid parameters (independent of display angle window)
METRIC_GRID_STEP_DEG = 0.005
METRIC_GRID_MAX_DEG = 89.0

# Sensor performance metric assumptions
BULK_RI_PERTURBATION = 0.001     # +/- 1e-3 RIU central finite difference for S (deg/RIU)
LOW_CONC_PERTURBATION_NM = 0.1   # 0.1 nM step at C = 0 for initial slope S_C (deg/nM)
ASSUMED_ANGLE_NOISE_DEG = 0.001  # Assumed 1-sigma angular readout noise (deg), Homola (2008)
MIN_VALID_VALLEY_DEPTH = 0.15    # Minimum (R_TIR - R_min) for a valid SPR resonance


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
    stoichiometry: float = DEFAULT_STOICHIOMETRY
    antigen_mass_ng_mm2: float = DEFAULT_ANTIGEN_MASS_NG_MM2

    def validate(self) -> None:
        if not (WAVELENGTH_MIN_NM <= self.wavelength_nm <= WAVELENGTH_MAX_NM):
            raise ValueError(
                f"wavelength_nm={self.wavelength_nm} must be in validated SPR range "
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
        if not (0.1 <= self.stoichiometry <= 3.0):
            raise ValueError("stoichiometry must be in [0.1, 3.0] Ab/Ag.")
        if self.antigen_mass_ng_mm2 <= 0.0:
            raise ValueError("antigen_mass_ng_mm2 must be > 0 ng/mm^2.")


@dataclass(frozen=True)
class SPRCurveResult:
    """Reflectance spectrum and window-independent SPR metrics for one concentration."""

    concentration_nm: float
    biolayer: BiolayerState
    angles_deg: np.ndarray
    reflectance_p: np.ndarray
    reflectance_s: np.ndarray
    theta_sp_deg: float
    delta_theta_sp_deg: float
    r_min: float
    r_tir_baseline: float
    valley_depth: float
    fwhm_deg: float
    penetration_depth_nm: float
    bulk_sensitivity_deg_per_riu: float
    fom_per_riu: float
    lod_ri_riu: float
    valid_resonance: bool
    warning: str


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
    low_conc_sensitivity_deg_per_nm: float
    lod_conc_nm: float
    assumed_angle_noise_deg: float
    curves: tuple[SPRCurveResult, ...]


def _canonical_metric_grid(theta_c_deg: float) -> np.ndarray:
    """Return fixed window-independent angle grid from theta_c to 89.0 deg."""
    start = float(theta_c_deg)
    n_pts = int(round((METRIC_GRID_MAX_DEG - start) / METRIC_GRID_STEP_DEG)) + 1
    return np.linspace(start, METRIC_GRID_MAX_DEG, max(n_pts, 401))


def _extract_valley_metrics_canonical(
    canonical_angles: np.ndarray,
    canonical_rp: np.ndarray,
) -> tuple[float, float, float, float, bool, str]:
    """Extract (theta_sp, r_min, r_tir, fwhm_deg, valid, warning) on canonical grid."""
    idx = int(np.argmin(canonical_rp))
    n = len(canonical_angles)

    if idx <= 2 or idx >= n - 3:
        return (
            float("nan"),
            float(canonical_rp[idx]),
            float(np.max(canonical_rp)),
            float("nan"),
            False,
            "No valid resonance: reflectance minimum clamped to grid boundary.",
        )

    y_m, y_0, y_p = (
        float(canonical_rp[idx - 1]),
        float(canonical_rp[idx]),
        float(canonical_rp[idx + 1]),
    )
    denom = y_m - 2.0 * y_0 + y_p
    if denom > 1e-15:
        delta = float(np.clip(0.5 * (y_m - y_p) / denom, -0.5, 0.5))
        step = float(canonical_angles[idx + 1] - canonical_angles[idx])
        theta_sp = float(canonical_angles[idx] + delta * step)
        r_min = max(0.0, min(float(y_0 - 0.25 * (y_m - y_p) * delta), y_0))
    else:
        theta_sp = float(canonical_angles[idx])
        r_min = float(canonical_rp[idx])

    r_tir = float(np.max(canonical_rp[: idx + 1]))
    depth = r_tir - r_min
    if depth < MIN_VALID_VALLEY_DEPTH:
        return (
            theta_sp,
            r_min,
            r_tir,
            float("nan"),
            False,
            f"No valid resonance: valley depth ({depth:.3f}) below threshold {MIN_VALID_VALLEY_DEPTH}.",
        )

    half_level = r_min + 0.5 * depth

    left_deg = float("nan")
    for k in range(idx, 0, -1):
        if canonical_rp[k - 1] >= half_level >= canonical_rp[k]:
            frac = (half_level - canonical_rp[k]) / max(
                canonical_rp[k - 1] - canonical_rp[k], 1e-15
            )
            left_deg = float(
                canonical_angles[k] - frac * (canonical_angles[k] - canonical_angles[k - 1])
            )
            break

    right_deg = float("nan")
    for k in range(idx, n - 1):
        if canonical_rp[k] <= half_level <= canonical_rp[k + 1]:
            frac = (half_level - canonical_rp[k]) / max(
                canonical_rp[k + 1] - canonical_rp[k], 1e-15
            )
            right_deg = float(
                canonical_angles[k] + frac * (canonical_angles[k + 1] - canonical_angles[k])
            )
            break

    if not (np.isfinite(left_deg) and np.isfinite(right_deg)):
        return (
            theta_sp,
            r_min,
            r_tir,
            float("nan"),
            False,
            "No valid resonance: SPR valley did not close on both sides at half-depth.",
        )

    fwhm_deg = float(right_deg - left_deg)
    return theta_sp, r_min, r_tir, fwhm_deg, True, ""


def _stack_theta_sp(
    wavelength_nm: float,
    n_prism: float,
    eps_au: complex,
    n_imm: float,
    d_imm_nm: float,
    n_ab: float,
    d_ab_nm: float,
    n_buf: float,
    gold_thickness_nm: float,
) -> tuple[float, float, float, float, bool, str]:
    """Compute canonical valley metrics for a 5-layer Kretschmer stack."""
    theta_c = critical_angle_deg(n_prism, n_buf)
    canon_ang = _canonical_metric_grid(theta_c)
    eps_stack = (
        n_prism * n_prism,
        eps_au,
        n_imm * n_imm,
        n_ab * n_ab,
        n_buf * n_buf,
    )
    thick = (gold_thickness_nm, d_imm_nm, d_ab_nm)
    rp_canon = transfer_matrix_reflectance(
        canon_ang, wavelength_nm, eps_stack, thick, polarization="p"
    )
    return _extract_valley_metrics_canonical(canon_ang, rp_canon)


def _bulk_sensitivity_deg_per_riu(
    wavelength_nm: float,
    n_prism: float,
    eps_au: complex,
    bio: BiolayerState,
    n_buf: float,
    gold_thickness_nm: float,
) -> float:
    """Compute bulk refractive-index sensitivity S = d(theta_SP)/d(n_buf) in deg/RIU.

    Recomputes the hydrated antibody adlayer index for each perturbed buffer index
    (keeping the immobilized 6 nm antigen layer fixed), so the aqueous volume inside
    the antibody slab properly tracks bulk buffer refractive index changes.
    """
    dn = BULK_RI_PERTURBATION
    bio_plus = antibody_layer_state(
        concentration_nm=bio.concentration_nm,
        n_buffer=n_buf + dn,
        kd_nm=bio.kd_nm,
        stoichiometry=bio.stoichiometry,
        antigen_mass_ng_mm2=bio.antigen_mass_ng_mm2,
        d_antibody_nm=bio.d_antibody_nm,
    )
    bio_minus = antibody_layer_state(
        concentration_nm=bio.concentration_nm,
        n_buffer=n_buf - dn,
        kd_nm=bio.kd_nm,
        stoichiometry=bio.stoichiometry,
        antigen_mass_ng_mm2=bio.antigen_mass_ng_mm2,
        d_antibody_nm=bio.d_antibody_nm,
    )
    t_plus, _, _, _, ok_p, _ = _stack_theta_sp(
        wavelength_nm,
        n_prism,
        eps_au,
        bio.n_immobilized,
        bio.d_immobilized_nm,
        bio_plus.n_antibody,
        bio.d_antibody_nm,
        n_buf + dn,
        gold_thickness_nm,
    )
    t_minus, _, _, _, ok_m, _ = _stack_theta_sp(
        wavelength_nm,
        n_prism,
        eps_au,
        bio.n_immobilized,
        bio.d_immobilized_nm,
        bio_minus.n_antibody,
        bio.d_antibody_nm,
        n_buf - dn,
        gold_thickness_nm,
    )
    if not (ok_p and ok_m):
        return float("nan")
    return float((t_plus - t_minus) / (2.0 * dn))


def simulate_spr(inputs: SPRInputs) -> SPRSimulationResult:
    """Run the 5-layer Kretschmer SPR simulation across all requested concentrations."""
    inputs.validate()
    display_angles = np.linspace(
        inputs.angle_min_deg, inputs.angle_max_deg, inputs.angle_points
    )
    n_prism = sf10_refractive_index(inputs.wavelength_nm)
    eps_au = gold_permittivity(inputs.wavelength_nm)
    n_buf = pbs_buffer_refractive_index(inputs.wavelength_nm)
    theta_c = critical_angle_deg(n_prism, n_buf)
    analytic_bare = analytic_spp_angle_deg(n_prism, eps_au, n_buf)

    bio_zero = antibody_layer_state(
        0.0,
        n_buf,
        kd_nm=inputs.kd_nm,
        stoichiometry=inputs.stoichiometry,
        antigen_mass_ng_mm2=inputs.antigen_mass_ng_mm2,
    )
    theta_sp_zero, _, _, _, ok_zero, _ = _stack_theta_sp(
        inputs.wavelength_nm,
        n_prism,
        eps_au,
        bio_zero.n_immobilized,
        bio_zero.d_immobilized_nm,
        bio_zero.n_antibody,
        bio_zero.d_antibody_nm,
        n_buf,
        inputs.gold_thickness_nm,
    )

    bio_dc = antibody_layer_state(
        LOW_CONC_PERTURBATION_NM,
        n_buf,
        kd_nm=inputs.kd_nm,
        stoichiometry=inputs.stoichiometry,
        antigen_mass_ng_mm2=inputs.antigen_mass_ng_mm2,
    )
    theta_sp_dc, _, _, _, ok_dc, _ = _stack_theta_sp(
        inputs.wavelength_nm,
        n_prism,
        eps_au,
        bio_dc.n_immobilized,
        bio_dc.d_immobilized_nm,
        bio_dc.n_antibody,
        bio_dc.d_antibody_nm,
        n_buf,
        inputs.gold_thickness_nm,
    )
    if ok_zero and ok_dc:
        s_conc = float((theta_sp_dc - theta_sp_zero) / LOW_CONC_PERTURBATION_NM)
        lod_conc = float(3.0 * ASSUMED_ANGLE_NOISE_DEG / s_conc) if s_conc > 0 else float("nan")
    else:
        s_conc = float("nan")
        lod_conc = float("nan")

    curves: list[SPRCurveResult] = []
    for conc in inputs.concentrations_nm:
        bio = antibody_layer_state(
            conc,
            n_buf,
            kd_nm=inputs.kd_nm,
            stoichiometry=inputs.stoichiometry,
            antigen_mass_ng_mm2=inputs.antigen_mass_ng_mm2,
        )
        eps_stack = (
            n_prism * n_prism,
            eps_au,
            bio.n_immobilized ** 2,
            bio.n_antibody ** 2,
            n_buf * n_buf,
        )
        thick = (
            inputs.gold_thickness_nm,
            bio.d_immobilized_nm,
            bio.d_antibody_nm,
        )
        rp_disp = transfer_matrix_reflectance(
            display_angles, inputs.wavelength_nm, eps_stack, thick, polarization="p"
        )
        rs_disp = transfer_matrix_reflectance(
            display_angles, inputs.wavelength_nm, eps_stack, thick, polarization="s"
        )

        theta_sp, r_min, r_tir, fwhm, valid, warn = _stack_theta_sp(
            inputs.wavelength_nm,
            n_prism,
            eps_au,
            bio.n_immobilized,
            bio.d_immobilized_nm,
            bio.n_antibody,
            bio.d_antibody_nm,
            n_buf,
            inputs.gold_thickness_nm,
        )

        if valid and np.isfinite(theta_sp):
            pen_nm = evanescent_penetration_depth_nm(
                theta_sp, inputs.wavelength_nm, n_prism, n_buf
            )
            s_bulk = _bulk_sensitivity_deg_per_riu(
                inputs.wavelength_nm,
                n_prism,
                eps_au,
                bio,
                n_buf,
                inputs.gold_thickness_nm,
            )
            fom = float(s_bulk / fwhm) if (np.isfinite(s_bulk) and fwhm > 0) else float("nan")
            lod_ri = (
                float(3.0 * ASSUMED_ANGLE_NOISE_DEG / s_bulk)
                if (np.isfinite(s_bulk) and s_bulk > 0)
                else float("nan")
            )
            delta_theta = float(theta_sp - theta_sp_zero) if ok_zero else float("nan")
        else:
            pen_nm = float("nan")
            s_bulk = float("nan")
            fom = float("nan")
            lod_ri = float("nan")
            delta_theta = float("nan")

        curves.append(
            SPRCurveResult(
                concentration_nm=float(conc),
                biolayer=bio,
                angles_deg=display_angles,
                reflectance_p=rp_disp,
                reflectance_s=rs_disp,
                theta_sp_deg=theta_sp,
                delta_theta_sp_deg=delta_theta,
                r_min=r_min,
                r_tir_baseline=r_tir,
                valley_depth=r_tir - r_min,
                fwhm_deg=fwhm,
                penetration_depth_nm=pen_nm,
                bulk_sensitivity_deg_per_riu=s_bulk,
                fom_per_riu=fom,
                lod_ri_riu=lod_ri,
                valid_resonance=valid,
                warning=warn,
            )
        )

    valid_shifts = [c.delta_theta_sp_deg for c in curves if np.isfinite(c.delta_theta_sp_deg)]
    max_shift = max(valid_shifts) if valid_shifts else float("nan")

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
        low_conc_sensitivity_deg_per_nm=s_conc,
        lod_conc_nm=lod_conc,
        assumed_angle_noise_deg=ASSUMED_ANGLE_NOISE_DEG,
        curves=tuple(curves),
    )


def optimize_gold_thickness(
    wavelength_nm: float,
    kd_nm: float = DEFAULT_KD_NM,
    d_min_nm: float = 25.0,
    d_max_nm: float = 70.0,
) -> float:
    """Find the gold film thickness (nm) minimizing baseline R_min at wavelength_nm."""
    n_prism = sf10_refractive_index(wavelength_nm)
    eps_au = gold_permittivity(wavelength_nm)
    n_buf = pbs_buffer_refractive_index(wavelength_nm)
    bio_zero = antibody_layer_state(0.0, n_buf, kd_nm=kd_nm)

    def _rmin(d_nm: float) -> float:
        _, r_min, _, _, _, _ = _stack_theta_sp(
            wavelength_nm,
            n_prism,
            eps_au,
            bio_zero.n_immobilized,
            bio_zero.d_immobilized_nm,
            bio_zero.n_antibody,
            bio_zero.d_antibody_nm,
            n_buf,
            d_nm,
        )
        return r_min

    grid = np.linspace(d_min_nm, d_max_nm, 46)
    vals = [_rmin(float(d)) for d in grid]
    best_i = int(np.argmin(vals))
    lo = float(grid[max(0, best_i - 1)])
    hi = float(grid[min(len(grid) - 1, best_i + 1)])

    phi = 0.5 * (np.sqrt(5.0) - 1.0)
    c = hi - phi * (hi - lo)
    d = lo + phi * (hi - lo)
    fc, fd = _rmin(c), _rmin(d)
    for _ in range(14):
        if fc < fd:
            hi = d
            d = c
            fd = fc
            c = hi - phi * (hi - lo)
            fc = _rmin(c)
        else:
            lo = c
            c = d
            fc = fd
            d = lo + phi * (hi - lo)
            fd = _rmin(d)
    return float(0.5 * (lo + hi))


def sweep_wavelengths(
    wavelengths_nm: Sequence[float],
    concentration_nm: float = 0.0,
    angle_min_deg: float = 48.0,
    angle_max_deg: float = 78.0,
    angle_points: int = 2401,
    gold_thickness_nm: float | None = DEFAULT_GOLD_THICKNESS_NM,
    kd_nm: float = DEFAULT_KD_NM,
    stoichiometry: float = DEFAULT_STOICHIOMETRY,
) -> list[SPRSimulationResult]:
    """Run SPR simulations across multiple optical wavelengths."""
    results: list[SPRSimulationResult] = []
    for wl in wavelengths_nm:
        d_au = (
            optimize_gold_thickness(float(wl), kd_nm=kd_nm)
            if gold_thickness_nm is None
            else float(gold_thickness_nm)
        )
        inp = SPRInputs(
            wavelength_nm=float(wl),
            angle_min_deg=angle_min_deg,
            angle_max_deg=angle_max_deg,
            angle_points=angle_points,
            concentrations_nm=(0.0, float(concentration_nm))
            if concentration_nm > 0.0
            else (0.0,),
            gold_thickness_nm=d_au,
            kd_nm=kd_nm,
            stoichiometry=stoichiometry,
        )
        results.append(simulate_spr(inp))
    return results
