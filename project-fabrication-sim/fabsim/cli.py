"""Command-line interface for the Project II fabrication simulator."""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from .oxidation import lookup_constants, thickness_after_time_h, time_to_thickness_h

# D04 s16 Table 6.2 ambient names: dry O2 and wet H2O.
AMBIENT_LABELS = {"dry": "dry O2", "wet": "wet H2O"}


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser for `python -m fabsim`."""
    parser = argparse.ArgumentParser(
        prog="fabsim",
        description=(
            "Silicon thermal-budget simulator (Project II). "
            "Minimal Deal-Grove single-step oxidation calculation."
        ),
    )
    parser.add_argument(
        "--ambient",
        choices=["dry", "wet"],
        required=True,
        help="Oxidation ambient: dry (O2) or wet (H2O).",
    )
    parser.add_argument(
        "--temperature-c",
        type=float,
        required=True,
        help="Process temperature in degrees Celsius; must match a D04 s13 table row.",
    )
    parser.add_argument(
        "--orientation",
        choices=["100", "111"],
        default="100",
        help="Silicon crystal orientation (default: 100).",
    )
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument(
        "--thickness-nm",
        type=float,
        help="Target oxide thickness in nm; prints the time to reach it.",
    )
    target.add_argument(
        "--time-h",
        type=float,
        help="Oxidation time in hours; prints the oxide thickness reached.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit status."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        consts = lookup_constants(args.ambient, args.temperature_c, args.orientation)
        lines = [
            "Deal-Grove oxidation (single step)",
            f"Ambient: {AMBIENT_LABELS[consts.ambient]}",
            f"Temperature: {consts.temperature_c:g} C",
            f"Orientation: ({consts.orientation})",
            f"B: {consts.B_um2_per_h:g} um^2/h",
            f"A: {consts.A_um:g} um",
            f"tau: {consts.tau_h:g} h",
            f"Constants: {consts.source}",
        ]
        if args.thickness_nm is not None:
            x_um = args.thickness_nm / 1000.0  # 1 um = 1000 nm
            t_h = time_to_thickness_h(
                x_um,
                A_um=consts.A_um,
                B_um2_per_h=consts.B_um2_per_h,
                tau_h=consts.tau_h,
            )
            lines.insert(4, f"Target thickness: {args.thickness_nm:g} nm")
            lines.append(f"Time: {t_h:.2f} h")
        else:
            x_um = thickness_after_time_h(
                args.time_h,
                A_um=consts.A_um,
                B_um2_per_h=consts.B_um2_per_h,
                tau_h=consts.tau_h,
            )
            lines.insert(4, f"Time: {args.time_h:g} h")
            lines.append(f"Thickness: {x_um * 1000.0:.1f} nm")
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print("\n".join(lines))
    return 0
