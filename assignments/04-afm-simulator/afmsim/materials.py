"""Material mechanical and van der Waals models for the AFM simulator.

Defines an isotropic polycrystalline silicon AFM probe (Hopcroft et al., 2010)
and two classroom surface presets (``hard`` fused silica and ``soft`` LDPE
thermoplastic polymer), along with the Israelachvili Hamaker combining rule
A_12 = sqrt(A_tip * A_surf).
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
    """Mechanical, yield, and van der Waals properties of a sample surface."""

    key: str
    label: str
    reference_material: str
    youngs_modulus_pa: float
    poissons_ratio: float
    yield_strength_mpa: float
    hamaker_j: float

    @property
    def youngs_modulus_gpa(self) -> float:
        """Young's modulus in GPa."""
        return self.youngs_modulus_pa * 1.0e-9

    @property
    def youngs_modulus_mpa(self) -> float:
        """Young's modulus in MPa."""
        return self.youngs_modulus_pa * 1.0e-6


# Isotropic polycrystalline silicon approximation (Hopcroft et al., 2010)
# Bulk silicon Hamaker constant across vacuum: ~18.65e-20 J (MEMS/AFM literature)
SILICON_TIP = TipMaterial(
    name="Silicon (isotropic poly-Si)",
    youngs_modulus_pa=160.0e9,
    poissons_ratio=0.22,
    hamaker_j=18.65e-20,
)


SURFACES: dict[str, SurfaceMaterial] = {
    "hard": SurfaceMaterial(
        key="hard",
        label="Hard Surface (Fused Silica / SiO2)",
        reference_material="Fused Silica (SiO2)",
        youngs_modulus_pa=72.0e9,
        poissons_ratio=0.17,
        yield_strength_mpa=7000.0,  # ~7 GPa compressive elastic limit
        hamaker_j=6.5e-20,          # Israelachvili (2011) / Bergstrom (1997)
    ),
    "soft": SurfaceMaterial(
        key="soft",
        label="Soft Surface (Soft Thermoplastic / LDPE)",
        reference_material="Soft Thermoplastic Polymer (LDPE)",
        youngs_modulus_pa=120.0e6,
        poissons_ratio=0.42,
        yield_strength_mpa=12.0,    # Typical LDPE yield strength (~10-15 MPa)
        hamaker_j=5.0e-20,          # Hydrocarbon polymer (Israelachvili 2011)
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

    A_12 = sqrt(A_tip * A_surface) across air/vacuum (Israelachvili 2011).
    """
    return math.sqrt(float(tip.hamaker_j) * float(surface.hamaker_j))


REFERENCE_HAMAKER_J: float = effective_hamaker_j(SURFACES["hard"], SILICON_TIP)
