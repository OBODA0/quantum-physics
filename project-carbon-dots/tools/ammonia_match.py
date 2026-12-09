#!/usr/bin/env python3
"""Print the ammonia dose arithmetic behind `synthesis/synthesis-day-plan.md` §5a.

The point of this script is that the published paper fixes only 40 mL, 6 min and 1450 W: it
publishes no assay basis, no density and no molarity. Everything below that is not in the paper
is labelled as derived, so no number here can drift into being called "published".

The paper's 40 mL is the reference scale. `--charge` rescales the whole recipe to the charge
actually run, which since 2026-12-09 is **2.00 mL in a 4 mL sample tube**, 0.05 of the published
40 mL; the molarities do not change, because they are concentrations. There is no trial aliquot in
the design - C0 is the ammonia-free drying probe - so `--charge 2.0` is the only charge the day uses.
The 12.00 mL / 6 cm glass figure this docstring used to name is withdrawn: two household vessels
fractured on it.

    python3 project-carbon-dots/tools/ammonia_match.py
    python3 project-carbon-dots/tools/ammonia_match.py --charge 2.0
"""
from __future__ import annotations

import argparse

M_NH3 = 17.031
M_NH4OH = 35.046
RHO_REF = 0.907          # g/mL, 25 % w/w NH3 at 20 C (handbook value, assumed)
RHO_STOCK = 0.894        # g/mL, 30-33 % w/w NH3, taken from the label's typical figure
RHO_LIQ_NH3 = 0.61       # g/mL, anhydrous liquid NH3 at 20 C
V_REF = 10.0             # mL taken from the reference solution
V_TOTAL = 40.0           # mL, the paper's fixed total mixture volume
V_FIXED = 20.0 + 2.0 + 8.0   # mL of lemon, onion and water, before the ammonia


def moles_from(mL: float, rho: float, mass_fraction: float) -> float:
    return mL * rho * mass_fraction / M_NH3


def nh3_molarity(mol: float, charge: float) -> float:
    return mol / (charge / 1000.0)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--charge", type=float, default=V_TOTAL,
                    help=f"mL of mixture actually charged (default {V_TOTAL:.0f}, the paper's)")
    args = ap.parse_args()

    charge = args.charge
    scale = charge / V_TOTAL
    v_ref = V_REF * scale
    v_fixed = V_FIXED * scale

    print(f"The paper fixes: {V_TOTAL:.0f} mL total, 6 min, 1450 W. It publishes NO molarity.")
    print(f"Our charge is {charge:.2f} mL = {scale:.2f} of that; volumes scale, molarities do not.")
    print()

    ref_w = moles_from(v_ref, RHO_REF, 0.25)
    target = nh3_molarity(ref_w, charge)
    print("Reading 25 % as a MASS fraction (the basis this plan uses):")
    print(f"  {v_ref:.2f} mL x {RHO_REF} g/mL x 0.25 = {v_ref * RHO_REF * 0.25:.4f} g NH3 "
          f"= {ref_w:.5f} mol -> {target:.3f} M in {charge:.2f} mL   [derived, our target]")

    ref_v = v_ref * 0.25 * RHO_LIQ_NH3
    literal = nh3_molarity(ref_v / M_NH3, charge)
    print("Reading 25 % as a VOLUME of liquid NH3 (the literal (v/v) reading):")
    print(f"  {v_ref:.2f} mL x 0.25 = {v_ref * 0.25:.2f} mL NH3 x {RHO_LIQ_NH3} g/mL = {ref_v:.4f} g "
          f"= {ref_v / M_NH3:.5f} mol -> {literal:.3f} M in {charge:.2f} mL   [derived]")
    print(f"  the two readings differ by x{target / literal:.2f}")
    print()

    print(f"Matched volume from the supplied stock, by assay (w/w basis), for a {charge:.2f} mL charge:")
    print(f"  {'assay':>6} {'NH3':>10} {'as written':>12} {'matched mL':>11} {'excess':>7}")
    for assay in (0.30, 0.315, 0.33):
        mol = moles_from(v_ref, RHO_STOCK, assay)
        need = ref_w * M_NH3 / (RHO_STOCK * assay)          # mL of stock carrying ref_w moles
        print(f"  {assay * 100:5.1f}% {mol * M_NH3:9.3f} g {nh3_molarity(mol, charge):11.3f} M "
              f"{need:10.3f} {100 * (mol / ref_w - 1):+6.1f}%")
    need_literal = ref_v / (RHO_STOCK * 0.315)
    make_up = charge - v_fixed - need_literal
    print(f"  if the label is by volume: {need_literal:.3f} mL of the 31.5 % stock "
          f"+ {make_up:.3f} mL extra water, to {charge:.2f} mL ({literal:.3f} M)")
    print()

    print("Sensitivity to the assumed density of the reference (0.907 g/mL):")
    for rho in (0.900, 0.907, 0.914):
        m = nh3_molarity(moles_from(v_ref, rho, 0.25), charge)
        print(f"  rho = {rho:.3f} -> target {m:.3f} M "
              f"({100 * (m / target - 1):+.1f} % against 0.907)")
    print()

    nh4oh = 31.0 / M_NH3 * M_NH4OH
    print(f"31 g NH3 per 100 g solution is {nh4oh:.2f} g NH4OH per 100 g "
          f"({nh4oh:.0f} % when read on the NH4OH basis).")


if __name__ == "__main__":
    main()
