"""Command-line interface for the Project II fabrication simulator."""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from . import __version__
from .diffusion import predeposition
from .drivein import drivein, thermal_budget
from .format import typeset_text
from .oxidation import (
    NM_PER_UM,
    OxidationStep,
    lookup_constants,
    run_oxidation_sequence,
    tau_from_initial_oxide_h,
    thickness_after_time_h,
    time_to_thickness_h,
)
from .recipe import PRESET_KEYS, Recipe, presets
from .registry import registry_to_dict
from .study import (
    build_sweep_manifest,
    compare,
    format_compare_text,
    format_result_text,
    parse_sweep_spec,
    run_recipe,
    sweep,
    write_csv,
    write_json,
)

# D04 s16 Table 6.2 ambient names: dry O2 and wet H2O.
AMBIENT_LABELS = {"dry": "dry O₂", "wet": "wet H₂O"}


def _parse_finite_float(text: str, name: str) -> float:
    try:
        value = float(text)
    except ValueError as exc:
        raise ValueError(f"{name} must be a number; got {text!r}") from exc
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite; got {text!r}")
    return value


def _parse_oxidation_steps(text: str, args: argparse.Namespace) -> OxidationStep:
    """Parse one --step leg written as AMBIENT:TEMPERATURE_C:TIME_H."""
    parts = text.split(":")
    if len(parts) != 3:
        raise ValueError(
            "--step wants AMBIENT:TEMPERATURE:HOURS; "
            f"got {text!r}"
        )
    ambient, temperature_text, time_text = (part.strip() for part in parts)
    if ambient not in AMBIENT_LABELS:
        raise ValueError(
            f"--step ambient must be dry or wet; got {ambient!r}"
        )
    temperature_c = _parse_finite_float(temperature_text, "--step temperature")
    time_h = _parse_finite_float(time_text, "--step time")
    if time_h < 0.0:
        raise ValueError(
            f"--step time must be nonnegative; got {time_h:g}"
        )
    return OxidationStep(
        ambient=ambient,
        temperature_c=temperature_c,
        duration_h=time_h,
        orientation=args.orientation,
        rate_model=args.rate_model,
    )


def _parse_budget_steps(text: str) -> tuple[float, float]:
    """Parse one --budget-step leg written as TEMPERATURE_C:TIME_S."""
    parts = text.split(":")
    if len(parts) != 2:
        raise ValueError(
            f"--budget-step wants TEMPERATURE:SECONDS; got {text!r}"
        )
    temperature_text, time_text = (part.strip() for part in parts)
    temperature_c = _parse_finite_float(temperature_text, "--budget-step temperature")
    time_s = _parse_finite_float(time_text, "--budget-step time")
    if time_s < 0.0:
        raise ValueError(
            f"--budget-step time must be nonnegative; got {time_s:g}"
        )
    return temperature_c, time_s


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser for `python -m fabsim`."""
    parser = argparse.ArgumentParser(
        prog="fabsim",
        description=(
            "Silicon thermal-budget simulator (Project II). "
            "Deal-Grove oxidation and two-step dopant diffusion."
        ),
        epilog=(
            "Recipe commands: fabsim run RECIPE.json, fabsim sweep RECIPE.json "
            "--sweep TARGET:START:STOP:STEPS --out DIR, fabsim compare A.json "
            "B.json, fabsim presets [NAME], fabsim plot RECIPE.json --kind "
            "oxidation|profile --out PATH, fabsim bundle RECIPE.json --sweep "
            "TARGET:START:STOP:STEPS --out BUNDLE.zip, fabsim open-bundle "
            "BUNDLE.zip, fabsim models, fabsim constants [--json]."
        ),
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Open the Tkinter GUI window instead of running a CLI calculation.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print the result as JSON instead of plain text.",
    )
    parser.add_argument(
        "--out",
        metavar="PATH",
        default=None,
        help="Write the same JSON result to PATH, creating parent directories.",
    )

    oxidation = parser.add_argument_group("oxidation parameters")
    oxidation.add_argument(
        "--ambient",
        choices=["dry", "wet"],
        default=None,
        help="Oxidation ambient: dry (O₂) or wet (H₂O).",
    )
    oxidation.add_argument(
        "--temperature-c",
        type=float,
        default=None,
        metavar="TEMPERATURE",
        help=(
            "Process temperature in degrees Celsius; an exact D04 s13 table "
            "row for the table model, or 700-1200 °C for the Arrhenius fits."
        ),
    )
    oxidation.add_argument(
        "--orientation",
        choices=["100", "111"],
        default="100",
        help="Silicon crystal orientation (default: 100).",
    )
    oxidation.add_argument(
        "--rate-model",
        choices=["table", "arrhenius"],
        default="table",
        help=(
            "Rate-constant source: 'table' uses D04 s13 (111) rows with "
            "tabulated τ (default); 'arrhenius' uses D04 s16 Table 6.2 "
            "fits with τ = 0 unless --initial-oxide-nm is given."
        ),
    )
    oxidation.add_argument(
        "--initial-oxide-nm",
        type=float,
        default=None,
        metavar="NM",
        help=(
            "Initial oxide thickness in nm; sets τ = (xᵢ² + A xᵢ)/B "
            "and overrides the tabulated τ."
        ),
    )
    target = oxidation.add_mutually_exclusive_group()
    target.add_argument(
        "--thickness-nm",
        type=float,
        metavar="NM",
        help="Target oxide thickness in nm; prints the time to reach it.",
    )
    target.add_argument(
        "--time-h",
        type=float,
        metavar="HOURS",
        help="Oxidation time in hours; prints the oxide thickness reached.",
    )

    sequence = parser.add_argument_group("multi-step oxidation sequence")
    sequence.add_argument(
        "--step",
        action="append",
        default=None,
        metavar="AMBIENT:TEMPERATURE:HOURS",
        help=(
            "Repeatable oxidation leg, for example wet:920:1 or dry:1000:1. "
            "Each leg chains its final thickness into the next leg as the "
            "initial oxide; --orientation and --rate-model apply to every leg."
        ),
    )

    dopant = parser.add_argument_group("dopant diffusion parameters")
    dopant.add_argument(
        "--species",
        choices=["B", "P", "As"],
        default=None,
        help="Dopant species (intrinsic diffusivity table D05 s20).",
    )
    dopant.add_argument(
        "--background-cm3",
        type=float,
        default=None,
        metavar="CONCENTRATION",
        help="Background concentration Cʙ in cm⁻³ for the junction depth.",
    )
    dopant.add_argument(
        "--surface-cm3",
        type=float,
        default=None,
        metavar="CONCENTRATION",
        help=(
            "Constant-source surface concentration Cₛ in cm⁻³ for the "
            "erfc predeposition step."
        ),
    )
    dopant.add_argument(
        "--predep-temp-c",
        type=float,
        default=None,
        metavar="TEMPERATURE",
        help="Predeposition temperature in degrees Celsius (600-1200 °C).",
    )
    dopant.add_argument(
        "--predep-time-s",
        type=float,
        default=None,
        metavar="SECONDS",
        help="Predeposition time in seconds.",
    )
    dopant.add_argument(
        "--drivein-temp-c",
        type=float,
        default=None,
        metavar="TEMPERATURE",
        help="Drive-in temperature in degrees Celsius (600-1200 °C).",
    )
    dopant.add_argument(
        "--drivein-time-s",
        type=float,
        default=None,
        metavar="SECONDS",
        help="Drive-in time in seconds.",
    )
    dopant.add_argument(
        "--dose-cm2",
        type=float,
        default=None,
        metavar="DOSE",
        help=(
            "Predeposition dose Q in cm⁻² for a standalone drive-in; when a "
            "predeposition leg runs in the same command, its dose is used."
        ),
    )

    budget = parser.add_argument_group("thermal budget")
    budget.add_argument(
        "--budget-step",
        action="append",
        default=None,
        metavar="TEMPERATURE:SECONDS",
        help=(
            "Repeatable thermal-budget leg, for example 900:600. Steps "
            "accumulate (Dt)ₑff = sum D(Tᵢ) tᵢ for --species."
        ),
    )

    return parser


def _run_single_oxidation(
    parser: argparse.ArgumentParser,
    args: argparse.Namespace,
) -> tuple[list[str], dict]:
    if args.ambient is None:
        parser.error("--ambient is required for a single-step oxidation")
    if args.temperature_c is None:
        parser.error("--temperature-c is required for a single-step oxidation")
    if args.thickness_nm is None and args.time_h is None:
        parser.error("one of --thickness-nm or --time-h is required for oxidation")

    consts = lookup_constants(
        args.ambient,
        args.temperature_c,
        args.orientation,
        rate_model=args.rate_model,
    )
    if args.initial_oxide_nm is not None:
        tau_h = tau_from_initial_oxide_h(
            args.initial_oxide_nm / NM_PER_UM,
            A_um=consts.A_um,
            B_um2_per_h=consts.B_um2_per_h,
        )
    else:
        tau_h = consts.tau_h
    lines = [
        "Deal-Grove oxidation (single step)",
        f"Ambient: {AMBIENT_LABELS[consts.ambient]}",
        f"Temperature: {consts.temperature_c:g} C",
        f"Orientation: ({consts.orientation})",
        f"B: {consts.B_um2_per_h:g} um^2/h",
        f"A: {consts.A_um:g} um",
        f"tau: {tau_h:g} h",
        f"Constants: {consts.source}",
    ]
    outputs: dict = {
        "B_um2_per_h": consts.B_um2_per_h,
        "A_um": consts.A_um,
        "tau_h": tau_h,
        "source": consts.source,
    }
    if args.thickness_nm is not None:
        x_um = args.thickness_nm / NM_PER_UM
        t_h = time_to_thickness_h(
            x_um,
            A_um=consts.A_um,
            B_um2_per_h=consts.B_um2_per_h,
            tau_h=tau_h,
        )
        lines.insert(4, f"Target thickness: {args.thickness_nm:g} nm")
        lines.append(f"Time: {t_h:.2f} h")
        outputs["time_h"] = t_h
        outputs["thickness_nm"] = args.thickness_nm
    else:
        x_um = thickness_after_time_h(
            args.time_h,
            A_um=consts.A_um,
            B_um2_per_h=consts.B_um2_per_h,
            tau_h=tau_h,
        )
        lines.insert(4, f"Time: {args.time_h:g} h")
        lines.append(f"Thickness: {x_um * NM_PER_UM:.1f} nm")
        outputs["time_h"] = args.time_h
        outputs["thickness_nm"] = x_um * NM_PER_UM
    payload = {
        "mode": "single_oxidation",
        "model": "Deal-Grove thermal oxidation",
        "rate_model": consts.rate_model,
        "inputs": {
            "ambient": args.ambient,
            "temperature_c": args.temperature_c,
            "orientation": args.orientation,
            "rate_model": args.rate_model,
            "initial_oxide_nm": args.initial_oxide_nm,
            "thickness_nm": args.thickness_nm,
            "time_h": args.time_h,
        },
        "outputs": outputs,
    }
    return lines, payload


def _run_sequence(args: argparse.Namespace) -> tuple[list[str], dict]:
    if args.temperature_c is not None or args.ambient is not None:
        raise ValueError(
            "sequence mode takes ambient and temperature from each --step leg; "
            "do not pass --ambient or --temperature-c"
        )
    if args.thickness_nm is not None or args.time_h is not None:
        raise ValueError(
            "sequence mode takes the duration from each --step leg; "
            "do not pass --thickness-nm or --time-h"
        )
    steps = [_parse_oxidation_steps(text, args) for text in args.step]
    initial_um = (
        args.initial_oxide_nm / NM_PER_UM
        if args.initial_oxide_nm is not None
        else None
    )
    result = run_oxidation_sequence(steps, initial_thickness_um=initial_um)
    lines = [
        "Deal-Grove oxidation (sequence)",
        f"Orientation: ({args.orientation})",
        f"Rate model: {args.rate_model}",
    ]
    if args.initial_oxide_nm is not None:
        lines.append(f"Initial oxide: {args.initial_oxide_nm:g} nm")
    for index, step_result in enumerate(result.steps, start=1):
        lines.append(
            f"Step {index}: {AMBIENT_LABELS[step_result.step.ambient]} at "
            f"{step_result.constants.temperature_c:g} C for "
            f"{step_result.elapsed_h:g} h, start "
            f"{step_result.start_thickness_um * NM_PER_UM:.1f} nm, end "
            f"{step_result.end_thickness_um * NM_PER_UM:.1f} nm, "
            f"tau {step_result.tau_h:g} h"
        )
        lines.append(f"Step {index} constants: {step_result.constants.source}")
    lines.append(f"Final thickness: {result.final_thickness_um * NM_PER_UM:.1f} nm")
    lines.append(f"Total time: {result.total_time_h:g} h")
    payload = {
        "mode": "sequence",
        "model": "Deal-Grove thermal oxidation (multi-step)",
        "rate_model": args.rate_model,
        "inputs": {
            "orientation": args.orientation,
            "rate_model": args.rate_model,
            "initial_oxide_nm": args.initial_oxide_nm,
            "steps": [
                {
                    "ambient": step.ambient,
                    "temperature_c": step.temperature_c,
                    "duration_h": step.duration_h,
                }
                for step in steps
            ],
        },
        "outputs": {
            "final_thickness_nm": result.final_thickness_um * NM_PER_UM,
            "total_time_h": result.total_time_h,
            "regime": result.regime,
            "steps": [
                {
                    "ambient": step_result.step.ambient,
                    "temperature_c": step_result.constants.temperature_c,
                    "duration_h": step_result.step.duration_h,
                    "elapsed_h": step_result.elapsed_h,
                    "start_thickness_nm": step_result.start_thickness_um * NM_PER_UM,
                    "end_thickness_nm": step_result.end_thickness_um * NM_PER_UM,
                    "tau_h": step_result.tau_h,
                    "rate_model": step_result.constants.rate_model,
                    "source": step_result.constants.source,
                    "regime": step_result.regime,
                }
                for step_result in result.steps
            ],
        },
    }
    return lines, payload


def _run_dopant(args: argparse.Namespace) -> tuple[list[str], dict]:
    if args.species is None:
        raise ValueError("--species is required with dopant or budget flags")
    has_predep = any(
        value is not None
        for value in (
            args.predep_temp_c,
            args.predep_time_s,
            args.surface_cm3,
        )
    )
    has_drivein = any(
        value is not None
        for value in (
            args.drivein_temp_c,
            args.drivein_time_s,
            args.dose_cm2,
        )
    )
    has_budget = args.budget_step is not None
    if not (has_predep or has_drivein or has_budget):
        raise ValueError(
            "specify --predep-temp-c and --predep-time-s, "
            "--drivein-temp-c and --drivein-time-s, or --budget-step"
        )
    if has_predep and (
        args.predep_temp_c is None
        or args.predep_time_s is None
        or args.surface_cm3 is None
    ):
        raise ValueError(
            "predeposition needs --predep-temp-c, --predep-time-s and --surface-cm3"
        )
    if has_drivein and (
        args.drivein_temp_c is None or args.drivein_time_s is None
    ):
        raise ValueError(
            "drive-in needs --drivein-temp-c and --drivein-time-s"
        )
    if args.background_cm3 is not None and not (has_predep or has_drivein):
        raise ValueError(
            "--background-cm3 is used with a predeposition or drive-in leg"
        )
    if has_drivein and args.dose_cm2 is None and not has_predep:
        raise ValueError(
            "a standalone drive-in needs --dose-cm2 or a predeposition leg "
            "in the same command"
        )

    lines = [
        "Dopant diffusion (two step, intrinsic)",
        f"Species: {args.species}",
    ]
    if args.background_cm3 is not None:
        lines.append(f"Background C_B: {args.background_cm3:g} cm^-3")

    outputs: dict = {}
    parsed_budget_steps: list[tuple[float, float]] = []
    dose_cm2 = args.dose_cm2
    if has_predep:
        predep = predeposition(
            args.predep_temp_c,
            args.predep_time_s,
            args.species,
            args.surface_cm3,
        )
        dose_cm2 = predep.Q_cm2
        lines.extend(
            [
                "",
                f"Predeposition: {predep.temperature_c:g} C for "
                f"{predep.time_s:g} s, C_s = {predep.surface_concentration_cm3:g} cm^-3",
                f"D: {predep.D_cm2_per_s:.3e} cm^2/s",
                f"Q: {predep.Q_cm2:.3e} cm^-2",
                f"Regime: {predep.regime}",
                f"Source: {predep.source}",
            ]
        )
        predep_outputs = {
            "temperature_c": predep.temperature_c,
            "time_s": predep.time_s,
            "surface_concentration_cm3": predep.surface_concentration_cm3,
            "D_cm2_per_s": predep.D_cm2_per_s,
            "Q_cm2": predep.Q_cm2,
            "regime": predep.regime,
            "source": predep.source,
        }
        if args.background_cm3 is not None:
            x_j_cm = predep.profile.junction_depth_cm(args.background_cm3)
            lines.append(f"Predep junction x_j: {x_j_cm * 1e7:.1f} nm")
            predep_outputs["junction_depth_nm"] = x_j_cm * 1e7
        outputs["predeposition"] = predep_outputs

    if has_drivein:
        assert dose_cm2 is not None
        drive = drivein(
            args.drivein_temp_c,
            args.drivein_time_s,
            args.species,
            dose_cm2,
        )
        lines.extend(
            [
                "",
                f"Drive-in: {drive.temperature_c:g} C for "
                f"{drive.time_s:g} s, Q = {drive.dose_cm2:.3e} cm^-2",
                f"D: {drive.D_cm2_per_s:.3e} cm^2/s",
                f"C(0,t): {drive.surface_concentration_cm3:.3e} cm^-3",
                f"Regime: {drive.regime}",
                f"Source: {drive.source}",
            ]
        )
        drive_outputs = {
            "temperature_c": drive.temperature_c,
            "time_s": drive.time_s,
            "dose_cm2": drive.dose_cm2,
            "D_cm2_per_s": drive.D_cm2_per_s,
            "surface_concentration_cm3": drive.surface_concentration_cm3,
            "regime": drive.regime,
            "source": drive.source,
        }
        if args.background_cm3 is not None:
            x_j_cm = drive.profile.junction_depth_cm(args.background_cm3)
            lines.append(f"Drive-in junction x_j: {x_j_cm * 1e4:.4f} um")
            drive_outputs["junction_depth_nm"] = x_j_cm * 1e7
        outputs["drivein"] = drive_outputs

    if has_budget:
        parsed_budget_steps = [
            _parse_budget_steps(text) for text in args.budget_step
        ]
        budget = thermal_budget(args.species, parsed_budget_steps)
        lines.extend(["", f"Thermal budget: {len(budget.steps)} steps"])
        for index, budget_step in enumerate(budget.steps, start=1):
            lines.append(
                f"Step {index}: {budget_step.temperature_c:g} C for "
                f"{budget_step.time_s:g} s, D = {budget_step.D_cm2_per_s:.3e} cm^2/s, "
                f"D*t = {budget_step.Dt_cm2:.3e} cm^2"
            )
        lines.append(f"(Dt)_eff: {budget.Dt_cm2:.3e} cm^2")
        lines.append(
            f"Diffusion length sqrt((Dt)_eff): "
            f"{budget.diffusion_length_cm * 1e7:.1f} nm"
        )
        lines.append(f"Source: {budget.source}")
        outputs["thermal_budget"] = {
            "steps": [
                {
                    "temperature_c": budget_step.temperature_c,
                    "time_s": budget_step.time_s,
                    "D_cm2_per_s": budget_step.D_cm2_per_s,
                    "Dt_cm2": budget_step.Dt_cm2,
                }
                for budget_step in budget.steps
            ],
            "Dt_cm2": budget.Dt_cm2,
            "diffusion_length_nm": budget.diffusion_length_cm * 1e7,
            "source": budget.source,
        }
    payload = {
        "mode": "dopant",
        "model": "intrinsic diffusivity Arrhenius (D05 s20; Plummer Table 7.3)",
        "rate_model": "arrhenius",
        "inputs": {
            "species": args.species,
            "background_cm3": args.background_cm3,
            "surface_cm3": args.surface_cm3,
            "predep_temp_c": args.predep_temp_c,
            "predep_time_s": args.predep_time_s,
            "drivein_temp_c": args.drivein_temp_c,
            "drivein_time_s": args.drivein_time_s,
            "dose_cm2": args.dose_cm2,
            "budget_steps": [
                {"temperature_c": temperature_c, "time_s": time_s}
                for temperature_c, time_s in parsed_budget_steps
            ],
        },
        "outputs": outputs,
    }
    return lines, payload


def _utc_timestamp() -> str:
    """Return the current UTC time as an ISO 8601 second-resolution string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _build_workflow_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fabsim",
        description=(
            "Recipe workflow commands: run, sweep, compare, presets and plot."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser(
        "run", help="Run one recipe JSON and print or write the result."
    )
    run_parser.add_argument("recipe", metavar="RECIPE.json")
    run_parser.add_argument(
        "--json",
        action="store_true",
        help="Print the run result as JSON instead of plain text.",
    )
    run_parser.add_argument(
        "--out",
        metavar="PATH",
        default=None,
        help="Write the JSON run result to PATH.",
    )

    sweep_parser = subparsers.add_parser(
        "sweep", help="Sweep one recipe parameter over a range."
    )
    sweep_parser.add_argument("recipe", metavar="RECIPE.json")
    sweep_parser.add_argument(
        "--sweep",
        required=True,
        metavar="TARGET:START:STOP:STEPS",
        help=(
            "Sweep target and inclusive range, for example "
            "oxidation_temperature_c:900:1200:10."
        ),
    )
    sweep_parser.add_argument(
        "--out",
        required=True,
        metavar="DIR",
        help="Output directory for sweep.csv and manifest.json.",
    )
    sweep_parser.add_argument(
        "--json",
        action="store_true",
        help="Print the manifest as JSON.",
    )

    compare_parser = subparsers.add_parser(
        "compare", help="Compare two recipe or run-result JSON files."
    )
    compare_parser.add_argument("a", metavar="A.json")
    compare_parser.add_argument("b", metavar="B.json")
    compare_parser.add_argument(
        "--json",
        action="store_true",
        help="Print the comparison as JSON instead of plain text.",
    )
    compare_parser.add_argument(
        "--out",
        metavar="PATH",
        default=None,
        help="Write the JSON comparison to PATH.",
    )

    presets_parser = subparsers.add_parser(
        "presets", help="List or export the three worked recipes."
    )
    presets_parser.add_argument(
        "name",
        nargs="?",
        default=None,
        help=f"Preset name: one of {', '.join(PRESET_KEYS)}.",
    )
    presets_parser.add_argument(
        "--json",
        action="store_true",
        help="Print preset recipe JSON instead of a short text list.",
    )
    presets_parser.add_argument(
        "--out",
        metavar="PATH",
        default=None,
        help="Write the preset JSON (one recipe, or all presets) to PATH.",
    )

    plot_parser = subparsers.add_parser(
        "plot", help="Export an oxidation or profile plot as PNG/PDF."
    )
    plot_parser.add_argument("recipe", metavar="RECIPE.json")
    plot_parser.add_argument(
        "--kind",
        choices=["oxidation", "profile"],
        required=True,
        help="Curve to plot.",
    )
    plot_parser.add_argument(
        "--out",
        required=True,
        metavar="PATH",
        help="Output path ending in .png or .pdf; falls back to .txt without Matplotlib.",
    )
    plot_parser.add_argument(
        "--samples",
        type=int,
        default=None,
        help="Optional sample count override.",
    )

    bundle_parser = subparsers.add_parser(
        "bundle", help="Export a reproducible study bundle ZIP."
    )
    bundle_parser.add_argument("recipe", metavar="RECIPE.json")
    bundle_parser.add_argument(
        "--sweep",
        required=True,
        metavar="TARGET:START:STOP:STEPS",
        help="Sweep specification stored in the bundle.",
    )
    bundle_parser.add_argument(
        "--out",
        required=True,
        metavar="BUNDLE.zip",
        help="Output study bundle ZIP path.",
    )
    bundle_parser.add_argument(
        "--json",
        action="store_true",
        help="Print the bundle manifest as JSON.",
    )

    open_bundle_parser = subparsers.add_parser(
        "open-bundle",
        help="Verify a study bundle and inspect its read-only contents.",
    )
    open_bundle_parser.add_argument("bundle", metavar="BUNDLE.zip")
    open_bundle_parser.add_argument(
        "--json",
        action="store_true",
        help="Print the verified manifest as JSON.",
    )

    models_parser = subparsers.add_parser(
        "models", help="List registered models and their metadata."
    )
    models_parser.add_argument(
        "--json",
        action="store_true",
        help="Print the model registry view as JSON.",
    )
    models_parser.add_argument(
        "--out",
        metavar="PATH",
        default=None,
        help="Write the JSON model registry view to PATH.",
    )

    constants_parser = subparsers.add_parser(
        "constants", help="List registered constants and their metadata."
    )
    constants_parser.add_argument(
        "name",
        nargs="?",
        default=None,
        help="Optional constant name to print one entry.",
    )
    constants_parser.add_argument(
        "--json",
        action="store_true",
        help="Print the constant registry view as JSON.",
    )
    constants_parser.add_argument(
        "--out",
        metavar="PATH",
        default=None,
        help="Write the JSON constant registry view to PATH.",
    )
    return parser


def _load_run_file(path_text: str) -> dict:
    """Load either a recipe JSON or a saved run result JSON as a run result."""
    path = Path(path_text)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path}: {exc}") from exc
    if isinstance(data, dict) and "outputs" in data and "inputs" in data:
        return data
    return run_recipe(Recipe.from_dict(data))


def _run_workflow_command(argv: Sequence[str]) -> int:
    parser = _build_workflow_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "run":
            recipe = Recipe.load(args.recipe)
            result = run_recipe(recipe)
            if args.out is not None:
                write_json(result, args.out)
            if args.json:
                print(json.dumps(result, indent=2))
            else:
                print(format_result_text(result))
            return 0
        if args.command == "sweep":
            recipe = Recipe.load(args.recipe)
            spec = parse_sweep_spec(args.sweep)
            rows = sweep(recipe, spec["target"], spec["values"])
            out_dir = Path(args.out)
            out_dir.mkdir(parents=True, exist_ok=True)
            csv_path = write_csv(rows, out_dir / "sweep.csv")
            manifest = build_sweep_manifest(
                recipe,
                spec["target"],
                spec["values"],
                rows,
                sweep_spec=spec,
                files=["sweep.csv", "manifest.json"],
            )
            manifest_path = write_json(manifest, out_dir / "manifest.json")
            if args.json:
                print(json.dumps(manifest, indent=2))
            else:
                print(
                    f"Sweep: {spec['target']} from {spec['start']:g} to "
                    f"{spec['stop']:g} in {spec['steps']} steps"
                )
                print(f"Rows: {len(rows)}")
                print(f"CSV: {csv_path}")
                print(f"Manifest: {manifest_path}")
            return 0
        if args.command == "compare":
            result_a = _load_run_file(args.a)
            result_b = _load_run_file(args.b)
            diff = compare(result_a, result_b)
            if args.out is not None:
                write_json(diff, args.out)
            if args.json:
                print(json.dumps(diff, indent=2))
            else:
                print(format_compare_text(diff))
            return 0
        if args.command == "presets":
            table = presets()
            if args.name is not None:
                if args.name not in table:
                    raise ValueError(
                        f"unknown preset {args.name!r}; choose one of "
                        f"{', '.join(table)}"
                    )
                payload = table[args.name].to_dict()
                if args.out is not None:
                    write_json(payload, args.out)
                if args.json or args.out is None:
                    print(json.dumps(payload, indent=2, sort_keys=True))
                else:
                    print(f"Wrote preset {args.name} to {args.out}")
                return 0
            payload = {name: recipe.to_dict() for name, recipe in table.items()}
            if args.out is not None:
                write_json(payload, args.out)
            if args.json:
                print(json.dumps(payload, indent=2, sort_keys=True))
            elif args.out is not None:
                print(f"Wrote {len(table)} presets to {args.out}")
            else:
                for name, recipe in table.items():
                    print(f"{name}: {recipe.name}")
                print("Use 'fabsim presets NAME --out PATH' to export one recipe.")
            return 0
        if args.command == "plot":
            from .plotting import export_plot

            recipe = Recipe.load(args.recipe)
            written = export_plot(
                recipe, args.kind, args.out, samples=args.samples
            )
            if written.suffix.lower() == ".txt":
                print(
                    f"Matplotlib unavailable; wrote text fallback: {written}"
                )
            else:
                print(f"Wrote {args.kind} plot: {written}")
            return 0
        if args.command == "bundle":
            from .bundle import bundle_summary_text, create_bundle, open_bundle

            recipe = Recipe.load(args.recipe)
            written = create_bundle(recipe, args.out, sweep=args.sweep)
            if args.json:
                opened = open_bundle(written)
                print(json.dumps(opened["manifest"], indent=2, sort_keys=True))
            else:
                print(bundle_summary_text(open_bundle(written)))
            return 0
        if args.command == "open-bundle":
            from .bundle import bundle_summary_text, open_bundle

            opened = open_bundle(args.bundle)
            if args.json:
                print(json.dumps(opened["manifest"], indent=2, sort_keys=True))
            else:
                print(bundle_summary_text(opened))
            return 0
        if args.command == "models":
            data = registry_to_dict()
            payload = {
                "schema_version": data["schema_version"],
                "entry_point_group": data["entry_point_group"],
                "plugins": data["plugins"],
                "models": data["models"],
            }
            if args.out is not None:
                write_json(payload, args.out)
            if args.json:
                print(json.dumps(payload, indent=2, sort_keys=True))
            else:
                print(
                    f"fabsim models (schema {payload['schema_version']}, "
                    f"entry point group {payload['entry_point_group']}, "
                    f"plugins: {', '.join(payload['plugins']) or 'none'})"
                )
                for model in payload["models"]:
                    status = "" if model["implemented"] else " [not implemented]"
                    print(f"{model['name']}{status}: {model['title']}")
                    print(
                        "  units: "
                        + ", ".join(
                            f"{key}={value}"
                            for key, value in sorted(model["units"].items())
                        )
                    )
                    print(f"  validity: {model['validity']}")
                    print(
                        "  source: "
                        + model["source"]
                        + " ["
                        + ", ".join(model["citation_keys"])
                        + "]"
                    )
            return 0
        if args.command == "constants":
            data = registry_to_dict()
            constants = data["constants"]
            if args.name is not None:
                constants = [
                    entry for entry in constants if entry["name"] == args.name
                ]
                if not constants:
                    raise ValueError(
                        f"unknown constant {args.name!r}; run "
                        "'fabsim constants --json' for the available names"
                    )
            payload = {
                "schema_version": data["schema_version"],
                "entry_point_group": data["entry_point_group"],
                "plugins": data["plugins"],
                "constants": constants,
                "citations": data["citations"],
            }
            if args.out is not None:
                write_json(payload, args.out)
            if args.json:
                print(json.dumps(payload, indent=2, sort_keys=True))
            else:
                print(
                    f"fabsim constants (schema {payload['schema_version']}, "
                    f"entry point group {payload['entry_point_group']}, "
                    f"plugins: {', '.join(payload['plugins']) or 'none'})"
                )
                for entry in constants:
                    status = "" if entry["implemented"] else " [not implemented]"
                    print(
                        f"{entry['name']}{status} = {entry['value']} "
                        f"{entry['units']}"
                    )
                    print(f"  validity: {entry['validity']}")
                    print(
                        "  source: "
                        + entry["source"]
                        + " ["
                        + ", ".join(entry["citation_keys"])
                        + "]"
                    )
            return 0
    except (ValueError, OSError) as exc:
        print(f"error: {typeset_text(str(exc))}", file=sys.stderr)
        return 2
    raise AssertionError(f"unhandled command {args.command!r}")


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit status."""
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    if raw_argv and raw_argv[0] in {
        "run",
        "sweep",
        "compare",
        "presets",
        "plot",
        "bundle",
        "open-bundle",
        "models",
        "constants",
    }:
        return _run_workflow_command(raw_argv)

    parser = build_parser()
    args = parser.parse_args(argv)

    if args.gui:
        from . import gui

        return gui.launch_gui()

    diff_flags_given = any(
        value is not None
        for value in (
            args.species,
            args.background_cm3,
            args.surface_cm3,
            args.predep_temp_c,
            args.predep_time_s,
            args.drivein_temp_c,
            args.drivein_time_s,
            args.dose_cm2,
            args.budget_step,
        )
    )

    try:
        if args.step is not None:
            if diff_flags_given:
                raise ValueError(
                    "choose either an oxidation sequence (--step) or dopant "
                    "diffusion flags, not both"
                )
            lines, payload = _run_sequence(args)
        elif diff_flags_given:
            if (
                args.ambient is not None
                or args.temperature_c is not None
                or args.thickness_nm is not None
                or args.time_h is not None
            ):
                raise ValueError(
                    "choose either oxidation flags or dopant diffusion flags, "
                    "not both"
                )
            lines, payload = _run_dopant(args)
        else:
            lines, payload = _run_single_oxidation(parser, args)
    except ValueError as exc:
        message = str(exc)
        if "not tabulated" in message:
            message = (
                f"{message}; choose rate model 'arrhenius' or a tabulated temperature"
            )
        print(f"error: {typeset_text(message)}", file=sys.stderr)
        return 2

    json_text: str | None = None
    if args.json or args.out:
        payload = {
            "version": __version__,
            "timestamp_utc": _utc_timestamp(),
            **payload,
        }
        json_text = json.dumps(payload, indent=2)
    if args.out is not None:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json_text + "\n", encoding="utf-8")
    if args.json:
        print(json_text)
    else:
        print(typeset_text("\n".join(lines)))
    return 0
