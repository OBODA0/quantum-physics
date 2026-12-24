"""Optical material dispersion models for the Kretschmer SPR biosensor.

Provides:
- Schott SF10 prism glass refractive index via the standard 3-term Sellmeier equation.
- Gold (Au) complex permittivity eps_Au(lambda) from all 49 tabulated points of
  Johnson & Christy (1972), Phys. Rev. B 6, 4370-4379 (Table I, 187.9-1937.0 nm),
  interpolated directly in Re(eps) and Im(eps) via a C1-smooth monotone cubic
  Hermite spline (PCHIP, Fritsch-Carlson algorithm in pure NumPy).
- Aqueous 1x PBS buffer refractive index from the Daimon & Masumura (2007)
  distilled water Sellmeier equation (20 C) plus the 0.0015 PBS salt offset.
"""

from __future__ import annotations

import numpy as np

# Schott SF10 catalog Sellmeier coefficients (wavelength in micrometers)
# Source: SCHOTT Optical Glass Data Sheet SF10
_SF10_B = (1.62153902, 0.256287842, 1.64447552)
_SF10_C = (0.0122241457, 0.0595736775, 147.468793)

# Daimon & Masumura (2007) distilled water at 20 C (Applied Optics 46(18), 3811)
_WATER_A = (5.684027565e-1, 1.726177391e-1, 2.086189578e-2, 1.130748688e-1)
_WATER_L2 = (5.101829712e-3, 1.821153936e-2, 2.620722293e-2, 1.069792721e1)
PBS_SALT_OFFSET = 0.0015  # 1x PBS (~150 mM NaCl) refractive index increment

# Complete 49-point Johnson & Christy (1972) Gold table (Phys. Rev. B 6, 4370-4379)
# Columns: wavelength_nm, n, k (verbatim from refractiveindex.info / J&C Table I)
_JC_AU_TABLE = np.array(
    [
        [187.9, 1.28, 1.188],
        [191.6, 1.32, 1.203],
        [195.3, 1.34, 1.226],
        [199.3, 1.33, 1.251],
        [203.3, 1.33, 1.277],
        [207.3, 1.30, 1.304],
        [211.9, 1.30, 1.350],
        [216.4, 1.30, 1.387],
        [221.4, 1.30, 1.427],
        [226.2, 1.31, 1.460],
        [231.3, 1.30, 1.497],
        [237.1, 1.32, 1.536],
        [242.6, 1.32, 1.577],
        [249.0, 1.33, 1.631],
        [255.1, 1.33, 1.688],
        [261.6, 1.35, 1.749],
        [268.9, 1.38, 1.803],
        [276.1, 1.43, 1.847],
        [284.4, 1.47, 1.869],
        [292.4, 1.49, 1.878],
        [300.9, 1.53, 1.889],
        [310.7, 1.53, 1.893],
        [320.4, 1.54, 1.898],
        [331.5, 1.48, 1.883],
        [342.5, 1.48, 1.871],
        [354.2, 1.50, 1.866],
        [367.9, 1.48, 1.895],
        [381.5, 1.46, 1.933],
        [397.4, 1.47, 1.952],
        [413.3, 1.46, 1.958],
        [430.5, 1.45, 1.948],
        [450.9, 1.38, 1.914],
        [471.4, 1.31, 1.849],
        [495.9, 1.04, 1.833],
        [520.9, 0.62, 2.081],
        [548.6, 0.43, 2.455],
        [582.1, 0.29, 2.863],
        [616.8, 0.21, 3.272],
        [659.5, 0.14, 3.697],
        [704.5, 0.13, 4.103],
        [756.0, 0.14, 4.542],
        [821.1, 0.16, 5.083],
        [892.0, 0.17, 5.663],
        [984.0, 0.22, 6.350],
        [1088.0, 0.27, 7.150],
        [1216.0, 0.35, 8.145],
        [1393.0, 0.43, 9.519],
        [1610.0, 0.56, 11.21],
        [1937.0, 0.92, 13.78],
    ],
    dtype=float,
)

# Validated Kretschmer SPR operating range in SF10 / Au / aqueous PBS:
# Below 550 nm, Au interband transitions (5d -> 6sp) broaden and suppress the SPR valley.
WAVELENGTH_MIN_NM = 550.0
WAVELENGTH_MAX_NM = 900.0

_JC_WL_NM = _JC_AU_TABLE[:, 0]
_JC_EPS_RE = _JC_AU_TABLE[:, 1] ** 2 - _JC_AU_TABLE[:, 2] ** 2
_JC_EPS_IM = 2.0 * _JC_AU_TABLE[:, 1] * _JC_AU_TABLE[:, 2]


def _pchip_slopes(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Compute Fritsch-Carlson monotone cubic Hermite (PCHIP) slopes."""
    h = np.diff(x)
    delta = np.diff(y) / h
    n = len(x)
    d = np.zeros(n, dtype=float)

    for k in range(1, n - 1):
        if delta[k - 1] * delta[k] > 0.0:
            w1 = 2.0 * h[k] + h[k - 1]
            w2 = h[k] + 2.0 * h[k - 1]
            d[k] = (w1 + w2) / (w1 / delta[k - 1] + w2 / delta[k])

    # Non-centered 3-point endpoint formulas clamped to preserve monotonicity
    d0 = ((2.0 * h[0] + h[1]) * delta[0] - h[0] * delta[1]) / (h[0] + h[1])
    if np.sign(d0) != np.sign(delta[0]):
        d0 = 0.0
    elif np.sign(delta[0]) != np.sign(delta[1]) and abs(d0) > abs(3.0 * delta[0]):
        d0 = 3.0 * delta[0]
    d[0] = d0

    dn = ((2.0 * h[-1] + h[-2]) * delta[-1] - h[-1] * delta[-2]) / (h[-1] + h[-2])
    if np.sign(dn) != np.sign(delta[-1]):
        dn = 0.0
    elif np.sign(delta[-1]) != np.sign(delta[-2]) and abs(dn) > abs(3.0 * delta[-1]):
        dn = 3.0 * delta[-1]
    d[-1] = dn
    return d


_PCHIP_D_RE = _pchip_slopes(_JC_WL_NM, _JC_EPS_RE)
_PCHIP_D_IM = _pchip_slopes(_JC_WL_NM, _JC_EPS_IM)


def _eval_pchip(
    x_knots: np.ndarray, y_knots: np.ndarray, slopes: np.ndarray, x_val: float
) -> float:
    """Evaluate a 1D PCHIP spline at scalar x_val."""
    idx = int(np.searchsorted(x_knots, x_val, side="right")) - 1
    idx = max(0, min(idx, len(x_knots) - 2))
    h = x_knots[idx + 1] - x_knots[idx]
    t = (x_val - x_knots[idx]) / h
    t2 = t * t
    t3 = t2 * t
    h00 = 2.0 * t3 - 3.0 * t2 + 1.0
    h10 = t3 - 2.0 * t2 + t
    h01 = -2.0 * t3 + 3.0 * t2
    h11 = t3 - t2
    return float(
        h00 * y_knots[idx]
        + h10 * h * slopes[idx]
        + h01 * y_knots[idx + 1]
        + h11 * h * slopes[idx + 1]
    )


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


def gold_permittivity(wavelength_nm: float) -> complex:
    """Return smooth PCHIP-interpolated complex permittivity eps_Au(lambda)."""
    if not (float(_JC_WL_NM[0]) <= wavelength_nm <= float(_JC_WL_NM[-1])):
        raise ValueError(
            f"wavelength_nm={wavelength_nm} outside Johnson & Christy table "
            f"[{_JC_WL_NM[0]}, {_JC_WL_NM[-1]}] nm"
        )
    eps_re = _eval_pchip(_JC_WL_NM, _JC_EPS_RE, _PCHIP_D_RE, float(wavelength_nm))
    eps_im = _eval_pchip(_JC_WL_NM, _JC_EPS_IM, _PCHIP_D_IM, float(wavelength_nm))
    return complex(eps_re, eps_im)


def gold_optical_constants(wavelength_nm: float) -> tuple[float, float]:
    """Return optical constants (n, k) derived consistently from eps_Au(lambda)."""
    eps = gold_permittivity(wavelength_nm)
    n_tilde = np.sqrt(eps)
    return float(np.real(n_tilde)), float(np.imag(n_tilde))
