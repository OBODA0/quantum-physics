# Synthesis day plan: route 1, carbon dots from lemon and onion juice

Project I, EE4005 Fall 2026. Team: Mohamed Oboda (2111011090), Mert Solmaz (2311011039).
Written 2026-12-08 10:20 for the run that starts today and is handed over on **Wednesday 2026-12-09
before 16:00**. Revised 10:50 the same morning, when the supplied ammonia bottle was read: it is
30–33 %, not the published 25 %, and section 5a carries the substitution. Revised again 12:35, when the
oven's rating label was read: an Arçelik MD 820, which draws 1200 W and delivers **800 W of microwave
output**, so the heating ladder was rescaled to the published energy dose — section 4a. Revised 19:10,
when the no-ammonia control batch was dropped by decision of 2026-12-08: three batches plus the trial
remain, and section 14 carries what the run can no longer claim. The handover is not negotiable: the TA's announcement of 2026-12-07 says "I will not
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
| Lemon juice | 20.0 mL, pulp-free | 20.0 mL, pulp-free | unchanged |
| Onion juice | 2.0 mL, pulp-free | 2.0 mL, pulp-free | unchanged |
| Water in the vessel | 8.0 mL deionised | 8.0 mL ultra pure | unchanged |
| Ammonium hydroxide | 10.0 mL of 25 % (v/v) | 10.0 mL made up as **8.1 mL of the supplied 30–33 % stock + 1.9 mL extra water** | the supplied bottle is stronger than the reference; section 5a does the arithmetic. The mixture then carries the same 3.33 M NH₃ target, derived — not published — in that section |
| Vessel | 250 mL Erlenmeyer | 250 mL borosilicate flask or jug, ≥ 4× the liquid | ammonia foams violently; the headspace is the safety margin |
| Heating | 1450 W, 6 min, one shot = 522 kJ | **800 W output** — the oven's rated microwave power — in 2-min bursts with 1-min pauses, ladder **7 / 11 / 15 min on-time** = 336 / 528 / 720 kJ = 64 / 101 / 138 % of the published dose | the oven draws 1200 W and delivers 800 W, so 6 min at our power is 55 % of the published energy. The ladder is rescaled so its middle rung *is* the published dose, and heating time stays the varied parameter. Section 4a |
| Batches | one | **three**: T7 (7 min), T11 (11 min), T15 (15 min) | heating time is the varied parameter, and the `T` prefix keeps these labels apart from the `S0`–`S4` series in `experiment-plan.md`, where `S4` means 8 min |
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
  optical properties of citric-acid dots [ren2020citric]. The 7 / 11 / 15 min on-time ladder is 3.9 / 6.1 /
  8.3 min at the paper's 1450 W, so it brackets a published optimum instead of wandering.
- **The mechanism we intend to test is surface states**, not size confinement: lemon-derived emission
  is attributed to oxygen-containing surface groups [he2018lemon], surface states are argued to
  dominate carbon-dot luminescence [ding2020surface], and multiple emissive states explain
  excitation-dependent emission [dhenadhayalan2016states, vandam2017single]. A red shift with heating
  time is consistent with that picture; an excitation-independent narrow band is not, and would point
  at a molecular fluorophore [gurel2026fluorophores].
- **Microwave, not hydrothermal**: minutes instead of hours, no autoclave. The same approach with
  coffee grounds uses 5–10 min [nazar2024coffee], which is why 3.9–8.3 published-equivalent minutes is
  the right window to probe.

## 4a. The oven we have: 800 W output, not 1450 W

The rating label on the oven (Arçelik MD 820; stock no. 8905720100, serial 09 001937 04) states
230–240 V ~ 50 Hz, **1200 W**, 2450 MHz, Class I. Arçelik's manual for this model family gives the
technical data as *power consumption 230–240 V ~ 50 Hz, 1200 W; **output 800 W**; operating frequency
2450 MHz*: the 1200 W on the label is what it draws from the wall, and the microwave power that reaches
the liquid is 800 W — a 67 % efficiency, normal for a domestic magnetron. The 800 W figure that the old
`experiment-plan.md` carried turns out to have been right about this oven.

| | value |
|---|---|
| Published dose | 1450 W × 6 min = **522 kJ** |
| Our output power | **800 W** |
| On-time that delivers 522 kJ | **10 min 52 s** |
| 6 min at 800 W — the rung the plan used before this reading | 288 kJ = **55 %** of the published dose |
| Ladder as run, on-time | **7 / 11 / 15 min** → 336 / 528 / 720 kJ = **64 / 101 / 138 %** |
| Same ladder in 1450 W-equivalent minutes | **3.9 / 6.1 / 8.3 min** |
| Wall clock with the 2-on/1-off pattern | **10 / 16 / 22 min** |

Two limits on that arithmetic, recorded here rather than discovered on a graded sample. 800 W is rated
with a ~1 kg water load (IEC 60705), and 40 mL couples far less efficiently, so every figure above is an
*upper bound* on the energy that actually lands in the liquid. And the paper states 1450 W without saying
whether that is input or output; if it is input, as ours is, its output is nearer 970 W and the matched
on-time falls to ~9 min. The quarter-scale trial at 12:30 measures where this oven sits: how violently it
foams, how quickly it darkens, how much liquid survives. The answer goes in the log, and the ladder is not
re-tuned mid-day on the strength of one trial — a ladder shifted after run one is a confounded ladder.

## 5. Pre-flight checks: six gates before anything is juiced

Each gate can change the recipe. Record the answer in the log before the first run.

| # | Check | If it fails |
|---|---|---|
| 1 | **Ammonium hydroxide: labelled 30–33 %** (reference is 25 % v/v) | resolved — the substitution is in section 5a. If the label instead reads a basis other than w/w, redo it there |
| 2 | **Microwave rated power from the label** — resolved: Arçelik MD 820, 1200 W drawn, **800 W output**, 2450 MHz, so the ladder is 7 / 11 / 15 min on-time (section 4a) | re-read the label at the oven in front of you. If it is not this oven, redo the arithmetic of 4a before the first run, and record the power and the total on-time, never the time alone |
| 3 | **Volume of ultra pure water** — in hand, so only the volume is checked | 3 × 8 mL in the vessels + 3 × 100 mL to disperse = 324 mL, plus rinsing. Under ~600 mL and the dispersion step has to shrink to a recorded, uniform volume |
| 4 | **Three vessels, or one plus rinsing** | with one flask the runs are strictly serial; a second borosilicate jug halves the day |
| 5 | **0.22 µm syringe filter available?** | if not, the sample is paper-filtered only. That sentence goes in the log and the paper |
| 6 | **Vials, labels, 365 nm torch, gloves, goggles** | no photo means no qualitative emission evidence; no label means the sample cannot be identified at handover |

## 5a. The reagent we actually have: 30–33 %, not 25 %

The supplied bottle reads **30–33 % w/w NH₃**; the paper's recipe is **25 % (v/v)**. The paper fixes
only the total volume (40 mL), the time (6 min) and the power (1450 W) — it publishes no assay, no
density and no molarity — so every molarity in this table is **ours**, computed from the bases named
in it. `project-carbon-dots/tools/ammonia_match.py` prints the table below and the sensitivity of the
result to the two densities.

| | basis | assay | ρ (g/mL) | NH₃ in 10.0 mL | NH₃ in the 40 mL mixture |
|---|---|---|---|---|---|
| reference, as we read it | w/w — **assumed**, the paper says (v/v) | 25 % w/w | 0.907, assumed | 2.27 g = 0.133 mol | **3.33 M — our target, not a published figure** |
| ours, as written | w/w, from the label | 31.5 % w/w | 0.894, label-typical | 2.82 g = 0.165 mol | 4.13 M, +24 % against that target |
| ours, matched | any in 30–33 % | — | — | 2.27 g | 3.33 M |

The conversion carries the decision, so it is written out rather than implied: reading "25 %" as a
**mass** fraction, 10.0 mL × 0.907 g/mL × 0.25 = 2.27 g NH₃ = 0.133 mol, which in 40 mL is 3.33 M.
Reading it literally as **volume of liquid ammonia** — 25 % of the volume as NH₃ at ≈ 0.61 g/mL —
gives 2.5 mL × 0.61 = 1.53 g = 0.090 mol, i.e. **2.24 M**, and the dose-matched volume from our
31.5 % stock would then be **5.42 mL of the stock plus 4.58 mL of extra water** — again to 40.0 mL —
not 8.1 mL. The two readings differ by ×1.49, and the paper does
not say which it means.

This plan takes the **w/w reading**, because that is the basis printed on the bottle in hand, and
records the choice in the log in these words. Do not silently "correct" it on the bench: if the label
turns out to state NH₃ by volume, gate 1 has failed and the dose goes to **5.42 mL of stock plus
4.58 mL of extra water**, again to 40.0 mL, with the reason written down. The make-up water is not
optional: 5.42 mL alone leaves 35.4 mL carrying that ammonia, which is 2.53 M, +13 % over the target.

So the batch takes **8.1 mL of the stock plus 1.9 mL extra water**: 20.0 mL lemon + 2.0 mL onion +
8.0 mL water + 8.1 mL ammonia + 1.9 mL water = 40.0 mL total, carrying the 3.33 M target. At 30 %
the matched volume is 8.5 mL, at 33 % it is 7.7 mL — anything in 8.0–8.5 mL sits inside the label's own
range.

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

- **Foam.** A quarter more NH₃ per millilitre means the same dose foams harder and earlier. Keep the
  vessel at ≥ 4× the liquid (the 250 mL flask is right) and open the door at the first 2-min pause
  instead of waiting to hear it spill.
- **Vapour.** No fume hood at home: window open, flask downwind, face away when the door opens.
- **Nothing else.** Heating time is still the only varied parameter, and all three batches share this
  reagent, so the ladder rungs remain comparable with each other. Only the comparison with
  the paper's 23.6 % shifts — and that comparison is refused on dialysis grounds regardless.

Into the log, in these words: the assay printed on the bottle, the volume taken, and the water top-up.

## 6. Bill of materials

Household, to buy or confirm:

| Item | Amount | Note |
|---|---|---|
| Lemons | 6 (≈ 80 mL juice) | 3 runs × 20.0 mL plus the quarter-scale trial; a lemon gives ~35 mL |
| Onion | 1–2 (≈ 8 mL juice) | 3 runs × 2.0 mL plus the trial |
| Paper coffee filters | 6 | 3 samples, the trial, and spares; this is the only filtration |
| Borosilicate flask or jug | 1–2, ≥ 250 mL | must be microwave-safe; never a sealed container |
| Amber bottles or foil-wrapped bottles | 3, ~120 mL | the dispersion lives here |
| Labels, marker | | date, run, minutes |
| Gloves, goggles | | ammonia |
| 365 nm torch | 1 | if available; the photo is qualitative only |
| Syringe or measuring cylinder | 1 | volumes are the only quantitative record of the day |

Lab-supplied, already in hand: ultra pure water (≥ 600 mL), ammonium hydroxide, and nothing else that
this procedure needs.

## 7. The run sheet

Times are local. Everything after 16:00 Tuesday is settling, which needs no attention.

| Clock | Step | What exactly | Why it is in this order |
|---|---|---|---|
| 10:30 | Checks | section 5, six gates, answers in the log | a wrong ammonia assay or a 700 W oven invalidates every run after it |
| 11:00 | Shop | section 6 | juice is fresh; a day-old lemon loses yield |
| 11:45 | Log and labels | create `data/2026-12-08-synthesis/log.md`; label three bottles T7, T11, T15 | the log is written before the first run, never reconstructed after |
| 12:00 | Juice | strain pulp through the coffee filter; measure 80 mL lemon, 8 mL onion | pulp-free is the published condition, and pulp chars |
| 12:30 | **Trial** | quarter-scale aliquot, same power, same burst pattern, **11 min on-time** | calibrates this oven once, instead of discovering its behaviour on a graded sample; the middle rung, so it is directly comparable to T11. Discard the trial |
| 13:30 | Run T7 | 20.0 + 2.0 + 8.0 + **8.1 mL of the 30–33 % stock + 1.9 mL water**, **7 min on-time** (≈ 10 min wall) | ascending on-time, so the flask cools in the shortest gap; the hour before it is slack for a late start at the juicer |
| 14:00 | Run T11 | same, **11 min on-time** (≈ 16 min wall) | the published dose; if the day collapses, this is the run that must exist |
| 14:35 | Run T15 | same, **15 min on-time** (≈ 22 min wall) | the top of the ladder |
| 15:10 | Disperse | each cooled solid into 100 mL ultra pure water, into its labelled bottle | the crude stock; this is what is handed over |
| 16:00 | Settle | 4 °C, dark, 16 h | section 8 |
| Wed 08:00 | Decant | top two thirds, without disturbing the pellet | the pellet is the coarse char, not the product |
| Wed 08:30 | Filter | paper filter into final labelled vials | removes the remaining coarse fraction; not a 0.22 µm filter |
| Wed 09:00 | Photo | three vials under 365 nm, same distance and exposure, one frame | the only emission evidence that survives a lost instrument file |
| Wed 10:00 | Paperwork | print the log and a one-page table of what varied | the TA reads a page, not a repository |
| Wed 15:45 | Hand over | three vials + the page + the three questions in section 13 | 15 minutes of margin, not 5 |

Burst pattern for every run, at whatever power the oven has: heat 2 min, pause 1 min, stir once, repeat
until the total time for that run is reached. The pause is there because ammonia foams hard and a
boil-over loses the batch.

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
| T11 | reproduces the published energy dose, at our power |
| T7, T15 | whether heating time moves the emission, and in which direction |

Three runs, one variable (time). What that set cannot rule out is in section 14.

## 10. Safety

- 25 % ammonium hydroxide releases strong vapour: gloves and goggles on, work near an open window, add
  the ammonia last, and never lean over the open flask. **Ours is 30–33 %, so the vapour and the foam
  are worse than the published recipe implies** (section 5a).
- Never a sealed container. Foam plus a closed lid is a pressure vessel.
- Heat in bursts behind the closed microwave door; vent the flask away from the face before opening it.
- Hot liquid and steam: heat-resistant gloves, and let each run cool 10 min before touching it.
- Label every bottle **before** it is hot, not after.
- A spill of ammonia solution is diluted with plenty of water and ventilated; it is not wiped with a
  dry cloth.

## 11. If it goes wrong

| Failure | What you see | What to do |
|---|---|---|
| Oven too weak | pale yellow liquid, little or no solid after 11 min | extend total on-time in 2-min bursts, record every extra minute, and mark the batch |
| Too much ammonia, or too small a flask | violent foaming, spill | stop, let it settle, restart with a flask ≥ 4× the volume; a lost batch is a recorded failure, not a hidden one |
| No solid at all in a run | clear liquid after cooling | keep it, label it "no solid", and let the spectrum decide whether anything formed |
| Pellet disturbed during decant | cloudy transfer | let it settle another hour; do not filter a cloudy suspension through paper, it blinds the filter |
| Only two runs possible | time lost to a failed batch | keep T11 and T7: the published dose plus the shortest rung still shows a shift with heating time, and T7 is the cheaper run against the 16 h settle |
| Filter clogs | flow stops | change the filter, note how many were used |

## 12. What gets recorded, and where

- `data/2026-12-08-synthesis/log.md`, written during the run, append-only: run ID, juice volumes,
  water volume, ammonia volume **and assay**, vessel, oven power, burst pattern, total on-time, colour,
  foam, smell, spills, failures, decant and filtration notes.
- `data/2026-12-08-synthesis/` also holds the UV-lamp photograph and any notes photographed from paper.
- The commit lands through a branch and a pull request, because `data/**` is a one-way door in
  `AGENTS.md`: a session cannot be repeated in the same week, and a deleted row is gone.
- `VERIFICATION.md` gets a dated entry: what was run, what it proves, and — explicitly — that no
  optical measurement exists yet.
- `experiment-plan.md` gets the deviations, and they are now written there — this plan no longer runs
  ahead of the plan of record: no centrifugation, no 0.22 µm filtration, no dialysis, a **800 W** oven
  instead of 1450 W so the ladder is rescaled by energy (section 4a), the dispersion-not-powder handover, the **reagent substitution** (8.1 mL of the supplied
  30–33 % stock instead of 10.0 mL of 25 %, dose-matched per section 5a), and the **T7/T11/T15 batch
  names** that replace the colliding S4/S6/S8 labels.
- `route-1-lemon-onion-ammonia.md` is the *procedure of record*: its steps 7–9 (centrifuge, syringe
  filter, evaporate to powder) are replaced by section 8 here, and its ammonia volume is the same
  8.1 mL dose. That document is updated in the same commit as this one, not afterwards.

## 13. Handover checklist

Bring to the TA, before 16:00 Wednesday:

1. Three labelled vials: T7, T11, T15 — date, on-time in minutes, oven power (800 W).
2. One printed page: what varied, what was fixed, oven power, and the isolation actually used.
3. The printed log.
4. Three questions, asked in person:
   - Can the three suspensions be centrifuged at 6000 rpm now that they are in the lab, even though the
     teaching lab is closed this week?
   - Are 0.22 µm syringe filters available, and can the samples be filtered through them?
   - Which day this week can the characterisation session happen, and may both permitted sessions be
     used (UV-Vis + PL, then DLS only if it changes the paper)?

## 14. What this run cannot support, and must not claim

- **No quantum yield.** It needs a quinine sulfate standard series and absorbance below 0.05 at the
  excitation wavelength [feryforgues1999quantum]; neither happens at home this week.
- **No mass yield.** Without evaporation to dryness there is no powder to weigh, and the dispersion
  mass is not the product mass.
- **No particle size.** No DLS, no TEM, no XRD this week.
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
