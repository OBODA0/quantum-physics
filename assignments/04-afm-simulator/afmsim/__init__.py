"""AFM Simulator package (`afmsim`) for Assignment 4."""

from .materials import (
    REFERENCE_HAMAKER_J,
    SILICON_TIP,
    SURFACES,
    SurfaceMaterial,
    TipMaterial,
    effective_hamaker_j,
    get_surface_material,
    list_surfaces,
    reduced_modulus_pa,
)
from .physics import (
    ContactDiagnostics,
    NonContactDiagnostics,
    hertz_contact_radius_nm,
    hertz_indentation_nm,
    hertz_peak_pressure_mpa,
    hertz_sneddon_indentation_nm,
    hertz_transition_force_nn,
    simulate_contact_mode,
    simulate_noncontact_mode,
    vdw_sphere_plane_force_nn,
    vdw_sphere_plane_gradient_n_m,
)
from .simulator import AFMInputs, AFMOutputs, ErrorMetrics, simulate_afm
from .surface import SurfaceMap, compute_roughness_metrics, generate_random_surface
from .tip import (
    build_tip_kernel,
    dilate_surface_with_tip,
    sharpness_label,
    tip_profile_nm,
)

__all__ = [
    "AFMInputs",
    "AFMOutputs",
    "ContactDiagnostics",
    "ErrorMetrics",
    "NonContactDiagnostics",
    "REFERENCE_HAMAKER_J",
    "SILICON_TIP",
    "SURFACES",
    "SurfaceMap",
    "SurfaceMaterial",
    "TipMaterial",
    "build_tip_kernel",
    "compute_roughness_metrics",
    "dilate_surface_with_tip",
    "effective_hamaker_j",
    "generate_random_surface",
    "get_surface_material",
    "hertz_contact_radius_nm",
    "hertz_indentation_nm",
    "hertz_peak_pressure_mpa",
    "hertz_sneddon_indentation_nm",
    "hertz_transition_force_nn",
    "list_surfaces",
    "reduced_modulus_pa",
    "sharpness_label",
    "simulate_afm",
    "simulate_contact_mode",
    "simulate_noncontact_mode",
    "tip_profile_nm",
    "vdw_sphere_plane_force_nn",
    "vdw_sphere_plane_gradient_n_m",
]
