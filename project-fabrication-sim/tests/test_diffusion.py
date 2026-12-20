"""Tests for the intrinsic diffusivity and erfc predeposition kernel (#174)."""

from __future__ import annotations

import math

import pytest

from fabsim.diffusion import (
    BOLTZMANN_EV_PER_K,
    CONSTANT_SOURCE_REGIME,
    DIFFUSIVITY_TABLE,
    KELVIN_OFFSET,
    VALID_TEMPERATURE_MAX_C,
    VALID_TEMPERATURE_MIN_C,
    diffusivity,
    erfc_profile,
    junction_depth_cm,
    predeposition,
    predeposition_dose,
)


def test_every_diffusivity_row_names_its_source() -> None:
    """Each Arrhenius row cites D05 s20 and Plummer Table 7.3."""
    assert set(DIFFUSIVITY_TABLE) == {"B", "P", "As"}
    for species, row in DIFFUSIVITY_TABLE.items():
        assert row.species == species
        assert "D05 s20" in row.source
        assert "Table 7.3" in row.source
        assert "constants.md section 1.3" in row.source


def test_sourceless_constant_values_match_table() -> None:
    """constants.md sections 1.1 and 1.3: k, T0 and the D0/Ea rows."""
    assert BOLTZMANN_EV_PER_K == pytest.approx(8.62e-5)
    assert KELVIN_OFFSET == pytest.approx(273.15)
    assert DIFFUSIVITY_TABLE["B"].D0_cm2_per_s == pytest.approx(1.0)
    assert DIFFUSIVITY_TABLE["B"].Ea_eV == pytest.approx(3.5)
    assert DIFFUSIVITY_TABLE["P"].D0_cm2_per_s == pytest.approx(4.70)
    assert DIFFUSIVITY_TABLE["P"].Ea_eV == pytest.approx(3.68)
    assert DIFFUSIVITY_TABLE["As"].D0_cm2_per_s == pytest.approx(9.17)
    assert DIFFUSIVITY_TABLE["As"].Ea_eV == pytest.approx(3.99)
    assert VALID_TEMPERATURE_MIN_C == pytest.approx(600.0)
    assert VALID_TEMPERATURE_MAX_C == pytest.approx(1200.0)


@pytest.mark.parametrize(
    ("species", "temperature_c", "expected_cm2_per_s"),
    [
        # constants.md section 1.3 computed D(T) at the sweep temperatures.
        ("B", 900.0, 9.31e-16),
        ("B", 1000.0, 1.41e-14),
        ("B", 1100.0, 1.44e-13),
        ("B", 1200.0, 1.07e-12),
        ("P", 900.0, 7.38e-16),
        ("P", 1000.0, 1.29e-14),
        ("P", 1100.0, 1.48e-13),
        ("P", 1200.0, 1.22e-12),
        ("As", 900.0, 6.71e-17),
        ("As", 1000.0, 1.49e-15),
        ("As", 1100.0, 2.10e-14),
        ("As", 1200.0, 2.07e-13),
    ],
)
def test_diffusivity_matches_computed_table(
    species: str,
    temperature_c: float,
    expected_cm2_per_s: float,
) -> None:
    """D(T) = D0 exp(-Ea/kT) reproduces constants.md section 4.6 table."""
    assert diffusivity(species, temperature_c) == pytest.approx(
        expected_cm2_per_s, rel=0.01
    )


def test_diffusivity_deck_cross_check() -> None:
    """D05 s23-s24 quotes B at 900 C = 9.3e-16 and 1100 C = 1.43e-13."""
    assert diffusivity("B", 900.0) == pytest.approx(9.3e-16, rel=0.002)
    assert diffusivity("B", 1100.0) == pytest.approx(1.43e-13, rel=0.01)
    assert diffusivity("P", 980.0) == pytest.approx(7.5e-15, rel=0.01)


def test_diffusivity_increases_with_temperature() -> None:
    for species in ("B", "P", "As"):
        values = [diffusivity(species, T) for T in (600.0, 900.0, 1200.0)]
        assert values[0] < values[1] < values[2]


@pytest.mark.parametrize("temperature_c", [600.0, 1200.0])
def test_diffusivity_accepts_range_boundaries(temperature_c: float) -> None:
    assert diffusivity("B", temperature_c) > 0.0


@pytest.mark.parametrize(
    "temperature_c",
    [
        600.0 - 1e-9,
        1200.0 + 1e-9,
        500.0,
        1300.0,
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_diffusivity_rejects_temperature_outside_sourced_range(
    temperature_c: float,
) -> None:
    """Both sides of the 600-1200 C intrinsic validity range raise."""
    with pytest.raises(ValueError, match="temperature_c"):
        diffusivity("B", temperature_c)


@pytest.mark.parametrize("species", ["", "b", "Si", "In", None])
def test_diffusivity_rejects_unknown_species(species: str) -> None:
    with pytest.raises(ValueError, match="species"):
        diffusivity(species, 1000.0)


def test_predeposition_deck05_boron_example() -> None:
    """D05 s23-s24 / constants.md section 4.7: Q ~ 1.1e14 cm^-2, x_j ~ 41.8 nm."""
    result = predeposition(
        900.0,
        600.0,
        "B",
        1.3e20,
    )
    assert result.species == "B"
    assert result.temperature_c == pytest.approx(900.0)
    assert result.time_s == pytest.approx(600.0)
    assert result.D_cm2_per_s == pytest.approx(9.3e-16, rel=0.002)
    assert result.Q_cm2 == pytest.approx(1.1e14, rel=0.01)
    assert result.profile.regime == CONSTANT_SOURCE_REGIME
    assert "constant-source" in result.profile.regime
    assert "D05 s11-s12" in result.source
    assert "Table 7.3" in result.source
    assert result.profile(0.0) == pytest.approx(1.3e20, rel=1e-12)
    x_j_cm = result.profile.junction_depth_cm(1.0e16)
    assert x_j_cm == pytest.approx(41.8e-7, rel=0.01)
    assert result.profile(x_j_cm) == pytest.approx(1.0e16, rel=1e-6)


def test_predeposition_profile_and_dose_expressions() -> None:
    """Check the erfc and dose expressions directly at a known x."""
    T = 1000.0
    t = 1800.0
    C_s = 2.0e20
    result = predeposition(T, t, "P", C_s)
    D = diffusivity("P", T)
    assert result.D_cm2_per_s == pytest.approx(D)
    assert result.Q_cm2 == pytest.approx(
        2.0 * C_s * math.sqrt(D * t / math.pi)
    )
    assert result.profile.diffusion_length_cm == pytest.approx(math.sqrt(D * t))
    x_cm = 2.0 * math.sqrt(D * t)
    assert result.profile(x_cm) == pytest.approx(
        C_s * math.erfc(1.0)
    )


def test_dose_zero_time_boundary_and_both_sides() -> None:
    """t < 0 raises, t = 0 gives Q = 0, t > 0 gives Q > 0."""
    D = diffusivity("B", 900.0)
    C_s = 1.3e20
    with pytest.raises(ValueError, match="time_s"):
        predeposition_dose(C_s, D, -1e-12)
    assert predeposition_dose(C_s, D, 0.0) == 0.0
    assert predeposition_dose(C_s, D, 1e-12) > 0.0


def test_profile_zero_time_step_branch_and_both_sides() -> None:
    """At t = 0 the profile is a step: C(0,0) = C_s and C(x>0,0) = 0."""
    D = diffusivity("B", 900.0)
    C_s = 1.3e20
    with pytest.raises(ValueError, match="time_s"):
        erfc_profile(0.0, surface_concentration_cm3=C_s, D_cm2_per_s=D, time_s=-1.0)
    assert erfc_profile(
        0.0, surface_concentration_cm3=C_s, D_cm2_per_s=D, time_s=0.0
    ) == C_s
    assert erfc_profile(
        1e-7, surface_concentration_cm3=C_s, D_cm2_per_s=D, time_s=0.0
    ) == 0.0
    assert erfc_profile(
        1e-14, surface_concentration_cm3=C_s, D_cm2_per_s=D, time_s=1e-12
    ) > 0.0


def test_profile_x_boundary_both_sides() -> None:
    """The semi-infinite profile is defined for x >= 0; negative x raises."""
    D = diffusivity("B", 900.0)
    C_s = 1.3e20
    kwargs = {"surface_concentration_cm3": C_s, "D_cm2_per_s": D, "time_s": 600.0}
    with pytest.raises(ValueError, match="x_cm"):
        erfc_profile(-1e-12, **kwargs)
    assert erfc_profile(0.0, **kwargs) == pytest.approx(C_s, rel=1e-12)
    assert 0.0 < erfc_profile(1e-12, **kwargs) < C_s


@pytest.mark.parametrize(
    "kwargs",
    [
        {"surface_concentration_cm3": 0.0, "D_cm2_per_s": 1e-15, "time_s": 600.0},
        {"surface_concentration_cm3": -1e20, "D_cm2_per_s": 1e-15, "time_s": 600.0},
        {"surface_concentration_cm3": 1e20, "D_cm2_per_s": 0.0, "time_s": 600.0},
        {"surface_concentration_cm3": 1e20, "D_cm2_per_s": -1e-15, "time_s": 600.0},
        {"surface_concentration_cm3": 1e20, "D_cm2_per_s": 1e-15, "time_s": -1.0},
        {"surface_concentration_cm3": float("nan"), "D_cm2_per_s": 1e-15, "time_s": 600.0},
        {"surface_concentration_cm3": 1e20, "D_cm2_per_s": float("inf"), "time_s": 600.0},
    ],
)
def test_profile_rejects_bad_parameters(kwargs: dict[str, float]) -> None:
    with pytest.raises(ValueError):
        erfc_profile(1e-7, **kwargs)
    with pytest.raises(ValueError):
        predeposition_dose(
            kwargs["surface_concentration_cm3"],
            kwargs["D_cm2_per_s"],
            kwargs["time_s"],
        )


@pytest.mark.parametrize("x_cm", [float("nan"), float("inf"), float("-inf")])
def test_profile_rejects_nonfinite_x(x_cm: float) -> None:
    with pytest.raises(ValueError, match="x_cm"):
        erfc_profile(
            x_cm,
            surface_concentration_cm3=1e20,
            D_cm2_per_s=1e-15,
            time_s=600.0,
        )


def test_junction_branch_boundary_both_sides() -> None:
    """A junction exists only for C_B < C_s; equality or above raises."""
    D = diffusivity("B", 900.0)
    C_s = 1.3e20
    x_just_below = junction_depth_cm(C_s, C_s * (1.0 - 1e-12), D, 600.0)
    assert x_just_below > 0.0
    assert x_just_below < 1e-13
    for C_B in (C_s, C_s + 1.0, 2.0 * C_s):
        with pytest.raises(ValueError, match="no junction"):
            junction_depth_cm(C_s, C_B, D, 600.0)


@pytest.mark.parametrize(
    "C_B", [0.0, -1e16, float("nan"), float("inf")]
)
def test_junction_rejects_invalid_background(C_B: float) -> None:
    with pytest.raises(ValueError, match="background_concentration_cm3"):
        junction_depth_cm(1.3e20, C_B, 1e-15, 600.0)


def test_junction_zero_time_boundary_and_both_sides() -> None:
    D = diffusivity("B", 900.0)
    with pytest.raises(ValueError, match="time_s"):
        junction_depth_cm(1.3e20, 1e16, D, -1.0)
    assert junction_depth_cm(1.3e20, 1e16, D, 0.0) == 0.0
    assert junction_depth_cm(1.3e20, 1e16, D, 1.0) > 0.0


def test_predeposition_rejects_bad_inputs() -> None:
    with pytest.raises(ValueError, match="surface_concentration_cm3"):
        predeposition(900.0, 600.0, "B", 0.0)
    with pytest.raises(ValueError, match="time_s"):
        predeposition(900.0, -1.0, "B", 1.3e20)
    with pytest.raises(ValueError, match="temperature_c"):
        predeposition(500.0, 600.0, "B", 1.3e20)
    with pytest.raises(ValueError, match="species"):
        predeposition(900.0, 600.0, "Si", 1.3e20)
