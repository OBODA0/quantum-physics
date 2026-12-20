"""Sensitivity study driver (ticket #182).

Runs one sweep per parameter around a frozen baseline recipe and writes:

    sensitivity_sweep.csv          every sweep point and its outputs
    sensitivity_effect_table.csv   the effect table (parameter, range, change, direction)
    sensitivity_effect.png         figure (bitmap)
    sensitivity_effect.pdf         figure (vector)
    sensitivity_results.md         baseline recipe, effect table, cross-checks, limits
    sensitivity_captions.md        figure caption naming this script and its inputs

Run from project-fabrication-sim/:

    uv run python figures/make_sensitivity.py

The six parameter families are temperature T, oxidation duration and step
sequence, ambient (dry O2 or wet H2O), silicon orientation (100)/(111), dopant
species and background concentration C_B, and initial oxide x_i (tau). Every
number goes through fabsim.oxidation, fabsim.diffusion and fabsim.drivein.
Constants and hand checks are from project-fabrication-sim/constants.md on
branch research/p2-constants at 2de7091, sections 1.2, 1.3, 2.1, 2.2, 3.1 and
4.1 to 4.9. The script asserts those constants-table cross-checks before it
writes any data and prints every exact value with its source.
"""

from __future__ import annotations

import csv
import sys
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
from fabsim.oxidation import (
    ORIENTATION_FACTOR_100,
    OxidationStep,
    lookup_constants,
    oxidize_step,
    run_oxidation_sequence,
    tau_from_initial_oxide_h,
)

# Frozen baseline recipe. All six sweeps keep these values except the one
# parameter they vary.
RATE_MODEL = "arrhenius"
BASELINE = {
    "ambient": "dry",
    "orientation": "100",
    "rate_model": RATE_MODEL,
    "oxidation_T_c": 1100.0,
    "oxidation_time_h": 1.0,
    "initial_oxide_nm": 0.0,
    "species": "B",
    "predep_T_c": 900.0,
    "predep_time_s": 600.0,
    "predep_Cs_cm3": 1.20e20,
    "C_B_cm3": 1.0e16,
    "drivein_T_c": 1100.0,
    "drivein_time_s": 3600.0,
}

# Solid-solubility rows used by the sweeps, constants.md section 1.3
# (Plummer Fig. 7.4, p. 340 reproduced on D05 s6). The As curve starts at
# 1100 C, so As has no sourced C_s below that temperature.
CS_B_900_CM3 = 1.20e20
CS_P_900_CM3 = 7.00e20
CS_AS_1100_CM3 = 2.00e21
CS_SOURCE = "constants.md section 1.3 solid-solubility table (Plummer Fig. 7.4; D05 s6)"

# Sourced species recipes. B and P predeposit at 900 C and drive in at 1100 C;
# As predeposits at 1100 C and drives in at 1200 C because its C_s starts at
# 1100 C and the delta-source ratio must stay small (constants.md section 1.3
# and section 5 item 6; make_diffusion.py uses the same recipes).
SPECIES_RECIPES = {
    "B": {
        "predep_T_c": 900.0,
        "predep_time_s": 600.0,
        "predep_Cs_cm3": CS_B_900_CM3,
        "drivein_T_c": 1100.0,
        "drivein_time_s": 3600.0,
    },
    "P": {
        "predep_T_c": 900.0,
        "predep_time_s": 600.0,
        "predep_Cs_cm3": CS_P_900_CM3,
        "drivein_T_c": 1100.0,
        "drivein_time_s": 3600.0,
    },
    "As": {
        "predep_T_c": 1100.0,
        "predep_time_s": 600.0,
        "predep_Cs_cm3": CS_AS_1100_CM3,
        "drivein_T_c": 1200.0,
        "drivein_time_s": 3600.0,
    },
}

# Sweep grids.
TEMPERATURE_SWEEP_C = (1000.0, 1050.0, 1100.0, 1150.0, 1200.0)
DURATION_SWEEP_H = (0.25, 0.5, 1.0, 2.0, 4.0)
AMBIENT_SWEEP = ("dry", "wet")
ORIENTATION_SWEEP = ("100", "111")
SPECIES_SWEEP = ("B", "P", "As")
C_B_SWEEP_CM3 = (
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
INITIAL_OXIDE_SWEEP_NM = (0.0, 10.0, 20.0, 50.0, 100.0)

SEQ_SINGLE_LABEL = "single dry 1 h"
SEQ_DWD_LABEL = "dry-wet-dry 0.25/0.5/0.25 h"

CSV_NAME = "sensitivity_sweep.csv"
EFFECT_CSV_NAME = "sensitivity_effect_table.csv"
PNG_NAME = "sensitivity_effect.png"
PDF_NAME = "sensitivity_effect.pdf"
RESULTS_NAME = "sensitivity_results.md"
CAPTIONS_NAME = "sensitivity_captions.md"

COLUMNS = (
    "parameter",
    "sweep",
    "sweep_value",
    "sweep_unit",
    "species",
    "predep_T_c",
    "predep_time_s",
    "predep_Cs_cm3",
    "predep_D_cm2_per_s",
    "C_B_cm3",
    "ambient",
    "orientation",
    "oxidation_T_c",
    "oxidation_time_h",
    "initial_x_nm",
    "tau_h",
    "drivein_T_c",
    "drivein_time_s",
    "drivein_D_cm2_per_s",
    "drivein_C0_cm3",
    "x_ox_nm",
    "predep_xj_nm",
    "drivein_xj_um",
    "Q_cm2",
    "validity_ratio",
    "sqrtDt_nm",
    "note",
)

EFFECT_COLUMNS = ("parameter", "range", "change_in_output", "direction")


def _f(value: float, spec: str = ".6g") -> str:
    return format(value, spec)


def _blank(parameter: str, sweep: str, sweep_value: str, sweep_unit: str) -> dict[str, str]:
    row = {column: "" for column in COLUMNS}
    row.update(
        {
            "parameter": parameter,
            "sweep": sweep,
            "sweep_value": sweep_value,
            "sweep_unit": sweep_unit,
        }
    )
    return row


# Model-check counters. Each kernel output is checked against its defining
# equation before it reaches the CSV.
_MODEL_CHECKS = {
    "oxidation_rows": 0,
    "oxidation_max_residual": 0.0,
    "diffusion_rows": 0,
    "diffusion_max_residual": 0.0,
    "budget_rows": 0,
    "budget_max_residual": 0.0,
}


def _diffusion_outputs(
    *,
    species: str,
    predep_T_c: float,
    predep_time_s: float,
    predep_Cs_cm3: float,
    drivein_T_c: float,
    drivein_time_s: float,
    C_B_cm3: float,
) -> dict[str, float]:
    """Run one two-step diffusion recipe and check C(x_j) = C_B."""
    predep = predeposition(
        predep_T_c, predep_time_s, species, predep_Cs_cm3
    )
    drive = drivein(drivein_T_c, drivein_time_s, species, predep.Q_cm2)
    predep_xj_cm = predep.profile.junction_depth_cm(C_B_cm3)
    drive_xj_cm = drive.profile.junction_depth_cm(C_B_cm3)

    for label, profile, xj_cm in (
        ("predeposition", predep.profile, predep_xj_cm),
        ("drive-in", drive.profile, drive_xj_cm),
    ):
        got = profile.concentration_at(xj_cm)
        residual = abs(got / C_B_cm3 - 1.0)
        if residual > 1.0e-9:
            raise SystemExit(
                f"model check failed: {label} C(x_j)={got:.6g} cm^-3 "
                f"against C_B={C_B_cm3:.6g} cm^-3, relative residual {residual:.3e}"
            )
        _MODEL_CHECKS["diffusion_rows"] += 1
        _MODEL_CHECKS["diffusion_max_residual"] = max(
            _MODEL_CHECKS["diffusion_max_residual"], residual
        )

    budget = thermal_budget(
        species,
        [(predep_T_c, predep_time_s), (drivein_T_c, drivein_time_s)],
    )
    sum_dt = sum(step.D_cm2_per_s * step.time_s for step in budget.steps)
    budget_residual = abs(budget.diffusion_length_cm**2 / sum_dt - 1.0)
    if budget_residual > 1.0e-12:
        raise SystemExit(
            f"model check failed: thermal budget length squared "
            f"{budget.diffusion_length_cm**2:.6g} cm^2 against sum D*t "
            f"{sum_dt:.6g} cm^2, relative residual {budget_residual:.3e}"
        )
    _MODEL_CHECKS["budget_rows"] += 1
    _MODEL_CHECKS["budget_max_residual"] = max(
        _MODEL_CHECKS["budget_max_residual"], budget_residual
    )

    return {
        "predep_D_cm2_per_s": predep.D_cm2_per_s,
        "Q_cm2": predep.Q_cm2,
        "predep_xj_nm": predep_xj_cm * 1.0e7,
        "drivein_D_cm2_per_s": drive.D_cm2_per_s,
        "drivein_C0_cm3": drive.surface_concentration_cm3,
        "drivein_xj_um": drive_xj_cm * 1.0e4,
        "validity_ratio": (
            predep.profile.diffusion_length_cm / drive.diffusion_length_cm
        ),
        "sqrtDt_nm": budget.diffusion_length_cm * 1.0e7,
    }


def _oxidation_outputs(
    *,
    ambient: str,
    orientation: str,
    temperature_c: float,
    time_h: float,
    initial_oxide_nm: float,
) -> dict[str, float]:
    """Run one oxidation leg and check the Deal-Grove master equation."""
    result = oxidize_step(
        ambient=ambient,
        temperature_c=temperature_c,
        duration_h=time_h,
        orientation=orientation,
        rate_model=RATE_MODEL,
        initial_thickness_um=initial_oxide_nm / 1000.0,
    )
    consts = result.constants
    x_um = result.end_thickness_um
    lhs = x_um * x_um / consts.B_um2_per_h + x_um / (consts.B_um2_per_h / consts.A_um)
    rhs = time_h + result.tau_h
    residual = abs(lhs - rhs) / max(rhs, 1.0)
    if residual > 1.0e-12:
        raise SystemExit(
            f"model check failed: Deal-Grove residual {residual:.3e} for "
            f"{ambient} {temperature_c:g} C ({orientation}) "
            f"{time_h:g} h, x_i={initial_oxide_nm:g} nm"
        )
    _MODEL_CHECKS["oxidation_rows"] += 1
    _MODEL_CHECKS["oxidation_max_residual"] = max(
        _MODEL_CHECKS["oxidation_max_residual"], residual
    )
    return {
        "x_ox_nm": result.end_thickness_um * 1000.0,
        "tau_h": result.tau_h,
    }


def build_rows() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []

    # 1. Temperature T: applied to the 1 h dry oxidation and the 3600 s
    # drive-in; the 900 C predeposition stays fixed.
    for temperature_c in TEMPERATURE_SWEEP_C:
        ox = _oxidation_outputs(
            ambient="dry",
            orientation="100",
            temperature_c=temperature_c,
            time_h=1.0,
            initial_oxide_nm=0.0,
        )
        diff = _diffusion_outputs(
            species="B",
            predep_T_c=900.0,
            predep_time_s=600.0,
            predep_Cs_cm3=CS_B_900_CM3,
            drivein_T_c=temperature_c,
            drivein_time_s=3600.0,
            C_B_cm3=1.0e16,
        )
        row = _blank("Temperature T", "temperature", _f(temperature_c, "g"), "C")
        row.update(
            {
                "species": "B",
                "predep_T_c": _f(900.0, "g"),
                "predep_time_s": _f(600.0, "g"),
                "predep_Cs_cm3": _f(CS_B_900_CM3),
                "predep_D_cm2_per_s": _f(diff["predep_D_cm2_per_s"]),
                "C_B_cm3": _f(1.0e16),
                "ambient": "dry",
                "orientation": "100",
                "oxidation_T_c": _f(temperature_c, "g"),
                "oxidation_time_h": _f(1.0, "g"),
                "initial_x_nm": _f(0.0, "g"),
                "tau_h": _f(ox["tau_h"]),
                "drivein_T_c": _f(temperature_c, "g"),
                "drivein_time_s": _f(3600.0, "g"),
                "drivein_D_cm2_per_s": _f(diff["drivein_D_cm2_per_s"]),
                "drivein_C0_cm3": _f(diff["drivein_C0_cm3"]),
                "x_ox_nm": _f(ox["x_ox_nm"]),
                "predep_xj_nm": _f(diff["predep_xj_nm"]),
                "drivein_xj_um": _f(diff["drivein_xj_um"]),
                "Q_cm2": _f(diff["Q_cm2"]),
                "validity_ratio": _f(diff["validity_ratio"]),
                "sqrtDt_nm": _f(diff["sqrtDt_nm"]),
                "note": (
                    "oxidation and drive-in at T; B predep fixed at 900 C "
                    "for 600 s"
                ),
            }
        )
        rows.append(row)

    # 2a. Oxidation duration t on a single dry leg at 1100 C.
    for duration_h in DURATION_SWEEP_H:
        ox = _oxidation_outputs(
            ambient="dry",
            orientation="100",
            temperature_c=1100.0,
            time_h=duration_h,
            initial_oxide_nm=0.0,
        )
        row = _blank("Duration t", "duration", _f(duration_h, "g"), "h")
        row.update(
            {
                "ambient": "dry",
                "orientation": "100",
                "oxidation_T_c": _f(1100.0, "g"),
                "oxidation_time_h": _f(duration_h, "g"),
                "initial_x_nm": _f(0.0, "g"),
                "tau_h": _f(ox["tau_h"]),
                "x_ox_nm": _f(ox["x_ox_nm"]),
                "note": "single dry oxidation leg at 1100 C",
            }
        )
        rows.append(row)

    # 2b. Step sequence at the same total 1 h time and 1100 C.
    sequences = (
        (
            SEQ_SINGLE_LABEL,
            [
                OxidationStep(
                    "dry",
                    1100.0,
                    duration_h=1.0,
                    orientation="100",
                    rate_model="arrhenius",
                )
            ],
        ),
        (
            SEQ_DWD_LABEL,
            [
                OxidationStep(
                    "dry",
                    1100.0,
                    duration_h=0.25,
                    orientation="100",
                    rate_model="arrhenius",
                ),
                OxidationStep(
                    "wet",
                    1100.0,
                    duration_h=0.5,
                    orientation="100",
                    rate_model="arrhenius",
                ),
                OxidationStep(
                    "dry",
                    1100.0,
                    duration_h=0.25,
                    orientation="100",
                    rate_model="arrhenius",
                ),
            ],
        ),
    )
    for label, steps in sequences:
        result = run_oxidation_sequence(steps, initial_thickness_um=0.0)
        row = _blank("Step sequence", "sequence", label, "sequence")
        row.update(
            {
                "ambient": "dry-wet-dry" if len(steps) > 1 else "dry",
                "orientation": "100",
                "oxidation_T_c": _f(1100.0, "g"),
                "oxidation_time_h": _f(1.0, "g"),
                "initial_x_nm": _f(0.0, "g"),
                "x_ox_nm": _f(result.final_thickness_um * 1000.0),
                "note": (
                    "same total 1 h at 1100 C on (100); "
                    f"legs: {len(steps)}"
                ),
            }
        )
        rows.append(row)

    # 3. Ambient dry O2 against wet H2O at 1100 C for 1 h.
    for ambient in AMBIENT_SWEEP:
        ox = _oxidation_outputs(
            ambient=ambient,
            orientation="100",
            temperature_c=1100.0,
            time_h=1.0,
            initial_oxide_nm=0.0,
        )
        row = _blank("Ambient", "ambient", ambient, "ambient")
        row.update(
            {
                "ambient": ambient,
                "orientation": "100",
                "oxidation_T_c": _f(1100.0, "g"),
                "oxidation_time_h": _f(1.0, "g"),
                "initial_x_nm": _f(0.0, "g"),
                "tau_h": _f(ox["tau_h"]),
                "x_ox_nm": _f(ox["x_ox_nm"]),
                "note": "1 h oxidation at 1100 C on (100)",
            }
        )
        rows.append(row)

    # 4. Orientation (100) against (111) at 1100 C dry for 1 h.
    for orientation in ORIENTATION_SWEEP:
        ox = _oxidation_outputs(
            ambient="dry",
            orientation=orientation,
            temperature_c=1100.0,
            time_h=1.0,
            initial_oxide_nm=0.0,
        )
        row = _blank("Orientation", "orientation", orientation, "orientation")
        row.update(
            {
                "ambient": "dry",
                "orientation": orientation,
                "oxidation_T_c": _f(1100.0, "g"),
                "oxidation_time_h": _f(1.0, "g"),
                "initial_x_nm": _f(0.0, "g"),
                "tau_h": _f(ox["tau_h"]),
                "x_ox_nm": _f(ox["x_ox_nm"]),
                "note": "dry oxidation at 1100 C for 1 h",
            }
        )
        rows.append(row)

    # 5a. Dopant species B, P, As at C_B = 1e16 cm^-3, each with its sourced
    # C_s and recipe.
    for species in SPECIES_SWEEP:
        recipe = SPECIES_RECIPES[species]
        diff = _diffusion_outputs(
            species=species,
            predep_T_c=recipe["predep_T_c"],
            predep_time_s=recipe["predep_time_s"],
            predep_Cs_cm3=recipe["predep_Cs_cm3"],
            drivein_T_c=recipe["drivein_T_c"],
            drivein_time_s=recipe["drivein_time_s"],
            C_B_cm3=1.0e16,
        )
        row = _blank("Dopant species", "species", species, "species")
        row.update(
            {
                "species": species,
                "predep_T_c": _f(recipe["predep_T_c"], "g"),
                "predep_time_s": _f(recipe["predep_time_s"], "g"),
                "predep_Cs_cm3": _f(recipe["predep_Cs_cm3"]),
                "predep_D_cm2_per_s": _f(diff["predep_D_cm2_per_s"]),
                "C_B_cm3": _f(1.0e16),
                "drivein_T_c": _f(recipe["drivein_T_c"], "g"),
                "drivein_time_s": _f(recipe["drivein_time_s"], "g"),
                "drivein_D_cm2_per_s": _f(diff["drivein_D_cm2_per_s"]),
                "drivein_C0_cm3": _f(diff["drivein_C0_cm3"]),
                "predep_xj_nm": _f(diff["predep_xj_nm"]),
                "drivein_xj_um": _f(diff["drivein_xj_um"]),
                "Q_cm2": _f(diff["Q_cm2"]),
                "validity_ratio": _f(diff["validity_ratio"]),
                "sqrtDt_nm": _f(diff["sqrtDt_nm"]),
                "note": (
                    f"predep {recipe['predep_T_c']:g} C {recipe['predep_time_s']:g} s "
                    f"at C_s from constants.md section 1.3; "
                    f"drive-in {recipe['drivein_T_c']:g} C "
                    f"{recipe['drivein_time_s']:g} s"
                ),
            }
        )
        rows.append(row)

    # 5b. Background concentration C_B on the baseline boron recipe.
    for c_b in C_B_SWEEP_CM3:
        diff = _diffusion_outputs(
            species="B",
            predep_T_c=900.0,
            predep_time_s=600.0,
            predep_Cs_cm3=CS_B_900_CM3,
            drivein_T_c=1100.0,
            drivein_time_s=3600.0,
            C_B_cm3=c_b,
        )
        row = _blank("Background C_B", "background_C_B", _f(c_b), "cm^-3")
        row.update(
            {
                "species": "B",
                "predep_T_c": _f(900.0, "g"),
                "predep_time_s": _f(600.0, "g"),
                "predep_Cs_cm3": _f(CS_B_900_CM3),
                "predep_D_cm2_per_s": _f(diff["predep_D_cm2_per_s"]),
                "C_B_cm3": _f(c_b),
                "drivein_T_c": _f(1100.0, "g"),
                "drivein_time_s": _f(3600.0, "g"),
                "drivein_D_cm2_per_s": _f(diff["drivein_D_cm2_per_s"]),
                "drivein_C0_cm3": _f(diff["drivein_C0_cm3"]),
                "predep_xj_nm": _f(diff["predep_xj_nm"]),
                "drivein_xj_um": _f(diff["drivein_xj_um"]),
                "Q_cm2": _f(diff["Q_cm2"]),
                "validity_ratio": _f(diff["validity_ratio"]),
                "sqrtDt_nm": _f(diff["sqrtDt_nm"]),
                "note": "baseline B recipe, C_B varied",
            }
        )
        rows.append(row)

    # 6. Initial oxide x_i (tau) at 1100 C dry for 1 h on (100).
    for x_i_nm in INITIAL_OXIDE_SWEEP_NM:
        ox = _oxidation_outputs(
            ambient="dry",
            orientation="100",
            temperature_c=1100.0,
            time_h=1.0,
            initial_oxide_nm=x_i_nm,
        )
        row = _blank("Initial oxide x_i", "initial_oxide", _f(x_i_nm, "g"), "nm")
        row.update(
            {
                "ambient": "dry",
                "orientation": "100",
                "oxidation_T_c": _f(1100.0, "g"),
                "oxidation_time_h": _f(1.0, "g"),
                "initial_x_nm": _f(x_i_nm, "g"),
                "tau_h": _f(ox["tau_h"]),
                "x_ox_nm": _f(ox["x_ox_nm"]),
                "note": (
                    "tau = (x_i^2 + A x_i)/B at 1100 C dry on (100), "
                    "Arrhenius rate model"
                ),
            }
        )
        rows.append(row)

    return rows


def _rows_for(rows: list[dict[str, str]], sweep: str) -> list[dict[str, str]]:
    return [row for row in rows if row["sweep"] == sweep]


def _row_by_value(
    rows: list[dict[str, str]], sweep: str, value: str
) -> dict[str, str]:
    matches = [
        row
        for row in rows
        if row["sweep"] == sweep and row["sweep_value"] == value
    ]
    if len(matches) != 1:
        raise SystemExit(
            f"expected one {sweep!r} row with value {value!r}, found {len(matches)}"
        )
    return matches[0]


def _val(row: dict[str, str], column: str) -> float:
    return float(row[column])


def build_effect_rows(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    effect_rows: list[dict[str, str]] = []

    def add(parameter: str, range_text: str, change: str, direction: str) -> None:
        effect_rows.append(
            {
                "parameter": parameter,
                "range": range_text,
                "change_in_output": change,
                "direction": direction,
            }
        )

    temp = sorted(
        _rows_for(rows, "temperature"), key=lambda row: float(row["sweep_value"])
    )
    if len(temp) < 2:
        raise SystemExit("temperature sweep needs at least two rows")
    t_first, t_last = temp[0], temp[-1]
    t_range = (
        f"{float(t_first['sweep_value']):g} to "
        f"{float(t_last['sweep_value']):g} C"
    )
    ox_a, ox_b = _val(t_first, "x_ox_nm"), _val(t_last, "x_ox_nm")
    add(
        "Temperature T",
        t_range,
        f"Oxide thickness {ox_a:.1f} to {ox_b:.1f} nm (x{ox_b / ox_a:.2f})",
        "Increases with T",
    )
    xj_a, xj_b = _val(t_first, "drivein_xj_um"), _val(t_last, "drivein_xj_um")
    add(
        "Temperature T",
        t_range,
        f"Drive-in junction depth {xj_a:.3f} to {xj_b:.3f} um "
        f"(x{xj_b / xj_a:.2f})",
        "Increases with T",
    )
    b_a, b_b = _val(t_first, "sqrtDt_nm"), _val(t_last, "sqrtDt_nm")
    add(
        "Temperature T",
        t_range,
        f"Thermal budget sqrt((Dt)_eff) {b_a:.1f} to {b_b:.1f} nm "
        f"(x{b_b / b_a:.2f})",
        "Increases with T",
    )

    duration = sorted(
        _rows_for(rows, "duration"), key=lambda row: float(row["sweep_value"])
    )
    d_first, d_last = duration[0], duration[-1]
    d_a, d_b = _val(d_first, "x_ox_nm"), _val(d_last, "x_ox_nm")
    add(
        "Duration t",
        f"{float(d_first['sweep_value']):g} to "
        f"{float(d_last['sweep_value']):g} h",
        f"Oxide thickness {d_a:.1f} to {d_b:.1f} nm (x{d_b / d_a:.2f})",
        "Increases with t",
    )

    seq_dry = _row_by_value(rows, "sequence", SEQ_SINGLE_LABEL)
    seq_dwd = _row_by_value(rows, "sequence", SEQ_DWD_LABEL)
    s_a, s_b = _val(seq_dry, "x_ox_nm"), _val(seq_dwd, "x_ox_nm")
    add(
        "Step sequence",
        "single dry 1 h to dry-wet-dry 0.25/0.5/0.25 h at the same total 1 h",
        f"Oxide thickness {s_a:.1f} to {s_b:.1f} nm (x{s_b / s_a:.2f})",
        "Increases with the wet leg",
    )

    amb_dry = _row_by_value(rows, "ambient", "dry")
    amb_wet = _row_by_value(rows, "ambient", "wet")
    a_a, a_b = _val(amb_dry, "x_ox_nm"), _val(amb_wet, "x_ox_nm")
    add(
        "Ambient",
        "dry O2 to wet H2O",
        f"Oxide thickness {a_a:.1f} to {a_b:.1f} nm (x{a_b / a_a:.2f})",
        "Increases in wet H2O",
    )

    ori_100 = _row_by_value(rows, "orientation", "100")
    ori_111 = _row_by_value(rows, "orientation", "111")
    o_a, o_b = _val(ori_100, "x_ox_nm"), _val(ori_111, "x_ox_nm")
    add(
        "Orientation",
        "(100) to (111)",
        f"Oxide thickness {o_a:.1f} to {o_b:.1f} nm (x{o_b / o_a:.2f})",
        "Increases on (111)",
    )

    sp_b = _row_by_value(rows, "species", "B")
    sp_p = _row_by_value(rows, "species", "P")
    sp_as = _row_by_value(rows, "species", "As")
    xj_vals = (
        _val(sp_b, "drivein_xj_um"),
        _val(sp_p, "drivein_xj_um"),
        _val(sp_as, "drivein_xj_um"),
    )
    add(
        "Dopant species",
        "B to P to As at C_B = 1e16 cm^-3, sourced recipes",
        "Drive-in junction depth "
        f"{xj_vals[0]:.3f}, {xj_vals[1]:.3f}, {xj_vals[2]:.3f} um",
        "Increases from B to P to As",
    )
    budget_vals = (
        _val(sp_b, "sqrtDt_nm"),
        _val(sp_p, "sqrtDt_nm"),
        _val(sp_as, "sqrtDt_nm"),
    )
    add(
        "Dopant species",
        "B to P to As at C_B = 1e16 cm^-3, sourced recipes",
        "Thermal budget sqrt((Dt)_eff) "
        f"{budget_vals[0]:.1f}, {budget_vals[1]:.1f}, "
        f"{budget_vals[2]:.1f} nm",
        "Increases from B to P to As",
    )

    cb = sorted(
        _rows_for(rows, "background_C_B"),
        key=lambda row: float(row["sweep_value"]),
    )
    c_first, c_last = cb[0], cb[-1]
    c_range = (
        f"{_val(c_first, 'sweep_value'):.0e} to "
        f"{_val(c_last, 'sweep_value'):.0e} cm^-3"
    )
    cx_a, cx_b = _val(c_first, "drivein_xj_um"), _val(c_last, "drivein_xj_um")
    add(
        "Background C_B",
        c_range,
        f"Drive-in junction depth {cx_a:.3f} to {cx_b:.3f} um "
        f"(x{cx_b / cx_a:.2f})",
        "Decreases with C_B",
    )
    pj_a, pj_b = _val(c_first, "predep_xj_nm"), _val(c_last, "predep_xj_nm")
    add(
        "Background C_B",
        c_range,
        f"Predeposition junction depth {pj_a:.1f} to {pj_b:.1f} nm "
        f"(x{pj_b / pj_a:.2f})",
        "Decreases with C_B",
    )

    xi = sorted(
        _rows_for(rows, "initial_oxide"),
        key=lambda row: float(row["sweep_value"]),
    )
    x_first, x_last = xi[0], xi[-1]
    xi_a, xi_b = _val(x_first, "x_ox_nm"), _val(x_last, "x_ox_nm")
    add(
        "Initial oxide x_i",
        f"{float(x_first['sweep_value']):g} to "
        f"{float(x_last['sweep_value']):g} nm (tau "
        f"{_val(x_first, 'tau_h'):.3f} to {_val(x_last, 'tau_h'):.3f} h)",
        f"Oxide thickness {xi_a:.1f} to {xi_b:.1f} nm "
        f"(+{(xi_b - xi_a) / xi_a * 100.0:.1f} %)",
        "Increases with x_i",
    )

    return effect_rows


def _check_value(
    name: str,
    got: float,
    expected: float,
    unit: str,
    source: str,
    tolerance: float = 0.01,
) -> tuple[str, float, float, str, str, float]:
    relative = abs(got - expected) / abs(expected)
    if relative > tolerance:
        raise SystemExit(
            f"cross-check failed: {name}: got {got:.6g} {unit}, "
            f"expected {expected:.6g} {unit} ({source}), "
            f"relative difference {relative * 100:.2f} % > "
            f"{tolerance * 100:.1f} %"
        )
    print(
        f"cross-check ok: {name}: got {got:.6g} {unit} "
        f"(expected {expected:.6g} {unit}, source: {source})"
    )
    return (name, got, expected, unit, source, relative)


def run_cross_checks() -> list[tuple[str, float, float, str, str, float]]:
    """Assert constants-table values and hand checks from constants.md.

    Expected values are the rounded numbers printed in constants.md on branch
    research/p2-constants at 2de7091. The tolerance is 1 percent because the
    table rounds intermediate hand values; the orientation factor is exact.
    """
    checks: list[tuple[str, float, float, str, str, float]] = []

    checks.append(
        _check_value(
            "Orientation factor (B/A)_111/(B/A)_100",
            ORIENTATION_FACTOR_100,
            1.68,
            "ratio",
            "constants.md section 1.2 (D04 s16 note to Table 6.2; D04 s17)",
            1.0e-12,
        )
    )

    ox_specs = (
        ("dry", 1000.0, "111", "B", "B", 0.01048),
        ("dry", 1000.0, "100", "BA", "(B/A)_100", 0.04514),
        ("dry", 1000.0, "100", "A", "A_100", 0.2320),
        ("dry", 1100.0, "111", "BA", "(B/A)_111", 0.2860),
        ("dry", 1100.0, "100", "BA", "(B/A)_100", 0.1702),
        ("dry", 1100.0, "100", "A", "A_100", 0.1392),
        ("dry", 1100.0, "100", "B", "B", 0.02369),
        ("wet", 1100.0, "100", "B", "B", 0.5305),
        ("wet", 1100.0, "100", "BA", "(B/A)_100", 2.919),
        ("wet", 1100.0, "100", "A", "A_100", 0.1817),
        ("wet", 1000.0, "100", "BA", "(B/A)_100", 0.7489),
        ("wet", 1200.0, "100", "BA", "(B/A)_100", 9.458),
        ("dry", 1200.0, "100", "A", "A_100", 0.08951),
    )
    for ambient, temperature_c, orientation, quantity, label, expected in ox_specs:
        consts = lookup_constants(
            ambient, temperature_c, orientation, rate_model="arrhenius"
        )
        if quantity == "B":
            got = consts.B_um2_per_h
            unit = "um^2/h"
        elif quantity == "BA":
            got = consts.B_um2_per_h / consts.A_um
            unit = "um/h"
        else:
            got = consts.A_um
            unit = "um"
        checks.append(
            _check_value(
                f"{ambient} O2/H2O {temperature_c:g} C ({orientation}) {label}",
                got,
                expected,
                unit,
                "constants.md section 3.1 (D04 s16 Table 6.2)",
            )
        )

    checks.append(
        _check_value(
            "Initial-oxide tau, x_i = 20 nm, dry 1000 C (100), table model",
            tau_from_initial_oxide_h(0.02, A_um=0.2772, B_um2_per_h=0.0117),
            0.508,
            "h",
            "constants.md section 4.4 (D04 s13)",
        )
    )
    checks.append(
        _check_value(
            "Initial-oxide tau, x_i = 15 nm, dry 1000 C (100), table model",
            tau_from_initial_oxide_h(0.015, A_um=0.2772, B_um2_per_h=0.0117),
            0.375,
            "h",
            "constants.md section 4.4 (D04 s13)",
        )
    )

    ox_times = (
        ("dry", 1000.0, "100", 100.0, "table", None, 2.85,
         "constants.md section 4.1 (D04 s13 Table 2; D04 s16)"),
        ("dry", 1000.0, "100", 100.0, "arrhenius", 0.37, 2.80,
         "constants.md section 4.1 (Arrhenius fit with tau = 0.37 h)"),
        ("wet", 1100.0, "100", 500.0, "table", None, 0.67,
         "constants.md section 4.2 (D04 s13 Table 1; D04 s16)"),
        ("wet", 1100.0, "100", 500.0, "arrhenius", None, 0.6426,
         "constants.md section 4.2 (Arrhenius fit, tau = 0)"),
    )
    for ambient, temperature_c, orientation, target_nm, rate_model, tau_h, expected, source in ox_times:
        result = oxidize_step(
            ambient=ambient,
            temperature_c=temperature_c,
            target_thickness_um=target_nm / 1000.0,
            orientation=orientation,
            rate_model=rate_model,
            tau_h=tau_h,
        )
        label = rate_model if tau_h is None else f"{rate_model}, tau = {tau_h:g} h"
        checks.append(
            _check_value(
                f"Time to {target_nm:g} nm, {ambient} {temperature_c:g} C "
                f"({orientation}), {label}",
                result.elapsed_h,
                expected,
                "h",
                source,
            )
        )

    dif_expected = {
        ("B", 900.0): 9.31e-16,
        ("B", 1000.0): 1.41e-14,
        ("B", 1100.0): 1.44e-13,
        ("B", 1200.0): 1.07e-12,
        ("P", 900.0): 7.38e-16,
        ("P", 1000.0): 1.29e-14,
        ("P", 1100.0): 1.48e-13,
        ("P", 1200.0): 1.22e-12,
        ("As", 900.0): 6.71e-17,
        ("As", 1000.0): 1.49e-15,
        ("As", 1100.0): 2.10e-14,
        ("As", 1200.0): 2.07e-13,
    }
    for (species, temperature_c), expected in dif_expected.items():
        checks.append(
            _check_value(
                f"D({species}, {temperature_c:g} C)",
                diffusivity(species, temperature_c),
                expected,
                "cm^2/s",
                "constants.md section 1.3 computed D(T) table (D05 s20; Plummer Table 7.3 p. 349)",
            )
        )

    for label, got, expected in (
        ("C_s(B, 900 C)", CS_B_900_CM3, 1.20e20),
        ("C_s(P, 900 C)", CS_P_900_CM3, 7.00e20),
        ("C_s(As, 1100 C)", CS_AS_1100_CM3, 2.00e21),
    ):
        checks.append(
            _check_value(label, got, expected, "cm^-3", CS_SOURCE, 1.0e-12)
        )

    deck_predep = predeposition(900.0, 600.0, "B", 1.3e20)
    deck_drive = drivein(1100.0, 3600.0, "B", deck_predep.Q_cm2)
    deck_budget = thermal_budget("B", [(900.0, 600.0), (1100.0, 3600.0)])
    deck_checks = (
        (
            "Predeposition dose Q (Deck 05, C_s = 1.3e20)",
            deck_predep.Q_cm2,
            1.1e14,
            "cm^-2",
            "constants.md section 4.7 (D05 s23-s24; recorded 1.1e14)",
        ),
        (
            "Predeposition x_j at C_B = 1e16 (Deck 05)",
            deck_predep.profile.junction_depth_cm(1.0e16) * 1.0e7,
            41.8,
            "nm",
            "constants.md section 4.7 (D05 s23-s24; recorded 41.8 nm)",
        ),
        (
            "Drive-in C(0,t) (Deck 05)",
            deck_drive.surface_concentration_cm3,
            2.74e18,
            "cm^-3",
            "constants.md section 4.8 (D05 s24; recorded 2.74e18)",
        ),
        (
            "Drive-in x_j at C_B = 1e16 (Deck 05)",
            deck_drive.profile.junction_depth_cm(1.0e16) * 1.0e4,
            1.076,
            "um",
            "constants.md section 4.8 (D05 s24; recorded 1.076 um)",
        ),
        (
            "Thermal budget sqrt((Dt)_eff) (Deck 05 two steps)",
            deck_budget.diffusion_length_cm * 1.0e7,
            227.0,
            "nm",
            "constants.md section 4.9 (D05 s22; recorded 227 nm)",
        ),
        (
            "Drive-in step share of (Dt)_eff (Deck 05)",
            deck_budget.steps[1].Dt_cm2 / deck_budget.Dt_cm2,
            0.999,
            "fraction",
            "constants.md section 4.9 (D05 s22; recorded 99.9 %)",
        ),
        (
            "Validity ratio sqrt(D1 t1)/sqrt(D2 t2) (Deck 05)",
            deck_predep.profile.diffusion_length_cm
            / deck_drive.diffusion_length_cm,
            0.0329,
            "ratio",
            "constants.md section 4.8 (D05 s24; recorded 0.0329)",
        ),
    )
    for name, got, expected, unit, source in deck_checks:
        checks.append(_check_value(name, got, expected, unit, source))

    return checks


def write_csv(
    name: str, columns: tuple[str, ...], rows: list[dict[str, str]]
) -> Path:
    path = HERE / name
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=list(columns), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)
    return path


def read_csv(name: str) -> list[dict[str, str]]:
    with (HERE / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _annotate_bars(ax, bars, values, spec: str) -> None:
    ymax = max(values) if values else 1.0
    pad = ymax * 0.02
    for bar, value in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            value + pad,
            format(value, spec),
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ax.set_ylim(0.0, ymax * 1.16)


def build_figure(rows: list[dict[str, str]]) -> None:
    fig, axes = plt.subplots(2, 4, figsize=(16.0, 7.8))
    ax_temp, ax_dur, ax_seq, ax_amb, ax_ori, ax_sp, ax_cb, ax_xi = axes.ravel()

    # (a) Temperature: all three outputs normalised to the 1100 C baseline.
    temp = sorted(
        _rows_for(rows, "temperature"),
        key=lambda row: float(row["sweep_value"]),
    )
    temp_c = [float(row["sweep_value"]) for row in temp]
    base_row = _row_by_value(rows, "temperature", "1100")
    series = (
        ("x_ox_nm", "Oxide thickness", "#1f5fa8", "o"),
        ("drivein_xj_um", "Drive-in x_j", "#b23a2f", "s"),
        ("sqrtDt_nm", "Thermal budget", "#2f7d32", "^"),
    )
    for column, label, colour, marker in series:
        baseline = float(base_row[column])
        values = [float(row[column]) / baseline * 100.0 for row in temp]
        ax_temp.plot(
            temp_c,
            values,
            color=colour,
            marker=marker,
            markersize=5,
            linewidth=1.8,
            label=label,
        )
    ax_temp.axhline(100.0, color="#555555", linestyle=":", linewidth=1.0)
    ax_temp.set_title("(a) Temperature T, normalised to 1100 C")
    ax_temp.set_xlabel("Hot-step temperature (C)")
    ax_temp.set_ylabel("Output (% of 1100 C baseline)")
    ax_temp.set_yscale("log")
    ax_temp.grid(True, which="both", color="#dddddd", linewidth=0.6)
    ax_temp.legend(fontsize=7.5, loc="upper left", frameon=False)

    # (b) Duration: single dry leg at 1100 C.
    duration = sorted(
        _rows_for(rows, "duration"),
        key=lambda row: float(row["sweep_value"]),
    )
    dur_h = [float(row["sweep_value"]) for row in duration]
    dur_nm = [float(row["x_ox_nm"]) for row in duration]
    ax_dur.plot(
        dur_h,
        dur_nm,
        color="#1f5fa8",
        marker="o",
        markersize=5,
        linewidth=1.8,
    )
    ax_dur.set_title("(b) Oxidation duration, 1100 C dry")
    ax_dur.set_xlabel("Oxidation time t (h)")
    ax_dur.set_ylabel("Oxide thickness (nm)")
    ax_dur.grid(True, which="both", color="#dddddd", linewidth=0.6)

    # (c) Step sequence at the same total 1 h.
    seq_single = _row_by_value(rows, "sequence", SEQ_SINGLE_LABEL)
    seq_dwd = _row_by_value(rows, "sequence", SEQ_DWD_LABEL)
    seq_values = [
        float(seq_single["x_ox_nm"]),
        float(seq_dwd["x_ox_nm"]),
    ]
    bars = ax_seq.bar(
        ["single dry", "dry-wet-dry"],
        seq_values,
        color=["#1f5fa8", "#b23a2f"],
    )
    _annotate_bars(ax_seq, bars, seq_values, ".1f")
    ax_seq.set_title("(c) Step sequence, total time 1 h")
    ax_seq.set_ylabel("Oxide thickness (nm)")
    ax_seq.grid(True, axis="y", color="#dddddd", linewidth=0.6)

    # (d) Ambient dry against wet.
    amb_dry = _row_by_value(rows, "ambient", "dry")
    amb_wet = _row_by_value(rows, "ambient", "wet")
    amb_values = [float(amb_dry["x_ox_nm"]), float(amb_wet["x_ox_nm"])]
    bars = ax_amb.bar(
        ["dry O$_2$", "wet H$_2$O"],
        amb_values,
        color=["#1f5fa8", "#b23a2f"],
    )
    _annotate_bars(ax_amb, bars, amb_values, ".1f")
    ax_amb.set_title("(d) Ambient, 1100 C for 1 h")
    ax_amb.set_ylabel("Oxide thickness (nm)")
    ax_amb.grid(True, axis="y", color="#dddddd", linewidth=0.6)

    # (e) Orientation (100) against (111).
    ori_100 = _row_by_value(rows, "orientation", "100")
    ori_111 = _row_by_value(rows, "orientation", "111")
    ori_values = [float(ori_100["x_ox_nm"]), float(ori_111["x_ox_nm"])]
    bars = ax_ori.bar(
        ["(100)", "(111)"],
        ori_values,
        color=["#1f5fa8", "#b23a2f"],
    )
    _annotate_bars(ax_ori, bars, ori_values, ".1f")
    ax_ori.set_title("(e) Orientation, dry 1100 C for 1 h")
    ax_ori.set_ylabel("Oxide thickness (nm)")
    ax_ori.grid(True, axis="y", color="#dddddd", linewidth=0.6)

    # (f) Species at C_B = 1e16 cm^-3.
    species_rows = [
        _row_by_value(rows, "species", species) for species in SPECIES_SWEEP
    ]
    sp_names = list(SPECIES_SWEEP)
    sp_values = [float(row["drivein_xj_um"]) for row in species_rows]
    bars = ax_sp.bar(
        sp_names,
        sp_values,
        color=["#1f5fa8", "#b23a2f", "#2f7d32"],
    )
    _annotate_bars(ax_sp, bars, sp_values, ".3f")
    ax_sp.set_title("(f) Species, C$_B$ = 1e16 cm$^{-3}$")
    ax_sp.set_ylabel("Drive-in x$_j$ ($\\mu$m)")
    ax_sp.grid(True, axis="y", color="#dddddd", linewidth=0.6)

    # (g) Background concentration C_B on the baseline boron recipe.
    cb = sorted(
        _rows_for(rows, "background_C_B"),
        key=lambda row: float(row["sweep_value"]),
    )
    cb_values = [float(row["sweep_value"]) for row in cb]
    cb_xj = [float(row["drivein_xj_um"]) for row in cb]
    ax_cb.plot(
        cb_values,
        cb_xj,
        color="#b23a2f",
        marker="s",
        markersize=5,
        linewidth=1.8,
    )
    ax_cb.set_xscale("log")
    ax_cb.set_yscale("log")
    ax_cb.set_title("(g) Background C$_B$, baseline B recipe")
    ax_cb.set_xlabel("Background concentration C$_B$ (cm$^{-3}$)")
    ax_cb.set_ylabel("Drive-in x$_j$ ($\\mu$m)")
    ax_cb.grid(True, which="both", color="#dddddd", linewidth=0.6)

    # (h) Initial oxide x_i (tau).
    xi = sorted(
        _rows_for(rows, "initial_oxide"),
        key=lambda row: float(row["sweep_value"]),
    )
    xi_input = [float(row["initial_x_nm"]) for row in xi]
    xi_out = [float(row["x_ox_nm"]) for row in xi]
    ax_xi.plot(
        xi_input,
        xi_out,
        color="#1f5fa8",
        marker="o",
        markersize=5,
        linewidth=1.8,
    )
    ax_xi.set_title("(h) Initial oxide x$_i$, dry 1100 C for 1 h")
    ax_xi.set_xlabel("Initial oxide x$_i$ (nm)")
    ax_xi.set_ylabel("Final oxide thickness (nm)")
    ax_xi.grid(True, which="both", color="#dddddd", linewidth=0.6)

    fig.suptitle(
        "One-at-a-time sensitivity from the baseline recipe "
        "(dry 1100 C oxidation, B 900 C predep, 1100 C drive-in)",
        fontsize=11,
    )
    fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.96))
    fig.savefig(HERE / PNG_NAME, dpi=200, bbox_inches="tight")
    fig.savefig(
        HERE / PDF_NAME,
        bbox_inches="tight",
        metadata={"CreationDate": None, "ModDate": None},
    )
    plt.close(fig)


def build_captions(baseline: dict[str, str]) -> str:
    return f"""# Sensitivity figure captions

The figure is generated by `project-fabrication-sim/figures/make_sensitivity.py`.
It plots data from `project-fabrication-sim/figures/sensitivity_sweep.csv`. The
effect table is `project-fabrication-sim/figures/sensitivity_effect_table.csv`
and the generated results are `project-fabrication-sim/figures/sensitivity_results.md`.

## Figure 1. One-at-a-time sensitivity of the oxidation and two-step diffusion outputs

Baseline recipe: dry O2 oxidation at 1100 C for 1 h on (100) silicon from a bare
wafer; boron predeposition at 900 C for 600 s at C_s = 1.20e20 cm^-3; boron
drive-in at 1100 C for 3600 s; background concentration C_B = 1e16 cm^-3. The
oxidation rate constants come from the Arrhenius fit in D04 s16 Table 6.2 with
k = 8.62e-5 eV/K, T = T_C + 273.15 K and the orientation factor 1.68 for
(100). The diffusion constants come from D05 s20 and Plummer Table 7.3, p. 349.
The solid-solubility rows come from the Plummer Fig. 7.4 table reproduced on
D05 s6. Every input is recorded in constants.md sections 1.2, 1.3, 3.1 and 4.1
to 4.9 on branch research/p2-constants.

Panel (a) varies the hot-step temperature from 1000 to 1200 C in 50 C steps.
The temperature applies to the 1 h dry oxidation and the 3600 s drive-in, with
the 900 C predeposition fixed. The panel plots each output relative to its
value at 1100 C on a logarithmic axis. Panel (b) varies the single-leg dry
oxidation time from 0.25 to 4 h at 1100 C. Panel (c) compares a single dry leg
of 1 h with a dry-wet-dry sequence of 0.25 h dry, 0.5 h wet and 0.25 h dry at
1100 C, with the same total time. Panel (d) compares dry O2 and wet H2O for 1 h
at 1100 C. Panel (e) compares (100) and (111) silicon for 1 h dry oxidation at
1100 C. Panel (f) compares B, P and As at C_B = 1e16 cm^-3 with the sourced
recipes. B and P predeposit at 900 C for 600 s at C_s = 1.20e20 and
7.00e20 cm^-3 and drive in at 1100 C for 3600 s. As predeposits at 1100 C for
600 s at C_s = 2.00e21 cm^-3 and drives in at 1200 C for 3600 s. Panel (g)
varies C_B from 1e14 to 1e17 cm^-3 for the baseline boron recipe. Panel (h)
varies the initial oxide x_i from 0 to 100 nm for 1 h dry oxidation at 1100 C,
with tau = (x_i^2 + A x_i)/B. All panels hold the rest of the baseline recipe
fixed. Baseline outputs are {float(baseline['x_ox_nm']):.1f} nm oxide
thickness, {float(baseline['predep_xj_nm']):.1f} nm predeposition x_j,
{float(baseline['drivein_xj_um']):.3f} um drive-in x_j and
{float(baseline['sqrtDt_nm']):.1f} nm thermal budget. Generated by
`project-fabrication-sim/figures/make_sensitivity.py`.
"""


def write_results(
    rows: list[dict[str, str]],
    effect_rows: list[dict[str, str]],
    cross_checks: list[tuple[str, float, float, str, str, float]],
    model_checks: dict[str, float],
    baseline: dict[str, str],
) -> None:
    lines = [
        "# Sensitivity study results",
        "",
        "Generated by `project-fabrication-sim/figures/make_sensitivity.py`.",
        f"Sweep data: `project-fabrication-sim/figures/{CSV_NAME}` "
        f"({len(rows)} rows). Effect table data: "
        f"`project-fabrication-sim/figures/{EFFECT_CSV_NAME}` "
        f"({len(effect_rows)} rows).",
        "",
        "Constants come from `project-fabrication-sim/constants.md` on branch "
        "`research/p2-constants` at 2de7091. Oxidation rate constants are the "
        "D04 s16 Table 6.2 Arrhenius fits in section 3.1, with the 1.68 "
        "(100)/(111) factor in section 1.2. Diffusivity rows are in section "
        "1.3 (D05 s20 table; Plummer Table 7.3, p. 349). Solid-solubility rows "
        "are in section 1.3 (Plummer Fig. 7.4, p. 340, reproduced on D05 s6). "
        "Hand checks are in sections 4.1, 4.2, 4.4 and 4.7 to 4.9.",
        "",
        "## Baseline recipe and outputs",
        "",
        "All six sweeps hold this recipe fixed except for the one parameter "
        "they vary.",
        "",
        "| Step | Inputs | Output |",
        "|---|---|---|",
        "| Oxidation | dry O2, 1100 C, 1 h, (100), bare wafer, Arrhenius rate model | "
        f"oxide thickness {float(baseline['x_ox_nm']):.1f} nm |",
        "| Predeposition | B, 900 C, 600 s, C_s = 1.20e20 cm^-3, C_B = 1e16 cm^-3 | "
        f"Q = {float(baseline['Q_cm2']):.4g} cm^-2, x_j = "
        f"{float(baseline['predep_xj_nm']):.1f} nm |",
        "| Drive-in | B, 1100 C, 3600 s, inherited Q, C_B = 1e16 cm^-3 | "
        f"x_j = {float(baseline['drivein_xj_um']):.3f} um |",
        "| Thermal budget | B, 900 C 600 s plus 1100 C 3600 s | "
        f"sqrt((Dt)_eff) = {float(baseline['sqrtDt_nm']):.1f} nm |",
        "| Delta-source ratio | sqrt(D1 t1)/sqrt(D2 t2) | "
        f"{float(baseline['validity_ratio']):.4f} |",
        "",
        "## Effect table",
        "",
        "Each row varies one parameter family against the baseline recipe. The "
        "change column gives the endpoint values from the sweep data file. The "
        "direction column states the sign of the change.",
        "",
        "| Parameter | Range | Change in output | Direction |",
        "|---|---|---|---|",
    ]
    for effect in effect_rows:
        lines.append(
            f"| {effect['parameter']} | {effect['range']} | "
            f"{effect['change_in_output']} | {effect['direction']} |"
        )

    lines += [
        "",
        "## Cross-checks against the constants table",
        "",
        "Expected values are the rounded values printed in constants.md on "
        "branch `research/p2-constants` at 2de7091. The tolerance is 1 percent "
        "except for the exact orientation factor and the C_s input rows.",
        "",
        "| Check | Kernel value | Expected | Unit | Expected-value source | Rel. diff |",
        "|---|---:|---:|---|---|---:|",
    ]
    for name, got, expected, unit, source, relative in cross_checks:
        lines.append(
            f"| {name} | {got:.6g} | {expected:.6g} | {unit} | {source} | "
            f"{relative * 100:.2f} % |"
        )

    lines += [
        "",
        "## Model consistency checks",
        "",
        f"- Deal-Grove master equation holds for {int(model_checks['oxidation_rows'])} "
        f"oxidation rows, maximum relative residual "
        f"{model_checks['oxidation_max_residual']:.2e}.",
        f"- C(x_j) = C_B holds for {int(model_checks['diffusion_rows'])} predeposition "
        f"and drive-in profiles, maximum relative residual "
        f"{model_checks['diffusion_max_residual']:.2e}.",
        f"- sqrt((Dt)_eff)^2 equals the sum of D_i t_i for "
        f"{int(model_checks['budget_rows'])} thermal-budget rows, maximum relative "
        f"residual {model_checks['budget_max_residual']:.2e}.",
        "",
        "## Limits",
        "",
        "- The species sweep uses the lowest sourced C_s for each dopant. As C_s "
        "is sourced only from 1100 C (constants.md section 1.3), so the As "
        "recipe predeposits at 1100 C and drives in at 1200 C while B and P "
        "use 900 C and 1100 C. The species comparison includes that recipe "
        "temperature difference.",
        "- The temperature sweep covers 1000 to 1200 C because the baseline "
        "predeposition is at 900 C. At 1000 C the delta-source ratio is "
        "0.105 and at 1200 C it is 0.012. A 900 C drive-in would raise the "
        "ratio to 0.408 and weaken the shallow-source assumption, so 900 C is "
        "not in the sweep.",
        "- Oxidation sweeps use the D04 s16 Arrhenius fit. The D04 s13 table "
        "model appears only in the cross-checks, where it reproduces the deck "
        "hand values of 2.85 h and 0.67 h.",
        "- The initial-oxide sweep uses tau = (x_i^2 + A x_i)/B at 1100 C dry "
        "on (100) rather than the tabulated tau rows, because the Arrhenius fit "
        "has no tabulated tau.",
        "- The diffusion kernel is intrinsic only. Extrinsic diffusion, "
        "high-concentration effects, field enhancement and grain-boundary "
        "diffusion are outside the model (D05 s26-s28; constants.md section "
        "1.3).",
        "- All outputs are model values from the kernels. No measured data is "
        "used in this study.",
        "",
        "Figure: `project-fabrication-sim/figures/sensitivity_effect.png` and "
        "`project-fabrication-sim/figures/sensitivity_effect.pdf`. Captions: "
        "`project-fabrication-sim/figures/sensitivity_captions.md`.",
        "",
    ]
    (HERE / RESULTS_NAME).write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    HERE.mkdir(parents=True, exist_ok=True)
    cross_checks = run_cross_checks()
    rows = build_rows()
    effect_rows = build_effect_rows(rows)
    write_csv(CSV_NAME, COLUMNS, rows)
    write_csv(EFFECT_CSV_NAME, EFFECT_COLUMNS, effect_rows)
    written = read_csv(CSV_NAME)
    written_effect = read_csv(EFFECT_CSV_NAME)
    build_figure(written)

    baseline = _row_by_value(written, "temperature", "1100")
    write_results(written, written_effect, cross_checks, _MODEL_CHECKS, baseline)
    (HERE / CAPTIONS_NAME).write_text(build_captions(baseline), encoding="utf-8")

    print(
        "model check ok: Deal-Grove master equation for "
        f"{int(_MODEL_CHECKS['oxidation_rows'])} oxidation rows, max relative "
        f"residual {_MODEL_CHECKS['oxidation_max_residual']:.2e}"
    )
    print(
        "model check ok: C(x_j) = C_B for "
        f"{int(_MODEL_CHECKS['diffusion_rows'])} diffusion profiles, max relative "
        f"residual {_MODEL_CHECKS['diffusion_max_residual']:.2e}"
    )
    print(
        "model check ok: thermal budget sum for "
        f"{int(_MODEL_CHECKS['budget_rows'])} rows, max relative residual "
        f"{_MODEL_CHECKS['budget_max_residual']:.2e}"
    )
    print(f"wrote {HERE / CSV_NAME} ({len(written)} rows)")
    print(f"wrote {HERE / EFFECT_CSV_NAME} ({len(written_effect)} rows)")
    print(f"wrote {PNG_NAME} and {PDF_NAME}")
    print(f"wrote {RESULTS_NAME} and {CAPTIONS_NAME}")


if __name__ == "__main__":
    main()
