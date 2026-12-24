"""Optical material dispersion models for the Kretschmer SPR biosensor.

Provides:
- Schott SF10 prism glass refractive index via the standard 3-term Sellmeier equation.
- Gold (Au) complex refractive index and permittivity interpolated from the
  Johnson & Christy (1972) experimental optical constants (Phys. Rev. B 6, 4370).
- Aqueous PBS buffer refractive index from the Daimon & Masumura (2007)
  distilled water Sellmeier equation (20 C) plus the 1x PBS salt offset.
"""

from __future__ import annotations

import numpy as np

# Schott SF10 catalog Sellmeier coefficients (wavelength in micrometers)
# Source: SCHOTT Optical Glass Data Sheet N-SF10 / SF10
_SF10_B = (1.62153902, 0.256287842, 1.64447552)
_SF10_C = (0.0122241457, 0.0595736775, 147.468793)

# Daimon & Masumura (2007) distilled water at 20 C (Applied Optics 46(18), 3811)
_WATER_A = (5.684027565e-1, 1.726177391e-1, 2.086189578e-2, 1.130748688e-1)
_WATER_L2 = (5.101829712e-3, 1.821153936e-2, 2.620722293e-2, 1.069792721e1)
PBS_SALT_OFFSET = 0.0015  # 1x PBS (~150 mM NaCl) refractive index increment

# Johnson & Christy (1972), Phys. Rev. B 6, 4370-4379, Table I (Gold)
# Columns: wavelength_nm (hc / E_eV), n, k
_JC_AU_TABLE = np.array(
    [
        [495.9, 0.916, 1.840],
        [520.9, 0.608, 2.120],
        [548.6, 0.377, 2.407],
        [582.1, 0.270, 2.750],
        [616.8, 0.212, 3.095],
        [659.5, 0.166, 3.495],
        [704.5, 0.143, 3.925],
        [756.0, 0.145, 4.380],
        [821.1, 0.160, 4.915],
        [891.9, 0.174, 5.475],
        [984.0, 0.216, 6.185],
    ],
    dtype=float,
)

WAVELENGTH_MIN_NM = 520.0
WAVELENGTH_MAX_NM = 900.0


def sf10_refractive_index(wavelength_nm: float) -> float:
    """Return Schott SF10 prism refractive index at wavelength_nm."""
    lam_um2 = (wavelength_nm * 1e-3) ** 2
    n2_minus_1 = sum(
        b * lam_um2 / (lam_um2 - c) for b, c in zip(_SF10_B, _SF10_C)
    )
    return float(np.sqrt(1.0 + n2_minus_1))


def water_refractive_index(wavelength_nm: float) -> float:
    """Return distilled water refractive index at 20 C (Daimon & Masumura 2007)."""
    lam_um2 = (wavelength_nm * 1e-3) ** 2
    n2_minus_1 = sum(
        a * lam_um2 / (lam_um2 - l2) for a, l2 in zip(_WATER_A, _WATER_L2)
    )
    return float(np.sqrt(1.0 + n2_minus_1))


def pbs_buffer_refractive_index(wavelength_nm: float) -> float:
    """Return 1x PBS aqueous buffer refractive index at wavelength_nm."""
    return water_refractive_index(wavelength_nm) + PBS_SALT_OFFSET


def gold_optical_constants(wavelength_nm: float) -> tuple[float, float]:
    """Return Johnson & Christy (1972) optical constants (n, k) for gold."""
    if not (WAVELENGTH_MIN_NM <= wavelength_nm <= WAVELENGTH_MAX_NM):
        raise ValueError(
            f"wavelength_nm={wavelength_nm} outside supported range "
            f"[{WAVELENGTH_MIN_NM}, {WAVELENGTH_MAX_NM}] nm"
        )
    wl = _JC_AU_TABLE[:, 0]
    n_val = float(np.interp(wavelength_nm, wl, _JC_AU_TABLE[:, 1]))
    k_val = float(np.interp(wavelength_nm, wl, _JC_AU_TABLE[:, 2]))
    return n_val, k_val


def gold_permittivity(wavelength_nm: float) -> complex:
    """Return complex relative permittivity eps = (n + i*k)^2 of gold."""
    n_val, k_val = gold_optical_constants(wavelength_nm)
    return complex(n_val * n_val - k_val * k_val, 2.0 * n_val * k_val)
