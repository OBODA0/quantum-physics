"""Hand-check proof for diffusion and thermal-budget cases (#179).

The tool path is the Deck 05 boron example, a constant-source predeposition
at 900 C for 600 s then a limited-source drive-in at 1100 C for 3600 s at
C_B = 1e16 cm^-3, with C_s = 1.3e20 cm^-3. The analytic values are the hand
calculations in constants.md sections 4.7, 4.8 and 4.9 on
`research/p2-constants`, which reproduce the D05 s23-s24 worked example.

Tolerances come from the precision of the quoted constants and answers:
41.8 nm (3 sf) allows +/- 0.05 nm, 1.1e14 cm^-2 (2 sf) allows +/- 0.05e14
cm^-2, the drive-in 1.076 um is set by the 2-sf dose Q = 1.1e14 cm^-2
(+/- 0.05e14 shifts x_j by 0.0044 um), and 227 nm (3 sf) allows +/- 1 nm
for the one-unit spread between the deck's 1.43e-13 and the constants
table's 1.44e-13 cm^2/s D rows.
"""

from __future__ import annotations

import pytest

from fabsim.diffusion import predeposition
from fabsim.drivein import drivein, thermal_budget

# 41.8 nm has three significant figures; half of the last quoted digit
# (0.1 nm) is 0.05 nm. Source: constants.md section 4.7.
PREDEP_JUNCTION_TOLERANCE_NM = 0.05

# 1.1e14 cm^-2 has two significant figures; half of 0.1e14 is 0.05e14.
# Source: constants.md section 4.7.
PREDEP_DOSE_TOLERANCE_CM2 = 5.0e12

# The inherited dose Q = 1.1e14 cm^-2 has two significant figures, so
# Q +/- 0.05e14 moves x_j from 1.0737 um to 1.0824 um, +/- 0.0044 um around
# 1.078 um. The 1.076 um deck quote sits inside +/- 0.005 um of the tool
# value. Sources: constants.md sections 4.7 and 4.8.
DRIVEIN_JUNCTION_TOLERANCE_UM = 0.005

# 227 nm has three significant figures; the last quoted digit is 1 nm.
# The deck's 1.43e-13 cm^2/s (3 sf) and the constants table's 1.44e-13
# cm^2/s (3 sf) rows in constants.md sections 1.3 and 4.9 give 227.0 nm and
# 227.8 nm, a 0.8 nm spread covered by +/- 1 nm.
BUDGET_TOLERANCE_NM = 1.0

# Inputs of the Deck 05 boron example: constants.md sections 4.7-4.9.
PREDEP_TEMPERATURE_C = 900.0
PREDEP_TIME_S = 600.0
SURFACE_CONCENTRATION_CM3 = 1.3e20
BACKGROUND_CONCENTRATION_CM3 = 1.0e16
DRIVEIN_TEMPERATURE_C = 1100.0
DRIVEIN_TIME_S = 3600.0


def test_predeposition_junction_depth_matches_deck05_hand_check() -> None:
    """Predep x_j = 41.8 nm at C_B = 1e16 (constants.md section 4.7).

    Section 4.7 takes C_s = 1.3e20 cm^-3, C_B = 1e16 cm^-3, D = 9.3e-16
    cm^2/s and t = 600 s, giving 2 sqrt(Dt) = 14.94 nm, u = 2.796 and
    x_j = 41.8 nm at three significant figures (D05 s23-s24).
    """
    result = predeposition(
        PREDEP_TEMPERATURE_C,
        PREDEP_TIME_S,
        "B",
        SURFACE_CONCENTRATION_CM3,
    )
    x_j_nm = result.profile.junction_depth_cm(BACKGROUND_CONCENTRATION_CM3) * 1e7
    assert x_j_nm == pytest.approx(41.8, abs=PREDEP_JUNCTION_TOLERANCE_NM)


def test_predeposition_dose_matches_deck05_hand_check() -> None:
    """Predep Q = 1.1e14 cm^-2 at C_s = 1.3e20 (constants.md section 4.7).

    Section 4.7 computes Q = 2 C_s sqrt(Dt/pi) = 1.096e14 cm^-2 and quotes
    1.1e14 cm^-2 at two significant figures (D05 s23-s24).
    """
    result = predeposition(
        PREDEP_TEMPERATURE_C,
        PREDEP_TIME_S,
        "B",
        SURFACE_CONCENTRATION_CM3,
    )
    assert result.Q_cm2 == pytest.approx(1.1e14, abs=PREDEP_DOSE_TOLERANCE_CM2)


def test_drivein_junction_depth_matches_deck05_hand_check() -> None:
    """Drive-in x_j = 1.076 um at C_B = 1e16 (constants.md section 4.8).

    Section 4.8 inherits Q = 1.1e14 cm^-2, takes D2 = 1.43e-13 cm^2/s and
    t2 = 3600 s, computes 1.075e-4 cm and notes the deck rounds to 1.076 um
    (D05 s24). The tool inherits Q from the predeposition call above.
    """
    predep = predeposition(
        PREDEP_TEMPERATURE_C,
        PREDEP_TIME_S,
        "B",
        SURFACE_CONCENTRATION_CM3,
    )
    result = drivein(
        DRIVEIN_TEMPERATURE_C,
        DRIVEIN_TIME_S,
        "B",
        predep.Q_cm2,
    )
    x_j_um = result.profile.junction_depth_cm(BACKGROUND_CONCENTRATION_CM3) * 1e4
    assert x_j_um == pytest.approx(1.076, abs=DRIVEIN_JUNCTION_TOLERANCE_UM)


def test_thermal_budget_diffusion_length_matches_deck05_hand_check() -> None:
    """Thermal budget sqrt((Dt)_eff) = 227 nm (constants.md section 4.9).

    Section 4.9 sums D1 t1 = 5.58e-13 cm^2 at 900 C / 600 s and
    D2 t2 = 5.148e-10 cm^2 at 1100 C / 3600 s, giving (Dt)_eff = 5.154e-10
    cm^2 and sqrt((Dt)_eff) = 2.270e-5 cm = 227 nm (D05 s22-s24).
    """
    budget = thermal_budget(
        "B",
        [(PREDEP_TEMPERATURE_C, PREDEP_TIME_S), (DRIVEIN_TEMPERATURE_C, DRIVEIN_TIME_S)],
    )
    length_nm = budget.diffusion_length_cm * 1e7
    assert length_nm == pytest.approx(227.0, abs=BUDGET_TOLERANCE_NM)
