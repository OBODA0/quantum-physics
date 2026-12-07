"""The sweep tables behind the report.

Two interfaces live here, both fed by the same simulator:

- ``table_*()`` returns the row lists the PDF builder typesets (``generate_pdf_report.py``);
- ``*_rows()`` returns one dict per case, the interface the figures and ``numbers_source.py``
  read.

The ``*_rows()`` half was written for the 2026-11-15 build and was dropped by the 0a7a8eb
merge, which kept an older ``tables.py`` and left ``numbers_source.py`` unimportable. The row
functions are restored here from 13adc9c (the commit that introduced ``numbers_source.py``);
only that interface is back. The writer that rebuilt ``tables.md`` from them is not restored
in this change: the committed ``tables.md`` predates the PDI = mu2 / Gamma^2 correction in
2e7aa29, so regenerating it changes every quoted PDI and belongs with the PDF rebuild.
"""

from __future__ import annotations

import math

from dlssim.autocorrelation import BOLTZMANN_K
from dlssim.simulator import DLSInputs, simulate_dls
from dlssim.solvents import SOLVENTS, get_solvent

from .cases import (ALPHA_SWEEP, ANGLES_DEG, NOISE_SEEDS, NOISE_SWEEP, PDI_LIMIT,
                    RI_SWEEP, SIGMA_SWEEP, SOLVENTS as CASE_SOLVENTS,
                    TEMPERATURES_C, row, run)


def table_solvents_properties() -> list[list[str]]:
    """Table of standard solvent physical and optical properties at 25 C."""
    header = [
        "Solvent",
        "Formula",
        "Refractive Index n (25 C)",
        "Viscosity eta (mPa*s)",
        "Temperature Coeff dn/dT (1/K)",
    ]
    rows = [header]
    for _, s in SOLVENTS.items():
        rows.append([
            s.name,
            s.formula,
            f"{s.ri_25c:.4f}",
            f"{s.eta_25c_mpas:.3f}",
            f"{s.dn_dt:.1e}",
        ])
    return rows


def table_stokes_einstein_validation() -> list[list[str]]:
    """Validation table comparing theoretical Stokes-Einstein diffusion with simulator."""
    header = [
        "Nominal Size d0 (nm)",
        "Theoretical D (um^2/s)",
        "Theoretical Gamma (s^-1)",
        "Simulator D_z (um^2/s)",
        "Fitted D_z (nm)",
        "Relative Error (%)",
    ]
    rows = [header]
    water = get_solvent("water")
    eta = water.viscosity_pa_s(298.15)
    test_sizes = [20.0, 50.0, 100.0, 200.0]
    for d in test_sizes:
        d_m = d * 1e-9
        d_theory = BOLTZMANN_K * 298.15 / (3.0 * math.pi * eta * d_m)
        res = simulate_dls(
            DLSInputs(
                solvent="water",
                particle_ri=1.590,
                size_nm=d,
                size_std_rel=0.04,  # near monodisperse baseline
                aggregation=0.0,
                temperature_c=25.0,
            )
        )
        q = res.q_m_inv
        gamma_theory = d_theory * (q ** 2)
        d_sim = res.cumulants.z_avg_diffusion_m2_s
        dz_fitted = res.cumulants.z_average_nm
        rel_err = abs(dz_fitted - d) / d * 100.0
        rows.append([
            f"{d:.1f}",
            f"{d_theory * 1e12:.3f}",
            f"{gamma_theory:.1f}",
            f"{d_sim * 1e12:.3f}",
            f"{dz_fitted:.2f}",
            f"{rel_err:.2f} %",
        ])
    return rows


def table_size_variation() -> list[list[str]]:
    """Study of varying particle hydrodynamic diameter d_0 in water at 25 C."""
    sizes = [10.0, 25.0, 50.0, 100.0, 200.0, 500.0]
    header = [
        "d_0 (nm)",
        "D_z (um^2/s)",
        "Gamma_bar (s^-1)",
        "tau_c (ms)",
        "D_z fitted (nm)",
        "PDI",
        "Verdict",
    ]
    rows = [header]
    for d in sizes:
        res = simulate_dls(
            DLSInputs(
                solvent="water",
                particle_ri=1.590,
                size_nm=d,
                size_std_rel=0.10,
                aggregation=0.0,
                temperature_c=25.0,
            )
        )
        c = res.cumulants
        tau_c = 1e3 / max(c.gamma_bar_s_inv, 1e-9)
        rows.append([
            f"{d:.1f}",
            f"{c.z_avg_diffusion_m2_s * 1e12:.3f}",
            f"{c.gamma_bar_s_inv:.1f}",
            f"{tau_c:.3f}",
            f"{c.z_average_nm:.1f}",
            f"{c.pdi:.4f}",
            "Monodisperse" if c.is_monodisperse else "Polydisperse",
        ])
    return rows


def table_aggregation_study() -> list[list[str]]:
    """Study of varying aggregation parameter alpha_agg at fixed d_0 = 50 nm, sigma/d0 = 0.12."""
    aggs = [0.00, 0.05, 0.10, 0.14, 0.20, 0.35]
    header = [
        "alpha_agg",
        "N-mean (nm)",
        "I-mean (nm)",
        "Z-avg D_z (nm)",
        "PDI",
        "PDI < 0.2 Criterion",
    ]
    rows = [header]
    for a in aggs:
        res = simulate_dls(
            DLSInputs(
                solvent="water",
                particle_ri=1.590,
                size_nm=50.0,
                size_std_rel=0.12,
                aggregation=a,
                temperature_c=25.0,
            )
        )
        c = res.cumulants
        dist = res.distribution
        rows.append([
            f"{a:.2f}",
            f"{dist.number_mean_nm:.1f}",
            f"{dist.intensity_mean_nm:.1f}",
            f"{c.z_average_nm:.1f}",
            f"{c.pdi:.4f}",
            "PASSED (< 0.20)" if c.is_monodisperse else "FAILED (>= 0.20)",
        ])
    return rows


def table_temperature_dependence() -> list[list[str]]:
    """Study of temperature variation T = 15 to 50 C for 50 nm particles in water."""
    temps = [15.0, 20.0, 25.0, 37.0, 50.0]
    header = [
        "T (C)",
        "eta(T) (mPa*s)",
        "n_s(T)",
        "q (10^7 m^-1)",
        "D_z (um^2/s)",
        "Gamma_bar (s^-1)",
        "tau_c (ms)",
    ]
    rows = [header]
    for t in temps:
        res = simulate_dls(
            DLSInputs(
                solvent="water",
                particle_ri=1.590,
                size_nm=50.0,
                size_std_rel=0.10,
                aggregation=0.0,
                temperature_c=t,
            )
        )
        c = res.cumulants
        tau_c = 1e3 / max(c.gamma_bar_s_inv, 1e-9)
        rows.append([
            f"{t:.1f}",
            f"{res.viscosity_mpa_s:.3f}",
            f"{res.solvent_ri:.4f}",
            f"{res.q_m_inv * 1e-7:.3f}",
            f"{c.z_avg_diffusion_m2_s * 1e12:.3f}",
            f"{c.gamma_bar_s_inv:.1f}",
            f"{tau_c:.3f}",
        ])
    return rows



# ---------------------------------------------------------------- row interface
# The same sweeps as one dict per case, for the figures and numbers_source.py.
# Restored verbatim from 13adc9c; see the module docstring.

def polydispersity_rows() -> list[dict]:
    """100 nm primary mode, width swept, no aggregation."""
    out = []
    for sigma in SIGMA_SWEEP:
        entry = row(run(size_nm=100.0, size_std_rel=sigma, aggregation=0.0))
        entry["width_from_pdi"] = (entry["pdi"] / 2.0) ** 0.5
        out.append(entry)
    return out


def aggregation_rows() -> list[dict]:
    """100 nm primary mode, sigma/d = 0.10, intensity weight of clusters swept."""
    out = []
    for alpha in ALPHA_SWEEP:
        entry = row(run(size_nm=100.0, size_std_rel=0.10, aggregation=alpha))
        entry["aggregate_intensity_frac"] = 1.0 - entry["monomer_intensity_frac"]
        out.append(entry)
    return out


def solvent_rows() -> list[dict]:
    """100 nm primary mode, sigma/d = 0.10, no aggregation, two solvents x four temperatures."""
    out = []
    for solvent in CASE_SOLVENTS:
        for temperature in TEMPERATURES_C:
            out.append(row(run(solvent=solvent, temperature_c=temperature,
                               size_nm=100.0, size_std_rel=0.10, aggregation=0.0)))
    return out


def refractive_index_rows() -> list[dict]:
    """100 nm primary mode: what the particle refractive index changes and what it does not."""
    out = []
    for ri in RI_SWEEP:
        entry = row(run(particle_ri=ri, size_nm=100.0, size_std_rel=0.10, aggregation=0.0))
        entry["index_ratio"] = ri / entry["solvent_ri"]
        out.append(entry)
    return out


def angle_rows() -> list[dict]:
    """The detector-angle choice: q, the implied size scale, and the measured outputs."""
    reference = None
    out = []
    for angle in ANGLES_DEG:
        entry = row(run(angle_deg=angle, size_nm=100.0, size_std_rel=0.10, aggregation=0.0))
        entry["angle_deg"] = angle
        if reference is None:
            reference = entry
        entry["q_rel_pct"] = 100.0 * (entry["q_nm_inv"] / reference["q_nm_inv"] - 1.0)
        entry["size_scale_rel_pct"] = 100.0 * (reference["q_nm_inv"] / entry["q_nm_inv"] - 1.0)
        out.append(entry)
    return out


def noise_rows() -> list[dict]:
    """PDI of a 2 % sample against the correlation noise level, five seeds each."""
    out = []
    for level in NOISE_SWEEP:
        pdies = []
        z_avgs = []
        for seed in NOISE_SEEDS:
            entry = row(
                run(size_nm=100.0, size_std_rel=0.02, aggregation=0.0,
                    noise_level=level, rng_seed=seed)
            )
            pdies.append(entry["pdi"])
            z_avgs.append(entry["z_avg_nm"])
        out.append({
            "noise_level": level,
            "pdi_mean": sum(pdies) / len(pdies),
            "pdi_min": min(pdies),
            "pdi_max": max(pdies),
            "pdi_values": pdies,
            "z_mean": sum(z_avgs) / len(z_avgs),
        })
    return out


def noisy_inversion_rows() -> list[dict]:
    """The same inversion, on a curve that carries 1 % correlation noise."""
    from .size_study import SIZES_NM

    out = []
    for size in SIZES_NM:
        entry = row(run(size_nm=size, size_std_rel=0.10, aggregation=0.0, noise_level=0.010))
        entry["i_error_pct"] = 100.0 * (entry["recovered_i_nm"] - size) / size
        entry["z_error_pct"] = 100.0 * (entry["z_avg_nm"] - size) / size
        out.append(entry)
    return out
