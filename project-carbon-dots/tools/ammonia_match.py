#!/usr/bin/env python3
"""Print the ammonia dose arithmetic behind `synthesis/synthesis-day-plan.md` §5a.

The point of this script is that the published paper fixes only 40 mL, 6 min and 1450 W: it
publishes no assay basis, no density and no molarity. Everything below that is not in the paper
is labelled as derived, so no number here can drift into being called "published".

    python3 project-carbon-dots/tools/ammonia_match.py
"""
from __future__ import annotations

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


def nh3_molarity(mol: float) -> float:
    return mol / (V_TOTAL / 1000.0)


def main() -> None:
    print("The paper fixes: 40 mL total, 6 min, 1450 W. It publishes NO molarity.")
    print()

    ref_w = moles_from(V_REF, RHO_REF, 0.25)
    target = nh3_molarity(ref_w)
    print("Reading 25 % as a MASS fraction (the basis this plan uses):")
    print(f"  10.0 mL x {RHO_REF} g/mL x 0.25 = {V_REF * RHO_REF * 0.25:.4f} g NH3 "
          f"= {ref_w:.5f} mol -> {target:.3f} M in 40 mL   [derived, our target]")

    ref_v = V_REF * 0.25 * RHO_LIQ_NH3
    literal = nh3_molarity(ref_v / M_NH3)
    print("Reading 25 % as a VOLUME of liquid NH3 (the literal (v/v) reading):")
    print(f"  10.0 mL x 0.25 = 2.50 mL NH3 x {RHO_LIQ_NH3} g/mL = {ref_v:.4f} g "
          f"= {ref_v / M_NH3:.5f} mol -> {literal:.3f} M in 40 mL   [derived]")
    print(f"  the two readings differ by x{target / literal:.2f}")
    print()

    print("Matched volume from the supplied stock, by assay (w/w basis):")
    print(f"  {'assay':>6} {'NH3/10mL':>10} {'as written':>12} {'matched mL':>11} {'excess':>7}")
    for assay in (0.30, 0.315, 0.33):
        mol = moles_from(V_REF, RHO_STOCK, assay)
        need = ref_w * M_NH3 / (RHO_STOCK * assay)          # mL of stock carrying ref_w moles
        print(f"  {assay * 100:5.1f}% {mol * M_NH3:9.3f} g {nh3_molarity(mol):11.3f} M "
              f"{need:10.3f} {100 * (mol / ref_w - 1):+6.1f}%")
    need_literal = ref_v / (RHO_STOCK * 0.315)
    make_up = V_TOTAL - V_FIXED - need_literal
    print(f"  if the label is by volume: {need_literal:.2f} mL of the 31.5 % stock "
          f"+ {make_up:.2f} mL extra water, to {V_TOTAL:.1f} mL ({literal:.3f} M)")
    print()

    print("Sensitivity to the assumed density of the reference (0.907 g/mL):")
    for rho in (0.900, 0.907, 0.914):
        m = nh3_molarity(moles_from(V_REF, rho, 0.25))
        print(f"  rho = {rho:.3f} -> target {m:.3f} M "
              f"({100 * (m / target - 1):+.1f} % against 0.907)")
    print()

    nh4oh = 31.0 / M_NH3 * M_NH4OH
    print(f"31 g NH3 per 100 g solution is {nh4oh:.2f} g NH4OH per 100 g "
          f"({nh4oh:.0f} % when read on the NH4OH basis).")


if __name__ == "__main__":
    main()
