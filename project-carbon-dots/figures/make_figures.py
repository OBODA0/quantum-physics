#!/usr/bin/env python3
"""Regenerate every Project I figure from the committed data (issue #12).

Run from the repository root with no arguments:

    python3 project-carbon-dots/figures/make_figures.py

Reads:
  * project-carbon-dots/data/2026-12-10-uv-vis-pl/  (five UV-Vis exports and
    mert.csv for PL, sample-to-file map from that folder's log.md)
  * project-carbon-dots/figures/numbers.csv          (produced by tools/analyse.py)
  * project-carbon-dots/data/2026-12-12-dls/log.md   (DLS table, parsed)

Writes, at 300 dpi PNG:
  figures/fig1_uvvis.png      UV-Vis absorbance 300-800 nm, five tubes overlayed
  figures/fig2_pl.png         PL emission 360-700 nm (Ex 350 nm), five tubes
  figures/fig3_pl_vs_time.png PL peak intensity (numbers.csv) vs on-time
  figures/fig4_dls.png        DLS Z-average (nm) vs on-time with PdI, n = 1

Conventions carried from tools/analyse.py and data/2026-12-10-uv-vis-pl/log.md:
  * Sample labels are C0 (93 s, no ammonia), A (56 s), B (75 s), C (93 s),
    D (122 s). The PL column for A is labelled "a96" in the export; the log
    records that the TA saved the 56 s run under that name.
  * The spectra in fig1 and fig2 are the exported instrument values, plotted
    as recorded: no smoothing, no baseline subtraction and no blank subtraction
    (no blank exists in the exports). The peak intensities in fig3 are the
    processed values from figures/numbers.csv (baseline mean over >= 650 nm
    subtracted, 5-point moving average, peak of the smoothed spectrum).
  * DLS values are parsed from the table in data/2026-12-12-dls/log.md; only
    B, C and D were measured, n = 1 per sample. A position confound is recorded
    in that log (c93 at 1.05 mm, b75/d122 at 4.65 mm) and is noted in fig4.

matplotlib is required (installed for the system /usr/bin/python3); figures
are written with the Agg backend, no GUI.
"""

from __future__ import annotations

import csv
import os
import re
import sys
from pathlib import Path

try:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # noqa: E402
except ModuleNotFoundError:
    # matplotlib is installed for the system interpreter on this machine, not
    # necessarily for whichever python3 is first on PATH; re-run under it once.
    system_python = "/usr/bin/python3"
    if os.path.exists(system_python) and os.path.realpath(sys.executable) != os.path.realpath(system_python):
        os.execv(system_python, [system_python, *sys.argv])
    raise

PROJECT = Path(__file__).resolve().parents[1]
UVPL_DIR = PROJECT / "data" / "2026-12-10-uv-vis-pl"
DLS_LOG = PROJECT / "data" / "2026-12-12-dls" / "log.md"
NUMBERS = PROJECT / "figures" / "numbers.csv"
OUT_DIR = PROJECT / "figures"

DPI = 300
FIGSIZE = (4.8, 3.3)

# Order is the ticket's: C0, A, B, C, D. PL column names come from the
# sample-to-file map in data/2026-12-10-uv-vis-pl/log.md.
SAMPLES = [
    # label, on_time_s, uvvis_file, pl_label, no_ammonia, colour, linestyle
    ("C0", 93, "co_ref.csv", "co ref", True, "#555555", "--"),
    ("A", 56, "a56.csv", "a96", False, "#1f77b4", "-"),
    ("B", 75, "b75.csv", "b75", False, "#ff7f0e", "-"),
    ("C", 93, "c93.csv", "c93", False, "#2ca02c", "-"),
    ("D", 122, "d122.csv", "d122", False, "#d62728", "-"),
]

SAMPLE_STYLE = {
    label: {"color": colour, "linestyle": ls, "no_ammonia": no_nh3}
    for label, _on, _uv, _pl, no_nh3, colour, ls in SAMPLES
}


def sample_legend(label: str, on_time: int) -> str:
    if label == "C0":
        return f"{label} ({on_time} s, no NH3)"
    return f"{label} ({on_time} s)"


def read_uvvis(path: Path) -> list[tuple[float, float]]:
    """Return (wavelength_nm, absorbance) rows; skip the two header lines."""
    rows = list(csv.reader(path.open(newline="", errors="replace")))
    data: list[tuple[float, float]] = []
    for row in rows:
        if len(row) < 2:
            continue
        try:
            nm = float(row[0])
            a = float(row[1])
        except ValueError:
            continue
        data.append((nm, a))
    if not data:
        raise ValueError(f"no numeric rows in {path}")
    return data


def read_pl(path: Path) -> tuple[list[float], dict[str, list[float]]]:
    """Parse the Cary Eclipse export: grid plus one intensity list per label."""
    rows = list(csv.reader(path.open(newline="", errors="replace")))
    labels = [name.strip() for name in rows[1][1:]]
    while labels and labels[-1] == "":
        labels.pop()
    xs: list[float] = []
    series: dict[str, list[float]] = {name: [] for name in labels}
    for row in rows[3:]:
        if len(row) < 1 + len(labels):
            continue
        try:
            nm = float(row[0])
            values = [float(row[i + 1]) for i in range(len(labels))]
        except ValueError:
            break  # parameter block starts after the numeric scan rows
        xs.append(nm)
        for name, value in zip(labels, values):
            series[name].append(value)
    if not xs:
        raise ValueError(f"no PL rows in {path}")
    return xs, series


def read_numbers(path: Path) -> dict[str, dict[str, float]]:
    """Load figures/numbers.csv keyed by sample label."""
    with path.open(newline="") as fh:
        rows = list(csv.DictReader(fh))
    out: dict[str, dict[str, float]] = {}
    for row in rows:
        out[row["sample"]] = {
            "on_time_s": int(row["on_time_s"]),
            "pl_peak_int": float(row["pl_peak_int"]),
        }
    missing = [label for label, *_ in SAMPLES if label not in out]
    if missing:
        raise KeyError(f"samples missing from {path.name}: {missing}")
    return out


def read_dls_log(path: Path) -> list[dict[str, object]]:
    """Parse the DLS table from data/2026-12-12-dls/log.md.

    Rows look like:
      | B = b75 | b75 CDot 1 | 645 | 2261 | 0.645 | 207.7 | 0.868 | 4.65 |
    Columns: sample, report Sample Name, Record Number, Z-average (d.nm),
    PdI, Count Rate (kcps), Intercept, Measurement Position (mm).
    """
    pattern = re.compile(
        r"^\|\s*([BCD])\s*=\s*(\S+)\s*\|[^|]*\|[^|]*\|\s*([0-9.]+)\s*\|"
        r"\s*([0-9.]+)\s*\|[^|]*\|[^|]*\|\s*([0-9.]+)\s*\|"
    )
    rows: list[dict[str, object]] = []
    for line in path.read_text(errors="replace").splitlines():
        m = pattern.match(line)
        if not m:
            continue
        rows.append(
            {
                "sample": m.group(1),
                "export_name": m.group(2),
                "z_avg_nm": float(m.group(3)),
                "pdi": float(m.group(4)),
                "position_mm": float(m.group(5)),
            }
        )
    labels = sorted(r["sample"] for r in rows)
    if labels != ["B", "C", "D"]:
        raise ValueError(f"expected DLS rows B, C, D in {path}; found {labels}")
    return rows


def save(fig: plt.Figure, name: str) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / name
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig1_uvvis() -> Path:
    fig, ax = plt.subplots(figsize=FIGSIZE)
    for label, on_time, uvvis_file, _pl, _no_nh3, colour, ls in SAMPLES:
        data = read_uvvis(UVPL_DIR / uvvis_file)
        xs = [nm for nm, _ in data]
        ys = [a for _, a in data]
        ax.plot(xs, ys, color=colour, linestyle=ls, linewidth=1.4, label=sample_legend(label, on_time))
    ax.set_xlim(300, 800)
    ax.set_xlabel("Wavelength (nm)")
    ax.set_ylabel("Absorbance")
    ax.set_ylim(bottom=0)
    ax.grid(True, alpha=0.25, linewidth=0.5)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    return save(fig, "fig1_uvvis.png")


def fig2_pl() -> Path:
    xs, series = read_pl(UVPL_DIR / "mert.csv")
    fig, ax = plt.subplots(figsize=FIGSIZE)
    for label, on_time, _uv, pl_label, _no_nh3, colour, ls in SAMPLES:
        if pl_label not in series:
            raise KeyError(f"PL column {pl_label!r} not found in mert.csv")
        ax.plot(xs, series[pl_label], color=colour, linestyle=ls, linewidth=1.4, label=sample_legend(label, on_time))
    ax.set_xlim(360, 700)
    ax.set_xlabel("Wavelength (nm)")
    ax.set_ylabel("PL intensity (a.u.)")
    ax.set_ylim(bottom=0)
    ax.grid(True, alpha=0.25, linewidth=0.5)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    return save(fig, "fig2_pl.png")


def fig3_pl_vs_time() -> Path:
    numbers = read_numbers(NUMBERS)
    # A-D in increasing on-time order.
    series = sorted(
        (label for label, *_ in SAMPLES if label != "C0"),
        key=lambda label: numbers[label]["on_time_s"],
    )
    times = [numbers[label]["on_time_s"] for label in series]
    peaks = [numbers[label]["pl_peak_int"] for label in series]

    fig, ax = plt.subplots(figsize=FIGSIZE)
    ax.plot(times, peaks, color="#333333", linewidth=1.2, zorder=1)
    for label, t, y in zip(series, times, peaks):
        style = SAMPLE_STYLE[label]
        ax.plot(
            t,
            y,
            marker="o",
            markersize=6,
            color=style["color"],
            linestyle="none",
            zorder=3,
        )
        ax.annotate(label, (t, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8)

    # Control C0: same on-time as C (93 s) but no ammonia; shown separately.
    c0 = numbers["C0"]
    ax.plot(
        c0["on_time_s"],
        c0["pl_peak_int"],
        marker="s",
        markersize=7,
        markerfacecolor="white",
        markeredgecolor=SAMPLE_STYLE["C0"]["color"],
        markeredgewidth=1.4,
        linestyle="none",
        zorder=3,
        label=sample_legend("C0", c0["on_time_s"]),
    )
    ax.annotate(
        "C0",
        (c0["on_time_s"], c0["pl_peak_int"]),
        textcoords="offset points",
        xytext=(0, -14),
        ha="center",
        fontsize=8,
        color=SAMPLE_STYLE["C0"]["color"],
    )
    ax.set_xlabel("Microwave on-time (s)")
    ax.set_ylabel("PL peak intensity (a.u.)")
    ax.set_xticks([56, 75, 93, 122])
    ax.set_xlim(45, 133)
    ax.set_ylim(0, max(peaks + [c0["pl_peak_int"]]) * 1.15)
    ax.grid(True, alpha=0.25, linewidth=0.5)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    return save(fig, "fig3_pl_vs_time.png")


def fig4_dls() -> Path:
    rows = read_dls_log(DLS_LOG)
    numbers = read_numbers(NUMBERS)
    rows = sorted(rows, key=lambda r: numbers[str(r["sample"])]["on_time_s"])

    fig, ax = plt.subplots(figsize=FIGSIZE)
    for row in rows:
        label = str(row["sample"])
        t = numbers[label]["on_time_s"]
        z = float(row["z_avg_nm"])
        pdi = float(row["pdi"])
        style = SAMPLE_STYLE[label]
        ax.plot(t, z, marker="o", markersize=6, color=style["color"], linestyle="none", zorder=3)
        ax.annotate(
            f"{label}\nPdI {pdi:.3f}",
            (t, z),
            textcoords="offset points",
            xytext=(0, 9),
            ha="center",
            fontsize=8,
        )
    times = [numbers[str(r["sample"])]["on_time_s"] for r in rows]
    zs = [float(r["z_avg_nm"]) for r in rows]
    ax.plot(times, zs, color="#333333", linewidth=1.0, linestyle="--", zorder=1)
    ax.set_xlabel("Microwave on-time (s)")
    ax.set_ylabel("Z-average (nm)")
    ax.set_xticks([75, 93, 122])
    ax.set_xlim(65, 132)
    ax.set_ylim(0, max(zs) * 1.28)
    ax.grid(True, alpha=0.25, linewidth=0.5)
    ax.text(
        0.97,
        0.03,
        "DLS, n = 1 per sample",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=7,
        color="#444444",
    )
    fig.tight_layout()
    return save(fig, "fig4_dls.png")


def main() -> int:
    written = [fig1_uvvis(), fig2_pl(), fig3_pl_vs_time(), fig4_dls()]
    for path in written:
        print(f"wrote {path.relative_to(PROJECT.parent)} ({path.stat().st_size} bytes, {DPI} dpi)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
