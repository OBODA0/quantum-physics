"""The numbers the report quotes, computed once.

The PDF builder and both gates import this module, so a figure in the text cannot disagree
with the model that produced it. Every value here must appear literally in the built PDF;
``report/check_numbers.py`` refuses a PDF where one of them does not.
"""

from __future__ import annotations

import functools
from dataclasses import dataclass

import numpy as np

from dlssim.simulator import DLSOutputs

from .cases import (BASE, INTERCEPT_BETA, SHIFT_AGGREGATIONS, SHIFT_SIZE_STD_REL,
                    SHIFT_SIZES_NM, row, run)
from .tables import aggregation_rows, angle_rows, noise_rows, solvent_rows


def _by(rows: list[dict], key: str, value: float) -> dict:
    return next(entry for entry in rows if float(entry[key]) == float(value))


def quoted_numbers() -> dict[str, str]:
    """Every number the report prints in prose or a caption, as the PDF prints it.

    ``report/check_numbers.py`` recomputes this dictionary and searches the built PDF
    for each string, and checks every table cell from ``report.tables`` the same way, so
    a caption cannot disagree with the model. Numbers that live only inside a figure's
    pixels are not here: a text gate cannot read them (Figures 1-5 are static renders;
    see VERIFICATION.md).

    Section 6 of the report is the rightward-shift discussion (section 7 in the built
    PDF); its numbers are in ``quoted_shift_numbers()`` below, checked against the same
    PDF and against the block Figure 6 prints.
    """
    base = row(run(**BASE))
    agg = {float(entry["aggregation"]): entry for entry in aggregation_rows()}
    solvent = {(entry["solvent"], float(entry["temperature_c"])): entry
               for entry in solvent_rows()}
    angle = {float(entry["angle_deg"]): entry for entry in angle_rows()}
    noise = {float(entry["noise_level"]): entry for entry in noise_rows()}

    water_25 = solvent[("water", 25.0)]
    ethanol_25 = solvent[("ethanol", 25.0)]
    eta_ratio = ethanol_25["viscosity_mpas"] / water_25["viscosity_mpas"]
    q_ratio = (water_25["q_nm_inv"] / ethanol_25["q_nm_inv"]) ** 2

    return {
        # ---- the base case: Figures 1-3 and their captions
        "base_pdi_fitted": f"{base['pdi']:.4f}",
        "base_pdi_exact": f"{base['pdi_exact']:.4f}",
        "base_z_nm": f"{base['z_avg_nm']:.1f}",
        "base_gamma_s_inv": f"{1.0e3 / base['tau_c_ms']:.1f}",
        "base_diffusion_um2_s": f"{base['diffusion_m2_s'] * 1e12:.3f}",
        "base_number_mean_nm": f"{base['number_mean_nm']:.1f}",
        "base_intensity_mean_nm": f"{base['intensity_mean_nm']:.1f}",
        "base_kcps": f"{base['count_rate_kcps']:.1f}",
        "base_tau_ms": f"{base['tau_c_ms']:.3f}",
        "base_q_nm_inv": f"{base['q_nm_inv']:.5f}",
        "base_cluster_nm": f"{base['aggregate_diameter_nm']:.0f}",
        # ---- section 7.4: temperature, viscosity, angle
        "eta_water_25": f"{water_25['viscosity_mpas']:.3f}",
        "eta_ethanol_25": f"{ethanol_25['viscosity_mpas']:.3f}",
        "eta_ratio": f"{eta_ratio:.3f}",
        "tau_water_10": f"{solvent[('water', 10.0)]['tau_c_ms']:.4f}",
        "tau_water_55": f"{solvent[('water', 55.0)]['tau_c_ms']:.4f}",
        "tau_temp_ratio": f"{solvent[('water', 10.0)]['tau_c_ms'] / solvent[('water', 55.0)]['tau_c_ms']:.2f}",
        "z_water_10": f"{solvent[('water', 10.0)]['z_avg_nm']:.2f}",
        "z_water_55": f"{solvent[('water', 55.0)]['z_avg_nm']:.2f}",
        "solvent_tau_ratio": f"{ethanol_25['tau_c_ms'] / water_25['tau_c_ms']:.3f}",
        "z_ethanol_25": f"{ethanol_25['z_avg_nm']:.2f}",
        "solvent_q_factor": f"{q_ratio:.3f}",
        "q_173": f"{angle[173.0]['q_nm_inv']:.5f}",
        "angle_scale_90": f"{abs(angle[90.0]['size_scale_rel_pct']):.1f}",
        "angle_scale_178": f"{abs(angle[178.0]['size_scale_rel_pct']):.3f}",
        # ---- section 7.4-7.5: aggregation and the noise floor
        "agg_pdi_100_010": f"{agg[0.10]['pdi']:.4f}",
        "agg_pdi_100_030": f"{agg[0.30]['pdi']:.4f}",
        "agg_share_100_030": f"{agg[0.30]['aggregate_intensity_frac']:.3f}",
        "agg_cluster_100_nm": f"{agg[0.30]['aggregate_diameter_nm']:.0f}",
        "pdi_noise_1pct_mean": f"{noise[0.010]['pdi_mean']:.4f}",
        "pdi_noise_1pct_max": f"{noise[0.010]['pdi_max']:.4f}",
    }


# ---------------------------------------------------------------- section 6: the shift
# The curves of Figure 6, measured once. The figure draws these outputs and prints these
# strings; ``report/check_numbers.py`` reads the printed block back out of the PNG and
# refuses it when it does not match the model, so a caption cannot type a value by hand.


@dataclass(frozen=True)
class ShiftCurve:
    """One correlation curve of Figure 6 and the numbers printed beside it."""

    key: str
    case: dict
    outputs: DLSOutputs        # kept so the figure plots exactly what was measured
    label: str                 # panel label, mathtext, built from the case
    tau_half_s: float          # measured on the plotted curve: g2 - 1 = beta / 2
    gamma_bar_s_inv: float
    tau_c_s: float
    diffusion_um2_s: float
    z_avg_nm: float
    pdi: float
    gamma_k: str
    diffusion_text: str
    pdi_text: str
    tau_half_us_text: str


def half_decay_s(outputs: DLSOutputs) -> float:
    """Lag time where g2(tau) - 1 falls to beta / 2, interpolated in log tau.

    beta is the intercept the run used. The crossing must lie inside the sampled grid;
    a curve that is already below beta / 2 at its first sample would make the marker a
    guess, so that raises instead.
    """
    tau = np.asarray(outputs.autocorrelation.tau_s, dtype=float)
    y = np.asarray(outputs.autocorrelation.g2_minus_1, dtype=float)
    target = float(outputs.inputs.intercept_beta) / 2.0
    below = np.nonzero(y < target)[0]
    if below.size == 0 or int(below[0]) == 0:
        raise ValueError("g2 - 1 does not cross beta / 2 inside the lag grid")
    i = int(below[0])
    x0, x1 = np.log(tau[i - 1]), np.log(tau[i])
    y0, y1 = y[i - 1], y[i]
    return float(np.exp(x0 + (target - y0) * (x1 - x0) / (y1 - y0)))


def _shift_specs() -> list[tuple[str, str, dict]]:
    specs = [(f"size{int(round(size))}", f"{size:.0f} nm",
              dict(size_nm=float(size), size_std_rel=SHIFT_SIZE_STD_REL, aggregation=0.0))
             for size in SHIFT_SIZES_NM]
    for alpha in SHIFT_AGGREGATIONS:
        specs.append((f"agg{int(round(alpha * 100)):02d}", f"$\\alpha$ = {alpha:.2f}",
                      dict(size_nm=50.0, size_std_rel=SHIFT_SIZE_STD_REL,
                           aggregation=float(alpha))))
    return specs


@functools.lru_cache(maxsize=1)
def _shift_curves() -> tuple[ShiftCurve, ...]:
    curves = []
    for key, label, overrides in _shift_specs():
        case = dict(BASE)
        case.update(overrides)
        outputs = run(**overrides)
        cum = outputs.cumulants
        tau_half = half_decay_s(outputs)
        gamma = float(cum.gamma_bar_s_inv)
        curves.append(ShiftCurve(
            key=key,
            case=case,
            outputs=outputs,
            label=label,
            tau_half_s=tau_half,
            gamma_bar_s_inv=gamma,
            tau_c_s=1.0 / max(gamma, 1.0e-12),
            diffusion_um2_s=float(cum.z_avg_diffusion_m2_s) * 1e12,
            z_avg_nm=float(cum.z_average_nm),
            pdi=float(cum.pdi),
            gamma_k=f"{gamma / 1e3:.2f}",
            diffusion_text=f"{float(cum.z_avg_diffusion_m2_s) * 1e12:.2f}",
            pdi_text=f"{float(cum.pdi):.3f}",
            tau_half_us_text=f"{tau_half * 1e6:.1f}",
        ))
    return tuple(curves)


def shift_curves() -> list[ShiftCurve]:
    """The Figure 6 curves in plot order: the size sweep, then the aggregation sweep."""
    return list(_shift_curves())


def _curve(key: str) -> ShiftCurve:
    return next(curve for curve in _shift_curves() if curve.key == key)


def figure_numbers() -> dict[str, str]:
    """The numbers Figure 6 itself prints, as strings.

    These are exactly the values in ``shift_table()``: the four per-curve columns and the
    two half-decay ratios. ``report/check_numbers.py`` looks for each of them in the block
    the PNG carries.
    """
    size_20 = _curve("size20")
    size_120 = _curve("size120")
    agg_00 = _curve("agg00")
    agg_25 = _curve("agg25")
    numbers = {
        "shift_tau_half_ratio_120_20": f"{size_120.tau_half_s / size_20.tau_half_s:.2f}",
        "shift_tau_half_ratio_agg": f"{agg_25.tau_half_s / agg_00.tau_half_s:.2f}",
    }
    for curve in _shift_curves():
        numbers[f"shift_{curve.key}_gamma_k"] = curve.gamma_k
        numbers[f"shift_{curve.key}_diffusion"] = curve.diffusion_text
        numbers[f"shift_{curve.key}_pdi"] = curve.pdi_text
        numbers[f"shift_{curve.key}_tau_half_us"] = curve.tau_half_us_text
    return numbers


def quoted_shift_numbers() -> dict[str, str]:
    """Every number section 6 quotes from Figure 6's cases, printed on it or not."""
    size_20 = _curve("size20")
    size_50 = _curve("size50")
    size_120 = _curve("size120")
    agg_00 = _curve("agg00")
    agg_25 = _curve("agg25")
    numbers = dict(figure_numbers())
    numbers.update({
        "shift_q_nm_inv": f"{size_20.outputs.q_nm_inv:.5f}",
        "shift_beta": f"{float(size_20.case['intercept_beta']):.2f}",
        "shift_z_ratio_120_20": f"{size_120.z_avg_nm / size_20.z_avg_nm:.2f}",
        "shift_z_ratio_agg": f"{agg_25.z_avg_nm / agg_00.z_avg_nm:.2f}",
        "shift_z_growth_pct": f"{(agg_25.z_avg_nm / agg_00.z_avg_nm - 1.0) * 100.0:.0f}",
        "shift_pdi_ratio_agg": f"{agg_25.pdi / agg_00.pdi:.1f}",
        "shift_pdi_agg25": f"{agg_25.pdi:.3f}",
        "shift_pdi_agg00": f"{agg_00.pdi:.3f}",
        # the 6x -> 5.93x shortfall, and the z-average offset it measures
        "shift_shortfall_pct": f"{(1.0 - (size_120.tau_half_s / size_20.tau_half_s) / 6.0) * 100.0:.1f}",
        "shift_offset_size20": f"{size_20.z_avg_nm / float(size_20.case['size_nm']):.3f}",
        "shift_offset_size50": f"{size_50.z_avg_nm / float(size_50.case['size_nm']):.3f}",
        "shift_offset_size120": f"{size_120.z_avg_nm / float(size_120.case['size_nm']):.3f}",
        "shift_cluster_50_nm": f"{agg_25.outputs.distribution.aggregate_diameter_nm:.0f}",
        "shift_agg_factor": f"{agg_25.outputs.distribution.aggregate_diameter_nm / float(agg_25.case['size_nm']):.1f}",
    })
    for curve in _shift_curves():
        numbers[f"shift_{curve.key}_z_nm"] = f"{curve.z_avg_nm:.1f}"
    numbers["shift_clusters_agg25"] = (
        f"{1.0 - float(agg_25.outputs.distribution.monomer_intensity_frac):.3f}")
    return numbers


def shift_table() -> list[str]:
    """The block Figure 6 prints, as ASCII lines.

    The figure embeds these exact lines in the PNG's ``ShiftNumbers`` text chunk and
    ``report/check_numbers.py`` compares them with a fresh recomputation.
    """
    def plane(curve: ShiftCurve) -> str:
        """The curve label as plain ASCII, for the PNG text chunk and the console."""
        return curve.label.replace("$\\alpha$", "a")

    header = (f"{'curve':<11}{'Gamma/1e3 s^-1':>15}{'D_z/um2 s^-1':>14}"
              f"{'PDI':>7}{'tau_half/us':>13}")
    lines = [header]
    for curve in _shift_curves():
        lines.append(f"{plane(curve):<11}{curve.gamma_k:>15}{curve.diffusion_text:>14}"
                     f"{curve.pdi_text:>7}{curve.tau_half_us_text:>13}")
    agg_00 = _curve("agg00")
    agg_25 = _curve("agg25")
    size_20 = _curve("size20")
    size_120 = _curve("size120")
    lines.append("")
    lines.append(f"tau_half({plane(size_120)} / {plane(size_20)}) = "
                 f"{size_120.tau_half_s / size_20.tau_half_s:.2f}")
    lines.append(f"tau_half({plane(agg_25)} / {plane(agg_00)}) = "
                 f"{agg_25.tau_half_s / agg_00.tau_half_s:.2f}")
    return lines


if __name__ == "__main__":
    for name, value in quoted_numbers().items():
        print(f"{name:28s} {value}")
    print()
    print("\n".join(shift_table()))
