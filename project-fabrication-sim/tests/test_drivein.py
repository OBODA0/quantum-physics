"""Tests for the limited-source Gaussian drive-in and thermal budget (#175)."""

from __future__ import annotations

import math

import pytest

from fabsim.diffusion import diffusivity, predeposition
from fabsim.drivein import (
    GAUSSIAN_SOURCE,
    JUNCTION_BRANCH_CRITERION,
    LIMITED_SOURCE_REGIME,
    THERMAL_BUDGET_SOURCE,
    drivein,
    drivein_junction_depth_cm,
    gaussian_profile,
    surface_concentration_cm3,
    thermal_budget,
    thermal_budget_step,
)


def test_module_constants_and_sources() -> None:
    """Every named branch and source string points at the constants table."""
    assert "limited-source" in LIMITED_SOURCE_REGIME
    assert "fixed dose Q" in LIMITED_SOURCE_REGIME
    assert "Gaussian" in LIMITED_SOURCE_REGIME
    assert "D05 s15" in GAUSSIAN_SOURCE
    assert "s19-s20" in GAUSSIAN_SOURCE
    assert "Plummer" in GAUSSIAN_SOURCE
    assert "Table 7.3" in GAUSSIAN_SOURCE
    assert "constants.md section 2.2 Case II" in GAUSSIAN_SOURCE
    assert "C_B" in JUNCTION_BRANCH_CRITERION
    assert "C(0,t)" in JUNCTION_BRANCH_CRITERION
    assert "D05 s22" in THERMAL_BUDGET_SOURCE
    assert "constants.md" in THERMAL_BUDGET_SOURCE


def test_deck05_boron_drivein_example() -> None:
    """D05 s23-s24 / constants.md section 4.8-4.9: 1.076 um and 227 nm."""
    predep = predeposition(900.0, 600.0, "B", 1.3e20)
    assert predep.Q_cm2 == pytest.approx(1.1e14, rel=0.01)
    result = drivein(1100.0, 3600.0, "B", predep.Q_cm2)
    assert result.species == "B"
    assert result.temperature_c == pytest.approx(1100.0)
    assert result.time_s == pytest.approx(3600.0)
    assert result.dose_cm2 == pytest.approx(predep.Q_cm2)
    assert result.D_cm2_per_s == pytest.approx(1.44e-13, rel=0.01)
    assert result.regime == LIMITED_SOURCE_REGIME
    assert result.profile.regime == LIMITED_SOURCE_REGIME
    assert "D05 s15" in result.source
    assert "Table 7.3" in result.source
    assert result.surface_concentration_cm3 == pytest.approx(2.74e18, rel=0.02)
    x_j_cm = result.profile.junction_depth_cm(1.0e16)
    assert x_j_cm == pytest.approx(1.076e-4, rel=0.01)
    assert result.profile(x_j_cm) == pytest.approx(1.0e16, rel=1e-6)
    assert result.diffusion_length_cm == pytest.approx(227e-7, rel=0.01)

    budget = thermal_budget("B", [(900.0, 600.0), (1100.0, 3600.0)])
    assert len(budget.steps) == 2
    assert budget.Dt_cm2 == pytest.approx(5.154e-10, rel=0.01)
    assert budget.diffusion_length_cm == pytest.approx(227e-7, rel=0.01)
    assert budget.steps[1].Dt_cm2 / budget.Dt_cm2 > 0.998


def test_gaussian_profile_and_surface_concentration_expressions() -> None:
    """Check C(0,t), the Gaussian exponent and the profile dataclass."""
    Q = 1.0e14
    D = 1.0e-13
    t = 3600.0
    Dt = D * t
    C0 = Q / math.sqrt(math.pi * Dt)
    assert surface_concentration_cm3(Q, D, t) == pytest.approx(C0)
    assert gaussian_profile(0.0, dose_cm2=Q, D_cm2_per_s=D, time_s=t) == pytest.approx(C0)
    x = 2.0 * math.sqrt(Dt)
    assert gaussian_profile(x, dose_cm2=Q, D_cm2_per_s=D, time_s=t) == pytest.approx(
        C0 * math.exp(-1.0)
    )
    assert gaussian_profile(
        2.0 * x, dose_cm2=Q, D_cm2_per_s=D, time_s=t
    ) == pytest.approx(C0 * math.exp(-4.0))

    result = drivein(1000.0, 1800.0, "P", Q)
    assert result.D_cm2_per_s == pytest.approx(diffusivity("P", 1000.0))
    assert result.profile.diffusion_length_cm == pytest.approx(
        math.sqrt(result.D_cm2_per_s * 1800.0)
    )
    assert result.profile.surface_concentration_cm3 == pytest.approx(
        result.surface_concentration_cm3
    )
    assert result.profile(0.0) == pytest.approx(result.surface_concentration_cm3)
    assert result.profile.concentration_at(0.0) == pytest.approx(
        result.surface_concentration_cm3
    )
    x_j = result.profile.junction_depth_cm(1.0e16)
    assert result.profile(x_j) == pytest.approx(1.0e16, rel=1e-6)


def test_drivein_time_boundary_both_sides() -> None:
    """The Gaussian expressions need t > 0; t <= 0 raises and t > 0 works."""
    Q = 1.0e14
    D = 1.0e-13
    for bad_t in (0.0, -1.0):
        with pytest.raises(ValueError, match="time_s"):
            surface_concentration_cm3(Q, D, bad_t)
        with pytest.raises(ValueError, match="time_s"):
            gaussian_profile(0.0, dose_cm2=Q, D_cm2_per_s=D, time_s=bad_t)
        with pytest.raises(ValueError, match="time_s"):
            drivein_junction_depth_cm(Q, 1.0e16, D, bad_t)
        with pytest.raises(ValueError, match="time_s"):
            drivein(1100.0, bad_t, "B", Q)
    assert surface_concentration_cm3(Q, D, 1e-12) > 0.0
    assert gaussian_profile(0.0, dose_cm2=Q, D_cm2_per_s=D, time_s=1e-12) > 0.0
    assert drivein_junction_depth_cm(Q, 1.0e16, D, 1e-12) > 0.0
    assert drivein(1100.0, 1e-12, "B", Q).time_s > 0.0


def test_profile_x_boundary_both_sides() -> None:
    """The semi-infinite profile is defined for x >= 0; negative x raises."""
    Q = 1.0e14
    D = 1.0e-13
    t = 3600.0
    C0 = surface_concentration_cm3(Q, D, t)
    with pytest.raises(ValueError, match="x_cm"):
        gaussian_profile(-1e-12, dose_cm2=Q, D_cm2_per_s=D, time_s=t)
    assert gaussian_profile(0.0, dose_cm2=Q, D_cm2_per_s=D, time_s=t) == pytest.approx(C0)
    just_inside = gaussian_profile(1e-12, dose_cm2=Q, D_cm2_per_s=D, time_s=t)
    assert 0.0 < just_inside < C0


def test_junction_branch_criterion_both_sides() -> None:
    """A junction exists only for 0 < C_B < C(0,t); equality and above raise."""
    Q = 1.0e14
    D = 1.0e-13
    t = 3600.0
    C0 = surface_concentration_cm3(Q, D, t)
    x_just_below = drivein_junction_depth_cm(
        Q, C0 * (1.0 - 1e-12), D, t
    )
    assert x_just_below > 0.0
    assert x_just_below < 1e-9
    for C_B in (C0, C0 + 1.0, 2.0 * C0):
        with pytest.raises(ValueError, match="no junction"):
            drivein_junction_depth_cm(Q, C_B, D, t)


@pytest.mark.parametrize(
    "background",
    [0.0, -1e16, float("nan"), float("inf"), float("-inf")],
)
def test_junction_rejects_invalid_background(background: float) -> None:
    with pytest.raises(ValueError, match="background_concentration_cm3"):
        drivein_junction_depth_cm(1.0e14, background, 1.0e-13, 3600.0)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"dose_cm2": 0.0, "D_cm2_per_s": 1e-13, "time_s": 3600.0},
        {"dose_cm2": -1e14, "D_cm2_per_s": 1e-13, "time_s": 3600.0},
        {"dose_cm2": float("nan"), "D_cm2_per_s": 1e-13, "time_s": 3600.0},
        {"dose_cm2": float("inf"), "D_cm2_per_s": 1e-13, "time_s": 3600.0},
        {"dose_cm2": 1e14, "D_cm2_per_s": 0.0, "time_s": 3600.0},
        {"dose_cm2": 1e14, "D_cm2_per_s": -1e-13, "time_s": 3600.0},
        {"dose_cm2": 1e14, "D_cm2_per_s": float("nan"), "time_s": 3600.0},
        {"dose_cm2": 1e14, "D_cm2_per_s": 1e-13, "time_s": -1.0},
    ],
)
def test_profile_and_surface_reject_bad_parameters(kwargs: dict[str, float]) -> None:
    with pytest.raises(ValueError):
        gaussian_profile(1e-7, **kwargs)
    with pytest.raises(ValueError):
        surface_concentration_cm3(
            kwargs["dose_cm2"], kwargs["D_cm2_per_s"], kwargs["time_s"]
        )


@pytest.mark.parametrize("x_cm", [float("nan"), float("inf"), float("-inf")])
def test_profile_rejects_nonfinite_x(x_cm: float) -> None:
    with pytest.raises(ValueError, match="x_cm"):
        gaussian_profile(
            x_cm, dose_cm2=1e14, D_cm2_per_s=1e-13, time_s=3600.0
        )


def test_drivein_rejects_bad_species_and_temperature() -> None:
    with pytest.raises(ValueError, match="species"):
        drivein(1100.0, 3600.0, "Si", 1e14)
    for temperature_c in (500.0, 1300.0, float("nan")):
        with pytest.raises(ValueError, match="temperature_c"):
            drivein(temperature_c, 3600.0, "B", 1e14)
    with pytest.raises(ValueError, match="dose_cm2"):
        drivein(1100.0, 3600.0, "B", 0.0)
    with pytest.raises(ValueError, match="dose_cm2"):
        drivein(1100.0, 3600.0, "B", -1.0)


def test_thermal_budget_step_and_sequence_expressions() -> None:
    """(Dt)_eff = sum D_i t_i, each step keeps sqrt(D_i t_i)."""
    step = thermal_budget_step("B", 1000.0, 1800.0)
    D_1000 = diffusivity("B", 1000.0)
    assert step.D_cm2_per_s == pytest.approx(D_1000)
    assert step.Dt_cm2 == pytest.approx(D_1000 * 1800.0)
    assert step.diffusion_length_cm == pytest.approx(math.sqrt(D_1000 * 1800.0))
    assert "D05 s22" in step.source

    same_temp = thermal_budget("B", [(1000.0, 1800.0), (1000.0, 1800.0)])
    assert same_temp.Dt_cm2 == pytest.approx(D_1000 * 3600.0)
    assert same_temp.diffusion_length_cm == pytest.approx(
        math.sqrt(D_1000 * 3600.0)
    )

    two_step = thermal_budget("B", [(900.0, 600.0), (1100.0, 3600.0)])
    D_900 = diffusivity("B", 900.0)
    D_1100 = diffusivity("B", 1100.0)
    assert two_step.Dt_cm2 == pytest.approx(
        D_900 * 600.0 + D_1100 * 3600.0
    )
    assert two_step.diffusion_length_cm == pytest.approx(
        math.sqrt(D_900 * 600.0 + D_1100 * 3600.0)
    )
    assert two_step.steps[0].diffusion_length_cm == pytest.approx(
        math.sqrt(D_900 * 600.0)
    )
    assert two_step.steps[1].diffusion_length_cm == pytest.approx(
        math.sqrt(D_1100 * 3600.0)
    )


def test_thermal_budget_time_boundary_both_sides() -> None:
    """A zero-time step contributes zero; negative time raises."""
    zero_step = thermal_budget_step("B", 1000.0, 0.0)
    assert zero_step.Dt_cm2 == 0.0
    assert zero_step.diffusion_length_cm == 0.0
    with pytest.raises(ValueError, match="time_s"):
        thermal_budget_step("B", 1000.0, -1.0)
    with pytest.raises(ValueError, match="time_s"):
        thermal_budget("B", [(1000.0, -1.0)])

    zero_budget = thermal_budget("B", [(1000.0, 0.0)])
    assert zero_budget.Dt_cm2 == 0.0
    assert zero_budget.diffusion_length_cm == 0.0
    positive_budget = thermal_budget("B", [(1000.0, 1.0)])
    assert positive_budget.diffusion_length_cm > zero_budget.diffusion_length_cm
    mixed = thermal_budget("B", [(1000.0, 0.0), (1000.0, 1.0)])
    assert mixed.Dt_cm2 == pytest.approx(positive_budget.Dt_cm2)


def test_thermal_budget_rejects_empty_and_bad_inputs() -> None:
    with pytest.raises(ValueError, match="steps"):
        thermal_budget("B", [])
    with pytest.raises(ValueError, match="species"):
        thermal_budget("Si", [(1000.0, 1800.0)])
    with pytest.raises(ValueError, match="temperature_c"):
        thermal_budget("B", [(500.0, 1800.0)])
    with pytest.raises(ValueError, match="time_s"):
        thermal_budget("B", [(1000.0, float("nan"))])
