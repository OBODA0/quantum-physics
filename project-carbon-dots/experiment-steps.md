# Experiment steps — the 4 mL tube run, night of 8–9 December 2026

**Revised 9 December, after two household vessels fractured.** The run that is actually
happening is the one below: **2.00 mL of charge in a 4 mL sample tube, 800 W, in 10-second bursts.**
**The 12.00 mL / large-vessel design is withdrawn at every setting.** The 320 W version of it fractured
the first vessel, at 11:50 of a run planned for 12:00; the second fracture's setting is not recorded.
The 800 W card written after that break — `1cbdc97` at 01:22 — banned the tumbler by name but kept the
12.00 mL charge, so it still sent a large vessel through **1:35–5:40 of dry-hot residue per rung**, and
it was the card of record until 03:26.

| Sample | Charge | On-time | Status |
|---|---|---|---|
| **C0** | 1.100 mL juice mix + 0.900 mL water — **no ammonia** | 3.12 × t_d = **93 s** | **done**, in the fridge |
| **A** | 1.100 mL juice mix + 0.4975 mL water + 0.4025 mL ammonia | 1.87 × t_d = **56 s** | **run 9 Dec 2026**, handed in |
| **B** | same as A | 2.50 × t_d = **75 s** | **run 9 Dec 2026**, handed in |
| **C** | same as A | 3.12 × t_d = **93 s** | **run 9 Dec 2026**, handed in |
| **D** | same as A | 4.06 × t_d = **122 s** | **run 9 Dec 2026**, handed in |

`t_d` here is the **measured** drying time, **30 s**, not a prediction. Labels carry the on-time in
seconds. **C0 carries the same on-time as C** — 93 s — so C0 vs C is a matched pair: same charge
volume, same tube, same setting, same burst pattern, same duration; the only variable is ammonia.

## 0. Why the vessel changed, and why the setting did not

Two glass vessels fractured during the heating step. The first broke at **11:50 of a run planned for
12:00** at **320 W** — that rung is 3.12 × 230 s = **717.6 s, i.e. 11:58**, which the log rounds to
12:00 — after about **8 minutes** with the charge already dry. The replacement broke too; its setting is
**not recorded**. Both were ordinary soda-lime household glass. Dry glass is nearly transparent
at 2.45 GHz, so the vessel does not self-heat — **the wall is heated by conduction from the charring
residue**, and soda-lime tolerates only about **55 K** across itself against the 150–300 K the residue
drives. It is a thermal-stress test, not a synthesis.

**The 4 mL sample tubes are the vessels that survived.** C0 went through 93 s of on-time, 63 s of it
dry and charring, and the tube is intact. The tubes came from the TA for this purpose.

**800 W, not 320 W.** The 320 W setting is the same 800 W magnetron duty-cycled, so peak power is
identical either way and the oven picks the pulse length — roughly 12 s on at full 800 W, which is
**40 %** of the 30 s that dried C0 (and 60 % at the 20 s end of the bracket), in a pulse you cannot
shorten. At 800 W you choose the pulse: 10 s, and you can stop mid-run. The 320 W setting was also
measured slow at the larger charge — **31.1 kJ in 230 s = 0.135 kW delivered, 42 % of the dial's
0.320 kW**.

## 1. The tubes — there are exactly four left, and no spare

Five tubes exist. C0 occupies one. **A, B, C and D take the other four, one each, and there is no
spare.** If a tube fails, that sample is lost and there is nothing to put it in: record the failure,
keep going with the rest, and hand over what survives.

- **Never cap a tube in the oven.** 2 mL of liquid and gas sealed in a rigid 4 mL tube at 100 °C is a
  pressure vessel. Uncapped, every run.
- One tube at a time, centred on the turntable.
- A tube that has held ammonia never carries C0. C0 is done, so this is already satisfied.
- Check each tube for a hairline before it goes in; hold it to a lamp.

## 2. Heating — 10 s on, 10 s off, and the door never opens

**Pause with the STOP button, not the door.** The door stays shut for the whole run, which is what
sends the ammonia out through the rear chassis vents instead of into the room. Opening the door at
every burst would vent the charge progressively and unpair C0 from C.

1. Set **800 W**.
2. Tube in, door shut, START. **Start one stopwatch.**
3. At the end of every 10 s: **STOP**, look through the window, count 10 s, START again.
4. **The stopwatch runs only while the magnetron does.** Wall-clock timing on a 10 s on / 10 s off
   cycle reports about **2×** the true on-time — 93 s of on-time is about 183 s on the kitchen clock.

**The 10-second pattern is the same one C0 was run at.** Do not change it mid-series — a different
pattern would make C0 the odd one out.

**Note the second the liquid disappears on every tube, and write it down.** That is a second
measurement of `t_d` under an ammoniated charge, and it is the only thing that will tighten the
30 s figure.

## 3. The four on-times — today's numbers

| Sample | Multiple | Target | Count it as |
|---|---|---|---|
| A | 1.87 × t_d | 56.1 s | **56 s** — 5 × 10 s + 6 s |
| B | 2.50 × t_d | 75.0 s | **75 s** — 7 × 10 s + 5 s |
| C | 3.12 × t_d | 93.6 s | **93 s** — 9 × 10 s + 3 s |
| D | 4.06 × t_d | 121.8 s | **122 s** — 12 × 10 s + 2 s |

**C is 93 s to match C0, which ran 93 s.** The 0.6 s between 93 and 93.6 is worth less than the
match.

All four are **past dryness** — they are multiples of the drying time — so the series varies the
**degree of charring**, not the presence of water. Do not stop a tube early because it looks dry.

**What `t_d` is worth.** The 10 s burst cycle means the charge was visibly wet at 20 s and dry at
30 s, so **the true dry point lies somewhere in 20–30 s.** If it was 20 s, every on-time above is
1.5× long; if it was 30 s, they are exact. The error is the same factor on all four rungs, so the
series still varies only in time and the trend across A–D survives — but C is not exactly the paper's
optimum, and the paper must say so rather than claim it.

## 4. Charging — 2.00 mL, ammonia last

**Per tube:** 1.100 mL juice mix + 0.4975 mL water + **0.4025 mL ammonia stock, 31.5 % w/w**.

**Check the juice mix before you start.** Four tubes need 4 × 1.100 = **4.4 mL**, and the mix separates
and settles, so confirm the container holds **at least 5 mL** and swirl it hard. If it does not, make
fresh: **6.0 mL strained lemon + 0.6 mL strained onion**, 10:1, strained through the same paper —
6.6 mL gives margin for what the sieve holds.

**0.4025 mL is not a volume you can deliver.** A 1 mL syringe graduates at 0.01 mL, so the target is
**0.40 mL**; the 0.0025 mL you cannot see is **0.6 %** of the dose and does not break the match. Write
the volume you actually delivered, not the one computed.

Add the ammonia **last**, in a thin stream, stirring, **window open, gloves and goggles on**. Never
add it to the undiluted juice. Swirl the juice mix before every portion — it separates within minutes.

**Four tubes draw 4 × 0.40 = 1.60 mL of stock; the computed figure is 1.61.** C0 drew none.

If the stock's assay is not 31.5 % w/w, the volume changes and the charge is no longer matched:
**record the assay printed on the bottle** and recompute before charging.

## 5. Cool and work up — the same for all four

**Cool:** out of the oven, uncapped, on wood, until cool to the back of the hand. Never cold water,
never a cold steel sink. A 4 mL tube cools in a few minutes, not ten.

**Work up:**
1. Add **2.0 mL of water** — after the cool, never before — and scrape the solid off the wall and the
   base with a **silicone** tool. **Never metal.**
2. Add the remaining **1.5 mL** so the total is 3.5 mL. **3.5 mL does not go into a 4 mL tube in one
   pour with the residue still in it** — two goes, and cap and invert *gently*; do not shake to a froth.
3. Pour it all through **a quarter of a coffee filter, pre-wetted with 0.5 mL of water**, into a
   **mug** — not into the tube. Drain 3–5 min. **Never press or squeeze** the filter.
4. Take the filtrate from the top, leaving the last millimetre: a 1 mL syringe, a pipette, or a slow
   pour straight from the mug. **Never take the slurry** — if it clouds, wait, it is still draining.
   **Record which tool you used**, because the recovery depends on it.
5. Back into the cleaned, labelled tube. Cap. Fridge at 4 °C, dark.

**Expect about 2.6–2.9 mL, not 3.7 mL.** 3.5 mL in, less roughly 0.15 mL held by the cake and 0.6 mL
by the paper. Both of those are estimates, not measurements — **write the volume you actually
recover.** 3.7 mL was the figure for the large-vessel scale and a 4 mL tube cannot deliver it.

**Wash the tube between runs:** hot water, a drop of washing-up liquid, a brush, until visually clean
inside and out, two rinses, dry. A swill is not a wash. Otherwise one rung is cooked into the next.

## 6. Order and stop rules

**Run order: C, then A, then B, then D.**

C first because it is the anchor and must match C0's 93 s. D last because it is the longest dry-hot
exposure and therefore the run most likely to fail a tube — if one fails, it costs the last rung and
nothing else.

- **Foam reaches the rim:** STOP, let it fall without opening the door if you can, resume. If it
  climbs twice, stop the run and record it.
- **Heavy smoke or a red glow:** stop that run at once and record the on-time it reached.
- **A tube cracks or crazes:** abandon it, discard the sample, record the failure. **A charge that has
  touched fractured glass is never delivered.**
- **Never extend a run past its on-time because the residue looks dry.** The overshoot is the
  experiment.
- **Never change the setting mid-series.** All four carry 800 W.
- **Do not leave the oven unattended while an ammoniated tube is in it.** The runs are short: C is
  93 s of on-time, which is **183 s of wall clock (3:03)**, and D is 122 s, which is **242 s (4:02)**.
  Just over four minutes at the longest, all of it in the room, watching through the window.

## 7. Write in the log

Run ID · charge as measured (juice mix, water, ammonia) **with the assay on the bottle** · tube
number · **t_d read on that tube** · planned versus **actual on-time delivered to the second** ·
colour and foam at the end · whether it smoked · every door opening and why · water added ·
**volume actually recovered** · whether the filtrate was clear · time into the fridge.

`data/**` is append-only. A wrong row is superseded by a later row, never edited.

**The log is `project-carbon-dots/data/2026-12-08-synthesis/log.md`** — opened in **PR #143**, which
holds the failed 320 W run and C0. The card and its log arrived in two PRs — the card is two-way and `data/**` is a one-way door
that gets its own reader. The log landed on `main` as `dea1bd4` (#143); **the A–D rows are still in
#144 and reach `main` when that merges.** Until then `main`'s log ends at `## A · B · C · D — not yet
run`, so do not quote this card as evidence the four rows are merged.
