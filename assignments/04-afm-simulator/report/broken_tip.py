"""Broken-tip before-and-after study, computed with the afmsim simulator.

One fixed random surface (seed 42, Ra = 10 nm, soft LDPE, 500 nm scan,
256 x 256 pixels) is imaged in contact and non-contact mode at three tip
apex radii: 15 nm (sharp, "before"), 40 nm and 80 nm (broken, "after").
The shank half-angle stays at 18 deg in every run. `afmsim` is called, never
modified.

Outputs, all written next to this file:

  figures/broken_tip_before_after.png   real surface, the three measured
                                        images, and the image change
                                        (80 nm tip minus 15 nm tip), one row
                                        per mode
  figures/broken_tip_difference.png     the simulator's own dz = z_meas -
                                        z_real error map at each radius
  tables/broken_tip.csv                 the table below, machine-readable
  tables/broken_tip.md                  the same table, with its caption

The table carries, per mode and radius: measured Ra and Rt, dz bias
(mean of z_meas - z_real), dz RMSE, and the smallest resolved feature.

The smallest resolved feature is not a parameter copied from a book. It is
measured from the same run: a synthetic straight groove, one Ra deep, is put
through the same mode function with that run's material, force or distance,
pixel size and radius, and the groove width is bisected until the groove's
apparent depth is half its true depth. That width is the smallest lateral
feature the modelled tip still resolves at 50 % contrast. Contact mode is
measured on the indented-and-dilated image; non-contact mode on the
clearance-dilated and van der Waals averaged image, so the number carries
the same physics as the image beside it.

Regenerate with, from assignments/04-afm-simulator:

    uv run python report/broken_tip.py

Nothing in the figures or the tables is typed by hand; the script exits
non-zero if a run fails. Python 3.11+, numpy, scipy, matplotlib only.
"""

from __future__ import annotations

import csv
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Normalize

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from afmsim import AFMInputs, AFMOutputs, simulate_afm
from afmsim.materials import get_surface_material
from afmsim.physics import simulate_contact_mode, simulate_noncontact_mode
from afmsim.tip import sharpness_label

SEED = 42
CONE_HALF_ANGLE_DEG = 18.0
RADII_NM = (15.0, 40.0, 80.0)
MODES = ("contact", "noncontact")
MODE_TITLE = {"contact": "Contact mode", "noncontact": "Non-contact mode"}
CONTRAST = 0.5  # a groove is "resolved" at 50 % of its true depth

HERE = pathlib.Path(__file__).resolve().parent
FIG_DIR = HERE / "figures"
TABLE_DIR = HERE / "tables"


def base_inputs(mode: str, tip_radius_nm: float) -> AFMInputs:
    """One run's inputs: the studio defaults, one mode, one radius, one seed."""
    return AFMInputs(
        surface="soft",
        roughness_ra_nm=10.0,
        mode=mode,
        distance_nm=4.0,
        force_nn=2.5,
        tip_radius_nm=tip_radius_nm,
        cone_half_angle_deg=CONE_HALF_ANGLE_DEG,
        scan_size_nm=500.0,
        grid_n=256,
        corr_length_nm=22.0,
        nc_coupling_c=0.5,
        enable_curvature=True,
        seed=SEED,
    )


def _calibration_groove(width_nm: float, depth_nm: float, grid_n: int, dx: float) -> np.ndarray:
    """A straight groove of the given width and depth, centred in a flat field."""
    x = (np.arange(grid_n) - grid_n // 2) * dx
    line = np.where(np.abs(x) <= 0.5 * width_nm, -float(depth_nm), 0.0)
    return np.tile(line, (grid_n, 1))


def _apparent_depth(
    inputs: AFMInputs,
    width_nm: float,
    depth_nm: float,
    grid_n: int,
    dx: float,
) -> float:
    """Depth the modelled tip/feedback actually reports for a groove this wide."""
    z = _calibration_groove(width_nm, depth_nm, grid_n, dx)
    surface = get_surface_material(inputs.surface)
    if inputs.mode == "contact":
        z_meas, _ = simulate_contact_mode(
            height_nm=z,
            pixel_size_nm=dx,
            surface=surface,
            force_nn=inputs.force_nn,
            tip_radius_nm=inputs.tip_radius_nm,
            cone_half_angle_deg=inputs.cone_half_angle_deg,
            enable_curvature=inputs.enable_curvature,
        )
    else:
        z_meas, _ = simulate_noncontact_mode(
            height_nm=z,
            pixel_size_nm=dx,
            surface=surface,
            distance_nm=inputs.distance_nm,
            tip_radius_nm=inputs.tip_radius_nm,
            cone_half_angle_deg=inputs.cone_half_angle_deg,
            nc_coupling_c=inputs.nc_coupling_c,
        )
    row = z_meas[grid_n // 2]
    x = (np.arange(grid_n) - grid_n // 2) * dx
    plateau = row[np.abs(x) > 0.5 * width_nm + 40.0]
    if plateau.size == 0:
        raise RuntimeError(f"calibration surface too small for a {width_nm:.1f} nm groove")
    return float(np.median(plateau) - row[grid_n // 2])


def smallest_resolved_feature_nm(
    inputs: AFMInputs,
    depth_nm: float,
    lo_nm: float | None = None,
    hi_nm: float = 300.0,
    grid_n: int = 257,
) -> float:
    """Narrowest groove one Ra deep that the run still images at half depth.

    Bisection on groove width. The bounds are the pixel pitch (nothing
    narrower can be sampled) and 300 nm (wider than any tip here; the groove
    is then recovered in full).
    """
    dx = inputs.scan_size_nm / (grid_n - 1)
    lo = 2.0 * dx if lo_nm is None else float(lo_nm)
    target = CONTRAST * float(depth_nm)
    while hi_nm - lo > 0.05:
        mid = 0.5 * (lo + hi_nm)
        if _apparent_depth(inputs, mid, depth_nm, grid_n, dx) >= target:
            hi_nm = mid
        else:
            lo = mid
    return 0.5 * (lo + hi_nm)


def _display_limits(z: np.ndarray) -> tuple[float, float]:
    """1st/99th percentile colour limits so a single spike cannot flatten a panel."""
    lo, hi = np.percentile(z, (1.0, 99.0))
    if hi <= lo:
        hi = lo + 1.0
    return float(lo), float(hi)


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    TABLE_DIR.mkdir(parents=True, exist_ok=True)

    runs: dict[tuple[str, float], AFMOutputs] = {}
    rows: list[dict[str, object]] = []
    real = None
    for mode in MODES:
        for radius in RADII_NM:
            out = simulate_afm(base_inputs(mode, radius))
            runs[(mode, radius)] = out
            real = out.real_surface
            feat = smallest_resolved_feature_nm(out.inputs, depth_nm=out.real_surface.ra_nm)
            rows.append(
                {
                    "mode": mode,
                    "R_tip_nm": radius,
                    "tip_label": sharpness_label(radius),
                    "Ra_meas_nm": out.measured_ra_nm,
                    "Rt_meas_nm": out.measured_rt_nm,
                    "dz_bias_nm": out.errors.mean_bias_nm,
                    "dz_rmse_nm": out.errors.rmse_nm,
                    "min_feature_nm": feat,
                }
            )

    assert real is not None
    real_ra, real_rt = real.ra_nm, real.rt_nm

    # ---- figure 1: real, before, middle, after, and the change ----------
    fig, axes = plt.subplots(
        len(MODES),
        5,
        figsize=(17.0, 7.2),
        constrained_layout=True,
    )
    ext = (0.0, real.scan_size_nm, 0.0, real.scan_size_nm)
    for r_i, mode in enumerate(MODES):
        panes = [("Real topography\n(same surface for both rows)", real.height_nm, "viridis")]
        for radius in RADII_NM:
            label = "before" if radius == RADII_NM[0] else "after"
            panes.append(
                (
                    f"R_tip = {radius:.0f} nm ({label})\n"
                    f"Ra {runs[(mode, radius)].measured_ra_nm:.2f} nm, "
                    f"Rt {runs[(mode, radius)].measured_rt_nm:.1f} nm",
                    runs[(mode, radius)].measured_height_nm,
                    "viridis",
                )
            )
        sharp = runs[(mode, RADII_NM[0])].measured_height_nm
        blunt = runs[(mode, RADII_NM[-1])].measured_height_nm
        change = blunt - sharp
        panes.append((f"Image change\n({RADII_NM[-1]:.0f} nm tip - {RADII_NM[0]:.0f} nm tip)", change, "RdBu_r"))

        vmin, vmax = min(_display_limits(p[1])[0] for p in panes[:4]), max(
            _display_limits(p[1])[1] for p in panes[:4]
        )
        for c_i, (title, data, cmap) in enumerate(panes):
            ax = axes[r_i, c_i]
            if cmap == "RdBu_r":
                lim = float(np.max(np.abs(np.percentile(data, (1.0, 99.0)))))
                norm = Normalize(vmin=-lim, vmax=lim)
                cbar_label = "z change (nm)"
            else:
                norm = Normalize(vmin=vmin, vmax=vmax)
                cbar_label = "z (nm)"
            im = ax.imshow(data, extent=ext, origin="lower", cmap=cmap, norm=norm, interpolation="nearest")
            ax.set_title(title, fontsize=9)
            ax.set_xlabel("x (nm)", fontsize=8)
            if c_i == 0:
                ax.set_ylabel("y (nm)", fontsize=9)
                ax.annotate(
                    MODE_TITLE[mode],
                    xy=(-0.26, 0.5),
                    xycoords="axes fraction",
                    rotation=90,
                    va="center",
                    ha="center",
                    fontsize=10,
                    annotation_clip=False,
                )
            else:
                ax.set_yticklabels([])
            fig.colorbar(im, ax=ax, shrink=0.82, label=cbar_label, pad=0.01, extend="both")
    fig.suptitle(
        f"Simulated AFM image of one surface (seed {SEED}, Ra {real_ra:.1f} nm, Rt {real_rt:.1f} nm) as the tip wears: "
        f"R_tip {RADII_NM[0]:.0f} -> {RADII_NM[-1]:.0f} nm at {CONE_HALF_ANGLE_DEG:.0f} deg half-angle",
        fontsize=11,
    )
    fig.text(
        0.5,
        0.005,
        "Ra = arithmetic mean roughness, Rt = peak-to-valley height, both measured on the displayed image. "
        "Colour limits are the 1st-99th percentiles of each row's four height maps.",
        ha="center",
        fontsize=8,
    )
    fig.savefig(FIG_DIR / "broken_tip_before_after.png", dpi=170)
    plt.close(fig)

    # ---- figure 2: the simulator's own dz = z_meas - z_real maps --------
    fig, axes = plt.subplots(len(MODES), len(RADII_NM), figsize=(13.5, 7.0), constrained_layout=True)
    for r_i, mode in enumerate(MODES):
        maps = [runs[(mode, radius)].difference_map_nm for radius in RADII_NM]
        lim = max(
            float(np.max(np.abs(np.percentile(m, (1.0, 99.0))))) for m in maps
        )
        norm = Normalize(vmin=-lim, vmax=lim)
        for c_i, (radius, dz) in enumerate(zip(RADII_NM, maps)):
            ax = axes[r_i, c_i]
            im = ax.imshow(dz, extent=ext, origin="lower", cmap="RdBu_r", norm=norm, interpolation="nearest")
            ax.set_title(f"R_tip = {radius:.0f} nm: dz bias {runs[(mode, radius)].errors.mean_bias_nm:+.2f} nm, "
                         f"RMSE {runs[(mode, radius)].errors.rmse_nm:.2f} nm", fontsize=9)
            ax.set_xlabel("x (nm)", fontsize=8)
            if c_i == 0:
                ax.set_ylabel("y (nm)", fontsize=9)
                ax.annotate(
                    MODE_TITLE[mode],
                    xy=(-0.26, 0.5),
                    xycoords="axes fraction",
                    rotation=90,
                    va="center",
                    ha="center",
                    fontsize=10,
                    annotation_clip=False,
                )
            else:
                ax.set_yticklabels([])
            fig.colorbar(im, ax=ax, shrink=0.82, label="z_meas - z_real (nm)", pad=0.01, extend="both")
    fig.suptitle("Tip-induced image error, same surface and seed in every panel", fontsize=11)
    fig.savefig(FIG_DIR / "broken_tip_difference.png", dpi=170)
    plt.close(fig)

    # ---- tables ---------------------------------------------------------
    fields = ["mode", "R_tip_nm", "tip_label", "Ra_meas_nm", "Rt_meas_nm", "dz_bias_nm", "dz_rmse_nm", "min_feature_nm"]
    csv_path = TABLE_DIR / "broken_tip.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    **row,
                    "R_tip_nm": f"{row['R_tip_nm']:.0f}",
                    "Ra_meas_nm": f"{row['Ra_meas_nm']:.2f}",
                    "Rt_meas_nm": f"{row['Rt_meas_nm']:.2f}",
                    "dz_bias_nm": f"{row['dz_bias_nm']:.2f}",
                    "dz_rmse_nm": f"{row['dz_rmse_nm']:.2f}",
                    "min_feature_nm": f"{row['min_feature_nm']:.1f}",
                }
            )

    header = (
        "| mode | R_tip (nm) | tip label | Ra measured (nm) | Rt measured (nm) "
        "| dz bias (nm) | dz RMSE (nm) | smallest resolved feature (nm) |\n"
        "|---|---|---|---|---|---|---|---|"
    )
    body = "\n".join(
        f"| {r['mode']} | {r['R_tip_nm']:.0f} | {r['tip_label']} | {r['Ra_meas_nm']:.2f} "
        f"| {r['Rt_meas_nm']:.2f} | {r['dz_bias_nm']:+.2f} | {r['dz_rmse_nm']:.2f} "
        f"| {r['min_feature_nm']:.1f} |"
        for r in rows
    )
    md = (
        f"Table: simulated image of one random surface (seed {SEED}, Ra {real_ra:.2f} nm, "
        f"Rq {real.rq_nm:.2f} nm, Rt {real_rt:.2f} nm, soft LDPE, 500 nm scan, 256 x 256 px) "
        f"at three tip radii in both modes. dz = z_meas - z_real. "
        f"'Smallest resolved feature' is the narrowest groove one Ra deep that the run still "
        f"images at {CONTRAST:.0%} depth, measured by the script through the same mode function. "
        f"Source: `report/tables/broken_tip.csv`, written by `report/broken_tip.py`.\n\n"
        f"{header}\n{body}\n"
    )
    (TABLE_DIR / "broken_tip.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
