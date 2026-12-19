"""Exact Lorenz-Mie scattering efficiency via the Bohren-Huffman BHMIE algorithm.

Provides an independent electromagnetic reference for a homogeneous dielectric
sphere in a non-absorbing medium (water), following:
C. F. Bohren and D. R. Huffman, "Absorption and Scattering of Light by Small
Particles," Wiley-VCH (1998; orig. Wiley, 1983), Appendix A (BHMIE).

Also computes the anomalous-diffraction approximation (ADA) extinction
efficiency as a function of the phase-lag parameter rho = 2 * x * (m - 1).
"""

from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np

from .sample import PARTICLE_DIAMETER_UM, WATER_REFRACTIVE_INDEX
from .source import DEFAULT_WAVELENGTHS_NM, HALOGEN_TEMP_K, photopic_luminance_weights


@dataclass(frozen=True)
class MieResult:
    """Lorenz-Mie and anomalous-diffraction efficiencies for a dielectric sphere."""

    size_parameter_x: float
    relative_index_m: float
    phase_param_rho: float
    q_ext: float
    q_sca: float
    q_abs: float
    q_ext_ada: float


def anomalous_diffraction_q_ext(rho: float) -> float:
    """Anomalous-diffraction extinction efficiency Q_ext^ADA(rho).

    Q_ext^ADA(rho) = 2 - (4/rho)*sin(rho) + (4/rho^2)*(1 - cos(rho)),
    where rho = 2 * x * (m - 1) is the central optical phase lag in radians.
    """
    if abs(rho) < 1e-6:
        return 0.5 * rho * rho
    return 2.0 - (4.0 / rho) * math.sin(rho) + (4.0 / (rho * rho)) * (1.0 - math.cos(rho))


def bhmie_sphere(
    diameter_um: float,
    wavelength_nm: float,
    n_particle: float,
    n_medium: float = WATER_REFRACTIVE_INDEX,
) -> MieResult:
    """Compute exact Lorenz-Mie Q_ext and Q_sca for a dielectric sphere in water.

    Uses downward recurrence for the logarithmic derivative D_n(m * x) and
    upward recurrence for Riccati-Bessel functions psi_n(x) and xi_n(x), as in
    Bohren & Huffman (Appendix A).
    """
    radius_um = 0.5 * diameter_um
    lam_um = wavelength_nm * 1e-3
    x = 2.0 * math.pi * radius_um * n_medium / lam_um
    m = complex(n_particle / n_medium, 0.0)
    rho = 2.0 * x * (m.real - 1.0)

    if abs(m.real - 1.0) < 1e-12:
        return MieResult(
            size_parameter_x=x,
            relative_index_m=1.0,
            phase_param_rho=0.0,
            q_ext=0.0,
            q_sca=0.0,
            q_abs=0.0,
            q_ext_ada=0.0,
        )

    nstop = int(math.floor(x + 4.0 * (x ** (1.0 / 3.0)) + 2.0))
    ymod = abs(m * x)
    nmx = int(math.floor(max(nstop, ymod))) + 15

    # Downward recurrence for D_n(m*x)
    d = np.zeros(nmx + 1, dtype=np.complex128)
    mx = m * x
    for n in range(nmx - 1, 0, -1):
        rn = complex(n + 1, 0.0) / mx
        d[n] = rn - 1.0 / (d[n + 1] + rn)

    # Upward recurrence for psi_n(x) and chi_n(x) -> xi_n(x) = psi_n(x) - i*chi_n(x)
    psi0 = math.cos(x)
    psi1 = math.sin(x)
    chi0 = -math.sin(x)
    chi1 = math.cos(x)
    xi1 = complex(psi1, -chi1)

    q_ext_sum = 0.0
    q_sca_sum = 0.0

    for n in range(1, nstop + 1):
        fn = float(n)
        psi = (2.0 * fn - 1.0) * psi1 / x - psi0
        chi = (2.0 * fn - 1.0) * chi1 / x - chi0
        xi = complex(psi, -chi)

        an_num = (d[n] / m + fn / x) * psi - psi1
        an_den = (d[n] / m + fn / x) * xi - xi1
        an = an_num / an_den

        bn_num = (m * d[n] + fn / x) * psi - psi1
        bn_den = (m * d[n] + fn / x) * xi - xi1
        bn = bn_num / bn_den

        pref = 2.0 * fn + 1.0
        q_ext_sum += pref * (an.real + bn.real)
        q_sca_sum += pref * (abs(an) ** 2 + abs(bn) ** 2)

        psi0, psi1 = psi1, psi
        chi0, chi1 = chi1, chi
        xi1 = xi

    q_ext = (2.0 / (x * x)) * q_ext_sum
    q_sca = (2.0 / (x * x)) * q_sca_sum
    q_abs = max(0.0, q_ext - q_sca)

    return MieResult(
        size_parameter_x=x,
        relative_index_m=m.real,
        phase_param_rho=rho,
        q_ext=q_ext,
        q_sca=q_sca,
        q_abs=q_abs,
        q_ext_ada=anomalous_diffraction_q_ext(rho),
    )


def polychromatic_mie_q_ext(
    n_particle: float,
    diameter_um: float = PARTICLE_DIAMETER_UM,
    n_medium: float = WATER_REFRACTIVE_INDEX,
    wavelengths_nm: np.ndarray = DEFAULT_WAVELENGTHS_NM,
    temperature_k: float = HALOGEN_TEMP_K,
) -> tuple[float, float]:
    """Photopic-weighted polychromatic (Q_ext^Mie, Q_ext^ADA) across halogen bands."""
    weights = photopic_luminance_weights(wavelengths_nm, temperature_k)
    q_mie = 0.0
    q_ada = 0.0
    for w, lam_nm in zip(weights, wavelengths_nm):
        res = bhmie_sphere(diameter_um, float(lam_nm), n_particle, n_medium)
        q_mie += float(w) * res.q_ext
        q_ada += float(w) * res.q_ext_ada
    return q_mie, q_ada
