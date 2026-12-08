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
| Lemons | 4-5 | juiced to 20 mL per batch; strain the pulp |
| Onion | 1 | 2 mL of juice per batch |
| Ammonium hydroxide, the supplied stock (**30–33 % w/w NH₃**) | 30 mL | the reference calls for 25 % (v/v); the dose is matched to it in `synthesis-day-plan.md` §5a — 8.1 mL per batch, not 10.0 mL. **Lab reagent, not household cleaner** (that is 5–10 %) |
| Deionized water | 1 L | from the lab |
| Quinine sulfate | a few mg | QY standard, the lab should have it |
| 0.1 mol/L H2SO4 | 50 mL | solvent for the standard |
| Syringe filter, 0.22 um | 2 | lab; replaces dialysis |
| Erlenmeyer flask, 250 mL | 1 | must be microwave-safe borosilicate |
| Gloves, goggles | | ammonia |

## 2. Synthesis day (TA session 1)

1. Juice the lemons, strain out the pulp, measure **20.0 mL**.
2. Juice the onion, strain, measure **2.0 mL**.
3. In the 250 mL Erlenmeyer, mix lemon juice, onion juice, **8.0 mL deionized water** and
   **8.1 mL of the supplied 30–33 % ammonium hydroxide plus 1.9 mL extra water**. That is the dose
   matched to the reference's 25 % (v/v); the arithmetic and the basis it assumes are in
   `synthesis-day-plan.md` §5a. If the bottle's label states NH₃ by volume rather than by mass, the
   matched volume is 5.42 mL of stock plus 4.58 mL extra water, again to 40.0 mL — record which one
   was used.
4. Microwave. The reference is **1450 W for 6 min** (522 kJ). Our oven is an Arçelik MD 820 rated at
   **800 W of microwave output** (1200 W drawn), so the same dose is **11 min of on-time**, delivered in
   2-min bursts with 1-min pauses. The mixture foams and darkens; record the power and the total
   on-time, never the time alone. **[ours]** three batches: 7, 11 and 15 min on-time — 64 / 101 / 138 %
   of the reference dose — all else identical, so the varied parameter is the heating time. The
   arithmetic and its two caveats are in `synthesis-day-plan.md` §4a.
5. Let it cool to room temperature. A brownish-black solid has formed.
6. Disperse the solid in **100 mL deionized water**.

> **Home run, 2026-12-08:** steps 7–9 below are replaced for this week — no centrifuge, no 0.22 µm
> filter, no evaporation to powder. The batch settles 16 h at 4 °C, is decanted below the top two
> thirds and paper-filtered, and is handed over as a dispersion. `synthesis-day-plan.md` §8 is the
> procedure actually followed; steps 7–9 remain here as the procedure for a session that has the kit.

7. Centrifuge at **6000 rpm for 30 min**; keep the supernatant, discard the pellet.
8. **Dialysis is skipped** (decision of 2026-12-02). Pass the supernatant through a **0.22 um syringe
   filter** instead. Particulates are gone; the unreacted molecules are not, so the number we measure
   is crude and undialysed. The published 23.6 % was measured after dialysis and is not comparable.

   Run the **control batch** on the same day: same recipe with the 10 mL of ammonia replaced by 10 mL
   of water, microwave 6 min. It shows how much of the glow is ammonia chemistry rather than dots.
9. Evaporate to dryness (rotary evaporator, or 60 C oven), weigh the powder, record the mass.
10. Redisperse in deionized water at a known concentration, store at **4 C** in the dark.

Batch plan for the session: three time points (4, 6, 8 min) plus the no-ammonia control at 6 min —
four microwave runs, four flasks, one centrifuge cycle each.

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
15. Photograph the three batches side by side under a 365 nm lamp.

## 4. Paperwork, same week

16. Every number into the lab notebook with date, batch, instrument and settings.
17. Raw files into the repo under a dated folder; one provenance row per measurement.
18. Compare our QY, size and emission with 23.6 %, 6.15 nm and the reported peak; state honestly
    whether we reproduced it.

## What can go wrong, and the tell

| Failure | What you see | Fix |
|---|---|---|
| Oven too weak | pale yellow liquid, little solid | longer time, record it; do not chase 1450 W |
| Too much ammonia | violent foaming, spill | use a flask three times the volume; add ammonia last |
| No dialysis | signal may include molecular by-products; yield is an upper bound | say so in the paper, and lean on the control batch |
| Evaporation to dryness | sticky film, hard to weigh | weigh the film in the flask, subtract the tare |
| Inner filter effect | QY comes out absurdly high | dilute until absorbance < 0.05 |
