"""Random 2D nanoscale rough surface generator with exact target Ra."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SurfaceMap:
    """Generated real surface topography and standard ISO roughness metrics.

    Metrics:
      - ra_nm: arithmetic mean deviation Ra
      - rq_nm: root-mean-square roughness Rq
      - rt_nm: total peak-to-valley height Rt = max(z) - min(z)
    """

    x_nm: np.ndarray
    y_nm: np.ndarray
    height_nm: np.ndarray
    scan_size_nm: float
    pixel_size_nm: float
    ra_nm: float
    rq_nm: float
    rt_nm: float
    seed: int


def compute_roughness_metrics(height_nm: np.ndarray) -> tuple[float, float, float]:
    """Compute arithmetic mean Ra, RMS Rq, and total height Rt (nm)."""
    z = np.asarray(height_nm, dtype=float)
    z_centered = z - float(np.mean(z))
    ra = float(np.mean(np.abs(z_centered)))
    rq = float(np.sqrt(np.mean(z_centered ** 2)))
    rt = float(np.max(z) - np.min(z))
    return ra, rq, rt


def generate_random_surface(
    roughness_ra_nm: float = 10.0,
    scan_size_nm: float = 500.0,
    grid_n: int = 256,
    corr_length_nm: float = 22.0,
    seed: int = 42,
    n_features: int = 12,
) -> SurfaceMap:
    """Generate a random nanoscale surface normalized to exact target Ra.

    Combines an isotropic Gaussian-correlated random rough field (correlation
    length corr_length_nm) with sharp randomly placed nanoscale bumps, narrow
    pits, and a randomly oriented narrow groove/trench.
    """
    if roughness_ra_nm <= 0.0:
        raise ValueError("roughness_ra_nm must be strictly positive.")
    if scan_size_nm <= 0.0:
        raise ValueError("scan_size_nm must be strictly positive.")
    if grid_n < 32:
        raise ValueError("grid_n must be at least 32.")

    rng = np.random.default_rng(int(seed))
    x_nm = np.linspace(0.0, float(scan_size_nm), int(grid_n))
    y_nm = np.linspace(0.0, float(scan_size_nm), int(grid_n))
    dx = float(x_nm[1] - x_nm[0])

    # 1. Isotropic Gaussian-correlated random rough field via 2D FFT
    white = rng.standard_normal((grid_n, grid_n))
    kx = 2.0 * np.pi * np.fft.fftfreq(grid_n, d=dx)
    ky = 2.0 * np.pi * np.fft.fftfreq(grid_n, d=dx)
    kx_grid, ky_grid = np.meshgrid(kx, ky, indexing="xy")
    k2 = kx_grid ** 2 + ky_grid ** 2

    psd_filter = np.exp(-0.25 * k2 * (corr_length_nm ** 2))
    field = np.real(np.fft.ifft2(np.fft.fft2(white) * psd_filter))
    field = field - float(np.mean(field))
    field_std = float(np.std(field))
    if field_std > 0.0:
        field = field / field_std

    # 2. Add sharp nanoscale bumps, narrow pits, and a randomly oriented trench
    xx, yy = np.meshgrid(x_nm, y_nm, indexing="xy")
    margin = 0.10 * scan_size_nm
    features = np.zeros_like(field)
    for idx in range(int(n_features)):
        cx = rng.uniform(margin, scan_size_nm - margin)
        cy = rng.uniform(margin, scan_size_nm - margin)
        sigma = rng.uniform(0.015 * scan_size_nm, 0.036 * scan_size_nm)
        sign = 1.0 if (idx % 3 != 0) else -1.0
        amp = sign * rng.uniform(1.2, 2.4)
        r2 = (xx - cx) ** 2 + (yy - cy) ** 2
        features += amp * np.exp(-0.5 * r2 / (sigma ** 2))

    # Randomly oriented narrow trench (angle in [0, pi))
    phi = float(rng.uniform(0.0, math.pi))
    tx = float(rng.uniform(0.32 * scan_size_nm, 0.68 * scan_size_nm))
    ty = float(rng.uniform(0.32 * scan_size_nm, 0.68 * scan_size_nm))
    perp_dist = (xx - tx) * math.cos(phi) + (yy - ty) * math.sin(phi)
    trench_w = 0.018 * scan_size_nm
    features -= 1.8 * np.exp(-0.5 * (perp_dist / trench_w) ** 2)

    features = features - float(np.mean(features))
    feat_std = float(np.std(features))
    if feat_std > 0.0:
        features = features / feat_std

    combined = 0.60 * field + 0.40 * features
    combined = combined - float(np.mean(combined))

    # 3. Exact normalization to target average surface roughness Ra
    current_ra = float(np.mean(np.abs(combined)))
    scale = float(roughness_ra_nm) / max(current_ra, 1.0e-12)
    height_nm = combined * scale

    ra, rq, rt = compute_roughness_metrics(height_nm)
    return SurfaceMap(
        x_nm=x_nm,
        y_nm=y_nm,
        height_nm=height_nm,
        scan_size_nm=float(scan_size_nm),
        pixel_size_nm=dx,
        ra_nm=ra,
        rq_nm=rq,
        rt_nm=rt,
        seed=int(seed),
    )
