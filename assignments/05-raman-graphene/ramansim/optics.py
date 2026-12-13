"""Optical chain conversions, anti-Stokes ratio, and Rayleigh filter model.

Implements the exact wavenumber-to-wavelength relations from the Assignment 5
whiteboard for both Stokes (+Delta_nu) and anti-Stokes (-Delta_nu) scattering:
    k_0 = 2 * pi / lambda_0
    Stokes      : lambda_S  = (1/lambda_0 - dnu)^(-1), dlambda > 0
    Anti-Stokes : lambda_AS = (1/lambda_0 + dnu)^(-1), dlambda < 0
    I_AS / I_S  = ((nu0 + dnu)/(nu0 - dnu))^4 * exp(-h * c * dnu / (k_B * T))
"""

from __future__ import annotations

import math

import numpy as np

# Exact SI / CODATA 2018 constants
PLANCK_H_J_S = 6.62607015e-34
SPEED_OF_LIGHT_M_S = 2.99792458e8
SPEED_OF_LIGHT_CM_S = SPEED_OF_LIGHT_M_S * 100.0
ELEMENTARY_CHARGE_C = 1.602176634e-19
BOLTZMANN_KB_J_K = 1.380649e-23
HC_EV_NM = (PLANCK_H_J_S * SPEED_OF_LIGHT_M_S / ELEMENTARY_CHARGE_C) * 1.0e9
HC_OVER_KB_CM_K = (PLANCK_H_J_S * SPEED_OF_LIGHT_CM_S) / BOLTZMANN_KB_J_K

DEFAULT_LASER_NM = 532.0
DEFAULT_TEMP_K = 300.0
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
    """Compute scattered wavelength lambda' (nm) from signed Raman shift (cm^-1).

    Positive shift_cm1 gives Stokes (lambda' > lambda_0); negative shift_cm1
    gives anti-Stokes (lambda' < lambda_0); zero gives Rayleigh (lambda' = lambda_0).
    """
    if laser_nm <= 0.0:
        raise ValueError("laser_nm must be positive")
    nu0_cm1 = 1.0e7 / float(laser_nm)
    shift_arr = np.asarray(shift_cm1, dtype=float)
    nu_scattered = nu0_cm1 - shift_arr
    if np.any(nu_scattered <= 0.0):
        raise ValueError("Raman shift exceeds excitation wavenumber")
    scattered_nm = 1.0e7 / nu_scattered
    if np.ndim(shift_cm1) == 0:
        return float(scattered_nm)
    return scattered_nm


def raman_shift_to_antistokes_nm(
    laser_nm: float,
    shift_cm1: float | np.ndarray,
) -> float | np.ndarray:
    """Compute anti-Stokes wavelength lambda_AS = (1/lambda_0 + dnu)^(-1) (nm).

    Takes positive Raman shift magnitude dnu (cm^-1).
    """
    return raman_shift_to_stokes_nm(laser_nm, -np.asarray(shift_cm1, dtype=float))


def stokes_delta_lambda_nm(
    laser_nm: float,
    shift_cm1: float | np.ndarray,
) -> float | np.ndarray:
    """Compute signed wavelength shift Delta_lambda = lambda' - lambda_0 (nm).

    Positive for Stokes (shift_cm1 > 0), negative for anti-Stokes (shift_cm1 < 0).
    """
    scattered = raman_shift_to_stokes_nm(laser_nm, shift_cm1)
    if np.ndim(shift_cm1) == 0:
        return float(scattered) - float(laser_nm)
    return np.asarray(scattered, dtype=float) - float(laser_nm)


def antistokes_delta_lambda_nm(
    laser_nm: float,
    shift_cm1: float | np.ndarray,
) -> float | np.ndarray:
    """Compute anti-Stokes wavelength shift lambda_AS - lambda_0 (< 0) in nm."""
    return stokes_delta_lambda_nm(laser_nm, -np.asarray(shift_cm1, dtype=float))


def stokes_nm_to_raman_shift(
    laser_nm: float,
    stokes_nm: float | np.ndarray,
) -> float | np.ndarray:
    """Inverse conversion from scattered wavelength lambda' (nm) to signed shift."""
    if laser_nm <= 0.0:
        raise ValueError("laser_nm must be positive")
    stokes_arr = np.asarray(stokes_nm, dtype=float)
    if np.any(stokes_arr <= 0.0):
        raise ValueError("stokes_nm must be positive")
    shift = (1.0e7 / float(laser_nm)) - (1.0e7 / stokes_arr)
    if np.ndim(stokes_nm) == 0:
        return float(shift)
    return shift


def antistokes_to_stokes_ratio(
    laser_nm: float,
    shift_cm1: float | np.ndarray,
    temperature_k: float = DEFAULT_TEMP_K,
) -> float | np.ndarray:
    """Thermal anti-Stokes to Stokes intensity ratio I_AS / I_S.

    Uses I_AS/I_S = ((nu0 + dnu)/(nu0 - dnu))^4 * exp(-h*c*dnu / (k_B*T))
    for positive Raman shift dnu (cm^-1) and absolute temperature T (K).
    """
    if laser_nm <= 0.0:
        raise ValueError("laser_nm must be positive")
    if temperature_k <= 0.0:
        raise ValueError("temperature_k must be positive")
    nu0 = 1.0e7 / float(laser_nm)
    dnu = np.asarray(shift_cm1, dtype=float)
    if np.any(dnu < 0.0) or np.any(dnu >= nu0):
        raise ValueError("shift_cm1 must satisfy 0 <= shift_cm1 < nu0")
    freq_factor = ((nu0 + dnu) / (nu0 - dnu)) ** 4
    boltz = np.exp(-HC_OVER_KB_CM_K * dnu / float(temperature_k))
    ratio = freq_factor * boltz
    if np.ndim(shift_cm1) == 0:
        return float(ratio)
    return ratio


def notch_filter_transmission(
    shift_cm1: np.ndarray,
    cutoff_cm1: float = 135.0,
    edge_width_cm1: float = 10.0,
    optical_density: float = 6.0,
) -> np.ndarray:
    """Symmetric Rayleigh-blocking notch filter transmission curve in (0, 1].

    Blocks elastic Rayleigh scatter at 0 cm^-1 by ~OD 6 (~10^-6 transmission)
    while transmitting >99.8% for |Delta_nu| >= 200 cm^-1 (both Stokes and
    anti-Stokes sides).
    """
    floor = 10.0 ** (-float(optical_density))
    x = (np.abs(np.asarray(shift_cm1, dtype=float)) - cutoff_cm1) / edge_width_cm1
    x = np.clip(x, -40.0, 40.0)
    sigmoid = 1.0 / (1.0 + np.exp(-x))
    return floor + (1.0 - floor) * sigmoid


def whiteboard_verification() -> dict[str, float]:
    """Evaluate the exact numerical example written on the Assignment 5 board.

    lambda_0 = 500 nm, Delta_nu_tilde = 1000 cm^-1:
      nu_0 = 20000 cm^-1, nu' = 19000 cm^-1
      lambda' = 10^4 / 19 nm = 526.315789... nm
      Delta_lambda = 10^4 / (20 * 19) nm = 26.315789... nm
      lambda_AS = 10^4 / 21 nm = 476.190476... nm
      Delta_lambda_AS = -10^4 / (20 * 21) nm = -23.809524... nm
    """
    laser_nm = 500.0
    shift_cm1 = 1000.0
    nu0 = float(wavelength_nm_to_wavenumber_cm1(laser_nm))
    nu_prime = nu0 - shift_cm1
    k0 = float(wavelength_nm_to_k_cm1(laser_nm))
    k_prime = 2.0 * math.pi * nu_prime
    lambda_prime = float(raman_shift_to_stokes_nm(laser_nm, shift_cm1))
    delta_lambda = float(stokes_delta_lambda_nm(laser_nm, shift_cm1))
    lambda_as = float(raman_shift_to_antistokes_nm(laser_nm, shift_cm1))
    delta_lambda_as = float(antistokes_delta_lambda_nm(laser_nm, shift_cm1))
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
        "lambda_as_nm": lambda_as,
        "delta_lambda_as_nm": delta_lambda_as,
        "exact_lambda_as_nm": 1.0e4 / 21.0,
        "exact_delta_lambda_as_nm": -1.0e4 / (20.0 * 21.0),
    }
