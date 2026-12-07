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
from .size_study import rows as size_rows
from .tables import (aggregation_rows, angle_rows, noise_rows, noisy_inversion_rows,
                     polydispersity_rows, refractive_index_rows, solvent_rows)


def _by(rows: list[dict], key: str, value: float) -> dict:
    return next(entry for entry in rows if float(entry[key]) == float(value))


def quoted_numbers() -> dict[str, str]:
    size = {float(entry["size_nm"]): entry for entry in size_rows()}
    pdi = {float(entry["sigma_rel"]): entry for entry in polydispersity_rows()}
    agg = {float(entry["aggregation"]): entry for entry in aggregation_rows()}
    solvent = {(entry["solvent"], float(entry["temperature_c"])): entry
               for entry in solvent_rows()}
    ri = {float(entry["particle_ri"]): entry for entry in refractive_index_rows()}
    angle = {float(entry["angle_deg"]): entry for entry in angle_rows()}
    noise = {float(entry["noise_level"]): entry for entry in noise_rows()}
    noisy = {float(entry["size_nm"]): entry for entry in noisy_inversion_rows()}
    base = row(run(**BASE))

    water_25 = solvent[("water", 25.0)]
    ethanol_25 = solvent[("ethanol", 25.0)]
    eta_ratio = ethanol_25["viscosity_mpas"] / water_25["viscosity_mpas"]
    q_ratio = (water_25["q_nm_inv"] / ethanol_25["q_nm_inv"]) ** 2

    return {
        # ---- the base case (section 3)
        "base_tau_ms": f"{base['tau_c_ms']:.4f}",
        "base_z_nm": f"{base['z_avg_nm']:.2f}",
        "base_pdi": f"{base['pdi']:.4f}",
        "base_kcps": f"{base['count_rate_kcps']:.1f}",
        "base_number_mean_nm": f"{base['number_mean_nm']:.2f}",
        "base_intensity_mean_nm": f"{base['intensity_mean_nm']:.2f}",
        "base_q_nm_inv": f"{base['q_nm_inv']:.5f}",
        "base_diffusion_um2_s": f"{base['diffusion_m2_s'] * 1e12:.3f}",
        # ---- the size sweep (section 5.1)
        "size10_tau_ms": f"{size[10.0]['tau_c_ms']:.4f}",
        "size500_tau_ms": f"{size[500.0]['tau_c_ms']:.4f}",
        "size10_z_nm": f"{size[10.0]['z_avg_nm']:.2f}",
        "size500_z_nm": f"{size[500.0]['z_avg_nm']:.2f}",
        "size10_diffusion_um2_s": f"{size[10.0]['diffusion_m2_s'] * 1e12:.3f}",
        "size500_diffusion_um2_s": f"{size[500.0]['diffusion_m2_s'] * 1e12:.3f}",
        "size_tau_ratio": f"{size[500.0]['tau_c_ms'] / size[10.0]['tau_c_ms']:.1f}",
        "size_z_error_small": f"{size[10.0]['z_error_pct']:.2f}",
        "size_z_error_large": f"{size[500.0]['z_error_pct']:+.2f}",
        "size_recovered_100_nm": f"{size[100.0]['recovered_i_nm']:.0f}",
        "size_recovered_500_nm": f"{size[500.0]['recovered_i_nm']:.0f}",
        # ---- polydispersity (section 5.2)
        "pdi_sigma_002": f"{pdi[0.02]['pdi']:.4f}",
        "pdi_sigma_010": f"{pdi[0.10]['pdi']:.4f}",
        "pdi_sigma_020": f"{pdi[0.20]['pdi']:.4f}",
        "pdi_sigma_030": f"{pdi[0.30]['pdi']:.4f}",
        "width_from_pdi_030": f"{(pdi[0.30]['pdi'] / 2.0) ** 0.5:.3f}",
        "intensity_mean_sigma_030": f"{pdi[0.30]['intensity_mean_nm']:.1f}",
        "z_avg_sigma_030": f"{pdi[0.30]['z_avg_nm']:.2f}",
        # ---- aggregation (section 5.3)
        "agg_pdi_000": f"{agg[0.0]['pdi']:.4f}",
        "agg_pdi_010": f"{agg[0.10]['pdi']:.4f}",
        "agg_pdi_030": f"{agg[0.30]['pdi']:.4f}",
        "agg_z_030": f"{agg[0.30]['z_avg_nm']:.2f}",
        "agg_intensity_mean_030": f"{agg[0.30]['intensity_mean_nm']:.1f}",
        "agg_cluster_nm": f"{agg[0.30]['aggregate_diameter_nm']:.0f}",
        "agg_share_030": f"{1.0 - agg[0.30]['monomer_intensity_frac']:.3f}",
        "agg_exact_pdi_010": f"{agg[0.10]['pdi_exact']:.4f}",
        # ---- solvent and temperature (section 5.4)
        "eta_water_25": f"{water_25['viscosity_mpas']:.3f}",
        "eta_ethanol_25": f"{ethanol_25['viscosity_mpas']:.3f}",
        "eta_ratio": f"{eta_ratio:.3f}",
        "tau_water_10": f"{solvent[('water', 10.0)]['tau_c_ms']:.4f}",
        "tau_water_55": f"{solvent[('water', 55.0)]['tau_c_ms']:.4f}",
        "tau_temp_ratio": f"{solvent[('water', 10.0)]['tau_c_ms'] / solvent[('water', 55.0)]['tau_c_ms']:.2f}",
        "tau_ethanol_25": f"{ethanol_25['tau_c_ms']:.4f}",
        "solvent_tau_ratio": f"{ethanol_25['tau_c_ms'] / water_25['tau_c_ms']:.3f}",
        "q_water_25": f"{water_25['q_nm_inv']:.5f}",
        "q_ethanol_25": f"{ethanol_25['q_nm_inv']:.5f}",
        "solvent_q_factor": f"{q_ratio:.3f}",
        "z_water_10": f"{solvent[('water', 10.0)]['z_avg_nm']:.2f}",
        "z_water_55": f"{solvent[('water', 55.0)]['z_avg_nm']:.2f}",
        # ---- refractive index (section 5.5)
        "contrast_np_140": f"{ri[1.40]['contrast']:.5f}",
        "contrast_np_159": f"{ri[1.59]['contrast']:.5f}",
        "contrast_np_200": f"{ri[2.00]['contrast']:.5f}",
        "kcps_np_134": f"{ri[1.34]['count_rate_kcps']:.1f}",
        "kcps_np_140": f"{ri[1.40]['count_rate_kcps']:.1f}",
        "kcps_np_159": f"{ri[1.59]['count_rate_kcps']:.1f}",
        "kcps_np_200": f"{ri[2.00]['count_rate_kcps']:.1f}",
        # ---- detector angle (section 5.6)
        "q_173": f"{angle[173.0]['q_nm_inv']:.5f}",
        "q_178": f"{angle[178.0]['q_nm_inv']:.5f}",
        "angle_scale_178": f"{abs(angle[178.0]['size_scale_rel_pct']):.3f}",
        "angle_scale_90": f"{abs(angle[90.0]['size_scale_rel_pct']):.1f}",
        # ---- inversion and noise (section 6)
        "inv_i_error_100_noiseless": f"{size[100.0]['recovered_i_error_pct']:.1f}",
        "inv_i_error_100_noisy": f"{noisy[100.0]['i_error_pct']:.1f}",
        "inv_noisy_min_error": f"{min(abs(e['i_error_pct']) for e in noisy.values()):.1f}",
        "inv_residual_noisy": f"{noisy[100.0]['recovered_residual']:.4f}",
        "pdi_noiseless": f"{noise[0.0]['pdi_mean']:.4f}",
        "pdi_noise_1pct_mean": f"{noise[0.010]['pdi_mean']:.4f}",
        "pdi_noise_1pct_min": f"{noise[0.010]['pdi_min']:.4f}",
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
    size_120 = _curve("size120")
    agg_00 = _curve("agg00")
    agg_25 = _curve("agg25")
    numbers = dict(figure_numbers())
    numbers.update({
        "shift_q_nm_inv": f"{size_20.outputs.q_nm_inv:.5f}",
        "shift_beta": f"{float(size_20.case['intercept_beta']):.2f}",
        "shift_z_ratio_120_20": f"{size_120.z_avg_nm / size_20.z_avg_nm:.2f}",
        "shift_z_ratio_agg": f"{agg_25.z_avg_nm / agg_00.z_avg_nm:.2f}",
        "shift_pdi_ratio_agg": f"{agg_25.pdi / agg_00.pdi:.1f}",
        "shift_z_agg25_nm": f"{agg_25.z_avg_nm:.2f}",
        "shift_z_agg00_nm": f"{agg_00.z_avg_nm:.2f}",
        "shift_pdi_agg25": f"{agg_25.pdi:.3f}",
        "shift_pdi_agg00": f"{agg_00.pdi:.3f}",
    })
    for curve in _shift_curves():
        numbers[f"shift_{curve.key}_tau_c_us"] = f"{curve.tau_c_s * 1e6:.1f}"
        numbers[f"shift_{curve.key}_z_nm"] = f"{curve.z_avg_nm:.1f}"
        numbers[f"shift_{curve.key}_clusters"] = (
            f"{1.0 - float(curve.outputs.distribution.monomer_intensity_frac):.3f}")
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
