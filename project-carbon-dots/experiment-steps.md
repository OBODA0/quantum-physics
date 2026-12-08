# Experiment steps — Tuesday 8 December 2026

Five samples, one charge, one setting. **12.00 mL per sample (0.30 of the paper's 40 mL, so the
20:2:8:10 ratio holds) at 320 W** in a 6 cm glass (3 cm radius, 8 cm headroom — 19× the charge). **Labels carry the on-time in seconds.** The log is
`data/2026-12-08-synthesis/log.md`, written as you go: `data/**` is append-only.

| Sample | Charge | On-time |
|---|---|---|
| **C0** | 6.60 mL juice mix + 5.40 mL water — **no ammonia** | **3.12 × t_d**, measured tonight |
| **A** | 6.60 mL juice mix + 2.40 mL water + 2.415 mL ammonia + 0.585 mL water | **1.87 × t_d** |
| **B** | same as A | **2.50 × t_d** |
| **C** | same as A | **3.12 × t_d** |
| **D** | same as A | **4.06 × t_d** |

`t_d` is the drying time measured on C0 tonight, **in seconds**. The oven goes on the **320 W** setting
(the Arçelik MD 820 dial: 160 / 320 / 480 / 640 / 800 W, no percentage), and the ammonia is the supplied
**31.5 % w/w** stock.

## 1. Juice — 40.0 mL of 10:1 mix

**Lemons: 3 (need 36.4 mL of strained juice).**
- Roll each lemon on the counter under your palm for ~15 s to rupture the cells, then halve it across the
  equator and squeeze by hand or with a citrus press. **Do not blend or use a food processor**: blending
  shears the peel oils into the juice (bitter limonene) and makes a cloudy suspension that will not
  filter.
- Strain through a paper coffee filter set in a funnel, into a jug. Let it drain; **do not press the
  pulp**. Target **36.4 mL** of pulp-free juice.

**Onion: 1.** Peel, quarter, and grate on the fine side of a box grater (or press through a garlic
press) — **do not blend**. Strain the pulp through a fresh paper coffee filter; pressing gently with the
back of a spoon is allowed here, because there is no peel oil to extract. Target **3.6 mL**.

**Combine 36.4 mL strained lemon + 3.6 mL strained onion = 40.0 mL of juice mix.** This 10:1 mix is what
every "6.60 mL juice mix" below refers to — it is lemon *and* onion already combined, not lemon alone.
**Swirl it before every portion**: it separates. Pulp must never go into the oven — it chars to black
grit that ends up in the sample and blocks the filter at work-up.

## 2. C0 — the drying probe, and the only run you watch

1. **18:35 — confirm the oven.** 500 g of water in a 1 L jug or a saucepan (the reaction glass holds
   only 226 mL), 120 s at 320 W, stirred once before reading. Expect **ΔT ≈ 18.3 K**
   (P = m·c·ΔT/t). Write it down.
2. **Make C0 in the glass: 6.60 mL juice mix + 5.40 mL water = 12.00 mL.** No ammonia. Swirl.
3. **Start 320 W and watch through the door — do not open it and do not burst this run.** C0 has no
   ammonia, so it does not fume and barely foams; it is the one run that must be continuous, because the
   clock is read off it. **Note the exact second the visible liquid disappears and the residue turns
   from wet to a dull crust. That is t_d. Write it in the log immediately, in seconds.**
4. **Keep going. Stop C0 at 3.12 × t_d** (nearest 5 s) — the same multiple as rung C, so the control is
   time-matched to the optimum. **Log the seconds actually delivered, not the planned ones.** A fixed
   6:30 stop is *rung D's* multiple (4.02 × a predicted 97 s), not the optimum's, and it is wrong the
   moment the real t_d differs from the prediction.
5. **Then** out, cool, work up (§5). Tube `C0 <seconds> s` into the fridge.

Why C0 can be the probe: drying is set by water content, and the 0.68 g of ammonia in a doped charge
adds only ~0.93 kJ to the 31.1 kJ it takes to dry — about 3 %.

## 3. The four on-times — compute, then label, before you mix

Multiply the **measured** t_d by the four multiples and round to the nearest 5 s:

| Sample | Multiple | At the predicted t_d = 97 s |
|---|---|---|
| A | 1.87 × t_d | 3:02 (182 s) |
| B | 2.50 × t_d | 4:03 (243 s) |
| C | 3.12 × t_d | 5:04 (303 s) |
| D | 4.06 × t_d | 6:35 (395 s) |

**The right-hand column is the prediction for t_d = 97 s and nothing more.** The moment t_d is measured,
the computed seconds replace it: write the four numbers on the four tubes now, and work to those, not to
this table.

All four are **past dryness** — 1.87 / 2.50 / 3.12 / 4.06 × the drying time — so the series varies the
**degree of charring**, not the presence of water. **C and D are dry well before their on-time by
design**: do not stop them early, and do not "rescue" them. D in particular is deliberately over-heated.

## 4. The mix for A, B, C and D

Four 12.00 mL charges take 48.00 mL. **Make 50.00 mL**, so the juice left on the jug wall does not leave
the last portion short — the composition per mL is identical, and that is all the series needs:

| Order | What | 50.00 mL mix | per 12.00 mL |
|---|---|---|---|
| 1 | Juice mix (10:1 lemon:onion) | **27.50 mL** | 6.60 |
| 2 | Water | **12.44 mL** | 2.985 |
| 3 | Ammonia stock, 31.5 % w/w — **last, slowly, stirring** | **10.06 mL** | 2.415 |

**Mix 1 and 2 first, then add the ammonia last, in a thin stream down the side, stirring, window open,
gloves and goggles on.** Never add the ammonia to the undiluted juice: the vapour spike is immediate and
the local concentration where they meet is far above the charge's. **Make the mix now, not earlier** —
free ammonia leaves an open vessel — and **swirl immediately before drawing every 12.00 mL**, because
the pulp settles.

**C0 does not come from this mix.** It is the only ammonia-free charge and was made on its own, before
this jug existed. Nothing from this jug ever goes into C0.

## 5. Heat, cool, and work up — the same for all five

**Charging:** 12.00 mL into the glass, glass centred in the oven, clear of the walls, **never covered**,
**one glass at a time**.

**Heating A–D:** **20 s on, open the door, stir with the silicone spatula, vent, 10 s off**, until the
run's on-time is reached. **If the foam climbs, shut the door and let it fall** before the next burst.

**Cool:** out of the oven, **uncovered, on wood, about 10 min** — never cold water, never a cold steel
sink; thermal shock cracks soda-lime glass.

**Work up:**
1. Add **5.0 mL of water** to the glass (cake ~0.5 mL, paper ~0.6 mL, 0.2 mL spare → 3.7 mL through).
2. Scrape the cake with the **silicone** spatula until the glass is visibly clean of solid. **Never
   metal.**
3. Pour it all through **a quarter of a coffee filter, pre-wetted with 0.5 mL of water**, into a **mug**
   — not into the tube. Drain 3–5 min. **Never press or squeeze** the filter.
4. Draw **3.7 mL of grit-free filtrate** with the 5 mL syringe, **needle off**, from the top of the mug,
   leaving the last millimetre behind. **The syringe never takes slurry.** Expect about 3.9 mL in the mug.
5. Cap the labelled tube, into the fridge at 4 °C, dark. Write the volume delivered, the colour and the
   foam in the log.

**Wash the glass between every run:** hot water, a drop of washing-up liquid and a brush, until it is
**visually clean** inside and out, then rinse twice and dry. A swill is not a wash — burnt sugar and
ammonia both survive it. **One glass must never carry A, B and C in turn without being washed between
them**, or the residue of one rung is cooked into the next and the series no longer differs only in time.
A glass that has held ammonia is never used for C0.

## 6. The evening, in order

| Time | What |
|---|---|
| 18:30 | label five tubes (C0 · A · B · C · D, seconds to be filled in), open the log |
| 18:35 | oven confirmation, 500 g / 120 s → ΔT ≈ 18.3 K |
| 18:55 | juice: 36.4 mL lemon + 3.6 mL onion → 40.0 mL mix |
| 19:30 | **C0** made and started; watch for t_d; stop at 3.12 × t_d |
| 19:50 | C0 cooled and worked up → fridge; **compute the four seconds and label the tubes** |
| 20:05 | mix 50.00 mL for A–D |
| 20:20 | **A** |
| 21:05 | **B** |
| 21:50 | **C** |
| 22:35 | **D** |
| ~23:20 | last tube into the fridge — write the time on it |

## 7. Stop rules — no exceptions

- **Foam reaches the rim:** shut the door, let it fall, resume in 5 s bursts. If it climbs twice, stop,
  record it, and re-charge 12.00 mL in a clean glass.
- **The residue smokes heavily or glows red:** stop that run at once, record the on-time it reached, and
  do not re-run it in that glass. On D this may happen near its stop time — record it as the endpoint,
  not as a failure.
- **The glass cracks or crazes:** abort, discard the glass, record the failed run. It is not reused.
- **The oven does not reach its setting** (ΔT far below 18.3 K, or a run far slower than predicted):
  stop, write the number down, and do not run the four rungs on a clock you do not trust.
- **Never extend a run past its planned on-time because the residue looks dry.** C and D are supposed to
  be dry before their stop time; that planned overshoot is the experiment. Unplanned extra heating is
  not.

## 8. Write in the log

Run ID · the charge as measured (juice mix, water, ammonia, make-up) **with the assay on the bottle** ·
whether the portion came from the 50.00 mL mix and when it was made · glass · oven setting and the
confirmation ΔT · burst pattern · **t_d, and the planned versus the actual on-time** · colour and foam
after every burst · whether the residue smoked · dispersion volume added and volume delivered ·
whether the filtrate was clear · the time into the fridge.
