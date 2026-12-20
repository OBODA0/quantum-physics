"""Command-line interface for the Basic Optical Microscope Simulator."""

from __future__ import annotations

import argparse
import csv
import pathlib
import sys

from .optics import SUPPORTED_MAGNIFICATIONS, SUPPORTED_NAS, WORKING_DISTANCE_CM
from .plot import save_camera_figure
from .simulator import MicroscopeInputs, MicroscopeResult, simulate_microscope


def format_summary(res: MicroscopeResult) -> str:
    """Format a concise engineering readout for CLI stdout."""
    inp = res.inputs
    lines = [
        "=" * 68,
        "  EE4005 Assignment 6 — Basic Optical Microscope Simulator",
        "=" * 68,
        f"  Light source      : Halogen lamp (Planck blackbody, T = {inp.lamp_temp_k:.0f} K)",
        f"  Condenser         : Focused Kohler disk ({res.condenser_points} pts, NA_c = {inp.coherence_ratio:.2f} * NA_o)",
        f"  Objective         : {inp.magnification}x | NA = {inp.na:.2f} | "
        f"Half-angle = {res.half_angle_deg:.2f} deg (in water)",
        f"  Distance z        : {inp.distance_cm:.5f} cm "
        f"(Equatorial focus z_0 = {res.working_distance_cm:.2f} cm, "
        f"defocus dz = {res.defocus_um:+.2f} um)",
        f"  Sample            : {inp.particle_diameter_um:.1f} um dielectric sphere in water "
        f"(n_water = {inp.medium_index:.2f}, n_p = {inp.refractive_index:.2f})",
        "-" * 68,
        f"  CMOS Camera FOV   : {res.fov_um:.2f} x {res.fov_um:.2f} um "
        f"({res.pixel_size_um:.4f} um/px, sim dx = {res.sim_grid_dx_um:.4f} um, {res.oversample_k}x)",
        f"  Abbe limit (s={inp.coherence_ratio:.2f}): {res.effective_abbe_limit_um:.3f} um  |  "
        f"Matched (s=1.00): {res.abbe_limit_um:.3f} um  [{res.resolution_regime}]",
        f"  Rayleigh (incoh.) : {res.rayleigh_limit_um:.3f} um  |  "
        f"Cam Nyquist  : {res.camera_nyquist_um:.3f} um",
        f"  DOF parax/nonparax: {res.dof_um:.3f} / {res.nonparaxial_dof_um:.3f} um  |  "
        f"Circle conf. : {res.coc_radius_um:.3f} um",
        f"  Max phase (550nm) : {res.max_phase_rad_550nm:.2f} rad  "
        f"({res.max_phase_rad_550nm / (2.0 * 3.141592653589793):.2f} waves)",
        f"  Michelson contrast: {res.michelson_contrast:.4f}  |  "
        f"Weber dark rim : {res.weber_dark_contrast:.4f}",
        f"  Extinction sigma  : {res.extinction_cross_section_um2:.2f} um^2 (Q = {res.extinction_efficiency_q:.3f}) | "
        f"Sharpness: {res.focus_sharpness:.4f} um^-1",
        "=" * 68,
    ]
    return "\n".join(lines)


def save_profile_csv(res: MicroscopeResult, out_path: pathlib.Path) -> None:
    """Export horizontal center intensity profile to CSV."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["x_um", "normalized_luminance"])
        for x_val, i_val in zip(res.x_um, res.center_profile):
            writer.writerow([f"{x_val:.6f}", f"{i_val:.6f}"])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="microscopesim",
        description="Basic Optical Microscope Simulator (Assignment 6).",
    )
    parser.add_argument(
        "--mag",
        type=int,
        choices=SUPPORTED_MAGNIFICATIONS,
        default=40,
        help="Objective magnification (5, 20, or 40). Default: 40.",
    )
    parser.add_argument(
        "--na",
        type=float,
        choices=SUPPORTED_NAS,
        default=1.00,
        help="Objective numerical aperture (0.25, 0.50, or 1.00). Default: 1.00.",
    )
    parser.add_argument(
        "--distance-cm",
        type=float,
        default=None,
        help="Objective-to-sample distance in cm [0.0, 5.0]. Defaults to working distance z_0.",
    )
    parser.add_argument(
        "--refractive-index",
        type=float,
        default=1.59,
        help="Sample dielectric refractive index [1.33, 2.00]. Default: 1.59 (polystyrene).",
    )
    parser.add_argument(
        "--shot-noise",
        action="store_true",
        help="Enable Poisson camera photon shot noise.",
    )
    parser.add_argument(
        "--save-image",
        type=pathlib.Path,
        default=None,
        help="Save rendered camera view + profile PNG to path.",
    )
    parser.add_argument(
        "--save-csv",
        type=pathlib.Path,
        default=None,
        help="Save horizontal center intensity profile CSV to path.",
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch the interactive Tkinter GUI.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.gui:
        from .gui import launch_gui

        launch_gui()
        return 0

    distance_cm = (
        WORKING_DISTANCE_CM[args.mag]
        if args.distance_cm is None
        else float(args.distance_cm)
    )
    inputs = MicroscopeInputs(
        magnification=args.mag,
        na=args.na,
        distance_cm=distance_cm,
        refractive_index=args.refractive_index,
        add_shot_noise=args.shot_noise,
    )
    result = simulate_microscope(inputs)
    print(format_summary(result))

    if args.save_image is not None:
        save_camera_figure(result, args.save_image)
        print(f"Saved camera figure to: {args.save_image}")

    if args.save_csv is not None:
        save_profile_csv(result, args.save_csv)
        print(f"Saved intensity profile CSV to: {args.save_csv}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
