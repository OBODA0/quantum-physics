"""Exact Abeles 2x2 transfer-matrix optical solver for Kretschmer SPR stacks.

Computes exact p-polarized (TM) and s-polarized (TE) Fresnel reflectance R(theta)
across an arbitrary N-layer planar stratified medium (semi-infinite prism,
finite metal and dielectric bio-recognition layers, semi-infinite aqueous buffer).
Also provides analytical single-interface SPP resonance angle, critical angle,
and evanescent field decay length for physical verification.
"""

from __future__ import annotations

from typing import Sequence

import numpy as np


def _normal_wavevector_kz(
    eps_j: complex, n_prism: float, sin_theta: np.ndarray, k0_nm: float
) -> np.ndarray:
    """Return complex normal wavevector component k_{z,j} (nm^-1) with Im(k_z) >= 0."""
    arg = eps_j - (n_prism * sin_theta) ** 2
    root = np.sqrt(arg.astype(np.complex128))
    # Enforce physical branch: decaying wave in lossy/evanescent media (Im >= 0)
    flip = (np.imag(root) < 0.0) | (
        (np.imag(root) == 0.0) & (np.real(root) < 0.0)
    )
    root = np.where(flip, -root, root)
    return k0_nm * root


def transfer_matrix_reflectance(
    angles_deg: np.ndarray,
    wavelength_nm: float,
    eps_layers: Sequence[complex],
    thicknesses_nm: Sequence[float],
    polarization: str = "p",
) -> np.ndarray:
    """Compute exact multilayer reflectance R(theta) via the Abeles 2x2 TMM.

    Parameters
    ----------
    angles_deg:
        Incident angles in the prism (layer 0), in degrees.
    wavelength_nm:
        Free-space optical wavelength in nanometers.
    eps_layers:
        Complex relative permittivities [eps_0, eps_1, ..., eps_{N-1}], where
        layer 0 is the semi-infinite incident prism (real, > 0) and layer N-1
        is the semi-infinite sensing medium.
    thicknesses_nm:
        Layer thicknesses in nm for the N-2 interior layers (index 1 .. N-2).
    polarization:
        'p' (TM, excites surface plasmons) or 's' (TE, no SPR excitation).
    """
    if polarization not in ("p", "s"):
        raise ValueError(f"polarization must be 'p' or 's', got {polarization!r}")
    if len(eps_layers) < 2:
        raise ValueError("eps_layers must contain at least incident and exit media.")
    if len(thicknesses_nm) != len(eps_layers) - 2:
        raise ValueError(
            f"Expected {len(eps_layers) - 2} interior thicknesses, got {len(thicknesses_nm)}"
        )

    angles = np.asarray(angles_deg, dtype=float)
    theta_rad = np.deg2rad(angles)
    sin_theta = np.sin(theta_rad)
    n_prism = float(np.sqrt(np.real(eps_layers[0])))
    k0_nm = 2.0 * np.pi / wavelength_nm

    def _admittance(eps_j: complex) -> np.ndarray:
        kz_j = _normal_wavevector_kz(eps_j, n_prism, sin_theta, k0_nm)
        if polarization == "p":
            return (kz_j / k0_nm) / complex(eps_j)
        return kz_j / k0_nm

    # Initialize total characteristic matrix M = I for all angles
    m11 = np.ones_like(angles, dtype=np.complex128)
    m12 = np.zeros_like(angles, dtype=np.complex128)
    m21 = np.zeros_like(angles, dtype=np.complex128)
    m22 = np.ones_like(angles, dtype=np.complex128)

    for eps_j, d_j in zip(eps_layers[1:-1], thicknesses_nm):
        kz_j = _normal_wavevector_kz(eps_j, n_prism, sin_theta, k0_nm)
        q_j = (kz_j / k0_nm) / complex(eps_j) if polarization == "p" else (kz_j / k0_nm)
        beta_j = kz_j * float(d_j)
        cos_b = np.cos(beta_j)
        sin_b = np.sin(beta_j)

        a11 = cos_b
        a12 = -1j * sin_b / q_j
        a21 = -1j * q_j * sin_b
        a22 = cos_b

        n11 = m11 * a11 + m12 * a21
        n12 = m11 * a12 + m12 * a22
        n21 = m21 * a11 + m22 * a21
        n22 = m21 * a12 + m22 * a22
        m11, m12, m21, m22 = n11, n12, n21, n22

    q0 = _admittance(eps_layers[0])
    qn = _admittance(eps_layers[-1])

    num = (m11 + m12 * qn) * q0 - (m21 + m22 * qn)
    den = (m11 + m12 * qn) * q0 + (m21 + m22 * qn)
    r_coeff = num / den
    return np.real(r_coeff * np.conj(r_coeff))


def critical_angle_deg(n_prism: float, n_buffer: float) -> float:
    """Return total internal reflection (TIR) critical angle in degrees."""
    if n_buffer >= n_prism:
        raise ValueError("n_buffer must be smaller than n_prism for TIR.")
    return float(np.rad2deg(np.arcsin(n_buffer / n_prism)))


def analytic_spp_angle_deg(
    n_prism: float, eps_metal: complex, n_dielectric: float
) -> float:
    """Return single-interface Kretschmer SPP resonance angle in degrees."""
    eps_d = n_dielectric * n_dielectric
    n_eff = np.real(np.sqrt((eps_metal * eps_d) / (eps_metal + eps_d)))
    sin_sp = float(n_eff / n_prism)
    if sin_sp >= 1.0:
        return float("nan")
    return float(np.rad2deg(np.arcsin(sin_sp)))


def evanescent_penetration_depth_nm(
    theta_deg: float, wavelength_nm: float, n_prism: float, n_buffer: float
) -> float:
    """Return 1/e intensity penetration depth delta_d (nm) into the aqueous buffer."""
    sin_t = float(np.sin(np.deg2rad(theta_deg)))
    diff = (n_prism * sin_t) ** 2 - n_buffer * n_buffer
    if diff <= 0.0:
        return float("inf")
    return float(wavelength_nm / (4.0 * np.pi * np.sqrt(diff)))
