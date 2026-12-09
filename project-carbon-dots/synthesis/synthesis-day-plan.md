# Synthesis day plan: route 1, carbon dots from lemon and onion juice

Project I, EE4005 Fall 2026. Team: Mohamed Oboda (2111011090), Mert Solmaz (2311011039).
**Run of record for the evening of 8 December 2026: [`../experiment-steps.md`](../experiment-steps.md).**

> **Superseded 9 December 2026.** The design described in the body of this document — **12.00 mL at
> 320 W in a 6 cm glass**, five samples, on-times 3:02 / 4:03 / 5:04 / 6:35 at a predicted 97 s — is
> **not the run that happens**. Two household vessels fractured on it, the first at 11:50 of a run
> planned for 12:00. The design of record is **2.00 mL at 800 W in the TA's 4 mL sample tubes**, in
> 10 s on / 10 s off bursts, on-times **56 / 75 / 93 / 122 s** at the **measured `t_d` = 30 s**; the
> decision row is the 2026-12-09 entry in [`../experiment-plan.md`](../experiment-plan.md) and the
> procedure is the bench card. **Everything below is kept as the rationale and the arithmetic of the
> retired scale.** It is not a procedure to run, and its figures — 31.1 kJ, 97 s, 26.7 W/g, the
> 50.00 mL mix, the clock from Tuesday 18:30 — all belong to the 12.00 mL charge. Recomputing them at
> 2.00 mL is a separate job; until it is done, no figure here should be quoted for the tube run.
> The same applies to `VERIFICATION.md`'s ledger rows and to the 3:02–6:35 grid.

This document is its rationale: why the charge was 12.00 mL, why the oven was set to 320 W, why there
are five samples, and what each of them can and cannot prove. The handover is Wednesday 2026-12-09
before 16:00, and the TA's announcement of 2026-12-07 says "I will not take anything after 4 pm and
there will be no excuses for that".

The design of record **in this document** is **one charge — 12.00 mL, 0.30 of the published 40 mL —
heated at 320 W for five different on-times, five samples: C0 (no ammonia, stopped at 3.12 × its own
measured drying time) and A / B / C / D at 1.87 / 2.50 / 3.12 / 4.06 × that time — 3:02 / 4:03 / 5:04 /
6:35 at the predicted drying time of 97 s.** It is superseded; see the box above.

Every earlier **large-vessel** design is dead: the 40 mL lab batch, the 20 mL batch, the 15 mL batch,
the 10 mL tube, and the 4.00 mL charge in a wide-mouth cup. Their tables, rungs and tube counts have
been deleted from this plan, not left standing beside the new numbers; `VERIFICATION.md` records them
as superseded designs, with the grep that proves no live row carries one. **The 2.00 mL tube in a 4 mL
tube, retired in this paragraph on 8 December, came back on 9 December and is the run of record** —
it is the only vessel that has completed a run without fracturing.

Why the design moved twice on 8 December, in one paragraph, because the paper trail matters: the
session scheduled for the week of 7 December was cancelled, so the synthesis is done at home; there is no
centrifuge and no 0.22 µm filter, so the isolation is paper and gravity; there is no cuvette and no UV
lamp, so nothing is measured at home and every optical number is the TA's; 12.5 mL of 30–33 % ammonia
stock is all there is, so the number of ammonia-bearing samples is capped at four; and the vessel is an
ordinary glass of 6 cm internal diameter with 8 cm of headroom, so the charge has to sit comfortably
inside it and be stirrable between bursts. A 12.00 mL charge is what satisfies all five at once.

## 1. Where we actually stand

| Fact | Source |
|---|---|
| The lab session scheduled for the week of 7 Dec is cancelled; students synthesise the carbon dots themselves | Canvas announcement, 2026-12-07 10:04 |
| Synthesis is collected on Wednesday 2026-12-09 until 16:00, nothing later | same announcement |
| Materials were collected from A103; ultra pure water is in hand | A103 pickup, 2026-12-08 |
| Chemicals supplied: ultra pure water, urea, ammonium hydroxide, sodium hydroxide, ethanol. Everything else must be household goods | Canvas announcement, 2026-12-06 20:47 |
| No centrifuge and no 0.22 µm syringe filter this week | no lab session, and neither was supplied |
| The vessel is a **glass of 6 cm internal diameter (3 cm radius) and 8 cm headroom** — about 226 mL — taking a **12.00 mL charge**, 0.30 of the published 40 mL | user, 2026-12-08 22:00 |
| **12.5 mL of the 30–33 % NH₃ stock** is on hand in total, not an open bottle; **12.5 mL is the binding constraint** | user, 2026-12-08 19:25 |
| **5 × 4 mL tubes exist, and only 5** — exactly enough for five samples, no spare | user, 2026-12-08 22:00 |
| The oven is an **Arçelik MD 820**: 1200 W drawn, **800 W maximum output**, 2450 MHz, with selectable settings **160 / 320 / 480 / 640 / 800 W** and no independent percentage control | the rating label and the maker's manual |
| No cuvette and no UV lamp are available to the student, so the home part makes no measurement — the sample is handed over as a liquid and every optical number comes from the TA's session | user, 2026-12-08 20:35 |
| Nothing is measured yet: `data/` is empty, no sample exists | `VERIFICATION.md`, 2026-12-02 |
| Assignment 2 (synthesis + characterisation) is worth 7/20, at most two characterisation sessions, this week | brief, `EE 4005 Project I.pdf` |

Consequence: the isolation step of the published procedure cannot be performed as written. Section 8
of this plan replaces it, and the replacement is a deviation that reaches the paper.

## 2. The published recipe, exactly

Monte-Filho et al., *J. Pharm. Anal.* 2019, 9(3), 209–216, §2.3, `10.1016/j.jpha.2019.02.003`
[montefilho2019lemon]:

> In a typical synthesis, 20.0 mL of pulp-free lemon juice and 2.0 mL of pulp-free onion juice were
> mixed with 8.0 mL of deionized water and 10.0 mL of 25% (v/v) ammonium hydroxide solution. The
> mixture was transferred into a 250 mL erlenmeyer flask and heated using a domestic microwave oven
> (power = 1450 W) for 6 min. After cooling to room temperature, the brownish black solid was
> dispersed in 100 mL deionized water. Then, the mixture was centrifuged at 6000 rpm for 30 min and
> dialyzed against deionized water through a dialysis tubing (MWCO = 1 kDa) for 24 h to remove all
> un-reacted molecules. CDs powder was obtained by evaporation, re-dispersed in deionized water and
> stored at 4 °C for further use.

Their fixed conditions: total mixture volume 40 mL, power 1450 W, and — in §3.1 — the microwave time
was the variable they optimised, with 6 min the optimum for quantum yield (Fig. 2B). Reported result:
QY 23.6 %, mean size 6.15 nm, size range 4.23–8.22 nm, measured after 1 kDa dialysis.

**The paper publishes no molarity and no assay basis.** It fixes a volume of a 25 % (v/v) solution and
stops there: no density, no mass fraction, no molarity. Every molarity in this plan is ours, computed on
a basis we name (§5a), and it is never written as the published route's.

## 3. What we run, and every place it differs

| Parameter | Published | Ours | Why |
|---|---|---|---|
| Batch scale | 40 mL total | **12.00 mL total, 0.30 of the published charge** | 0.30 of every volume keeps the precursor ratio exactly; 12.00 mL is the largest charge five ammonia-bearing samples can take from 12.5 mL of stock, and it is deep enough in the glass to be stirred without the scraper touching the cake |
| Lemon juice | 20.0 mL, pulp-free | 6.00 mL, pulp-free | 0.30 scale |
| Onion juice | 2.0 mL, pulp-free | 0.60 mL, pulp-free | 0.30 scale |
| Water in the vessel | 8.0 mL deionised | 2.40 mL ultra pure | 0.30 scale |
| Ammonium hydroxide | 10.0 mL of 25 % (v/v) | **2.415 mL of the supplied 31.5 % w/w stock + 0.585 mL make-up water** | the bottle is stronger than the reference; §5a does the arithmetic. The charge then carries a **3.33 M NH₃ target of our own, on an assumed w/w basis** — a concentration, so it does not scale |
| Vessel | 250 mL Erlenmeyer | **a glass, 6 cm internal diameter, 8 cm headroom (~226 mL)**, centred, one at a time, never covered | 12 mL sits 0.4 cm deep in 226 mL: 19× headroom, so the foam has room and the charge can be stirred with the door open at every burst |
| Heating | 1450 W label, 6 min to a dry, charred residue | **320 W**, 20 s bursts with a stir and a vent; **C0 is heated continuously and watched, and its measured drying time t_d sets the four rungs** (1.87 / 2.50 / 3.12 / 4.06 × t_d) | 320 W is 26.7 W/g on a 12 g charge, the closest setting to the paper's 22.5 W/g; the multiples are the paper's own over-dry ratio, §4a |
| Samples | one | **five**: C0 (no ammonia, its own measured drying time × 3.12), A / B / C / D at 1.87 / 2.50 / 3.12 / 4.06 × that drying time | heating time is the varied parameter, and C0 is both the reagent control and the drying probe that sets the clock |
| Dispersion | the solid in 100 mL deionised | **5.0 mL added to the cooled glass**, scraped with silicone, filtered through a quarter paper into a mug; **3.7 mL drawn into the labelled 4 mL tube** | the reading, not the addition, is what fills the tube: the cake holds ~0.5 mL, the paper ~0.6 mL, and 0.2 mL is spare. Nothing is measured here — there is no cuvette — so the dispersion has no other job |
| Cell separation | 6000 rpm, 30 min | **quarter paper filter into a mug on Tuesday after cooling, then settle the filtrate 13–15 h at 4 °C in the tube it is handed over in** | no centrifuge. The paper is the separation and the settle drops the fines it passed. Section 8 |
| Dialysis | 1 kDa, 24 h | skipped | decision of 2026-12-02, already in the plan of record |
| Drying | rotary evaporation to powder | not attempted | no evaporator, and the sample is handed over as a dispersion |
| Storage | 4 °C, dark | 4 °C, dark | unchanged |

Nothing else changes. In particular the precursor ratio stays at the published 20:2, because §3.1
shows 20:2 was the ratio that maximised QY, and a second variable would make the heating-time series
unreadable.

One deviation has no row above because it is an omission in the source, not a change of ours: **the
published scheme figure (Fig. 1) shows a filtration between heating and centrifugation that its Methods
section does not describe** — §2.2 says the solid was separated by centrifugation, and "filter" occurs in
the paper only in §2.4 (inner filter effects) and §2.5 (filtering dissolved tablets). This procedure
follows the figure, and the paper will say that it does.

## 4. Why this route at all

- **It is a one-step domestic-microwave carbonisation of supermarket material**, which is what the
  brief asks for, and the same paper reports 23.6 % QY and 6.15 nm mean size [montefilho2019lemon].
- **The precursor choice is documented**: lemon juice is a source of citric and ascorbic acids, onion
  supplies sulfur, and ammonium hydroxide acts as the nitrogen dopant — the same paper's own
  justification.
- **Microwave time is a documented control knob for optical properties**: in this paper the QY peaks
  at 6 min and falls on either side (Fig. 2B), and reaction time is reported elsewhere to set the
  optical properties of citric-acid dots [ren2020citric]. The ladder brackets the published optimum by
  40 % below and 30 % above.
- **The control is in the same run.** C0 is the same charge with the stock replaced by water: the one
  comparison that says whether the nitrogen source does anything, made on the same evening, in the same
  glass, on the same clock. A series of five doped runs and no control cannot answer it, and that was
  the cost of the design this one replaces.
- **The mechanism we intend to test is surface states**, not size confinement: lemon-derived emission
  is attributed to oxygen-containing surface groups [he2018lemon], surface states are argued to
  dominate carbon-dot luminescence [ding2020surface], and multiple emissive states explain
  excitation-dependent emission [dhenadhayalan2016states, vandam2017single]. A red shift with heating
  time is consistent with that picture; an excitation-independent narrow band is not, and would point
  at a molecular fluorophore [gurel2026fluorophores].
- **Microwave, not hydrothermal**: minutes instead of hours, no autoclave. The same approach with
  coffee grounds uses 5–10 min [nazar2024coffee], which is the window this ladder probes.

## 4a. What transfers from the paper: a power density, a drying energy, and an over-dry ratio

The rating label on the oven (Arçelik MD 820; stock no. 8905720100, serial 09 001937 04) states
230–240 V ~ 50 Hz, **1200 W**, 2450 MHz, Class I. Arçelik's manual for this model family gives the
technical data as *power consumption 230–240 V ~ 50 Hz, 1200 W; **output 800 W**; operating frequency
2450 MHz*: the 1200 W on the label is what it draws from the wall, and the microwave power that reaches
the liquid is at most 800 W. The dial offers 160 / 320 / 480 / 640 / 800 W and **no independent
percentage**, so the power is chosen by the knob and the **time** is what varies across the series.

The paper names its oven too — *Brastemp, model BMS45BBBNA, 1450 W, 2460 MHz, Brazil* — and the
maker's sheet for that model gives **1400 W nominal and 900 W useful**. So the Methods' 1450 W is a
label on the appliance, and the useful number is 900 W into 40 g, i.e. **22.5 W/g**. Our 320 W into
12.0 g is **26.7 W/g**, +19 % on the paper's power density, which is the closest a dial without a
percentage can get: 160 W is 13.3 W/g (−41 %), 480 W is 40.0 W/g (+78 %), and 800 W is 66.7 W/g.

**Why 320 W and not 800 W.** 800 W over 12 g is 66.7 W/g, three times the paper's, and it drives the
charge dry in 39 s: the foam and the boil-off would be decided by the magnetron rather than by the
recipe, and a 39 s dry time leaves no room for a burst pattern at all. 320 W gives 97 s to dryness and
a 303 s optimum, which is a run that can be stirred and watched.

The energy side is one multiplication and it is worth writing down, because it is where the earlier
plans went wrong. The paper's 6 min at its **900 W useful** output is 324 kJ over 40 g = **8.10 kJ/g**.
(The 1450 W printed in the Methods would be 13.05 kJ/g — 5.03× the drying energy below — and that is
why the label is not the dose.) At our charge, 8.10 kJ/g × 12 g = **97.2 kJ**, and at 0.320 kW that is
**303 s**. The drying energy of the same charge is 4.18 × 80 J/g to reach 100 °C plus 2260 J/g to
vaporise = 2.594 kJ/g, so 12 g takes **31.1 kJ**, which is **97 s** at 320 W. The ratio is
303 / 97 = **3.12**, identical to the paper's 360 s / 115 s — the same over-dry factor, at a quarter of
the mass and a third of the power. That identity is the whole justification for carrying the times
across, and it is a ratio of two energies in the same oven, not a dose in kilojoules per millilitre.

| Setting | Power density on 12 g | Drying | Optimum | 0.60 × | 0.80 × | 1.00 × | 1.30 × |
|---|---|---|---|---|---|---|---|
| 160 W | 13.3 W/g | 3:15 | 10:07 | 6:04 | 8:06 | 10:07 | 13:10 |
| **320 W** | **26.7 W/g** | **1:37** | **5:04** | **3:02** | **4:03** | **5:04** | **6:35** |
| 480 W | 40.0 W/g | 1:05 | 3:22 | 2:01 | 2:42 | 3:22 | 4:23 |
| 640 W | 53.3 W/g | 0:49 | 2:32 | 1:31 | 2:01 | 2:32 | 3:17 |
| 800 W | 66.7 W/g | 0:39 | 2:01 | 1:13 | 1:37 | 2:01 | 2:38 |

The paper's own point is **6:00 at 22.5 W/g**, and 5:04 at 320 W is the nearest achievable time to it:
exactly 6:00 would need 270 W, which is not on the dial. The grid is printed so that nobody re-derives it
at the bench and gets a different answer.

**Every rung is past dryness, and that is the design.** Against the 97 s drying time the four on-times
are **1.87 / 2.50 / 3.12 / 4.06 × drying**. There is no rung at or below dryness, so nothing in this
series measures when the charge dries; what it measures is what further charring does to the product.
The earlier card's rung A was labelled as barely past dryness while sitting at 0.65 of a production
time whose own over-dry factor was near 1 — the label did not match the arithmetic, and it is retired
with that design. Here A is 1.87× drying: nearly twice as long as it takes to go dry.

**Rung D is deliberately over-heated.** 395 s is 4.06 × drying, and the residue will be black and
possibly smoking at the edges. That is intended: the paper's own 6 min is 3.12 × its drying time, so a
rung at 1.30 × the paper's over-drying is how this series asks whether the emission keeps moving past
the published endpoint. It is not an accident, not a burnt run, and not to be "rescued" by shortening
it. It is the only rung where the answer might be "there is nothing left to measure", and that is a
result too.

**The setting is fixed; the calorimetry confirms it.** 500 g of water for 120 s at 320 W should rise
18.3 K (P = m·c·ΔT/t): that is a check on the dial, not a choice of power. If it reads 16–21 K, the
oven is delivering 280–370 W and the ladder stands. If it reads far below that — under ~12 K, i.e.
under ~210 W by the formula — the oven is not delivering its setting, and the **contingency** is to step
to **480 W and use 3:22** (the optimum in the grid above), rather than stretching the 320 W times: a
stretched time would leave the log quoting a power the oven is not delivering, and the burst pattern
would no longer match the drying time it was built for. The step is recorded, with the calorimetry that
forced it.

**The clock is measured, not assumed: C0 is the drying probe.** 800 W is rated into a ~1 kg water load
(IEC 60705) and a 12 mL charge couples less efficiently than that, so the 97 s above is a prediction, not
a measurement. The first run of the evening is therefore **C0 — the ammonia-free charge — heated
continuously at 320 W with the door shut and watched through the window**, and the second at which the
visible liquid disappears and the residue turns from wet to a dull crust is **t_d**. Its four doped
on-times are then **1.87 / 2.50 / 3.12 / 4.06 × t_d**, written on the tubes before the first doped charge
is mixed, and C0 is itself stopped at **3.12 × t_d**, so the control stays time-matched to rung C.

Why the control can be the probe: drying is set by water content, and the 0.68 g of ammonia in a doped
charge adds only about **0.93 kJ to the 31.1 kJ** it takes to dry — 3 %. Why the stop time must be a
multiple of the *measured* t_d and not a fixed clock: a fixed 6:30 is 4.02 × the *predicted* 97 s, which
is rung D's multiple, not the optimum's, and it stops being the optimum's the moment the real t_d differs
from the prediction. A control on a fixed clock is not a control; it is a fifth rung.

## 5. Pre-flight confirmations: five checks before anything is juiced

These are confirmations, not decisions. The design does not change with the answers — 12.00 mL, 320 W
and 31.5 % w/w are the assumptions of record — but each answer goes in the log before the first run,
because a log that records an assumption is worth more than one that records a result.

| # | Check | If it reads otherwise |
|---|---|---|
| 1 | **Ammonium hydroxide: 30–33 % w/w NH₃ on the label, 12.5 mL in hand** | the dose follows the label inside 30–33 % (§5a table); if the basis is by volume, the dose is 1.626 mL + 1.374 mL make-up, and the log says which was used. If the stock in hand is short of 10.06 mL, drop a rung rather than shaving a charge |
| 2 | **The oven dial is on 320 W**, and the calorimetry reads 18.3 K ± 2.5 | if it reads far low, the 480 W / 3:22 contingency in §4a, recorded with the reading |
| 3 | **Water: about 60 mL of ultra pure water** | **17.34 mL goes into the charges** (4 × 2.985 = 11.94 in the 50.00 mL mix, + 5.40 in C0), plus **25 mL of dispersion**, plus 2.5 mL to wet the paper and 500 g for the calorimetry — about 45 mL plus rinsing. Under 40 mL, cut the dispersion to a recorded 4.0 mL for all five |
| 4 | **A glass of 6 cm internal diameter and 8 cm headroom, three of them if possible — and 5 × 4 mL tubes plus spares** | there are exactly five tubes and no spare: buy a pack before starting. With one glass, wash it between every run by §7's rule; with three, one dries while the next is in the oven |
| 5 | **Labels, gloves, goggles, a thermometer that reads to 1 K — and no UV source and no cuvette** | no label means the sample cannot be identified at handover; no thermometer means the calorimetry is recorded as not done, and C0's own drying time alone sets the clock |

## 5a. The reagent we actually have: 30–33 %, taken at 31.5 % w/w

The supplied bottle reads **30–33 % w/w NH₃**; the paper's recipe is **25 % (v/v)**. The paper fixes
only the total volume (40 mL), the time (6 min) and the power (1450 W) — it publishes **no assay, no
density and no molarity** — so every molarity in this table is **ours**, computed from the bases named
in it, and the dose is written as **our matched target on an assumed w/w basis**, never as the
published route's molarity. `project-carbon-dots/tools/ammonia_match.py --charge 12.0` prints the
table and the sensitivity of the result to the two densities.

| | basis | assay | ρ (g/mL) | NH₃ in 3.00 mL | NH₃ in the 40 mL mixture |
|---|---|---|---|---|---|
| reference, as we read it | w/w — **assumed**; the paper says (v/v) | 25 % w/w | 0.907, assumed | 0.680 g = 0.0399 mol | **3.33 M — our target, not a published figure** |
| ours, as written | w/w, from the label | 31.5 % w/w | 0.894, label-typical | 0.845 g = 0.0496 mol | 4.13 M, +24 % against that target |
| ours, matched | any in 30–33 % | — | — | 0.680 g | 3.33 M |

The conversion carries the decision, so it is written out rather than implied: reading "25 %" as a
**mass** fraction, 3.00 mL × 0.907 g/mL × 0.25 = 0.680 g NH₃ = 0.0399 mol, which in 12.00 mL is
3.33 M. Reading it literally as **volume of liquid ammonia** — 25 % of the volume as NH₃ at
≈ 0.61 g/mL — gives 0.75 mL × 0.61 = 0.4575 g = 0.0269 mol, i.e. **2.24 M**, and the dose-matched
volume from our 31.5 % stock would then be **1.626 mL of the stock plus 1.374 mL of extra water**, not
2.415 mL. The two readings differ by ×1.49, and the paper does not say which it means.

This plan takes the **w/w reading** — that is the basis printed on the bottle in hand, and it is the
assumption of record — and records the choice in the log in these words. Do not silently "correct" it on
the bench: if the label turns out to state NH₃ by volume, the dose goes to **1.626 mL of stock plus
1.374 mL of extra water**, with the reason written down. The make-up water is not optional: 1.626 mL
alone leaves 11.4 mL carrying that ammonia, which is below the target.

So the 12.00 mL charge takes **2.415 mL of the stock plus 0.585 mL extra water**: 6.00 mL lemon + 0.60
mL onion + 2.40 mL water + 2.415 mL ammonia + 0.585 mL water = 12.000 mL, carrying the 3.33 M target.
The matched volume follows the assay the label actually carries, and the make-up water closes the sum in
each case:

| charge | 30 % | 31.5 %, the assumption of record | 33 % |
|---|---|---|---|
| 12.00 mL — 9.00 mL of juice and water | 2.535 + 0.465 | **2.415 + 0.585** | 2.307 + 0.693 |

Each cell is stock + make-up water, and every pair sums to the charge on its left. (The tool prints
2.536 / 2.416 / 2.306 mL because it carries the division to full precision; the table carries the
millilitre-third a 1 mL syringe can resolve, and the difference is 1 µL.)

The stock budget, stated because 12.5 mL is all there is:

| drawing | stock | % of 12.5 mL | left |
|---|---|---|---|
| four 12.00 mL doped charges (4 × 2.415) | 9.66 mL | 77 % | 2.84 mL |
| as actually drawn from a 50.00 mL mix (50 × 0.2013) | 10.06 mL | 80 % | 2.44 mL |
| worst case, a 30.0 % label, four runs (4 × 2.535) | 10.14 mL | 81 % | 2.36 mL |
| same, drawn from a 50.00 mL mix (50 × 0.2113) | 10.56 mL | 84 % | 1.94 mL |

There is **no trial aliquot** in this design: C0 is the probe and it carries no ammonia, so the four
doped charges are the day's whole ammonia spend. The constraint is not binding even at the weakest label
in the range: **10.14 mL for the four runs at 30.0 %, inside 12.5 mL**, and 10.56 mL with the mixing
margin. What is binding is the glass count and the evening.

Two honest caveats:

- The paper writes "25 % (v/v)" and names only Sigma-Aldrich, with no assay. If their stock was Sigma's
  standard 28–30 % NH₃ and "25 %" was a loose label, then 10.0 mL as written was close to ours and this
  correction lands us slightly under. Either way the mixture stays inside the published envelope, and
  what matters for the record is that the log says which choice was made.
- w/w is the usual basis for these bottles ("30–33 % w/w NH₃"). The trap is a label quoting **NH₄OH**
  rather than **NH₃** by mass: 100 g of a 31 % NH₃ solution is 64 % NH₄OH (31 / 17.031 × 35.046 =
  63.8 g). Do the arithmetic on the NH₃ figure; if the label's basis is unclear, that is gate 1 failing
  and the question goes to the TA.

What it changes on the bench, beyond those numbers:

- **Foam.** A quarter more NH₃ per millilitre than the reference means the same dose foams harder and
  earlier. The glass holds 19× the charge and has no lid, so stir and vent at every 20 s burst instead
  of waiting to hear it climb.
- **Vapour.** No fume hood at home: window open, glass downwind, face away when the door opens. This is
  the reason for the 20 s pattern — concentrated ammonia boils near 38 °C, so the vapour starts at once.
- **Nothing else.** Heating time is still the only varied parameter, and all four doped samples share
  one 50.00 mL mix, so the rungs remain comparable with each other. Only the comparison with the
  paper's 23.6 % shifts — and that comparison is refused on dialysis grounds regardless.

Into the log, in these words: the assay printed on the bottle, the volume taken, the water top-up, and
the minute the stock went into the mix.

## 6. Bill of materials

Household, to buy or confirm:

| Item | Amount | Note |
|---|---|---|
| Lemons | 3 | 30.00 mL of strained lemon juice is the day's requirement (5 × 6.00); the juice mix is made at **36.4 mL**, so that pouring loss does not leave the last portion short, and three lemons give it |
| Onion | 1 (≈ 8 mL juice) | 5 × 0.60 = 3.00 mL; the juice mix is made at **3.6 mL** for the pouring margin |
| Paper coffee filters | 8 | two to strain the juice (lemon and onion), one quarter-filter per sample (5), one spare, each **wetted before use** |
| **4 mL** screw-cap polypropylene tubes | **5 + spares** | five samples, five tubes, **no spare exists**. Buy a pack before starting: the tube that receives 3.7 mL of filtrate is also the tube that settles and the tube that is handed over |
| **Glasses**, 6 cm internal diameter, 8 cm headroom | 3 | one per run is ideal and three lets one dry while the next heats; one is workable with the wash rule in §7. Household items; nothing is bought |
| Labels, marker | | run ID on each tube, and **the on-time in seconds** written before the first run |
| Gloves, goggles | | ammonia |
| Syringes | 1 mL and 5 mL | the 1 mL takes the 0.585 / 0.465 / 0.693 mL make-up volumes; the 5 mL, **needle off**, draws the 3.7 mL of filtrate |
| Thermometer | 1 | reads to 1 K, for the 18.3 K confirmation check |
| Silicone spatula | 1 | scraping the cake; **never metal**, which scratches soda-lime glass and leaves grit in the sample |

Lab-supplied, already in hand: ultra pure water (about 60 mL covers the day and the rinsing), ammonium
hydroxide (12.5 mL of the 30–33 % stock, of which the day draws 10.06 mL), and nothing else that this
procedure needs.

## 7. The run sheet

Times are local, and they are the card's: [`../experiment-steps.md`](../experiment-steps.md) is the run
of record, this is why each slot is where it is. The evening is sized by five 45-minute slots, each of
which is 3 minutes of charging, 3–8 minutes of heating with vents, a 10-minute stand that needs no
hands, and 10–12 minutes of work-up.

| Clock | Step | What exactly | Why it is in this order |
|---|---|---|---|
| Tue 18:30 | Labels and log | create `data/2026-12-08-synthesis/log.md`; label five tubes **C0, A, B, C, D** — the seconds go on them after the probe | the log is written before the first run, never reconstructed after; the seconds are measured tonight, so they cannot be written yet |
| Tue 18:35 | Calorimetry | 500 g water, 120 s at 320 W, expect ΔT ≈ 18.3 K | confirms the dial before any juice is spent; needs no reagent |
| Tue 18:55 | Juice | 3 lemons rolled and squeezed, strained to **36.4 mL**; 1 onion grated and strained to **3.6 mL**; combined into **40.0 mL of 10:1 mix** | pulp-free is the published condition, and pulp chars; blending shears peel oil in and blinds the filter |
| Tue 19:30 | **C0, the probe** | 6.60 mL juice mix + 5.40 mL water = 12.00 mL, no ammonia, 320 W, **door shut, watched**; note the second the liquid disappears — that is **t_d**; stop at **3.12 × t_d** | the only ammonia-free charge, so the only one that can be watched continuously without fume; and if anything goes wrong it is the least valuable sample |
| Tue 19:50 | Compute and label | A = 1.87 × t_d, B = 2.50, C = 3.12, D = 4.06, to the nearest 5 s, written on the tubes — **before the mix is made** | one measurement, one set of labels, written once, on append-only `data/**` |
| Tue 20:05 | The mix | 50.00 mL: 27.50 juice mix + 12.44 water, then **10.06 stock last and slowly while stirring**; window open; made now, not earlier | the ammonia goes in last, into a diluted mix; the 2 mL margin is the pouring loss |
| Tue 20:20 | **A** | 12.00 mL of the mix, 1.87 × t_d | ascending on-time; the first doped run shows the foam |
| Tue 21:05 | **B** | 12.00 mL of the mix, 2.50 × t_d | |
| Tue 21:50 | **C** | 12.00 mL of the mix, 3.12 × t_d | the optimum — the rung that must exist if the day collapses |
| Tue 22:35 | **D** | 12.00 mL of the mix, 4.06 × t_d | the deliberate over-heat, last, so the day's risk sits on the run that is meant to be extreme |
| Tue ~23:20 | Settle | all five tubes into the fridge, 4 °C, dark | the filtrate settles in the tube it is handed over in |
| Wed 13:30 | Read the tubes | each has settled its own hours; clear liquid over a few millimetres of sediment is the sample | 23:45 to 13:30 is **13.75 h**, and the log records the hours each tube actually got |
| Wed 13:45 | Pour-off if spares | with spare tubes, the top ~3.5 mL goes into a spare and the sediment stays behind; without them the tube travels as it is | no second filtration either way |
| Wed 14:00 | Photo | five tubes under white light, same distance and exposure, one frame; record the colour of each | colour is the only evidence this run can make for itself; no 365 nm source was available |
| Wed 14:45 | Print | the log and a one-page table of what varied | the TA reads a page, not a repository |
| Wed 15:30 | Leave | five tubes + the page + the log at the door by 15:45 | 15 minutes of margin, not 5 |

**The arithmetic of the evening.** At the predicted t_d = 97 s the five on-times total **1426 s = 23.8
min** of oven time; at about **16 min of hands-on work per sample** plus about 20 min of juicing, the day
is **~124 min of work**.
The rest of the five hours is the 10-minute stand after each run, which needs no attention at all. That
is why the slots are 45 minutes and not 20: the stand cannot be shortened without filtering a hot
ammonia solution, and the samples cannot be run in parallel because there is one oven.

**The settle, in hours, not in a nominal 16.** 13:30 minus the fridge-in:

| Fridge-in Tuesday | Settle to 13:30 |
|---|---|
| 21:30 | 16.0 h |
| 22:30 | 15.0 h |
| 23:00 | 14.5 h |
| 23:50 | **13.7 h** |

Write the hours each tube actually got. A plan that says "16 h" and a log that says 13.7 h is a
contradiction a reviewer will find, and the paper states the hours achieved.

**Burst pattern for A-D: 20 s on, open the door, stir with the silicone scraper, vent, 10 s off,
repeat** until the run's on-time is reached. C0 is the exception and is stated as such: no ammonia, so
it does not fume, and it runs with the door shut because t_d is read off it, not off a burst boundary.
**If the foam climbs, shut the door and let it fall** before the next burst. **One glass in the oven at a time**, centred, clear of the walls, **never covered**: a
glass with a plate over it is a pressure vessel. The glass is ordinary soda-lime — a crack or a crazed
glaze is a failed run, and the glass is not reused.

**Wash the glass between every run**: hot water, a drop of washing-up liquid and a brush, until it is
**visually clean** inside and out, then rinse twice with water and dry. A swill is not a wash — burnt
sugar and ammonia both survive it — and **one glass must never carry A, B and C in turn without being
washed between them**, because the residue of one rung would be heated into the next and the series
would no longer differ only in time. Three glasses make this practical; one glass makes it mandatory.

## 8. Isolation without a centrifuge

The centrifuge is not a convenient way to clear a liquid. At 6000 rpm on a rotor of 7–13 cm the
samples sit at roughly 2,800–5,200 × g, and a 1 µm aggregate falls 3 cm in about 23 seconds. Under
gravity that same aggregate needs about 25 hours. **A carbon dot of 6 nm needs about 80 years under
gravity, and about 177 hours even at 4,000 × g** — the centrifuge never pellets the dots; it pellets
what they are stuck to and leaves the dots in the supernatant.

So the substitute is not "wait longer at 6000 rpm"; it is the same physical separation, slower, and in
the order the published figure draws it — **filter first, then let the filtrate settle**:

1. **Filter on Tuesday, after cooling.** Add **5.0 mL of water** to the cooled glass, scrape the cake
   with silicone, and pour the whole thing through a **quarter of a coffee filter, pre-wetted with
   0.5 mL**, into a **mug**. The paper retains the ≥ 1 µm fraction — char, unreacted solid — while the
   liquid is still thin enough to pass it; that is the separation, and it is the filtration Fig. 1 puts
   before centrifugation, which the paper's Methods section does not describe (§2.2 separates the solid
   by centrifugation). Drain 3–5 min; **never press or squeeze**, which pushes grit through.
2. **Draw 3.7 mL of grit-free filtrate** from the top of the mug with the 5 mL syringe, **needle off**,
   into the labelled 4 mL tube. Expect about **3.9 mL** in the mug; 3.7 mL is what the tube takes with
   headroom, and the last millimetre stays behind with whatever settled in the mug.
3. **Settle 13–15 h at 4 °C in the dark, in that tube.** What the paper passed — the few-micrometre
   fines — reaches the bottom; the colloid stays suspended.
4. **Hand the tube over as it is, or pour its top into a spare on Wednesday if the pack arrived.** With
   the five tubes that exist there is no second container per sample, so the sediment travels; with
   spares, the top ~3.5 mL goes into a spare and the sediment stays behind. Either way there is **no
   second filtration**: the paper took the grit on Tuesday and a pour-off is not a filtration.

What this does **not** do: it does not remove molecules — the unreacted citric acid, the fluorophores
that form alongside the particles [gurel2026fluorophores], the ammonia-derived species. Dialysis was
supposed to remove those, and dialysis is skipped by decision. Paper filtration removes particles ten
thousand times larger than a dot, and nothing in between. The sample handed over is therefore:

> crude, filtered through paper on the day it was made, settled 13–15 h at 4 °C, **not centrifuged, not
> 0.22 µm filtered, not dialysed**.

That sentence goes in the paper next to any optical number, and the published 23.6 % is quoted only
with the reason it is not comparable.

Numbers in this section are our own Stokes-law estimates (spherical particles, Δρ ≈ 600 kg/m³ between
carbon and water, η = 1.0 mPa·s), not measurements and not quoted from a source. They are order-of-
magnitude arguments for a decision, not results.

## 9. What each sample is for

| Sample | On-time | Rules out |
|---|---|---|
| **C0**, no ammonia | 303 s | whether the nitrogen source matters at all: the same charge, the same clock, the same work-up, with 2.415 mL of water where the stock goes |
| **A** | 182 s (1.87 × drying) | the least over-dried point — is the emission already there after the char begins? |
| **B** | 243 s (2.50 × drying) | the middle of the ladder, three quarters of the way to the paper's own over-drying |
| **C** | 303 s (3.12 × drying) | the paper's ratio — the rung the published 6 min corresponds to |
| **D** | 395 s (4.06 × drying) | whether the trend continues past the published endpoint, or the product is already dead |

Five runs, one variable (time), one charge, one power, and a control that shares all three. What that
set cannot rule out is in section 14.

## 10. Safety

- 30–33 % ammonium hydroxide releases strong vapour: gloves and goggles on, work near an open window,
  **add the ammonia last and slowly into the diluted juice**, and never lean over the open glass. **One
  run takes 2.415 mL of it** — 0.68 g of NH₃ — and that is the quantity to picture when handling the
  bottle.
- **Never cover the glass.** Foam under a plate is a pressure vessel; an open glass with 19× headroom
  vents itself, and the 20 s burst is what keeps the head down.
- **Stir only with the door open.** The scraper goes in after the magnetron has stopped, never while it
  is running and never through a gap under a covered load.
- **A dry residue is not heated further — except where the design says it is.** The blanket rule was
  wrong for this run: C and D are deliberately held past dryness (3.12× and 4.06× the drying time) to
  reproduce the paper's own over-drying. What stands is the qualified rule: **never extend a run past
  its planned on-time because the residue looks dry**, and **stop at once** — record it, do not re-run
  in that glass — if the residue smokes heavily, glows, or the glass cracks. A dry carbon residue chars
  on, smokes and can ignite; the 395 s on D is the furthest the plan goes, watched at every burst, and
  nothing goes past it.
- **Soda-lime glass and thermal shock.** The glass is not borosilicate: it cools **uncovered on wood for
  about 10 min**, never in or on cold water, never on a cold steel sink. A cracked glass is a failed run.
- **An open glass of 31 % ammonia is a spilt-alkali hazard.** A spill is diluted with plenty of water,
  taken up with a wet cloth and ventilated; it is never wiped with a dry cloth and never left to dry on
  the turntable or the counter. Wash hands and the outside of the glass after handling it.
- **Microwave-safe means more than "a glass".** No metal rim, no gilt decoration, no cracked or crazed
  glaze; a glass whose rim gets hot to the touch is not microwave-safe for this and is replaced, with
  the reason recorded.
- 20 s on, then open the door and vent away from the face. Concentrated ammonia boils near 38 °C, so
  the glass fumes sooner than a water load would.
- Hot liquid and steam: heat-resistant gloves, and leave the glass standing in the oven or on a trivet
  until it is cool enough to hold.
- Label every tube **before** it is hot, not after.

## 11. If it goes wrong

| Failure | What you see | What to do |
|---|---|---|
| Oven under-delivers | the calorimetry reads far below 18.3 K, or C0's t_d lands far above 97 s | the 480 W / 3:22 contingency in §4a, recorded with the reading; do not stretch the 320 W times |
| C0's t_d lands far from 97 s | dry at 60 s, or still wet at 150 s | nothing is wrong: t_d is a measurement and 97 s was a prediction. Write the four multiples on the tubes and run them. Only a t_d that implies a power far below the dial's is a fault (§4a) |
| Too much ammonia, or a charge drawn past 12.00 mL | violent foaming, foam up the glass | shut the door and let it fall, resume in 5 s bursts; if it climbs twice, stop and re-charge 12.00 mL in a clean glass, recording it |
| Glass cracks or crazes | a crack, a hot-glaze smell, liquid on the turntable | abort, discard the glass, record it as a failed run; the glass is not reused |
| The residue smokes hard or glows | smoke at the door, a red edge | stop that run at once, record the on-time it actually reached, and do not re-run it in that glass. On D this may happen near 395 s — record it as the endpoint, not as a failure |
| No solid at all in a run | clear liquid after cooling | keep it, label it "no solid", and let the spectrum decide whether anything formed |
| Cloudy filtrate | the paper was too coarse | let it stand longer in the same tube; a pour-off is not a filtration, so the clear top can still go into a spare, late. Never a second pass through paper |
| Only four runs possible | time lost to a failed run | drop D: A, B, C and C0 still span the ladder and carry the control |
| Filter clogs | flow stops | change the quarter filter, note how many were used |
| The mix stands too long | the jug has been open for hours | discard it, make a fresh 50.00 mL, and record that the first mix was abandoned. Free ammonia leaves an open vessel; a stale mix is a different charge |

## 12. What gets recorded, and where

- `data/2026-12-08-synthesis/log.md`, written during the run, append-only: run ID, the charge volumes
  (juice, vessel water, make-up water, ammonia **with the assay**), whether the portion came from the
  50.00 mL mix and the time the stock went in, the glass, the oven setting and the calorimetry ΔT, the
  burst pattern, **t_d and the four multiples computed from it**, **the planned versus the actual
  on-time** of each sample, colour, foam, whether the residue smoked, spills, failures, the dispersion
  volume added and the volume delivered, the filtration notes, whether the filtrate was clear, the
  fridge-in time and the settle hours.
- `data/2026-12-08-synthesis/` also holds the white-light photograph and any notes photographed from
  paper. There is no 365 nm photograph, because no UV source was available.
- The commit lands through a branch and a pull request, because `data/**` is a one-way door in
  `AGENTS.md`: a session cannot be repeated in the same week, and a deleted row is gone.
- `VERIFICATION.md` gets a dated entry: what was run, what it proves, and — explicitly — that no
  measurement of any kind exists: no cuvette and no UV lamp, so the dispersion is a handover form and
  every optical number is the TA's.
- `experiment-plan.md` gets the deviations and the decisions rows; its § Design is marked the superseded
  40 mL lab design and points at this plan and the bench card.
- `route-1-lemon-onion-ammonia.md` is the *procedure of record*: its steps 7–9 (centrifuge, syringe
  filter, evaporate to powder) are replaced by section 8 here, and its ammonia volume is the same
  2.415 mL dose at the 12.00 mL charge. That document is updated in the same commit as this one.

## 13. Handover checklist

Bring to the TA, before 16:00 Wednesday (the card's handover is 15:30, at the door by 15:45):

1. **Five labelled tubes**, each about **3.7 mL** — inside the 4 mL limit — with **the on-time in seconds
   as measured tonight** written on the tube (`C0 <3.12 t_d>`, `A <1.87 t_d>`, `B <2.50 t_d>`,
   `C <3.12 t_d>`, `D <4.06 t_d>`), the oven setting (320 W) and the **12.00 mL charge** on the page. C0 is the ammonia-free control; the other four are
   the time series.
2. One printed page: what varied, what was fixed, the oven setting, the isolation actually used, and the
   two sentences that **no 365 nm photograph was taken** and that **nothing was measured at home** —
   there is no cuvette and no UV lamp here, so every number is yours to take.
3. The printed log, including the hours each tube actually settled.
4. Four questions, asked in person:
   - Can the five suspensions be centrifuged at 6000 rpm now that they are in the lab, even though the
     teaching lab is closed this week?
   - Are 0.22 µm syringe filters available, and can the samples be filtered through them?
   - Which day this week can the characterisation session happen, and may both permitted sessions be
     used (UV-Vis + PL, then DLS only if it changes the paper)?
   - Can you photograph the vials under the laboratory's 365 nm lamp during the measurement session?

## 14. What this run cannot support, and must not claim

- **No home measurement of any kind.** There is no cuvette and no UV lamp available to the student, so
  this run produces no absorbance and no emission number of its own. Every UV-Vis and PL value in the
  paper comes from the TA's session, with the TA's cuvette and the TA's instruments, and the paper says
  so in the methods.
- **No quantum yield.** It needs a quinine sulfate standard series and absorbance below 0.05 at the
  excitation wavelength [feryforgues1999quantum]; neither happens at home this week.
- **No mass yield.** Without evaporation to dryness there is no powder to weigh, and the dispersion
  mass is not the product mass.
- **No particle size.** No DLS, no TEM, no XRD this week.
- **No emission photograph.** No 365 nm source was available for this run, so the only record of the
  emission is the TA's PL spectrum. Nothing here is a picture of the glow.
- **No reproduction of the published energy.** The paper's 1450 W is a label (Brastemp BMS45BBBNA:
  1400 W nominal, 900 W useful) and its 6 min is an endpoint — the charge driven to dryness with the
  residue charred — not a dose. Its printed rating × timer is 5.03× the 103.8 kJ that takes a 40 mL
  charge to a dry residue, so no kilojoule figure and no kilojoule-per-millilitre ratio can be matched,
  and none is claimed. This series is matched by **power density and an over-dry ratio** (26.7 W/g
  against 22.5 W/g; 3.12× drying against 3.13×) and its clock is confirmed on our own oven; the watts
  and the on-times in the log are ours, and the paper says so.
- **No published-scale batch.** Every charge is **0.30 of the published 40 mL** — 12.00 mL in a 6 cm
  glass — and the paper states the scale beside the method, because a change of scale is a variable the
  ladder cannot see. What does carry across is the **NH₃ concentration: 3.33 M here, our matched target
  on an assumed w/w basis**, because a concentration is a ratio, not an amount. That is stated as the
  one thing the scale change preserves, never as evidence that the energy or the heating matched — and
  never as the paper's own molarity, which it does not publish.
- **A control, but a single point.** C0 is one ammonia-free run at one on-time. It can say whether the
  nitrogen source changes the product at 303 s; it cannot attribute emission to carbon dots over the
  molecular fluorophores that form alongside them and that only dialysis would remove [gurel2026fluorophores].
  The paper states that the emission is not attributable to the dots alone.
- **No "6000 rpm", no "dialysed", no "0.22 µm filtered".** The paper states the isolation actually used.
- **No comparison with 23.6 %** except as the published value with the sentence that ours is crude and
  undialysed.
- **A PL peak is an emission energy, not a band gap**, and a radius from the Brus equation would be an
  estimate from a model, never a measurement.

## 15. References

All eleven entries below have a row in [`../literature/AUDIT.md`](../literature/AUDIT.md) and an entry
in [`../paper/references.bib`](../paper/references.bib). Two honesty notes that belong in front of
anyone quoting this list:

- The audit rows record "read: abstract" for every source, checked by DOI redirect + Crossref +
  OpenAlex on 2026-12-02. That understates one of them: the **full text** of Monte-Filho 2019 is
  committed at `literature/pdfs/lemon/montefilho2019_Synthesis-of-highly-fluoresc.txt`, and §2.3
  (synthesis) and §3.1 (optimisation, Fig. 2B) were read there. The audit row should be corrected to
  say so before submission.
- No number in this plan is taken from a source that was not read at least to its abstract, and no
  number in section 8 is taken from a source at all: those are our own estimates, labelled as such.

1. Monte-Filho SS, Andrade SIE, Lima MB, Araujo MCU. Synthesis of highly fluorescent carbon dots from
   lemon and onion juices for determination of riboflavin in multivitamin/mineral supplements.
   *J Pharm Anal* 2019;9(3):209–216. doi:10.1016/j.jpha.2019.02.003 — **the route**: one-step microwave
   carbonisation, 1450 W / 6 min, QY 23.6 %, 6.15 nm, read in full.
2. He M, Zhang J, Wang H, Kong Y, Xiao Y, Xu W. Material and optical properties of fluorescent carbon
   quantum dots fabricated from lemon juice via hydrothermal reaction. *Nanoscale Res Lett*
   2018;13:175. doi:10.1186/s11671-018-2581-7 — lemon-derived emission attributed to oxygen-containing
   surface groups.
3. Ren J, Malfatti L, Innocenzi P. Citric acid derived carbon dots, the challenge of understanding the
   synthesis–structure relationship. *C* 2020;7(1):2. doi:10.3390/c7010002 — temperature, time and
   solvent control the optical properties.
4. Nazar M, Hasan M, Wirjosentono B, Gani BA, Nada CE. Microwave synthesis of carbon quantum dots from
   Arabica coffee ground for fluorescence detection of Fe³⁺, Pb²⁺ and Cr³⁺. *ACS Omega*
   2024;9(18):20571–20581. doi:10.1021/acsomega.4c02254 — 5–10 min microwave windows, 455 nm emission.
5. Ding H, Li X-H, Chen X-B, Wei J-S, Li X-B, Xiong H-M. Surface states of carbon dots and their
   influences on luminescence. *J Appl Phys* 2020;127:231101. doi:10.1063/1.5143819 — surface states
   dominate emission.
6. Dhenadhayalan N, Lin K-C, Suresh R, Ramamurthy P. Unravelling the multiple emissive states in
   citric-acid-derived carbon dots. *J Phys Chem C* 2016;120(2):1252–1261. doi:10.1021/acs.jpcc.5b08516
   — core and surface states explain excitation dependence.
7. van Dam B, Nie H, Ju B, Marino E, Paulusse JMJ, Schall P, Li M, Dohnalová K. Excitation-dependent
   photoluminescence from single-carbon dots. *Small* 2017;13(48):1702098. doi:10.1002/smll.201702098 —
   single dots already show excitation-dependent emission.
8. Gurel A, Cheutin A, Bouaouni Y, Lau S, Bellynck S, Nowak S, Schaming D. Investigation of the
   synthesis of carbon dots from citric acid and urea: evidence of the formation of organic
   fluorophores. *Carbon Trends* 2026;22:100588. doi:10.1016/j.cartre.2025.100588 — molecular
   fluorophores form alongside the particles, so the emission is not evidence of dots alone.
9. Fery-Forgues S, Lavabre D. Are fluorescence quantum yields so tricky to measure? *J Chem Educ*
   1999;76:1260. doi:10.1021/ed076p1260 — the relative method with a standard, and the absorbance limit.
10. Cui L, Ren X, Sun M, Liu H, Xia L. Carbon dots: synthesis, properties and applications.
    *Nanomaterials* 2021;11(12):3419. doi:10.3390/nano11123419 — routes and optical properties, review.
11. Gu S, Hsieh C-T, Ashraf Gandomi Y, Li J, Yue XX, Chang J-K. Tailoring fluorescence emissions,
    quantum yields, and white light emitting from nitrogen-doped graphene and carbon nitride quantum
    dots. *Nanoscale* 2019;11(35):16553–16561. doi:10.1039/c9nr05422g — synthesis conditions set the
    emission wavelength.
