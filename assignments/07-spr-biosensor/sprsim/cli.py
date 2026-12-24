"""Command-line interface for the Kretschmer SPR biosensor simulator."""

from __future__ import annotations

import argparse
from typing import Sequence

import numpy as np

from .biosensor import DEFAULT_STOICHIOMETRY
from .materials import WAVELENGTH_MAX_NM, WAVELENGTH_MIN_NM
from .simulator import (
    DEFAULT_ANGLE_MAX_DEG,
    DEFAULT_ANGLE_MIN_DEG,
    DEFAULT_ANGLE_POINTS,
    DEFAULT_CONCENTRATIONS_NM,
    DEFAULT_GOLD_THICKNESS_NM,
    DEFAULT_KD_NM,
    DEFAULT_WAVELENGTH_NM,
    SPRInputs,
    SPRSimulationResult,
    simulate_spr,
)


def format_cli_summary(result: SPRSimulationResult) -> str:
    """Format a readable CLI summary table for the simulated SPR curves."""
    eps = result.eps_gold
    c0 = result.curves[0]
    lines = [
        "=== Kretschmer SPR Biosensor Simulator (sprsim) ===",
        f"Antigen-Antibody Pair : {result.antibody_pair}",
        f"Optical Stack         : SF10 (n={result.n_prism:.4f}) / Au ({result.inputs.gold_thickness_nm:.1f} nm, "
        f"eps={eps.real:.2f}{eps.imag:+.2f}j) / 11-MUA+IgG (6 nm) / Anti-IgG (10 nm) / PBS (n={result.n_buffer:.4f})",
        f"Wavelength            : {result.inputs.wavelength_nm:.1f} nm (validated {WAVELENGTH_MIN_NM:.0f}-{WAVELENGTH_MAX_NM:.0f} nm) | "
        f"Display window: [{result.inputs.angle_min_deg:.1f}, {result.inputs.angle_max_deg:.1f}] deg",
        f"Binding Parameters    : K_D = {result.inputs.kd_nm:.1f} nM | Stoichiometry = {result.inputs.stoichiometry:.2f} Ab/Ag | "
        f"Gamma_max = {c0.biolayer.max_antibody_mass_ng_mm2:.2f} ng/mm2 (n_sat = {c0.biolayer.n_saturated:.4f})",
        f"Critical Angle (TIR)  : {result.critical_angle_deg:.3f} deg | "
        f"Bare-Au Analytic SPP: {result.analytic_spp_bare_deg:.3f} deg",
        f"Baseline Sensor Merit : S = {c0.bulk_sensitivity_deg_per_riu:.2f} deg/RIU | "
        f"FOM = {c0.fom_per_riu:.2f} RIU^-1 | "
        f"LOD_RI (3sigma, sigma={result.assumed_angle_noise_deg:.3f} deg) = {c0.lod_ri_riu:.2e} RIU",
        f"Low-C Sensitivity     : S_C = {result.low_conc_sensitivity_deg_per_nm:.4f} deg/nM | "
        f"LOD_C (3sigma) = {result.lod_conc_nm:.3f} nM",
        "",
        f"{'Conc(nM)':>8} {'Cov(%)':>7} {'Mass':>6} {'theta_SP':>9} {'dTheta':>8} "
        f"{'R_min':>7} {'FWHM':>7} {'S(deg/RIU)':>11} {'FOM(/RIU)':>10} {'Valid':>6}",
        "-" * 90,
    ]
    for c in result.curves:
        status = "OK" if c.valid_resonance else "WARN"
        lines.append(
            f"{c.concentration_nm:8.1f} {100.0 * c.biolayer.coverage:7.1f} "
            f"{c.biolayer.surface_mass_ng_mm2:6.2f} {c.theta_sp_deg:9.4f} "
            f"{c.delta_theta_sp_deg:+8.4f} {c.r_min:7.4f} "
            f"{c.fwhm_deg:7.3f} {c.bulk_sensitivity_deg_per_riu:11.2f} "
            f"{c.fom_per_riu:10.2f} {status:>6}"
        )
        if not c.valid_resonance and c.warning:
            lines.append(f"  WARNING ({c.concentration_nm:g} nM): {c.warning}")
    lines.append("-" * 90)
    lines.append(
        f"Max resonance shift across concentration range: {result.max_shift_deg:+.4f} deg "
        "(metrics computed on fixed canonical grid [theta_c, 89 deg])"
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sprsim",
        description="Kretschmer-Geometry SPR Biosensor Simulator (Human IgG / Anti-Human IgG).",
    )
    parser.add_argument(
        "--wavelength-nm",
        type=float,
        default=DEFAULT_WAVELENGTH_NM,
        help=f"Incident optical wavelength in nm ({WAVELENGTH_MIN_NM:.0f}-{WAVELENGTH_MAX_NM:.0f}, default: 633.0).",
    )
    parser.add_argument(
        "--angle-min",
        type=float,
        default=DEFAULT_ANGLE_MIN_DEG,
        help="Minimum incident angle in degrees (default: 48.0).",
    )
    parser.add_argument(
        "--angle-max",
        type=float,
        default=DEFAULT_ANGLE_MAX_DEG,
        help="Maximum incident angle in degrees (default: 68.0).",
    )
    parser.add_argument(
        "--angle-points",
        type=int,
        default=DEFAULT_ANGLE_POINTS,
        help="Number of angular sample points for display (default: 2001).",
    )
    parser.add_argument(
        "--concentrations",
        type=float,
        nargs="+",
        default=None,
        help="Explicit list of antibody concentrations in nM (overrides --conc-min/max/steps).",
    )
    parser.add_argument(
        "--conc-min",
        type=float,
        default=None,
        help="Minimum antibody concentration in nM (default: 0.0).",
    )
    parser.add_argument(
        "--conc-max",
        type=float,
        default=None,
        help="Maximum antibody concentration in nM (default: 500.0).",
    )
    parser.add_argument(
        "--conc-steps",
        type=int,
        default=6,
        help="Number of concentration steps when using --conc-min/--conc-max (default: 6).",
    )
    parser.add_argument(
        "--gold-nm",
        type=float,
        default=DEFAULT_GOLD_THICKNESS_NM,
        help="Gold film thickness in nm (default: 50.0).",
    )
    parser.add_argument(
        "--kd-nm",
        type=float,
        default=DEFAULT_KD_NM,
        help="Antibody-antigen dissociation constant K_D in nM (default: 25.0).",
    )
    parser.add_argument(
        "--stoichiometry",
        type=float,
        default=DEFAULT_STOICHIOMETRY,
        help="Antibody-to-antigen binding stoichiometry Ab/Ag (0.1-3.0, default: 1.0).",
    )
    parser.add_argument(
        "--save",
        type=str,
        default=None,
        help="Save the reflection vs. angle output figure to this PNG path.",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Display the matplotlib plot window after simulation.",
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch the interactive Tkinter GUI.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.gui:
        from .gui import launch_gui

        launch_gui()
        return 0

    if args.concentrations is not None:
        concs = tuple(float(c) for c in args.concentrations)
    elif args.conc_min is not None or args.conc_max is not None:
        c_min = 0.0 if args.conc_min is None else float(args.conc_min)
        c_max = 500.0 if args.conc_max is None else float(args.conc_max)
        steps = max(2, int(args.conc_steps))
        concs = tuple(float(x) for x in np.linspace(c_min, c_max, steps))
    else:
        concs = DEFAULT_CONCENTRATIONS_NM

    inputs = SPRInputs(
        wavelength_nm=args.wavelength_nm,
        angle_min_deg=args.angle_min,
        angle_max_deg=args.angle_max,
        angle_points=args.angle_points,
        concentrations_nm=concs,
        gold_thickness_nm=args.gold_nm,
        kd_nm=args.kd_nm,
        stoichiometry=args.stoichiometry,
    )
    result = simulate_spr(inputs)
    print(format_cli_summary(result))

    if args.save is not None or args.show:
        from .plot import plot_spr_result

        plot_spr_result(result, save_path=args.save, show=args.show)
    return 0
