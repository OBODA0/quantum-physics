"""Command-line interface for the Assignment 4 AFM Simulator."""

from __future__ import annotations

import argparse
from typing import Sequence

import matplotlib.pyplot as plt

from .gui import launch_gui
from .materials import SURFACES, effective_hamaker_j, list_surfaces
from .plot import (
    plot_afm_dashboard,
    plot_mode_and_surface_comparison,
    plot_tip_and_mechanics_verification,
)
from .simulator import AFMInputs, AFMOutputs, simulate_afm
from .tip import sharpness_label


def format_terminal_report(outputs: AFMOutputs) -> str:
    """Format a structured ASCII summary of all AFM inputs and outputs."""
    inp = outputs.inputs
    surf = outputs.real_surface
    mat = outputs.surface_material
    err = outputs.errors

    if outputs.contact_diag is not None:
        cd = outputs.contact_diag
        y_thr = 1.6 * cd.yield_strength_mpa
        if cd.peak_pressure_mpa != cd.peak_pressure_mpa:
            p0_line = "    Peak pressure p0            : N/A (conical apex singularity)"
        else:
            yield_tag = (
                f"coarse flag > 1.6*sigma_y ({y_thr:.1f} MPa; elastic model)"
                if cd.exceeds_yield
                else f"below 1.6*sigma_y ({y_thr:.0f} MPa)"
            )
            p0_line = (
                f"    Peak pressure p0            : {cd.peak_pressure_mpa:.1f} MPa "
                f"[{yield_tag}]"
            )
        mode_lines = [
            "    Mode                        : Contact Mode (constant load)",
            f"    Normal force F              : {cd.normal_force_nn:.2f} nN "
            f"(F_t = {cd.transition_force_nn:.1f} nN)",
            f"    Contact regime              : {cd.regime_label}",
            f"    Reduced modulus E*          : {cd.reduced_modulus_gpa:.4f} GPa",
            f"    Flat-plane indent / a0/R    : {cd.flat_indentation_nm:.3f} nm "
            f"(a0/R = {cd.a_over_r_ratio:.3f})",
            p0_line,
            f"    Mean / Max indentation      : {cd.mean_indentation_nm:.3f} / "
            f"{cd.max_indentation_nm:.3f} nm",
        ]
    else:
        nc = outputs.noncontact_diag
        assert nc is not None
        mode_lines = [
            "    Mode                        : Non-Contact (const dF/dz feedback)",
            f"    Nominal / eq. distance d_eq : {nc.nominal_distance_nm:.2f} / "
            f"{nc.equilibrium_distance_nm:.2f} nm",
            f"    Combined Hamaker A_12       : "
            f"{nc.effective_hamaker_j * 1e20:.2f} x 10^-20 J",
            f"    Attractive vdW force |F|    : {nc.vdw_force_nn:.4f} nN",
            f"    vdW force gradient |dF/dz|  : {nc.vdw_gradient_n_m:.4e} N/m",
            f"    Lateral footprint d_eff     : {nc.lateral_scale_nm:.2f} nm "
            f"(c = {nc.nc_coupling_c:.1f})",
        ]

    lines = [
        "======================================================================",
        "       ATOMIC FORCE MICROSCOPY (AFM) TOPOGRAPHY SIMULATOR             ",
        "======================================================================",
        "  WHITEBOARD INPUTS:",
        f"    1. Surface stiffness        : {mat.label}",
        f"       - Young's modulus E_s    : {mat.youngs_modulus_mpa:.1f} MPa "
        f"(nu = {mat.poissons_ratio:.2f})",
        f"       - Random surface seed    : {surf.seed} "
        f"({surf.scan_size_nm:.0f}x{surf.scan_size_nm:.0f} nm, "
        f"{inp.grid_n}x{inp.grid_n} px, dx={surf.pixel_size_nm:.2f} nm)",
        f"       - Target avg roughness   : Ra = {inp.roughness_ra_nm:.2f} nm",
        f"    2. Tip sharpness            : R_tip = {inp.tip_radius_nm:.2f} nm "
        f"({sharpness_label(inp.tip_radius_nm)}, cone={inp.cone_half_angle_deg:.0f} deg)",
        "----------------------------------------------------------------------",
        "  OPERATING MODE & TIP-SAMPLE PHYSICS:",
        *mode_lines,
        "----------------------------------------------------------------------",
        "  WHITEBOARD OUTPUTS:",
        f"    1. Real Topography (input)  : Ra = {surf.ra_nm:.2f} nm, "
        f"Rq = {surf.rq_nm:.2f} nm, Rt = {surf.rt_nm:.2f} nm",
        f"    2. AFM-Measured Topography  : Ra = {outputs.measured_ra_nm:.2f} nm, "
        f"Rq = {outputs.measured_rq_nm:.2f} nm, Rt = {outputs.measured_rt_nm:.2f} nm",
        f"    3. Difference Map (meas-in) : Bias = {err.mean_bias_nm:+.2f} nm, "
        f"RMSE = {err.rmse_nm:.2f} nm",
        f"                                  Leveled RMSE = {err.leveled_rmse_nm:.2f} nm, "
        f"Max |err| = {err.max_abs_error_nm:.2f} nm",
        f"                                  Pearson r = {err.pearson_r:.4f}, "
        f"Ra_meas/Ra_real = {err.roughness_ratio:.3f}",
        "======================================================================",
    ]
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser for `python -m afmsim`."""
    parser = argparse.ArgumentParser(
        prog="afmsim",
        description=(
            "Simulate Atomic Force Microscopy (AFM) real topography, "
            "measured topography, and difference map."
        ),
    )
    parser.add_argument(
        "--surface",
        type=str,
        default="soft",
        choices=list_surfaces(),
        help="Surface stiffness class: hard or soft (default: soft).",
    )
    parser.add_argument(
        "--roughness-nm",
        type=float,
        default=10.0,
        help="Target average surface roughness Ra in nm (default: 10.0).",
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="contact",
        choices=["contact", "noncontact"],
        help="AFM operating mode: contact or noncontact (default: contact).",
    )
    parser.add_argument(
        "--distance-nm",
        type=float,
        default=4.0,
        help="Nominal hover distance in nm for non-contact mode (default: 4.0).",
    )
    parser.add_argument(
        "--force-nn",
        type=float,
        default=2.5,
        help="Normal force acting on the tip in nN for contact mode (default: 2.5).",
    )
    parser.add_argument(
        "--tip-radius-nm",
        type=float,
        default=15.0,
        help="Tip sharpness given as apex radius in nm (default: 15.0).",
    )
    parser.add_argument(
        "--cone-angle-deg",
        type=float,
        default=18.0,
        help="Tip cone half-angle in degrees (default: 18.0).",
    )
    parser.add_argument(
        "--scan-size-nm",
        type=float,
        default=500.0,
        help="Square scan width in nm (default: 500.0).",
    )
    parser.add_argument(
        "--grid-n",
        type=int,
        default=256,
        help="Number of grid pixels per axis (default: 256).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible surface generation (default: 42).",
    )
    parser.add_argument(
        "--out",
        type=str,
        default="out/afm_dashboard.png",
        help="Output PNG path for the 4-panel AFM dashboard.",
    )
    parser.add_argument(
        "--compare-out",
        type=str,
        default="",
        help="Optional PNG path for the parametric comparison figure.",
    )
    parser.add_argument(
        "--mechanics-out",
        type=str,
        default="",
        help="Optional PNG path for the tip & mechanics verification figure.",
    )
    parser.add_argument(
        "--list-surfaces",
        action="store_true",
        help="List available surface stiffness presets and exit.",
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch the interactive Tkinter + Matplotlib GUI.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the AFM CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list_surfaces:
        print("Available AFM Surface Presets:")
        for key, mat in SURFACES.items():
            a_12 = effective_hamaker_j(mat)
            print(
                f"  - {key:<6s}: {mat.label:<42s} "
                f"E={mat.youngs_modulus_mpa:.1f} MPa, nu={mat.poissons_ratio:.2f}, "
                f"A_12={a_12 * 1e20:.2f}e-20 J"
            )
        return 0

    inputs = AFMInputs(
        surface=args.surface,
        roughness_ra_nm=args.roughness_nm,
        mode=args.mode,
        distance_nm=args.distance_nm,
        force_nn=args.force_nn,
        tip_radius_nm=args.tip_radius_nm,
        cone_half_angle_deg=args.cone_angle_deg,
        scan_size_nm=args.scan_size_nm,
        grid_n=args.grid_n,
        seed=args.seed,
    )

    if args.gui:
        launch_gui(initial=inputs)
        return 0

    outputs = simulate_afm(inputs)
    print(format_terminal_report(outputs))

    if args.out:
        fig = plot_afm_dashboard(outputs, out_path=args.out)
        plt.close(fig)
        print(f"Saved AFM dashboard figure -> {args.out}")

    if args.compare_out:
        fig_cmp = plot_mode_and_surface_comparison(
            out_path=args.compare_out, seed=args.seed
        )
        plt.close(fig_cmp)
        print(f"Saved parametric comparison figure -> {args.compare_out}")

    if args.mechanics_out:
        fig_m = plot_tip_and_mechanics_verification(out_path=args.mechanics_out)
        plt.close(fig_m)
        print(f"Saved mechanics verification figure -> {args.mechanics_out}")

    return 0
