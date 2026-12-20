"""Limited-source Gaussian drive-in and thermal-budget accumulation.

This module implements the drive-in half of the dopant diffusion kernel for
ticket #175. It reuses the predeposition dose and the intrinsic diffusivity
D(T) from `fabsim.diffusion`, so no diffusivity constant is repeated here.
The expressions are from D05 (2026 EE4005 05 Dopant Introduction) s15,
s19-s20 and s22, and from Plummer, Deal and Griffin, *Silicon VLSI
Technology*, Chapter 7, sections 7.2.5 to 7.2.9, Table 7.3 (p. 349). The
constants are the rows of the constants table on `research/p2-constants` at
2de7091, `project-fabrication-sim/constants.md`, sections 1.1, 1.3, 2.2 and
4.8-4.9. Deal and Grove 1965 covers thermal oxidation only and is not a
source for these expressions.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
import math

from .diffusion import diffusivity

# The implemented branch is the limited-source (fixed dose Q) drive-in: the
# total dose is fixed, no dopant leaves through the surface, and the initial
# profile is shallow enough to treat as a surface delta function. The other
# branch, constant-source predeposition, is in fabsim.diffusion.
# Source: D05 s15; constants.md section 2.2 Case II.
LIMITED_SOURCE_REGIME = "limited-source (fixed dose Q, Gaussian drive-in)"

# Source for the Gaussian profile and its junction condition.
# Source: D05 s15, s19-s20; Plummer Ch. 7 sections 7.2.5-7.2.9 Table 7.3
# p. 349; constants.md section 2.2 Case II and section 4.8.
GAUSSIAN_SOURCE = (
    "D05 s15, s19-s20; Plummer Ch. 7 sections 7.2.5-7.2.9 "
    "Table 7.3 p. 349; constants.md section 2.2 Case II"
)

# Branch criterion for the Gaussian junction. C(0,t) is the surface
# concentration Q / sqrt(pi * D * t), not the solid solubility C_s of the
# predeposition branch. Source: D05 s15; constants.md section 2.2 Case II.
JUNCTION_BRANCH_CRITERION = (
    "junction exists only for 0 < C_B < C(0,t) = Q/sqrt(pi*D*t); "
    "C_B >= C(0,t) has no junction"
)

# Source for the thermal-budget sum and effective diffusion length.
# Source: D05 s22; constants.md sections 2.2 and 4.9.
THERMAL_BUDGET_SOURCE = "D05 s22; constants.md sections 2.2 and 4.9"


def _require_finite(name: str, value: float) -> None:
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number; got {value!r}")


def _require_positive(name: str, value: float) -> None:
    if not math.isfinite(value) or value <= 0.0:
        raise ValueError(f"{name} must be a finite positive number; got {value!r}")


def _require_nonnegative(name: str, value: float) -> None:
    if not math.isfinite(value) or value < 0.0:
        raise ValueError(f"{name} must be a finite nonnegative number; got {value!r}")


def surface_concentration_cm3(
    dose_cm2: float,
    D_cm2_per_s: float,
    time_s: float,
) -> float:
    """Return the Gaussian drive-in surface concentration C(0,t) in cm^-3.

    Expression (D05 s15, s19-s20; Plummer Ch. 7 sections 7.2.5-7.2.9
    Table 7.3, p. 349; constants.md section 2.2 Case II):

        C(0,t) = Q / sqrt(pi * D * t)

    The branch is the limited-source (fixed dose Q) drive-in, valid when the
    total dose is fixed, no dopant leaves through the surface, D is constant
    and intrinsic, and the initial profile is shallow enough to treat as a
    surface delta function (sqrt(D1*t1) much smaller than sqrt(D2*t2) for a
    two-step process). time_s must be positive because C(0,t) diverges as the
    initial delta profile at t = 0.
    """
    _require_positive("dose_cm2", dose_cm2)
    _require_positive("D_cm2_per_s", D_cm2_per_s)
    _require_positive("time_s", time_s)
    return dose_cm2 / math.sqrt(math.pi * D_cm2_per_s * time_s)


def gaussian_profile(
    x_cm: float,
    *,
    dose_cm2: float,
    D_cm2_per_s: float,
    time_s: float,
) -> float:
    """Return the limited-source drive-in concentration C(x,t) in cm^-3.

    Expression (D05 s15, s19-s20; Plummer Ch. 7 sections 7.2.5-7.2.9
    Table 7.3, p. 349; constants.md section 2.2 Case II and section 4.8):

        C(x,t) = Q / sqrt(pi * D * t) * exp(-x^2 / (4 * D * t))
               = C(0,t) * exp(-(x / (2 * sqrt(D * t)))^2)

    The branch is the limited-source (fixed dose Q) drive-in: total dose Q
    is fixed, no dopant leaves through the surface, D is constant and
    intrinsic, and the initial profile is shallow enough to treat as a
    surface delta function. The profile is defined for x >= 0 on a
    semi-infinite wafer; negative x raises ValueError. time_s must be
    positive because the t = 0 profile is a zero-width delta at the surface.
    """
    _require_positive("dose_cm2", dose_cm2)
    _require_positive("D_cm2_per_s", D_cm2_per_s)
    _require_positive("time_s", time_s)
    _require_finite("x_cm", x_cm)
    if x_cm < 0.0:
        raise ValueError(
            f"x_cm must be nonnegative for the semi-infinite profile; got {x_cm!r}"
        )
    Dt = D_cm2_per_s * time_s
    prefactor = dose_cm2 / math.sqrt(math.pi * Dt)
    return prefactor * math.exp(-(x_cm * x_cm) / (4.0 * Dt))


def drivein_junction_depth_cm(
    dose_cm2: float,
    background_concentration_cm3: float,
    D_cm2_per_s: float,
    time_s: float,
) -> float:
    """Return the Gaussian drive-in junction depth x_j in cm.

    The junction is where C(x_j,t) = C_B (D05 s15, s19-s20; Plummer Ch. 7
    sections 7.2.5-7.2.9 Table 7.3, p. 349; constants.md section 2.2 Case II
    and section 4.8):

        C_B = C(0,t) * exp(-(x_j / (2 * sqrt(D * t)))^2)
        x_j = 2 * sqrt(D * t) * sqrt(ln(C(0,t) / C_B))

    with C(0,t) = Q / sqrt(pi * D * t). Branch criterion: a junction exists
    only when 0 < C_B < C(0,t). C(0,t) is the limited-source surface
    concentration, not the solid solubility C_s of the predeposition branch.
    If C_B >= C(0,t) the profile is at or below the background everywhere and
    ValueError is raised; if C_B <= 0 the background is invalid. time_s must
    be positive because C(0,t) diverges at t = 0.
    """
    _require_positive("dose_cm2", dose_cm2)
    _require_positive("background_concentration_cm3", background_concentration_cm3)
    _require_positive("D_cm2_per_s", D_cm2_per_s)
    _require_positive("time_s", time_s)
    surface_concentration = surface_concentration_cm3(
        dose_cm2, D_cm2_per_s, time_s
    )
    if background_concentration_cm3 >= surface_concentration:
        raise ValueError(
            "no junction: background concentration C_B must be below the "
            "drive-in surface concentration C(0,t) = Q/sqrt(pi*D*t); "
            f"got C_B={background_concentration_cm3!r}, "
            f"C(0,t)={surface_concentration!r}"
        )
    ratio = surface_concentration / background_concentration_cm3
    return 2.0 * math.sqrt(D_cm2_per_s * time_s) * math.sqrt(math.log(ratio))


@dataclass(frozen=True)
class GaussianProfile:
    """Limited-source Gaussian profile C(x,t) = Q/sqrt(pi*Dt) exp(-x^2/(4Dt))."""

    dose_cm2: float
    D_cm2_per_s: float
    time_s: float
    regime: str
    source: str

    @property
    def diffusion_length_cm(self) -> float:
        """Return sqrt(D * t) in cm."""
        return math.sqrt(self.D_cm2_per_s * self.time_s)

    @property
    def surface_concentration_cm3(self) -> float:
        """Return C(0,t) = Q / sqrt(pi * D * t) in cm^-3."""
        return surface_concentration_cm3(
            self.dose_cm2, self.D_cm2_per_s, self.time_s
        )

    def concentration_at(self, x_cm: float) -> float:
        """Return C(x,t) in cm^-3 using the Gaussian limited-source expression."""
        return gaussian_profile(
            x_cm,
            dose_cm2=self.dose_cm2,
            D_cm2_per_s=self.D_cm2_per_s,
            time_s=self.time_s,
        )

    __call__ = concentration_at

    def junction_depth_cm(self, background_concentration_cm3: float) -> float:
        """Return x_j in cm where C(x_j,t) equals the background C_B."""
        return drivein_junction_depth_cm(
            self.dose_cm2,
            background_concentration_cm3,
            self.D_cm2_per_s,
            self.time_s,
        )


@dataclass(frozen=True)
class DriveInResult:
    """Returned D, Gaussian profile and surface concentration for one drive-in step."""

    species: str
    temperature_c: float
    time_s: float
    dose_cm2: float
    D_cm2_per_s: float
    surface_concentration_cm3: float
    profile: GaussianProfile
    regime: str
    source: str

    @property
    def diffusion_length_cm(self) -> float:
        """Return sqrt(D * t) in cm for this drive-in step."""
        return self.profile.diffusion_length_cm


def drivein(
    temperature_c: float,
    time_s: float,
    species: str,
    dose_cm2: float,
) -> DriveInResult:
    """Return diffusivity D, Gaussian profile and C(0,t) for a drive-in step.

    Takes temperature in C, time in s, dopant species (B, P or As) and the
    inherited predeposition dose Q in cm^-2. D(T) comes from
    `fabsim.diffusion.diffusivity` (D05 s19-s20; Plummer Table 7.3, p. 349;
    constants.md section 1.3). The profile is
    C(x,t) = Q/sqrt(pi*D*t) * exp(-x^2/(4*D*t)) and the surface concentration
    is C(0,t) = Q/sqrt(pi*D*t) (D05 s15, s19-s20; Plummer Ch. 7 sections
    7.2.5-7.2.9; constants.md section 2.2 Case II and section 4.8).

    The implemented branch is the limited-source (fixed dose Q) Gaussian
    drive-in: total dose Q is fixed, no dopant leaves through the surface,
    D is constant and intrinsic, and the initial predeposition profile is
    shallow enough to treat as a surface delta function.
    """
    _require_positive("dose_cm2", dose_cm2)
    _require_positive("time_s", time_s)
    D = diffusivity(species, temperature_c)
    surface_concentration = surface_concentration_cm3(dose_cm2, D, time_s)
    profile = GaussianProfile(
        dose_cm2=dose_cm2,
        D_cm2_per_s=D,
        time_s=time_s,
        regime=LIMITED_SOURCE_REGIME,
        source=GAUSSIAN_SOURCE,
    )
    return DriveInResult(
        species=species,
        temperature_c=float(temperature_c),
        time_s=float(time_s),
        dose_cm2=dose_cm2,
        D_cm2_per_s=D,
        surface_concentration_cm3=surface_concentration,
        profile=profile,
        regime=LIMITED_SOURCE_REGIME,
        source=(
            "D05 s15, s19-s20, s22; Plummer Ch. 7 sections 7.2.5-7.2.9 "
            "Table 7.3 p. 349; constants.md sections 2.2, 4.8-4.9"
        ),
    )


@dataclass(frozen=True)
class ThermalBudgetStep:
    """One thermal step with its D(T), D*t product and diffusion length."""

    species: str
    temperature_c: float
    time_s: float
    D_cm2_per_s: float
    source: str

    @property
    def Dt_cm2(self) -> float:
        """Return D * t in cm^2 for this step."""
        return self.D_cm2_per_s * self.time_s

    @property
    def diffusion_length_cm(self) -> float:
        """Return sqrt(D * t) in cm for this step."""
        return math.sqrt(self.Dt_cm2)


def thermal_budget_step(
    species: str,
    temperature_c: float,
    time_s: float,
) -> ThermalBudgetStep:
    """Return one thermal-budget step with D(T), D*t and sqrt(D*t).

    Expression (D05 s22; constants.md sections 2.2 and 4.9):

        Dt_step = D(T) * t
        diffusion_length_step = sqrt(D * t)

    D(T) comes from `fabsim.diffusion.diffusivity` (D05 s19-s20; Plummer
    Table 7.3, p. 349; constants.md section 1.3). time_s must be nonnegative:
    a zero-time step contributes zero diffusivity-time but still evaluates
    D(T) and checks the temperature range.
    """
    _require_nonnegative("time_s", time_s)
    D = diffusivity(species, temperature_c)
    return ThermalBudgetStep(
        species=species,
        temperature_c=float(temperature_c),
        time_s=float(time_s),
        D_cm2_per_s=D,
        source=THERMAL_BUDGET_SOURCE,
    )


@dataclass(frozen=True)
class ThermalBudget:
    """Multi-step thermal budget (Dt)_eff = sum D_i t_i and sqrt((Dt)_eff)."""

    species: str
    steps: tuple[ThermalBudgetStep, ...]
    Dt_cm2: float
    diffusion_length_cm: float
    source: str


def thermal_budget(
    species: str,
    steps: Sequence[tuple[float, float]],
) -> ThermalBudget:
    """Return the multi-step thermal budget and effective diffusion length.

    Takes one species and a sequence of (temperature_c, time_s) pairs.
    Expression (D05 s22; constants.md sections 2.2 and 4.9):

        (Dt)_eff = sum_i D_i * t_i
        sqrt((Dt)_eff) = sqrt(sum_i D_i * t_i)

    and at constant T, (Dt)_eff = D(T) * sum_i t_i. Each step keeps its own
    sqrt(D_i * t_i). Because D(T) is exponential in 1/T, the highest
    temperature step dominates the sum (D05 s22; constants.md section 2.2).
    Empty steps raise ValueError. A step's time_s may be zero.
    """
    step_list = tuple(
        thermal_budget_step(species, temperature_c, time_s)
        for temperature_c, time_s in steps
    )
    if not step_list:
        raise ValueError("steps must contain at least one (temperature_c, time_s) pair")
    Dt_total = math.fsum(step.Dt_cm2 for step in step_list)
    return ThermalBudget(
        species=species,
        steps=step_list,
        Dt_cm2=Dt_total,
        diffusion_length_cm=math.sqrt(Dt_total),
        source=THERMAL_BUDGET_SOURCE,
    )
