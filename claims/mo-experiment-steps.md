# Claim — experiment steps at 800 W, continuous

- **Owner:** mo
- **Files:**
  - `project-carbon-dots/experiment-steps.md`
- **Branch:** `mo/drop-c0` (PR #142)
- **Opened:** 2026-12-09 01:30

## Task

Rewrite the bench card for the setting change from 320 W to 800 W and the change from burst heating to
continuous heating, both decided at 01:10 on 9 December 2026.

## What changes and why

1. **320 W → 800 W for all five samples.** At 320 W the C0 charge dried at t_d = 230 s, i.e. 31.1 kJ
   delivered in 230 s = 0.135 kW, or 41 % of the dial's 0.32 kW. That stretched the on-times to
   7:10 / 9:35 / 12:00 / 15:35 and put 29 minutes of dry-hot residue in the vessel across the series. A
   thin soda-lime tumbler **fractured at 11:50** of the C0 run, after about 8 minutes dry. No ammoniated
   sample existed before the change, so the series stays uniform.
2. **Bursts → continuous for every run, including A–D.** The published protocol being scaled is a single
   continuous 6-minute ramp; and every door opening vents the cavity's ammonia at chest height, so a
   bursted run of 15–16 openings loses a material fraction of the charge's 0.68 g of NH₃ and unpaired
   C0 from C on ammonia dose.
3. **New vessel section (§2).** Borosilicate or plain thick ceramic, no metallic glaze, pre-warmed, never
   water into a hot vessel, checked for cracks after every run.
4. **New §0** recording the two changes and the fracture that forced them.
5. **t_d prediction 90–150 s**, replacing the 97 s figure, and the rung prediction table moved to
   t_d = 110 s.
6. **New paragraph on C0 vs C temperature.** The two charges have boiling points about 2 K apart
   (ΔT_b = K_b × m = 0.512 × 3.3), and after dryness neither residue temperature is measurable. The card
   states that C0 is matched on volume, vessel, setting and duration but **not on composition**, and
   claims no temperature control.
7. **Stop rule** `not visibly dry by 4:00` → `by 3:00`, consistent with the setting change.
8. **Log fields** gain the vessel material, "continuous", and every door opening with its reason.

## Release

Delete this file in the push that finishes the work.
