# Experiment steps

**Nothing here is measured.** There is no cuvette and no UV lamp at home, so the home part produces no
measurement of any kind: the dispersion is the form the sample is handed over in, not a sample to be
read. Every UV-Vis and PL number comes from the TA's session, with the TA's cuvette and instruments.

## Tuesday 8 December

1. **18:30** — Label three **4 mL tubes** for the production runs and one "trial". Create `data/2026-12-08-synthesis/log.md`.
2. **18:50** — Strain **6.5 mL lemon + 0.65 mL onion** through a coffee filter. The day needs 3.25 mL of lemon and 0.325 mL of onion; the rest is what the filter keeps back.
3. **19:05** — **Trial: 0.50 mL** — **0.25 mL lemon + 0.025 mL onion + 0.10 mL water + 0.101 mL ammonia stock + 0.024 mL water**. Tube upright and **uncapped** in a microwave-safe mug holding about 1 cm of water, alone in the oven and clear of the walls.
4. **19:15** — Heat the trial: **10 s on, open the door and vent, 10 s off**, then 5 s at a time **until the liquid is gone and the residue turns dark brown to black**. That total on-time is **t_dry**, and it is the clock for the whole series. Write t_dry, the foam peak and the colour after each step. Discard the trial.

**The endpoint sets the clock.** t_dry is measured on the 0.50 mL trial; the 2.00 mL tubes take
**t_prod ≈ 4 × t_dry**, because 2.00 mL is four times that volume at the same coupling. The three rungs
are **0.65 / 1.00 / 1.35 × t_prod** — just past dryness, the endpoint, and well past the char. The
clock is read at the door, so its resolution is one burst: if the liquid is already gone at the first
10 s opening, t_dry is **10 s** and the ladder is taken from that, not from the 8 s default.

**The foam sets the charge.** Read the trial's foam peak against the tube's graduations and divide it by
the 0.50 mL charge: that is the expansion ratio *r*. A charge is safe while *r* × charge ≤ 3.5 mL,
which keeps 0.5 mL free. So a peak of about **0.9 mL** (*r* = 1.75) means a 2.00 mL charge would foam to
the brim: the three tubes take the **1.50 mL fallback**, which at that *r* foams to 2.6 mL. Above
*r* = 2 no charge of 1.75 mL or more is safe, and the trial cannot predict the 2.00 mL foam exactly — it
has 3.5 mL of free space where the charge has 2.0 mL. The safeguard then is the burst protocol: the door
opens every 10 s, so watch the foam, shut the oven before it reaches the neck, let it fall, then resume.

5. **19:35** — Fix the charge once, for all three tubes — the same charge in each, whichever it is, or the series is not comparable — and write each tube's seconds on the tube now, from the trial's t_dry:
   - **2.00 mL** (scale 0.05 of the published 40 mL): lemon **1.00** + onion **0.10** + water **0.40** + **0.403 mL ammonia stock + 0.097 mL water**. On-times **0.65 / 1.00 / 1.35 × 4 × t_dry**, to the second: **21 / 33 / 45 s only if t_dry ≈ 8 s**.
   - **1.50 mL** (scale 0.0375), only if the trial's peak reaches about 0.9 mL: **0.75 / 0.075 / 0.30 / 0.302 / 0.073 mL**. On-times **0.65 / 1.00 / 1.35 × 3 × t_dry**: **16 / 25 / 34 s only if t_dry ≈ 8 s**.

   The dose assumes the label reads NH₃ **by mass (% w/w)**; a %NH₄OH or v/v label needs a different
   volume, and `synthesis/synthesis-day-plan.md` §5a carries that arithmetic. By assay, stock + make-up
   water, each pair closing the charge exactly:

   | charge | 30 % | 31.5 %, the label | 33 % |
   |---|---|---|---|
   | 2.00 mL | 0.423 + 0.077 | **0.403 + 0.097** | 0.384 + 0.116 |
   | 1.50 mL | 0.317 + 0.058 | 0.302 + 0.073 | 0.288 + 0.087 |
   | 0.50 mL trial | 0.106 + 0.019 | 0.101 + 0.024 | 0.096 + 0.029 |

   **The on-times are calibrated, not dosed.** 800 W is the oven's rated output into a ~1 kg water load
   (IEC 60705) and this charge is 2 mL, so 4 × t_dry is the least time that reaches the endpoint, never
   the most. If rung B comes out pale — still liquid at its on-time, or a brown rather than a black
   residue — multiply all three on-times by the same single factor and run the series again, recording
   that factor in the log: the 0.65 / 1.00 / 1.35 spacing survives, and no absolute dose is chased.
6. **19:45** — **Rung A, short tube**: the 2.00 mL charge, then 0.65 × t_prod (21 s if t_dry ≈ 8 s; 16 s on the fallback), in 10 s bursts. Just past dryness.
7. **20:00** — **Rung B, middle tube**: the same charge, 1.00 × t_prod (33 s; 25 s on the fallback). The published endpoint: liquid gone, residue clearly charred.
8. **20:15** — **Rung C, long tube**: the same charge, 1.35 × t_prod (45 s; 34 s on the fallback). Well past the char.
9. **20:45** — Disperse each cooled solid to **3.5 mL total** in its own 4 mL tube, then **filter the whole tube through the paper into the spare tube as receiver and straight back into the sample's own rinsed tube**. Charred grit and pulp stay on the paper; the spare holds the filtrate for the minute the filter runs, is emptied back at once, and is never a handover container. This is the filtration step drawn in **Fig. 1** of the paper, between heating and centrifugation — its Methods section does not describe one (§2.2 separates the solid by centrifugation), and this card follows the figure. Use a **small** filter: a full-size coffee filter holds back about 0.5–1 mL of the 3.5 mL. **Cool first** — never filter hot ammonia solution. Write the volume recovered in the log.
10. **21:05** — Three tubes into the fridge, 4 °C, dark, to settle. Last one in by **21:20**. Write the exact time in the log.

Every run: **10 s on, open the door and vent, 10 s off** — at 2 mL a 20 s burst is most of the run.
**One tube in the oven at a time**, upright and uncapped in a microwave-safe mug or bowl holding about
1 cm of water, spaced off the walls and off each other, with the bath topped up between tubes. Abort on
a bulge or a soft wall, and stop at the endpoint: never keep heating a tube that is already dry, because
a dry residue chars on and can ignite. The vessel is a **4 mL tube charged to 2.00 mL: 2× headroom**.

Behind schedule: drop the **long** run and keep B and A — the endpoint plus a run just past dryness still
shows whether the char moves the emission. The trial is not droppable — it decides both the charge and
the clock.

## Wednesday 9 December

11. **13:15** — The tube is the handover container: the sediment stays in the bottom of it, a few millimetres, and is **not** poured into a second tube. **No second filtration** — it was done on Tuesday, and the paper takes liquid with it.
12. **13:45** — Hold each tube up to the light. Cloudy means settling was incomplete: let it stand longer in the same tube, and hand that tube over. Write which happened in the log.
13. **14:15** — Photograph the three tubes under **white light**, one frame, same distance and exposure. Write each colour in the log. There is no 365 nm source, so no UV photograph exists.
14. **14:45** — Print the log and one page: what varied, what was fixed, 800 W, the charge, the isolation actually used, and the two sentences that **no 365 nm photograph was taken** and that **nothing was measured at home**.
15. **15:30** — Leave. Three tubes + the page + the log at the door by **15:45**.

## Ask her, in person

1. Can these three be centrifuged at 6000 rpm this week?
2. Are 0.22 µm syringe filters available?
3. Which day can the UV-Vis + PL session happen, and may both sessions be used?
4. Can you photograph the vials under the laboratory's 365 nm lamp during the measurement session?

## Write in the log, per run

Run ID · which charge was used, 2.00 or 1.50 mL, and its juice, water and ammonia volumes **with the
assay on the bottle** · tube · oven power · burst pattern · total on-time · the trial's total, foam peak
and the charge it set · colour · foam · failures · the dispersion volume · filtration notes and whether
the filtrate was clear · fridge-in time · that no 365 nm photograph was taken and that nothing was
measured at home.
