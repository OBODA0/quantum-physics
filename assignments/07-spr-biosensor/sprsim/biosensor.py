"""Antigen-antibody bio-recognition model for Human IgG / Anti-Human IgG.

Models a Kretschmer gold sensor surface functionalized with:
1. An immobilized antigen layer: 11-mercaptoundecanoic acid (11-MUA) SAM (~1.5 nm)
   plus covalently immobilized Human IgG (antigen, ~4.5 nm effective hydrated
   thickness), modeled as a fixed 6.0 nm optical layer (n = 1.41).
2. A target antibody binding adlayer: Anti-Human IgG captured from aqueous PBS
   solution according to a 1:1 Langmuir equilibrium isotherm into a 10.0 nm
   monolayer (consistent with IgG molecular dimensions ~14.5 x 8.5 x 4.0 nm).

Bound antibody surface mass density Gamma(C) is derived directly from the
de Feijter relation (de Feijter et al., Biopolymers 17, 1759, 1978):
    Gamma = d_ab * (n_ab - n_buf) / (dn/dc)
using dn/dc = 0.185 cm^3/g.
"""

from __future__ import annotations

from dataclasses import dataclass

# Immobilized 11-MUA SAM (~1.5 nm) + Human IgG antigen baseline layer
IMMOBILIZED_THICKNESS_NM = 6.0
IMMOBILIZED_REFRACTIVE_INDEX = 1.41

# Target Anti-Human IgG antibody binding adlayer parameters
ANTIBODY_PAIR_NAME = "Human IgG (antigen) / Anti-Human IgG (antibody)"
ANTIBODY_THICKNESS_NM = 10.0  # Tilted/end-on IgG monolayer thickness (~10 nm)
DEFAULT_KD_NM = 25.0          # Equilibrium dissociation constant (nM)
PROTEIN_N_SATURATED = 1.45    # Hydrated close-packed protein monolayer index (Jung 1998)
DN_DC_CM3_G = 0.185           # Standard globular protein refractive index increment (cm^3/g)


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


def de_feijter_surface_mass_ng_mm2(
    d_layer_nm: float,
    n_layer: float,
    n_buffer: float,
    dn_dc_cm3_g: float = DN_DC_CM3_G,
) -> float:
    """Compute adsorbed surface mass density (ng/mm^2) via the de Feijter equation.

    Gamma [g/cm^2] = d [cm] * (n_layer - n_buffer) / (dn/dc [cm^3/g]).
    Converting d_layer_nm to cm (1e-7) and g/cm^2 to ng/mm^2 (1e7) cancels the
    powers of ten cleanly: Gamma [ng/mm^2] = d_layer_nm * (n_layer - n_buffer) / dn_dc_cm3_g.
    """
    delta_n = max(0.0, float(n_layer) - float(n_buffer))
    return float(d_layer_nm * delta_n / dn_dc_cm3_g)


def antibody_layer_state(
    concentration_nm: float,
    n_buffer: float,
    kd_nm: float = DEFAULT_KD_NM,
    d_antibody_nm: float = ANTIBODY_THICKNESS_NM,
    n_saturated: float = PROTEIN_N_SATURATED,
    dn_dc_cm3_g: float = DN_DC_CM3_G,
) -> BiolayerState:
    """Compute effective refractive index and de Feijter surface mass of bound Anti-Human IgG."""
    cov = langmuir_coverage(concentration_nm, kd_nm=kd_nm)
    n_ab = n_buffer + cov * (n_saturated - n_buffer)
    mass = de_feijter_surface_mass_ng_mm2(
        d_antibody_nm, n_ab, n_buffer, dn_dc_cm3_g=dn_dc_cm3_g
    )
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
