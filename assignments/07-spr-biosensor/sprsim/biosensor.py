"""Antigen-antibody bio-recognition model for Human IgG / Anti-Human IgG.

Models a Kretschmer gold sensor surface functionalized with:
1. An immobilized antigen layer: 11-mercaptoundecanoic acid (11-MUA) SAM (~1.5 nm)
   plus covalently immobilized Human IgG antigen (~4.5 nm effective thickness),
   modeled as a fixed 6.0 nm optical layer (n = 1.41) carrying an immobilized
   antigen surface density Gamma_ag = 2.0 ng/mm^2 (typical flat-on IgG monolayer).
2. A target antibody binding adlayer: Anti-Human IgG (MW ~ 150 kDa, MW ratio = 1.0
   relative to Human IgG) captured from aqueous PBS solution according to a 1:1
   Langmuir equilibrium isotherm into a 10.0 nm monolayer.

Stoichiometric consistency:
    Gamma_ab_max = stoichiometry * mw_ratio * Gamma_ag
    Gamma_ab(C)  = coverage(C) * Gamma_ab_max
    n_sat(lam)   = n_buf(lam) + Gamma_ab_max * (dn/dc) / d_ab   [de Feijter, 1978]
    n_ab(C, lam) = n_buf(lam) + coverage(C) * (n_sat(lam) - n_buf(lam))
"""

from __future__ import annotations

from dataclasses import dataclass

# Immobilized 11-MUA SAM (~1.5 nm) + Human IgG antigen baseline layer
IMMOBILIZED_THICKNESS_NM = 6.0
IMMOBILIZED_REFRACTIVE_INDEX = 1.41
DEFAULT_ANTIGEN_MASS_NG_MM2 = 2.0  # Realistic immobilized Human IgG monolayer density

# Target Anti-Human IgG antibody binding adlayer parameters
ANTIBODY_PAIR_NAME = "Human IgG (antigen) / Anti-Human IgG (antibody)"
ANTIBODY_THICKNESS_NM = 10.0  # Tilted/end-on IgG monolayer thickness (~10 nm)
DEFAULT_KD_NM = 25.0          # Equilibrium dissociation constant (nM)
DEFAULT_STOICHIOMETRY = 1.0   # Bound antibody molecules per immobilized antigen (Ab/Ag)
MW_RATIO_AB_TO_AG = 1.0       # Both Human IgG and Anti-Human IgG are ~150 kDa
DN_DC_CM3_G = 0.185           # Standard globular protein refractive index increment (cm^3/g)


@dataclass(frozen=True)
class BiolayerState:
    """Optical and biochemical state of the immobilized antigen-antibody interface."""

    concentration_nm: float
    kd_nm: float
    stoichiometry: float
    antigen_mass_ng_mm2: float
    max_antibody_mass_ng_mm2: float
    coverage: float
    surface_mass_ng_mm2: float
    n_immobilized: float
    d_immobilized_nm: float
    n_saturated: float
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

    Gamma [ng/mm^2] = d_layer_nm * (n_layer - n_buffer) / dn_dc_cm3_g.
    """
    delta_n = max(0.0, float(n_layer) - float(n_buffer))
    return float(d_layer_nm * delta_n / dn_dc_cm3_g)


def saturated_antibody_index(
    n_buffer: float,
    stoichiometry: float = DEFAULT_STOICHIOMETRY,
    antigen_mass_ng_mm2: float = DEFAULT_ANTIGEN_MASS_NG_MM2,
    mw_ratio: float = MW_RATIO_AB_TO_AG,
    d_antibody_nm: float = ANTIBODY_THICKNESS_NM,
    dn_dc_cm3_g: float = DN_DC_CM3_G,
) -> float:
    """Derive saturated antibody adlayer refractive index from stoichiometry via de Feijter."""
    if stoichiometry <= 0.0:
        raise ValueError(f"stoichiometry must be > 0, got {stoichiometry}")
    if antigen_mass_ng_mm2 <= 0.0:
        raise ValueError(f"antigen_mass_ng_mm2 must be > 0, got {antigen_mass_ng_mm2}")
    gamma_max = stoichiometry * mw_ratio * antigen_mass_ng_mm2
    return float(n_buffer + (gamma_max * dn_dc_cm3_g) / d_antibody_nm)


def antibody_layer_state(
    concentration_nm: float,
    n_buffer: float,
    kd_nm: float = DEFAULT_KD_NM,
    stoichiometry: float = DEFAULT_STOICHIOMETRY,
    antigen_mass_ng_mm2: float = DEFAULT_ANTIGEN_MASS_NG_MM2,
    mw_ratio: float = MW_RATIO_AB_TO_AG,
    d_antibody_nm: float = ANTIBODY_THICKNESS_NM,
    dn_dc_cm3_g: float = DN_DC_CM3_G,
) -> BiolayerState:
    """Compute stoichiometrically consistent effective index and de Feijter surface mass."""
    cov = langmuir_coverage(concentration_nm, kd_nm=kd_nm)
    gamma_max = float(stoichiometry * mw_ratio * antigen_mass_ng_mm2)
    n_sat = saturated_antibody_index(
        n_buffer=n_buffer,
        stoichiometry=stoichiometry,
        antigen_mass_ng_mm2=antigen_mass_ng_mm2,
        mw_ratio=mw_ratio,
        d_antibody_nm=d_antibody_nm,
        dn_dc_cm3_g=dn_dc_cm3_g,
    )
    n_ab = float(n_buffer + cov * (n_sat - n_buffer))
    mass = de_feijter_surface_mass_ng_mm2(
        d_antibody_nm, n_ab, n_buffer, dn_dc_cm3_g=dn_dc_cm3_g
    )
    return BiolayerState(
        concentration_nm=float(concentration_nm),
        kd_nm=float(kd_nm),
        stoichiometry=float(stoichiometry),
        antigen_mass_ng_mm2=float(antigen_mass_ng_mm2),
        max_antibody_mass_ng_mm2=gamma_max,
        coverage=cov,
        surface_mass_ng_mm2=mass,
        n_immobilized=IMMOBILIZED_REFRACTIVE_INDEX,
        d_immobilized_nm=IMMOBILIZED_THICKNESS_NM,
        n_saturated=n_sat,
        n_antibody=n_ab,
        d_antibody_nm=float(d_antibody_nm),
    )
