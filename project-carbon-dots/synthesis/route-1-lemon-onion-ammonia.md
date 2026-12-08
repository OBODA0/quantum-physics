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
| Is the ammonia handled away from people, not in a kitchen without ventilation? | 0.805 mL of our 30–33 % stock per run, in a hot microwave, releases strong vapour | instructor meeting |
| What is our microwave's rated power? | the recipe is 1450 W for 6 min; a 800 W oven gives a different product | label on the oven |
| Does the TA lab have a 6000 rpm centrifuge and 0.22 um filters? | both are in our isolation; dialysis is skipped by decision | ask at booking, ticket #23 |

If the first answer is no, this route is dead and we fall to rank 2 or 3. Do not buy the lemon yet.

## 1. Shopping list

| Item | Amount | Note |
|---|---|---|
| Lemons | 1 | juiced to 2.00 mL per run plus 0.50 mL for the trial — 6.5 mL of juice; strain the pulp |
| Onion | 1 | 0.20 mL of juice per run plus 0.05 mL for the trial — 0.65 mL of juice |
| Ammonium hydroxide, the supplied stock (**30–33 % w/w NH₃**) | 12.5 mL, in hand | the reference calls for 25 % (v/v); the dose is matched to it in `synthesis-day-plan.md` §5a — **0.805 mL per run**, not 1.0 mL, and the day uses 2.62 mL of the 12.5 mL. **Lab reagent, not household cleaner** (that is 5–10 %) |
| Deionized water | about 20 mL | from the lab, in hand: 3 × (0.80 + 0.195) mL in the charges, then the water that brings each cup up to a **4.0 mL reading** (3.5–4 mL per sample, since most of the charge boils off) — the dispersion is 4.0 mL *read*, not 4.0 mL added |
| Quinine sulfate | a few mg | QY standard, the lab should have it |
| 0.1 mol/L H2SO4 | 50 mL | solvent for the standard |
| Syringe filter, 0.22 um | 2 | lab; replaces dialysis |
| **Wide-mouth microwave-safe cup or glass**, at least 16 mL, ideally 50–100 mL | 1 | the reaction vessel: 4.00 mL in it, wide enough to stir between bursts and deep enough that a boil-over stays inside. Household; nothing is bought for it |
| **4 mL** screw-cap polypropylene tubes | 6 | three receive and settle Tuesday's filtrate, three are the handover. The cup takes the heat, so no tube does, and the tubes are what the sample is settled in and poured from |
| Gloves, goggles | | ammonia |

## 2. Synthesis day (TA session 1)

1. Juice the lemons, strain out the pulp, measure **2.00 mL**.
2. Juice the onion, strain, measure **0.20 mL**.
3. In the **wide-mouth cup**, mix the juice, **0.80 mL deionized water** and **0.805 mL of the supplied
   30–33 % ammonium hydroxide plus 0.195 mL extra water** — **4.00 mL total**, exactly 0.10 of the
   published 40 mL. At 30 % the pair is 0.845 + 0.155 and at 33 % it is 0.769 + 0.231; the make-up water
   closes the sum in each case (`tools/ammonia_match.py --charge 4.0`). That is the dose matched to the
   reference's 25 % (v/v), and it holds the NH₃ at **3.33 M — the same 3.33 M as the published route's**,
   because a concentration does not scale. The arithmetic and the basis it assumes are in
   `synthesis-day-plan.md` §5a. If the label states NH₃ by volume rather than by mass, the matched volume
   is 0.542 mL of stock plus 0.458 mL extra water, again to 4.00 mL — record which one was used.
4. Microwave. The reference is **1450 W for 6 min**, but that wattage is the appliance's label
   (Brastemp BMS45BBBNA, 1400 W nominal / 900 W useful) and the 6 min drives 40 mL to dryness and chars
   the residue, so what transfers is the **endpoint**, not an energy dose: 40 g of charge takes 103.8 kJ
   to dry, and the paper's rating × timer is 5.03× that. Our oven is an Arçelik MD 820 rated at **800 W
   of microwave output** (1200 W drawn), so the 4.00 mL charge runs at **800 W / 4.0 g = 200 W/g**
   against the source's 22.5 W/g. The cup stands **centred on the turntable and clear of the walls**,
   never covered, and is heated in **10 s bursts with a stir and a vent between them**; if the foam
   climbs, the door is shut and it is left to fall before the next burst. The run stops at the endpoint,
   when the liquid is gone and the residue is dark brown to black. Record the power and the total
   on-time, never the time alone. **[ours]** the **1.00 mL** trial in the same cup, in 10 s bursts then
   5 s at a time, measures **t_dry** — the on-time at which the liquid is gone and the residue turns dark
   brown to black — and the 4.00 mL charge needs about **4 × t_dry** at the same coupling, so the three
   runs take **0.65 / 1.00 / 1.35 × that**: t_dry 4 s → 16 s → 10 / 16 / 22 s, t_dry 8 s → 32 s →
   21 / 32 / 43 s, with the whole readiness table in `synthesis-day-plan.md` §4a so nothing is multiplied
   at the bench. All else identical, so the varied parameter is on-time past dryness. Those on-times are
   lower bounds, because 800 W is rated into a ~1 kg load, and if rung B comes out pale all three are
   multiplied by one recorded factor. The trial fixes the **clock**. The **cup** is what keeps the foam
   safe — 4.00 mL in at least 16 mL is 4× headroom, and its wide mouth is what lets the charge be stirred
   — and the 10 s burst is the safeguard if the head climbs anyway.
5. Let it cool to room temperature, about 10 min. A brownish-black solid has formed.
6. Add water until the **cup reads 4.0 mL total** — not 4.0 mL added, because most of the charge has
   boiled off — then filter the **whole cup** through a **small pre-wetted paper** into that sample's
   labelled 4 mL tube. About **3.2 mL is recovered**, and the tube is what the sample settles in.
   **[ours]** The dispersion exists so the sample can be settled, filtered and handed over as a liquid;
   nothing is measured at home, because there is no cuvette and no UV lamp, so every optical number comes
   from the TA's session with the TA's cuvette and instruments.

> **Home run, 2026-12-08:** steps 7–9 below are replaced for this week — no centrifuge, no 0.22 µm
> filter, no evaporation to powder. The cup is filtered on Tuesday after cooling, into the sample's
> labelled tube; the **filtrate** settles **15 h at 4 °C** in that tube, and on Wednesday its clear top —
> about 3 mL — is poured off into a second labelled handover tube, leaving the sediment behind. That order
> is the one the paper's Fig. 1 draws, a filtration between heating and centrifugation, which its Methods
> section does not describe. `synthesis-day-plan.md` §8 is the procedure actually followed; steps 7–9
> remain here as the procedure for a session that has the kit.

7. Centrifuge at **6000 rpm for 30 min**; keep the supernatant, discard the pellet.
8. **Dialysis is skipped** (decision of 2026-12-02). Pass the supernatant through a **0.22 um syringe
   filter** instead. Particulates are gone; the unreacted molecules are not, so the number we measure
   is crude and undialysed. The published 23.6 % was measured after dialysis and is not comparable.
9. Evaporate to dryness (rotary evaporator, or 60 C oven), weigh the powder, record the mass.
10. Redisperse in deionized water at a known concentration, store at **4 C** in the dark.

Batch plan for the session: one **1.00 mL** trial in the cup that fixes the clock, then three **4.00 mL**
charges at 0.65 / 1.00 / 1.35 × 4 × t_dry — 10 / 16 / 22 s at t_dry 4 s, 21 / 32 / 43 s at t_dry 8 s —
one cup washed between them, three microwave runs, three filtration steps, one centrifuge cycle each if
the lab is open.

## 3. Characterisation day (TA session 2)

Everything in this section happens in the TA's session, with the TA's cuvette and the TA's lamps: the
home part measures nothing, and the dispersion handed over is a liquid to be settled and filtered in
its own tube, not a sample that was read anywhere.

11. UV-Vis, 200-800 nm, on a diluted aliquot in the TA's cuvette; note the absorption shoulder near
    270-280 nm.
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
| Oven too weak | pale yellow liquid, little solid, at the on-time the trial predicted | keep heating in 5 s steps to the endpoint, record the extra time, and multiply all three on-times by that one factor; do not chase 1450 W |
| Too much ammonia, or a cup charged past 4.00 mL | violent foaming, foam up the cup's wall | shut the door and let it fall, resume in 5 s bursts, and add the ammonia last; if it climbs twice, stop and re-charge 4.00 mL in a clean cup |
| No dialysis | signal may include molecular by-products; yield is an upper bound | say so in the paper, and state that the emission is not attributable to dots over those by-products |
| Evaporation to dryness | sticky film, hard to weigh | weigh the film in the flask, subtract the tare |
| Inner filter effect | QY comes out absurdly high | dilute until absorbance < 0.05 |
