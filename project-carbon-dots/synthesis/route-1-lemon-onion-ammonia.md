# Route 1, step by step: lemon + onion + ammonia

Source: Monte-Filho et al., *J. Pharm. Anal.* 2019, `10.1016/j.jpha.2019.02.003`. Full text in
`literature/pdfs/lemon/montefilho2019_Synthesis-of-highly-fluoresc.txt` (section 2.3).
Published result: 23.6 % QY, 6.15 nm average, excitation-independent emission near 470 nm.

**Decided 2026-12-02: this is the route, with dialysis skipped.** The consequences are in
`../experiment-plan.md`; the short version is that our quantum yield will be crude and undialysed and
must never be printed next to 23.6 % without that sentence.

Everything below is either quoted from that section or is our own operational choice, marked **[ours]**.

## 0. Before anything is bought

| Question | Why it blocks | Where the answer goes |
|---|---|---|
| May we use one lab reagent (25 % ammonia)? | the route does not exist without it | instructor meeting, ticket #21 |
| Is 25 % ammonia handled in a fume hood, not a kitchen? | 10 mL of it in a hot microwave releases strong vapour | instructor meeting |
| What is our microwave's rated power? | the recipe is 1450 W for 6 min; a 800 W oven gives a different product | label on the oven |
| Does the TA lab have a 6000 rpm centrifuge and 0.22 um filters? | both are in our isolation; dialysis is skipped by decision | ask at booking, ticket #23 |

If the first answer is no, this route is dead and we fall to rank 2 or 3. Do not buy the lemon yet.

## 1. Shopping list

| Item | Amount | Note |
|---|---|---|
| Lemons | 1 | juiced to 2.00 mL per tube plus 0.50 mL for the trial; strain the pulp |
| Onion | 1 | 0.20 mL of juice per tube plus 0.05 mL for the trial |
| Ammonium hydroxide, the supplied stock (**30–33 % w/w NH₃**) | 12.5 mL, in hand | the reference calls for 25 % (v/v); the dose is matched to it in `synthesis-day-plan.md` §5a — 0.81 mL per tube, not 1.0 mL, and the day uses 2.63 mL of the 12.5 mL. **Lab reagent, not household cleaner** (that is 5–10 %) |
| Deionized water | about 35 mL | from the lab, in hand |
| Quinine sulfate | a few mg | QY standard, the lab should have it |
| 0.1 mol/L H2SO4 | 50 mL | solvent for the standard |
| Syringe filter, 0.22 um | 2 | lab; replaces dialysis |
| 10 mL screw-cap polypropylene tubes | 4 | the reaction vessel and the sample bottle both; the charge is 4.00 mL |
| Heat-resistant mug, deeper than a tube | 1 | the tubes stand in it, in water, and are never capped |
| Gloves, goggles | | ammonia |

## 2. Synthesis day (TA session 1)

1. Juice the lemons, strain out the pulp, measure **2.00 mL**.
2. Juice the onion, strain, measure **0.20 mL**.
3. In a 10 mL tube, mix lemon juice, onion juice, **0.80 mL deionized water** and
   **0.81 mL of the supplied 30–33 % ammonium hydroxide plus 0.19 mL extra water** — **4.00 mL total**.
   That is the dose matched to the reference's 25 % (v/v) at 0.10 scale; the arithmetic and the basis it
   assumes are in `synthesis-day-plan.md` §5a. If the label states NH₃ by volume rather than by mass,
   the matched volume is 0.542 mL of stock plus 0.458 mL extra water, again to 4.00 mL — record which
   one was used.
4. Microwave. The reference is **1450 W for 6 min** (522 kJ for 40 mL, i.e. 13.05 kJ per mL); our oven
   is an Arçelik MD 820 rated at **800 W of microwave output** (1200 W drawn), so a 4.0 mL charge needs
   **52.2 kJ — 66 s of on-time** at the published dose. The tube stands in a mug of water, uncapped, and
   is heated in **20 s bursts with a vent between them**; record the power and the total on-time, never
   the time alone. **[ours]** three tubes at 64 / 101 / 138 % of that dose — **42 / 66 / 90 s** — all
   else identical, so the varied parameter is the heating time. Those seconds are lower bounds, because
   800 W is rated into a ~1 kg load; the 1.0 mL trial runs first and sets the middle on-time, and the
   three labels are written from what it gives. The arithmetic and its caveats are in
   `synthesis-day-plan.md` §4a.
5. Let it cool to room temperature. A brownish-black solid has formed.
6. Disperse the solid in **10 mL deionized water**, in the same tube.

> **Home run, 2026-12-08:** steps 7–9 below are replaced for this week — no centrifuge, no 0.22 µm
> filter, no evaporation to powder. The batch settles 16 h at 4 °C, is decanted below the top two
> thirds and paper-filtered, and is handed over as a dispersion. `synthesis-day-plan.md` §8 is the
> procedure actually followed; steps 7–9 remain here as the procedure for a session that has the kit.

7. Centrifuge at **6000 rpm for 30 min**; keep the supernatant, discard the pellet.
8. **Dialysis is skipped** (decision of 2026-12-02). Pass the supernatant through a **0.22 um syringe
   filter** instead. Particulates are gone; the unreacted molecules are not, so the number we measure
   is crude and undialysed. The published 23.6 % was measured after dialysis and is not comparable.
9. Evaporate to dryness (rotary evaporator, or 60 C oven), weigh the powder, record the mass.
10. Redisperse in deionized water at a known concentration, store at **4 C** in the dark.

Batch plan for the session: one 1.0 mL trial that sets the middle on-time, then three 4.0 mL tubes at
0.64, 1.01 and 1.38 of it — three microwave runs, three tubes, one centrifuge cycle each.

## 3. Characterisation day (TA session 2)

11. UV-Vis, 200-800 nm, on a diluted aliquot; note the absorption shoulder near 270-280 nm.
12. Fluorescence: emission spectrum at 380 nm excitation; then an excitation series (320-420 nm) to
    show whether the emission peak moves. The paper reports excitation-independent behaviour.
13. Quantum yield against quinine sulfate in 0.1 M H2SO4 (QY = 0.54):
    - five dilutions of sample and five of standard,
    - keep absorbance **below 0.05** at 380 nm,
    - integrate each emission spectrum, plot integrated intensity against absorbance,
    - QY = 0.54 x (slope sample / slope standard).
14. Ask the TA for FTIR and, if the microscope is free, a TEM grid; both appear in the paper and one
    of them lifts the paper above "we made something that glows".
15. Photograph the three tubes side by side under white light, same distance and exposure, and record
    the colour of each. **[ours, home run]** The 365 nm photograph is replaced by this one because no UV
    source is available; the handover page states that no 365 nm photograph was taken, and the paper's
    emission figure comes from the PL spectrum, not from a photograph.

## 4. Paperwork, same week

16. Every number into the lab notebook with date, batch, instrument and settings.
17. Raw files into the repo under a dated folder; one provenance row per measurement.
18. Compare our QY, size and emission with 23.6 %, 6.15 nm and the reported peak; state honestly
    whether we reproduced it.

## What can go wrong, and the tell

| Failure | What you see | Fix |
|---|---|---|
| Oven too weak | pale yellow liquid, little solid | longer time, record it; do not chase 1450 W |
| Too much ammonia | violent foaming, foam at the cap, a bulge | charge 4.00 mL in a 10 mL tube, vent at every burst, and add the ammonia last |
| No dialysis | signal may include molecular by-products; yield is an upper bound | say so in the paper, and state that the emission is not attributable to dots over those by-products |
| Evaporation to dryness | sticky film, hard to weigh | weigh the film in the flask, subtract the tare |
| Inner filter effect | QY comes out absurdly high | dilute until absorbance < 0.05 |
