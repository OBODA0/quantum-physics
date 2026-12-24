"""Antigen-antibody bio-recognition model for Human IgG / Anti-Human IgG.

Models a Kretschmer gold sensor surface functionalized with:
1. An immobilized antigen layer: 11-mercaptoundecanoic acid (11-MUA) SAM plus
   covalently immobilized Human IgG (antigen), fixed optical thickness.
2. A target antibody binding adlayer: Anti-Human IgG (antibody) captured from
   aqueous PBS solution according to a 1:1 Langmuir equilibrium isotherm.
"""

from __future__ import annotations

from dataclasses import dataclass

# Immobilized 11-MUA SAM + Human IgG antigen baseline layer
IMMOBILIZED_THICKNESS_NM = 6.0
IMMOBILIZED_REFRACTIVE_INDEX = 1.41

# Target Anti-Human IgG antibody binding adlayer parameters
ANTIBODY_PAIR_NAME = "Human IgG (antigen) / Anti-Human IgG (antibody)"
ANTIBODY_THICKNESS_NM = 10.0  # Typical IgG monolayer thickness (~10-12 nm)
DEFAULT_KD_NM = 25.0          # Equilibrium dissociation constant (nM)
PROTEIN_N_SATURATED = 1.45    # Hydrated close-packed IgG monolayer refractive index
GAMMA_MAX_NG_MM2 = 6.5        # Saturated IgG surface mass density (ng/mm^2)
DN_DC_CM3_G = 0.185           # Standard protein refractive index increment (cm^3/g)


@dataclass(frozen=True)
class BiolayerState:
    """Optical and biochemical state of the immobilized antigen-antibody interface."""

    concentration_nm: float
    kd_nm: float
    coverage: float
    surface_mass_ng_mm2: float
    n_immobilized: float
    d_immobilized_nm: float
    n_antibody: float
    d_antibody_nm: float


def langmuir_coverage(concentration_nm: float, kd_nm: float = DEFAULT_KD_NM) -> float:
    """Return 1:1 Langmuir equilibrium fractional surface coverage theta in [0, 1)."""
    if concentration_nm < 0.0:
        raise ValueError(f"concentration_nm must be >= 0, got {concentration_nm}")
    if kd_nm <= 0.0:
        raise ValueError(f"kd_nm must be > 0, got {kd_nm}")
    if concentration_nm == 0.0:
        return 0.0
    return float(concentration_nm / (concentration_nm + kd_nm))


def antibody_layer_state(
    concentration_nm: float,
    n_buffer: float,
    kd_nm: float = DEFAULT_KD_NM,
    d_antibody_nm: float = ANTIBODY_THICKNESS_NM,
    n_saturated: float = PROTEIN_N_SATURATED,
) -> BiolayerState:
    """Compute effective refractive index and surface mass of bound Anti-Human IgG."""
    cov = langmuir_coverage(concentration_nm, kd_nm=kd_nm)
    n_ab = n_buffer + cov * (n_saturated - n_buffer)
    mass = GAMMA_MAX_NG_MM2 * cov
    return BiolayerState(
        concentration_nm=float(concentration_nm),
        kd_nm=float(kd_nm),
        coverage=cov,
        surface_mass_ng_mm2=mass,
        n_immobilized=IMMOBILIZED_REFRACTIVE_INDEX,
        d_immobilized_nm=IMMOBILIZED_THICKNESS_NM,
        n_antibody=float(n_ab),
        d_antibody_nm=float(d_antibody_nm),
    )
