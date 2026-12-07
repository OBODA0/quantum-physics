"""Figure 6: the correlation shifts to the right, and by how much.

    uv run python -m report.shift_figure

Two panels on one set of axes. (a) fixes the liquid, angle, wavelength and q and moves the
primary diameter over 20, 50 and 120 nm with no clusters; (b) fixes d0 = 50 nm and switches
25 % of the scattered intensity into clusters. Both panels use the same correlated lag axis,
so a curve that decays later is a curve drawn further to the right.

Every printed number comes from ``report/numbers_source.py``: the plot is drawn from
``shift_curves()`` and the printed block is ``shift_table()``, which is also embedded in the
PNG's ``ShiftNumbers`` text chunk so ``report/check_numbers.py`` can read it back and refuse a
stale figure. Nothing in this module formats a measured value itself.

Style follows ``report/make_figures.py`` (same palette, grid and font sizes).
"""

from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from PIL import Image

from .numbers_source import shift_curves, shift_table

HERE = pathlib.Path(__file__).resolve().parent
FIG = HERE / "figures"
FIGURE_PATH = FIG / "fig_shift.png"

INK = "#1f2937"
GRID = dict(alpha=0.28, lw=0.6)
SIZE_COLOURS = {"size20": "#0ea5e9", "size50": "#16a34a", "size120": "#dc2626"}
ALPHA_COLOURS = {"agg00": "#0ea5e9", "agg25": "#dc2626"}

plt.rcParams.update({
    "font.size": 9,
    "axes.titlesize": 9.0,
    "axes.labelsize": 9,
    "legend.fontsize": 6.6,
    "figure.dpi": 200,
    "savefig.dpi": 200,
    "axes.edgecolor": "#4b5563",
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def draw() -> pathlib.Path:
    """Draw Figure 6, embed the printed block, and return the PNG path."""
    curves = {curve.key: curve for curve in shift_curves()}
    fig, (ax_size, ax_agg) = plt.subplots(1, 2, figsize=(9.4, 3.9), sharey=True)

    for key, ax, colours in (("size", ax_size, SIZE_COLOURS),
                             ("agg", ax_agg, ALPHA_COLOURS)):
        for curve_key, colour in colours.items():
            curve = curves[curve_key]
            tau_us = curve.outputs.autocorrelation.tau_s * 1e6
            y = curve.outputs.autocorrelation.g2_minus_1
            target = float(curve.case["intercept_beta"]) / 2.0
            ax.semilogx(tau_us, y, color=colour, lw=1.6,
                        label=f"{curve.label}, $\\tau_{{1/2}}$ = "
                              f"{curve.tau_half_us_text} $\\mu$s\n"
                              f"$\\bar\\Gamma$ {curve.gamma_k}, $D_z$ "
                              f"{curve.diffusion_text}, PDI {curve.pdi_text}")
            ax.vlines(curve.tau_half_s * 1e6, 0.0, target, color=colour, ls=":", lw=1.1)
            ax.plot([curve.tau_half_s * 1e6], [target], "o", color=colour, ms=4.2)

    for ax in (ax_size, ax_agg):
        ax.set_xlim(0.15, 3000.0)
        ax.set_ylim(-0.03, 0.92)
    ax_size.set_xlabel("lag time $\\tau$ ($\\mu$s)")
    ax_size.set_ylabel("$g_2(\\tau)-1$")
    ax_size.set_title("(a) same q, no clusters: larger particles decay later", fontsize=8.8)
    ax_size.grid(True, which="both", **GRID)
    ax_size.legend(loc="lower left", framealpha=0.92, borderpad=0.5, labelspacing=0.6)

    ax_agg.set_xlabel("lag time $\\tau$ ($\\mu$s)")
    ax_agg.set_title("(b) at $d_0$ = 50 nm: clusters add a slow mode", fontsize=8.8)
    ax_agg.grid(True, which="both", **GRID)
    ax_agg.legend(loc="lower left", framealpha=0.92, borderpad=0.5, labelspacing=0.6)

    case = curves["size20"].case
    q_nm_inv = curves["size20"].outputs.q_nm_inv
    footnote = (f"{case['solvent']}, {case['temperature_c']:.0f} \u00b0C, "
                f"{case['angle_deg']:.0f}\u00b0, $\\lambda_0$ = {case['wavelength_nm']:.1f} nm, "
                f"q = {q_nm_inv:.5f} nm$^{{-1}}$, "
                f"$\\beta$ = {float(case['intercept_beta']):.2f}. "
                f"Legend rows: $\\bar\\Gamma$ in 10$^3$ s$^{{-1}}$, $D_z$ in "
                f"$\\mu$m$^2$ s$^{{-1}}$; dotted line and dot mark "
                f"$g_2-1$ = $\\beta/2$.")
    fig.text(0.5, -0.02, footnote, ha="center", va="top", fontsize=6.4, color="#4b5563")
    fig.tight_layout()

    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE_PATH, bbox_inches="tight", facecolor="white",
                metadata={"ShiftNumbers": "\n".join(shift_table())})
    plt.close(fig)
    return FIGURE_PATH


def printed_block(path: pathlib.Path | None = None) -> str:
    """The block the PNG carries, read back from its text chunk (empty when absent)."""
    return Image.open(path or FIGURE_PATH).text.get("ShiftNumbers", "")


def main() -> int:
    path = draw()
    print(f"wrote {path}")
    print()
    print("curve        Gamma/1e3 s^-1  D_z/um2 s^-1    PDI  tau_half/us")
    for curve in shift_curves():
        print(f"{curve.key:<12}{curve.gamma_k:>15}{curve.diffusion_text:>14}"
              f"{curve.pdi_text:>7}{curve.tau_half_us_text:>13}"
              f"   z_avg {curve.z_avg_nm:6.2f} nm   tau_c {curve.tau_c_s * 1e6:7.1f} us"
              f"   clusters {1.0 - curve.outputs.distribution.monomer_intensity_frac:.3f}")
    print()
    print("\n".join(shift_table()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
