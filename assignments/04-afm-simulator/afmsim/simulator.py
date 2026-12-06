"""Unified simulation pipeline for the Assignment 4 AFM Simulator."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .materials import SurfaceMaterial, get_surface_material
from .physics import (
    ContactDiagnostics,
    NonContactDiagnostics,
    simulate_contact_mode,
    simulate_noncontact_mode,
)
from .surface import SurfaceMap, compute_roughness_metrics, generate_random_surface

VALID_MODES = ("contact", "noncontact")


@dataclass(frozen=True)
class AFMInputs:
    """Complete parameter set matching all classroom whiteboard inputs."""

    surface: str = "soft"               # "hard" or "soft"
    roughness_ra_nm: float = 10.0       # average surface roughness Ra (nm)
    mode: str = "contact"               # "contact" or "noncontact"
    distance_nm: float = 4.0            # nominal hover distance (non-contact, nm)
    force_nn: float = 2.5               # normal force on tip (contact, nN)
    tip_radius_nm: float = 15.0         # tip sharpness: apex radius (nm)
    cone_half_angle_deg: float = 18.0   # conical shank half-angle (deg)
    scan_size_nm: float = 500.0         # square scan area side length (nm)
    grid_n: int = 256                   # pixels per axis (dx = 1.96 nm)
    corr_length_nm: float = 22.0        # surface correlation length (nm)
    nc_coupling_c: float = 0.5          # phenomenological non-contact factor c
    enable_curvature: bool = True       # heuristic contact curvature coupling
    seed: int = 42                      # RNG seed for random surface


@dataclass(frozen=True)
class ErrorMetrics:
    """Quantitative comparison between AFM-measured and real topography.

    Includes both raw RMSE (sensitive to vertical indentation offset) and
    leveled_rmse_nm = std(z_meas - z_real) after mean-plane leveling.
    """

    mean_bias_nm: float
    rmse_nm: float
    leveled_rmse_nm: float
    mae_nm: float
    max_abs_error_nm: float
    pearson_r: float
    roughness_ratio: float


@dataclass(frozen=True)
class AFMOutputs:
    """All three whiteboard outputs plus diagnostics and error statistics."""

    inputs: AFMInputs
    surface_material: SurfaceMaterial
    real_surface: SurfaceMap
    measured_height_nm: np.ndarray
    difference_map_nm: np.ndarray
    measured_ra_nm: float
    measured_rq_nm: float
    measured_rt_nm: float
    errors: ErrorMetrics
    contact_diag: ContactDiagnostics | None
    noncontact_diag: NonContactDiagnostics | None


def _compute_errors(
    z_real: np.ndarray,
    z_meas: np.ndarray,
    ra_real: float,
    ra_meas: float,
) -> ErrorMetrics:
    diff = z_meas - z_real
    mean_bias = float(np.mean(diff))
    rmse = float(np.sqrt(np.mean(diff * diff)))
    leveled_rmse = float(np.std(diff))
    mae = float(np.mean(np.abs(diff)))
    max_abs = float(np.max(np.abs(diff)))

    r_flat = z_real.ravel() - float(np.mean(z_real))
    m_flat = z_meas.ravel() - float(np.mean(z_meas))
    denom = float(np.linalg.norm(r_flat) * np.linalg.norm(m_flat))
    pearson = float(np.dot(r_flat, m_flat) / denom) if denom > 1.0e-12 else 1.0
    ratio = float(ra_meas / max(ra_real, 1.0e-12))

    return ErrorMetrics(
        mean_bias_nm=mean_bias,
        rmse_nm=rmse,
        leveled_rmse_nm=leveled_rmse,
        mae_nm=mae,
        max_abs_error_nm=max_abs,
        pearson_r=pearson,
        roughness_ratio=ratio,
    )


def simulate_afm(inputs: AFMInputs) -> AFMOutputs:
    """Run the complete AFM simulation from whiteboard inputs to all 3 outputs."""
    mode = inputs.mode.strip().lower().replace("-", "").replace("_", "")
    if mode not in VALID_MODES:
        raise ValueError(
            f"Unknown mode '{inputs.mode}'. Choose 'contact' or 'noncontact'."
        )

    surface_mat = get_surface_material(inputs.surface)
    real_surface = generate_random_surface(
        roughness_ra_nm=inputs.roughness_ra_nm,
        scan_size_nm=inputs.scan_size_nm,
        grid_n=inputs.grid_n,
        corr_length_nm=inputs.corr_length_nm,
        seed=inputs.seed,
    )

    contact_diag: ContactDiagnostics | None = None
    noncontact_diag: NonContactDiagnostics | None = None

    if mode == "contact":
        z_meas, contact_diag = simulate_contact_mode(
            height_nm=real_surface.height_nm,
            pixel_size_nm=real_surface.pixel_size_nm,
            surface=surface_mat,
            force_nn=inputs.force_nn,
            tip_radius_nm=inputs.tip_radius_nm,
            cone_half_angle_deg=inputs.cone_half_angle_deg,
            enable_curvature=inputs.enable_curvature,
        )
    else:
        z_meas, noncontact_diag = simulate_noncontact_mode(
            height_nm=real_surface.height_nm,
            pixel_size_nm=real_surface.pixel_size_nm,
            surface=surface_mat,
            distance_nm=inputs.distance_nm,
            tip_radius_nm=inputs.tip_radius_nm,
            cone_half_angle_deg=inputs.cone_half_angle_deg,
            nc_coupling_c=inputs.nc_coupling_c,
        )

    diff_map = z_meas - real_surface.height_nm
    ra_m, rq_m, rt_m = compute_roughness_metrics(z_meas)
    errors = _compute_errors(real_surface.height_nm, z_meas, real_surface.ra_nm, ra_m)

    norm_inputs = AFMInputs(
        surface=surface_mat.key,
        roughness_ra_nm=float(inputs.roughness_ra_nm),
        mode=mode,
        distance_nm=float(inputs.distance_nm),
        force_nn=float(inputs.force_nn),
        tip_radius_nm=float(inputs.tip_radius_nm),
        cone_half_angle_deg=float(inputs.cone_half_angle_deg),
        scan_size_nm=float(inputs.scan_size_nm),
        grid_n=int(inputs.grid_n),
        corr_length_nm=float(inputs.corr_length_nm),
        nc_coupling_c=float(inputs.nc_coupling_c),
        enable_curvature=bool(inputs.enable_curvature),
        seed=int(inputs.seed),
    )

    return AFMOutputs(
        inputs=norm_inputs,
        surface_material=surface_mat,
        real_surface=real_surface,
        measured_height_nm=z_meas,
        difference_map_nm=diff_map,
        measured_ra_nm=ra_m,
        measured_rq_nm=rq_m,
        measured_rt_nm=rt_m,
        errors=errors,
        contact_diag=contact_diag,
        noncontact_diag=noncontact_diag,
    )
