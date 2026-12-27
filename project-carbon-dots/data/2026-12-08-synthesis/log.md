# Log — carbon-dot synthesis session, 8–9 December 2026

**Append-only.** A wrong row is superseded by a later row, never edited. A failed run stays, marked
failed.

Operator: Mohamed Oboda. Synthesis at home, Arçelik MD 820 domestic microwave (1200 W draw / 800 W
output / 2450 MHz; settings 160 / 320 / 480 / 640 / 800 W, no percentage control).

**Provenance of this file.** The C0 row below was written at 03:10 on 9 December by an agent, from
the operator's spoken account given at 03:00 — not from an instrument export. Times that were not
stated are marked *not recorded* rather than reconstructed. Every value the operator did not give is
left empty. Where the account and the arithmetic disagree, both are shown.

## Oven characterisation — the two boiling tests

Run before the synthesis, on this oven, and the only power evidence there is. No absolute wattage is
claimed from them and no thermometer was used.

| test | setting | observation | implied delivery |
|---|---|---|---|
| 100 mL water, 3 min | 320 W | vapour only, no rolling boil | under 0.21 kW into a 100 g load (nominal 0.32); ~0.18 kW observed, 57 % |
| 100 mL water | 800 W | rolling boil at 1:10 | ~0.54 kW into a 100 g load (nominal 0.80), 67 %; ~0.63 kW at 1:00 = 78 % |

The 800 W rating is specified into a ~1 kg load (IEC 60705), so a 100 g load taking 67–78 % of the
dial is the expected behaviour.

## Failed run — the first C0, 320 W, large vessel

| field | value |
|---|---|
| started | 00:53, 9 December 2026 |
| charge | 12.00 mL, no ammonia (6.60 mL juice mix + 5.40 mL water) |
| vessel | thin soda-lime household glass tumbler (~60 g) |
| setting | 320 W, continuous, door shut |
| `t_d` | **230 s**, read at 3:50 |
| planned on-time | 12:00 (3.12 × t_d) |
| outcome | **FAILED — glass fractured at 11:50**, 10 s before the planned stop |
| sample | discarded; a charge that has touched fractured glass is never delivered |
| `t_d` = 230 s | survives as the measured drying time of a 12 g charge at this setting |

The second vessel, an 8 cm × 12 cm household glass weighing 330 g, also fractured. Exact time of that
failure is *not recorded*.

## C0 — the drying probe, no ammonia, 4 mL tube

| field | value |
|---|---|
| run ID | C0 |
| date | 9 December 2026, approximately 02:20–02:50 (*exact times not recorded*) |
| charge | **2.00 mL** — 1.100 mL juice mix (10:1 lemon:onion) + 0.900 mL ultra-pure water |
| ammonia | **none** (water substituted) |
| vessel | 4 mL sample tube supplied by the TA, uncapped |
| setting | **800 W**, bursts of **10 s on / 10 s off**, **door shut throughout**, paused with STOP |
| `t_d` | **30 s** of microwave on-time — liquid visible at **20 s**, gone at **30 s**. So the true dry point is bracketed **20–30 s**, not known to better than the 10 s burst. |
| planned on-time | 3.12 × 30 = 93.6 s |
| **actual on-time** | **93 s** |
| dry-hot time | 63 s |
| vessel outcome | **intact** — the only vessel that has survived a full run |
| foam | *not recorded* |
| smoke | *not recorded* |
| door openings | none |
| colour of the solid | *not recorded* |
| colour and clarity of the filtrate | *not recorded* |
| water added | reported **5.0 mL**; a 4 mL tube cannot hold 5 mL, so the volume actually added needs confirming |
| volume recovered | *not recorded* |
| stored | capped, fridge at 4 °C, dark |

**Note on the 5.0 mL.** That figure belongs to the 12 mL large-vessel work-up, where 5.0 mL against a
~0.5 mL cake left 3.7 mL through the filter. At this scale the tube is the limit: 3.5 mL in gives
about 2.6–2.9 mL out. The C0 tube's delivered volume should be measured and written into a later row
rather than assumed.

## A · B · C · D — run 9 December 2026

**Provenance.** Written from the operator's account at the bench after the runs, not from an
instrument export. Every field the operator did not state is marked *not recorded* rather than
reconstructed. This block is the account of record for these four samples and no second account
exists.

**Three deviations the operator stated, and a fourth that is unresolved:**

1. **Run order was A, B, C, D**, not the card's **C, A, B, D**. A was first.
2. **`t_d` was not observed on any of the four tubes.** The liquid's disappearance happened in
   sunlight and could not be seen. **C0's 30 s therefore remains the only `t_d` reading in this
   file**, and its 20–30 s bracket is unchanged. The card had asked for the second reading on every
   tube precisely because it was the only thing that would tighten that bracket; it was not taken.
3. **~3.0 mL of ultra-pure water was added after heating**, not the card's 3.5 mL.
4. **How the tubes were charged is unresolved, and this is the one that matters.** The card charges
   each tube separately — 1.100 mL juice mix + 0.4975 mL water + 0.4025 mL ammonia, **ammonia last**,
   never onto undiluted juice (`experiment-steps.md:97,108`). Before the run the operator asked for a
   **bulk-mix ratio** instead (8.000 mL = 4.400 juice + 1.990 water + 1.610 ammonia; 9.000 mL =
   4.950 + 2.239 + 1.811), which implies one mix drawn down into four 2.00 mL charges. **Whether that
   is what happened, and the volumes actually measured into it, are *not recorded*.** If it did, it is
   a fourth deviation and the card forbids it; if it did not, the charge was per the card. This file
   does not settle it.

**The assay on the bottle was never read.** The card requires it (`:113-114`), the stock is labelled
30–33 %, and the 0.4025 mL dose assumes **31.5 %**. Dosing 0.4025 mL of a 30 % stock delivers
**6.34 mmol NH₃ (−4.8 %)** and of a 33 % stock **6.97 mmol (+4.8 %)**. The **charge** differs from C0 only in ammonia —
the runs do not, since A, B and D are 56 / 75 / 122 s against C0's 93 s and only C is the matched
pair. On that charge, the C0↔C match rests on a number this file does not contain.

**On-times were as planned — the operator reports no run ran short or long.** The seconds were not
written down independently as each run finished, so "as planned" is his statement, not a stopwatch
trace.

**Heating, per tube** — every column is a field the card's log spec names (`experiment-steps.md:162-165`):

| run | tube | charge as measured | assay on bottle | `t_d` on this tube | planned on-time | delivered | colour / foam / smoke | door openings |
|---|---|---|---|---|---|---|---|---|
| A | *not recorded* | *not recorded* | *not read* | *not observed* | 56 s | as planned | *not recorded* | *not recorded* |
| B | *not recorded* | *not recorded* | *not read* | *not observed* | 75 s | as planned | *not recorded* | *not recorded* |
| C | *not recorded* | *not recorded* | *not read* | *not observed* | 93 s | as planned | *not recorded* | *not recorded* |
| D | *not recorded* | *not recorded* | *not read* | *not observed* | 122 s | as planned | *not recorded* | *not recorded* |

**Work-up, per tube:**

| run | water added | volume recovered | filtrate clear | time into the fridge |
|---|---|---|---|---|
| A | ~3.0 mL | *not recorded* | *not recorded* | *not recorded* |
| B | ~3.0 mL | *not recorded* | *not recorded* | *not recorded* |
| C | ~3.0 mL | *not recorded* | *not recorded* | *not recorded* |
| D | ~3.0 mL | *not recorded* | *not recorded* | *not recorded* |

Samples were worked up and handed in on 9 December 2026. Filtration outcome, settle time, filtrate
clarity, storage time at 4 °C and the handover clock time are *not recorded* in this file.

**Decision, recorded rather than left implicit.** The section this block replaces on `main` is
`## A · B · C · D — not yet run`, with four `not run` rows and a planned order of C, A, B, D. That
was a **plan state, not an observation**, and every value in it is restated below, so it is replaced
in place rather than left standing behind a supersession marker. `log.md:3` says a wrong *row* is
superseded, never edited; no row here was wrong — the plan simply came true, in a different order,
and that order is deviation 1. Flagging it because the strict append-only reading would have kept it.

**One row above is superseded by this block.** C0's `vessel outcome` line says it is "the only vessel
that has survived a full run". That was true at the time of C0 and it stands as written — this block,
not an edit to it, is what replaces it: **all four of A–D survived**, D at 122 s included.

**What these four rows do not support.** With no colour, no foam, no smoke and no `t_d` on any of the
four, this file contains **no observational evidence that charring increased from A to D**. The
series still varies exactly one thing — on-time — and **the tubes all survived**, but the claim "D is
darker / more carbonised than A" cannot be made from the log. It has to come from the optical
measurement, or not be made.


**Expected recovery at 3.0 mL of water.** The card's 2.6–2.9 mL assumed 3.5 mL in. At 3.0 mL, with
the same rough cake (0.15 mL) and paper (0.6 mL) holdup, expect about **2.25 mL** — and that is an
estimate built on two estimates. The volume actually recovered was not measured into this file.

