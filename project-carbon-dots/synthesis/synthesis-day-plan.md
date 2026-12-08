# Synthesis day plan: route 1, carbon dots from lemon and onion juice

Project I, EE4005 Fall 2026. Team: Mohamed Oboda (2111011090), Mert Solmaz (2311011039).
**Run of record for 8-9 December 2026: the evening card, [`../experiment-steps.md`](../experiment-steps.md),
18:30 Tuesday to 15:30 Wednesday.** The 10:30-16:00 clock in section 7 was the plan written at 10:20; it
is superseded for this run and kept below as history, not as something to run.

Written 2026-12-08 10:20 for the run that starts today and is handed over on **Wednesday 2026-12-09
before 16:00**. Revised 10:50 the same morning, when the supplied ammonia bottle was read: it is
30–33 %, not the published 25 %, and section 5a carries the substitution. Revised again 12:35, when the
oven's rating label was read: an Arçelik MD 820, which draws 1200 W and delivers **800 W of microwave
output**, so the heating ladder was rescaled to the published energy dose — section 4a. Revised 19:10,
when the no-ammonia control batch was dropped by decision of 2026-12-08: three batches plus the trial
remain, and section 14 carries what the run can no longer claim. Revised 19:25, when the charge was
scaled to a tenth of the published 40 mL, because 12.5 mL of the ammonia stock is all there is.
**Revised 20:35, when the two facts behind that scale were corrected: the reaction vessels are 4 mL
sample tubes, not 10 mL, so the charge is 2.00 mL (0.05 of the published 40 mL, 2× headroom); and
there is no cuvette and no UV lamp at home, so the dispersion is a handover form, not a sample to be
read, and the run makes no measurement of any kind. Revised 20:50, when the isolation was made
**one-vessel** — 3.5 mL dispersed in the same tube, the whole tube through paper and back, because the
student has the five tubes and should buy nothing else. Sections 1, 3, 4a, 5, 5a, 6, 7, 8, 9, 10, 11,
12, 13 and 14 carry all three.** Revised 20:45, when the kilojoule-per-millilitre basis of the heating
ladder was withdrawn: the paper's rating × timer is 5.03× the energy that can exist in its own charge,
so section 4a now states the transferred condition as on-time past a dry, charred residue, calibrated
by the trial, and the energy framing survives there only as the reason it was rejected. Revised 21:10,
when the review of head `16c09855` and a numerical audit
were reconciled: the filtration moved to Tuesday, because the paper's Fig. 1 puts it before
centrifugation; the foam rule became an expansion ratio instead of a quadrupled height; the printed
ammonia dose became the tool's 0.403 mL; and the evening card was named the run of record. Sections 3,
4a, 5, 5a, 6, 7, 8, 12 and 13 carry that pass. Revised 21:20, when the Wednesday clock was aligned to
the card slot for slot and the remaining review rows were closed: the filter note, the five-sample prose
in `experiment-plan.md`, and the superseded marker on its § Design. The handover is not negotiable: the
TA's announcement of 2026-12-07 says "I will not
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
| The reaction vessels are **4 mL polypropylene sample tubes**: a 2.00 mL charge per tube, 2× headroom. There is no 40 mL vessel and none will be bought | user, 2026-12-08 20:35 |
| 12.5 mL of the 30–33 % NH₃ stock is on hand in total, not an open bottle | user, 2026-12-08 19:25 |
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

## 3. What we run, and every place it differs

| Parameter | Published | Ours | Why |
|---|---|---|---|
| Batch scale | 40 mL total | **2.00 mL total, 0.05 of the published charge** | the only vessels are the 4 mL tubes; the published ratio is preserved exactly, so the precursor ratio and the ammonia molarity are unchanged |
| Lemon juice | 20.0 mL, pulp-free | 1.00 mL, pulp-free | unchanged at 0.05 scale |
| Onion juice | 2.0 mL, pulp-free | 0.10 mL, pulp-free | unchanged at 0.05 scale |
| Water in the vessel | 8.0 mL deionised | 0.40 mL ultra pure | unchanged at 0.05 scale |
| Ammonium hydroxide | 10.0 mL of 25 % (v/v) | **0.403 mL of the supplied 30–33 % stock + 0.097 mL extra water** | the supplied bottle is stronger than the reference; section 5a does the arithmetic. The charge then carries the same 3.33 M NH₃ target, which is a concentration and does not scale: 2.27 g of NH₃ in 40 mL is the same 3.33 M as 0.113 g in 2.00 mL |
| Vessel | 250 mL Erlenmeyer | **4 mL screw-cap polypropylene tube**, upright and uncapped in a microwave-safe mug holding about 1 cm of water, one tube in the oven at a time | 2.00 mL in a 4 mL tube is 2× headroom; the same tube is the reaction vessel, the settling vessel and the container handed over, so nothing else has to be bought |
| Heating | 1450 W label, 6 min to a dry, charred residue | **800 W output**, 10 s bursts with a vent between them, on-time measured past dryness: **A / B / C** = 0.65 / 1.00 / 1.35 × 4 × t_dry, with **21 / 33 / 45 s** the planned default for t_dry ≈ 8 s **until the trial measures it** | the paper's wattage is a label (Brastemp BMS45BBBNA: 1400 W nominal, 900 W useful) and its printed rating × timer is 5.03× the energy that dries a 40 mL charge, so what transfers is the endpoint — a dry, charred residue — and the clock is calibrated on our own oven. Section 4a |
| Batches | one | **three**, labelled with the on-time in seconds (for example T21 / T33 / T45) | heating time is the varied parameter; the label carries the seconds, and the three tubes take the same charge or the series is not comparable |
| Dispersion | the solid in 100 mL deionised | **to 3.5 mL per tube, in the same 4 mL tube** | the solid is dispersed only so it can be filtered and handed over as a liquid: the tube is the settling vessel and the container handed over, the spare tube receives the filtrate for the minute the filter runs and gives it straight back, and 3.5 mL leaves 0.5 mL of headroom. Nothing is measured here — there is no cuvette — so the dispersion has no other job |
| Cell separation | 6000 rpm, 30 min | **filter the whole tube through paper on Tuesday after cooling, then settle the filtrate 16 h at 4 °C in the same tube** | no centrifuge. The paper is the separation and the settle only drops the fines it passed; the tube is cooled before it is filtered, because concentrated ammonia boils near 38 °C. Section 8 |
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
  optical properties of citric-acid dots [ren2020citric]. The 21 / 33 / 45 s default brackets the
  published optimum by 35 % either side of a run taken to the same charred residue, instead of
  wandering.
- **The mechanism we intend to test is surface states**, not size confinement: lemon-derived emission
  is attributed to oxygen-containing surface groups [he2018lemon], surface states are argued to
  dominate carbon-dot luminescence [ding2020surface], and multiple emissive states explain
  excitation-dependent emission [dhenadhayalan2016states, vandam2017single]. A red shift with heating
  time is consistent with that picture; an excitation-independent narrow band is not, and would point
  at a molecular fluorophore [gurel2026fluorophores].
- **Microwave, not hydrothermal**: minutes instead of hours, no autoclave. The same approach with
  coffee grounds uses 5–10 min [nazar2024coffee], which is why tens of seconds on a 2 mL charge — a
  twentieth of the published volume — is the right window to probe.

## 4a. What transfers from the paper: the time to a dry, charred residue

The rating label on the oven (Arçelik MD 820; stock no. 8905720100, serial 09 001937 04) states
230–240 V ~ 50 Hz, **1200 W**, 2450 MHz, Class I. Arçelik's manual for this model family gives the
technical data as *power consumption 230–240 V ~ 50 Hz, 1200 W; **output 800 W**; operating frequency
2450 MHz*: the 1200 W on the label is what it draws from the wall, and the microwave power that reaches
the liquid is 800 W — a 67 % efficiency, normal for a domestic magnetron. The 800 W figure that the old
`experiment-plan.md` carried turns out to have been right about this oven.

The paper names its oven too — *Brastemp, model BMS45BBBNA, 1450 W, 2460 MHz, Brazil* — and the
maker's sheet for that model gives **1400 W nominal and 900 W useful**, so the 1450 W in the Methods is
a label on the appliance, not the power delivered to the liquid. That alone would only rescale the
heating time. The deeper defect is dimensional: the Methods multiplies its rating by its timer and
divides by the volume as if that quotient were an energy dose, and it cannot be one. A 40 mL charge is
40 g of mostly water; it takes 40 × 4.18 J/g/K × 80 K = **13.4 kJ** to bring it from 20 °C to 100 °C
and 40 × 2260 J/g = **90.4 kJ** to vaporise it, so **103.8 kJ takes the whole charge to a dry residue**.
The printed product is **5.03×** that, and the ratio is identical at our scale — 5.03× the 5.2 kJ that
dries 2.00 mL — because rating × timer ÷ volume is not a property of the sample. Past dryness there is
no liquid left to absorb anything: the residue chars, and the rest leaves as vapour and heat. **A
kilojoule-per-millilitre figure therefore measures nothing**, and no repair of the wattage rescues it:
the manufacturer's 900 W still leaves the quotient 3.1× the drying energy.

What the paper does report is an endpoint. **Six minutes at that appliance's setting drives 40 mL to
dryness and chars the residue**, which is the "brownish black solid" its Methods describes. That
condition is what this run transfers, and the parameter that carries it is **on-time measured from the
moment the charge reaches a dry, dark residue** — not joules.

| | value |
|---|---|
| The published endpoint | 6 min at that appliance's setting: liquid gone, residue charred brownish black |
| Our output power | **800 W** rated into a ~1 kg water load (IEC 60705) |
| Rung A, under-carbonised | **0.65 × t_prod** — just past dryness, a brown residue |
| Rung B, the published endpoint | **1.00 × t_prod** — liquid gone, residue clearly charred brownish black |
| Rung C, over-carbonised | **1.35 × t_prod** — well past the char, a black crust |
| The clock, measured once | the 0.50 mL trial in 10 s bursts; **t_dry** is the on-time at which the liquid is gone and the residue turns dark brown to black |
| Scale to the production charge | **t_prod ≈ 4 × t_dry** — 2.00 mL at the same coupling is four times the trial's 0.50 mL |
| The three on-times | **0.65 / 1.00 / 1.35 × t_prod**, to the nearest second |
| Planned default, **pending the trial** | for t_dry ≈ 8 s (8.25 s reproduces it exactly): **21 / 33 / 45 s** at 2.00 mL, i.e. 0.65 / 1.00 / 1.35 of a 33 s t_prod; **16 / 25 / 34 s** at the 1.50 mL fallback |
| Bursts | 10 s on, vent, repeat; the trial resolves its last step in 5 s |

Those seconds are a **default for a t_dry of about 8 s, not a match to a published dose**. They stay in
this document so that the labels can be written the moment the trial lands, and they are replaced by
0.65 / 1.00 / 1.35 × t_prod as soon as t_dry has been read — which may well not be 8 s: the trial's
clock is read at the door, so its resolution is one burst, and if the liquid is already gone at the
first 10 s opening then t_dry is recorded as 10 s and the ladder is taken from 10 s, not from this
default.

Two limits are recorded here rather than discovered on a graded sample. 800 W is rated with a ~1 kg
water load (IEC 60705), and a 2 mL charge couples far less efficiently still, so **the on-times are
lower bounds** on the time that reaches a dry, charred residue: the tube may need longer, and rung B's
colour says whether it did. If B comes out pale — still liquid at its on-time, or a brown rather than a
black residue — **multiply all three on-times by one recorded factor** and run the series again: the
0.65 / 1.00 / 1.35 spacing survives, and no absolute dose is chased. If B is already black and powdery
before its on-time, the factor is below 1 and the same rule applies. The trial also fixes the
**charge**. Read its foam peak against the tube's graduations and divide by the 0.50 mL charge: that
ratio *r* is the expansion a larger charge will repeat. A charge keeps 0.5 mL of free space while
*r* × charge ≤ 3.5 mL, so **2.00 mL is safe only while *r* ≤ 1.75**, a peak of about 0.9 mL. At that peak
the three tubes take the **1.50 mL fallback** (1.50 × 1.75 = 2.6 mL of foam) and the ladder above reads
16 / 25 / 34 s, because a smaller charge reaches the same endpoint sooner. Above *r* = 2 the largest
charge that still fits is 1.75 mL and nothing in this series is safe at that ratio, so the safeguard is
the burst protocol: the door opens every 10 s, so watch the foam, shut the oven before it reaches the
neck, let it fall, then resume. The trial also cannot predict the 2.00 mL foam exactly, because the
ullage differs — 3.5 mL of free space around 0.50 mL against 2.0 mL around 2.00 mL, so the small charge
has proportionally more room and reads high. If the trial instead shows the mixture still pale at the
endpoint it calls t_dry, the whole ladder is multiplied by that one factor, so the 0.65 / 1.00 / 1.35
ratios survive — and `data/**` is append-only, so the labels are written once, after the trial, and
never corrected.

The second limit is that the two appliances are not converted into one another. The paper's 1450 W is a
label and its 6 min is an endpoint, so there is no power ratio to carry across: the clock is calibrated
on our own oven by the trial, and the paper will say the series is matched by endpoint, not by energy.
Once the first tube is charged the ladder is not re-tuned mid-day — a ladder shifted after the first
production tube is a confounded ladder. The trial also says how violently the tube foams, how quickly it
darkens and how much liquid survives; all three go in the log.

## 5. Pre-flight checks: six gates before anything is juiced

Each gate can change the recipe. Record the answer in the log before the first run.

| # | Check | If it fails |
|---|---|---|
| 1 | **Ammonium hydroxide: labelled 30–33 %, with 12.5 mL in hand** (reference is 25 % v/v) | resolved — the substitution and the 1.31 mL the day uses are in section 5a. If the label instead reads a basis other than w/w, redo it there; if the stock in hand is short of 1.31 mL, run two tubes rather than shaving a charge |
| 2 | **Microwave rated power from the label** — resolved: Arçelik MD 820, 1200 W drawn, **800 W output**, 2450 MHz, so the planned default is 21 / 33 / 45 s at the 2.00 mL charge until the trial's t_dry replaces it (section 4a) | re-read the label at the oven in front of you. If it is not this oven, re-time section 4a before the first run, and record the power and the total on-time, never the time alone |
| 3 | **Volume of ultra pure water** — in hand, so only the volume is checked | 3 × (0.40 + 0.097) mL in the tubes + 3 × **1.5 mL** to bring each 2.00 mL charge up to the 3.5 mL dispersion + 0.12 mL for the trial = **6.1 mL**, about 8 mL with rinsing. The dispersion is 3.5 mL *total*, not 3.5 mL added. Under that and the dispersion has to shrink to a recorded, uniform volume |
| 4 | **Five 4 mL tubes**, and a mug or bowl deep enough to stand one in about 1 cm of water — no jar, no second vessel | four tubes carry a sample, three production and the trial; the fifth receives Tuesday's filtrate for the minute the paper runs and gives it straight back, and holds nothing afterwards. With four only, a tube that deforms ends the series, since a deformed tube is never reused |
| 5 | **0.22 µm syringe filter available?** | if not, the sample is paper-filtered only. That sentence goes in the log and the paper |
| 6 | **Labels, gloves, goggles — and no UV source and no cuvette** | the 365 nm torch is not obtainable before the handover and there is no cuvette at home, so this run measures nothing: no absorbance, no emission, no UV photograph. It is judged on colour and smell alone until the TA measures it with the TA's cuvette and lamps. No label means the sample cannot be identified at handover |

## 5a. The reagent we actually have: 30–33 %, not 25 %

The supplied bottle reads **30–33 % w/w NH₃**; the paper's recipe is **25 % (v/v)**. The paper fixes
only the total volume (40 mL), the time (6 min) and the power (1450 W) — it publishes no assay, no
density and no molarity — so every molarity in this table is **ours**, computed from the bases named
in it. `project-carbon-dots/tools/ammonia_match.py` prints the table below and the sensitivity of the
result to the two densities; `--charge 2.0` prints it at our scale. The reference column is the paper's
own 40 mL; our charge is 0.05 of it, so every volume we take is a twentieth of the matched volume
there — the molarities, which are what the match is about, do not change.

| | basis | assay | ρ (g/mL) | NH₃ in 10.0 mL | NH₃ in the 40 mL mixture |
|---|---|---|---|---|---|
| reference, as we read it | w/w — **assumed**, the paper says (v/v) | 25 % w/w | 0.907, assumed | 2.27 g = 0.133 mol | **3.33 M — our target, not a published figure** |
| ours, as written | w/w, from the label | 31.5 % w/w | 0.894, label-typical | 2.82 g = 0.165 mol | 4.13 M, +24 % against that target |
| ours, matched | any in 30–33 % | — | — | 2.27 g | 3.33 M |

The conversion carries the decision, so it is written out rather than implied: reading "25 %" as a
**mass** fraction, 10.0 mL × 0.907 g/mL × 0.25 = 2.27 g NH₃ = 0.133 mol, which in 40 mL is 3.33 M — and
the same 3.33 M in our 2.00 mL is 0.113 g = 0.00666 mol. Reading it literally as **volume of liquid
ammonia** — 25 % of the volume as NH₃ at ≈ 0.61 g/mL — gives 2.5 mL × 0.61 = 1.53 g = 0.090 mol, i.e.
**2.24 M**, and the dose-matched volume from our 31.5 % stock would then be **0.271 mL of the stock plus
0.229 mL of extra water** — again to 2.00 mL — not 0.405 mL. The two readings differ by ×1.49, and the
paper does not say which it means.

This plan takes the **w/w reading**, because that is the basis printed on the bottle in hand, and
records the choice in the log in these words. Do not silently "correct" it on the bench: if the label
turns out to state NH₃ by volume, gate 1 has failed and the dose goes to **0.271 mL of stock plus
0.229 mL of extra water**, again to 2.00 mL, with the reason written down. The make-up water is not
optional: 0.271 mL alone leaves 1.77 mL carrying that ammonia, which is 2.53 M, +13 % over the target.

So the tube takes **0.403 mL of the stock plus 0.097 mL extra water**: 1.00 mL lemon + 0.10 mL onion +
0.40 mL water + 0.403 mL ammonia + 0.097 mL water = 2.00 mL total, carrying the 3.33 M target. The
matched volume follows the assay the label actually carries, and the make-up water closes the sum in
each case; `tools/ammonia_match.py` prints these three:

| charge | 30 % | 31.5 % | 33 % |
|---|---|---|---|
| 2.00 mL — 1.50 mL of juice and water | 0.423 + 0.077 | **0.403 + 0.097** | 0.384 + 0.116 |
| 1.50 mL — 1.125 mL of juice and water | 0.317 + 0.058 | 0.302 + 0.073 | 0.288 + 0.087 |
| 0.50 mL trial — 0.375 mL of juice and water | 0.106 + 0.019 | 0.101 + 0.024 | 0.096 + 0.029 |

Each cell is stock + make-up water, and every pair sums to the charge on its left. The whole table
assumes a **w/w** label; a label in %NH₄OH or by volume is the case in the paragraph below, and the
volume is different.

The stock budget, stated because 12.5 mL is all there is: three production tubes take 3 × 0.403 = 1.209 mL
and the 0.50 mL trial takes 0.101 mL, so the day uses **1.31 mL of the 12.5 mL** in hand, 10.5 % of it.
The ammonia is not the binding constraint; the four tubes the day can charge and the afternoon are.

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
  has 2× headroom and no lid, so vent at every 10 s burst instead of waiting to hear it spill.
- **Vapour.** No fume hood at home: window open, tube downwind, face away when the door opens. This is
  the reason for the 10 s pattern — concentrated ammonia boils near 38 °C, so the vapour starts at once.
- **Nothing else.** Heating time is still the only varied parameter, and all three batches share this
  reagent, so the ladder rungs remain comparable with each other. Only the comparison with
  the paper's 23.6 % shifts — and that comparison is refused on dialysis grounds regardless.

Into the log, in these words: the assay printed on the bottle, the volume taken, and the water top-up.

## 6. Bill of materials

Household, to buy or confirm:

| Item | Amount | Note |
|---|---|---|
| Lemons | 1 (≈ 35 mL juice) | 3 tubes × 1.00 mL plus 0.25 mL for the trial; a lemon gives ~35 mL |
| Onion | 1 (≈ 8 mL juice) | 3 tubes × 0.10 mL plus 0.025 mL for the trial |
| Paper coffee filters | 4 | three samples and one spare; the trial is heated without a filter, and this is the only filtration |
| **4 mL** screw-cap polypropylene tubes | 5 | three production tubes, one for the trial, and one receiver that holds Tuesday's filtrate for the minute the paper runs. The tube is the reaction vessel, the settling vessel and the container handed over |
| Microwave-safe mug or bowl, deeper than a tube | 1 | the tubes stand in it **upright and uncapped, in about 1 cm of water**, one at a time and clear of the walls, so the load couples and a boil-over runs into the mug rather than the oven floor. Already in a kitchen; nothing is bought for this |
| Labels, marker | | run ID on the tube, and the on-time in seconds written before the first production run |
| Gloves, goggles | | ammonia |
| Syringe, 1 mL | 1 | the smallest volumes on the day are 0.019–0.029 mL in the trial and 0.097 mL of make-up water; a kitchen measure cannot see either |

Lab-supplied, already in hand: ultra pure water (about 8 mL covers the 6.1 mL the day uses),
ammonium hydroxide (12.5 mL of the 30–33 % stock, of which the day uses 1.31 mL), and nothing else
that this procedure needs.

## 7. The run sheet

**The clock of record for 8-9 December 2026 is the evening card** ([`../experiment-steps.md`](../experiment-steps.md)),
18:30 Tuesday to 15:30 Wednesday. The 10:30-16:00 table at the end of this section is the plan as it was
written at 10:20; it is superseded for this run, kept as history and not to be run. Times are local.
Everything after 21:05 Tuesday is settling, which needs no attention.

| Clock | Step | What exactly | Why it is in this order |
|---|---|---|---|
| Tue 18:30 | Labels and log | create `data/2026-12-08-synthesis/log.md`; label three production tubes and one trial tube | the log is written before the first run, never reconstructed after |
| Tue 18:50 | Juice | strain pulp through the coffee filter; measure 6.5 mL lemon, 0.65 mL onion | pulp-free is the published condition, and pulp chars. The day takes 3.25 mL of lemon and 0.325 mL of onion; the rest is what the filter keeps back |
| Tue 19:05 | **Trial** | 0.50 mL: 0.25 lemon + 0.025 onion + 0.10 water + 0.101 stock + 0.024 water, upright and uncapped in a mug holding about 1 cm of water | it decides the **charge and the clock**: 0.50 mL is a quarter of the production charge, so its t_dry is read here and scaled by four |
| Tue 19:15 | Trial read | **10 s bursts, then 5 s at a time, until the liquid is gone and the residue turns dark brown to black**; that total on-time is **t_dry**. Read the foam peak against the tube's graduations and divide by the 0.50 mL charge: that ratio *r* is the expansion a larger charge repeats | a charge is safe while *r* × charge ≤ 3.5 mL, so 2.00 mL holds only while *r* ≤ 1.75, a peak of about 0.9 mL; above *r* = 2 nothing in this series is safe and the burst protocol is the safeguard. Discard the trial |
| Tue 19:35 | Ladder | **A / B / C = 0.65 / 1.00 / 1.35 × 4 × t_dry**, to the second — **21 / 33 / 45 s only if t_dry ≈ 8 s**, and 16 / 25 / 34 s on the 1.50 mL fallback; write the three labels now | the label is the on-time, and `data/**` is append-only, so it is written once, after the trial has fixed the charge and the clock |
| Tue 19:45 | Run short, **A** | 1.00 + 0.10 + 0.40 + **0.403 mL of the 30–33 % stock + 0.097 mL water**, just past dryness, 10 s bursts | ascending on-time, and the hour before it is slack for a late start at the juicer |
| Tue 20:00 | Run middle, **B** | same charge, the endpoint on-time | the published endpoint — a clearly charred residue; if the day collapses, this is the run that must exist |
| Tue 20:15 | Run long, **C** | same charge, well past the char | the top of the series |
| Tue 20:45 | Disperse and **filter** | each cooled solid to **3.5 mL total** in its own tube; pour the whole tube through the paper into the spare tube as receiver and **straight back into the sample's own rinsed tube**; record the volume recovered | the paper takes the grit after the tube has cooled — the filtration Fig. 1 draws between heating and centrifugation. The spare only receives, and gives the filtrate back at once |
| Tue 21:05 | Settle | three tubes into the fridge, 4 °C, dark, 16 h | the filtrate settles in the tube it will be handed over in. Section 8 |
| Wed 13:15 | Container | the tube is the handover container: the sediment stays in the bottom of it, a few millimetres, and is **not** poured into a second tube | no decant and no second filtration: a decant needs a second container, which the day does not have, and the paper would take liquid with it |
| Wed 13:45 | Hold to the light | hold each tube up to the light; clear liquid over a few millimetres of sediment is the sample, and cloudy means settling was incomplete, so it stands longer in the same tube | a cloudy tube is settled further rather than filtered again: a second pass through the same paper only blinds it |
| Wed 14:15 | Photo | each tube under white light, same distance and exposure, one frame; record the colour of each | colour is the only emission evidence this run can make for itself; no 365 nm source was available |
| Wed 14:45 | Print | print the log and a one-page table of what varied | the TA reads a page, not a repository |
| Wed 15:30 | Leave | three tubes + the page + the four questions in section 13, at the door by 15:45 | 15 minutes of margin, not 5 |

The runs are 21–45 s of heating plus vents, so this clock has slack at every step: what the sheet fixes
is the order, and the **21:20 fridge-in on Tuesday** is the hard constraint. After it nothing is touched
until Wednesday.

### The first clock, 10:30-16:00, superseded for this run

Kept because the repo keeps history, not because it is run. It is what the day looked like when this
plan was written at 10:20; the lemon came home at 18:20, so the hours moved to the evening card above.
Its Wednesday 08:00 filter is also the step that was replaced: the paper's Fig. 1 puts filtration before
centrifugation, so the filter moved to Tuesday 20:45 and the settle now follows it. The ammonia volumes
in the table are the corrected 0.403 + 0.097, not the 0.405 + 0.095 that stood here.

| Clock | Step | What exactly | Why it was in this order |
|---|---|---|---|
| 10:30 | Checks | section 5, six gates, answers in the log | a wrong ammonia assay or a 700 W oven invalidates every run after it |
| 11:00 | Shop | section 6 | juice is fresh; a day-old lemon loses yield |
| 11:45 | Log and labels | create the log; wire-label three tubes with the run ID, on-time blank | the log is written before the first run |
| 12:00 | Juice | strain pulp; 6.5 mL lemon, 0.65 mL onion | pulp-free is the published condition, and pulp chars |
| 12:30 | Trial | 0.50 mL, foam height and charge recorded | it decides the charge |
| 13:00 | Ladder | 21 / 33 / 45 s, or 16 / 25 / 34 s on the fallback | the label is the on-time, written once |
| 13:30 | Run short | 1.00 + 0.10 + 0.40 + **0.403 mL stock + 0.097 mL water** | ascending on-time |
| 14:00 | Run middle | same charge, the middle on-time | the published endpoint |
| 14:35 | Run long | same charge, the long on-time | the top of the ladder |
| 15:10 | Disperse | each cooled solid to **3.5 mL** in the **same 4 mL tube** | 3.5 mL leaves 0.5 mL of headroom |
| 16:00 | Settle | 4 °C, dark, 16 h | section 8 |
| Wed 08:00 | Filter | pour the whole tube through the paper, **sediment included**, back into the same rinsed tube | the paper retains the settled aggregates |
| Wed 08:30 | Check | hold the filtrate up to the light; cloudy means the paper was too coarse | let it settle again in the same tube |
| Wed 09:00 | Photo | each tube under white light, one frame | colour is the only emission evidence this run can make |
| Wed 10:00 | Paperwork | print the log and a one-page table of what varied | the TA reads a page |
| Wed 15:45 | Hand over | three tubes + the page + the four questions in section 13 | 15 minutes of margin |

Burst pattern for every run: **10 s on, open the door and vent, 10 s off, repeat** until that run's
total on-time is reached — at 2 mL a 20 s burst is most of the run. **One tube in the oven at a time**,
upright and **uncapped** in a microwave-safe mug or bowl holding about 1 cm of water, spaced off the
walls and off each other, with the bath topped up between tubes; it is never sealed. Concentrated
ammonia boils near 38 °C and foams hard, so every vent is part of the run rather than a pause in it,
and a tube that bulges or softens is a failed run — polypropylene is not borosilicate.

## 8. Isolation without a centrifuge

The centrifuge is not a convenient way to clear a liquid. At 6000 rpm on a rotor of 7–13 cm the
samples sit at roughly 2,800–5,200 × g, and a 1 µm aggregate falls 3 cm in about 23 seconds. Under
gravity that same aggregate needs about 25 hours. **A carbon dot of 6 nm needs about 80 years under
gravity, and about 177 hours even at 4,000 × g** — the centrifuge never pellets the dots; it pellets
what they are stuck to and leaves the dots in the supernatant.

So the substitute is not "wait longer at 6000 rpm"; it is the same physical separation, slower, and in
the order the published figure draws it — **filter first, then let the filtrate settle**:

1. **Filter on Tuesday, after cooling, at 3.5 mL.** The whole tube goes through the paper, sediment
   included, into the spare tube as receiver and straight back into the sample's own rinsed tube. The
   paper retains the ≥ 1 µm fraction — char, unreacted solid — while the liquid is still thin enough to
   pass it; that is the separation, and it is the filtration Fig. 1 puts before centrifugation, which
   the paper's Methods section does not describe (§2.2 separates the solid by centrifugation).
2. **Settle the filtrate 16 h at 4 °C in the dark, in that same tube.** What the paper passed — the
   few-micrometre fines — reaches the bottom; the colloid stays suspended.
3. **Look at it on Wednesday.** Clear liquid over a few millimetres of sediment is the sample; a cloudy
   tube means setting was incomplete, so it stands longer in the same tube and is handed over in it.

Decanting the clear liquid off that sediment is the **alternative**, not the requirement, and it is the
one thing the day cannot do: it costs a second container per sample, which the five tubes do not
stretch to, and it would put the handover in a second vessel. The sediment is a few millimetres at the
bottom of the tube that is handed over, and the TA's centrifuge is what removes it.

What this does **not** do: it does not remove molecules — the unreacted citric acid, the fluorophores
that form alongside the particles [gurel2026fluorophores], the ammonia-derived species. Dialysis was
supposed to remove those, and dialysis is skipped by decision. Paper filtration removes particles ten
thousand times larger than a dot, and nothing in between. The sample handed over is therefore:

> crude, filtered through paper on the day it was made, settled 16 h at 4 °C in the same tube,
> **not centrifuged, not 0.22 µm filtered, not dialysed**.

That sentence goes in the paper next to any optical number, and the published 23.6 % is quoted only
with the reason it is not comparable.

Numbers in this section are our own Stokes-law estimates (spherical particles, Δρ ≈ 600 kg/m³ between
carbon and water, η = 1.0 mPa·s), not measurements and not quoted from a source. They are order-of-
magnitude arguments for a decision, not results.

## 9. What each batch is for

| Batch | Rules out |
|---|---|
| rung B, 1.00 × t_prod at 2.00 mL | runs to the published endpoint — a dry, clearly charred residue — at 0.05 scale |
| rungs A and C, 0.65 and 1.35 × t_prod | whether heating time past dryness moves the emission, and in which direction |

Three runs, one variable (time), one charge. What that set cannot rule out is in section 14.

## 10. Safety

- 25 % ammonium hydroxide releases strong vapour: gloves and goggles on, work near an open window, add
  the ammonia last, and never lean over the open tube. **Ours is 30–33 %, so the vapour and the foam
  are worse than the published recipe implies** (section 5a).
- Never a lid on a tube: foam plus a closed cap is a pressure vessel, and a 2.00 mL charge in a 4 mL
  tube has only 2× headroom to start with.
- **A dry residue is not heated further.** Once the liquid is gone the tube comes out: a dry carbon
  residue chars on, smokes and can ignite, and there is no water left to carry the heat away.
- **Polypropylene is not borosilicate.** Abort the run on a bulge, a softening wall or a hot-plastic
  smell, discard the tube and record the failure; a deformed tube is never reused.
- 10 s on, then open the door and vent away from the face. Concentrated ammonia boils near 38 °C, so
  the tube fumes sooner than a water load would.
- Hot liquid and steam: heat-resistant gloves, and leave the tube standing in its mug, in the 1 cm
  bath, until it is cool enough to hold, about 10 min.
- Label every tube **before** it is hot, not after.
- A spill of ammonia solution is diluted with plenty of water and ventilated; it is not wiped with a
  dry cloth.

## 11. If it goes wrong

| Failure | What you see | What to do |
|---|---|---|
| Oven too weak | pale liquid, no darkening, after several 10 s steps added in the trial | keep extending in 5 s steps **during the trial only** and record every one; the ladder is then multiplied by the one factor the trial gives, and a rung added later confounds it |
| Too much ammonia, or a tube charged past 2.00 mL | violent foaming, foam at the neck, a bulge | stop, let it stand, re-charge 2.00 mL in a fresh tube, or the 1.50 mL fallback if the other two tubes also overflow; a lost batch is a recorded failure, not a hidden one |
| Tube deforms | a bulge, a soft wall, a hot-plastic smell | abort, discard the tube, record it as a failed run; the tube is not reused and the batch is not re-run in it |
| Tube dries before its on-time | the liquid is gone and the residue is already black when the door opens | stop there: that on-time is the endpoint, and it becomes rung B. Do not keep heating a dry residue — it chars further and can ignite — and take A and C from the measured B |
| No solid at all in a run | clear liquid after cooling | keep it, label it "no solid", and let the spectrum decide whether anything formed |
| Cloudy filtrate | the paper was too coarse | let it stand longer in the same tube and hand **that** tube over — no second filtration: the same suspension through the same paper twice only blinds the filter, and a decant would want a second container |
| Only two runs possible | time lost to a failed batch | keep rungs A and B: the endpoint plus a run just past dryness still shows whether the char moves the emission |
| Filter clogs | flow stops | change the filter, note how many were used |

## 12. What gets recorded, and where

- `data/2026-12-08-synthesis/log.md`, written during the run, append-only: run ID, the charge volumes
  (juice, water, ammonia **with the assay**), the trial's total on-time and the three labels it set,
  vessel and tube, oven power, burst pattern, total on-time, colour, foam, smell, spills, failures,
  the dispersion volume actually used, the filtration notes and whether the filtrate was clear.
- `data/2026-12-08-synthesis/` also holds the white-light photograph and any notes photographed from
  paper. There is no 365 nm photograph, because no UV source was available.
- The commit lands through a branch and a pull request, because `data/**` is a one-way door in
  `AGENTS.md`: a session cannot be repeated in the same week, and a deleted row is gone.
- `VERIFICATION.md` gets a dated entry: what was run, what it proves, and — explicitly — that no
  measurement of any kind exists: no cuvette and no UV lamp, so the dispersion is a handover form and
  every optical number is the TA's.
- `experiment-plan.md` gets the deviations, and they are now written there; its § Design is marked the
  superseded 40 mL lab design and points at this plan and the bench card, so the two no longer
  disagree: no centrifugation, no 0.22 µm filtration, no dialysis, no cuvette and no UV source, an
  **800 W** oven in place of the paper's labelled 1450 W, so the ladder is re-timed to a dry, charred
  endpoint and calibrated from the trial rather than rescaled by energy (section 4a), the 0.05 scale in
  **4 mL tubes** at a 2.00 mL charge, the **one-vessel** handover — 3.5 mL dispersed in
  the same tube, the whole tube filtered on Tuesday through the paper into the spare receiver and
  straight back, then settled in it — the **filtration before the settle**, because the published
  scheme figure draws one between heating and centrifugation and its Methods section does not describe
  it, the **reagent substitution** (0.403 mL of the supplied 30–33 % stock in place of 1.0 mL of 25 %,
  dose-matched per section 5a), and the **T<seconds> labels** that replace the colliding S4/S6/S8 names.
- `route-1-lemon-onion-ammonia.md` is the *procedure of record*: its steps 7–9 (centrifuge, syringe
  filter, evaporate to powder) are replaced by section 8 here, and its ammonia volume is the same
  0.403 mL dose. That document is updated in the same commit as this one, not afterwards.

## 13. Handover checklist

Bring to the TA, before 16:00 Wednesday (the card's handover is 15:30, at the door by 15:45):

1. Three labelled tubes, one per rung, each the tube it was heated, filtered and settled in: the
   on-time in seconds written on the tube (for example T21, T33, T45), the oven power (800 W) and the
   **2.00 mL charge** — and, if the fallback was used, the 1.50 mL charge and the 16 / 25 / 34 s that go
   with it. The sediment is a few millimetres at the bottom of each tube, which is where it stays.
2. One printed page: what varied, what was fixed, the oven power, the isolation actually used, and the
   two sentences that **no 365 nm photograph was taken** and that **nothing was measured at home** —
   there is no cuvette and no UV lamp here, so every number is yours to take.
3. The printed log.
4. Four questions, asked in person:
   - Can the three suspensions be centrifuged at 6000 rpm now that they are in the lab, even though the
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
  emission is the TA's PL spectrum. Nothing here is a picture of the glow, and the paper's emission
  figure comes from that spectrum.
- **No reproduction of the published energy.** The paper's 1450 W is a label (Brastemp BMS45BBBNA:
  1400 W nominal, 900 W useful) and its 6 min is an endpoint — the charge driven to dryness with the
  residue charred — not a dose. Its printed rating × timer is 5.03× the 103.8 kJ that takes a 40 mL
  charge to a dry residue, so no kilojoule figure and no kilojoule-per-millilitre ratio can be matched,
  and none is claimed. This series is matched by endpoint and its clock is calibrated locally on our own
  oven; the watts and the on-times in the log are ours, and the paper says so.
- **No published-scale batch.** Every charge is 0.05 of the published 40 mL, in a 4 mL tube; the paper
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
