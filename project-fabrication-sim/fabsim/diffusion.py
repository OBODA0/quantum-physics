"""Intrinsic dopant diffusivity and constant-source erfc predeposition.

This module implements the predeposition half of the dopant diffusion kernel
for ticket #174. The expressions are from D05 (2026 EE4005 05 Dopant
Introduction) s11-s12 and s19-s20, and from Plummer, Deal and Griffin,
*Silicon VLSI Technology*, Chapter 7, sections 7.2.5 to 7.2.9, Table 7.3
(p. 349). Deal and Grove 1965 covers thermal oxidation only and is not a
source for these expressions. The constants are the rows of the constants
table on `research/p2-constants` at 2de7091, `project-fabrication-sim/
constants.md`, sections 1.1, 1.3, 2.2 and 4.6-4.7.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

# Boltzmann constant, course eV form: k = 8.62e-5 eV/K.
# Source: D05 s20 table; ICW4 header; constants.md section 1.1.
BOLTZMANN_EV_PER_K = 8.62e-5

# Celsius to kelvin offset: T[K] = T[C] + 273.15.
# Source: ICW4 header; constants.md section 1.1.
KELVIN_OFFSET = 273.15

# Intrinsic diffusivity fit validity range for D0 and Ea.
# Source: D05 s20; Plummer Table 7.3 p. 349; constants.md section 1.3
# ("intrinsic diffusivity fit; C < n_i; 600-1200 C plot").
VALID_TEMPERATURE_MIN_C = 600.0
VALID_TEMPERATURE_MAX_C = 1200.0

# The erfc branch is the constant-source (unlimited source) predeposition:
# the surface is held at C_s. The limited-source Gaussian drive-in is a
# different branch and is outside this module (D05 s15; constants.md section
# 2.2 Case I).
CONSTANT_SOURCE_REGIME = "constant-source (unlimited source, surface held at C_s)"

# Arrhenius rows D(T) = D0 * exp(-Ea / (k*T)) for intrinsic silicon.
# Source for every row: D05 s20 table; Plummer Table 7.3, p. 349;
# constants.md section 1.3.
ARRHENIUS_SOURCE = "D05 s20 table; Plummer Table 7.3 p. 349; constants.md section 1.3"


@dataclass(frozen=True)
class DiffusivityRow:
    """One Arrhenius row of the intrinsic diffusivity table."""

    species: str
    D0_cm2_per_s: float
    Ea_eV: float
    source: str


DIFFUSIVITY_TABLE: dict[str, DiffusivityRow] = {
    # D05 s20 table D0 column; Plummer Table 7.3, p. 349; constants.md 1.3.
    # D05 s20 table D0 column; Plummer Table 7.3, p. 349; constants.md 1.3.
    "B": DiffusivityRow("B", 1.0, 3.5, ARRHENIUS_SOURCE),
    # D05 s20 table D0 column; Plummer Table 7.3, p. 349; constants.md 1.3.
    "P": DiffusivityRow("P", 4.70, 3.68, ARRHENIUS_SOURCE),
    # D05 s20 table D0 column; Plummer Table 7.3, p. 349; constants.md 1.3.
    "As": DiffusivityRow("As", 9.17, 3.99, ARRHENIUS_SOURCE),
}


def _require_finite(name: str, value: float) -> None:
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number; got {value!r}")


def _require_positive(name: str, value: float) -> None:
    if not math.isfinite(value) or value <= 0.0:
        raise ValueError(f"{name} must be a finite positive number; got {value!r}")


def _require_nonnegative(name: str, value: float) -> None:
    if not math.isfinite(value) or value < 0.0:
        raise ValueError(f"{name} must be a finite nonnegative number; got {value!r}")


def diffusivity(species: str, temperature_c: float) -> float:
    """Return intrinsic diffusivity D(T) in cm^2/s.

    Expression (D05 s19-s20; Plummer Ch. 7 sections 7.2.5 to 7.2.9,
    Table 7.3, p. 349; constants.md section 4.6):

        D(T) = D0 * exp(-Ea / (k * T))

    with T in kelvin, k = 8.62e-5 eV/K and D0, Ea the row for `species` in
    DIFFUSIVITY_TABLE. The model is the intrinsic branch (C < n_i) and its
    validity range is 600 to 1200 C (D05 s20; constants.md section 1.3);
    temperatures outside that range raise ValueError instead of extrapolating.
    """
    row = DIFFUSIVITY_TABLE.get(species)
    if row is None:
        available = ", ".join(sorted(DIFFUSIVITY_TABLE))
        raise ValueError(
            f"species must be one of {available}; got {species!r}"
        )
    _require_finite("temperature_c", temperature_c)
    if not (VALID_TEMPERATURE_MIN_C <= temperature_c <= VALID_TEMPERATURE_MAX_C):
        raise ValueError(
            f"temperature_c must be in the sourced intrinsic range "
            f"{VALID_TEMPERATURE_MIN_C:g} to {VALID_TEMPERATURE_MAX_C:g} C "
            f"(D05 s20; constants.md section 1.3); got {temperature_c!r}"
        )
    temperature_k = temperature_c + KELVIN_OFFSET
    exponent = row.Ea_eV / (BOLTZMANN_EV_PER_K * temperature_k)
    return row.D0_cm2_per_s * math.exp(-exponent)


def predeposition_dose(
    surface_concentration_cm3: float,
    D_cm2_per_s: float,
    time_s: float,
) -> float:
    """Return the constant-source predeposition dose Q in cm^-2.

    Expression (D05 s11-s12; Plummer Ch. 7 sections 7.2.5 to 7.2.9;
    constants.md section 2.2 Case I):

        Q = integral_0^inf C(x,t) dx = 2 * C_s * sqrt(D * t / pi)

    The branch is the constant-source (unlimited source) predeposition, valid
    when the surface is held at C_s, the wafer is semi-infinite
    (sqrt(D*t) much smaller than the wafer thickness), D is constant and
    intrinsic, and no dopant is lost at the surface. At t = 0 the dose is 0.
    """
    _require_positive("surface_concentration_cm3", surface_concentration_cm3)
    _require_positive("D_cm2_per_s", D_cm2_per_s)
    _require_nonnegative("time_s", time_s)
    return (
        2.0
        * surface_concentration_cm3
        * math.sqrt(D_cm2_per_s * time_s / math.pi)
    )


def erfc_profile(
    x_cm: float,
    *,
    surface_concentration_cm3: float,
    D_cm2_per_s: float,
    time_s: float,
) -> float:
    """Return the constant-source predeposition concentration C(x,t) in cm^-3.

    Expression (D05 s11-s12; Plummer Ch. 7 sections 7.2.5 to 7.2.9;
    constants.md section 2.2 Case I):

        C(x,t) = C_s * erfc(x / (2 * sqrt(D * t)))

    The branch is the constant-source (unlimited source) predeposition, valid
    when the surface is held at C_s, the wafer is semi-infinite, D is constant
    and intrinsic, and no dopant is lost at the surface. The profile is defined
    for x >= 0; negative x raises ValueError. At the t = 0 boundary the erfc
    collapses to the surface step: C(0,0) = C_s and C(x>0,0) = 0.
    """
    _require_positive("surface_concentration_cm3", surface_concentration_cm3)
    _require_positive("D_cm2_per_s", D_cm2_per_s)
    _require_nonnegative("time_s", time_s)
    if not math.isfinite(x_cm):
        raise ValueError(f"x_cm must be finite; got {x_cm!r}")
    if x_cm < 0.0:
        raise ValueError(
            f"x_cm must be nonnegative for the semi-infinite profile; got {x_cm!r}"
        )
    if time_s == 0.0:
        return surface_concentration_cm3 if x_cm == 0.0 else 0.0
    diffusion_length_cm = math.sqrt(D_cm2_per_s * time_s)
    return surface_concentration_cm3 * math.erfc(
        x_cm / (2.0 * diffusion_length_cm)
    )


def _erfc_inverse(value: float) -> float:
    """Return u >= 0 with erfc(u) = value, for 0 < value < 1.

    erfc is strictly decreasing on [0, inf), so bisection is safe and gives
    the inverse without an extra dependency. The sign change is erfc(0) = 1
    and erfc(u) -> 0 as u -> inf.
    """
    if not (0.0 < value < 1.0):
        raise ValueError(f"erfc inverse needs 0 < value < 1; got {value!r}")
    low = 0.0
    high = 1.0
    while math.erfc(high) > value:
        high *= 2.0
        if not math.isfinite(high):
            raise ValueError(f"erfc inverse did not bracket {value!r}")
    for _ in range(200):
        middle = 0.5 * (low + high)
        if math.erfc(middle) > value:
            low = middle
        else:
            high = middle
        if high - low <= 1e-15 * max(1.0, high):
            break
    return 0.5 * (low + high)


def junction_depth_cm(
    surface_concentration_cm3: float,
    background_concentration_cm3: float,
    D_cm2_per_s: float,
    time_s: float,
) -> float:
    """Return the predeposition junction depth x_j in cm.

    The junction is where C(x_j,t) = C_B (D05 s23-s24; constants.md section
    4.7):

        C_B / C_s = erfc(x_j / (2 * sqrt(D * t)))
        x_j = 2 * sqrt(D * t) * erfc_inverse(C_B / C_s)

    Branch criterion: a junction exists only when 0 < C_B < C_s. If
    C_B >= C_s the profile is at or above the background everywhere and
    ValueError is raised; if C_B <= 0 the background is invalid.
    """
    _require_positive("surface_concentration_cm3", surface_concentration_cm3)
    _require_positive("background_concentration_cm3", background_concentration_cm3)
    _require_positive("D_cm2_per_s", D_cm2_per_s)
    _require_nonnegative("time_s", time_s)
    if background_concentration_cm3 >= surface_concentration_cm3:
        raise ValueError(
            "no junction: background concentration C_B must be below surface "
            f"concentration C_s; got C_B={background_concentration_cm3!r}, "
            f"C_s={surface_concentration_cm3!r}"
        )
    if time_s == 0.0:
        return 0.0
    ratio = background_concentration_cm3 / surface_concentration_cm3
    u = _erfc_inverse(ratio)
    return 2.0 * math.sqrt(D_cm2_per_s * time_s) * u


@dataclass(frozen=True)
class ErfcProfile:
    """Constant-source predeposition profile C(x,t) = C_s erfc(x/(2 sqrt(Dt)))."""

    surface_concentration_cm3: float
    D_cm2_per_s: float
    time_s: float
    regime: str
    source: str

    @property
    def diffusion_length_cm(self) -> float:
        """Return sqrt(D * t) in cm."""
        return math.sqrt(self.D_cm2_per_s * self.time_s)

    def concentration_at(self, x_cm: float) -> float:
        """Return C(x,t) in cm^-3 using the erfc constant-source expression."""
        return erfc_profile(
            x_cm,
            surface_concentration_cm3=self.surface_concentration_cm3,
            D_cm2_per_s=self.D_cm2_per_s,
            time_s=self.time_s,
        )

    __call__ = concentration_at

    def junction_depth_cm(self, background_concentration_cm3: float) -> float:
        """Return x_j in cm where C(x_j,t) equals the background C_B."""
        return junction_depth_cm(
            self.surface_concentration_cm3,
            background_concentration_cm3,
            self.D_cm2_per_s,
            self.time_s,
        )


@dataclass(frozen=True)
class PredepositionResult:
    """Returned D, erfc profile and dose Q for one predeposition step."""

    species: str
    temperature_c: float
    time_s: float
    surface_concentration_cm3: float
    D_cm2_per_s: float
    Q_cm2: float
    profile: ErfcProfile
    regime: str
    source: str


def predeposition(
    temperature_c: float,
    time_s: float,
    species: str,
    surface_concentration_cm3: float,
) -> PredepositionResult:
    """Return diffusivity D, erfc profile and dose Q for a predeposition step.

    Takes temperature in C, time in s, dopant species (B, P or As) and the
    surface concentration C_s in cm^-3. D is computed from the Arrhenius row
    for the species (D05 s19-s20; Plummer Table 7.3, p. 349), the profile is
    C(x,t) = C_s * erfc(x / (2 sqrt(D t))) and the dose is
    Q = 2 C_s sqrt(D t / pi) (D05 s11-s12; Plummer Ch. 7 sections 7.2.5 to
    7.2.9; constants.md sections 2.2 and 4.6-4.7).

    The implemented branch is the constant-source (unlimited source)
    predeposition: surface held at C_s, semi-infinite wafer, intrinsic
    constant D, no surface loss. The limited-source Gaussian drive-in is a
    separate branch outside this module.
    """
    _require_positive("surface_concentration_cm3", surface_concentration_cm3)
    _require_nonnegative("time_s", time_s)
    D = diffusivity(species, temperature_c)
    Q = predeposition_dose(surface_concentration_cm3, D, time_s)
    profile = ErfcProfile(
        surface_concentration_cm3=surface_concentration_cm3,
        D_cm2_per_s=D,
        time_s=time_s,
        regime=CONSTANT_SOURCE_REGIME,
        source=(
            "D05 s11-s12; Plummer Ch. 7 sections 7.2.5-7.2.9; "
            "constants.md section 2.2 Case I"
        ),
    )
    return PredepositionResult(
        species=species,
        temperature_c=float(temperature_c),
        time_s=float(time_s),
        surface_concentration_cm3=surface_concentration_cm3,
        D_cm2_per_s=D,
        Q_cm2=Q,
        profile=profile,
        regime=CONSTANT_SOURCE_REGIME,
        source=(
            "D05 s11-s12, s19-s20; Plummer Ch. 7 sections 7.2.5-7.2.9 "
            "Table 7.3 p. 349; constants.md sections 2.2 and 4.6-4.7"
        ),
    )
