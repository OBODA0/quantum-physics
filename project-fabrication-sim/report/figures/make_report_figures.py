"""Build the report versions of the study figures at IEEE column width.

Inputs are the committed study data files, not terminal output:

    ../figures/oxidation_sweep.csv
    ../figures/diffusion_profiles.csv
    ../figures/diffusion_sweep.csv

Outputs, written into this directory:

    fig_oxidation.png / .pdf
    fig_diffusion_profiles.png / .pdf
    fig_diffusion_junction.png / .pdf
    captions.md

Run from project-fabrication-sim/:

    uv run python report/figures/make_report_figures.py

The study scripts figures/make_oxidation.py and figures/make_diffusion.py
produce the CSV inputs. No image is edited by hand; change this script to
change a report figure.
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
STUDY_FIGURES = PROJECT / "figures"

OXIDATION_CSV = STUDY_FIGURES / "oxidation_sweep.csv"
PROFILES_CSV = STUDY_FIGURES / "diffusion_profiles.csv"
SWEEP_CSV = STUDY_FIGURES / "diffusion_sweep.csv"

FIG_WIDTH_IN = 3.5
DPI = 300

plt.rcParams.update(
    {
        "font.size": 8,
        "axes.titlesize": 8,
        "axes.labelsize": 8,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "legend.fontsize": 6.5,
        "axes.linewidth": 0.7,
        "lines.linewidth": 1.2,
    }
)

COLOR = {"dry": "#1f5fa8", "wet": "#b23a2f", "B": "#1f5fa8", "P": "#b23a2f", "As": "#2f7d32"}
ORIENT_STYLE = {"100": "-", "111": "--"}
ORIENT_MARKER = {"100": "o", "111": "^"}
SPECIES_MARKER = {"B": "o", "P": "s", "As": "^"}
AMBIENT_LABEL = {"dry": "dry O$_2$", "wet": "wet H$_2$O"}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def save_figure(fig, stem: str) -> None:
    fig.savefig(HERE / f"{stem}.png", dpi=DPI, bbox_inches="tight")
    fig.savefig(
        HERE / f"{stem}.pdf",
        bbox_inches="tight",
        metadata={"CreationDate": None, "ModDate": None},
    )
    plt.close(fig)


def build_oxidation_figure() -> None:
    rows = read_csv(OXIDATION_CSV)
    fig, (ax_thick, ax_time) = plt.subplots(2, 1, figsize=(FIG_WIDTH_IN, 4.6))

    for ambient in ("dry", "wet"):
        for orientation in ("100", "111"):
            series = sorted(
                (
                    row
                    for row in rows
                    if row["ambient"] == ambient
                    and row["orientation"] == orientation
                    and row["rate_model"] == "arrhenius"
                ),
                key=lambda row: float(row["temperature_c"]),
            )
            temps = [float(row["temperature_c"]) for row in series]
            thick = [float(row["thickness_after_1h_nm"]) for row in series]
            times = [float(row["time_to_target_h"]) for row in series]
            style = dict(
                color=COLOR[ambient],
                linestyle=ORIENT_STYLE[orientation],
                label=f"{AMBIENT_LABEL[ambient]}, ({orientation})",
            )
            ax_thick.plot(temps, thick, **style)
            ax_time.plot(temps, times, **style)

            table_rows = sorted(
                (
                    row
                    for row in rows
                    if row["ambient"] == ambient
                    and row["orientation"] == orientation
                    and row["rate_model"] == "table"
                ),
                key=lambda row: float(row["temperature_c"]),
            )
            t_table = [float(row["temperature_c"]) for row in table_rows]
            for axis, field in (
                (ax_thick, "thickness_after_1h_nm"),
                (ax_time, "time_to_target_h"),
            ):
                axis.plot(
                    t_table,
                    [float(row[field]) for row in table_rows],
                    linestyle="none",
                    marker=ORIENT_MARKER[orientation],
                    markersize=4.0,
                    markerfacecolor="white",
                    markeredgecolor=COLOR[ambient],
                    markeredgewidth=1.0,
                )

    ax_thick.set_title("(a) Oxide thickness after 1 h")
    ax_thick.set_xlabel("Temperature (°C)")
    ax_thick.set_ylabel("Oxide thickness (nm)")
    ax_thick.set_yscale("log")
    ax_thick.set_xlim(890.0, 1210.0)
    ax_thick.margins(y=0.12)
    ax_thick.grid(True, which="both", color="#dddddd", linewidth=0.5)

    ax_time.set_title("(b) Time to target, dry 100 nm and wet 500 nm")
    ax_time.set_xlabel("Temperature (°C)")
    ax_time.set_ylabel("Time to target (h)")
    ax_time.set_yscale("log")
    ax_time.set_xlim(890.0, 1210.0)
    ax_time.margins(y=0.15)
    ax_time.grid(True, which="both", color="#dddddd", linewidth=0.5)
    for axis in (ax_thick, ax_time):
        axis.tick_params(length=2.5)

    marker_handles = [
        Line2D(
            [],
            [],
            linestyle="none",
            marker=ORIENT_MARKER[orientation],
            markersize=4,
            markerfacecolor="white",
            markeredgecolor="#555555",
            markeredgewidth=1.0,
            label=f"table, ({orientation})",
        )
        for orientation in ("100", "111")
    ]
    line_handles, line_labels = ax_thick.get_legend_handles_labels()
    fig.legend(
        handles=line_handles + marker_handles,
        labels=line_labels + [handle.get_label() for handle in marker_handles],
        loc="lower center",
        bbox_to_anchor=(0.5, -0.02),
        ncol=3,
        fontsize=6.2,
        frameon=False,
        columnspacing=0.8,
        handlelength=1.6,
    )
    fig.tight_layout(rect=(0.0, 0.15, 1.0, 1.0))
    save_figure(fig, "fig_oxidation")


def build_profiles_figure() -> None:
    rows = read_csv(PROFILES_CSV)
    sweep_rows = read_csv(SWEEP_CSV)
    deck = next(row for row in sweep_rows if row["case"] == "deck05_handcheck")

    def series(case: str, step: str, species: str | None = None) -> list[dict[str, str]]:
        selected = [
            row
            for row in rows
            if row["case"] == case
            and row["step"] == step
            and (species is None or row["species"] == species)
        ]
        return sorted(selected, key=lambda row: float(row["x_nm"]))

    fig, (ax_example, ax_sweep) = plt.subplots(2, 1, figsize=(FIG_WIDTH_IN, 5.0))

    predep = series("deck05_example", "predep_erfc")
    drivein = series("deck05_example", "drivein_gaussian")
    ax_example.plot(
        [float(row["x_nm"]) for row in predep],
        [float(row["concentration_cm3"]) for row in predep],
        color=COLOR["B"],
        label="erfc predep (a)",
    )
    ax_example.plot(
        [float(row["x_nm"]) for row in drivein],
        [float(row["concentration_cm3"]) for row in drivein],
        color=COLOR["P"],
        label="Gaussian drive-in (a)",
    )
    c_b_deck = float(deck["background_C_B_cm3"])
    ax_example.axhline(c_b_deck, color="#555555", linestyle="--", linewidth=0.8)
    ax_example.text(
        1.5,
        c_b_deck * 2.0,
        "C$_B$ = 1e16 cm$^{-3}$",
        fontsize=6.0,
        color="#333333",
        ha="left",
        bbox=dict(facecolor="white", edgecolor="none", pad=0.8, alpha=0.85),
    )
    ax_example.plot(
        float(deck["predep_xj_nm"]),
        c_b_deck,
        linestyle="none",
        marker="o",
        markersize=5,
        markerfacecolor="white",
        markeredgecolor=COLOR["B"],
        markeredgewidth=1.0,
    )
    ax_example.plot(
        float(deck["drivein_xj_nm"]),
        c_b_deck,
        linestyle="none",
        marker="s",
        markersize=5,
        markerfacecolor="white",
        markeredgecolor=COLOR["P"],
        markeredgewidth=1.0,
    )
    ax_example.set_title("(a) Deck 05 boron example, C$_B$ = 1e16 cm$^{-3}$")
    ax_example.set_xlabel("Depth x (nm)")
    ax_example.set_ylabel("Concentration C (cm$^{-3}$)")
    ax_example.set_xscale("log")
    ax_example.set_yscale("log")
    ax_example.set_xlim(1.0, 1.0e4)
    ax_example.set_ylim(1.0e13, 1.0e21)
    ax_example.grid(True, which="both", color="#dddddd", linewidth=0.5)
    # Legend is shared below both panels.

    for species in ("B", "P", "As"):
        sw = series("sweep_recipe", "drivein_gaussian", species)
        first = sw[0]
        ax_sweep.plot(
            [float(row["x_nm"]) for row in sw],
            [float(row["concentration_cm3"]) for row in sw],
            color=COLOR[species],
            label=f"{species}, {float(first['temperature_c']):g} °C (b)",
        )

    for c_b in (1.0e15, 1.0e16, 1.0e17):
        ax_sweep.axhline(c_b, color="#555555", linestyle=":", linewidth=0.8)
        ax_sweep.text(
            1.2,
            c_b * 1.35,
            f"C$_B$ = {c_b:.0e}",
            fontsize=6.0,
            color="#333333",
            ha="left",
            bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.85),
        )
    ax_sweep.set_title("(b) Species drive-in profiles and C$_B$ levels")
    ax_sweep.set_xlabel("Depth x (nm)")
    ax_sweep.set_ylabel("Concentration C (cm$^{-3}$)")
    ax_sweep.set_xscale("log")
    ax_sweep.set_yscale("log")
    ax_sweep.set_xlim(1.0, 1.0e4)
    ax_sweep.set_ylim(1.0e13, 1.0e21)
    ax_sweep.grid(True, which="both", color="#dddddd", linewidth=0.5)
    for axis in (ax_example, ax_sweep):
        axis.tick_params(length=2.5)
    handles1, labels1 = ax_example.get_legend_handles_labels()
    handles2, labels2 = ax_sweep.get_legend_handles_labels()
    fig.legend(
        handles1 + handles2,
        labels1 + labels2,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.01),
        ncol=3,
        fontsize=6.0,
        frameon=False,
        columnspacing=0.8,
        handlelength=1.6,
    )
    fig.tight_layout(rect=(0.0, 0.11, 1.0, 1.0))
    save_figure(fig, "fig_diffusion_profiles")


def build_junction_figure() -> None:
    rows = read_csv(SWEEP_CSV)
    sweep_rows = [row for row in rows if row["case"] == "sweep"]
    deck = next(row for row in rows if row["case"] == "deck05_handcheck")

    fig, (ax_pre, ax_drive) = plt.subplots(2, 1, figsize=(FIG_WIDTH_IN, 4.8))
    for species in ("B", "P", "As"):
        series = sorted(
            (row for row in sweep_rows if row["species"] == species),
            key=lambda row: float(row["background_C_B_cm3"]),
        )
        c_b = [float(row["background_C_B_cm3"]) for row in series]
        common = dict(
            color=COLOR[species],
            marker=SPECIES_MARKER[species],
            markersize=3.2,
            label=species,
        )
        ax_pre.plot(c_b, [float(row["predep_xj_nm"]) for row in series], **common)
        ax_drive.plot(c_b, [float(row["drivein_xj_um"]) for row in series], **common)

    deck_c_b = float(deck["background_C_B_cm3"])
    marker_style = dict(
        linestyle="none",
        marker="*",
        markersize=8,
        markerfacecolor="white",
        markeredgecolor="#333333",
        markeredgewidth=1.0,
        label="Deck 05 hand check, C$_s$ = 1.3e20 cm$^{-3}$",
    )
    ax_pre.plot(deck_c_b, float(deck["predep_xj_nm"]), **marker_style)
    ax_drive.plot(deck_c_b, float(deck["drivein_xj_um"]), **marker_style)

    ax_pre.set_title("(a) Predeposition junction depth")
    ax_pre.set_xlabel("Background concentration C$_B$ (cm$^{-3}$)")
    ax_pre.set_ylabel("Junction depth x$_j$ (nm)")
    ax_pre.set_xscale("log")
    ax_pre.set_yscale("log")
    ax_pre.grid(True, which="both", color="#dddddd", linewidth=0.5)

    ax_drive.set_title("(b) Drive-in junction depth")
    ax_drive.set_xlabel("Background concentration C$_B$ (cm$^{-3}$)")
    ax_drive.set_ylabel("Junction depth x$_j$ ($\\mu$m)")
    ax_drive.set_xscale("log")
    ax_drive.set_yscale("log")
    ax_drive.grid(True, which="both", color="#dddddd", linewidth=0.5)
    for axis in (ax_pre, ax_drive):
        axis.tick_params(length=2.5)
    handles, labels = ax_pre.get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.01),
        ncol=2,
        fontsize=6.2,
        frameon=False,
        columnspacing=1.0,
    )
    fig.tight_layout(rect=(0.0, 0.11, 1.0, 1.0))
    save_figure(fig, "fig_diffusion_junction")


CAPTIONS = """# Report figure captions

All three report figures are generated by
`project-fabrication-sim/report/figures/make_report_figures.py` at 3.5 in
width and 300 dpi for the IEEE two-column page. The script reads the study
data files and no image is edited by hand.

## Fig. 1. Silicon thermal oxidation sweep, 900 to 1200 °C

Panel (a) gives the oxide thickness after 1 h and panel (b) gives the time to
reach 100 nm in dry O₂ or 500 nm in wet H₂O. Lines use the Arrhenius rate
model over 900 to 1200 °C in 25 °C steps for dry O₂ and wet H₂O on (100) and
(111) silicon at 1 atm. Open markers are the D04 s13 Table 1 and Table 2 rate
rows at 920, 1000, 1100 and 1200 °C. Generated by
`project-fabrication-sim/report/figures/make_report_figures.py` from
`project-fabrication-sim/figures/oxidation_sweep.csv`; the data file is
written by `project-fabrication-sim/figures/make_oxidation.py`.

## Fig. 2. Two-step dopant diffusion profiles

Panel (a) shows the Deck 05 boron example at C_B = 1e16 cm⁻³: predeposition at
900 °C for 600 s with C_s = 1.3e20 cm⁻³ followed by drive-in at 1100 °C for
3600 s with the inherited dose Q, with open markers at the junction. Panel (b)
shows the Gaussian drive-in profiles for the B, P and As sweep recipes against
C_B levels of 1e15, 1e16 and 1e17 cm⁻³. The recipes are predeposition at
900 °C for 600 s with C_s = 1.20e20 cm⁻³ for B, 900 °C for 600 s with
C_s = 7.00e20 cm⁻³ for P, and 1100 °C for 600 s with C_s = 2.00e21 cm⁻³ for
As, each followed by drive-in at 1100 °C for 3600 s for B and P or 1200 °C for
3600 s for As. Both panels use logarithmic axes. Generated by
`project-fabrication-sim/report/figures/make_report_figures.py` from
`project-fabrication-sim/figures/diffusion_profiles.csv`; the data file is
written by `project-fabrication-sim/figures/make_diffusion.py`.

## Fig. 3. Junction depth against background concentration C_B

Panel (a) gives the predeposition junction depth in nm and panel (b) gives the
drive-in junction depth in µm, over ten C_B values from 1e14 to 1e17 cm⁻³ for
the B, P and As sweep recipes of Fig. 2. The open star is the Deck 05 boron
hand check at C_B = 1e16 cm⁻³ with C_s = 1.3e20 cm⁻³, stored separately from
the sweep rows. Both panels use logarithmic axes. Generated by
`project-fabrication-sim/report/figures/make_report_figures.py` from
`project-fabrication-sim/figures/diffusion_sweep.csv`; the data file is
written by `project-fabrication-sim/figures/make_diffusion.py`.
"""


def main() -> None:
    HERE.mkdir(parents=True, exist_ok=True)
    build_oxidation_figure()
    build_profiles_figure()
    build_junction_figure()
    (HERE / "captions.md").write_text(CAPTIONS, encoding="utf-8")
    print(f"wrote {HERE / 'fig_oxidation.png'} and fig_oxidation.pdf")
    print(f"wrote {HERE / 'fig_diffusion_profiles.png'} and fig_diffusion_profiles.pdf")
    print(f"wrote {HERE / 'fig_diffusion_junction.png'} and fig_diffusion_junction.pdf")
    print("wrote captions.md")


if __name__ == "__main__":
    main()
