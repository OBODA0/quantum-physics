"""Command-line interface for the graphene Raman spectroscopy simulator."""

from __future__ import annotations

import argparse
import csv
import math
import pathlib
import sys

from .optics import DEFAULT_LASER_NM, whiteboard_verification
from .spectrum import RamanInputs, RamanResult, simulate_raman


def format_summary(result: RamanResult) -> str:
    """Format a readable plain-text summary of the simulation metrics."""
    inp = result.inputs
    m = result.metrics
    ld_str = "inf (pristine)" if math.isinf(m.l_d_nm) else f"{m.l_d_nm:.3f} nm"
    id_idp_str = "N/A (no defects)" if m.i_d_i_dp <= 0.0 else f"{m.i_d_i_dp:.3f}"
    lines = [
        "=== Graphene Raman Spectroscopy Simulator (ramansim) ===",
        f"Inputs : layers={inp.layers}, vacancy={inp.vacancy_pct:.3f}%, "
        f"large_impurity={inp.impurity_pct:.3f}%, laser={inp.laser_nm:.2f} nm",
        f"Regime : {m.stage} | L_D = {ld_str} | "
        f"n_D = {m.defect_density_cm2:.3e} cm^-2",
        "--------------------------------------------------------",
        f"  G band     : omega_G  = {m.omega_g_cm1:7.2f} cm^-1 "
        f"(FWHM = {m.fwhm_g_cm1:5.2f} cm^-1, dLambda = {m.delta_lambda_g_nm:6.2f} nm)",
        f"  2D band    : omega_2D = {m.omega_2d_cm1:7.2f} cm^-1 "
        f"(FWHM = {m.fwhm_2d_cm1:5.2f} cm^-1, dLambda = {m.delta_lambda_2d_nm:6.2f} nm)",
        f"  D band     : omega_D  = {m.omega_d_cm1:7.2f} cm^-1",
        f"  D' band    : omega_D' = {m.omega_dp_cm1:7.2f} cm^-1",
        f"  D+D' band  : omega    = {m.omega_d_dp_cm1:7.2f} cm^-1",
        "--------------------------------------------------------",
        f"  I_2D / I_G : {m.i_2d_i_g:.4f}",
        f"  I_D  / I_G : {m.i_d_i_g:.4f}",
        f"  I_D' / I_G : {m.i_dp_i_g:.4f}",
        f"  I_D  / I_D': {id_idp_str}",
        "========================================================",
    ]
    return "\n".join(lines)


def export_csv(result: RamanResult, path: pathlib.Path) -> None:
    """Write spectrum columns (cm^-1, Stokes nm, Delta_lambda nm, bands) to CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            [
                "raman_shift_cm1",
                "stokes_wavelength_nm",
                "delta_lambda_nm",
                "total_intensity",
                "D",
                "G",
                "D_prime",
                "2D",
                "D_plus_D_prime",
            ]
        )
        for idx in range(len(result.shift_cm1)):
            writer.writerow(
                [
                    f"{result.shift_cm1[idx]:.4f}",
                    f"{result.stokes_nm[idx]:.6f}",
                    f"{result.delta_lambda_nm[idx]:.6f}",
                    f"{result.intensity[idx]:.6f}",
                    f"{result.components['D'][idx]:.6f}",
                    f"{result.components['G'][idx]:.6f}",
                    f"{result.components['D\''][idx]:.6f}",
                    f"{result.components['2D'][idx]:.6f}",
                    f"{result.components['D+D\''][idx]:.6f}",
                ]
            )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ramansim",
        description="Graphene Raman Spectroscopy Simulator (1-10 layers, defects).",
    )
    parser.add_argument(
        "--layers", type=int, default=1, help="Number of graphene layers (1-10)."
    )
    parser.add_argument(
        "--vacancy-pct",
        type=float,
        default=0.0,
        help="Vacancy defect percentage (0-10%%).",
    )
    parser.add_argument(
        "--impurity-pct",
        type=float,
        default=0.0,
        help="Large-impurity defect percentage (0-10%%).",
    )
    parser.add_argument(
        "--laser-nm",
        type=float,
        default=DEFAULT_LASER_NM,
        help="Excitation laser wavelength in nm (default: 532.0).",
    )
    parser.add_argument(
        "--noise",
        type=float,
        default=0.0,
        help="Optional Gaussian detector noise level relative to G peak.",
    )
    parser.add_argument("--seed", type=int, default=None, help="RNG seed for noise.")
    parser.add_argument(
        "--save-plot",
        type=pathlib.Path,
        default=None,
        help="Save dashboard PNG to this path.",
    )
    parser.add_argument(
        "--export-csv",
        type=pathlib.Path,
        default=None,
        help="Export simulated spectrum to CSV.",
    )
    parser.add_argument(
        "--whiteboard-check",
        action="store_true",
        help="Print the exact whiteboard Stokes conversion check (500 nm, 1000 cm^-1).",
    )
    parser.add_argument(
        "--gui", action="store_true", help="Launch the interactive Tkinter GUI."
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.gui:
        from .gui import launch_gui

        launch_gui(
            layers=args.layers,
            vacancy_pct=args.vacancy_pct,
            impurity_pct=args.impurity_pct,
            laser_nm=args.laser_nm,
        )
        return 0

    if args.whiteboard_check:
        wb = whiteboard_verification()
        print("=== Whiteboard Optical Conversion Verification ===")
        print(
            f"  lambda_0     = {wb['laser_nm']:.1f} nm  "
            f"(nu_0 = {wb['nu0_cm1']:.0f} cm^-1)"
        )
        print(
            f"  Delta_nu     = {wb['shift_cm1']:.0f} cm^-1 "
            f"(nu'  = {wb['nu_prime_cm1']:.0f} cm^-1)"
        )
        print(
            f"  lambda'      = {wb['lambda_prime_nm']:.6f} nm  "
            f"(exact 10^4/19 = {wb['exact_lambda_prime_nm']:.6f} nm)"
        )
        print(
            f"  Delta_lambda = {wb['delta_lambda_nm']:.6f} nm  "
            f"(exact 10^4/380 = {wb['exact_delta_lambda_nm']:.6f} nm)"
        )
        print("==================================================")

    inputs = RamanInputs(
        layers=args.layers,
        vacancy_pct=args.vacancy_pct,
        impurity_pct=args.impurity_pct,
        laser_nm=args.laser_nm,
        noise_level=args.noise,
        seed=args.seed,
    )
    result = simulate_raman(inputs)
    print(format_summary(result))

    if args.export_csv is not None:
        export_csv(result, args.export_csv)
        print(f"Saved CSV: {args.export_csv}")

    if args.save_plot is not None:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        from .plot import plot_raman_dashboard

        fig = plot_raman_dashboard(result)
        args.save_plot.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(args.save_plot, dpi=180, bbox_inches="tight")
        plt.close(fig)
        print(f"Saved plot: {args.save_plot}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
