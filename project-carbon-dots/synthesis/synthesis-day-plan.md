# Synthesis day plan: route 1, carbon dots from lemon and onion juice

Project I, EE4005 Fall 2026. Team: Mohamed Oboda (2111011090), Mert Solmaz (2311011039).
Written 2026-12-08 10:20 for the run that starts today and is handed over on **Wednesday 2026-12-09
before 16:00**. Revised 10:50 the same morning, when the supplied ammonia bottle was read: it is
30–33 %, not the published 25 %, and section 5a carries the substitution. Revised again 12:35, when the
oven's rating label was read: an Arçelik MD 820, which draws 1200 W and delivers **800 W of microwave
output**, so the heating ladder was rescaled to the published energy dose — section 4a. Revised 19:10,
when the no-ammonia control batch was dropped by decision of 2026-12-08: three batches plus the trial
remain, and section 14 carries what the run can no longer claim. Revised 19:25, when the vessel
changed: the only vessels are 10 mL sample tubes and 12.5 mL of the ammonia stock is in hand, so every
charge is scaled to 4.0 mL of the published 40 mL and the ladder is set in seconds — sections 3, 4a
and 5a. The handover is not negotiable: the TA's announcement of 2026-12-07 says "I will not
take anything after 4 pm and there will be no excuses for that".

This document is the operational plan for one day. It is not the plan of record; that is
[`../experiment-plan.md`](../experiment-plan.md), and the procedure of record is
[`route-1-lemon-onion-ammonia.md`](route-1-lemon-onion-ammonia.md). This file exists because the plan
of record was written for a lab session with a centrifuge, and this week there is no lab session.

## 1. Where we actually stand

| Fact | Source |
|---|---|
| The lab session scheduled for the week of 7 Dec is cancelled; students synthesise the carbon dots themselves | Canvas announcement, 2026-12-07 10:04 |
| Synthesis is collected on Wednesday 2026-12-09 until 16:00, nothing later | same announcement |
| Materials were collected from A103; ultra pure water is in hand | A103 pickup, 2026-12-08 |
| Chemicals supplied: ultra pure water, urea, ammonium hydroxide, sodium hydroxide, ethanol. Everything else must be household goods | Canvas announcement, 2026-12-06 20:47 |
| No centrifuge and no 0.22 µm syringe filter this week | no lab session, and neither was supplied |
| The reaction vessels are the 10 mL polypropylene sample tubes: 4.0 mL of charge per tube, 2.5× headroom. There is no 40 mL vessel and none will be bought | user, 2026-12-08 19:25 |
| 12.5 mL of the 30–33 % NH₃ stock is on hand in total, not an open bottle | user, 2026-12-08 19:25 |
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

## 3. What we run, and every place it differs

| Parameter | Published | Ours | Why |
|---|---|---|---|
| Batch scale | 40 mL total | **4.00 mL total, 0.10 of the published charge** | the only vessels are the 10 mL tubes; the published ratio is preserved exactly, so the precursor ratio and the ammonia molarity are unchanged |
| Lemon juice | 20.0 mL, pulp-free | 2.00 mL, pulp-free | unchanged at 0.10 scale |
| Onion juice | 2.0 mL, pulp-free | 0.20 mL, pulp-free | unchanged at 0.10 scale |
| Water in the vessel | 8.0 mL deionised | 0.80 mL ultra pure | unchanged at 0.10 scale |
| Ammonium hydroxide | 10.0 mL of 25 % (v/v) | **0.81 mL of the supplied 30–33 % stock + 0.19 mL extra water** | the supplied bottle is stronger than the reference; section 5a does the arithmetic. The charge then carries the same 3.33 M NH₃ target, which is a concentration and does not scale: 2.27 g of NH₃ in 40 mL is the same 3.33 M as 0.227 g in 4.0 mL |
| Vessel | 250 mL Erlenmeyer | **10 mL screw-cap polypropylene tube**, standing upright in a mug of water | 4.0 mL in a 10 mL tube is 2.5× headroom; the tube is the sample vessel as well, so the dispersion stays in it |
| Heating | 1450 W, 6 min, one shot = 522 kJ | **800 W output**, 20 s bursts with a vent between them, ladder **42 / 66 / 90 s** = 33.4 / 52.7 / 72.0 kJ = 64 / 101 / 138 % of the 52.2 kJ a 4.0 mL charge needs | the oven delivers 800 W and the charge is a tenth of the published one, so the dose per millilitre is what is held constant and heating time stays the varied parameter. Section 4a |
| Batches | one | **three**, labelled with the on-time in seconds once the trial sets it (for example T45 / T70 / T95) | heating time is the varied parameter; the label carries the real seconds, because they are not known before the trial |
| Dispersion | the solid in 100 mL deionised | **to 10 mL per tube**, in the same tube | 4 mL of precursor in 100 mL would fall below the UV-Vis absorbance range, and the tube holds 10 mL |
| Cell separation | 6000 rpm, 30 min | settle 16 h at 4 °C, decant, paper filter | no centrifuge. Section 8 |
| Dialysis | 1 kDa, 24 h | skipped | decision of 2026-12-02, already in the plan of record |
| Drying | rotary evaporation to powder | not attempted | no evaporator, and the sample is handed over as a dispersion |
| Storage | 4 °C, dark | 4 °C, dark | unchanged |

Nothing else changes. In particular the precursor ratio stays at the published 20:2, because §3.1
shows 20:2 was the ratio that maximised QY, and a second variable would make the heating-time series
unreadable.

## 4. Why this route at all

- **It is a one-step domestic-microwave carbonisation of supermarket material**, which is what the
  brief asks for, and the same paper reports 23.6 % QY and 6.15 nm mean size [montefilho2019lemon].
- **The precursor choice is documented**: lemon juice is a source of citric and ascorbic acids, onion
  supplies sulfur, and ammonium hydroxide acts as the nitrogen dopant — the same paper's own
  justification.
- **Microwave time is a documented control knob for optical properties**: in this paper the QY peaks
  at 6 min and falls on either side (Fig. 2B), and reaction time is reported elsewhere to set the
  optical properties of citric-acid dots [ren2020citric]. The 42 / 66 / 90 s on-time ladder is 23 / 36 /
  50 s at the paper's 1450 W, so it brackets a published optimum instead of wandering.
- **The mechanism we intend to test is surface states**, not size confinement: lemon-derived emission
  is attributed to oxygen-containing surface groups [he2018lemon], surface states are argued to
  dominate carbon-dot luminescence [ding2020surface], and multiple emissive states explain
  excitation-dependent emission [dhenadhayalan2016states, vandam2017single]. A red shift with heating
  time is consistent with that picture; an excitation-independent narrow band is not, and would point
  at a molecular fluorophore [gurel2026fluorophores].
- **Microwave, not hydrothermal**: minutes instead of hours, no autoclave. The same approach with
  coffee grounds uses 5–10 min [nazar2024coffee], which is why 23–50 s of 1450 W heating on a 4 mL
  charge is the right window to probe.

## 4a. The oven we have: 800 W output, not 1450 W

The rating label on the oven (Arçelik MD 820; stock no. 8905720100, serial 09 001937 04) states
230–240 V ~ 50 Hz, **1200 W**, 2450 MHz, Class I. Arçelik's manual for this model family gives the
technical data as *power consumption 230–240 V ~ 50 Hz, 1200 W; **output 800 W**; operating frequency
2450 MHz*: the 1200 W on the label is what it draws from the wall, and the microwave power that reaches
the liquid is 800 W — a 67 % efficiency, normal for a domestic magnetron. The 800 W figure that the old
`experiment-plan.md` carried turns out to have been right about this oven.

| | value |
|---|---|
| Published dose | 1450 W × 6 min = **522 kJ** for 40 mL, i.e. **13.05 kJ per mL** |
| Our output power | **800 W** |
| Published dose for the 4.0 mL charge | 13.05 × 4.0 = **52.2 kJ**, which 800 W delivers in 65 s |
| 64 % rung | 0.64 × 52.2 = 33.4 kJ = **42 s** |
| 101 % rung, the middle | 1.01 × 52.2 = 52.7 kJ = **66 s** |
| 138 % rung | 1.38 × 52.2 = 72.0 kJ = **90 s** |
| Same three rungs at the paper's 1450 W | **23 / 36 / 50 s** |
| Bursts at 20 s on, vent, repeat | 42 s = two bursts and 2 s; 66 s = three and 6 s; 90 s = four and 10 s |

Two limits on that arithmetic, recorded here rather than discovered on a graded sample. 800 W is rated
with a ~1 kg water load (IEC 60705), and a 4 mL charge couples far less efficiently still, so
**42 / 66 / 90 s are lower bounds** on the on-time that lands that energy in the liquid: the tube will
need longer, and the trial measures how much longer. That is what sets the ladder, and it sets it in
the order the day runs. The 1.0 mL trial goes first, in 20 s bursts extended 20 s at a time until the
liquid turns pale yellow; its total is the middle rung, and the two rungs beside it are 0.64 and 1.38 of
that total. The labelled on-times are therefore derived from the trial, not chosen in advance — and
`data/**` is append-only, so the label is written once, after the trial, and never corrected.

The second limit: the paper states 1450 W without saying whether that is input or output. If it is
input, as ours is, its output is nearer 970 W and every on-time above is shorter. Once the trial has
set the ladder it is not re-tuned mid-day — a ladder shifted after the first production tube is a
confounded ladder. The trial also says how violently the tube foams, how quickly it darkens and how
much liquid survives; all three go in the log.

## 5. Pre-flight checks: six gates before anything is juiced

Each gate can change the recipe. Record the answer in the log before the first run.

| # | Check | If it fails |
|---|---|---|
| 1 | **Ammonium hydroxide: labelled 30–33 %, with 12.5 mL in hand** (reference is 25 % v/v) | resolved — the substitution and the 2.63 mL the day uses are in section 5a. If the label instead reads a basis other than w/w, redo it there; if the stock in hand is short of 2.63 mL, run two tubes rather than shaving a charge |
| 2 | **Microwave rated power from the label** — resolved: Arçelik MD 820, 1200 W drawn, **800 W output**, 2450 MHz, so the ladder is 42 / 66 / 90 s at the 4.0 mL charge (section 4a) | re-read the label at the oven in front of you. If it is not this oven, redo the arithmetic of 4a before the first run, and record the power and the total on-time, never the time alone |
| 3 | **Volume of ultra pure water** — in hand, so only the volume is checked | 3 × (0.80 + 0.19) mL in the tubes + 3 × 10 mL to disperse = 33 mL, about 35 mL with rinsing. Under that and the dispersion has to shrink to a recorded, uniform volume |
| 4 | **Four 10 mL tubes, and a mug deep enough to stand them in** | one tube is enough only if the runs are serial and washed between; a tube that deforms in the oven is a failed run, not a second attempt in the same tube |
| 5 | **0.22 µm syringe filter available?** | if not, the sample is paper-filtered only. That sentence goes in the log and the paper |
| 6 | **Labels, gloves, goggles — and no UV source** | the 365 nm torch is not obtainable before the handover, so there is no emission photograph and the run is judged on colour and smell alone until the TA measures it. No label means the sample cannot be identified at handover |

## 5a. The reagent we actually have: 30–33 %, not 25 %

The supplied bottle reads **30–33 % w/w NH₃**; the paper's recipe is **25 % (v/v)**. The paper fixes
only the total volume (40 mL), the time (6 min) and the power (1450 W) — it publishes no assay, no
density and no molarity — so every molarity in this table is **ours**, computed from the bases named
in it. `project-carbon-dots/tools/ammonia_match.py` prints the table below and the sensitivity of the
result to the two densities; `--charge 4.0` prints it at our scale. The reference column is the paper's
own 40 mL; our charge is 0.10 of it, so every volume we take is a tenth of the matched volume there —
the molarities, which are what the match is about, do not change.

| | basis | assay | ρ (g/mL) | NH₃ in 10.0 mL | NH₃ in the 40 mL mixture |
|---|---|---|---|---|---|
| reference, as we read it | w/w — **assumed**, the paper says (v/v) | 25 % w/w | 0.907, assumed | 2.27 g = 0.133 mol | **3.33 M — our target, not a published figure** |
| ours, as written | w/w, from the label | 31.5 % w/w | 0.894, label-typical | 2.82 g = 0.165 mol | 4.13 M, +24 % against that target |
| ours, matched | any in 30–33 % | — | — | 2.27 g | 3.33 M |

The conversion carries the decision, so it is written out rather than implied: reading "25 %" as a
**mass** fraction, 10.0 mL × 0.907 g/mL × 0.25 = 2.27 g NH₃ = 0.133 mol, which in 40 mL is 3.33 M — and
the same 3.33 M in our 4.0 mL is 0.227 g = 0.0133 mol. Reading it literally as **volume of liquid
ammonia** — 25 % of the volume as NH₃ at ≈ 0.61 g/mL — gives 2.5 mL × 0.61 = 1.53 g = 0.090 mol, i.e.
**2.24 M**, and the dose-matched volume from our 31.5 % stock would then be **0.542 mL of the stock plus
0.458 mL of extra water** — again to 4.00 mL — not 0.81 mL. The two readings differ by ×1.49, and the
paper does not say which it means.

This plan takes the **w/w reading**, because that is the basis printed on the bottle in hand, and
records the choice in the log in these words. Do not silently "correct" it on the bench: if the label
turns out to state NH₃ by volume, gate 1 has failed and the dose goes to **0.542 mL of stock plus
0.458 mL of extra water**, again to 4.00 mL, with the reason written down. The make-up water is not
optional: 0.542 mL alone leaves 3.54 mL carrying that ammonia, which is 2.53 M, +13 % over the target.

So the tube takes **0.81 mL of the stock plus 0.19 mL extra water**: 2.00 mL lemon + 0.20 mL onion +
0.80 mL water + 0.81 mL ammonia + 0.19 mL water = 4.00 mL total, carrying the 3.33 M target. At 30 %
the matched volume is 0.85 mL, at 33 % it is 0.77 mL — anything in 0.80–0.85 mL sits inside the label's
own range.

The stock budget, stated because 12.5 mL is all there is: three production tubes take 3 × 0.81 = 2.43 mL
and the 1.0 mL trial takes 0.20 mL, so the day uses **2.63 mL of the 12.5 mL** in hand, 21 % of it. The
ammonia is not the binding constraint; the four 10 mL tubes and the afternoon are.

Two honest caveats:

- The paper writes "25 % (v/v)" and names only Sigma-Aldrich, with no assay. If their stock was Sigma's
  standard 28–30 % NH₃ and "25 %" was a loose label, then 10.0 mL as written was close to ours and this
  correction lands us slightly under. Either way the mixture stays inside the published envelope, and
  what matters for the record is that the log says which choice was made.
- w/w is the usual basis for these bottles ("30–33 % w/w NH₃"). The trap is a label quoting **NH₄OH**
  rather than **NH₃** by mass: 100 g of a 31 % NH₃ solution is 64 % NH₄OH (31 / 17.031 × 35.046 =
  63.8 g). Do the arithmetic on the NH₃ figure; if the label's basis is unclear, that is gate 1 failing
  and the question goes to the TA.

What it changes on the bench, beyond those two numbers:

- **Foam.** A quarter more NH₃ per millilitre means the same dose foams harder and earlier. The tube
  has 2.5× headroom and no lid, so vent at every 20 s burst instead of waiting to hear it spill.
- **Vapour.** No fume hood at home: window open, tube downwind, face away when the door opens. This is
  the reason for the 20 s pattern — concentrated ammonia boils near 38 °C, so the vapour starts at once.
- **Nothing else.** Heating time is still the only varied parameter, and all three batches share this
  reagent, so the ladder rungs remain comparable with each other. Only the comparison with
  the paper's 23.6 % shifts — and that comparison is refused on dialysis grounds regardless.

Into the log, in these words: the assay printed on the bottle, the volume taken, and the water top-up.

## 6. Bill of materials

Household, to buy or confirm:

| Item | Amount | Note |
|---|---|---|
| Lemons | 1 (≈ 35 mL juice) | 3 tubes × 2.00 mL plus 0.50 mL for the trial; a lemon gives ~35 mL |
| Onion | 1 (≈ 8 mL juice) | 3 tubes × 0.20 mL plus 0.05 mL for the trial |
| Paper coffee filters | 4 | 3 samples, the trial, and one spare; this is the only filtration |
| 10 mL screw-cap polypropylene tubes | 4 | three production tubes and one for the trial; the tube is the reaction vessel and the sample bottle both |
| Heat-resistant mug, deeper than a tube | 1 | the tubes stand in it, in water, so the load couples and a boil-over runs into the mug rather than the oven floor |
| Labels, marker | | run ID on the tube, and the on-time in seconds written after the trial |
| Gloves, goggles | | ammonia |
| Syringe, 1 mL | 1 | the smallest volume on the day is 0.19 mL; a kitchen measure cannot see it |

Lab-supplied, already in hand: ultra pure water (about 35 mL is used and the supply covers it),
ammonium hydroxide (12.5 mL of the 30–33 % stock, of which the day uses 2.63 mL), and nothing else
that this procedure needs.

## 7. The run sheet

Times are local. Everything after 16:00 Tuesday is settling, which needs no attention.

| Clock | Step | What exactly | Why it is in this order |
|---|---|---|---|
| 10:30 | Checks | section 5, six gates, answers in the log | a wrong ammonia assay or a 700 W oven invalidates every run after it |
| 11:00 | Shop | section 6 | juice is fresh; a day-old lemon loses yield |
| 11:45 | Log and labels | create `data/2026-12-08-synthesis/log.md`; wire-label three tubes with the run ID and leave the seconds blank | the log is written before the first run, never reconstructed after; the seconds are not known until the trial |
| 12:00 | Juice | strain pulp through the coffee filter; measure 6.5 mL lemon, 0.65 mL onion | pulp-free is the published condition, and pulp chars |
| 12:30 | **Trial** | 1.0 mL: 0.50 lemon + 0.05 onion + 0.20 water + 0.20 stock + 0.05 water, tube standing in a mug of water, **20 s bursts, extended 20 s at a time until the liquid turns pale yellow**; write the total in the log | this is what sets the ladder; 800 W into 1 mL is far from the rated load, so the middle on-time is measured, not predicted. Discard the trial |
| 13:00 | Ladder | from the trial's total T: short 0.64 T, middle 1.01 T, long 1.38 T, each rounded to 5 s; write the three labels now | the label is the on-time, and `data/**` is append-only, so it is written once, after the trial |
| 13:30 | Run short | 2.00 + 0.20 + 0.80 + **0.81 mL of the 30–33 % stock + 0.19 mL water**, the short on-time, 20 s bursts | ascending on-time; the hour before it is slack for a late start at the juicer |
| 14:00 | Run middle | same charge, the middle on-time | the published dose per millilitre; if the day collapses, this is the run that must exist |
| 14:35 | Run long | same charge, the long on-time | the top of the ladder |
| 15:10 | Disperse | each cooled solid to **10 mL** in its own tube; record the volume actually used | the crude stock at a concentration the UV-Vis can read, and this is what is handed over |
| 16:00 | Settle | 4 °C, dark, 16 h | section 8 |
| Wed 08:00 | Decant | top two thirds, without disturbing the pellet | the pellet is the coarse char, not the product |
| Wed 08:30 | Filter | paper filter back into the final labelled tube | removes the remaining coarse fraction; not a 0.22 µm filter |
| Wed 09:00 | Photo | each tube under white light, same distance and exposure, one frame; record the colour of each | colour is the only emission evidence this run can make for itself; no 365 nm source was available |
| Wed 10:00 | Paperwork | print the log and a one-page table of what varied | the TA reads a page, not a repository |
| Wed 15:45 | Hand over | three tubes + the page + the four questions in section 13 | 15 minutes of margin, not 5 |

The runs are now a minute or two of heating plus vents, not 10–22 min, so this clock has slack at every
step: what the sheet fixes is the order, and the 16:00 settle is the hard constraint.

Burst pattern for every run: **20 s on, open the door and vent, 20 s off, repeat** until that run's total
on-time is reached. The tube stands in a mug of water, uncapped; it is never sealed. Concentrated ammonia
boils near 38 °C and foams hard, so every vent is part of the run rather than a pause in it, and a tube
that bulges or softens is a failed run — polypropylene is not borosilicate.

## 8. Isolation without a centrifuge

The centrifuge is not a convenient way to clear a liquid. At 6000 rpm on a rotor of 7–13 cm the
samples sit at roughly 2,800–5,200 × g, and a 1 µm aggregate falls 3 cm in about 23 seconds. Under
gravity that same aggregate needs about 25 hours. **A carbon dot of 6 nm needs about 80 years under
gravity, and about 177 hours even at 4,000 × g** — the centrifuge never pellets the dots; it pellets
what they are stuck to and leaves the dots in the supernatant.

So the substitute is not "wait longer at 6000 rpm"; it is the same physical separation, slower, at 1 g:

1. **Settle 16 h at 4 °C in the dark.** The ≥ 1 µm fraction (char, unreacted solid) reaches the bottom;
   the colloid stays suspended.
2. **Decant the top two thirds**, leaving the pellet and the last third behind.
3. **Filter through paper** (~20 µm), which holds back what did not settle.

What this does **not** do: it does not remove molecules — the unreacted citric acid, the fluorophores
that form alongside the particles [gurel2026fluorophores], the ammonia-derived species. Dialysis was
supposed to remove those, and dialysis is skipped by decision. Paper filtration removes particles ten
thousand times larger than a dot, and nothing in between. The sample handed over is therefore:

> crude, settled 16 h at 4 °C, decanted, paper-filtered, **not centrifuged, not 0.22 µm filtered,
> not dialysed**.

That sentence goes in the paper next to any optical number, and the published 23.6 % is quoted only
with the reason it is not comparable.

Numbers in this section are our own Stokes-law estimates (spherical particles, Δρ ≈ 600 kg/m³ between
carbon and water, η = 1.0 mPa·s), not measurements and not quoted from a source. They are order-of-
magnitude arguments for a decision, not results.

## 9. What each batch is for

| Batch | Rules out |
|---|---|
| the middle rung, 1.01 T | reproduces the published energy dose per millilitre, at our power and at 0.10 scale |
| the short and long rungs, 0.64 T and 1.38 T | whether heating time moves the emission, and in which direction |

Three runs, one variable (time). What that set cannot rule out is in section 14.

## 10. Safety

- 25 % ammonium hydroxide releases strong vapour: gloves and goggles on, work near an open window, add
  the ammonia last, and never lean over the open tube. **Ours is 30–33 %, so the vapour and the foam
  are worse than the published recipe implies** (section 5a).
- Never a lid on a tube: foam plus a closed cap is a pressure vessel, and a 4 mL charge in a 10 mL tube
  has only 2.5× headroom to start with.
- **Polypropylene is not borosilicate.** Abort the run on a bulge, a softening wall or a hot-plastic
  smell, discard the tube and record the failure; a deformed tube is never reused.
- 20 s on, then open the door and vent away from the face. Concentrated ammonia boils near 38 °C, so the
  tube fumes sooner than a water load would.
- Hot liquid and steam: heat-resistant gloves, and leave the tube standing in its mug until it is cool
  enough to hold, about 10 min.
- Label every tube **before** it is hot, not after.
- A spill of ammonia solution is diluted with plenty of water and ventilated; it is not wiped with a
  dry cloth.

## 11. If it goes wrong

| Failure | What you see | What to do |
|---|---|---|
| Oven too weak | pale liquid, no darkening, after several 20 s steps added in the trial | keep extending in 20 s steps **during the trial only** and record every one; the ladder is set from that total, and a rung added later confounds it |
| Too much ammonia, or a tube charged past 4.0 mL | violent foaming, foam at the cap, a bulge | stop, let it stand, re-charge 4.00 mL in a fresh tube; a lost batch is a recorded failure, not a hidden one |
| Tube deforms | a bulge, a soft wall, a hot-plastic smell | abort, discard the tube, record it as a failed run; the tube is not reused and the batch is not re-run in it |
| No solid at all in a run | clear liquid after cooling | keep it, label it "no solid", and let the spectrum decide whether anything formed |
| Pellet disturbed during decant | cloudy transfer | let it settle another hour; do not filter a cloudy suspension through paper, it blinds the filter |
| Only two runs possible | time lost to a failed batch | keep the middle and the short rung: the published dose plus 0.64 of it still shows a shift with heating time |
| Filter clogs | flow stops | change the filter, note how many were used |

## 12. What gets recorded, and where

- `data/2026-12-08-synthesis/log.md`, written during the run, append-only: run ID, the charge volumes
  (juice, water, ammonia **with the assay**), the trial's total on-time and the three labels it set,
  vessel and tube, oven power, burst pattern, total on-time, colour, foam, smell, spills, failures,
  the dispersion volume actually used, decant and filtration notes.
- `data/2026-12-08-synthesis/` also holds the white-light photograph and any notes photographed from
  paper. There is no 365 nm photograph, because no UV source was available.
- The commit lands through a branch and a pull request, because `data/**` is a one-way door in
  `AGENTS.md`: a session cannot be repeated in the same week, and a deleted row is gone.
- `VERIFICATION.md` gets a dated entry: what was run, what it proves, and — explicitly — that no
  optical measurement exists yet.
- `experiment-plan.md` gets the deviations, and they are now written there — this plan no longer runs
  ahead of the plan of record: no centrifugation, no 0.22 µm filtration, no dialysis, no UV source, a
  **800 W** oven instead of 1450 W so the ladder is rescaled by energy (section 4a), the 0.10 scale in
  10 mL tubes, the dispersion-to-10 mL handover, the **reagent substitution** (0.81 mL of the supplied
  30–33 % stock in place of 1.0 mL of 25 %, dose-matched per section 5a), and the **T<seconds> labels**
  that replace the colliding S4/S6/S8 names.
- `route-1-lemon-onion-ammonia.md` is the *procedure of record*: its steps 7–9 (centrifuge, syringe
  filter, evaporate to powder) are replaced by section 8 here, and its ammonia volume is the same
  0.81 mL dose. That document is updated in the same commit as this one, not afterwards.

## 13. Handover checklist

Bring to the TA, before 16:00 Wednesday:

1. Three labelled tubes, one per rung: the measured on-time in seconds written on the tube (for example
   T45, T70, T95), the oven power (800 W) and the 4.0 mL charge.
2. One printed page: what varied, what was fixed, the oven power, the isolation actually used, and the
   sentence that **no 365 nm photograph was taken**.
3. The printed log.
4. Four questions, asked in person:
   - Can the three suspensions be centrifuged at 6000 rpm now that they are in the lab, even though the
     teaching lab is closed this week?
   - Are 0.22 µm syringe filters available, and can the samples be filtered through them?
   - Which day this week can the characterisation session happen, and may both permitted sessions be
     used (UV-Vis + PL, then DLS only if it changes the paper)?
   - Can you photograph the vials under the laboratory's 365 nm lamp during the measurement session?

## 14. What this run cannot support, and must not claim

- **No quantum yield.** It needs a quinine sulfate standard series and absorbance below 0.05 at the
  excitation wavelength [feryforgues1999quantum]; neither happens at home this week.
- **No mass yield.** Without evaporation to dryness there is no powder to weigh, and the dispersion
  mass is not the product mass.
- **No particle size.** No DLS, no TEM, no XRD this week.
- **No emission photograph.** No 365 nm source was available for this run, so the only record of the
  emission is the TA's PL spectrum. Nothing here is a picture of the glow, and the paper's emission
  figure comes from that spectrum.
- **No published-scale batch.** Every charge is 0.10 of the published 40 mL, in a 10 mL tube; the paper
  states the scale beside the method, because a change of scale is a variable the ladder cannot see.
- **No reagent control.** Nothing in this run tells dot emission apart from the molecular fluorophores
  that form alongside the particles and that only dialysis would remove (section 8)
  [gurel2026fluorophores]. The paper states that the emission is not attributable to carbon dots over
  those by-products.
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
