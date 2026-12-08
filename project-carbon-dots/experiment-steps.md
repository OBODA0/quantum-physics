# Experiment steps: route 1, the run itself

The sheet you carry into the kitchen, and the only file to open between now and the handover on
Wednesday 2026-12-09 before 16:00. It is a bench card, not an argument: the reasoning, the published
recipe, the ammonia arithmetic and the oven arithmetic live in
[`synthesis/synthesis-day-plan.md`](synthesis/synthesis-day-plan.md) (§2, §4a, §5a) and the procedure of
record is [`synthesis/route-1-lemon-onion-ammonia.md`](synthesis/route-1-lemon-onion-ammonia.md). Where
this file and that one disagree about a clock, this file wins for this week only, because the run starts
late.

Four batches, one varied parameter (microwave on-time), one control (no ammonia):

| Batch | What it is for |
|---|---|
| T11 | the published energy dose, at our oven's power |
| T7, T15 | whether heating time moves the emission, and in which direction |
| C0 | whether the glow is ammonia chemistry rather than carbon dots |

## 0. The clock that everything hangs off

Settling replaces the centrifuge: **16 h at 4 °C in the dark** (day plan §8), then decant, then paper
filter. Work backwards from the door:

| Constraint | Time |
|---|---|
| Handover, hard | Wed 15:45 (the TA closes at 16:00, "no excuses") |
| Print the page and the log | 45 min before that |
| Photo, filter, decant | 2 h 30 before that |
| **Settling must have finished by** | **Wed 13:15** |
| **Last bottle in the fridge by** | **Tue 21:20** |
| Absolute latest, with the decant pulled to Wed 08:00 | Tue 22:00 |

If the last bottle lands after 22:00, do not write 16 h in the log: decant at **08:00** with whatever
settle has accumulated, record the actual hours as a deviation, and let the paper filter take the rest.
Under gravity a 1 µm aggregate needs ~25 h to fall 3 cm, so a short settle leaves coarse char suspended
and the filter (~20 µm) holds it. An invented "16 h" would be the worse error.

## 1. Six gates, answered before anything is juiced

Write the answer in the log, not in your head. Each one can change the recipe.

| # | Gate | Fail → what changes |
|---|---|---|
| 1 | **Ammonium hydroxide reads 30–33 % NH₃ (w/w)** | If the label is NH₄OH by mass, or a basis you cannot name: stop, and the dose becomes 5.42 mL stock + 4.58 mL water (2.24 M), not 8.1 mL. If there is no bottle at all, the run cannot happen tonight |
| 2 | **Oven label** — this is the Arçelik MD 820: 1200 W drawn, **800 W output**, 2450 MHz | A different oven means redoing §4a before run 1; record power *and* total on-time, never the time alone |
| 3 | **Ultra pure water ≥ 600 mL** | 4 × 8 mL in the vessels + 4 × 100 mL to disperse = 432 mL, plus rinsing. The lab water is promised **Wednesday**, so tonight use the cleanest still water available, keep every dispersion at exactly 100 mL, and put the substitution in the log |
| 4 | **Vessels: 250 mL borosilicate, ≥ 4× the liquid** | With one flask the runs are strictly serial and the clock in §0 may not be met; a second jug halves the day. Never a sealed container |
| 5 | **0.22 µm syringe filter** | If absent, the sample is paper-filtered only. That sentence goes in the log, the page and the paper |
| 6 | **Vials + labels + 365 nm torch + gloves + goggles** | No torch, no emission photo — say so on the page. Label before anything is hot |

## 2. What goes in each vessel

| Batch | Lemon | Onion | Water in vessel | Ammonia | Extra water | Total | On-time |
|---|---|---|---|---|---|---|---|
| Trial (discarded) | 5.0 mL | 0.5 mL | 2.0 mL | 2.0 mL stock | 0.5 mL | 10.0 mL | 11 min |
| **C0** (control) | 20.0 mL | 2.0 mL | 8.0 mL | **none** | 10.0 mL water | 40.0 mL | 11 min |
| **T7** | 20.0 mL | 2.0 mL | 8.0 mL | 8.1 mL stock | 1.9 mL | 40.0 mL | 7 min |
| **T11** | 20.0 mL | 2.0 mL | 8.0 mL | 8.1 mL stock | 1.9 mL | 40.0 mL | 11 min |
| **T15** | 20.0 mL | 2.0 mL | 8.0 mL | 8.1 mL stock | 1.9 mL | 40.0 mL | 15 min |

Juice for the whole day: **80 mL lemon + 8 mL onion**, both strained pulp-free through a coffee filter.
Pulp is not the published condition and it chars. The trial is a quarter of a batch, dose-matched to
T11 (2.03 mL would be exact; 2.0 mL is 1.5 % low and the trial is discarded, so it does not enter any
comparison).

`8.1 mL` is 8.0–8.5 mL inside the bottle's own 30–33 % band and holds the mixture at the 3.33 M target
of day plan §5a. `tools/ammonia_match.py` prints the table and the sensitivity to the two densities.
Add the ammonia **last**, at the bench, with the window open and the flask downwind.

## 3. Burst pattern, every run

Heat 2 min behind the closed door, open, stir once, 1 min pause, repeat until the run's on-time is
reached. The pause exists because ammonia foams hard and the door is the only place to see it.

| On-time | Bursts | Wall clock | Dose at 800 W | Share of the published 522 kJ |
|---|---|---|---|---|
| 7 min | 2-2-2-1 | 10 min | 336 kJ | 64 % |
| 11 min | 2-2-2-2-2-1 | 16 min | 528 kJ | 101 % |
| 15 min | 2-2-2-2-2-2-2-1 | 22 min | 720 kJ | 138 % |

Published dose: 1450 W × 6 min = 522 kJ (Monte-Filho 2019 §2.3). Our 800 W is the rating on this oven's
label; 800 W is rated on a ~1 kg load, so every figure above is an upper bound on the energy that
actually lands in 40 mL.

## 4. Tonight, in order

- [ ] **18:30** Gates §1 answered into `data/2026-12-08-synthesis/log.md`. Four bottles labelled **T7,
      T11, T15, C0** and one beaker "trial" — before anything is hot.
- [ ] **18:50** Juice: strain and measure 80 mL lemon, 8 mL onion.
- [ ] **19:05** Build the trial aliquot, §2.
- [ ] **19:10** **Trial**, 11 min on-time. Record: foam height, minutes to first darkening, liquid
      surviving, whether it climbed the flask. Discard it — it is the oven's calibration, not a sample.
- [ ] **19:36** **C0** in. 20.0 + 2.0 + 8.0 + 10.0 mL **water**. 11 min on-time. Control runs first,
      while the flask is free of ammonia.
- [ ] **20:00** **T7**. 8.1 mL stock + 1.9 mL water. 7 min on-time.
- [ ] **20:18** **T11**. Same charge. 11 min on-time. If the day collapses, this is the run that must
      exist.
- [ ] **20:42** **T15**. Same charge. 15 min on-time.
- [ ] **21:14** Each cooled solid into **100 mL** water, in its own labelled bottle. Cool 10 min before
      touching a hot vessel.
- [ ] **21:35** Four bottles into the fridge, 4 °C, in the dark. **Write the exact time in the log** —
      that timestamp is the whole Wednesday plan.

Behind at 20:30? Cut in this order: the trial first (record that the oven went uncalibrated), then keep
**T11 and C0** and lose the ends of the ladder — the published dose plus the control answer more than a
ladder without a control.

## 5. If it goes wrong

| You see | What to do |
|---|---|
| Pale yellow liquid, little or no solid after 11 min | Extend on-time in 2-min bursts, record every extra minute, mark the batch |
| Violent foaming, spill | Stop, let it settle, restart in a vessel ≥ 4× the liquid. A lost batch is a recorded failure, not a hidden one |
| Clear liquid after cooling | Keep it, label it "no solid", let the spectrum decide whether anything formed |
| Cloudy transfer at the decant | Let it settle another hour; never filter a suspension through paper, it blinds the filter |
| Filter clogs | Change it, note how many were used |
| Only two runs possible | Keep T11 and C0 |

Safety, the three that matter: ammonia vapour — gloves, goggles, window open, face away when the door
opens; never a sealed container, since foam plus a lid is a pressure vessel; hot liquid and steam —
heat-resistant gloves and a 10 min cool.

## 6. Wednesday, to the door

- [ ] **13:15** Decant the top **two thirds** off each bottle, leaving the pellet and the last third.
      The pellet is coarse char, not product.
- [ ] **13:45** Paper filter (~20 µm) into the final labelled vials, one filter per sample.
- [ ] **14:15** Four vials under the **365 nm** torch, one frame, same distance and exposure. Name the
      brightest sample in the log — this is the only emission evidence that survives a lost instrument
      file.
- [ ] **14:45** Print the log and **one page**: what varied, what was fixed, oven power (800 W), and the
      isolation actually used.
- [ ] **15:30** Pack and leave. Four vials + the page + the printed log.

**Three questions, asked in person, not by email:**

1. Can these four suspensions be centrifuged at 6000 rpm now that they are in the lab, even though the
   teaching lab is closed this week?
2. Are 0.22 µm syringe filters available, and can the samples go through them?
3. Which day this week can the characterisation session happen, and may both permitted sessions be used
   — UV-Vis + PL first, DLS only if it changes the paper?

## 7. What the log must contain

`data/2026-12-08-synthesis/log.md`, written during the run, append-only: run ID · juice volumes · water
volume · **ammonia volume and the assay printed on the bottle** · vessel · oven power and its source
(label) · burst count · total on-time · colour · foam · smell · spills · failures · decant and
filtration notes · **fridge-in time**. The UV photograph goes beside it in the same directory.

`data/**` is a one-way door: the commit lands through a branch and a PR, and nobody can repeat this
week. A number that stays on paper is a number that never existed.

## 8. What the sample is, and what it is not

The article must describe the handover sample as:

> crude, settled 16 h at 4 °C, decanted, paper-filtered — **not centrifuged, not 0.22 µm filtered, not
> dialysed**.

No quantum yield (needs a quinine sulfate series and absorbance below 0.05 at the excitation
wavelength), no mass yield (no powder, no weighing), no particle size (no DLS, TEM or XRD this week), no
comparison with the published 23.6 % beyond naming it as the published value with the reason it is not
comparable. A PL peak is an emission energy, not a band gap.

## 9. Where every number here comes from

| Number | Source |
|---|---|
| 20.0 / 2.0 / 8.0 mL, 40 mL, 6 min at 1450 W, 23.6 %, 6.15 nm | Monte-Filho 2019 §2.3 and §3.1, full text in `literature/pdfs/lemon/` |
| 8.1 mL stock + 1.9 mL water, 3.33 M, the 5.42 + 4.58 fallback | day plan §5a, computed by `tools/ammonia_match.py` |
| 800 W output, 1200 W drawn, 2450 MHz | the oven's rating label; the model family's manual for output power |
| 7 / 11 / 15 min, 336 / 528 / 720 kJ, 64 / 101 / 138 % | day plan §4a, arithmetic from 522 kJ |
| 16 h settle, decant ⅔, 20 µm paper filter, the fall times | day plan §8, our own Stokes estimates — labelled as estimates, not measurements |
| 432 mL water, ≥ 600 mL with rinsing, 100 mL dispersion | day plan §5 gate 3 and §7 |
