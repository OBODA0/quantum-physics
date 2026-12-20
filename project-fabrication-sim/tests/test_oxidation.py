"""Tests for the Deal-Grove oxidation kernel."""

from __future__ import annotations

import math

import pytest

from fabsim.oxidation import (
    ARRHENIUS_TABLE,
    K_B_EV_PER_K,
    KELVIN_OFFSET,
    LINEAR_REGIME,
    NM_PER_UM,
    ORIENTATION_FACTOR_100,
    PARABOLIC_REGIME,
    RATE_TABLE,
    OxidationStep,
    lookup_constants,
    oxidize_step,
    regime_for_thickness,
    regime_for_time,
    run_oxidation_sequence,
    tau_from_initial_oxide_h,
    thickness_after_time_h,
    time_to_thickness_h,
)


def test_every_table_row_names_its_source() -> None:
    """Each tabulated constant row cites D04 s13 Table 1 or Table 2 for (111)."""
    assert RATE_TABLE
    for (ambient, _temperature), row in RATE_TABLE.items():
        assert "D04 s13" in row.source
        expected_table = "Table 1" if ambient == "wet" else "Table 2"
        assert expected_table in row.source
        assert "(111)" in row.source or "Table" in row.source


def test_dry_1000_100nm_worked_case() -> None:
    """constants.md section 4.1: 100 nm dry at 1000 C on (100) gives 2.8539 h."""
    consts = lookup_constants("dry", 1000.0, "100")
    # D04 s13 Table 2 (111) row: A111 = 0.165 um, B = 0.0117 um^2/h, tau = 0.37 h.
    assert consts.A_um == pytest.approx(1.68 * 0.165)
    assert consts.B_um2_per_h == pytest.approx(0.0117)
    assert consts.tau_h == pytest.approx(0.37)
    assert consts.A_um == pytest.approx(0.2772)
    t_h = time_to_thickness_h(
        0.1,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    assert t_h == pytest.approx(2.8539, abs=1e-4)


def test_dry_1000_111_cross_check() -> None:
    """constants.md section 4.1: the (111) cross-check gives 1.895 h."""
    consts = lookup_constants("dry", 1000.0, "111")
    assert consts.A_um == pytest.approx(0.165)
    t_h = time_to_thickness_h(
        0.1,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    assert t_h == pytest.approx(1.895, abs=1e-3)


def test_wet_1100_500nm_worked_case() -> None:
    """constants.md section 4.2: 500 nm wet at 1100 C on (100) gives 0.6714 h."""
    consts = lookup_constants("wet", 1100.0, "100")
    assert consts.A_um == pytest.approx(1.68 * 0.11)
    assert consts.B_um2_per_h == pytest.approx(0.510)
    assert consts.tau_h == 0.0
    t_h = time_to_thickness_h(
        0.5,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    assert t_h == pytest.approx(0.6714, abs=1e-4)


def test_orientation_scaling_leaves_b_and_tau_unchanged() -> None:
    """D04 s16/s17: only A scales by 1.68 from (111) to (100)."""
    consts_111 = lookup_constants("dry", 1000.0, "111")
    consts_100 = lookup_constants("dry", 1000.0, "100")
    assert consts_100.A_um == pytest.approx(ORIENTATION_FACTOR_100 * consts_111.A_um)
    assert consts_100.B_um2_per_h == pytest.approx(consts_111.B_um2_per_h)
    assert consts_100.tau_h == pytest.approx(consts_111.tau_h)


def test_thin_regime_time_matches_linear_asymptote() -> None:
    """Small x is reaction-limited: t approaches x/(B/A) = A*x/B."""
    consts = lookup_constants("wet", 1100.0, "100")
    x_um = 0.001  # x/A = 0.0054, well inside the thin regime
    t_exact = time_to_thickness_h(
        x_um,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    t_linear = consts.A_um * x_um / consts.B_um2_per_h
    assert t_exact == pytest.approx(t_linear, rel=0.01)
    assert thickness_after_time_h(
        t_exact,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    ) == pytest.approx(x_um, rel=1e-12)


def test_thin_regime_thickness_matches_linear_asymptote() -> None:
    """At small t the closed form returns x0 approaching (B/A)*t."""
    consts = lookup_constants("wet", 1100.0, "100")
    t_h = 0.0001
    x_exact = thickness_after_time_h(
        t_h,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    x_linear = consts.B_um2_per_h * t_h / consts.A_um
    assert x_exact == pytest.approx(x_linear, rel=0.01)


def test_thick_regime_time_matches_parabolic_asymptote() -> None:
    """Large x is diffusion-limited: t approaches x**2/B."""
    consts = lookup_constants("wet", 1100.0, "100")
    x_um = 20.0  # x/A = 108, well inside the thick regime
    t_exact = time_to_thickness_h(
        x_um,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    t_parabolic = x_um * x_um / consts.B_um2_per_h
    assert t_exact == pytest.approx(t_parabolic, rel=0.02)
    assert thickness_after_time_h(
        t_exact,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    ) == pytest.approx(x_um, rel=1e-12)


def test_thick_regime_thickness_matches_parabolic_asymptote() -> None:
    """At large t the closed form returns x0 approaching sqrt(B*t)."""
    consts = lookup_constants("wet", 1100.0, "100")
    t_h = 100.0
    x_exact = thickness_after_time_h(
        t_h,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    x_parabolic = math.sqrt(consts.B_um2_per_h * t_h)
    assert x_exact == pytest.approx(x_parabolic, rel=0.02)


@pytest.mark.parametrize(
    ("ambient", "temperature_c", "orientation", "x_um"),
    [
        ("dry", 1000.0, "100", 0.1),
        ("dry", 1000.0, "111", 0.1),
        ("wet", 1100.0, "100", 0.5),
        ("wet", 1200.0, "111", 0.2),
    ],
)
def test_round_trip_between_time_and_thickness(
    ambient: str,
    temperature_c: float,
    orientation: str,
    x_um: float,
) -> None:
    consts = lookup_constants(ambient, temperature_c, orientation)
    t_h = time_to_thickness_h(
        x_um,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    x_back = thickness_after_time_h(
        t_h,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    assert x_back == pytest.approx(x_um, rel=1e-12)


def test_zero_time_with_zero_tau_returns_zero_thickness() -> None:
    """Wet rows have tau = 0, so t = 0 reaches x0 = 0."""
    consts = lookup_constants("wet", 1100.0, "100")
    x_um = thickness_after_time_h(
        0.0,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    assert x_um == 0.0


def test_zero_time_with_tabulated_tau_returns_initial_oxide() -> None:
    """Dry 1000 C tau = 0.37 h implies about 15 nm of starting oxide."""
    consts = lookup_constants("dry", 1000.0, "100")
    x_um = thickness_after_time_h(
        0.0,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    assert 0.014 < x_um < 0.015
    t_back = time_to_thickness_h(
        x_um,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    assert t_back == pytest.approx(0.0, abs=1e-12)


def test_target_below_initial_oxide_raises() -> None:
    """A target thinner than the tau initial oxide has no nonnegative time."""
    consts = lookup_constants("dry", 1000.0, "100")
    with pytest.raises(ValueError, match="below the initial oxide"):
        time_to_thickness_h(
            0.005,
            A_um=consts.A_um,
            B_um2_per_h=consts.B_um2_per_h,
            tau_h=consts.tau_h,
        )


@pytest.mark.parametrize(
    "x_um",
    [0.0, -0.1, float("nan"), float("inf"), float("-inf")],
)
def test_time_to_thickness_rejects_bad_target(x_um: float) -> None:
    with pytest.raises(ValueError):
        time_to_thickness_h(x_um, A_um=0.2772, B_um2_per_h=0.0117, tau_h=0.0)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"A_um": 0.0, "B_um2_per_h": 0.0117, "tau_h": 0.0},
        {"A_um": -0.2772, "B_um2_per_h": 0.0117, "tau_h": 0.0},
        {"A_um": float("nan"), "B_um2_per_h": 0.0117, "tau_h": 0.0},
        {"A_um": float("inf"), "B_um2_per_h": 0.0117, "tau_h": 0.0},
        {"A_um": 0.2772, "B_um2_per_h": 0.0, "tau_h": 0.0},
        {"A_um": 0.2772, "B_um2_per_h": -0.0117, "tau_h": 0.0},
        {"A_um": 0.2772, "B_um2_per_h": float("nan"), "tau_h": 0.0},
        {"A_um": 0.2772, "B_um2_per_h": 0.0117, "tau_h": -0.1},
        {"A_um": 0.2772, "B_um2_per_h": 0.0117, "tau_h": float("nan")},
        {"A_um": 0.2772, "B_um2_per_h": 0.0117, "tau_h": float("inf")},
    ],
)
def test_invalid_model_parameters_raise(kwargs: dict[str, float]) -> None:
    with pytest.raises(ValueError):
        thickness_after_time_h(1.0, **kwargs)
    with pytest.raises(ValueError):
        time_to_thickness_h(0.1, **kwargs)


@pytest.mark.parametrize("t_h", [-0.1, float("nan"), float("inf"), float("-inf")])
def test_negative_or_nonfinite_time_raises(t_h: float) -> None:
    with pytest.raises(ValueError):
        thickness_after_time_h(t_h, A_um=0.2772, B_um2_per_h=0.0117, tau_h=0.0)


@pytest.mark.parametrize(
    ("ambient", "temperature_c", "orientation"),
    [
        ("plasma", 1000.0, "100"),
        ("dry", 1000.0, "110"),
        ("dry", 1001.0, "100"),
        ("dry", float("nan"), "100"),
        ("wet", 800.0, "100"),
    ],
)
def test_lookup_rejects_unknown_or_nonfinite_condition(
    ambient: str,
    temperature_c: float,
    orientation: str,
) -> None:
    with pytest.raises(ValueError):
        lookup_constants(ambient, temperature_c, orientation)


def test_lookup_refuses_incomplete_dry_700_row() -> None:
    """D04 s13 prints only B/A and tau at 700 C; A and B are unavailable."""
    with pytest.raises(ValueError, match="does not print A and B"):
        lookup_constants("dry", 700.0, "100")


def test_lookup_refuses_wet_below_920() -> None:
    """The wet table stops at 920 C; lower temperatures are unavailable."""
    with pytest.raises(ValueError, match="not tabulated in D04 s13 Table 1"):
        lookup_constants("wet", 800.0, "100")


def test_named_constants_match_constants_table() -> None:
    """constants.md section 1.1 and 1.2: k, T0 and the (111)/(100) factor."""
    assert K_B_EV_PER_K == pytest.approx(8.62e-5)
    assert KELVIN_OFFSET == pytest.approx(273.15)
    assert ORIENTATION_FACTOR_100 == pytest.approx(1.68)
    assert NM_PER_UM == pytest.approx(1000.0)


def test_every_arrhenius_row_names_its_source_and_range() -> None:
    """D04 s16 Table 6.2 rows carry their source, range and coefficients."""
    assert set(ARRHENIUS_TABLE) == {"dry", "wet"}
    for row in ARRHENIUS_TABLE.values():
        assert "D04 s16 Table 6.2" in row.source
        assert row.t_min_c == pytest.approx(700.0)
        assert row.t_max_c == pytest.approx(1200.0)
        assert row.C1_um2_per_h > 0.0
        assert row.C2_um_per_h > 0.0
        assert row.E1_ev > 0.0
        assert row.E2_ev > 0.0


@pytest.mark.parametrize(
    ("ambient", "temperature_c", "B_um2_per_h", "A100_um"),
    [
        # constants.md section 3.1, dry O2 Arrhenius sweep on (100).
        ("dry", 900.0, 0.004029, 0.4220),
        ("dry", 1000.0, 0.01048, 0.2320),
        ("dry", 1100.0, 0.02369, 0.1392),
        ("dry", 1200.0, 0.04797, 0.08951),
        # constants.md section 3.1, wet H2O Arrhenius sweep on (100).
        ("wet", 900.0, 0.1725, 1.132),
        ("wet", 1000.0, 0.3162, 0.4221),
        ("wet", 1100.0, 0.5305, 0.1817),
        ("wet", 1200.0, 0.8298, 0.08773),
    ],
)
def test_arrhenius_sweep_matches_constants_table_section_3_1(
    ambient: str,
    temperature_c: float,
    B_um2_per_h: float,
    A100_um: float,
) -> None:
    """D04 s16 Table 6.2 fits reproduce the section 3.1 sweep values."""
    consts = lookup_constants(
        ambient,
        temperature_c,
        "100",
        rate_model="arrhenius",
    )
    assert consts.rate_model == "arrhenius"
    assert consts.B_um2_per_h == pytest.approx(B_um2_per_h, rel=1e-3)
    assert consts.A_um == pytest.approx(A100_um, rel=1e-3)
    assert consts.tau_h == 0.0
    consts_111 = lookup_constants(
        ambient,
        temperature_c,
        "111",
        rate_model="arrhenius",
    )
    assert consts_111.A_um == pytest.approx(
        consts.A_um / ORIENTATION_FACTOR_100,
        rel=1e-12,
    )
    assert consts_111.B_um2_per_h == pytest.approx(consts.B_um2_per_h)
    assert consts_111.tau_h == 0.0


def test_arrhenius_orientation_scaling_leaves_b_and_tau_unchanged() -> None:
    """D04 s16/s17: (100) divides B/A by 1.68; B and tau are unchanged."""
    for ambient, temperature_c in (("dry", 1000.0), ("wet", 1100.0)):
        consts_111 = lookup_constants(
            ambient,
            temperature_c,
            "111",
            rate_model="arrhenius",
        )
        consts_100 = lookup_constants(
            ambient,
            temperature_c,
            "100",
            rate_model="arrhenius",
        )
        assert consts_100.A_um == pytest.approx(
            ORIENTATION_FACTOR_100 * consts_111.A_um
        )
        assert consts_100.B_um2_per_h == pytest.approx(consts_111.B_um2_per_h)
        assert consts_100.tau_h == consts_111.tau_h == 0.0


def test_arrhenius_dry_1000_100nm_reproduces_both_recorded_values() -> None:
    """Arrhenius fit gives 3.17 h dry; with the s13 0.37 h tau it gives 2.80 h."""
    consts = lookup_constants("dry", 1000.0, "100", rate_model="arrhenius")
    t_h = time_to_thickness_h(
        0.1,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    assert t_h == pytest.approx(3.17, abs=0.01)
    table_consts = lookup_constants("dry", 1000.0, "100")
    t_with_table_tau = time_to_thickness_h(
        0.1,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=table_consts.tau_h,
    )
    assert table_consts.tau_h == pytest.approx(0.37)
    assert t_with_table_tau == pytest.approx(2.80, abs=0.01)
    assert t_h - t_with_table_tau == pytest.approx(table_consts.tau_h)


def test_arrhenius_wet_1100_500nm_reproduces_recorded_value() -> None:
    """Arrhenius fit gives 0.6426 h for 500 nm wet at 1100 C on (100)."""
    consts = lookup_constants("wet", 1100.0, "100", rate_model="arrhenius")
    t_h = time_to_thickness_h(
        0.5,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    assert t_h == pytest.approx(0.6426, abs=1e-3)


@pytest.mark.parametrize("ambient", ["dry", "wet"])
@pytest.mark.parametrize("temperature_c", [700.0, 1200.0])
def test_arrhenius_validity_endpoints_are_inclusive(
    ambient: str,
    temperature_c: float,
) -> None:
    """D04 s16 Table 6.2 range 700-1200 C includes both endpoints."""
    consts = lookup_constants(
        ambient,
        temperature_c,
        "100",
        rate_model="arrhenius",
    )
    assert math.isfinite(consts.A_um) and consts.A_um > 0.0
    assert math.isfinite(consts.B_um2_per_h) and consts.B_um2_per_h > 0.0


@pytest.mark.parametrize("ambient", ["dry", "wet"])
@pytest.mark.parametrize("temperature_c", [699.9, 1200.1])
def test_arrhenius_rejects_temperature_just_outside_validity(
    ambient: str,
    temperature_c: float,
) -> None:
    """Just outside the 700-1200 C range the Arrhenius fit is unavailable."""
    with pytest.raises(ValueError, match="valid from"):
        lookup_constants(
            ambient,
            temperature_c,
            "100",
            rate_model="arrhenius",
        )


@pytest.mark.parametrize("temperature_c", [999.9, 1000.1])
def test_table_model_rejects_temperature_just_off_a_row(
    temperature_c: float,
) -> None:
    """The table model accepts only exactly printed s13 temperatures."""
    with pytest.raises(ValueError, match="not tabulated in D04 s13"):
        lookup_constants("dry", temperature_c, "100")


def test_lookup_rejects_unknown_rate_model() -> None:
    with pytest.raises(ValueError, match="rate_model"):
        lookup_constants("dry", 1000.0, "100", rate_model="plasma")


def test_tau_from_initial_oxide_matches_section_4_4() -> None:
    """20 nm initial oxide dry 1000 C on (100) gives tau = 0.508 h."""
    consts = lookup_constants("dry", 1000.0, "100")
    tau_h = tau_from_initial_oxide_h(
        0.02,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
    )
    assert tau_h == pytest.approx(0.508, abs=1e-3)
    assert thickness_after_time_h(
        0.0,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=tau_h,
    ) == pytest.approx(0.02, rel=1e-12)
    assert tau_from_initial_oxide_h(
        0.0,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
    ) == 0.0
    # Banker's rounding aside, the tabulated tau = 0.37 h at 1000 C dry
    # corresponds to about 15 nm of initial oxide (constants.md section 4.4).
    assert tau_from_initial_oxide_h(
        0.015,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
    ) == pytest.approx(0.375, abs=1e-3)


@pytest.mark.parametrize("x_i_um", [-0.01, float("nan"), float("inf")])
def test_tau_from_initial_oxide_rejects_bad_initial_oxide(x_i_um: float) -> None:
    with pytest.raises(ValueError):
        tau_from_initial_oxide_h(x_i_um, A_um=0.2772, B_um2_per_h=0.0117)


def test_target_boundary_around_tabulated_initial_oxide() -> None:
    """The tau initial oxide is reachable at t = 0 and the boundary is sharp."""
    consts = lookup_constants("dry", 1000.0, "100")
    x_initial = thickness_after_time_h(
        0.0,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    assert time_to_thickness_h(
        x_initial,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    ) == pytest.approx(0.0, abs=1e-12)
    just_above = time_to_thickness_h(
        x_initial * (1.0 + 1e-6),
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=consts.tau_h,
    )
    assert just_above > 0.0
    with pytest.raises(ValueError, match="below the initial oxide"):
        time_to_thickness_h(
            x_initial * (1.0 - 1e-6),
            A_um=consts.A_um,
            B_um2_per_h=consts.B_um2_per_h,
            tau_h=consts.tau_h,
        )


def test_regime_for_thickness_boundary_from_both_sides() -> None:
    """Branch transition x = A: below is linear, above is parabolic."""
    consts = lookup_constants("wet", 1100.0, "100")
    A_um = consts.A_um
    assert regime_for_thickness(A_um * (1.0 - 1e-9), A_um=A_um) == LINEAR_REGIME
    assert regime_for_thickness(A_um, A_um=A_um) == LINEAR_REGIME
    assert regime_for_thickness(A_um * (1.0 + 1e-9), A_um=A_um) == PARABOLIC_REGIME


def test_regime_for_time_boundary_from_both_sides() -> None:
    """Branch transition t + tau = 2 A**2 / B; check both sides with tau > 0."""
    consts = lookup_constants("wet", 1100.0, "100")
    tau_h = consts.tau_h + 0.05
    transition_time_h = 2.0 * consts.A_um * consts.A_um / consts.B_um2_per_h
    t_transition = transition_time_h - tau_h
    assert regime_for_time(
        t_transition * (1.0 - 1e-9),
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=tau_h,
    ) == LINEAR_REGIME
    assert regime_for_time(
        t_transition,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=tau_h,
    ) == LINEAR_REGIME
    assert regime_for_time(
        t_transition * (1.0 + 1e-9),
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
        tau_h=tau_h,
    ) == PARABOLIC_REGIME


@pytest.mark.parametrize("x_um", [-0.01, float("nan"), float("inf")])
def test_regime_for_thickness_rejects_bad_thickness(x_um: float) -> None:
    with pytest.raises(ValueError):
        regime_for_thickness(x_um, A_um=0.1848)


def test_regime_for_time_rejects_bad_inputs() -> None:
    with pytest.raises(ValueError):
        regime_for_time(-0.1, A_um=0.1848, B_um2_per_h=0.510, tau_h=0.0)
    with pytest.raises(ValueError):
        regime_for_time(0.1, A_um=0.1848, B_um2_per_h=0.510, tau_h=-0.1)


def test_oxidize_step_dry_worked_case() -> None:
    """Table model reproduces 2.8539 h for 100 nm dry at 1000 C on (100)."""
    result = oxidize_step(
        ambient="dry",
        temperature_c=1000.0,
        orientation="100",
        target_thickness_um=0.1,
    )
    assert result.elapsed_h == pytest.approx(2.8539, abs=1e-4)
    assert result.end_thickness_um == pytest.approx(0.1, rel=1e-12)
    assert result.tau_h == pytest.approx(0.37)
    assert result.start_thickness_um == pytest.approx(0.014824, abs=1e-5)
    assert result.regime == LINEAR_REGIME


@pytest.mark.parametrize(
    ("ambient", "temperature_c", "target_um", "expected_h"),
    [
        # D04 s13 table path versus D04 s16 Arrhenius path on (100).
        ("dry", 1000.0, 0.1, 2.8539),
        ("wet", 1100.0, 0.5, 0.6714),
    ],
)
def test_oxidize_step_table_model_worked_cases(
    ambient: str,
    temperature_c: float,
    target_um: float,
    expected_h: float,
) -> None:
    result = oxidize_step(
        ambient=ambient,
        temperature_c=temperature_c,
        orientation="100",
        target_thickness_um=target_um,
        rate_model="table",
    )
    assert result.elapsed_h == pytest.approx(expected_h, abs=1e-4)
    assert result.constants.rate_model == "table"


@pytest.mark.parametrize(
    ("ambient", "temperature_c", "target_um", "expected_h"),
    [
        # Arrhenius fits have tau = 0: 3.17 h dry and 0.6426 h wet.
        ("dry", 1000.0, 0.1, 3.1698),
        ("wet", 1100.0, 0.5, 0.6425),
    ],
)
def test_oxidize_step_arrhenius_model_worked_cases(
    ambient: str,
    temperature_c: float,
    target_um: float,
    expected_h: float,
) -> None:
    result = oxidize_step(
        ambient=ambient,
        temperature_c=temperature_c,
        orientation="100",
        target_thickness_um=target_um,
        rate_model="arrhenius",
    )
    assert result.elapsed_h == pytest.approx(expected_h, abs=1e-3)
    assert result.tau_h == 0.0
    assert result.start_thickness_um == 0.0
    assert result.constants.rate_model == "arrhenius"


def test_oxidize_step_explicit_initial_oxide_and_tau() -> None:
    """Explicit x_i sets tau = (x_i**2 + A x_i)/B; duration round-trips."""
    consts = lookup_constants("dry", 1000.0, "100")
    x_i_um = 0.02
    tau_h = tau_from_initial_oxide_h(
        x_i_um,
        A_um=consts.A_um,
        B_um2_per_h=consts.B_um2_per_h,
    )
    target = oxidize_step(
        ambient="dry",
        temperature_c=1000.0,
        orientation="100",
        target_thickness_um=0.1,
        initial_thickness_um=x_i_um,
    )
    assert target.tau_h == pytest.approx(tau_h, rel=1e-12)
    assert target.start_thickness_um == pytest.approx(x_i_um)
    assert target.elapsed_h == pytest.approx(2.7159, abs=1e-4)

    duration = oxidize_step(
        ambient="dry",
        temperature_c=1000.0,
        orientation="100",
        duration_h=target.elapsed_h,
        initial_thickness_um=x_i_um,
    )
    assert duration.end_thickness_um == pytest.approx(0.1, rel=1e-12)
    assert duration.elapsed_h == target.elapsed_h

    explicit_tau = oxidize_step(
        ambient="dry",
        temperature_c=1000.0,
        orientation="100",
        target_thickness_um=0.1,
        tau_h=consts.tau_h,
    )
    assert explicit_tau.elapsed_h == pytest.approx(2.8539, abs=1e-4)
    assert explicit_tau.start_thickness_um == pytest.approx(0.014824, abs=1e-5)


@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {"duration_h": 1.0, "target_thickness_um": 0.1},
    ],
)
def test_oxidize_step_requires_exactly_one_duration_or_target(
    kwargs: dict[str, float],
) -> None:
    with pytest.raises(ValueError, match="exactly one"):
        oxidize_step(
            ambient="wet",
            temperature_c=1100.0,
            orientation="100",
            **kwargs,
        )


def test_oxidize_step_rejects_both_initial_oxide_and_tau() -> None:
    with pytest.raises(ValueError, match="not both"):
        oxidize_step(
            ambient="dry",
            temperature_c=1000.0,
            orientation="100",
            duration_h=1.0,
            initial_thickness_um=0.02,
            tau_h=0.37,
        )


@pytest.mark.parametrize(
    "kwargs",
    [
        {"duration_h": -0.1},
        {"duration_h": float("nan")},
        {"initial_thickness_um": -0.01},
        {"initial_thickness_um": float("nan")},
        {"tau_h": -0.01},
        {"tau_h": float("inf")},
    ],
)
def test_oxidize_step_rejects_bad_step_inputs(kwargs: dict[str, float]) -> None:
    base: dict[str, object] = {
        "ambient": "wet",
        "temperature_c": 1100.0,
        "orientation": "100",
    }
    if "duration_h" not in kwargs:
        base["duration_h"] = 1.0
    base.update(kwargs)
    with pytest.raises(ValueError):
        oxidize_step(**base)  # type: ignore[arg-type]


def test_d04_s19_s20_wet_dry_cycle() -> None:
    """Deck D04 s19-s20: wet 920 C 1 h gives 0.196 um, dry 1000 C 1 h gives 0.213 um."""
    result = run_oxidation_sequence(
        [
            OxidationStep("wet", 920.0, duration_h=1.0, orientation="100"),
            OxidationStep("dry", 1000.0, duration_h=1.0, orientation="100"),
        ]
    )
    first, second = result.steps
    assert first.start_thickness_um == 0.0
    assert first.end_thickness_um == pytest.approx(0.196, abs=1e-3)
    assert second.start_thickness_um == first.end_thickness_um
    assert second.end_thickness_um == pytest.approx(0.213, abs=1e-3)
    added_nm = (second.end_thickness_um - second.start_thickness_um) * NM_PER_UM
    assert added_nm == pytest.approx(17.0, abs=0.5)
    assert result.total_time_h == pytest.approx(2.0)
    assert result.final_thickness_um == second.end_thickness_um
    assert result.regime == LINEAR_REGIME

    dry_consts = lookup_constants("dry", 1000.0, "100")
    chained_tau = tau_from_initial_oxide_h(
        first.end_thickness_um,
        A_um=dry_consts.A_um,
        B_um2_per_h=dry_consts.B_um2_per_h,
    )
    assert second.tau_h == pytest.approx(chained_tau, rel=1e-12)
    # Deck step 2 quotes an equivalent dry time of 7.554 h after subtracting tau.
    assert second.tau_h - dry_consts.tau_h == pytest.approx(7.554, abs=0.01)


def test_dry_wet_dry_sequence_chains_previous_thickness() -> None:
    """Dry-wet-dry chains each leg thickness into the next leg as its x_i."""
    steps = [
        OxidationStep("dry", 1000.0, duration_h=0.5, orientation="100"),
        OxidationStep("wet", 1100.0, duration_h=0.5, orientation="100"),
        OxidationStep("dry", 1000.0, duration_h=0.5, orientation="100"),
    ]
    result = run_oxidation_sequence(steps)
    assert len(result.steps) == 3
    for previous, current in zip(result.steps, result.steps[1:]):
        assert current.start_thickness_um == pytest.approx(
            previous.end_thickness_um,
            rel=1e-12,
        )
        assert current.end_thickness_um > current.start_thickness_um
    assert result.total_time_h == pytest.approx(1.5)
    assert result.final_thickness_um == pytest.approx(0.4330, abs=1e-3)
    assert result.final_thickness_um == result.steps[-1].end_thickness_um
    assert result.regime == PARABOLIC_REGIME


def test_sequence_target_thickness_leg_chains_from_previous() -> None:
    """A target-thickness leg uses the previous oxide as its starting x_i."""
    result = run_oxidation_sequence(
        [
            OxidationStep("dry", 1000.0, target_thickness_um=0.1),
            OxidationStep("wet", 1100.0, target_thickness_um=0.2),
        ]
    )
    first, second = result.steps
    assert first.elapsed_h == pytest.approx(2.8539, abs=1e-4)
    assert second.start_thickness_um == pytest.approx(0.1, rel=1e-12)
    assert second.end_thickness_um == pytest.approx(0.2, rel=1e-12)
    wet_consts = lookup_constants("wet", 1100.0, "100")
    chained_tau = tau_from_initial_oxide_h(
        0.1,
        A_um=wet_consts.A_um,
        B_um2_per_h=wet_consts.B_um2_per_h,
    )
    expected_second_h = time_to_thickness_h(
        0.2,
        A_um=wet_consts.A_um,
        B_um2_per_h=wet_consts.B_um2_per_h,
        tau_h=chained_tau,
    )
    assert second.elapsed_h == pytest.approx(expected_second_h, rel=1e-12)
    assert result.total_time_h == pytest.approx(
        first.elapsed_h + second.elapsed_h
    )


def test_sequence_initial_oxide_and_tau_overrides() -> None:
    x_i_override = run_oxidation_sequence(
        [OxidationStep("dry", 1000.0, target_thickness_um=0.1)],
        initial_thickness_um=0.02,
    )
    assert x_i_override.steps[0].elapsed_h == pytest.approx(2.7159, abs=1e-4)
    assert x_i_override.steps[0].start_thickness_um == pytest.approx(0.02)
    tau_override = run_oxidation_sequence(
        [OxidationStep("dry", 1000.0, target_thickness_um=0.1)],
        initial_tau_h=0.37,
    )
    assert tau_override.steps[0].elapsed_h == pytest.approx(2.8539, abs=1e-4)
    with pytest.raises(ValueError, match="not both"):
        run_oxidation_sequence(
            [OxidationStep("dry", 1000.0, target_thickness_um=0.1)],
            initial_thickness_um=0.02,
            initial_tau_h=0.37,
        )


def test_sequence_target_below_previous_thickness_raises() -> None:
    """A later leg cannot target a thickness below the oxide already present."""
    with pytest.raises(ValueError, match="below the initial oxide"):
        run_oxidation_sequence(
            [
                OxidationStep("dry", 1000.0, duration_h=1.0),
                OxidationStep("wet", 1100.0, target_thickness_um=0.01),
            ]
        )


def test_sequence_rejects_empty_and_bad_step() -> None:
    with pytest.raises(ValueError, match="at least one"):
        run_oxidation_sequence([])
    with pytest.raises(ValueError, match="exactly one"):
        run_oxidation_sequence([OxidationStep("dry", 1000.0)])
    with pytest.raises(ValueError, match="exactly one"):
        run_oxidation_sequence(
            [
                OxidationStep(
                    "wet",
                    1100.0,
                    duration_h=1.0,
                    target_thickness_um=0.5,
                )
            ]
        )
