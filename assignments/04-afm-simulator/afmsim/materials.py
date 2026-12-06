"""Material mechanical and van der Waals models for the AFM simulator.

Defines an isotropic silicon AFM probe (Hopcroft et al., 2010) and two
classroom surface presets (``hard`` fused silica and ``soft`` LDPE-like
thermoplastic polymer), along with the Lifshitz/Israelachvili Hamaker
combining rule A_12 = sqrt(A_11 * A_22).
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class TipMaterial:
    """Elastic and van der Waals properties of the AFM cantilever tip."""

    name: str
    youngs_modulus_pa: float
    poissons_ratio: float
    hamaker_j: float


@dataclass(frozen=True)
class SurfaceMaterial:
    """Mechanical and van der Waals properties of a sample surface."""

    key: str
    label: str
    reference_material: str
    youngs_modulus_pa: float
    poissons_ratio: float
    hamaker_j: float

    @property
    def youngs_modulus_gpa(self) -> float:
        """Young's modulus in GPa."""
        return self.youngs_modulus_pa * 1.0e-9

    @property
    def youngs_modulus_mpa(self) -> float:
        """Young's modulus in MPa."""
        return self.youngs_modulus_pa * 1.0e-6


# Isotropic silicon approximation (Hopcroft et al., JMEMS 2010: E=160 GPa, nu=0.22)
# Bulk silicon Hamaker constant across vacuum: ~18.65e-20 J (Israelachvili 2011)
SILICON_TIP = TipMaterial(
    name="Silicon (Si, isotropic)",
    youngs_modulus_pa=160.0e9,
    poissons_ratio=0.22,
    hamaker_j=18.65e-20,
)


SURFACES: dict[str, SurfaceMaterial] = {
    "hard": SurfaceMaterial(
        key="hard",
        label="Hard Surface (Fused Silica / SiO2)",
        reference_material="Fused Silica (SiO2)",
        youngs_modulus_pa=72.0e9,   # 72 GPa
        poissons_ratio=0.17,
        hamaker_j=6.5e-20,          # Israelachvili (2011) across vacuum
    ),
    "soft": SurfaceMaterial(
        key="soft",
        label="Soft Surface (Soft Thermoplastic / LDPE)",
        reference_material="Soft Thermoplastic Polymer (LDPE)",
        youngs_modulus_pa=120.0e6,  # 120 MPa realistic LDPE/soft polymer
        poissons_ratio=0.42,
        hamaker_j=5.0e-20,          # Hydrocarbon polymer across vacuum
    ),
}


def get_surface_material(key: str) -> SurfaceMaterial:
    """Return a SurfaceMaterial by key ('hard' or 'soft')."""
    norm = key.strip().lower()
    if norm not in SURFACES:
        valid = ", ".join(sorted(SURFACES))
        raise ValueError(f"Unknown surface '{key}'. Choose from: {valid}.")
    return SURFACES[norm]


def list_surfaces() -> list[str]:
    """Return available surface type keys."""
    return list(SURFACES.keys())


def reduced_modulus_pa(
    surface: SurfaceMaterial,
    tip: TipMaterial = SILICON_TIP,
) -> float:
    """Compute the Hertzian effective (reduced) contact modulus E* in Pa.

    1 / E* = (1 - nu_s^2) / E_s + (1 - nu_t^2) / E_t
    """
    inv_e_star = (
        (1.0 - surface.poissons_ratio ** 2) / surface.youngs_modulus_pa
        + (1.0 - tip.poissons_ratio ** 2) / tip.youngs_modulus_pa
    )
    return 1.0 / inv_e_star


def effective_hamaker_j(
    surface: SurfaceMaterial,
    tip: TipMaterial = SILICON_TIP,
) -> float:
    """Compute effective tip-sample Hamaker constant via combining rule.

    A_12 = sqrt(A_tip * A_surface) across vacuum/air (Israelachvili 2011).
    """
    return math.sqrt(float(tip.hamaker_j) * float(surface.hamaker_j))
