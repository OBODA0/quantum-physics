#!/usr/bin/env python3
"""Generate all analysis numbers, publication figures, and LaTeX tables for Project I.

UV-Vis and PL are read from the raw exports in project-carbon-dots/data/; the DLS
parameters are transcribed from the Malvern Zetasizer PDF reports in
data/2026-12-12-dls/ and held as literals in DLS_DATA below (values equal to the
report tables; the PDFs themselves are not parsed).
Outputs:
  - project-carbon-dots/figures/fig1_uvvis_pl.png
  - project-carbon-dots/figures/fig2_trends_dls.png
  - project-carbon-dots/figures/figS1_synthesis_photos.png
  - project-carbon-dots/figures/figS2_normalized_pl.png
  - project-carbon-dots/figures/figS3_dls_reports.png
  - project-carbon-dots/figures/figS4_urbach_jacobian.png
  - project-carbon-dots/paper/tables/optical_dls_summary.tex
  - project-carbon-dots/paper/tables/dls_full_table.tex
  - project-carbon-dots/paper/tables/advanced_spectroscopy.tex
  - project-carbon-dots/figures/computed_metrics.json
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pymupdf
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
UVVIS_DIR = DATA / "2026-12-10-uvvis"
PL_FILE = DATA / "2026-12-10-pl" / "mert.csv"
DLS_DIR = DATA / "2026-12-12-dls"
PHOTO_DIR = DATA / "2026-12-08-synthesis" / "photos"
FIG_DIR = ROOT / "figures"
TAB_DIR = ROOT / "paper" / "tables"

FIG_DIR.mkdir(parents=True, exist_ok=True)
TAB_DIR.mkdir(parents=True, exist_ok=True)

# Okabe-Ito colourblind-safe palette + distinct linestyles for greyscale legibility
SAMPLES = [
    {"key": "co ref", "label": "C0 (93 s, no NH$_3$)", "short": "C0", "time": 93, "doped": False,
     "uv_file": "co ref.csv", "color": "#555555", "ls": "--", "marker": "s"},
    {"key": "a96", "label": "A (56 s; file a96)", "short": "A", "time": 56, "doped": True,
     "uv_file": "mert a96.csv", "color": "#0072B2", "ls": "-", "marker": "o"},
    {"key": "b75", "label": "B (75 s)", "short": "B", "time": 75, "doped": True,
     "uv_file": "mert b75.csv", "color": "#E69F00", "ls": "-.", "marker": "^"},
    {"key": "c93", "label": "C (93 s)", "short": "C", "time": 93, "doped": True,
     "uv_file": "c93.csv", "color": "#009E73", "ls": "-", "marker": "D"},
    {"key": "d122", "label": "D (122 s)", "short": "D", "time": 122, "doped": True,
     "uv_file": "d122.csv", "color": "#D55E00", "ls": ":", "marker": "v"},
]

# DLS values verified directly from Malvern Zetasizer PDFs in data/2026-12-12-dls/
DLS_DATA = {
    "b75": {
        "record": "645 (b75 CDot 1)",
        "z_avg": 2261, "pdi": 0.645, "intercept": 0.868, "count_rate": 207.7, "pos_mm": 4.65,
        "int_p1": (981.8, 84.5, 145.7), "int_p2": (5457.0, 15.5, 259.4),
        "num_p1": (887.9, 99.5, 146.6), "num_p2": (5487.0, 0.5, 626.6),
        "vol_p1": (935.7, 45.4, 165.0), "vol_p2": (5520.0, 54.6, 613.8),
        "quality": "Refer to quality report",
    },
    "c93": {
        "record": "648 (c93 CDot 2)",
        "z_avg": 1892, "pdi": 0.137, "intercept": 0.902, "count_rate": 214.2, "pos_mm": 1.05,
        "int_p1": (1980.0, 100.0, 490.2), "int_p2": None,
        "num_p1": (1746.0, 100.0, 491.3), "num_p2": None,
        "vol_p1": (2132.0, 100.0, 591.0), "vol_p2": None,
        "quality": "Refer to quality report",
    },
    "d122": {
        "record": "650 (d122 CDot 2)",
        "z_avg": 1427, "pdi": 0.112, "intercept": 0.908, "count_rate": 192.9, "pos_mm": 4.65,
        "int_p1": (1558.0, 100.0, 211.1), "int_p2": None,
        "num_p1": (1497.0, 100.0, 253.1), "num_p2": None,
        "vol_p1": (1581.0, 100.0, 274.3), "vol_p2": None,
        "quality": "Refer to quality report",
    },
}


def load_uvvis(path: Path) -> tuple[np.ndarray, np.ndarray]:
    wl, ab = [], []
    with path.open(encoding="utf-8-sig", errors="replace") as fh:
        lines = [l.strip() for l in fh if l.strip()]
    for line in lines[2:]:
        parts = line.split(",")
        if len(parts) >= 2:
            try:
                wl.append(float(parts[0]))
                ab.append(float(parts[1]))
            except ValueError:
                pass
    return np.array(wl), np.array(ab)


def load_pl(path: Path) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    with path.open(encoding="utf-8-sig", errors="replace") as fh:
        lines = [l.strip() for l in fh]
    names = [c.strip() for c in lines[1].split(",")[1:]]
    wl = []
    cols: dict[str, list[float]] = {n: [] for n in names}
    for line in lines[3:]:
        if not line or not line[0].isdigit():
            break
        parts = line.split(",")
        wl.append(float(parts[0]))
        for i, name in enumerate(names):
            cols[name].append(float(parts[i + 1]))
    return np.array(wl), {n: np.array(v) for n, v in cols.items()}


def cie1931_2deg(lam_nm: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Piecewise Gaussian approximation to CIE 1931 2-deg color matching functions."""
    t1 = (lam_nm - 442.0) * np.where(lam_nm < 442.0, 0.0624, 0.0374)
    t2 = (lam_nm - 599.8) * np.where(lam_nm < 599.8, 0.0264, 0.0323)
    t3 = (lam_nm - 501.1) * np.where(lam_nm < 501.1, 0.0490, 0.0382)
    x = 0.362 * np.exp(-0.5 * t1 * t1) + 1.056 * np.exp(-0.5 * t2 * t2) - 0.065 * np.exp(-0.5 * t3 * t3)
    u1 = (lam_nm - 568.8) * np.where(lam_nm < 568.8, 0.0213, 0.0247)
    u2 = (lam_nm - 530.9) * np.where(lam_nm < 530.9, 0.0613, 0.0322)
    y = 0.821 * np.exp(-0.5 * u1 * u1) + 0.286 * np.exp(-0.5 * u2 * u2)
    v1 = (lam_nm - 437.0) * np.where(lam_nm < 437.0, 0.0845, 0.0278)
    v2 = (lam_nm - 459.0) * np.where(lam_nm < 459.0, 0.0385, 0.0725)
    z = 1.217 * np.exp(-0.5 * v1 * v1) + 0.681 * np.exp(-0.5 * v2 * v2)
    return x, y, z


def compute_pl_metrics(wl: np.ndarray, y: np.ndarray) -> dict[str, float]:
    imax = int(np.argmax(y))
    ymax = float(y[imax])
    wpeak = float(wl[imax])
    half = ymax / 2.0
    above = np.where(y >= half)[0]
    w_left = float(np.interp(half, [y[above[0] - 1], y[above[0]]], [wl[above[0] - 1], wl[above[0]]]))
    w_right = float(np.interp(half, [y[above[-1] + 1], y[above[-1]]], [wl[above[-1] + 1], wl[above[-1]]]))
    fwhm = w_right - w_left
    area = float(np.trapezoid(y, wl))
    # Photon energy in eV at peak: E = hc / lambda = 1239.84198 / lambda_nm
    e_peak = 1239.84198 / wpeak
    e_ex = 1239.84198 / 350.0
    stokes_nm = wpeak - 350.0
    stokes_ev = e_ex - e_peak

    # Jacobian-converted energy-space PL: I(E) = I(lambda) * lambda^2
    e_grid = 1239.84198 / wl
    i_e = y * (wl ** 2)
    imax_e = int(np.argmax(i_e))
    e_peak_jac = float(e_grid[imax_e])
    half_e = float(i_e[imax_e]) / 2.0
    above_e = np.where(i_e >= half_e)[0]
    e_hi = float(np.interp(half_e, [i_e[above_e[0] - 1], i_e[above_e[0]]], [e_grid[above_e[0] - 1], e_grid[above_e[0]]]))
    e_lo = float(np.interp(half_e, [i_e[above_e[-1] + 1], i_e[above_e[-1]]], [e_grid[above_e[-1] + 1], e_grid[above_e[-1]]]))
    fwhm_e = e_hi - e_lo

    # CIE 1931 (x, y)
    cx, cy, cz = cie1931_2deg(wl)
    X = float(np.trapezoid(y * cx, wl))
    Y = float(np.trapezoid(y * cy, wl))
    Z = float(np.trapezoid(y * cz, wl))
    cie_x = X / (X + Y + Z)
    cie_y = Y / (X + Y + Z)

    return {
        "peak_nm": wpeak,
        "e_peak_ev": e_peak,
        "e_peak_jac_ev": e_peak_jac,
        "fwhm_ev": fwhm_e,
        "cie_x": cie_x,
        "cie_y": cie_y,
        "stokes_nm": stokes_nm,
        "stokes_ev": stokes_ev,
        "imax": ymax,
        "fwhm_nm": fwhm,
        "w_left": w_left,
        "w_right": w_right,
        "area": area,
    }


def setup_mpl() -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "font.size": 8.5,
        "axes.labelsize": 9,
        "axes.titlesize": 9,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 7.5,
        "axes.linewidth": 0.8,
        "lines.linewidth": 1.5,
        "savefig.dpi": 300,
    })


def main() -> None:
    setup_mpl()
    pl_wl, pl_cols = load_pl(PL_FILE)

    metrics = {}
    uv_data = {}
    for s in SAMPLES:
        k = s["key"]
        uwl, uab = load_uvvis(UVVIS_DIR / s["uv_file"])
        uv_data[k] = (uwl, uab)
        pm = compute_pl_metrics(pl_wl, pl_cols[k])
        a300 = float(np.interp(300.0, uwl, uab))
        a330 = float(np.interp(330.0, uwl, uab))
        a350 = float(np.interp(350.0, uwl, uab))
        a400 = float(np.interp(400.0, uwl, uab))
        a_em = float(np.interp(pm["peak_nm"], uwl, uab))
        abs_frac = 1.0 - 10.0 ** (-a350)
        ife_fac = 10.0 ** ((a350 + a_em) / 2.0)

        # Urbach tail energy fit across 350-500 nm (2.48-3.54 eV)
        u_mask = (uwl >= 350.0) & (uwl <= 500.0) & (uab > 0.01)
        u_e = 1239.84198 / uwl[u_mask]
        ln_a = np.log(uab[u_mask])
        slope, intercept = np.polyfit(u_e, ln_a, 1)
        pred = slope * u_e + intercept
        u_r2 = float(1.0 - np.sum((ln_a - pred) ** 2) / np.sum((ln_a - np.mean(ln_a)) ** 2))
        eu_mev = float(1000.0 / slope)

        pm.update({
            "A300": a300,
            "A330": a330,
            "A350": a350,
            "A400": a400,
            "A_em": a_em,
            "abs_frac_350": abs_frac,
            "ife_fac": ife_fac,
            "area_per_A350": pm["area"] / a350,
            "area_per_absfrac": pm["area"] / abs_frac,
            "area_ife_per_absfrac": (pm["area"] * ife_fac) / abs_frac,
            "imax_per_A350": pm["imax"] / a350,
            "urbach_mev": eu_mev,
            "urbach_r2": u_r2,
            "urbach_slope": float(slope),
            "urbach_intercept": float(intercept),
        })
        metrics[k] = pm

    c0_eff = metrics["co ref"]["area_per_absfrac"]
    c0_eff_lin = metrics["co ref"]["area_per_A350"]
    c0_eff_ife = metrics["co ref"]["area_ife_per_absfrac"]
    for k in metrics:
        metrics[k]["rel_qy_absfrac"] = metrics[k]["area_per_absfrac"] / c0_eff
        metrics[k]["rel_qy_lin"] = metrics[k]["area_per_A350"] / c0_eff_lin
        metrics[k]["rel_qy_ife"] = metrics[k]["area_ife_per_absfrac"] / c0_eff_ife

    print("=== COMPUTED METRICS ===")
    for s in SAMPLES:
        k = s["key"]
        m = metrics[k]
        print(
            f"{k:8s} | t={s['time']:3d}s | A350={m['A350']:.4f} (1-10^-A={m['abs_frac_350']:.4f}) | "
            f"lam={m['peak_nm']:.1f} nm ({m['e_peak_ev']:.2f} eV) | FWHM={m['fwhm_nm']:.1f} nm | "
            f"Imax={m['imax']:.1f} | Area={m['area']:.0f} | RelQY(1-10^-A)={m['rel_qy_absfrac']:.2f}x | "
            f"RelQY(A)={m['rel_qy_lin']:.2f}x"
        )

    # Save JSON summary for reproducibility
    (FIG_DIR / "computed_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    # -------------------------------------------------------------------------
    # Figure 1: UV-Vis Absorbance (a) and PL Emission (b) — 2-column width (6.8 in)
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.8, 2.75))
    for s in SAMPLES:
        k = s["key"]
        uwl, uab = uv_data[k]
        mask = (uwl >= 300) & (uwl <= 700)
        ax1.plot(uwl[mask], uab[mask], label=s["label"], color=s["color"], ls=s["ls"])
        ax2.plot(pl_wl, pl_cols[k], label=s["label"], color=s["color"], ls=s["ls"])

    ax1.axvline(350, color="#333333", ls=":", lw=1.0)
    ax1.text(355, 0.395, "$\\lambda_{\\mathrm{ex}}$ = 350 nm", fontsize=7.5, color="#333333")
    ax1.set_xlim(300, 700)
    ax1.set_ylim(0, 0.45)
    ax1.set_xlabel("Wavelength (nm)")
    ax1.set_ylabel("Absorbance (a.u.)")
    ax1.text(0.03, 0.92, "(a)", transform=ax1.transAxes, fontweight="bold", fontsize=9.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax2.set_xlim(360, 700)
    ax2.set_ylim(0, 260)
    ax2.set_xlabel("Emission wavelength (nm)")
    ax2.set_ylabel("PL intensity (a.u.)")
    ax2.text(0.03, 0.92, "(b)", transform=ax2.transAxes, fontweight="bold", fontsize=9.5)
    ax2.legend(frameon=False, loc="upper right")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=1.6)
    fig.savefig(FIG_DIR / "fig1_uvvis_pl.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # Figure 2: (a) Relative PL efficiency & peak wavelength vs heating time
    #           (b) DLS Z-average hydrodynamic diameter & PdI
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.8, 2.75))

    doped_samples = [s for s in SAMPLES if s["doped"]]
    t_vals = [s["time"] for s in doped_samples]
    eff_vals = [metrics[s["key"]]["rel_qy_absfrac"] for s in doped_samples]
    peak_vals = [metrics[s["key"]]["peak_nm"] for s in doped_samples]

    l1 = ax1.plot(t_vals, eff_vals, color="#0072B2", marker="o", ms=5.5, lw=1.5,
                  label="Rel. PL (doped)")
    # Plot C0 at 93 s
    l2 = ax1.scatter([93], [metrics["co ref"]["rel_qy_absfrac"]], color="#555555", marker="s",
                     s=42, zorder=5, label="C0 (no NH$_3$)")
    ax1.annotate("A (a96)", xy=(56, eff_vals[0]), xytext=(50, eff_vals[0] + 0.55), fontsize=7.2, color="#0072B2")
    ax1.annotate("B", xy=(75, eff_vals[1]), xytext=(77.5, eff_vals[1] - 0.55), fontsize=7.2, color="#0072B2")
    ax1.annotate("C", xy=(93, eff_vals[2]), xytext=(95, eff_vals[2] + 0.45), fontsize=7.2, color="#0072B2")
    ax1.annotate("D", xy=(122, eff_vals[3]), xytext=(116, eff_vals[3] + 0.55), fontsize=7.2, color="#0072B2")

    ax1.set_xlim(45, 132)
    ax1.set_ylim(0, 7.8)
    ax1.set_xlabel("Microwave on-time (s)")
    ax1.set_ylabel("Relative PL efficiency (× C0)", color="#0072B2")
    ax1.tick_params(axis="y", labelcolor="#0072B2")
    ax1.spines["top"].set_visible(False)
    ax1.text(0.03, 0.92, "(a)", transform=ax1.transAxes, fontweight="bold", fontsize=9.5)

    ax1b = ax1.twinx()
    l3 = ax1b.plot(t_vals, peak_vals, color="#D55E00", marker="^", ms=5, lw=1.2, ls="--",
                   label="$\\lambda_{\\mathrm{em}}$ (doped)")
    l4 = ax1b.scatter([93], [metrics["co ref"]["peak_nm"]], color="#D55E00", marker="s",
                     facecolors="none", s=40, lw=1.2, label="$\\lambda_{\\mathrm{em}}$ (C0)")
    ax1b.set_ylim(425, 448)
    ax1b.set_ylabel("Emission peak $\\lambda_{\\mathrm{em}}$ (nm)", color="#D55E00")
    ax1b.tick_params(axis="y", labelcolor="#D55E00")
    ax1b.spines["top"].set_visible(False)

    # Combined legend inside ax1 lower-left
    lines = l1 + [l2] + l3 + [l4]
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, frameon=False, loc="lower left", fontsize=6.4)

    # Panel (b): DLS Z-average & Peak 1 (Intensity)
    dls_keys = ["b75", "c93", "d122"]
    dls_labels = ["B (75 s)", "C (93 s)", "D (122 s)"]
    x_pos = np.arange(len(dls_keys))
    z_avgs = [DLS_DATA[k]["z_avg"] for k in dls_keys]
    p1_sizes = [DLS_DATA[k]["int_p1"][0] for k in dls_keys]
    p1_stds = [DLS_DATA[k]["int_p1"][2] for k in dls_keys]
    pdis = [DLS_DATA[k]["pdi"] for k in dls_keys]

    w = 0.34
    ax2.bar(x_pos - w / 2, z_avgs, width=w, color="#009E73", edgecolor="#222222", lw=0.7,
            label="Cumulant Z-average")
    ax2.bar(x_pos + w / 2, p1_sizes, width=w, yerr=p1_stds, capsize=3, color="#E69F00",
            edgecolor="#222222", lw=0.7, hatch="//", label="Intensity Peak 1 (± peak-width St Dev)")
    for i, (zv, pdi) in enumerate(zip(z_avgs, pdis)):
        ax2.text(i - w / 2, zv + 70, f"PdI\n{pdi:.3f}", ha="center", va="bottom", fontsize=7.0)

    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(dls_labels)
    ax2.set_ylim(0, 2950)
    ax2.set_ylabel("Hydrodynamic diameter (nm)")
    ax2.set_xlabel("Sample (unfiltered by 0.22 $\\mu$m)")
    ax2.text(0.03, 0.92, "(b)", transform=ax2.transAxes, fontweight="bold", fontsize=9.5)
    ax2.legend(frameon=False, loc="upper right", fontsize=7.2)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=2.0)
    fig.savefig(FIG_DIR / "fig2_trends_dls.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # Figure S1: 6-panel photographic workflow plate for SI
    # -------------------------------------------------------------------------
    photo_items = [
        ("01_juice_filtration.jpeg", "(a) Paper filtration of juice"),
        ("02_fractured_glass_1.jpeg", "(b) Fractured glass #1 (320 W)"),
        ("04_vial_in_microwave.jpeg", "(c) 4 mL TA vial on turntable"),
        ("05_ventilated_setup.jpeg", "(d) Ventilated synthesis setup"),
        ("06_vial_dispersion_light.jpeg", "(e) Aqueous dispersion in vial"),
        ("07_handover_five_vials.jpeg", "(f) Five handed-over samples"),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(6.8, 4.6))
    for ax, (fname, cap) in zip(axes.flat, photo_items):
        im = Image.open(PHOTO_DIR / fname)
        im = ImageOps.exif_transpose(im).convert("RGB")
        # Center crop to 4:3 aspect ratio for neat grid
        w_im, h_im = im.size
        target_ratio = 4.0 / 3.0
        cur_ratio = w_im / h_im
        if cur_ratio > target_ratio:
            new_w = int(h_im * target_ratio)
            left = (w_im - new_w) // 2
            im = im.crop((left, 0, left + new_w, h_im))
        else:
            new_h = int(w_im / target_ratio)
            # For panel (f), shift crop slightly upward so both names and all five vials show clearly
            top = int(h_im * 0.14) if fname == "07_handover_five_vials.jpeg" else (h_im - new_h) // 2
            im = im.crop((0, top, w_im, top + new_h))
        ax.imshow(im)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_xlabel(cap, fontsize=8, labelpad=3)
    fig.tight_layout(h_pad=1.0, w_pad=0.8)
    fig.savefig(FIG_DIR / "figS1_synthesis_photos.png", dpi=250, bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # Figure S2: Peak-normalized PL spectra (a) and log-absorbance UV-Vis (b)
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.8, 2.75))
    for s in SAMPLES:
        k = s["key"]
        y_norm = pl_cols[k] / np.max(pl_cols[k])
        ax1.plot(pl_wl, y_norm, label=s["label"], color=s["color"], ls=s["ls"])
        uwl, uab = uv_data[k]
        mask = (uwl >= 300) & (uwl <= 650) & (uab > 1e-4)
        ax2.semilogy(uwl[mask], uab[mask], label=s["label"], color=s["color"], ls=s["ls"])

    ax1.set_xlim(360, 650)
    ax1.set_ylim(0, 1.08)
    ax1.set_xlabel("Emission wavelength (nm)")
    ax1.set_ylabel("Normalized PL intensity")
    ax1.text(0.03, 0.92, "(a)", transform=ax1.transAxes, fontweight="bold", fontsize=9.5)
    ax1.legend(frameon=False, loc="upper right")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax2.set_xlim(300, 650)
    ax2.set_ylim(5e-3, 0.6)
    ax2.set_xlabel("Wavelength (nm)")
    ax2.set_ylabel("Absorbance (log scale)")
    ax2.text(0.03, 0.92, "(b)", transform=ax2.transAxes, fontweight="bold", fontsize=9.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=1.6)
    fig.savefig(FIG_DIR / "figS2_normalized_pl.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # Figure S3: Rendered Malvern DLS intensity distribution plots (b75, c93, d122)
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(3, 1, figsize=(6.5, 8.4))
    for ax, (fname, title) in zip(
        axes,
        [("b75-1.pdf", "(a) B (75 s) — Rec. 645/646"),
         ("c93-1.pdf", "(b) C (93 s) — Rec. 647/648"),
         ("d122-1.pdf", "(c) D (122 s) — Rec. 649/650")],
    ):
        doc = pymupdf.open(DLS_DIR / fname)
        page = doc[0]
        # Crop around the plot box in the lower half of the Malvern report
        rect = page.rect
        clip = pymupdf.Rect(rect.width * 0.12, rect.height * 0.607, rect.width * 0.88, rect.height * 0.882)
        pix = page.get_pixmap(clip=clip, dpi=300)
        im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        ax.imshow(im)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_xlabel(title, fontsize=9, labelpad=3)
    fig.tight_layout(h_pad=0.3)
    fig.savefig(FIG_DIR / "figS3_dls_reports.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # Table 1: Optical & DLS summary (paper/tables/optical_dls_summary.tex)
    # -------------------------------------------------------------------------
    rows = []
    for s in SAMPLES:
        k = s["key"]
        m = metrics[k]
        dls = DLS_DATA.get(k)
        dls_str = f"{dls['z_avg']} / {dls['pdi']:.3f}" if dls else "---"
        sample_disp = {
            "co ref": "C0 (no NH$_3$)",
            "a96": "A$^a$ (\\texttt{a96})",
            "b75": "B",
            "c93": "C",
            "d122": "D",
        }[k]
        rows.append(
            f"{sample_disp} & {s['time']} & {m['A350']:.3f} & {m['peak_nm']:.1f} & "
            f"{m['fwhm_nm']:.0f} & {m['imax']:.1f} & {m['rel_qy_absfrac']:.2f} & {dls_str} \\\\"
        )

    tab1 = "\n".join([
        "% source: data/2026-12-10-uvvis",
        "% source: data/2026-12-10-pl/mert.csv",
        "% source: data/2026-12-12-dls",
        "\\begin{tabular}{lccccccc}",
        "\\hline",
        "Sample & $t_{\\mathrm{on}}$ (s) & $A_{350}$ & $\\lambda_{\\mathrm{em}}$ (nm) & FWHM (nm) & $I_{\\max}$ (a.u.) & Rel. PL$^b$ & $Z$-avg (nm) / PdI \\\\",
        "\\hline",
        *rows,
        "\\hline",
        "\\end{tabular}",
    ]) + "\n"
    (TAB_DIR / "optical_dls_summary.tex").write_text(tab1, encoding="utf-8")

    # -------------------------------------------------------------------------
    # Table S2: Full DLS table (paper/tables/dls_full_table.tex)
    # -------------------------------------------------------------------------
    dls_rows = []
    for k, label in [("b75", "B (75 s)"), ("c93", "C (93 s)"), ("d122", "D (122 s)")]:
        d = DLS_DATA[k]
        p1i = f"{d['int_p1'][0]:.0f} $\\pm$ {d['int_p1'][2]:.0f} ({d['int_p1'][1]:.1f}\\%)"
        p2i = f"{d['int_p2'][0]:.0f} ({d['int_p2'][1]:.1f}\\%)" if d["int_p2"] else "---"
        p1n = f"{d['num_p1'][0]:.0f} ({d['num_p1'][1]:.1f}\\%)"
        p1v = f"{d['vol_p1'][0]:.0f} ({d['vol_p1'][1]:.1f}\\%)"
        dls_rows.append(
            f"{label} & {d['z_avg']} & {d['pdi']:.3f} & {d['intercept']:.3f} & {d['count_rate']:.1f} & {p1i} & {p2i} & {p1n} & {p1v} \\\\"
        )

    tab2 = "\n".join([
        "% source: data/2026-12-12-dls",
        "\\begin{tabular}{lcccccccc}",
        "\\hline",
        "Sample & $Z$-avg (nm) & PdI & Intercept & kcps & Int. Peak 1 (nm) & Int. Peak 2 (nm) & Num. Peak 1 (nm) & Vol. Peak 1 (nm) \\\\",
        "\\hline",
        *dls_rows,
        "\\hline",
        "\\end{tabular}",
    ]) + "\n"
    (TAB_DIR / "dls_full_table.tex").write_text(tab2, encoding="utf-8")

    # -------------------------------------------------------------------------
    # Figure S4: Urbach absorption-tail fits (a) and Jacobian energy-space PL (b)
    # -------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.8, 2.8))
    e_pl = 1239.84198 / pl_wl
    for s in SAMPLES:
        k = s["key"]
        m = metrics[k]
        uwl, uab = uv_data[k]
        u_mask = (uwl >= 350.0) & (uwl <= 500.0) & (uab > 0.01)
        u_e = 1239.84198 / uwl[u_mask]
        ax1.plot(u_e, np.log(uab[u_mask]), color=s["color"], ls=s["ls"], lw=1.4,
                 label=f"{s['short']}: $E_U$={m['urbach_mev']:.0f} meV")
        # Plot Jacobian-converted normalised I(E)
        i_e = pl_cols[k] * (pl_wl ** 2)
        i_e /= np.max(i_e)
        ax2.plot(e_pl, i_e, color=s["color"], ls=s["ls"], lw=1.4,
                 label=f"{s['short']}: ({m['cie_x']:.3f}, {m['cie_y']:.3f})")

    ax1.set_xlim(2.48, 3.55)
    ax1.set_xlabel("Photon energy $E$ (eV)")
    ax1.set_ylabel("$\\ln(\\mathrm{Absorbance})$")
    ax1.text(0.03, 0.92, "(a)", transform=ax1.transAxes, fontweight="bold", fontsize=9.5)
    ax1.legend(frameon=False, loc="lower right", fontsize=7.0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax2.set_xlim(1.85, 3.45)
    ax2.set_ylim(0, 1.08)
    ax2.set_xlabel("Photon energy $E$ (eV)")
    ax2.set_ylabel("Normalised $I(E) \\propto \\lambda^2 I(\\lambda)$")
    ax2.text(0.03, 0.92, "(b)", transform=ax2.transAxes, fontweight="bold", fontsize=9.5)
    ax2.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.01, 0.87), fontsize=6.8,
               title="CIE 1931 (x, y)", title_fontsize=7.0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=1.6)
    fig.savefig(FIG_DIR / "figS4_urbach_jacobian.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # Table S3: Advanced spectroscopy (Jacobian PL, IFE, Urbach, CIE 1931)
    # -------------------------------------------------------------------------
    adv_rows = []
    for s in SAMPLES:
        k = s["key"]
        m = metrics[k]
        sample_disp = {
            "co ref": "C0 (93 s, no NH$_3$)",
            "a96": "A (56 s; \\texttt{a96})",
            "b75": "B (75 s)",
            "c93": "C (93 s)",
            "d122": "D (122 s)",
        }[k]
        adv_rows.append(
            f"{sample_disp} & {m['e_peak_jac_ev']:.3f} & {m['fwhm_ev']:.3f} & "
            f"({m['cie_x']:.3f}, {m['cie_y']:.3f}) & {m['ife_fac']:.2f} & "
            f"{m['rel_qy_ife']:.2f}$\\times$ & {m['urbach_mev']:.0f} ({m['urbach_r2']:.4f}) \\\\"
        )

    tab3 = "\n".join([
        "% source: data/2026-12-10-uvvis",
        "% source: data/2026-12-10-pl/mert.csv",
        "\\begin{tabular}{lcccccc}",
        "\\hline",
        "Sample & $E_{\\mathrm{peak}}^{\\mathrm{Jac}}$ (eV) & $\\Delta E_{\\mathrm{FWHM}}$ (eV) & CIE 1931 $(x,y)$ & IFE factor & Rel. PL$_{\\mathrm{IFE}}$ & $E_U$ (meV, $R^2$) \\\\",
        "\\hline",
        *adv_rows,
        "\\hline",
        "\\end{tabular}",
    ]) + "\n"
    (TAB_DIR / "advanced_spectroscopy.tex").write_text(tab3, encoding="utf-8")

    print("All figures and tables generated successfully.")


if __name__ == "__main__":
    main()
