"""Diffusion study sweep driver (ticket #177).

Generates the report's result 2 two-step dopant diffusion figures, data and
tables:

    diffusion_profiles.csv    profile samples for Figure 1
    diffusion_profiles.png    Figure 1 (bitmap)
    diffusion_profiles.pdf    Figure 1 (vector)
    diffusion_sweep.csv       C_B sweep rows and the Deck 05 hand-check row
    diffusion_junction.png    Figure 2 (bitmap)
    diffusion_junction.pdf    Figure 2 (vector)
    diffusion_results.md      results tables with their source files named
    diffusion_captions.md     figure captions naming this script and parameters

Run from project-fabrication-sim/:

    uv run python figures/make_diffusion.py

Every profile, dose and junction depth goes through fabsim.diffusion and
fabsim.drivein. The intrinsic Arrhenius rows D0, E_A and the solid-solubility
C_s values are in project-fabrication-sim/constants.md on branch
research/p2-constants at 2de7091, section 1.3 (D05 s20 table; Plummer Table
7.3, p. 349; Plummer Fig. 7.4, p. 340 reproduced on D05 s6). The hand check
is the Deck 05 boron example at C_B = 1e16 cm^-3 (D05 s23-s24) as worked in
constants.md sections 4.7-4.9, not the ICW #4 design (constants.md section 5
item 8). The deck C_s value 1.3e20 cm^-3 is quoted on D05 s23 and recorded in
constants.md section 4.7; the Fig. 7.4 table gives 1.20e20 cm^-3 at 900 C, and
constants.md section 5 item 2 says not to mix the two in one sweep. The sweep
therefore uses 1.20e20 cm^-3 and the hand check keeps 1.3e20 cm^-3 in a
separate row.
"""

from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

from fabsim.diffusion import diffusivity, predeposition
from fabsim.drivein import drivein, thermal_budget

# Deck 05 boron worked example, constants.md sections 4.7-4.9 (D05 s23-s24).
# C_s = 1.3e20 cm^-3 is the value quoted on D05 s23; the Fig. 7.4 table row at
# 900 C is 1.20e20 cm^-3 (constants.md section 1.3 and section 5 item 2).
DECK05_C_S_CM3 = 1.3e20
DECK05_PREDEP_T_C = 900.0
DECK05_PREDEP_TIME_S = 600.0
DECK05_DRIVEIN_T_C = 1100.0
DECK05_DRIVEIN_TIME_S = 3600.0
DECK05_C_B_CM3 = 1.0e16

# Background concentration sweep, 1e14 to 1e17 cm^-3.
SWEEP_C_B_CM3 = (
    1.0e14,
    2.0e14,
    5.0e14,
    1.0e15,
    2.0e15,
    5.0e15,
    1.0e16,
    2.0e16,
    5.0e16,
    1.0e17,
)
REPORT_C_B_CM3 = (1.0e14, 1.0e15, 1.0e16, 1.0e17)

# Profile depth grid, 1 nm to 10 um in 241 logarithmically spaced points.
PROFILE_X_NM = [
    1.0 * (10000.0 / 1.0) ** (index / 240.0) for index in range(241)
]

CS_SOURCE = (
    "constants.md section 1.3 solid-solubility table "
    "(Plummer Fig. 7.4; D05 s6)"
)
D_SOURCE = (
    "constants.md section 1.3 (D05 s20 table; Plummer Table 7.3, p. 349)"
)


@dataclass(frozen=True)
class SpeciesRecipe:
    """One predeposition and drive-in recipe for the C_B sweep."""

    species: str
    predep_temperature_c: float
    predep_time_s: float
    predep_surface_concentration_cm3: float
    drivein_temperature_c: float
    drivein_time_s: float


# C_s rows from constants.md section 1.3: B at 900 C is 1.20e20, P at 900 C
# is 7.00e20, As at 1100 C is 2.00e21. The As curve starts at 1100 C, so no
# As C_s is sourced below 1100 C (constants.md section 1.3 and section 5
# item 6). As drive-in is at 1200 C so the delta-source ratio stays small.
SWEEP_RECIPES = (
    SpeciesRecipe("B", 900.0, 600.0, 1.20e20, 1100.0, 3600.0),
    SpeciesRecipe("P", 900.0, 600.0, 7.00e20, 1100.0, 3600.0),
    SpeciesRecipe("As", 1100.0, 600.0, 2.00e21, 1200.0, 3600.0),
)

PROFILES_CSV_NAME = "diffusion_profiles.csv"
PROFILES_PNG_NAME = "diffusion_profiles.png"
PROFILES_PDF_NAME = "diffusion_profiles.pdf"
SWEEP_CSV_NAME = "diffusion_sweep.csv"
JUNCTION_PNG_NAME = "diffusion_junction.png"
JUNCTION_PDF_NAME = "diffusion_junction.pdf"
RESULTS_NAME = "diffusion_results.md"
CAPTIONS_NAME = "diffusion_captions.md"

PROFILE_COLUMNS = (
    "case",
    "step",
    "species",
    "temperature_c",
    "time_s",
    "C_s_cm3",
    "dose_cm2",
    "D_cm2_per_s",
    "x_nm",
    "concentration_cm3",
)

SWEEP_COLUMNS = (
    "case",
    "species",
    "background_C_B_cm3",
    "predep_T_c",
    "predep_t_s",
    "predep_C_s_cm3",
    "predep_D_cm2_per_s",
    "predep_Q_cm2",
    "predep_xj_nm",
    "drivein_T_c",
    "drivein_t_s",
    "drivein_D_cm2_per_s",
    "drivein_C0_cm3",
    "drivein_xj_nm",
    "drivein_xj_um",
    "validity_ratio",
)


def _f(value: float, spec: str = ".6g") -> str:
    return format(value, spec)


def _sci(value: float) -> str:
    return f"{value:.4e}"


def _fmt_nm(value_nm: float) -> str:
    return f"{value_nm:.6g}"


def build_profile_rows() -> list[dict[str, str]]:
    """Sample the two-step profiles and the sweep-recipe drive-in profiles."""

    rows: list[dict[str, str]] = []

    def add_profile(
        *,
        case: str,
        step: str,
        species: str,
        temperature_c: float,
        time_s: float,
        C_s_cm3: float | None,
        dose_cm2: float,
        D_cm2_per_s: float,
        concentration_at,
    ) -> None:
        for x_nm in PROFILE_X_NM:
            concentration = concentration_at(x_nm * 1.0e-7)
            rows.append(
                {
                    "case": case,
                    "step": step,
                    "species": species,
                    "temperature_c": _f(temperature_c, ".1f"),
                    "time_s": _f(time_s, ".1f"),
                    "C_s_cm3": "" if C_s_cm3 is None else _f(C_s_cm3),
                    "dose_cm2": _f(dose_cm2),
                    "D_cm2_per_s": _f(D_cm2_per_s),
                    "x_nm": _f(x_nm),
                    "concentration_cm3": _f(concentration),
                }
            )

    # Figure 1 panel (a): the Deck 05 boron example.
    predep = predeposition(
        DECK05_PREDEP_T_C,
        DECK05_PREDEP_TIME_S,
        "B",
        DECK05_C_S_CM3,
    )
    drivein_result = drivein(
        DECK05_DRIVEIN_T_C,
        DECK05_DRIVEIN_TIME_S,
        "B",
        predep.Q_cm2,
    )
    add_profile(
        case="deck05_example",
        step="predep_erfc",
        species="B",
        temperature_c=DECK05_PREDEP_T_C,
        time_s=DECK05_PREDEP_TIME_S,
        C_s_cm3=DECK05_C_S_CM3,
        dose_cm2=predep.Q_cm2,
        D_cm2_per_s=predep.D_cm2_per_s,
        concentration_at=predep.profile,
    )
    add_profile(
        case="deck05_example",
        step="drivein_gaussian",
        species="B",
        temperature_c=DECK05_DRIVEIN_T_C,
        time_s=DECK05_DRIVEIN_TIME_S,
        C_s_cm3=None,
        dose_cm2=drivein_result.dose_cm2,
        D_cm2_per_s=drivein_result.D_cm2_per_s,
        concentration_at=drivein_result.profile,
    )

    # Figure 1 panel (b): sweep-recipe drive-in profiles for B, P and As.
    for recipe in SWEEP_RECIPES:
        predep = predeposition(
            recipe.predep_temperature_c,
            recipe.predep_time_s,
            recipe.species,
            recipe.predep_surface_concentration_cm3,
        )
        drivein_result = drivein(
            recipe.drivein_temperature_c,
            recipe.drivein_time_s,
            recipe.species,
            predep.Q_cm2,
        )
        add_profile(
            case="sweep_recipe",
            step="drivein_gaussian",
            species=recipe.species,
            temperature_c=recipe.drivein_temperature_c,
            time_s=recipe.drivein_time_s,
            C_s_cm3=None,
            dose_cm2=drivein_result.dose_cm2,
            D_cm2_per_s=drivein_result.D_cm2_per_s,
            concentration_at=drivein_result.profile,
        )
    return rows


def build_sweep_rows() -> list[dict[str, str]]:
    """Build the C_B sweep rows and the separate Deck 05 hand-check row."""

    rows: list[dict[str, str]] = []

    def add_row(
        *,
        case: str,
        recipe: SpeciesRecipe,
        predep,
        drivein_result,
        validity_ratio: float,
        background_cm3: float,
    ) -> None:
        predep_x_j_nm = predep.profile.junction_depth_cm(background_cm3) * 1.0e7
        drivein_x_j_um = (
            drivein_result.profile.junction_depth_cm(background_cm3) * 1.0e4
        )
        rows.append(
            {
                "case": case,
                "species": recipe.species,
                "background_C_B_cm3": _f(background_cm3),
                "predep_T_c": _f(recipe.predep_temperature_c, ".1f"),
                "predep_t_s": _f(recipe.predep_time_s, ".1f"),
                "predep_C_s_cm3": _f(
                    recipe.predep_surface_concentration_cm3
                ),
                "predep_D_cm2_per_s": _f(predep.D_cm2_per_s),
                "predep_Q_cm2": _f(predep.Q_cm2),
                "predep_xj_nm": _f(predep_x_j_nm),
                "drivein_T_c": _f(recipe.drivein_temperature_c, ".1f"),
                "drivein_t_s": _f(recipe.drivein_time_s, ".1f"),
                "drivein_D_cm2_per_s": _f(drivein_result.D_cm2_per_s),
                "drivein_C0_cm3": _f(
                    drivein_result.surface_concentration_cm3
                ),
                "drivein_xj_nm": _f(drivein_x_j_um * 1000.0),
                "drivein_xj_um": _f(drivein_x_j_um),
                "validity_ratio": _f(validity_ratio),
            }
        )

    deck_recipe = SpeciesRecipe(
        "B",
        DECK05_PREDEP_T_C,
        DECK05_PREDEP_TIME_S,
        DECK05_C_S_CM3,
        DECK05_DRIVEIN_T_C,
        DECK05_DRIVEIN_TIME_S,
    )
    deck_predep = predeposition(
        deck_recipe.predep_temperature_c,
        deck_recipe.predep_time_s,
        deck_recipe.species,
        deck_recipe.predep_surface_concentration_cm3,
    )
    deck_drivein = drivein(
        deck_recipe.drivein_temperature_c,
        deck_recipe.drivein_time_s,
        deck_recipe.species,
        deck_predep.Q_cm2,
    )
    add_row(
        case="deck05_handcheck",
        recipe=deck_recipe,
        predep=deck_predep,
        drivein_result=deck_drivein,
        validity_ratio=(
            deck_predep.profile.diffusion_length_cm
            / deck_drivein.diffusion_length_cm
        ),
        background_cm3=DECK05_C_B_CM3,
    )

    for recipe in SWEEP_RECIPES:
        predep = predeposition(
            recipe.predep_temperature_c,
            recipe.predep_time_s,
            recipe.species,
            recipe.predep_surface_concentration_cm3,
        )
        drivein_result = drivein(
            recipe.drivein_temperature_c,
            recipe.drivein_time_s,
            recipe.species,
            predep.Q_cm2,
        )
        validity_ratio = (
            predep.profile.diffusion_length_cm
            / drivein_result.diffusion_length_cm
        )
        for background_cm3 in SWEEP_C_B_CM3:
            add_row(
                case="sweep",
                recipe=recipe,
                predep=predep,
                drivein_result=drivein_result,
                validity_ratio=validity_ratio,
                background_cm3=background_cm3,
            )
    return rows


def write_csv(name: str, columns: tuple[str, ...], rows: list[dict[str, str]]) -> Path:
    path = HERE / name
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(columns), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return path


def read_csv(name: str) -> list[dict[str, str]]:
    with (HERE / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _relative_difference(got: float, expected: float) -> float:
    return abs(got - expected) / abs(expected)


def run_cross_checks() -> list[tuple[str, float, float, str, str, float]]:
    """Verify the constants-table values and return the check rows.

    Each row is (check, got, expected, unit, expected-value source, rel diff).
    Expected values and their sources are the exact values printed in the named
    constants.md sections or table rows. The tolerance is 1 percent because
    the constants table rounds intermediate hand values, for example
    D = 1.43e-13 cm^2/s and Q = 1.1e14 cm^-2.
    """

    predep = predeposition(
        DECK05_PREDEP_T_C,
        DECK05_PREDEP_TIME_S,
        "B",
        DECK05_C_S_CM3,
    )
    drivein_result = drivein(
        DECK05_DRIVEIN_T_C,
        DECK05_DRIVEIN_TIME_S,
        "B",
        predep.Q_cm2,
    )
    budget = thermal_budget(
        "B",
        [
            (DECK05_PREDEP_T_C, DECK05_PREDEP_TIME_S),
            (DECK05_DRIVEIN_T_C, DECK05_DRIVEIN_TIME_S),
        ],
    )

    checks = [
        (
            "D(B, 900 C)",
            diffusivity("B", 900.0),
            9.31e-16,
            "cm^2/s",
            "constants.md section 1.3 computed D(T) table",
            0.01,
        ),
        (
            "D(B, 1100 C)",
            diffusivity("B", 1100.0),
            1.44e-13,
            "cm^2/s",
            "constants.md section 1.3 computed D(T) table",
            0.01,
        ),
        (
            "D(P, 900 C)",
            diffusivity("P", 900.0),
            7.38e-16,
            "cm^2/s",
            "constants.md section 1.3 computed D(T) table",
            0.01,
        ),
        (
            "D(P, 1100 C)",
            diffusivity("P", 1100.0),
            1.48e-13,
            "cm^2/s",
            "constants.md section 1.3 computed D(T) table",
            0.01,
        ),
        (
            "D(As, 1100 C)",
            diffusivity("As", 1100.0),
            2.10e-14,
            "cm^2/s",
            "constants.md section 1.3 computed D(T) table",
            0.01,
        ),
        (
            "D(As, 1200 C)",
            diffusivity("As", 1200.0),
            2.07e-13,
            "cm^2/s",
            "constants.md section 1.3 computed D(T) table",
            0.01,
        ),
        (
            "Predeposition dose Q (Deck 05, C_s = 1.3e20)",
            predep.Q_cm2,
            1.1e14,
            "cm^-2",
            "constants.md section 4.7 (D05 s23-s24; recorded 1.1e14)",
            0.01,
        ),
        (
            "Predeposition x_j at C_B = 1e16 (Deck 05)",
            predep.profile.junction_depth_cm(DECK05_C_B_CM3) * 1.0e7,
            41.8,
            "nm",
            "constants.md section 4.7 (D05 s23-s24; recorded 41.8 nm)",
            0.01,
        ),
        (
            "Drive-in C(0,t) (Deck 05)",
            drivein_result.surface_concentration_cm3,
            2.74e18,
            "cm^-3",
            "constants.md section 4.8 (D05 s24; hand value 2.74e18)",
            0.01,
        ),
        (
            "Drive-in x_j at C_B = 1e16 (Deck 05)",
            drivein_result.profile.junction_depth_cm(DECK05_C_B_CM3) * 1.0e4,
            1.076,
            "um",
            "constants.md section 4.8 (D05 s24; recorded 1.076 um)",
            0.01,
        ),
        (
            "Thermal budget sqrt((Dt)_eff) (Deck 05 two steps)",
            budget.diffusion_length_cm * 1.0e7,
            227.0,
            "nm",
            "constants.md section 4.9 (D05 s22; recorded 227 nm)",
            0.01,
        ),
        (
            "Drive-in step share of (Dt)_eff (Deck 05)",
            budget.steps[1].Dt_cm2 / budget.Dt_cm2,
            0.999,
            "fraction",
            "constants.md section 4.9 (D05 s22; recorded 99.9 %)",
            0.01,
        ),
        (
            "Validity ratio sqrt(D1 t1)/sqrt(D2 t2) (Deck 05)",
            predep.profile.diffusion_length_cm
            / drivein_result.diffusion_length_cm,
            0.0329,
            "ratio",
            "constants.md section 4.8 (D05 s24; recorded 0.0329)",
            0.01,
        ),
    ]

    results: list[tuple[str, float, float, str, str, float]] = []
    for check, got, expected, unit, source, tolerance in checks:
        relative = _relative_difference(got, expected)
        if relative > tolerance:
            raise SystemExit(
                f"cross-check failed: {check}: got {got:.6g} {unit}, "
                f"expected {expected:.6g} {unit} ({source}), "
                f"relative difference {relative * 100:.2f} % > "
                f"{tolerance * 100:.1f} %"
            )
        print(
            f"cross-check ok: {check}: got {got:.6g} {unit} "
            f"(expected {expected:.6g} {unit}, source: {source})"
        )
        results.append((check, got, expected, unit, source, relative))
    return results


def build_profile_figure(
    rows: list[dict[str, str]],
    sweep_rows: list[dict[str, str]],
) -> None:
    color = {"B": "#1f5fa8", "P": "#b23a2f", "As": "#2f7d32"}
    species_label = {"B": "B", "P": "P", "As": "As"}
    deck_rows = [row for row in sweep_rows if row["case"] == "deck05_handcheck"]
    if len(deck_rows) != 1:
        raise SystemExit(
            f"expected one deck05_handcheck row, found {len(deck_rows)}"
        )
    deck = deck_rows[0]

    deck_predep = [
        row for row in rows if row["case"] == "deck05_example"
        and row["step"] == "predep_erfc"
    ]
    deck_drivein = [
        row for row in rows if row["case"] == "deck05_example"
        and row["step"] == "drivein_gaussian"
    ]
    deck_predep_x = [float(row["x_nm"]) for row in deck_predep]
    deck_predep_c = [float(row["concentration_cm3"]) for row in deck_predep]
    deck_drivein_x = [float(row["x_nm"]) for row in deck_drivein]
    deck_drivein_c = [float(row["concentration_cm3"]) for row in deck_drivein]

    fig, (ax_example, ax_sweep) = plt.subplots(1, 2, figsize=(11.4, 4.6))

    ax_example.plot(
        deck_predep_x,
        deck_predep_c,
        color="#1f5fa8",
        linewidth=1.8,
        label="erfc predep, 900 C 10 min",
    )
    ax_example.plot(
        deck_drivein_x,
        deck_drivein_c,
        color="#b23a2f",
        linewidth=1.8,
        label="Gaussian drive-in, 1100 C 60 min",
    )
    ax_example.axhline(
        DECK05_C_B_CM3,
        color="#555555",
        linestyle="--",
        linewidth=1.0,
    )
    ax_example.text(
        120.0,
        DECK05_C_B_CM3 * 1.8,
        "C$_B$ = 1e16 cm$^{-3}$",
        fontsize=7.5,
        color="#333333",
    )
    # Junction markers from the Deck 05 hand-check row.
    ax_example.plot(
        float(deck["predep_xj_nm"]),
        DECK05_C_B_CM3,
        linestyle="none",
        marker="o",
        markersize=7,
        markerfacecolor="white",
        markeredgecolor="#1f5fa8",
        markeredgewidth=1.4,
    )
    ax_example.plot(
        float(deck["drivein_xj_nm"]),
        DECK05_C_B_CM3,
        linestyle="none",
        marker="s",
        markersize=7,
        markerfacecolor="white",
        markeredgecolor="#b23a2f",
        markeredgewidth=1.4,
    )
    ax_example.set_title("(a) Deck 05 boron example, C$_B$ = 1e16 cm$^{-3}$")
    ax_example.set_xlabel("Depth x (nm)")
    ax_example.set_ylabel("Concentration C (cm$^{-3}$)")
    ax_example.set_xscale("log")
    ax_example.set_yscale("log")
    ax_example.set_xlim(1.0, 1.0e4)
    ax_example.set_ylim(1.0e13, 1.0e21)
    ax_example.grid(True, which="both", color="#dddddd", linewidth=0.6)
    ax_example.legend(fontsize=7.5, loc="lower left", frameon=False)

    for recipe in SWEEP_RECIPES:
        series = sorted(
            (
                row
                for row in rows
                if row["case"] == "sweep_recipe"
                and row["species"] == recipe.species
            ),
            key=lambda row: float(row["x_nm"]),
        )
        x_nm = [float(row["x_nm"]) for row in series]
        c_values = [float(row["concentration_cm3"]) for row in series]
        ax_sweep.plot(
            x_nm,
            c_values,
            color=color[recipe.species],
            linewidth=1.8,
            label=(
                f"{species_label[recipe.species]}, drive-in "
                f"{recipe.drivein_temperature_c:g} C "
                f"{recipe.drivein_time_s / 60.0:g} min"
            ),
        )

    for c_b in (1.0e15, 1.0e16, 1.0e17):
        ax_sweep.axhline(c_b, color="#555555", linestyle=":", linewidth=1.0)
        ax_sweep.text(
            1.0e4,
            c_b * 1.35,
            f"C$_B$ = {c_b:.0e}",
            fontsize=7.5,
            color="#333333",
            ha="right",
        )
    ax_sweep.set_title("(b) Species drive-in profiles and C$_B$ levels")
    ax_sweep.set_xlabel("Depth x (nm)")
    ax_sweep.set_ylabel("Concentration C (cm$^{-3}$)")
    ax_sweep.set_xscale("log")
    ax_sweep.set_yscale("log")
    ax_sweep.set_xlim(1.0, 1.0e4)
    ax_sweep.set_ylim(1.0e13, 1.0e21)
    ax_sweep.grid(True, which="both", color="#dddddd", linewidth=0.9)
    ax_sweep.legend(fontsize=7.5, loc="lower left", frameon=False)

    fig.tight_layout()
    fig.savefig(HERE / PROFILES_PNG_NAME, dpi=200, bbox_inches="tight")
    fig.savefig(
        HERE / PROFILES_PDF_NAME,
        bbox_inches="tight",
        metadata={"CreationDate": None, "ModDate": None},
    )
    plt.close(fig)


def build_junction_figure(rows: list[dict[str, str]]) -> None:
    color = {"B": "#1f5fa8", "P": "#b23a2f", "As": "#2f7d32"}
    marker = {"B": "o", "P": "s", "As": "^"}

    sweep_rows = [row for row in rows if row["case"] == "sweep"]
    deck_rows = [row for row in rows if row["case"] == "deck05_handcheck"]
    if len(deck_rows) != 1:
        raise SystemExit(
            f"expected one deck05_handcheck row, found {len(deck_rows)}"
        )
    deck = deck_rows[0]

    fig, (ax_pre, ax_drive) = plt.subplots(1, 2, figsize=(11.4, 4.6))

    for species in ("B", "P", "As"):
        series = sorted(
            (row for row in sweep_rows if row["species"] == species),
            key=lambda row: float(row["background_C_B_cm3"]),
        )
        c_b = [float(row["background_C_B_cm3"]) for row in series]
        predep_x_j = [float(row["predep_xj_nm"]) for row in series]
        drivein_x_j = [float(row["drivein_xj_um"]) for row in series]
        ax_pre.plot(
            c_b,
            predep_x_j,
            color=color[species],
            marker=marker[species],
            markersize=4,
            linewidth=1.8,
            label=species,
        )
        ax_drive.plot(
            c_b,
            drivein_x_j,
            color=color[species],
            marker=marker[species],
            markersize=4,
            linewidth=1.8,
            label=species,
        )

    deck_c_b = float(deck["background_C_B_cm3"])
    deck_pre_x_j = float(deck["predep_xj_nm"])
    deck_drive_x_j = float(deck["drivein_xj_um"])
    marker_style = dict(
        linestyle="none",
        marker="*",
        markersize=13,
        markerfacecolor="white",
        markeredgecolor="#333333",
        markeredgewidth=1.4,
        label="Deck 05 hand check, C$_s$ = 1.3e20",
    )
    ax_pre.plot(deck_c_b, deck_pre_x_j, **marker_style)
    ax_drive.plot(deck_c_b, deck_drive_x_j, **marker_style)

    ax_pre.set_title("(a) Predeposition junction depth")
    ax_pre.set_xlabel("Background concentration C$_B$ (cm$^{-3}$)")
    ax_pre.set_ylabel("Junction depth x$_j$ (nm)")
    ax_pre.set_xscale("log")
    ax_pre.set_yscale("log")
    ax_pre.grid(True, which="both", color="#dddddd", linewidth=0.6)
    ax_pre.legend(fontsize=7.5, loc="lower left", frameon=False)

    ax_drive.set_title("(b) Drive-in junction depth")
    ax_drive.set_xlabel("Background concentration C$_B$ (cm$^{-3}$)")
    ax_drive.set_ylabel("Junction depth x$_j$ ($\\mu$m)")
    ax_drive.set_xscale("log")
    ax_drive.set_yscale("log")
    ax_drive.grid(True, which="both", color="#dddddd", linewidth=0.6)
    ax_drive.legend(fontsize=7.5, loc="lower left", frameon=False)

    fig.tight_layout()
    fig.savefig(HERE / JUNCTION_PNG_NAME, dpi=200, bbox_inches="tight")
    fig.savefig(
        HERE / JUNCTION_PDF_NAME,
        bbox_inches="tight",
        metadata={"CreationDate": None, "ModDate": None},
    )
    plt.close(fig)


CAPTIONS = """# Diffusion figure captions

Both figures are generated by `project-fabrication-sim/figures/make_diffusion.py`.
Figure 1 plots data from `project-fabrication-sim/figures/diffusion_profiles.csv`.
Figure 2 plots data from `project-fabrication-sim/figures/diffusion_sweep.csv`.

## Figure 1. Two-step dopant diffusion profiles

Panel (a) shows the Deck 05 boron worked example at C_B = 1e16 cm^-3 (D05
s23-s24; constants.md sections 4.7-4.8). Predeposition is 900 C for 600 s at
C_s = 1.3e20 cm^-3, the deck value quoted on D05 s23 and recorded in
constants.md section 4.7. Drive-in is 1100 C for 3600 s with the inherited
predeposition dose Q. Open markers mark the junction where C(x) = C_B.
Panel (b) shows Gaussian drive-in profiles for the sweep recipes of Figure 2
with horizontal C_B levels at 1e15, 1e16 and 1e17 cm^-3.
B recipe: predeposition 900 C for 600 s at C_s = 1.2e20 cm^-3, drive-in 1100 C
for 3600 s. P recipe: predeposition 900 C for 600 s at C_s = 7.0e20 cm^-3,
drive-in 1100 C for 3600 s. As recipe: predeposition 1100 C for 600 s at
C_s = 2.0e21 cm^-3, drive-in 1200 C for 3600 s. The C_s values are the
solid-solubility rows in constants.md section 1.3 (Plummer Fig. 7.4; D05 s6).
D(T) comes from constants.md section 1.3 (D05 s20; Plummer Table 7.3,
p. 349). Both panels use logarithmic axes. Generated by
`project-fabrication-sim/figures/make_diffusion.py`; data in
`project-fabrication-sim/figures/diffusion_profiles.csv`.

## Figure 2. Junction depth against background concentration C_B

Panel (a) gives the predeposition junction depth x_j in nm. Panel (b) gives the
drive-in junction depth x_j in um. Curves use the sweep recipes:
B predeposition 900 C for 600 s at C_s = 1.2e20 cm^-3 and drive-in 1100 C for
3600 s; P predeposition 900 C for 600 s at C_s = 7.0e20 cm^-3 and drive-in
1100 C for 3600 s; As predeposition 1100 C for 600 s at C_s = 2.0e21 cm^-3 and
drive-in 1200 C for 3600 s. C_s values come from constants.md section 1.3
solid-solubility table (Plummer Fig. 7.4; D05 s6). D(T) comes from
constants.md section 1.3 (D05 s20; Plummer Table 7.3, p. 349). C_B spans ten
values from 1e14 to 1e17 cm^-3. Open star markers show the Deck 05 boron hand
check at C_B = 1e16 cm^-3 with C_s = 1.3e20 cm^-3, kept separate from the
sweep curves (constants.md section 4.7 and section 5 item 2). Both panels use
logarithmic axes. Generated by `project-fabrication-sim/figures/make_diffusion.py`;
data in `project-fabrication-sim/figures/diffusion_sweep.csv`.
"""


def write_results(
    profile_rows: list[dict[str, str]],
    sweep_rows: list[dict[str, str]],
    cross_checks: list[tuple[str, float, float, str, str, float]],
) -> None:
    lines = [
        "# Diffusion study results",
        "",
        "Generated by `project-fabrication-sim/figures/make_diffusion.py`.",
        f"Profile figure data: `project-fabrication-sim/figures/{PROFILES_CSV_NAME}` "
        f"({len(profile_rows)} rows). Sweep figure and table data: "
        f"`project-fabrication-sim/figures/{SWEEP_CSV_NAME}` "
        f"({len(sweep_rows)} rows).",
        "",
        "The constants come from `project-fabrication-sim/constants.md` on "
        "branch `research/p2-constants` at 2de7091. The diffusivity rows are "
        "in section 1.3 (D05 s20 table; Plummer Table 7.3, p. 349). The "
        "solid-solubility C_s rows are in section 1.3 (Plummer Fig. 7.4, "
        "p. 340, reproduced on D05 s6). The hand check is the Deck 05 boron "
        "example at C_B = 1e16 cm^-3 (D05 s23-s24; constants.md sections "
        "4.7-4.9), not the ICW #4 design (constants.md section 5 item 8).",
        "",
        "## Table 1. Cross-checks against the constants table",
        "",
        "Kernel values are computed here from `fabsim.diffusion` and "
        "`fabsim.drivein`. Expected values are the rounded values printed in "
        "the named constants.md sections or table rows. The relative "
        "difference tolerance is 1 percent for every row. Data file: "
        f"`project-fabrication-sim/figures/{SWEEP_CSV_NAME}`; the hand check "
        "is the `case=deck05_handcheck` row.",
        "",
        "| Check | Kernel value | Expected | Unit | Expected-value source | Rel. diff |",
        "|---|---:|---:|---|---|---:|",
    ]
    for check, got, expected, unit, source, relative in cross_checks:
        lines.append(
            f"| {check} | {got:.6g} | {expected:.6g} | {unit} | {source} | "
            f"{relative * 100:.2f} % |"
        )

    lines += [
        "",
        "The small differences come from rounded hand intermediate values in "
        "constants.md. Sections 4.7 and 4.8 quote D = 9.3e-16 cm^2/s at "
        "900 C, D = 1.43e-13 cm^2/s at 1100 C and Q = 1.1e14 cm^-2. The "
        "kernel evaluates the exact Arrhenius D(T), 9.30836e-16 and "
        "1.43934e-13 cm^2/s, and gives Q = 1.09625e14 cm^-2, 41.7869 nm and "
        "1.07781 um against the recorded 41.8 nm and 1.076 um.",
        "",
        "## Table 2. Sweep recipes and parameter values",
        "",
        "C_s values are the Fig. 7.4 table rows in constants.md section 1.3: "
        "B at 900 C is 1.20e20 cm^-3, P at 900 C is 7.00e20 cm^-3, As at 1100 C "
        "is 2.00e21 cm^-3. constants.md section 5 item 2 says not to mix the "
        "Fig. 7.4 table C_s with the Deck 05 value 1.3e20 cm^-3 in one sweep. "
        "The sweep uses the table values. The hand-check row keeps 1.3e20 cm^-3 "
        "and is stored separately as `case=deck05_handcheck`; Figure 2 draws "
        "only the `case=sweep` rows as curves. The As predep T is 1100 C "
        "because the Fig. 7.4 As curve starts at 1100 C, so no As C_s is "
        "sourced below 1100 C (constants.md section 1.3 and section 5 item 6).",
        "",
        "| Species | Predep T (C) | Predep t (s) | C_s (cm^-3) | C_s source | Drive-in T (C) | Drive-in t (s) | Q (cm^-2) | sqrt(D1 t1)/sqrt(D2 t2) |",
        "|---|---:|---:|---:|---|---:|---:|---:|---:|",
    ]
    sweep_only = [row for row in sweep_rows if row["case"] == "sweep"]
    for recipe in SWEEP_RECIPES:
        first = next(
            row
            for row in sweep_only
            if row["species"] == recipe.species
            and float(row["background_C_B_cm3"]) == SWEEP_C_B_CM3[0]
        )
        lines.append(
            f"| {recipe.species} | {float(first['predep_T_c']):g} | "
            f"{float(first['predep_t_s']):g} | "
            f"{float(first['predep_C_s_cm3']):.2e} | {CS_SOURCE} | "
            f"{float(first['drivein_T_c']):g} | "
            f"{float(first['drivein_t_s']):g} | "
            f"{float(first['predep_Q_cm2']):.4g} | "
            f"{float(first['validity_ratio']):.4g} |"
        )
    lines += [
        "",
        "The As delta-source validity ratio is 0.130, against 0.033 for B and "
        "0.029 for P. The drive-in Gaussian branch assumes "
        "sqrt(D1 t1) << sqrt(D2 t2) (constants.md section 2.2 Case II and "
        "section 4.8); the As ratio is larger because the lowest sourced As C_s "
        "is at 1100 C and the As predep cannot run at 900 C.",
        "",
        "## Table 3. Junction depth x_j against C_B at 1e14, 1e15, 1e16 and 1e17 cm^-3",
        "",
        "Data file: "
        f"`project-fabrication-sim/figures/{SWEEP_CSV_NAME}`. The full sweep "
        f"covers {len(SWEEP_C_B_CM3)} C_B values from 1e14 to 1e17 cm^-3 for "
        "each species.",
        "",
        "| Species | C_B (cm^-3) | Predep x_j (nm) | Drive-in x_j (um) |",
        "|---|---:|---:|---:|",
    ]
    for recipe in SWEEP_RECIPES:
        for c_b in REPORT_C_B_CM3:
            row = next(
                row
                for row in sweep_only
                if row["species"] == recipe.species
                and float(row["background_C_B_cm3"]) == c_b
            )
            lines.append(
                f"| {recipe.species} | {float(row['background_C_B_cm3']):.0e} | "
                f"{float(row['predep_xj_nm']):.3f} | "
                f"{float(row['drivein_xj_um']):.5f} |"
            )

    lines += [
        "",
        "Figures: `project-fabrication-sim/figures/diffusion_profiles.png` and "
        "`.pdf`; `project-fabrication-sim/figures/diffusion_junction.png` and "
        "`.pdf`. Captions: `project-fabrication-sim/figures/diffusion_captions.md`.",
        "",
    ]
    (HERE / RESULTS_NAME).write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    HERE.mkdir(parents=True, exist_ok=True)
    cross_checks = run_cross_checks()
    profile_rows = build_profile_rows()
    write_csv(PROFILES_CSV_NAME, PROFILE_COLUMNS, profile_rows)
    written_profiles = read_csv(PROFILES_CSV_NAME)

    sweep_rows = build_sweep_rows()
    write_csv(SWEEP_CSV_NAME, SWEEP_COLUMNS, sweep_rows)
    written_sweep = read_csv(SWEEP_CSV_NAME)
    build_profile_figure(written_profiles, written_sweep)
    build_junction_figure(written_sweep)

    write_results(written_profiles, written_sweep, cross_checks)
    (HERE / CAPTIONS_NAME).write_text(CAPTIONS, encoding="utf-8")
    print(
        f"wrote {HERE / PROFILES_CSV_NAME} ({len(written_profiles)} rows), "
        f"{PROFILES_PNG_NAME} and {PROFILES_PDF_NAME}"
    )
    print(
        f"wrote {HERE / SWEEP_CSV_NAME} ({len(written_sweep)} rows), "
        f"{JUNCTION_PNG_NAME} and {JUNCTION_PDF_NAME}"
    )
    print(f"wrote {RESULTS_NAME} and {CAPTIONS_NAME}")


if __name__ == "__main__":
    main()
