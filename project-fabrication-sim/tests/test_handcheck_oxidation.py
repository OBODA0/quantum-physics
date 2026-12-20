"""Hand-check proof for the closed-form oxidation cases (#178).

The tool path is `oxidize_step` with `rate_model="table"`. Each test
compares it with the hand calculation in constants.md section 4.1 or 4.2
on `research/p2-constants`, whose constants come from D04 s13 Tables 1
and 2. The tolerance is half the last quoted digit of the hand-check
result: 2.85 h has three significant figures and 0.67 h has two, so both
allow +/- 0.005 h. The D04 s16 Arrhenius fit gives 3.17 h dry and 0.643 h
wet, outside these tolerances; the tolerances respect the D04 s13 table
constants, not the fit.
"""

from __future__ import annotations

import pytest

from fabsim.oxidation import oxidize_step

# Half of the last printed digit, from the significant figures of the
# constants.md worked answers: 2.85 h (3 sf) and 0.67 h (2 sf).
TOLERANCE_H = 0.005


def test_dry_1000c_100nm_on_100_matches_table_hand_check() -> None:
    """100 nm dry at 1000 C on (100): hand check 2.85 h (D04 s13 Table 2).

    Hand calculation from constants.md section 4.1:
    B = 0.0117 um^2/h, A_111 = 0.165 um, A_100 = 1.68 * 0.165 = 0.2772 um,
    tau = 0.37 h, x0 = 0.1 um, so
    t = (x0**2 + A_100 * x0) / B - tau = 2.8539 h, quoted as 2.85 h at
    three significant figures.
    """
    B_um2_per_h = 0.0117
    A_100_um = 1.68 * 0.165
    tau_h = 0.37
    x_um = 0.1
    hand_h = (x_um * x_um + A_100_um * x_um) / B_um2_per_h - tau_h
    assert hand_h == pytest.approx(2.8539, abs=1e-4)
    analytic_h = round(hand_h, 2)
    assert analytic_h == 2.85

    table_result = oxidize_step(
        ambient="dry",
        temperature_c=1000.0,
        target_thickness_um=x_um,
        orientation="100",
        rate_model="table",
    )
    assert table_result.constants.B_um2_per_h == pytest.approx(B_um2_per_h)
    assert table_result.constants.A_um == pytest.approx(A_100_um)
    assert table_result.constants.tau_h == pytest.approx(tau_h)
    assert "D04 s13 Table 2" in table_result.constants.source
    assert table_result.elapsed_h == pytest.approx(analytic_h, abs=TOLERANCE_H)

    # The tolerance rejects the Arrhenius fit (3.17 h), so it respects the
    # D04 s13 table constants.
    arrhenius_result = oxidize_step(
        ambient="dry",
        temperature_c=1000.0,
        target_thickness_um=x_um,
        orientation="100",
        rate_model="arrhenius",
    )
    assert arrhenius_result.elapsed_h == pytest.approx(3.17, abs=0.01)
    assert abs(arrhenius_result.elapsed_h - analytic_h) > TOLERANCE_H


def test_wet_1100c_500nm_on_100_matches_table_hand_check() -> None:
    """500 nm wet at 1100 C on (100): hand check 0.67 h (D04 s13 Table 1).

    Hand calculation from constants.md section 4.2:
    B = 0.510 um^2/h, A_111 = 0.11 um, A_100 = 1.68 * 0.11 = 0.1848 um,
    tau = 0 h, x0 = 0.5 um, so
    t = (x0**2 + A_100 * x0) / B - tau = 0.6714 h, quoted as 0.67 h at
    two significant figures.
    """
    B_um2_per_h = 0.510
    A_100_um = 1.68 * 0.11
    tau_h = 0.0
    x_um = 0.5
    hand_h = (x_um * x_um + A_100_um * x_um) / B_um2_per_h - tau_h
    assert hand_h == pytest.approx(0.6714, abs=1e-4)
    analytic_h = round(hand_h, 2)
    assert analytic_h == 0.67

    table_result = oxidize_step(
        ambient="wet",
        temperature_c=1100.0,
        target_thickness_um=x_um,
        orientation="100",
        rate_model="table",
    )
    assert table_result.constants.B_um2_per_h == pytest.approx(B_um2_per_h)
    assert table_result.constants.A_um == pytest.approx(A_100_um)
    assert table_result.constants.tau_h == pytest.approx(tau_h)
    assert "D04 s13 Table 1" in table_result.constants.source
    assert table_result.elapsed_h == pytest.approx(analytic_h, abs=TOLERANCE_H)

    # The tolerance rejects the Arrhenius fit (0.643 h), so it respects the
    # D04 s13 table constants.
    arrhenius_result = oxidize_step(
        ambient="wet",
        temperature_c=1100.0,
        target_thickness_um=x_um,
        orientation="100",
        rate_model="arrhenius",
    )
    assert arrhenius_result.elapsed_h == pytest.approx(0.643, abs=0.001)
    assert abs(arrhenius_result.elapsed_h - analytic_h) > TOLERANCE_H
