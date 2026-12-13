"""Command-line interface for the graphene Raman spectroscopy simulator."""

from __future__ import annotations

import argparse
import csv
import math
import pathlib
import sys

from .defects import IMPURITY_FOOTPRINT_SITES
from .optics import DEFAULT_LASER_NM, DEFAULT_TEMP_K, whiteboard_verification
from .spectrum import RamanInputs, RamanResult, simulate_raman


def _fmt_band(val: float | None, fmt: str = "7.2f", unit: str = "") -> str:
    if val is None:
        return "not detectable"
    return f"{val:{fmt}}{unit}"


def format_summary(result: RamanResult) -> str:
    """Format a readable plain-text summary of the simulation metrics."""
    inp = result.inputs
    m = result.metrics
    ld_str = "inf (pristine)" if math.isinf(m.l_d_nm) else f"{m.l_d_nm:.3f} nm"
    id_idp_str = "not detectable" if m.i_d_i_dp is None else f"{m.i_d_i_dp:.3f}"
    lines = [
        "=== Graphene Raman Spectroscopy Simulator (ramansim) ===",
        f"Inputs : layers={inp.layers}, vacancy={inp.vacancy_pct:.3f}%, "
        f"large_impurity={inp.impurity_pct:.3f}% (m_imp={inp.impurity_footprint_sites:.1f})",
        f"Optics : laser={inp.laser_nm:.2f} nm, T={inp.temperature_k:.1f} K, "
        f"noise={inp.noise_level:.4f}",
        f"Regime : {m.stage} | L_D = {ld_str} | n_D = {m.defect_density_cm2:.3e} cm^-2",
        f"Source : {m.metrics_source}",
        "--------------------------------------------------------",
        f"  G band     : omega_G  = {_fmt_band(m.omega_g_cm1, '7.2f', ' cm^-1')} "
        f"(FWHM = {_fmt_band(m.fwhm_g_cm1, '5.2f', ' cm^-1')}, "
        f"dLam = {_fmt_band(m.delta_lambda_g_nm, '6.2f', ' nm')})",
        f"  2D band    : omega_2D = {_fmt_band(m.omega_2d_cm1, '7.2f', ' cm^-1')} "
        f"(FWHM = {_fmt_band(m.fwhm_2d_cm1, '5.2f', ' cm^-1')}, "
        f"dLam = {_fmt_band(m.delta_lambda_2d_nm, '6.2f', ' nm')})",
        f"  D band     : omega_D  = {_fmt_band(m.omega_d_cm1, '7.2f', ' cm^-1')}",
        f"  D' band    : omega_D' = {_fmt_band(m.omega_dp_cm1, '7.2f', ' cm^-1')}",
        f"  D+D' band  : omega    = {_fmt_band(m.omega_d_dp_cm1, '7.2f', ' cm^-1')}",
        "--------------------------------------------------------",
        f"  I_2D / I_G : {_fmt_band(m.i_2d_i_g, '.4f')}",
        f"  I_D  / I_G : {_fmt_band(m.i_d_i_g, '.4f')}",
        f"  I_D' / I_G : {_fmt_band(m.i_dp_i_g, '.4f')}",
        f"  I_D  / I_D': {id_idp_str}",
        f"  I_AS / I_S : {m.i_as_i_s_g:.4e} (G band at {inp.temperature_k:.1f} K)",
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


def export_signed_csv(result: RamanResult, path: pathlib.Path) -> None:
    """Write full signed anti-Stokes + Rayleigh + Stokes spectrum to CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            [
                "signed_raman_shift_cm1",
                "wavelength_nm",
                "delta_lambda_nm",
                "unfiltered_intensity",
                "filtered_intensity",
                "rayleigh_intensity",
            ]
        )
        for idx in range(len(result.full_shift_cm1)):
            writer.writerow(
                [
                    f"{result.full_shift_cm1[idx]:.4f}",
                    f"{result.full_wavelength_nm[idx]:.6f}",
                    f"{result.full_delta_lambda_nm[idx]:.6f}",
                    f"{result.full_unfiltered[idx]:.6e}",
                    f"{result.full_filtered[idx]:.6e}",
                    f"{result.full_rayleigh[idx]:.6e}",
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
        "--impurity-footprint",
        type=float,
        default=IMPURITY_FOOTPRINT_SITES,
        help="Carbon sites per impurity cluster (default: 4.0; 1.0 = single-site).",
    )
    parser.add_argument(
        "--laser-nm",
        type=float,
        default=DEFAULT_LASER_NM,
        help="Excitation laser wavelength in nm (default: 532.0).",
    )
    parser.add_argument(
        "--temperature-k",
        type=float,
        default=DEFAULT_TEMP_K,
        help="Sample temperature in Kelvin for anti-Stokes ratio (default: 300.0).",
    )
    parser.add_argument(
        "--noise",
        type=float,
        default=0.0,
        help="Optional Gaussian detector noise level relative to G peak.",
    )
    parser.add_argument("--seed", type=int, default=None, help="RNG seed for noise.")
    parser.add_argument(
        "--signed-dlambda",
        action="store_true",
        help="Plot signed Delta_lambda view (anti-Stokes, Rayleigh, Stokes).",
    )
    parser.add_argument(
        "--log-scale",
        action="store_true",
        help="Use logarithmic intensity axis when saving plot.",
    )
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
        help="Print the exact whiteboard Stokes & anti-Stokes check (500 nm, 1000 cm^-1).",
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
            temperature_k=args.temperature_k,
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
            f"  lambda_S     = {wb['lambda_prime_nm']:.6f} nm  "
            f"(exact 10^4/19 = {wb['exact_lambda_prime_nm']:.6f} nm)"
        )
        print(
            f"  Delta_lam_S  = {wb['delta_lambda_nm']:.6f} nm  "
            f"(exact 10^4/380 = {wb['exact_delta_lambda_nm']:.6f} nm)"
        )
        print(
            f"  lambda_AS    = {wb['lambda_as_nm']:.6f} nm  "
            f"(exact 10^4/21 = {wb['exact_lambda_as_nm']:.6f} nm)"
        )
        print(
            f"  Delta_lam_AS = {wb['delta_lambda_as_nm']:.6f} nm  "
            f"(exact -10^4/420 = {wb['exact_delta_lambda_as_nm']:.6f} nm)"
        )
        print("==================================================")

    inputs = RamanInputs(
        layers=args.layers,
        vacancy_pct=args.vacancy_pct,
        impurity_pct=args.impurity_pct,
        impurity_footprint_sites=args.impurity_footprint,
        laser_nm=args.laser_nm,
        temperature_k=args.temperature_k,
        noise_level=args.noise,
        seed=args.seed,
    )
    result = simulate_raman(inputs)
    print(format_summary(result))

    if args.export_csv is not None:
        export_csv(result, args.export_csv)
        signed_path = args.export_csv.with_name(
            f"{args.export_csv.stem}_signed{args.export_csv.suffix}"
        )
        export_signed_csv(result, signed_path)
        print(f"Saved Stokes CSV: {args.export_csv}")
        print(f"Saved Signed CSV: {signed_path}")

    if args.save_plot is not None:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        from .plot import plot_raman_dashboard

        fig = plot_raman_dashboard(
            result,
            show_signed_dlambda=args.signed_dlambda,
            log_scale=args.log_scale,
        )
        args.save_plot.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(args.save_plot, dpi=180, bbox_inches="tight")
        plt.close(fig)
        print(f"Saved plot: {args.save_plot}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
