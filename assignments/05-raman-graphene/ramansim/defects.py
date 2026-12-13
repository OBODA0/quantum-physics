"""Vacancy and large-impurity defect physics for graphene Raman spectroscopy.

Implements the Lucchese et al. (Carbon 2010) Stage 1 -> Stage 2 disorder model
with Cancado et al. (Nano Lett. 2011) E_L^(-4) laser-energy scaling on C_A and
Eckmann et al. (Nano Lett. 2012) defect-type discrimination via I_D / I_D'.

Explicit modeling assumptions:
  1. Defect effects are assumed independent of graphene layer count N (uniform
     defect activation across Bernal layers without interlayer defect coupling).
  2. C_S (Stage-2 structural saturation parameter) is held constant across laser
     energies because Cancado et al. (2011) establish E_L^(-4) scaling only for
     C_A in Stage 1, not for C_S in Stage 2.
  3. "Large impurity %" is defined as the percentage of carbon lattice sites
     covered/perturbed by extended impurity clusters; each cluster occupies
     ``impurity_footprint_sites`` carbon sites (default m_imp = 4.0), so the
     areal density of scattering centres is n_imp = (p_imp/100) * n_C / m_imp.
     Setting impurity_footprint_sites = 1.0 treats each impurity atom as one
     independent scattering centre.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .layers import DISPERSION_D_CM1_PER_EV, DISPERSION_DP_CM1_PER_EV, E_REF_EV
from .optics import DEFAULT_LASER_NM, laser_energy_ev

# Graphene lattice geometry: a_0 = 2.46 Angstrom, 2 C atoms per unit cell
LATTICE_A_NM = 0.246
UNIT_CELL_AREA_NM2 = 0.5 * math.sqrt(3.0) * (LATTICE_A_NM ** 2)
CARBON_DENSITY_NM2 = 2.0 / UNIT_CELL_AREA_NM2  # ~38.18 nm^-2
CARBON_DENSITY_CM2 = CARBON_DENSITY_NM2 * 1.0e14  # ~3.818e15 cm^-2

# Lucchese et al. (Carbon 2010) reference at 514.5 nm (E_L = 2.41 eV)
E_LUCCHESE_EV = laser_energy_ev(514.5)
R_S_VAC_NM = 1.0
R_A_VAC_NM = 3.0
C_A_VAC_REF = 4.2
C_S_VAC = 0.87

# Phenomenological extended/large-impurity parameters:
# Default cluster footprint m_imp = 4 C-sites per scattering centre.
IMPURITY_FOOTPRINT_SITES = 4.0
R_S_IMP_NM = 1.5
R_A_IMP_NM = 3.4
C_A_IMP_REF = 3.1
C_S_IMP = 0.55

# Eckmann et al. (Nano Lett. 2012) characteristic I_D / I_D' ratios
ID_IDP_VACANCY = 7.0
ID_IDP_LARGE_IMPURITY = 3.5


@dataclass(frozen=True)
class DefectResponse:
    """Computed defect-induced modifications to all Raman bands."""

    vacancy_pct: float
    impurity_pct: float
    impurity_footprint_sites: float
    defect_density_cm2: float
    l_d_nm: float
    stage: str
    i_d_i_g: float
    i_dp_i_g: float
    i_d_i_dp_model: float
    i_d_dp_i_g: float
    omega_d_cm1: float
    omega_dp_cm1: float
    omega_d_dp_cm1: float
    delta_omega_g_cm1: float
    delta_omega_2d_cm1: float
    delta_fwhm_g_cm1: float
    delta_fwhm_2d_cm1: float
    fwhm_d_cm1: float
    fwhm_dp_cm1: float
    fwhm_d_dp_cm1: float
    two_d_damping: float
    gaussian_fraction: float


def _lucchese_id_ig(
    n_d_nm2: float,
    r_s_nm: float,
    r_a_nm: float,
    c_a: float,
    c_s: float,
) -> float:
    """Evaluate Lucchese et al. (2010) I_D / I_G from areal density (nm^-2)."""
    if n_d_nm2 <= 0.0:
        return 0.0
    x_s = math.pi * (r_s_nm ** 2) * n_d_nm2
    x_a = math.pi * ((r_a_nm ** 2) - (r_s_nm ** 2)) * n_d_nm2
    pref = c_a * ((r_a_nm ** 2) - (r_s_nm ** 2)) / (
        (r_a_nm ** 2) - 2.0 * (r_s_nm ** 2)
    )
    term_a = pref * (math.exp(-x_s) - math.exp(-x_a))
    term_s = c_s * (1.0 - math.exp(-x_s))
    return max(0.0, term_a + term_s)


def compute_defect_response(
    vacancy_pct: float,
    impurity_pct: float,
    laser_nm: float = DEFAULT_LASER_NM,
    impurity_footprint_sites: float = IMPURITY_FOOTPRINT_SITES,
) -> DefectResponse:
    """Compute Raman band shifts, broadenings, and intensities from defects.

    Parameters
    ----------
    vacancy_pct : float
        Percentage of carbon lattice sites with vacancy defects (0-10%).
    impurity_pct : float
        Percentage of carbon sites covered/perturbed by large impurities (0-10%).
    laser_nm : float
        Excitation wavelength in nm.
    impurity_footprint_sites : float
        Number of carbon lattice sites occupied per impurity scattering centre
        (default 4.0; set to 1.0 for single-site impurity counting).
    """
    if not (0.0 <= vacancy_pct <= 10.0):
        raise ValueError("vacancy_pct must be between 0 and 10")
    if not (0.0 <= impurity_pct <= 10.0):
        raise ValueError("impurity_pct must be between 0 and 10")
    if impurity_footprint_sites <= 0.0:
        raise ValueError("impurity_footprint_sites must be positive")

    e_l = laser_energy_ev(laser_nm)
    delta_e = e_l - E_REF_EV
    # Cancado et al. (Nano Lett. 2011) E_L^(-4) scaling of Stage-1 C_A
    energy_scale = (E_LUCCHESE_EV / e_l) ** 4

    # Areal defect centre densities (nm^-2)
    n_vac_nm2 = (vacancy_pct / 100.0) * CARBON_DENSITY_NM2
    n_imp_nm2 = (impurity_pct / 100.0) * (CARBON_DENSITY_NM2 / impurity_footprint_sites)
    n_tot_nm2 = n_vac_nm2 + n_imp_nm2

    # Base dispersive centers at 532 nm
    omega_d_base = 1345.0 + DISPERSION_D_CM1_PER_EV * delta_e
    omega_dp_base = 1620.0 + DISPERSION_DP_CM1_PER_EV * delta_e

    if n_tot_nm2 <= 0.0:
        return DefectResponse(
            vacancy_pct=0.0,
            impurity_pct=0.0,
            impurity_footprint_sites=impurity_footprint_sites,
            defect_density_cm2=0.0,
            l_d_nm=math.inf,
            stage="Pristine",
            i_d_i_g=0.0,
            i_dp_i_g=0.0,
            i_d_i_dp_model=0.0,
            i_d_dp_i_g=0.0,
            omega_d_cm1=omega_d_base,
            omega_dp_cm1=omega_dp_base,
            omega_d_dp_cm1=omega_d_base + omega_dp_base - 25.0,
            delta_omega_g_cm1=0.0,
            delta_omega_2d_cm1=0.0,
            delta_fwhm_g_cm1=0.0,
            delta_fwhm_2d_cm1=0.0,
            fwhm_d_cm1=26.0,
            fwhm_dp_cm1=14.0,
            fwhm_d_dp_cm1=45.0,
            two_d_damping=1.0,
            gaussian_fraction=0.0,
        )

    l_d_nm = 1.0 / math.sqrt(n_tot_nm2)
    n_tot_cm2 = n_tot_nm2 * 1.0e14

    # Weighted effective Lucchese radii and amplitudes when both defects coexist
    f_vac = n_vac_nm2 / n_tot_nm2
    f_imp = n_imp_nm2 / n_tot_nm2

    r_s_eff = math.sqrt(f_vac * (R_S_VAC_NM ** 2) + f_imp * (R_S_IMP_NM ** 2))
    r_a_eff = math.sqrt(f_vac * (R_A_VAC_NM ** 2) + f_imp * (R_A_IMP_NM ** 2))
    c_a_eff = (f_vac * C_A_VAC_REF + f_imp * C_A_IMP_REF) * energy_scale
    # C_S is kept constant across laser energies (no E_L scaling in Cancado 2011)
    c_s_eff = f_vac * C_S_VAC + f_imp * C_S_IMP

    i_d_i_g = _lucchese_id_ig(n_tot_nm2, r_s_eff, r_a_eff, c_a_eff, c_s_eff)

    # Characteristic I_D / I_D' ratio (Eckmann et al. 2012):
    # Vacancies (~7.0) vs. extended/large impurities (~3.5), slightly reduced
    # deep in Stage 2 as crystalline order collapses.
    base_id_idp = f_vac * ID_IDP_VACANCY + f_imp * ID_IDP_LARGE_IMPURITY
    stage2_factor = 1.0 / (1.0 + 0.15 * math.exp(-l_d_nm / 1.2))
    id_idp = base_id_idp * stage2_factor
    i_dp_i_g = i_d_i_g / id_idp if id_idp > 0.0 else 0.0

    # D+D' combination band scales with defect-activated scattering
    i_d_dp_i_g = 0.14 * min(i_d_i_g, 2.5) * (1.0 - 0.35 * math.exp(-l_d_nm / 1.0))

    # Stage classification (Lucchese 2010: transition around L_D ~ 3.0 nm)
    if l_d_nm >= 3.0:
        stage = "Stage 1 (Low-disorder)"
    elif l_d_nm >= 1.2:
        stage = "Stage 2 (High-disorder)"
    else:
        stage = "Stage 2 (Nanocrystalline)"

    # Phenomenological G-band frequency shift (cm^-1):
    # - Vacancies: mild Stage-1 stiffening (+3 cm^-1), then Ferrari-Robertson
    #   Stage-2 softening down toward ~1565 cm^-1 at high vacancy density.
    # - Large impurities: charge-transfer/local-strain stiffening (Das 2008).
    vac_shift_g = 3.2 * (1.0 - math.exp(-vacancy_pct / 0.25)) - 2.1 * vacancy_pct
    imp_shift_g = 11.5 * (1.0 - math.exp(-impurity_pct / 1.2)) - 0.55 * impurity_pct
    delta_omega_g = vac_shift_g + imp_shift_g

    # Phenomenological 2D frequency shift
    delta_omega_2d = -1.8 * vacancy_pct + 4.5 * (1.0 - math.exp(-impurity_pct / 2.0))

    # D-band slight softening in deep Stage 2
    omega_d = omega_d_base - 1.2 * (vacancy_pct + 0.6 * impurity_pct)
    omega_dp = omega_dp_base - 0.6 * vacancy_pct + 0.8 * impurity_pct
    omega_d_dp = omega_d + omega_dp - 25.0

    # Phonon lifetime broadening (cm^-1)
    p_eff_broad = vacancy_pct + 1.35 * impurity_pct
    delta_fwhm_g = 10.0 * math.sqrt(p_eff_broad) + 4.5 * p_eff_broad
    delta_fwhm_2d = 12.0 * math.sqrt(p_eff_broad) + 5.0 * p_eff_broad
    fwhm_d = 26.0 + 14.0 * math.sqrt(p_eff_broad) + 5.5 * p_eff_broad
    fwhm_dp = 14.0 + 6.0 * math.sqrt(p_eff_broad) + 2.5 * p_eff_broad
    fwhm_d_dp = 45.0 + 16.0 * math.sqrt(p_eff_broad) + 4.0 * p_eff_broad

    # 2D peak-height attenuation with disorder
    area_damaged = math.pi * (r_s_eff ** 2) * n_tot_nm2
    two_d_damping = math.exp(-0.55 * area_damaged) / (
        1.0 + 0.45 * (vacancy_pct + 0.85 * impurity_pct)
    )

    # Pseudo-Voigt Gaussian mixing increases with inhomogeneous disorder (0 -> 0.55)
    gaussian_fraction = 0.55 * (1.0 - math.exp(-p_eff_broad / 3.0))

    return DefectResponse(
        vacancy_pct=vacancy_pct,
        impurity_pct=impurity_pct,
        impurity_footprint_sites=impurity_footprint_sites,
        defect_density_cm2=n_tot_cm2,
        l_d_nm=l_d_nm,
        stage=stage,
        i_d_i_g=i_d_i_g,
        i_dp_i_g=i_dp_i_g,
        i_d_i_dp_model=id_idp,
        i_d_dp_i_g=i_d_dp_i_g,
        omega_d_cm1=omega_d,
        omega_dp_cm1=omega_dp,
        omega_d_dp_cm1=omega_d_dp,
        delta_omega_g_cm1=delta_omega_g,
        delta_omega_2d_cm1=delta_omega_2d,
        delta_fwhm_g_cm1=delta_fwhm_g,
        delta_fwhm_2d_cm1=delta_fwhm_2d,
        fwhm_d_cm1=fwhm_d,
        fwhm_dp_cm1=fwhm_dp,
        fwhm_d_dp_cm1=fwhm_d_dp,
        two_d_damping=two_d_damping,
        gaussian_fraction=gaussian_fraction,
    )
