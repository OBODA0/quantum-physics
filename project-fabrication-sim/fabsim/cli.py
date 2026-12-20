"""Command-line interface for the Project II fabrication simulator."""

from __future__ import annotations

import argparse
import math
import sys
from typing import Sequence

from .diffusion import predeposition
from .drivein import drivein, thermal_budget
from .gui import typeset_text
from .oxidation import (
    NM_PER_UM,
    OxidationStep,
    lookup_constants,
    run_oxidation_sequence,
    tau_from_initial_oxide_h,
    thickness_after_time_h,
    time_to_thickness_h,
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
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Open the Tkinter GUI window instead of running a CLI calculation.",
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
) -> list[str]:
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
    else:
        x_um = thickness_after_time_h(
            args.time_h,
            A_um=consts.A_um,
            B_um2_per_h=consts.B_um2_per_h,
            tau_h=tau_h,
        )
        lines.insert(4, f"Time: {args.time_h:g} h")
        lines.append(f"Thickness: {x_um * NM_PER_UM:.1f} nm")
    return lines


def _run_sequence(args: argparse.Namespace) -> list[str]:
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
    return lines


def _run_dopant(args: argparse.Namespace) -> list[str]:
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
        if args.background_cm3 is not None:
            x_j_cm = predep.profile.junction_depth_cm(args.background_cm3)
            lines.append(f"Predep junction x_j: {x_j_cm * 1e7:.1f} nm")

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
        if args.background_cm3 is not None:
            x_j_cm = drive.profile.junction_depth_cm(args.background_cm3)
            lines.append(f"Drive-in junction x_j: {x_j_cm * 1e4:.4f} um")

    if has_budget:
        budget_steps = [_parse_budget_steps(text) for text in args.budget_step]
        budget = thermal_budget(args.species, budget_steps)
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
    return lines


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit status."""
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
            lines = _run_sequence(args)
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
            lines = _run_dopant(args)
        else:
            lines = _run_single_oxidation(parser, args)
    except ValueError as exc:
        print(f"error: {typeset_text(str(exc))}", file=sys.stderr)
        return 2

    print(typeset_text("\n".join(lines)))
    return 0
