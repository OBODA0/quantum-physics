#!/usr/bin/env python3
"""Compute the per-tube UV-Vis and PL numbers for Project I (issue #10).

Run from the repository root with no arguments:

    python3 project-carbon-dots/tools/analyse.py

Reads only project-carbon-dots/data/2026-12-10-uv-vis-pl/ (the five UV-Vis
exports, mert.csv and nothing else) and writes
project-carbon-dots/figures/numbers.csv. Standard library only.

n = 1 per sample. One UV-Vis scan and one PL scan per tube; there are no
replicates, so no mean and no standard deviation are computed or reported.

Sample-to-file map (from data/2026-12-10-uv-vis-pl/log.md and the project
record for on-times): C0 = co_ref.csv / PL "co ref", 93 s, no ammonia;
A = a56.csv / PL "a96", 56 s; B = b75.csv / PL "b75", 75 s;
C = c93.csv / PL "c93", 93 s; D = d122.csv / PL "d122", 122 s.
(The PL column for A is labelled "a96" in the export; the log records that the
TA saved the 56 s run under that name.)

Conventions
-----------
UV-Vis (GENESYS 10S export, 300-800 nm at 1 nm):
  * A300, A350, A400, A800 are the exact measured samples on the 1 nm grid;
    no interpolation is needed because 350 nm is a grid point in all five
    files.
  * lam_abs_max_nm is the wavelength of the maximum absorbance over the full
    recorded range 300-800 nm, first sample in case of a tie. No smoothing
    and no blank subtraction (no blank exists in the exports).

PL (Cary Eclipse export, Ex 350 nm, emission 360-700 nm, non-uniform
instrument grid near 1 nm):
  * Baseline: a constant PMT offset estimated as the mean intensity of the
    last 50 nm of the scan (wavelength >= 650 nm) for each spectrum, and
    subtracted from every sample of that spectrum.
  * Smoothing: 5-point moving average in sample index (about +/-2 nm with the
    ~1.07 nm instrument spacing), centred, averaging the available points at
    the two ends.
  * Peak: the maximum of the smoothed, baseline-subtracted spectrum over the
    full 360-700 nm range. pl_peak_nm is the wavelength of that grid sample
    (no sub-nm parabolic fit); pl_peak_int is the smoothed, baseline-
    subtracted intensity at that sample in a.u.
  * FWHM: half of pl_peak_int (half-maximum level on the baseline-subtracted
    spectrum). Each side is found by scanning outward from the peak to the
    first adjacent pair that straddles the half level, and the crossing
    wavelength is linearly interpolated between those two grid samples. The
    FWHM is right crossing minus left crossing.
  * ratio_peak_over_A350 = pl_peak_int / A350 (unrounded values, then
    rounded for output).

Output rounding: absorbance 4 decimals, wavelengths 2 decimals, FWHM and
ratio 1 decimal, peak intensity 2 decimals. DLS numbers are not in this table:
they are transcribed in data/2026-12-12-dls/log.md, and this script's input
scope is the UV-Vis/PL session.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
DATA = PROJECT / "data" / "2026-12-10-uv-vis-pl"
OUT = PROJECT / "figures" / "numbers.csv"

# Order is the ticket's: C0, A, B, C, D.
SAMPLES = [
    ("C0", 93, "co_ref.csv", "co ref"),
    ("A", 56, "a56.csv", "a96"),
    ("B", 75, "b75.csv", "b75"),
    ("C", 93, "c93.csv", "c93"),
    ("D", 122, "d122.csv", "d122"),
]

PL_BASELINE_FROM_NM = 650.0
PL_SMOOTH_WINDOW = 5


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
        except ValueError:
            break  # parameter block starts after the numeric scan rows
        try:
            values = [float(row[i + 1]) for i in range(len(labels))]
        except ValueError:
            break
        xs.append(nm)
        for name, value in zip(labels, values):
            series[name].append(value)
    if not xs:
        raise ValueError(f"no PL rows in {path}")
    return xs, series


def baseline_constant(xs: list[float], ys: list[float], from_nm: float) -> float:
    tail = [y for x, y in zip(xs, ys) if x >= from_nm]
    if not tail:
        raise ValueError(f"no samples at or above {from_nm} nm")
    return sum(tail) / len(tail)


def smooth_boxcar(ys: list[float], window: int) -> list[float]:
    half = window // 2
    out: list[float] = []
    for i in range(len(ys)):
        lo = max(0, i - half)
        hi = min(len(ys), i + half + 1)
        segment = ys[lo:hi]
        out.append(sum(segment) / len(segment))
    return out


def interpolated_crossing(
    xs: list[float], ys: list[float], level: float, peak_index: int, direction: int
) -> float:
    """Linear interpolation of the half-level crossing, scanning outward."""
    i = peak_index
    while 0 <= i + direction < len(xs):
        j = i + direction
        if ys[i] >= level > ys[j]:
            # crossing between i and j
            frac = (ys[i] - level) / (ys[i] - ys[j])
            return xs[i] + frac * (xs[j] - xs[i])
        i = j
    raise ValueError("half-maximum crossing not found on one side of the peak")


def pl_numbers(xs: list[float], ys: list[float]) -> tuple[float, float, float]:
    """Return (peak_nm, peak_int, fwhm_nm) under the stated conventions."""
    base = baseline_constant(xs, ys, PL_BASELINE_FROM_NM)
    corrected = [y - base for y in ys]
    smoothed = smooth_boxcar(corrected, PL_SMOOTH_WINDOW)
    peak_index = max(range(len(xs)), key=lambda i: smoothed[i])
    peak_nm = xs[peak_index]
    peak_int = smoothed[peak_index]
    if peak_int <= 0:
        raise ValueError("non-positive peak intensity after baseline subtraction")
    half = peak_int / 2.0
    left = interpolated_crossing(xs, smoothed, half, peak_index, -1)
    right = interpolated_crossing(xs, smoothed, half, peak_index, +1)
    return peak_nm, peak_int, right - left


def uvvis_at(data: list[tuple[float, float]], target: float) -> float:
    for nm, absorbance in data:
        if math.isclose(nm, target, abs_tol=1e-9):
            return absorbance
    raise ValueError(f"{target} nm is not a grid point in the UV-Vis export")


def main() -> int:
    pl_xs, pl_series = read_pl(DATA / "mert.csv")
    rows: list[dict[str, object]] = []
    for sample, on_time, uvvis_file, pl_label in SAMPLES:
        uvvis = read_uvvis(DATA / uvvis_file)
        max_nm, max_a = max(uvvis, key=lambda pair: pair[1])  # first on tie
        a300 = uvvis_at(uvvis, 300.0)
        a350 = uvvis_at(uvvis, 350.0)
        a400 = uvvis_at(uvvis, 400.0)
        a800 = uvvis_at(uvvis, 800.0)
        if pl_label not in pl_series:
            raise KeyError(f"PL column {pl_label!r} not found in mert.csv")
        peak_nm, peak_int, fwhm = pl_numbers(pl_xs, pl_series[pl_label])
        rows.append(
            {
                "sample": sample,
                "on_time_s": on_time,
                "A300": f"{a300:.4f}",
                "A350": f"{a350:.4f}",
                "A400": f"{a400:.4f}",
                "A800": f"{a800:.4f}",
                "lam_abs_max_nm": f"{max_nm:.1f}",
                "pl_peak_nm": f"{peak_nm:.2f}",
                "pl_fwhm_nm": f"{fwhm:.1f}",
                "pl_peak_int": f"{peak_int:.2f}",
                "ratio_peak_over_A350": f"{peak_int / a350:.1f}",
            }
        )

    fields = [
        "sample",
        "on_time_s",
        "A300",
        "A350",
        "A400",
        "A800",
        "lam_abs_max_nm",
        "pl_peak_nm",
        "pl_fwhm_nm",
        "pl_peak_int",
        "ratio_peak_over_A350",
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {OUT.relative_to(PROJECT.parent)} ({len(rows)} samples, n=1 each)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
