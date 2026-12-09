# Route 1, step by step: lemon + onion + ammonia

Source: Monte-Filho et al., *J. Pharm. Anal.* 2019, `10.1016/j.jpha.2019.02.003`. Full text in
`literature/pdfs/lemon/montefilho2019_Synthesis-of-highly-fluoresc.txt` (section 2.3).
Published result: 23.6 % QY, 6.15 nm average, excitation-independent emission near 470 nm.

**Decided 2026-12-02: this is the route, with dialysis skipped.** The consequences are in
`../experiment-plan.md`; the short version is that our quantum yield will be crude and undialysed and
must never be printed next to 23.6 % without that sentence.

> **Superseded 9 December 2026.** **The run of record is 2.00 mL of charge at 800 W in the TA's 4 mL
> sample tubes** — C0 (no ammonia) plus A / B / C / D at 56 / 75 / 93 / 122 s. Two household vessels
> fractured on the 12.00 mL / 320 W procedure described in the body of this file. **Everything below
> is kept as the materials accounting of that withdrawn scale** — a glass vessel, a 12.00 mL charge, a
> 50.00 mL mix, 320 W and 20 s bursts — and is internally consistent as the 12.00 mL scale, not as the
> tube run. Do not build a tube from this file: the bench card is
> [`../experiment-steps.md`](../experiment-steps.md), and the decision row is the 2026-12-09 entry in
> [`../experiment-plan.md`](../experiment-plan.md). Rationale for the withdrawn scale:
> [`synthesis-day-plan.md`](synthesis-day-plan.md). This file is the procedure at the level
of "what goes into the vessel", not the clock.

Everything below is either quoted from that section or is our own operational choice, marked **[ours]**.

## 0. Before anything is bought

| Question | Why it blocks | Where the answer goes |
|---|---|---|
| May we use one lab reagent (ammonium hydroxide)? | the route does not exist without it | instructor meeting, ticket #21 |
| Is the ammonia handled away from people, not in a kitchen without ventilation? | **2.415 mL of our 30–33 % stock per run**, in a hot microwave, releases strong vapour | instructor meeting |
| What is our microwave's output? | the recipe is 1450 W for 6 min; a different oven gives a different product | **answered: the Arçelik MD 820 delivers at most 800 W and its dial offers 160 / 320 / 480 / 640 / 800 W, so the run uses the 320 W setting** |
| Does the TA lab have a 6000 rpm centrifuge and 0.22 um filters? | both are in our isolation; dialysis is skipped by decision | ask at booking, ticket #23 |

If the first answer is no, this route is dead and we fall to rank 2 or 3. Do not buy the lemon yet.

## 1. Shopping list

| Item | Amount | Note |
|---|---|---|
| Lemons | 3 | 30.00 mL of strained lemon juice is the requirement (5 × 6.00); the juice mix is made at 36.4 mL for the pouring margin, and three lemons give it |
| Onion | 1 | 0.60 mL of juice per sample — 3.00 mL; the juice mix is made at 3.6 mL for the pouring margin |
| Ammonium hydroxide, the supplied stock (**30–33 % w/w NH₃**) | 12.5 mL, in hand | the reference calls for 25 % (v/v); the dose is matched to it in `synthesis-day-plan.md` §5a — **2.415 mL per 12.00 mL charge**, not 3.0 mL, and the 50.00 mL mix carries **10.06 mL** of the stock (50 × 0.2013), which is 80 % of the 12.5 mL. The 10.47 mL this row used to print was underived: 4 × 2.415 = 9.66 and 50 × 0.2013 = 10.06, and neither is 10.47. **Lab reagent, not household cleaner** (that is 5–10 %) |
| Deionized water | about 60 mL | from the lab, in hand: 5.40 mL in C0, 12.44 mL in the 50.00 mL mix, 5 × 5.0 mL of dispersion, 5 × 0.5 mL to wet the paper, about 500 g for the calorimetry |
| Quinine sulfate | a few mg | QY standard, the lab should have it |
| 0.1 mol/L H2SO4 | 50 mL | solvent for the standard |
| Syringe filter, 0.22 um | 2 | lab; replaces dialysis |
| **Glass**, 6 cm internal diameter, 8 cm headroom | 3 | the reaction vessel: a 12.00 mL charge sits 0.4 cm deep in ~226 mL. Household; nothing is bought. Three of them, or one washed between runs |
| **4 mL** screw-cap polypropylene tubes | **5 + spares** | five samples and five tubes exist, with **no spare**; buy a pack before starting. The tube receives 3.7 mL of filtrate, settles it and is handed over |
| Silicone spatula | 1 | scraping the cake; **never metal** |
| Gloves, goggles | | ammonia |

## 2. Synthesis day (TA session 1)

1. Juice the lemons, strain out the pulp, measure **6.00 mL** per sample.
2. Juice the onion, strain, measure **0.60 mL** per sample.
3. **Build the charge juice first, ammonia last.** In the glass (or the jug, for the mix): **6.00 mL
   lemon + 0.60 mL onion + 2.40 mL water**, mixed — then **2.415 mL of the 30–33 % ammonium hydroxide
   added last and slowly, while stirring, with the window open and gloves and goggles on**, then
   **0.585 mL** of make-up water. **12.00 mL total**, 0.30 of the published 40 mL. At 30 % the pair is
   2.535 + 0.465 and at 33 % it is 2.307 + 0.693; the make-up water closes the sum in each case
   (`tools/ammonia_match.py --charge 12.0`). Never add the ammonia to the undiluted juice: the vapour
   spike is immediate. That dose holds the NH₃ at **3.33 M — our matched target on an assumed w/w
   basis; the paper publishes no molarity**, and the literal (v/v) reading would give 2.24 M. The
   arithmetic and the basis are in `synthesis-day-plan.md` §5a. If the label states NH₃ by volume, the
   matched volume is **1.626 mL of stock plus 1.374 mL extra water**, to 12.00 mL — record which was
   used.
4. **Four samples can share one mix; C0 cannot.** The four doped charges are poured from a **50.00 mL**
   mix (27.50 juice mix + 12.44 water + 10.06 stock) — that is four 12.00 mL charges plus a 2 mL pouring
   margin, and the composition per millilitre is the 12.00 mL charge's — made fresh at the start of the
   run and stirred immediately before every 12.00 mL portion, because the pulp settles and free ammonia
   leaves an open vessel. **C0 is its own separate 12.00 mL**, with **2.415 mL of water where the stock
   goes** — a substitution, not an omission: same volume, same water added as water, same clock, no
   nitrogen source.
5. Microwave at **320 W**. The reference is **1450 W for 6 min**, but that wattage is the appliance's
   label (Brastemp BMS45BBBNA, 1400 W nominal / 900 W useful) and its 6 min is the endpoint — 40 mL
   driven to dryness with the residue charred — not a dose. What transfers is the **power density and
   the over-dry ratio**: the paper runs 900 W into 40 g = **22.5 W/g** and heats 3.12× as long as it
   takes to dry; ours is **320 W into 12 g = 26.7 W/g** and **303 s**, which is also 3.12 × the 97 s
   that dries the charge (`synthesis-day-plan.md` §4a). The glass stands **centred on the turntable and
   clear of the walls**, never covered, and is heated in **20 s bursts with a stir and a vent between
   them**; if the foam climbs, the door is shut and it is left to fall before the next burst. **[ours]**
   **[ours]** C0 runs first with the door shut and is watched: the second the visible liquid disappears
   and the residue turns to a dull crust is **t_d**, and the four doped on-times are **1.87 / 2.50 /
   3.12 / 4.06 × t_d**, written on the tubes before the mix is made. All five are past dryness, and D is
   deliberately at 4.06 × drying. At the predicted t_d = 97 s that is 3:02 / 4:03 / 5:04 / 6:35.
6. Let it cool **uncovered on wood, about 10 min**. A brownish-black solid has formed. Never cold water:
   thermal shock cracks soda-lime glass.
7. Add **5.0 mL of water** to the cooled glass, scrape the cake with the **silicone** spatula, and pour
   the whole thing through a **quarter of a coffee filter, pre-wetted with 0.5 mL**, into a **mug**.
   Drain 3–5 min and **never press or squeeze**. Draw **3.7 mL of grit-free filtrate** with a 5 mL
   syringe, **needle off**, into the labelled 4 mL tube: expect about 3.9 mL in the mug. The syringe
   never takes slurry. **[ours]** The dispersion exists so the sample can be settled and handed over as
   a liquid; nothing is measured at home, because there is no cuvette and no UV lamp, so every optical
   number comes from the TA's session with the TA's cuvette and instruments.

> **Home run, 2026-12-08:** steps 8–10 below are replaced for this week — no centrifuge, no 0.22 µm
> filter, no evaporation to powder. The filtrate settles **13–15 h at 4 °C** in the tube it was drawn
> into, and that tube is handed over, its top poured into a spare on Wednesday if the spare tubes
> arrived. That order — filtration before centrifugation — is the one the paper's Fig. 1 draws and its
> Methods section does not describe. `synthesis-day-plan.md` §8 is the procedure actually followed;
> steps 8–10 remain here as the procedure for a session that has the kit.

8. Centrifuge at **6000 rpm for 30 min**; keep the supernatant, discard the pellet.
9. **Dialysis is skipped** (decision of 2026-12-02). Pass the supernatant through a **0.22 um syringe
   filter** instead. Particulates are gone; the unreacted molecules are not, so the number we measure
   is crude and undialysed. The published 23.6 % was measured after dialysis and is not comparable.
10. Evaporate to dryness (rotary evaporator, or 60 C oven), weigh the powder, record the mass.
11. Redisperse in deionized water at a known concentration, store at **4 C** in the dark.

Batch plan for the session: **C0 first** (no ammonia, watched, stopped at 3.12 × its measured drying
time), then the four doped charges at 1.87 / 2.50 / 3.12 / 4.06 × that same t_d — five 12.00 mL charges
at 320 W, one glass per run or one glass washed between every run, five microwave runs, five filtration
steps, five labelled tubes, and one centrifuge cycle each if the lab is open.

## 3. Characterisation day (TA session 2)

Everything in this section happens in the TA's session, with the TA's cuvette and the TA's lamps: the
home part measures nothing, and the dispersion handed over is a liquid to be settled and filtered in
its own tube, not a sample that was read anywhere.

12. UV-Vis, 200-800 nm, on a diluted aliquot in the TA's cuvette; note the absorption shoulder near
    270-280 nm. Five samples: C0, A, B, C, D.
13. Fluorescence: emission spectrum at 380 nm excitation; then an excitation series (320-420 nm) to
    show whether the emission peak moves. The paper reports excitation-independent behaviour.
14. Quantum yield against quinine sulfate in 0.1 M H2SO4 (QY = 0.54):
    - five dilutions of sample and five of standard,
    - keep absorbance **below 0.05** at 380 nm,
    - integrate each emission spectrum, plot integrated intensity against absorbance,
    - QY = 0.54 x (slope sample / slope standard).
15. Ask the TA for FTIR and, if the microscope is free, a TEM grid; both appear in the paper and one
    of them lifts the paper above "we made something that glows".
16. Photograph the five tubes side by side under white light, same distance and exposure, and record
    the colour of each. **[ours, home run]** The 365 nm photograph is replaced by this one because no UV
    source is available; the handover page states that no 365 nm photograph was taken, and the paper's
    emission figure comes from the PL spectrum, not from a photograph.

## 4. Paperwork, same week

17. Every number into the lab notebook with date, batch, instrument and settings.
18. Raw files into the repo under a dated folder; one provenance row per measurement.
19. Compare our QY, size and emission with 23.6 %, 6.15 nm and the reported peak; state honestly
    whether we reproduced it.

## What can go wrong, and the tell

| Failure | What you see | Fix |
|---|---|---|
| Oven under-delivers | the calorimetry reads far below 18.3 K, or C0's t_d lands far above 97 s | the 480 W / 3:22 contingency in `synthesis-day-plan.md` §4a, recorded with the reading; do not stretch the 320 W times |
| Too much ammonia, or a charge drawn past 12.00 mL | violent foaming, foam up the glass | shut the door and let it fall, resume in 5 s bursts, and add the ammonia last; if it climbs twice, stop and re-charge 12.00 mL in a clean glass |
| The mix stands open for hours | the jug has been out since the juice was strained | discard it and make a fresh 50.00 mL; free ammonia leaves an open vessel, so a stale mix is a different charge |
| No dialysis | signal may include molecular by-products; yield is an upper bound | say so in the paper, and state that the emission is not attributable to dots alone |
| Evaporation to dryness | sticky film, hard to weigh | weigh the film in the flask, subtract the tare |
| Inner filter effect | QY comes out absurdly high | dilute until absorbance < 0.05 |
