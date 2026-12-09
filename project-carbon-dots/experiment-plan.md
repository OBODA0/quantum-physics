# Experiment plan (Project I)

Status: **draft for the make-up meeting with Asst. Prof. Talha Erdem. The precursor is not decided.**
Nothing here is measured. Citations are the audited sources in `literature/AUDIT.md`; keys match
`paper/references.bib`.

## Precursor (open)

The screening ticket decides this. Until it closes, every protocol below is written for **the chosen
precursor**, and the numbers in the "why" section are evidence for the candidates, not a decision.

## Decision, 2026-12-02

The instructor was met and the route is fixed: **lemon + onion juice + 25 % ammonia, domestic
microwave** (Monte-Filho 2019, `10.1016/j.jpha.2019.02.003`). The full procedure, from shopping list
to quantum yield, is in [`synthesis/route-1-lemon-onion-ammonia.md`](synthesis/route-1-lemon-onion-ammonia.md).

**One deviation, taken deliberately: no dialysis.** The published 23.6 % was measured after 24 h of
1 kDa dialysis, which removes the unreacted molecules. Without it:

- the quantum yield we measure is a **crude, undialysed** number and is not comparable with 23.6 %;
- the mass we call "yield" includes those molecules, so it is an upper bound;
- small fluorescent by-products may contribute to the signal, so part of what glows may not be carbon
  dots.

What we do instead, so the paper can still say something true:

1. Centrifuge 30 min at 6000 rpm, then a 0.22 um syringe filter, so at least the particulates are gone.
   **Superseded for the 8-9 December home run:** there is no centrifuge and no syringe filter, so the
   isolation is a quarter paper filter into a mug and a 3.7 mL draw with a 5 mL syringe, then the
   filtrate settles 13-15 h at 4 °C ([`synthesis/synthesis-day-plan.md`](synthesis/synthesis-day-plan.md) §8).
2. Report the number as "crude, undialysed" everywhere, next to the published 23.6 % with the reason
   they differ.
3. If 1 kDa tubing turns out to be available on the day, dialyse one 6-minute batch as an internal
   comparison; that costs 24 h and settles the size of the effect.

A **control batch** — the same charge with water in place of the ammonia — was planned here on
2026-12-02, dropped on 2026-12-08 19:10, and **reinstated on 2026-12-08 22:00 as C0**: the same 12.00 mL
charge with 2.415 mL of water where the stock goes, and the run that is watched to read the charge's
drying time (decisions log). It is one point at one on-time — it can say whether the nitrogen source
changes the product, and it still cannot attribute the emission to carbon dots over the molecular
fluorophores that dialysis would have removed. The paper says both.

| Rank | Route | Verified number | The catch |
|---|---|---|---|
| **1** | Lemon + onion juice + ammonia, domestic microwave | 1450 W, 6 min, **23.6 %**, 6.15 nm (Monte-Filho 2019) | needs 10 mL of 25 % ammonia |
| **2** | Tea leaves, microwave, nothing added | 700 W, five 1-min bursts (Rathee 2025) | yield not stated; may be dim |
| **3** | Lemon juice, microwave, nothing added | 0.74 % (Mozioğlu 2022) | known to work, known to be dim |
| **4** | Tea waste + urea, microwave | optimum 10 min + 0.5 g urea (Putri 2025) | yield unstated; two variables at once |
| **5** | Lemon peel, furnace then microwave | **49.5 %**, 4.46 nm (Kundu 2023) | needs a 200 C muffle furnace for 2 h |
| **6** | Tea waste, autoclave | **40.9 %** (Sharma 2024) | 9 h in an autoclave |
| — | Green tea leaves, microwave | ~45 % claimed (Kaur 2025) | paper unreachable: no protocol |

## What "household" covers, step by step

Checked against the four full texts, not the abstracts. Every synthesis can start on a kitchen counter.
**No route's isolation step can.** All four need a centrifuge; two also need a 0.2 um syringe filter,
one needs dialysis tubing, one a bath sonicator.

| Route | Anything non-household going in? | Synthesis | Isolation, exactly as published | Lab tools it needs | QY |
|---|---|---|---|---|---|
| Lemon juice, plain (Mozioğlu 2022) | no: lemon juice only | domestic microwave | centrifuge 2 min at 17,000 g, then 0.2 um syringe filter; SpeedVac to weigh the yield | centrifuge, syringe filter, vacuum concentrator | 0.74 % |
| Tea leaves (Rathee 2025) | 2 mL acetic acid, i.e. vinegar, plus 100 mL water | 90 C extraction 10 min, then 700 W for five 1-min bursts | bath sonicator 15-20 min, centrifuge 10 min at 10,000 rpm, filter | sonicator, centrifuge | not stated |
| Tea waste + urea (Putri 2025) | urea | domestic microwave | centrifuge, then 0.22 um syringe filter | centrifuge, syringe filter | not stated |
| Lemon + onion + ammonia (Monte-Filho 2019) | 25 % ammonia: a lab reagent, not the household cleaner | 1450 W, 6 min | centrifuge 30 min at 6000 rpm, dialysis 1 kDa for 24 h, evaporate | centrifuge, dialysis tubing | 23.6 % |

Two consequences for the brief:

- **Going in, only Mozioğlu is strictly household**, and Rathee is household if vinegar stands in for
  acetic acid. Monte-Filho's 25 % ammonia is ten times the strength of a cleaning product.
- **Coming out, none is.** A kitchen cannot separate carbon dots from the molecular by-products that
  quench them; a coffee filter removes only the coarse solid. Without a centrifuge and a filter the
  sample is a fluorescent soup, and any quantum yield measured on it is not comparable with the paper.

So the defensible reading of "household items" for this project: the precursor and the synthesis are
household, and the isolation uses the TA lab's centrifuge and filter in the booked session. That has to
be stated in the paper, and it is a fair question for the instructor.

Ranking rule: 1 is the best combination of signal, complete protocol and one session, and it costs one
reagent. If the instructor forbids reagents, the order becomes 2, 3. Ranks 5 and 6 are better
chemistry but the synthesis stops being a household one.

Each row was checked against the full text in the pack. None of the five is in `paper/references.bib`
or `literature/AUDIT.md` yet; the survey ticket adds them before they are cited in the paper.

Pack: `literature/research/2026-12-02-article-pack/`.

## Question

Does microwave heating time change the optical properties of carbon dots made from the chosen
household precursor, and is the change consistent with a surface-state picture rather than with size
confinement?

Second question, only if the first is answered: does the emission survive dilution, i.e. is the
observed colour a property of the particles rather than of concentration?

## Why this route

- **A household precursor**, because the brief says so. The microwave route is real for both, but the
  yield depends on what else goes in the vessel: see the table above. This is the first question for
  the instructor.
- **Lemon juice**, if the screening picks it, also has hydrothermal particles of about 3 nm whose
  emission is attributed to oxygen-containing surface groups [he2018lemon].
- **Microwave** needs no autoclave: minutes instead of hours, a domestic appliance, one vessel. The
  same route is reported for coffee grounds at 5-10 min with a 455 nm emission [nazar2024coffee].
- **Heating time** is the cheapest variable that should move the product monotonically, and reaction
  time is reported to control the optical properties of citric-acid dots [ren2020citric].
- **One parameter only.** The brief allows more, but one clean series is what a
  three-page paper can defend.

## Design

**Superseded for the 8-9 December run.** The table below is the 40 mL lab design — 20.0 mL lemon juice, a
100 mL beaker and a 0.22 µm filter — kept as history. The run of record is
[`synthesis/synthesis-day-plan.md`](synthesis/synthesis-day-plan.md) with the bench card
[`experiment-steps.md`](experiment-steps.md): **five 12.00 mL charges at 320 W in a 6 cm glass** — the
ammonia-free control C0, which is also the drying probe, and the time series A / B / C / D at 1.87 /
2.50 / 3.12 / 4.06 × the drying time C0 measures. Every deviation is in the decisions log below, and the
4.00 mL cup design, the 2.00 mL tube design and the 10 / 15 / 20 / 40 mL designs before them are all
dead: `VERIFICATION.md` records them as superseded.

| Sample | Heating time (800 W) | Everything else |
|---|---|---|
| S0 | 0 min (unheated control) | same juice, same work-up, no heating |
| S1 | 2 min | |
| S2 | 4 min | |
| S3 | 6 min | |
| S4 | 8 min | |

Fixed, and recorded in the log:

- 20.0 mL lemon juice, pressed and filtered through a paper coffee filter, same batch of lemons.
- 100 mL borosilicate beaker, covered with a watch glass left ajar so steam escapes; heated in 2-min
  bursts with a 1-min pause, stirred once between bursts.
- Cooled to room temperature, 10 min; diluted 1:10 with deionised water; filtered through a 0.22 um
  syringe filter.
- Stored in amber vials at 4 C, measured within 48 h.
- Two independent batches if the week allows. If only one, the paper says n = 1 and does not claim a
  trend beyond what one series can support.

Assumption to check on the appliance: the microwave is 800 W. If the label says otherwise, the power
is recorded and the bursts adjusted, and the plan says what was actually used.

## Measurement

Session 1 (TA, week of Dec 7), the five samples from the 8-9 December run — C0 (no ammonia) and
A / B / C / D:

- UV-Vis absorbance, 250-700 nm, 1 nm step, 1 cm quartz cuvette, deionised-water blank.
- PL emission, 380-700 nm, excitation at 350 nm; slit and integration time recorded.
- PL excitation scan, 300-420 nm, at the emission maximum of the middle rung (B).
- White-light photograph of the three tubes side by side, same exposure, same distance, with the colour
  of each recorded. **Deviation, 2026-12-08:** the 365 nm photograph is dropped for this run because no
  UV source is available, and the emission figure comes from the PL spectrum, not from a photograph.

Session 2, only if granted and only if it changes the paper:

- DLS of the middle and long rungs (B and C), to compare the hydrodynamic diameter with the optical
  change.
- XRD only if a dried powder is available; a liquid sample cannot be measured.

## Analysis

- Peak position, FWHM and integrated intensity from the raw files by a committed script.
- Intensity normalised by the absorbance at the excitation wavelength, because a brighter sample may
  only be a more concentrated one.
- Plots: spectra overlay, peak position against time, normalised intensity against time.
- A shift in peak position with time supports a change in the emitting state. A change in intensity
  alone, with a fixed peak, is a change in yield, and is reported as such.

Hypothesis, stated so it can fail: the emission red-shifts and its intensity changes non-monotonically
with heating time, and the excitation dependence stays broad, consistent with surface states
[ding2020surface, dhenadhayalan2016states]. If the emission is instead an excitation-independent
narrow band, the emitting species may be a molecular fluorophore rather than a particle
[gurel2026fluorophores], and the paper says so rather than forcing the surface-state story.

## Safety

Hot liquid, steam, and a vessel that can superheat. Never a sealed container. Heat in bursts behind a
closed microwave door, use heat-resistant gloves, vent the beaker away from the face, and label every
vial before it is hot.

## Timeline

| When | What |
|---|---|
| Dec 2 | this plan, the email to the instructor, the make-up slot |
| Dec 3-6 | finish the survey; buy lemons, filters, tubes |
| Dec 7-11 | synthesis of the five 12.00 mL charges (C0 plus A / B / C / D); TA session 1; second session if granted |
| Dec 12-18 | analysis, figures, paper draft, internal review |
| Dec 19-21 | final compile on Overleaf, gate, submit the PDF |

## Questions for the instructor

1. **Does the synthesis have to be entirely from household items, or may we add one reagent**
   (urea or a few mL of ammonia) that is cheap and obtainable? Without an additive the only documented
   one-step microwave yield is 0.74 %; with ammonia it is 23.6 %.
2. Is a lemon-juice or tea-leaf precursor with a domestic microwave acceptable at all, or do you
   expect a laboratory route?
3. Is one varied parameter, heating time with an unheated control, enough, or should the precursor
   concentration be varied too?
4. Which techniques will the TA support inside two sessions: UV-Vis, PL, DLS? Is XRD possible on a
   dried powder?
5. Do you expect a quantum yield value, or is relative intensity normalised to absorbance enough?
6. What safety documentation do you want for a synthesis done at home?

## Decisions log

| Date | Decision | Why | Source |
|---|---|---|---|
| 2026-12-02 | lemon juice as precursor | household, documented in both a hydrothermal and a microwave route | he2018lemon, montefilho2019lemon |
| 2026-12-02 | microwave, not hydrothermal | no autoclave, minutes not hours | montefilho2019lemon, nazar2024coffee |
| 2026-12-02 | heating time as the varied parameter | cheap, documented to control the optical properties | ren2020citric |
| 2026-12-02 | surface states as the mechanism to test | lemon-derived emission is attributed to oxygen-containing surface groups | he2018lemon, ding2020surface |
| 2026-12-08 (charge revised to 4.00 mL) | reagent substitution: **8.1 mL of the supplied 30–33 % w/w stock + 1.9 mL water** in place of 10.0 mL of 25 %, at the paper's 40 mL scale — **0.805 + 0.195 mL** at our 4.00 mL charge (0.845 + 0.155 at 30 %, 0.769 + 0.231 at 33 %) | the supplied bottle carries more NH₃ per mL; the volume is matched to the reference's NH₃ content, on the w/w reading of a basis the paper states only as (v/v) | `synthesis-day-plan.md` §5a, `tools/ammonia_match.py` |
| 2026-12-08 (ladder superseded 2026-12-08 20:45) | oven: **800 W of microwave output** (Arçelik MD 820, 1200 W drawn, label read 12:25) in place of the published 1450 W, so the heating ladder became **7 / 11 / 15 min on-time** at the 40 mL scale, rescaled again at 20:35 for the 2.00 mL charge (row below) | the maker's manual gives output 800 W against 1200 W consumption, so the published on-time cannot be carried across unchanged. The energy equivalence this row originally used was withdrawn at 20:45 — see the ladder row below | `synthesis-day-plan.md` §4a |
| 2026-12-08 | home-run deviations: no centrifuge, no 0.22 µm filter, no dialysis, no evaporation — the sample is handed over as a dispersion | no lab session this week and no centrifuge or syringe filter supplied; the published isolation cannot be performed as written | `synthesis-day-plan.md` §8, route-1 note on steps 7–9 |
| 2026-12-08 (**label scheme superseded**) | the day plan's batches carry **the on-time in the label** (T<seconds>, for example T16 / T24 / T32), not S4 / S6 / S8 / S0c — **superseded: the batches are labelled C0 / A / B / C / D**. The earlier **T7 / T11 / T15 / C0** labels, which this row carried at `main`:`experiment-plan.md:197`, are superseded with it; no T-label is written on any tube | the labels go onto append-only `data/**` where a wrong one survives, and which seconds the ladder gives is not known until the trial, so the seconds and the charge are written on the tube together | `synthesis-day-plan.md` §3, §7 |
| 2026-12-08 (superseded on the charge and the vessel) | the run is scaled to **4.00 mL in a wide-mouth cup** — 0.10 of the published 40 mL: lemon 2.00, onion 0.20, water 0.80, stock 0.805, make-up 0.195 mL — the solid is dispersed to a **4.0 mL reading in the cup**, filtered through paper into a labelled 4 mL tube, settled there 15 h, and the top **3 mL** poured off into a handover tube | a cup can be stirred between bursts and 800 W over 4.0 g is 200 W/g, not the 400 W/g a 2.00 mL tube takes; a tenth of the published volume keeps the ratio and the 3.33 M concentration exactly, and 12.5 mL of stock is all there is (the day uses 2.62 mL). The tube that used to be the reaction vessel is now free to receive the pour-off, so the sediment stays behind | `synthesis-day-plan.md` §3, §5a, §7, §8 |
| 2026-12-08 20:45 (**superseded: the trial is no longer run; C0 is the probe**) | the ladder is **re-timed from the trial, not from a dose**: the 1.00 mL trial in 10 s bursts then 5 s at a time records **t_dry**, the on-time at which the liquid is gone and the residue turns dark brown to black; the 4.00 mL charge takes about **4 × t_dry** at the same coupling, and the three rungs are **0.65 / 1.00 / 1.35 × that**, read off a readiness table (t_dry 4 s → 16 s → 10 / 16 / 22 s; 8 s → 32 s → 21 / 32 / 43 s) | this supersedes the kilojoule ladder the row above carried. The paper's 1450 W is the appliance's label (Brastemp BMS45BBBNA: 1400 W nominal, 900 W useful) and its 6 min is an endpoint — dryness and a charred residue — so the printed rating × timer is not an absorbed dose. It is 5.03× the 103.8 kJ that takes a 40 mL charge to a dry residue, and the ratio is identical at 4.00 mL, because rating × timer ÷ volume is not a property of the sample. The clock is calibrated locally and the series is matched by endpoint | `synthesis-day-plan.md` §4a, §7, §14; `experiment-steps.md` |
| 2026-12-08 (superseded on the vessel) | tube headroom **2×**, i.e. a 2.00 mL charge in a 4 mL sample tube, with the foam rule written as an expansion ratio | the tube was the only vessel and polypropylene, so the headroom was the margin against foam; the cup replaced it — 4.00 mL in at least 16 mL is 4× headroom, 12–25× in a 50–100 mL cup — so the foam has room and the burst-and-stir protocol is the safeguard instead of a charge cut | `synthesis-day-plan.md` §4a, §5a, §11; `experiment-steps.md` |
| 2026-12-08 | **no 365 nm source**: the photograph is white-light, the handover page states that no UV photograph was taken, and the emission figure comes from the TA's PL spectrum | no UV torch is obtainable before the handover, so this run has no emission evidence of its own and the claim rests on the TA's measurement | `synthesis-day-plan.md` §7, §14; route-1 step 15 |
| 2026-12-08 (**superseded 2026-12-08 22:00: C0 is reinstated as the drying probe**) | **the no-ammonia control batch (C0) is dropped**: the run is three production tubes plus the quarter-scale trial | the brief asks for a varied synthesis parameter, not a reagent control, and the paper the route follows is followed here without one — its full text names a control once, inside a reference title; the cost is that the emission is no longer attributable to dots over molecular fluorophores | `synthesis-day-plan.md` §3, §9, §14; montefilho2019lemon |
| 2026-12-08 20:35 (vessel superseded) | **there is no cuvette and no UV lamp**, so the home part makes no measurement, the dispersion is a handover form, and every UV-Vis and PL number comes from the TA's session with the TA's cuvette and instruments; the reaction vessel was then read as 4 mL tubes and is now the wide-mouth cup at 4.00 mL | the user corrected the measurement facts after the day plan was written at the 40 mL scale; without a cuvette there is nothing at home to read absorbance or emission in, so the 7/20 characterisation step is the TA's session alone. The vessel row was corrected twice more and the cup is what stands | `synthesis-day-plan.md` §1, §3, §5 gate 6, §14; `VERIFICATION.md`, 2026-12-08 |
| 2026-12-08 20:50 (superseded after 21:20) | isolation is **one vessel**: after the 16 h settle the whole tube is poured through the paper, sediment included, and back into the same rinsed tube; decanting first is kept as the alternative, with the cost of one extra receiving container per sample | the user had only the five 4 mL tubes and should buy nothing. That constraint went with the cup: the tube is no longer the reaction vessel, so a second 4 mL tube per sample is available to receive the pour-off and the sediment stays behind. The filtration order this row set is kept — filter on Tuesday, settle the filtrate | `synthesis-day-plan.md` §3, §6, §7, §8 |
| 2026-12-08 21:10 (settle and pour-off revised) | **filter on Tuesday, settle the filtrate overnight**: after cooling the cup is filtered through paper into that sample's labelled tube; the filtrate settles **15 h** at 4 °C in that tube and its clear top is **poured off into a second labelled handover tube** on Wednesday, with no second filtration | the published scheme figure (Fig. 1) puts a filtration between heating and centrifugation that its Methods section does not describe (§2.2 separates the solid by centrifugation; "filter" occurs only in §2.4 and §2.5), and the figure is the order this run follows. The cup freed the tube that used to be the reaction vessel, so a handover tube exists and the sediment can be left behind. This supersedes the 20:50 row's one-vessel order | `synthesis-day-plan.md` §3, §7, §8; `experiment-steps.md`; `route-1-lemon-onion-ammonia.md` |
| 2026-12-08 21:10 (**charge and dose superseded at 22:00**) | the printed ammonia dose is the tool's **0.805 mL + 0.195 mL** make-up water at 31.5 %, with **0.845 + 0.155** at 30 % and **0.769 + 0.231** at 33 %; the 1.00 mL trial is 0.201 + 0.049 | `tools/ammonia_match.py --charge 4.0` prints 0.845 / 0.805 / 0.769 mL of stock and the earlier 0.405 was a rounded value that no longer matched its own table; each pair now sums to the charge exactly, and the dose assumes a w/w label — a %NH₄OH or v/v label needs 0.542 mL of stock + 0.458 mL water | `tools/ammonia_match.py`; `synthesis-day-plan.md` §5a; `experiment-steps.md` |
| 2026-12-08 21:10 (clock revised) | **the evening card is the run of record** for 8-9 December: 18:30 Tuesday to 15:30 Wednesday, all three tubes in the fridge by **22:30** and the pour-off at **13:30**, which is 15 h | the day plan's 10:30-16:00 clock was written before the lemon came home at 18:20; it stays in the day plan as history, marked superseded, so no document is run against a clock that already passed. The settle is recorded in hours per tube, not as a nominal 16 | `experiment-steps.md`; `synthesis-day-plan.md` header, §7 |
| 2026-12-08, after 21:20 (**superseded 22:00: 12.00 mL in a 6 cm glass, five samples**) | **the vessel and the charge are replaced one last time: 4.00 mL in a wide-mouth microwave-safe cup** — at least 16 mL, ideally 50–100 mL — with the trial at **1.00 mL in the same cup** and the ladder 0.65 / 1.00 / 1.35 × 4 × t_dry read off a readiness table; charge 2.00 + 0.20 + 0.80 + 0.805 stock + 0.195 water, three runs plus the trial use **2.62 mL of the 12.5 mL** stock (21 %) | 4.00 mL is exactly **0.10 of the published 40 mL**, so the reagent ratio and the **NH₃ concentration of 3.33 M** — the same 3.33 M as the published route's — are preserved: a concentration, unlike an energy, transfers with scale. A cup can be stirred between bursts, and 800 W over 4.0 g is **200 W/g** against the source's 22.5 W/g and half the 400 W/g a 2.00 mL tube would take, so the charge heats gently enough to watch. The tube-based 2.00 mL version is superseded at every path it survives | `synthesis-day-plan.md` §3, §4a, §5a, §6, §7, §8, §10, §14; `experiment-steps.md`; `VERIFICATION.md`, 2026-12-08 |
| 2026-12-08 22:00 (**supersedes the charge, vessel and sample rows above**) | **the design of record is 12.00 mL at 320 W with five samples**: C0 (no ammonia) plus A / B / C / D, in a **glass of 6 cm internal diameter and 8 cm headroom**, from **5 × 4 mL tubes that are exactly enough and have no spare** | 12.00 mL is 0.30 of the published 40 mL, so the precursor ratio is untouched, and it is the largest charge four ammonia-bearing samples can take from the 12.5 mL of stock (4 × 2.415 = 9.66 mL, 77 %). 320 W is 26.7 W/g on 12 g, the closest dial setting to the paper's 22.5 W/g, and it dries the charge in 97 s rather than the 39 s 800 W would take. Five samples, because a series with no control cannot say whether the nitrogen source does anything | `synthesis-day-plan.md` §3, §4a, §5a, §7; `experiment-steps.md`; `VERIFICATION.md`, 2026-12-08 |
| 2026-12-08 22:40 (**supersedes the trial-first ladder row**) | **there is no trial aliquot: C0 is the drying probe.** C0 is heated continuously at 320 W with the door shut and watched; the second the visible liquid disappears is **t_d**, and the four doped on-times are **1.87 / 2.50 / 3.12 / 4.06 × t_d**, written on the tubes before the mix is made, with C0 stopped at **3.12 × t_d** | drying is set by water content and the 0.68 g of ammonia in a doped charge adds only ~0.93 kJ to the 31.1 kJ it takes to dry (3 %), so the control's drying time is a valid proxy — and it removes a whole aliquot from a day that has five tubes and 12.5 mL of stock. The stop time must be a multiple of the measured t_d: a fixed 6:30 is 4.02 × the *predicted* 97 s, i.e. rung D's multiple, so a fixed clock would leave the control unmatched to rung C. The printed 3:02 / 4:03 / 5:04 / 6:35 are the prediction at t_d = 97 s | `synthesis-day-plan.md` §4a, §7; `experiment-steps.md`; `VERIFICATION.md`, 2026-12-08 |
| 2026-12-08 22:40 | **one juice mix, made 10:1, and the ammonia always added last**: 36.4 mL strained lemon + 3.6 mL strained onion = **40.0 mL of juice mix**, of which every 12.00 mL charge takes **6.60 mL**; the four doped charges are drawn from a **50.00 mL** mix (27.50 juice + 12.44 water + 10.06 stock) made fresh at the start and swirled before every portion, and **C0 is its own separate 12.00 mL** and never comes from that jug | the 10:1 mix is the published 20:2 ratio, and 40 mL rather than 33 mL is the pouring margin, so the last portion is not short. The ammonia goes into the diluted juice, last and slowly, because adding it to undiluted juice spikes the vapour and can boil over before the glass is in the oven. A mix that stands loses free ammonia, so it is made at the start and the mixing time is logged; the pulp settles, so every portion is swirled first | `experiment-steps.md`; `synthesis-day-plan.md` §5a, §7 |
| 2026-12-09 03:55 (**supersedes the 22:00 charge / vessel / samples row, the 22:40 trial row, and every 320 W and large-vessel figure above**) | **the design of record is 2.00 mL at 800 W in the 4 mL sample tubes, five samples**: C0 (no ammonia, 1.100 mL juice mix + 0.900 mL water) plus A / B / C / D, one tube at a time and uncapped, heated in **10 s on / 10 s off** bursts with the door shut and paused with STOP, on-times **56 / 75 / 93 / 122 s** | two household vessels fractured on the 12.00 mL procedure, the first at 11:50 of a run planned for 12:00 at 320 W and the second on its replacement — the second's setting is **not recorded**. The TA's 4 mL tubes then ran C0 through **93 s of on-time, 63 s of it dry**, intact; dry-hot residue is the condition that broke both glasses. 2.00 mL is the 12.00 mL charge divided by six with the ratio held — **1.100 juice + 0.4975 water + 0.4025 ammonia = 2.0000 mL** — so four doped samples draw **1.61 mL**, 12.9 %, of the 12.5 mL of stock and the spare is real. 800 W rather than 320 W because 320 W is the same magnetron chopped by the oven, ~12 s at full power and ~18 s off: a longer and less controllable pulse than the 10 s one the operator can stop. The on-times are 1.87 / 2.50 / 3.12 / 4.06 × the **t_d = 30 s** measured on C0 (56.1 / 75.0 / 93.6 / 121.8 s) landed on the 10 s burst grid; **t_d is an operator reading bracketed 20–30 s**, so every rung carries that band and C is the paper's optimum only within it | `experiment-steps.md`; `synthesis-day-plan.md`; `route-1-lemon-onion-ammonia.md`; `VERIFICATION.md`; `data/2026-12-08-synthesis/log.md` |

## Lab log

| Date | Sample | Conditions | Observations |
|---|---|---|---|
| | | | |
