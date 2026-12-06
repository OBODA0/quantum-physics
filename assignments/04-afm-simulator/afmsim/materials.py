"""Material mechanical and van der Waals models for the AFM simulator.

Defines the AFM silicon probe and the two classroom surface classes
(``hard`` and ``soft``) with literature-backed Young's moduli, Poisson's
ratios, and Hamaker constants.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TipMaterial:
    """Elastic properties of the AFM cantilever tip."""

    name: str
    youngs_modulus_pa: float
    poissons_ratio: float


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


# Standard single-crystal silicon AFM tip (Hopcroft et al., JMEMS 2010)
SILICON_TIP = TipMaterial(
    name="Silicon (Si)",
    youngs_modulus_pa=169.0e9,
    poissons_ratio=0.22,
)


SURFACES: dict[str, SurfaceMaterial] = {
    "hard": SurfaceMaterial(
        key="hard",
        label="Hard Surface (Fused Silica / SiO2)",
        reference_material="Fused Silica (SiO2)",
        youngs_modulus_pa=72.0e9,   # 72 GPa (CRC / Israelachvili)
        poissons_ratio=0.17,
        hamaker_j=6.5e-20,          # 6.5e-20 J across air/vacuum
    ),
    "soft": SurfaceMaterial(
        key="soft",
        label="Soft Surface (Elastomer / Soft Polymer)",
        reference_material="Soft Elastomer / Polymer Film",
        youngs_modulus_pa=50.0e6,   # 50 MPa representative soft polymer
        poissons_ratio=0.45,
        hamaker_j=4.4e-20,          # 4.4e-20 J across air/vacuum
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
