"""Optical chain conversions and Rayleigh filter model for Raman spectroscopy.

Implements the exact wavenumber-to-wavelength Stokes relations shown on the
Assignment 5 whiteboard:
    k_0 = 2 * pi / lambda_0
    k'  = k_0 - Delta_k = 2 * pi * (1/lambda_0 - Delta_nu_tilde)
    lambda' = (1/lambda_0 - Delta_nu_tilde)^(-1)
    Delta_lambda = lambda' - lambda_0
"""

from __future__ import annotations

import math

import numpy as np

# Exact SI / CODATA 2018 constants
PLANCK_H_J_S = 6.62607015e-34
SPEED_OF_LIGHT_M_S = 2.99792458e8
ELEMENTARY_CHARGE_C = 1.602176634e-19
HC_EV_NM = (PLANCK_H_J_S * SPEED_OF_LIGHT_M_S / ELEMENTARY_CHARGE_C) * 1.0e9

DEFAULT_LASER_NM = 532.0
SUPPORTED_LASERS_NM = (500.0, 514.5, 532.0, 632.8)
RAMAN_MIN_CM1 = 200.0
RAMAN_MAX_CM1 = 3500.0


def wavelength_nm_to_wavenumber_cm1(wavelength_nm: float | np.ndarray):
    """Convert vacuum wavelength in nm to spectroscopic wavenumber in cm^-1."""
    return 1.0e7 / np.asarray(wavelength_nm, dtype=float)


def wavenumber_cm1_to_wavelength_nm(wavenumber_cm1: float | np.ndarray):
    """Convert spectroscopic wavenumber in cm^-1 to wavelength in nm."""
    return 1.0e7 / np.asarray(wavenumber_cm1, dtype=float)


def wavelength_nm_to_k_cm1(wavelength_nm: float | np.ndarray):
    """Convert wavelength in nm to angular wavenumber k = 2*pi/lambda (cm^-1)."""
    return 2.0 * math.pi * wavelength_nm_to_wavenumber_cm1(wavelength_nm)


def laser_energy_ev(laser_nm: float) -> float:
    """Return excitation photon energy E_L = h*c / (e*lambda_0) in eV."""
    if laser_nm <= 0.0:
        raise ValueError("laser_nm must be positive")
    return HC_EV_NM / float(laser_nm)


def raman_shift_to_stokes_nm(
    laser_nm: float,
    shift_cm1: float | np.ndarray,
) -> float | np.ndarray:
    """Compute Stokes-scattered wavelength lambda' (nm) from Raman shift (cm^-1).

    Uses lambda' = (10^7 / lambda_0 - Delta_nu_tilde)^(-1) * 10^7.
    """
    if laser_nm <= 0.0:
        raise ValueError("laser_nm must be positive")
    nu0_cm1 = 1.0e7 / float(laser_nm)
    shift_arr = np.asarray(shift_cm1, dtype=float)
    nu_stokes = nu0_cm1 - shift_arr
    if np.any(nu_stokes <= 0.0):
        raise ValueError("Raman shift exceeds excitation wavenumber")
    stokes_nm = 1.0e7 / nu_stokes
    if np.ndim(shift_cm1) == 0:
        return float(stokes_nm)
    return stokes_nm


def stokes_delta_lambda_nm(
    laser_nm: float,
    shift_cm1: float | np.ndarray,
) -> float | np.ndarray:
    """Compute Stokes wavelength shift Delta_lambda = lambda' - lambda_0 (nm)."""
    stokes = raman_shift_to_stokes_nm(laser_nm, shift_cm1)
    if np.ndim(shift_cm1) == 0:
        return float(stokes) - float(laser_nm)
    return np.asarray(stokes, dtype=float) - float(laser_nm)


def stokes_nm_to_raman_shift(
    laser_nm: float,
    stokes_nm: float | np.ndarray,
) -> float | np.ndarray:
    """Inverse conversion from Stokes wavelength lambda' (nm) to Raman shift."""
    if laser_nm <= 0.0:
        raise ValueError("laser_nm must be positive")
    stokes_arr = np.asarray(stokes_nm, dtype=float)
    if np.any(stokes_arr <= 0.0):
        raise ValueError("stokes_nm must be positive")
    shift = (1.0e7 / float(laser_nm)) - (1.0e7 / stokes_arr)
    if np.ndim(stokes_nm) == 0:
        return float(shift)
    return shift


def notch_filter_transmission(
    shift_cm1: np.ndarray,
    cutoff_cm1: float = 110.0,
    edge_width_cm1: float = 18.0,
) -> np.ndarray:
    """Smooth Rayleigh-blocking edge/notch filter transmission curve in [0, 1].

    Blocks elastic Rayleigh scatter near 0 cm^-1 while transmitting >99% across
    the 200-3500 cm^-1 spectrometer window.
    """
    x = (np.abs(np.asarray(shift_cm1, dtype=float)) - cutoff_cm1) / edge_width_cm1
    x = np.clip(x, -40.0, 40.0)
    return 1.0 / (1.0 + np.exp(-x))


def whiteboard_verification() -> dict[str, float]:
    """Evaluate the exact numerical example written on the Assignment 5 board.

    lambda_0 = 500 nm, Delta_nu_tilde = 1000 cm^-1:
      nu_0 = 20000 cm^-1, nu' = 19000 cm^-1
      lambda' = 10^4 / 19 nm = 526.315789... nm
      Delta_lambda = 10^4 / (20 * 19) nm = 26.315789... nm
    """
    laser_nm = 500.0
    shift_cm1 = 1000.0
    nu0 = float(wavelength_nm_to_wavenumber_cm1(laser_nm))
    nu_prime = nu0 - shift_cm1
    k0 = float(wavelength_nm_to_k_cm1(laser_nm))
    k_prime = 2.0 * math.pi * nu_prime
    lambda_prime = float(raman_shift_to_stokes_nm(laser_nm, shift_cm1))
    delta_lambda = float(stokes_delta_lambda_nm(laser_nm, shift_cm1))
    return {
        "laser_nm": laser_nm,
        "shift_cm1": shift_cm1,
        "nu0_cm1": nu0,
        "nu_prime_cm1": nu_prime,
        "k0_cm1": k0,
        "k_prime_cm1": k_prime,
        "lambda_prime_nm": lambda_prime,
        "delta_lambda_nm": delta_lambda,
        "exact_lambda_prime_nm": 1.0e4 / 19.0,
        "exact_delta_lambda_nm": 1.0e4 / (20.0 * 19.0),
    }
