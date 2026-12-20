"""Tests for the minimal Deal-Grove oxidation kernel."""

from __future__ import annotations

import math

import pytest

from fabsim.oxidation import (
    ORIENTATION_FACTOR_100,
    RATE_TABLE,
    lookup_constants,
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
