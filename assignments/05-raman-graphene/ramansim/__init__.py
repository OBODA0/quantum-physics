"""Graphene Raman Spectroscopy Simulator (Assignment 5)."""

from .defects import IMPURITY_FOOTPRINT_SITES, DefectResponse, compute_defect_response
from .layers import LayerBandModel, SubPeak, get_layer_model
from .optics import (
    DEFAULT_LASER_NM,
    DEFAULT_TEMP_K,
    RAMAN_MAX_CM1,
    RAMAN_MIN_CM1,
    SUPPORTED_LASERS_NM,
    antistokes_delta_lambda_nm,
    antistokes_to_stokes_ratio,
    laser_energy_ev,
    notch_filter_transmission,
    raman_shift_to_antistokes_nm,
    raman_shift_to_stokes_nm,
    stokes_delta_lambda_nm,
    stokes_nm_to_raman_shift,
    wavelength_nm_to_k_cm1,
    wavelength_nm_to_wavenumber_cm1,
    wavenumber_cm1_to_wavelength_nm,
    whiteboard_verification,
)
from .spectrum import BandMetrics, RamanInputs, RamanResult, simulate_raman

__all__ = [
    "BandMetrics",
    "DEFAULT_LASER_NM",
    "DEFAULT_TEMP_K",
    "DefectResponse",
    "IMPURITY_FOOTPRINT_SITES",
    "LayerBandModel",
    "RAMAN_MAX_CM1",
    "RAMAN_MIN_CM1",
    "RamanInputs",
    "RamanResult",
    "SUPPORTED_LASERS_NM",
    "SubPeak",
    "antistokes_delta_lambda_nm",
    "antistokes_to_stokes_ratio",
    "compute_defect_response",
    "get_layer_model",
    "laser_energy_ev",
    "notch_filter_transmission",
    "raman_shift_to_antistokes_nm",
    "raman_shift_to_stokes_nm",
    "simulate_raman",
    "stokes_delta_lambda_nm",
    "stokes_nm_to_raman_shift",
    "wavelength_nm_to_k_cm1",
    "wavelength_nm_to_wavenumber_cm1",
    "wavenumber_cm1_to_wavelength_nm",
    "whiteboard_verification",
]
