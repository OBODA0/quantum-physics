"""Generate all publication-quality figures for the Assignment 6 report."""

from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np

from microscopesim import (
    DEFAULT_WAVELENGTHS_NM,
    HALOGEN_TEMP_K,
    SUPPORTED_MAGNIFICATIONS,
    SUPPORTED_NAS,
    WORKING_DISTANCE_CM,
    MicroscopeInputs,
    cie1931_cmf,
    halogen_rgb_weights,
    planck_spectral_radiance,
    simulate_microscope,
)
from microscopesim.plot import add_scale_bar

HERE = pathlib.Path(__file__).resolve().parent
FIG_DIR = HERE / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "axes.titlesize": 10.5,
        "axes.labelsize": 9.5,
        "legend.fontsize": 8.5,
        "figure.dpi": 200,
    }
)


def make_fig0_optical_diagram() -> None:
    """Clean schematic of the bright-field optical microscope path."""
    fig, ax = plt.subplots(figsize=(10.5, 4.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 4.8)
    ax.axis("off")

    # Optical axis
    ax.plot([0.5, 11.4], [2.4, 2.4], color="#94a3b8", ls="--", lw=1.0, zorder=1)

    # 1. Halogen lamp
    lamp = patches.Circle((1.1, 2.4), 0.48, facecolor="#fef08a", edgecolor="#ca8a04", lw=2.0, zorder=4)
    ax.add_patch(lamp)
    ax.text(1.1, 2.4, "Halogen\n3200 K", ha="center", va="center", fontsize=8.0, fontweight="bold", zorder=5)
    ax.text(1.1, 1.55, "White Light\nSource", ha="center", va="top", fontsize=8.2, color="#334155")

    # 2. Focused Condenser lens
    cond = patches.Ellipse((2.8, 2.4), 0.36, 1.8, facecolor="#bae6fd", edgecolor="#0284c7", lw=1.8, zorder=4)
    ax.add_patch(cond)
    ax.text(2.8, 3.55, "Focused Condenser\n(Köhler, NA_c)", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#0369a1")

    # 3. Sample cell (water + 5 um dielectric particle)
    cell = patches.Rectangle((4.45, 1.35), 0.35, 2.1, facecolor="#e0f2fe", edgecolor="#0284c7", lw=1.4, zorder=3)
    ax.add_patch(cell)
    bead = patches.Circle((4.625, 2.4), 0.16, facecolor="#6366f1", edgecolor="#312e81", lw=1.4, zorder=5)
    ax.add_patch(bead)
    ax.text(4.625, 1.18, "Sample: 5 μm\nDielectric Sphere\nin Water (n=1.33)\nn_p ∈ [1.33, 2.00]", ha="center", va="top", fontsize=7.8, color="#1e293b")

    # 4. Objective lens
    obj = patches.FancyBboxPatch(
        (6.55, 1.55), 0.75, 1.7, boxstyle="round,pad=0.06",
        facecolor="#cbd5e1", edgecolor="#1e293b", lw=1.8, zorder=4
    )
    ax.add_patch(obj)
    ax.text(6.925, 2.4, "Obj.\n5x/20x\n40x", ha="center", va="center", fontsize=8.0, fontweight="bold", zorder=5)
    ax.text(6.925, 3.55, "Objective Lens\nNA ∈ {0.25, 0.50, 1.00}", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#1e293b")

    # Distance z arrow between sample and objective
    ax.annotate("", xy=(6.50, 0.95), xytext=(4.82, 0.95),
                arrowprops=dict(arrowstyle="<->", color="#dc2626", lw=1.6))
    ax.text(5.66, 0.84, "Distance z ∈ [0, 5 cm]\n(Focus around z₀)", ha="center", va="top", fontsize=8.0, fontweight="bold", color="#dc2626")

    # 5. Tube lens
    tube = patches.Ellipse((8.9, 2.4), 0.34, 1.75, facecolor="#bae6fd", edgecolor="#0284c7", lw=1.8, zorder=4)
    ax.add_patch(tube)
    ax.text(8.9, 3.55, "Tube Lens\n(Infinity Space)", ha="center", va="bottom", fontsize=8.2, color="#0369a1")

    # 6. CMOS Camera sensor
    cam = patches.Rectangle((10.65, 1.5), 0.42, 1.8, facecolor="#1e293b", edgecolor="#0f172a", lw=1.8, zorder=4)
    ax.add_patch(cam)
    ax.text(10.86, 3.55, "CMOS Camera\n256×256 (3.45 μm)", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#0f172a")
    ax.text(10.86, 1.32, "Output:\nMicroscope Image", ha="center", va="top", fontsize=8.0, color="#1e293b")

    # Light rays (warm halogen amber)
    ray_color = "#f59e0b"
    for y_c in (3.15, 1.65):
        ax.plot([1.55, 2.8], [2.4, y_c], color=ray_color, lw=1.4, alpha=0.85, zorder=2)
        ax.plot([2.8, 4.625], [y_c, 2.4], color=ray_color, lw=1.4, alpha=0.85, zorder=2)
    # Collection cone from sample to objective (half-angle theta_max)
    for y_o in (3.1, 1.7):
        ax.plot([4.625, 6.55], [2.4, y_o], color="#2563eb", lw=1.5, alpha=0.85, zorder=2)
        ax.plot([7.30, 8.9], [y_o, y_o], color="#2563eb", lw=1.5, alpha=0.85, zorder=2)
        ax.plot([8.9, 10.65], [y_o, 2.4], color="#2563eb", lw=1.5, alpha=0.85, zorder=2)

    # Half-angle annotation
    ax.text(5.78, 2.74, "θ_max", fontsize=8.5, fontweight="bold", color="#1d4ed8")
    ax.set_title(
        "Figure 0: Bright-Field Optical Microscope Architecture (Köhler Illumination & Fourier-Optics Imaging)",
        fontsize=10.5,
        fontweight="bold",
        pad=6,
    )

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig0_optical_diagram.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def make_fig1_halogen_spectrum() -> None:
    """Halogen 3200 K Planck spectrum and CIE 1931 color-matching weights."""
    lam = np.linspace(380.0, 740.0, 361)
    spd = planck_spectral_radiance(lam, HALOGEN_TEMP_K)
    spd_norm = spd / np.max(spd)
    x_bar, y_bar, z_bar = cie1931_cmf(lam)

    weights = halogen_rgb_weights(DEFAULT_WAVELENGTHS_NM, HALOGEN_TEMP_K)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 3.8))

    ax1.plot(lam, spd_norm, color="#d97706", lw=2.2, label="Planck blackbody (T = 3200 K)")
    sample_spd = planck_spectral_radiance(DEFAULT_WAVELENGTHS_NM, HALOGEN_TEMP_K) / np.max(spd)
    band_colors = ["#4338ca", "#2563eb", "#059669", "#65a30d", "#eab308", "#ea580c", "#dc2626"]
    ax1.scatter(DEFAULT_WAVELENGTHS_NM, sample_spd, c=band_colors, s=55, zorder=5, edgecolors="#0f172a", label="7 spectral simulation bands")
    for w_nm, s_val in zip(DEFAULT_WAVELENGTHS_NM, sample_spd):
        ax1.vlines(w_nm, 0, s_val, colors="#cbd5e1", ls=":", lw=1.0)
    ax1.set_xlabel("Wavelength λ (nm)")
    ax1.set_ylabel("Normalized Spectral Radiance B(λ, 3200 K)")
    ax1.set_title("(a) Tungsten-Halogen Lamp Spectrum")
    ax1.set_xlim(380, 740)
    ax1.set_ylim(0, 1.08)
    ax1.grid(alpha=0.3)
    ax1.legend(loc="upper left")

    ax2.plot(lam, x_bar, color="#dc2626", lw=1.6, label=r"CIE $\bar{x}(\lambda)$")
    ax2.plot(lam, y_bar, color="#16a34a", lw=1.6, label=r"CIE $\bar{y}(\lambda)$")
    ax2.plot(lam, z_bar, color="#2563eb", lw=1.6, label=r"CIE $\bar{z}(\lambda)$")
    ax2_r = ax2.twinx()
    width = 10.0
    ax2_r.bar(DEFAULT_WAVELENGTHS_NM - width, weights[:, 0], width=width, color="#ef4444", alpha=0.35, label="sRGB R weight")
    ax2_r.bar(DEFAULT_WAVELENGTHS_NM, weights[:, 1], width=width, color="#22c55e", alpha=0.35, label="sRGB G weight")
    ax2_r.bar(DEFAULT_WAVELENGTHS_NM + width, weights[:, 2], width=width, color="#3b82f6", alpha=0.35, label="sRGB B weight")
    ax2.set_xlabel("Wavelength λ (nm)")
    ax2.set_ylabel("CIE 1931 CMF Amplitude")
    ax2_r.set_ylabel("Linear sRGB Channel Weight")
    ax2.set_title("(b) CIE 1931 Color Matching & sRGB Weights")
    ax2.set_xlim(380, 740)
    ax2.grid(alpha=0.3)
    ax2.legend(loc="upper right", fontsize=8)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_halogen_spectrum.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def make_fig2_magnification_comparison() -> None:
    """5x, 20x, and 40x camera views and horizontal cross-sections at NA=0.50, n=1.59."""
    fig, axes = plt.subplots(2, 3, figsize=(10.5, 6.2), gridspec_kw={"height_ratios": [1.35, 1.0]})

    for col, mag in enumerate(SUPPORTED_MAGNIFICATIONS):
        res = simulate_microscope(
            MicroscopeInputs(
                magnification=mag,
                na=0.50,
                distance_cm=WORKING_DISTANCE_CM[mag],
                refractive_index=1.59,
            )
        )
        half = 0.5 * res.fov_um
        ax_img = axes[0, col]
        ax_img.imshow(res.rgb_image, extent=[-half, half, -half, half], origin="lower", interpolation="nearest")
        add_scale_bar(ax_img, res.fov_um)
        ax_img.set_title(f"{mag}x Objective (FOV = {res.fov_um:.1f} μm)", fontweight="bold")
        ax_img.set_xlabel("x (μm)")
        if col == 0:
            ax_img.set_ylabel("y (μm)")

        ax_p = axes[1, col]
        ax_p.plot(res.x_um, res.center_profile, color="#1d4ed8", lw=1.6)
        ax_p.axhline(1.0, color="#64748b", ls="--", lw=0.9)
        ax_p.axvline(-2.5, color="#dc2626", ls=":", lw=1.0)
        ax_p.axvline(2.5, color="#dc2626", ls=":", lw=1.0)
        # Zoom profile window to +/- 15 um for 5x so the 5 um bead is clearly comparable
        lim = min(half, 18.0) if mag == 5 else half
        ax_p.set_xlim(-lim, lim)
        ax_p.set_ylim(0.0, 1.45)
        ax_p.set_xlabel("x (μm)")
        if col == 0:
            ax_p.set_ylabel("Normalized Intensity")
        ax_p.set_title(f"Pitch = {res.pixel_size_um:.3f} μm/px | C_M = {res.michelson_contrast:.2f}", fontsize=9.0)
        ax_p.grid(alpha=0.3)

    fig.suptitle("Magnification Comparison (NA = 0.50, n_p = 1.59 Polystyrene, Exact Focus z = z₀)", fontweight="bold", y=1.01)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_magnification_comparison.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def make_fig3_na_comparison() -> None:
    """NA = 0.25, 0.50, 1.00 camera views at 40x + overlaid profiles."""
    fig = plt.figure(figsize=(10.5, 6.0))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.3, 1.0])
    colors_na = {0.25: "#dc2626", 0.50: "#d97706", 1.00: "#1d4ed8"}

    ax_prof = fig.add_subplot(gs[1, :])
    for col, na in enumerate(SUPPORTED_NAS):
        res = simulate_microscope(
            MicroscopeInputs(
                magnification=40,
                na=na,
                distance_cm=WORKING_DISTANCE_CM[40],
                refractive_index=1.59,
            )
        )
        half = 0.5 * res.fov_um
        ax_img = fig.add_subplot(gs[0, col])
        ax_img.imshow(res.rgb_image, extent=[-half, half, -half, half], origin="lower", interpolation="nearest")
        add_scale_bar(ax_img, res.fov_um, bar_um=5.0)
        ax_img.set_title(
            f"NA = {na:.2f}\nd_Abbe = {res.abbe_limit_um:.2f} μm | DOF = {res.dof_um:.2f} μm",
            fontsize=9.2,
            fontweight="bold",
        )
        ax_img.set_xlabel("x (μm)")
        if col == 0:
            ax_img.set_ylabel("y (μm)")

        ax_prof.plot(
            res.x_um,
            res.center_profile,
            color=colors_na[na],
            lw=1.8,
            label=f"NA = {na:.2f} (θ_max = {res.half_angle_deg:.1f}°, σ_ext = {res.extinction_cross_section_um2:.1f} μm²)",
        )

    ax_prof.axhline(1.0, color="#64748b", ls="--", lw=0.9)
    ax_prof.axvline(-2.5, color="#0f172a", ls=":", lw=1.0, label="5 μm sphere boundary")
    ax_prof.axvline(2.5, color="#0f172a", ls=":", lw=1.0)
    ax_prof.set_xlim(-8.0, 8.0)
    ax_prof.set_ylim(0.0, 1.45)
    ax_prof.set_xlabel("Object-Plane Coordinate x (μm)")
    ax_prof.set_ylabel("Normalized Bright-Field Intensity")
    ax_prof.set_title("Horizontal Center Cross-Section Across Numerical Apertures (40x, n_p = 1.59, z = z₀)")
    ax_prof.grid(alpha=0.3)
    ax_prof.legend(loc="lower right", ncol=2, fontsize=8.2)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_na_comparison.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def make_fig4_refractive_index_sweep() -> None:
    """5-frame refractive index gallery + contrast & extinction vs n_p in [1.33, 2.00]."""
    fig = plt.figure(figsize=(10.5, 5.8))
    gs = fig.add_gridspec(2, 5, height_ratios=[1.15, 1.0])

    gallery_n = [
        (1.33, "Water\nn = 1.33"),
        (1.46, "Silica\nn = 1.46"),
        (1.59, "Polystyrene\nn = 1.59"),
        (1.77, "Sapphire\nn = 1.77"),
        (2.00, "High-n\nn = 2.00"),
    ]
    for col, (n_val, title) in enumerate(gallery_n):
        res = simulate_microscope(
            MicroscopeInputs(magnification=40, na=0.50, distance_cm=0.50, refractive_index=n_val)
        )
        half = 0.5 * res.fov_um
        ax = fig.add_subplot(gs[0, col])
        ax.imshow(res.rgb_image, extent=[-half, half, -half, half], origin="lower", interpolation="nearest")
        if col == 0:
            add_scale_bar(ax, res.fov_um, bar_um=5.0)
        ax.set_title(title, fontsize=9.0, fontweight="bold")
        ax.set_xticks([])
        ax.set_yticks([])

    n_grid = np.linspace(1.33, 2.00, 28)
    c_m_vals = []
    ext_vals = []
    for n_val in n_grid:
        res = simulate_microscope(
            MicroscopeInputs(magnification=40, na=0.50, distance_cm=0.50, refractive_index=float(n_val))
        )
        c_m_vals.append(res.michelson_contrast)
        ext_vals.append(res.extinction_cross_section_um2)

    ax_c = fig.add_subplot(gs[1, :])
    ax_c.plot(n_grid, c_m_vals, color="#1d4ed8", lw=2.0, marker="o", ms=3.5, label="Michelson contrast C_M")
    ax_c.set_xlabel("Particle Refractive Index n_p (in water, n_water = 1.33)")
    ax_c.set_ylabel("Michelson Contrast C_M", color="#1d4ed8")
    ax_c.tick_params(axis="y", labelcolor="#1d4ed8")
    ax_c.set_xlim(1.32, 2.01)
    ax_c.set_ylim(-0.04, 1.05)
    ax_c.grid(alpha=0.3)

    ax_e = ax_c.twinx()
    ax_e.plot(n_grid, ext_vals, color="#dc2626", lw=2.0, ls="--", marker="s", ms=3.2, label="Extinction cross-section σ_ext (μm²)")
    ax_e.set_ylabel("Apparent Extinction σ_ext (μm²)", color="#dc2626")
    ax_e.tick_params(axis="y", labelcolor="#dc2626")
    ax_c.set_title("Index-Matching Disappearance (n_p = 1.33) and Contrast / Extinction Growth Across [1.33, 2.00]")

    lines1, labels1 = ax_c.get_legend_handles_labels()
    lines2, labels2 = ax_e.get_legend_handles_labels()
    ax_c.legend(lines1 + lines2, labels1 + labels2, loc="lower right")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_refractive_index_sweep.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def make_fig5_focusing_sweep() -> None:
    """Fine axial focus gallery (Becke asymmetry) + DOF curves + full [0, 5 cm] sweep."""
    fig = plt.figure(figsize=(10.5, 6.2))
    gs = fig.add_gridspec(2, 5, height_ratios=[1.1, 1.05])

    z0 = WORKING_DISTANCE_CM[40]
    dz_gallery = [-10.0, -3.0, 0.0, 3.0, 10.0]
    for col, dz_um in enumerate(dz_gallery):
        res = simulate_microscope(
            MicroscopeInputs(
                magnification=40,
                na=0.50,
                distance_cm=z0 + dz_um * 1e-4,
                refractive_index=1.59,
            )
        )
        half = 0.5 * res.fov_um
        ax = fig.add_subplot(gs[0, col])
        ax.imshow(res.rgb_image, extent=[-half, half, -half, half], origin="lower", interpolation="nearest")
        if col == 2:
            add_scale_bar(ax, res.fov_um, bar_um=5.0)
        lbl = "Exact Focus\nΔz = 0 μm" if dz_um == 0 else f"Δz = {dz_um:+.0f} μm"
        ax.set_title(lbl, fontsize=9.0, fontweight="bold")
        ax.set_xticks([])
        ax.set_yticks([])

    # Bottom-left: Fine defocus sharpness curves across NA = 0.25, 0.50, 1.00
    ax_fine = fig.add_subplot(gs[1, :3])
    dz_fine = np.linspace(-25.0, 25.0, 27)
    colors_na = {0.25: "#dc2626", 0.50: "#d97706", 1.00: "#1d4ed8"}
    for na in SUPPORTED_NAS:
        sharp = []
        for dz_um in dz_fine:
            res = simulate_microscope(
                MicroscopeInputs(
                    magnification=40,
                    na=na,
                    distance_cm=z0 + float(dz_um) * 1e-4,
                    refractive_index=1.59,
                )
            )
            sharp.append(res.focus_sharpness)
        sharp_norm = np.array(sharp) / max(sharp)
        ax_fine.plot(dz_fine, sharp_norm, color=colors_na[na], lw=1.9, label=f"NA = {na:.2f} (DOF = {0.55*1.33/(na*na):.2f} μm)")
    ax_fine.axvline(0.0, color="#0f172a", ls=":", lw=1.0)
    ax_fine.set_xlabel("Fine Axial Defocus Δz = z - z₀ (μm)")
    ax_fine.set_ylabel("Normalized Focus Sharpness")
    ax_fine.set_title("(a) Fine Focus Curves vs. NA (40x, n_p = 1.59)")
    ax_fine.grid(alpha=0.3)
    ax_fine.legend(loc="upper right", fontsize=8.0)

    # Bottom-right: Full whiteboard [0, 5 cm] slider sweep
    ax_coarse = fig.add_subplot(gs[1, 3:])
    z_coarse = np.sort(np.unique(np.concatenate([
        np.linspace(0.0, 5.0, 51),
        z0 + np.linspace(-0.02, 0.02, 21),
    ])))
    z_coarse = z_coarse[(z_coarse >= 0.0) & (z_coarse <= 5.0)]
    c_vals = []
    for z_val in z_coarse:
        res = simulate_microscope(
            MicroscopeInputs(magnification=40, na=0.50, distance_cm=float(z_val), refractive_index=1.59)
        )
        c_vals.append(res.michelson_contrast)
    ax_coarse.plot(z_coarse, c_vals, color="#059669", lw=2.0)
    ax_coarse.axvline(z0, color="#dc2626", ls="--", lw=1.1, label=f"z₀ = {z0:.2f} cm")
    ax_coarse.set_xlabel("Objective-to-Sample Distance z (cm)")
    ax_coarse.set_ylabel("Michelson Contrast C_M")
    ax_coarse.set_title("(b) Full [0, 5 cm] Slider Focusing Peak")
    ax_coarse.set_xlim(0.0, 5.0)
    ax_coarse.set_ylim(-0.03, 1.05)
    ax_coarse.grid(alpha=0.3)
    ax_coarse.legend(loc="upper right", fontsize=8.2)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig5_focusing_sweep.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    make_fig0_optical_diagram()
    print("Generated fig0_optical_diagram.png")
    make_fig1_halogen_spectrum()
    print("Generated fig1_halogen_spectrum.png")
    make_fig2_magnification_comparison()
    print("Generated fig2_magnification_comparison.png")
    make_fig3_na_comparison()
    print("Generated fig3_na_comparison.png")
    make_fig4_refractive_index_sweep()
    print("Generated fig4_refractive_index_sweep.png")
    make_fig5_focusing_sweep()
    print("Generated fig5_focusing_sweep.png")


if __name__ == "__main__":
    main()
