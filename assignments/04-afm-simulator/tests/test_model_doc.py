"""Hold ``docs/model.md`` to the code: every number the document quotes is recomputed here.

The document states what the simulator assumes and what each assumption moves. A statement in
it is a claim about ``afmsim``, so it is checked the same way the report's numbers are: the
value is recomputed from the committed code and the exact string is required in the document.
A change to the physics that moves a number therefore fails this file until ``docs/model.md``
is corrected, and an edit to the document that drops or mistypes a number fails it too.

Run from ``assignments/04-afm-simulator``::

    python -m pytest tests/test_model_doc.py -q
    python tests/test_model_doc.py          # print every required string, for editing the doc
"""

from __future__ import annotations

import math
import pathlib
import sys

import numpy as np
import pytest
from scipy.ndimage import gaussian_filter

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:  # `python tests/test_model_doc.py` is not under pytest's pythonpath
    sys.path.insert(0, str(ROOT))

from afmsim.materials import (
    REFERENCE_HAMAKER_J,
    SILICON_TIP,
    SURFACES,
    effective_hamaker_j,
    reduced_modulus_pa,
)
from afmsim.physics import (
    hertz_indentation_nm,
    hertz_peak_pressure_mpa,
    hertz_sneddon_indentation_nm,
    simulate_contact_mode,
    simulate_noncontact_mode,
    vdw_sphere_plane_force_nn,
    vdw_sphere_plane_gradient_n_m,
)
from afmsim.surface import compute_roughness_metrics, generate_random_surface
from afmsim.tip import build_tip_kernel

DOC = pathlib.Path(__file__).resolve().parents[1] / "docs" / "model.md"

SOFT = SURFACES["soft"]
HARD = SURFACES["hard"]
R_TIP = 15.0
F_DEFAULT = 2.5
F_TABLE3 = 12.0
D_DEFAULT = 4.0


def _surface():
    """The shipped surface: seed 42, Ra 10 nm, 256 px over 500 nm."""
    return generate_random_surface(10.0, 500.0, 256, 22.0, 42)


def _pressure_at(force_nn: float) -> float:
    _, a_nm, _ = hertz_sneddon_indentation_nm(force_nn, R_TIP, reduced_modulus_pa(SOFT, SILICON_TIP))
    return hertz_peak_pressure_mpa(force_nn, a_nm)


def _unclipped_curvature():
    """1/R_tip + kappa exactly as ``simulate_contact_mode`` builds it, before the clip."""
    surf = _surface()
    z = surf.height_nm
    dx = surf.pixel_size_nm
    sigma_px = max(0.8, 0.5 * R_TIP / max(dx, 1.0e-9))
    z_smooth = gaussian_filter(z, sigma=sigma_px, mode="nearest")
    d2y = np.gradient(np.gradient(z_smooth, dx, axis=0), dx, axis=0)
    d2x = np.gradient(np.gradient(z_smooth, dx, axis=1), dx, axis=1)
    kappa = -0.5 * (d2x + d2y)
    return sigma_px, kappa, 1.0 / R_TIP + kappa, z, dx


def _ra(height_nm: np.ndarray) -> float:
    return compute_roughness_metrics(height_nm)[0]


def _elastic_envelope_nn() -> float:
    """The force at which p0 reaches 1.6 sigma_y: past it the Hertz branch is past yield."""
    lo, hi = 1.0e-9, 5.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if _pressure_at(mid) <= 1.6 * SOFT.yield_strength_mpa:
            lo = mid
        else:
            hi = mid
    return lo


def claims() -> dict[str, str]:
    """Every string ``docs/model.md`` must contain, computed from the code.

    The value is the fragment the document prints, not just the number: '1.86 x' alone would
    match any sentence. Each fragment is anchored by the quantity it names.
    """
    e_star_mpa = reduced_modulus_pa(SOFT, SILICON_TIP) * 1.0e-6
    p0_default = _pressure_at(F_DEFAULT)
    p0_table3 = _pressure_at(F_TABLE3)
    yield_line = 1.6 * SOFT.yield_strength_mpa
    envelope_nn = _elastic_envelope_nn()

    sigma_px, kappa, inv_r, z, dx = _unclipped_curvature()
    lo_guard = 0.25 / R_TIP
    hi_guard = 2.5 / R_TIP

    ra_dilation = _ra(simulate_contact_mode(z, dx, SOFT, 0.0, R_TIP)[0])
    z_c_default = simulate_contact_mode(z, dx, SOFT, F_DEFAULT, R_TIP, enable_curvature=True)[1]
    z_f_default = simulate_contact_mode(z, dx, SOFT, F_DEFAULT, R_TIP, enable_curvature=False)[1]
    z_c_table3 = simulate_contact_mode(z, dx, SOFT, F_TABLE3, R_TIP, enable_curvature=True)[1]
    z_f_table3 = simulate_contact_mode(z, dx, SOFT, F_TABLE3, R_TIP, enable_curvature=False)[1]

    surf = _surface()
    ra_meas_c_default = _ra(simulate_contact_mode(surf.height_nm, dx, SOFT, F_DEFAULT, R_TIP)[0])
    ra_meas_f_default = _ra(simulate_contact_mode(surf.height_nm, dx, SOFT, F_DEFAULT, R_TIP,
                                                  enable_curvature=False)[0])
    ra_meas_c_table3 = _ra(simulate_contact_mode(surf.height_nm, dx, SOFT, F_TABLE3, R_TIP)[0])
    ra_meas_f_table3 = _ra(simulate_contact_mode(surf.height_nm, dx, SOFT, F_TABLE3, R_TIP,
                                                 enable_curvature=False)[0])

    sigma_floor = 0.8
    z_floor = gaussian_filter(z, sigma=sigma_floor, mode="nearest")
    d2y_floor = np.gradient(np.gradient(z_floor, dx, axis=0), dx, axis=0)
    d2x_floor = np.gradient(np.gradient(z_floor, dx, axis=1), dx, axis=1)
    inv_r_floor = 1.0 / R_TIP + (-0.5 * (d2x_floor + d2y_floor))

    a12 = effective_hamaker_j(SOFT, SILICON_TIP)
    d_eq = D_DEFAULT * (a12 / REFERENCE_HAMAKER_J) ** (1.0 / 3.0)
    c_fit = 0.5
    d_eff_fit = math.sqrt(d_eq ** 2 + c_fit * R_TIP * d_eq)
    chord = math.sqrt(2.0 * R_TIP * d_eq - d_eq ** 2)
    c_chord = 2.0 - 2.0 * d_eq / R_TIP
    ra_nc_fit = _ra(simulate_noncontact_mode(z, dx, SOFT, D_DEFAULT, R_TIP, nc_coupling_c=c_fit)[0])
    ra_nc_chord = _ra(simulate_noncontact_mode(z, dx, SOFT, D_DEFAULT, R_TIP, nc_coupling_c=c_chord)[0])

    d_far_eq = 25.0 * (a12 / REFERENCE_HAMAKER_J) ** (1.0 / 3.0)
    ra_nc = {
        d_nm: (_ra(simulate_noncontact_mode(z, dx, SOFT, d_nm, R_TIP)[0]),
               simulate_noncontact_mode(z, dx, SOFT, d_nm, R_TIP)[1])
        for d_nm in (2.0, 4.0, 10.0, 25.0)
    }

    kernel = build_tip_kernel(dx, R_TIP, 18.0,
                              max_height_span_nm=float(np.max(z) - np.min(z)) + 10.0)
    pure_dilation = simulate_contact_mode(z, dx, SOFT, 0.0, R_TIP)[0]
    delta = pure_dilation - z
    hard_diag = simulate_contact_mode(z, dx, HARD, F_DEFAULT, R_TIP)[1]
    hard_threshold_mpa = 1.6 * HARD.yield_strength_mpa
    f_floor = vdw_sphere_plane_force_nn(a12, R_TIP, 0.3)
    grad_floor = vdw_sphere_plane_gradient_n_m(a12, R_TIP, 0.3)

    return {
        # 1 - elastic contact, no adhesion, no plasticity, no viscoelasticity
        "reduced modulus": f"E* = {e_star_mpa:.2f} MPa for LDPE",
        "yield threshold": f"{yield_line:.1f} MPa (1.6 sigma_y)",
        "p0 at the default force": f"p0 = {p0_default:.1f} MPa at F = {F_DEFAULT} nN",
        "default force past yield": f"{p0_default / yield_line:.2f} x the {yield_line:.1f} MPa",
        "p0 at the Table 3 force": f"p0 = {p0_table3:.1f} MPa at F = {F_TABLE3:g} nN",
        "Table 3 force past yield": f"{p0_table3 / yield_line:.2f} x the {yield_line:.1f} MPa",
        "elastic depth at 12 nN": f"{hertz_indentation_nm(F_TABLE3, R_TIP, reduced_modulus_pa(SOFT, SILICON_TIP)):.2f} nm at F = {F_TABLE3:g} nN",
        "elastic envelope closes": f"F = {envelope_nn:.3f} nN",
        "depth at the envelope": f"{hertz_indentation_nm(envelope_nn, R_TIP, reduced_modulus_pa(SOFT, SILICON_TIP)):.3f} nm",
        "hard surface p0": f"p0 = {hard_diag.peak_pressure_mpa:.1f} MPa",
        "hard surface threshold": f"{hard_threshold_mpa:.0f} MPa (1.6 sigma_y)",
        "hard surface peak indentation": f"{hard_diag.max_indentation_nm:.4f} nm",
        # 2 - curvature coupling
        "pre-smooth sigma": f"sigma = {sigma_px:.2f} px",
        "kappa range": f"kappa runs {kappa.min():.3f} to +{kappa.max():.3f} nm^-1",
                "Ra curvature on at 2.5 nN": f"Ra {ra_meas_c_default:.3f} nm",
        "Ra curvature off at 2.5 nN": f"Ra {ra_meas_f_default:.3f} nm",
        "Ra moved at 2.5 nN": f"moves Ra by {ra_meas_f_default - ra_meas_c_default:.2f} nm",
        "Ra curvature on at 12 nN": f"Ra {ra_meas_c_table3:.3f} nm",
        "Ra curvature off at 12 nN": f"Ra {ra_meas_f_table3:.3f} nm",
        "Ra moved at 12 nN": f"moves Ra by {ra_meas_f_table3 - ra_meas_c_table3:.2f} nm",
        "peak indentation on at 2.5 nN": f"{z_c_default.max_indentation_nm:.3f} nm",
        "peak indentation off at 2.5 nN": f"{z_f_default.max_indentation_nm:.3f} nm",
        "peak indentation on at 12 nN": f"{z_c_table3.max_indentation_nm:.3f} nm",
        "peak indentation off at 12 nN": f"{z_f_table3.max_indentation_nm:.3f} nm",
        "kappa floor at 0.8 px": f"{inv_r_floor.min():.4f} nm^-1",
        "pixels negative at 0.8 px": f"{(inv_r_floor < 0).sum()} of {inv_r_floor.size}",
        # 3 - the clip
        "unclipped 1/R_eff": f"{inv_r.min():.4f} nm^-1",
        "unclipped R_eff": f"{1.0 / inv_r.min():.1f} nm",
        "pixels with negative 1/R_eff": f"{(inv_r < 0).sum()} of {inv_r.size}",
        "pixels at the low guard": f"{(inv_r <= lo_guard).sum()} of {inv_r.size}",
        "pixels at the high guard": f"{(inv_r >= hi_guard).sum()} of {inv_r.size}",
        "low guard": "0.25/R_tip",
        "high guard": "2.5/R_tip",
        # 4 - non-contact
        "A12 soft": f"{a12:.3e} J",
        "A12 reference": f"{REFERENCE_HAMAKER_J:.3e} J",
        "d_eq scaling": f"{(a12 / REFERENCE_HAMAKER_J) ** (1.0 / 3.0):.4f}",
        "d_eq at 4 nm": f"d_eq = {d_eq:.3f} nm",
        "d_eq at 25 nm": f"{d_far_eq:.2f} nm",
        "d_eff at c=0.5": f"{d_eff_fit:.3f} nm",
        "geometric chord": f"{chord:.3f} nm",
        "c the chord needs": f"c = {c_chord:.3f}",
        "narrowness": f"{100.0 * (1.0 - d_eff_fit / chord):.1f}% narrower",
        "Ra at c=0.5": f"{ra_nc_fit:.3f} nm",
        "Ra at the chord": f"{ra_nc_chord:.3f} nm",
        "Ra difference fit vs chord": f"{ra_nc_fit - ra_nc_chord:.2f} nm",
        "d_eff at 2 nm": f"{ra_nc[2.0][1].lateral_scale_nm:.3f} nm",
        "Ra at 2 nm hover": f"{ra_nc[2.0][0]:.3f} nm",
        "Ra at 10 nm hover": f"{ra_nc[10.0][0]:.3f} nm",
        "Ra at 25 nm hover": f"{ra_nc[25.0][0]:.3f} nm",
        "gradient at 4 nm": f"{ra_nc[4.0][1].vdw_gradient_n_m:.4f} N/m",
        "gradient at 25 nm": f"{ra_nc[25.0][1].vdw_gradient_n_m:.2e} N/m",
        # 5 - single apex
        "kernel size": f"{kernel.shape[0]} x {kernel.shape[1]} px",
        "kernel radius": f"{(kernel.shape[0] // 2) * dx:.1f} nm",
        "Ra after dilation alone": f"{ra_dilation:.3f} nm",
        "Ra lost to dilation": f"{_surface().ra_nm - ra_dilation:.2f} nm",
        "max error from dilation": f"{np.max(np.abs(delta)):.2f} nm",
        "mean error from dilation": f"{np.mean(np.abs(delta)):.3f} nm",
        # 6 - no feedback dynamics
        "determinism": "bitwise identical",
        # 7 - the vdW floor
        "vdW floor": "0.3 nm",
        "force at the floor": f"{f_floor:.2f} nN",
        "gradient at the floor": f"{grad_floor:.1f} N/m",
    }


CLAIMS = claims()


def test_the_document_exists() -> None:
    assert DOC.exists(), f"{DOC} is missing; the repository must say what the model assumes"


def test_every_claim_is_printed_in_the_document() -> None:
    text = DOC.read_text(encoding="utf-8")
    missing = {name: value for name, value in CLAIMS.items() if value not in text}
    assert not missing, "\n".join(f"{name}: {value!r} is not in docs/model.md"
                                  for name, value in missing.items())


@pytest.mark.parametrize(
    "assumption, markers",
    [
        ("purely elastic contact: no adhesion, plasticity or viscoelasticity",
         ("no adhesion", "viscoelastic", "plastic", "0.388")),
        ("the curvature coupling is a derived geometric sum", ("1/R_eff = 1/R_tip", "kappa")),
        ("the curvature ratio is clipped to [0.25, 2.5]/R_tip", ("0.25/R_tip", "2.5/R_tip")),
        ("the non-contact footprint is fitted at c = 0.5", ("d_eff", "c = 0.5", "fitted")),
        ("the tip is one axisymmetric apex", ("single", "apex")),
        ("the image is quasi-static: no feedback dynamics", ("feedback", "quasi-static")),
    ],
)
def test_the_document_declares_each_assumption(assumption: str, markers: tuple[str, ...]) -> None:
    text = DOC.read_text(encoding="utf-8").lower()
    absent = [m for m in markers if m.lower() not in text]
    assert not absent, f"{assumption}: docs/model.md never says {absent}"


if __name__ == "__main__":
    width = max(len(name) for name in CLAIMS)
    for name, value in CLAIMS.items():
        print(f"{name:<{width}}  {value}")
