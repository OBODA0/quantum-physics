# Experiment steps

**Nothing here is measured.** There is no cuvette and no UV lamp at home, so the home part produces no
measurement of any kind: the dispersion is the form the sample is handed over in, not a sample to be
read. Every UV-Vis and PL number comes from the TA's session, with the TA's cuvette and instruments.

**The vessel is a wide-mouth microwave-safe cup** — a cup or glass of at least 16 mL, ideally 50–100 mL —
holding a **4.00 mL** charge, 0.10 of the published 40 mL. The wide mouth is the point: between bursts
the door opens and the charge is stirred, which a 4 mL tube does not allow. The same 800 W over 4.0 g
is **200 W/g** against the source's 22.5 W/g (its 900 W useful into its 40 g), so the charge is heated
more gently than the paper's and can be watched rather than trusted.

## Tuesday 8 December

1. **18:30** — Label three **4 mL tubes “settle”** and three **“handover”**, one pair per run. Create `data/2026-12-08-synthesis/log.md`.
2. **18:50** — Strain **6.5 mL lemon + 0.65 mL onion** through a coffee filter. The day needs 6.00 mL of lemon and 0.60 mL of onion in the charges plus 0.50 and 0.05 mL in the trial; the rest is what the filter keeps back.
3. **19:05** — **Trial: 1.00 mL** — **0.500 mL lemon + 0.050 mL onion + 0.200 mL water + 0.201 mL ammonia stock + 0.049 mL make-up water**, in the cup. Cup alone in the oven, centred, clear of the walls.
4. **19:15** — Heat the trial: **10 s on, open the door, stir, vent, 10 s off**, then 5 s at a time **until the liquid is gone and the residue turns dark brown to black**. That total on-time is **t_dry**, and it is the clock for the whole series. Write t_dry, the foam peak and the colour after each step. Wash and dry the cup. Discard the trial.

**The endpoint sets the clock.** t_dry is measured on the 1.00 mL trial; the 4.00 mL charge takes
**t_prod ≈ 4 × t_dry**, because 4.00 mL is four times that volume at the same coupling. The three rungs
are **0.65 / 1.00 / 1.35 × t_prod** — just past dryness, the endpoint, and well past the char. The
clock is read at the door, so its resolution is one burst: if the liquid is already gone at the first
10 s opening, t_dry is **10 s**, so t_prod is **40 s** and the rungs are **26 / 40 / 54 s** — taken
from that, not from a row below.

**Read the ladder off this table, not off a calculator:**

| t_dry | t_prod = 4 × t_dry | A, 0.65 × t_prod | B, 1.00 × t_prod | C, 1.35 × t_prod |
|---|---|---|---|---|
| 4 s | 16 s | 10 s | 16 s | 22 s |
| 5 s | 20 s | 13 s | 20 s | 27 s |
| 6 s | 24 s | 16 s | 24 s | 32 s |
| 7 s | 28 s | 18 s | 28 s | 38 s |
| 8 s | 32 s | 21 s | 32 s | 43 s |

Between rows, take the row above and write that: rounding up keeps the rung a lower bound rather than
turning the endpoint into an under-heated run.

**Why 4.00 mL.** 4.00 mL is exactly 0.10 of the published 40 mL, so every volume is a tenth and the
proportions are untouched: 2.00 lemon : 0.20 onion : 0.80 water : 0.805 ammonia stock, and the NH₃
concentration is **3.33 M — the same 3.33 M as the published route's**. That is the feature: a
concentration transfers with scale, an energy does not. The power density is 800 W / 4.0 g = **200 W/g**
against the source's 22.5 W/g, half the 400 W/g a 2.00 mL tube charge would have taken. Drying 4.0 mL
takes 4.0 × 4.18 × 80 J to reach 100 °C plus 4.0 × 2260 J to vaporise it = **10.4 kJ**, which is about
**13 s** if all 800 W coupled and **26 s** at 50 %. So t_prod should land between those two numbers, and
the table's 16–32 s sits exactly there; a t_dry far outside 4–8 s means the coupling is not what the
label says, and the log should say so.

5. **19:35** — Fix the charge once, for all three runs — the same charge in each, or the series is not comparable — and write each tube's seconds on the tube now:
   - **4.00 mL** (scale 0.10 of the published 40 mL): lemon **2.00** + onion **0.20** + vessel water **0.80** + **0.805 mL ammonia stock + 0.195 mL water**. On-times **0.65 / 1.00 / 1.35 × 4 × t_dry**, taken from the table above.

   The dose assumes the label reads NH₃ **by mass (% w/w)**; a %NH₄OH or v/v label needs a different
   volume, and `synthesis/synthesis-day-plan.md` §5a carries that arithmetic. By assay, stock + make-up
   water, each pair closing the charge exactly:

   | charge | 30 % | 31.5 %, the label | 33 % |
   |---|---|---|---|
   | 4.00 mL | 0.845 + 0.155 | **0.805 + 0.195** | 0.769 + 0.231 |
   | 1.00 mL trial | 0.211 + 0.039 | **0.201 + 0.049** | 0.192 + 0.058 |

   **The ammonia budget:** three runs take 3 × 0.805 = 2.415 mL and the trial 0.201 mL, so the day uses
   **2.62 mL of the 12.5 mL** in hand — 21 % of it. The ammonia is not the binding constraint.

   **The on-times are calibrated, not dosed.** 800 W is the oven's rated output into a ~1 kg water load
   (IEC 60705) and this charge is 4 g, so t_prod = 4 × t_dry is the time this oven needs to reach the
   endpoint, never a dose carried across from the paper. If rung B comes out pale — still liquid at its
   on-time, or a brown rather than a black residue — multiply all three on-times by the same single
   factor and run the series again, recording that factor in the log: the 0.65 / 1.00 / 1.35 spacing
   survives, and no absolute dose is chased.
6. **19:45** — **Rung A, short run**: the 4.00 mL charge in the cup, then 0.65 × t_prod (10 s if t_dry = 4 s, 21 s if t_dry = 8 s) in 10 s bursts. Just past dryness. Stand 10 min, then disperse and filter it into tube A “settle”.
7. **20:15** — **Rung B, middle run**: the same charge, 1.00 × t_prod (16 s to 32 s). The published endpoint: liquid gone, residue clearly charred. Stand 10 min, then disperse and filter into tube B.
8. **20:45** — **Rung C, long run**: the same charge, 1.35 × t_prod (22 s to 43 s). Well past the char. Stand 10 min, then disperse and filter into tube C.
9. **21:15** — **Disperse, and filter on Tuesday — never twice.** Add water until the **cup reads 4.0 mL total**, not 4.0 mL added, because most of the charge has boiled off; then filter the **whole cup** through a **small, pre-wetted paper filter** into that sample's labelled 4 mL tube. Expect about **3.2 mL recovered**; write the reading and the recovery in the log. Charred grit and pulp stay on the paper. This is the filtration step drawn in **Fig. 1** of the paper, between heating and centrifugation — its Methods section does not describe one (§2.2 separates the solid by centrifugation), and this card follows the figure. **Cool first** — never filter hot ammonia solution.
10. **22:30** — All three tubes in the fridge, 4 °C, dark, to settle. **22:30 to 13:30 Wednesday is 15 h**, and each tube's settle is the hours between its own fridge-in time and the pour-off, so write those hours in the log — not a nominal 16 h.

Every run: **10 s on, open the door, stir with the cup's own spoon, vent, 10 s off** — the stir is what
the cup buys. **If foam climbs, shut the door and let it fall**, then resume; never stir a climbing head.
**One cup in the oven at a time**, centred on the turntable and clear of the walls. The cup is at least
16 mL for a 4.00 mL charge, so at least 4× headroom, and a boil-over runs into the cup rather than the
oven floor. Stop at the endpoint: never keep heating a cup that is already dry, because a dry residue
chars on and can ignite.

Behind schedule: drop the **long** run and keep B and A — the endpoint plus a run just past dryness still
shows whether the char moves the emission. The trial is not droppable — it decides the clock.

## Wednesday 9 December

11. **13:30** — **Pour the top off each settling tube into its labelled handover tube**: about **3 mL**, inside the 4 mL limit, with the few millimetres of sediment left behind. **No second filtration** — it was done on Tuesday, and the paper takes liquid with it.
12. **13:45** — Hold each handover tube up to the light. Cloudy means settling was incomplete: let that one stand longer and hand it over late in the same tube. Write which happened in the log.
13. **14:00** — Photograph the three handover tubes under **white light**, one frame, same distance and exposure. Write each colour in the log. There is no 365 nm source, so no UV photograph exists.
14. **14:45** — Print the log and one page: what varied, what was fixed, 800 W, the 4.00 mL charge, the isolation actually used, and the two sentences that **no 365 nm photograph was taken** and that **nothing was measured at home**.
15. **15:30** — Leave. Three tubes + the page + the log at the door by **15:45**.

## Ask her, in person

1. Can these three be centrifuged at 6000 rpm this week?
2. Are 0.22 µm syringe filters available?
3. Which day can the UV-Vis + PL session happen, and may both sessions be used?
4. Can you photograph the vials under the laboratory's 365 nm lamp during the measurement session?

## Write in the log, per run

Run ID · the 4.00 mL charge as read at the cup, with its juice, vessel water and ammonia volumes **and
the assay on the bottle** · cup · oven power · burst pattern · **t_dry, and the planned versus the
actual on-time** · colour · foam · failures · the dispersion volume read at the cup and the volume
recovered after filtration · filtration notes and whether the filtrate was clear · fridge-in time and
settle hours · that no 365 nm photograph was taken and that nothing was measured at home.
