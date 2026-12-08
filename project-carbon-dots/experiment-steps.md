# Experiment steps — night of 8 December 2026

Five samples, one charge, one setting. **12.00 mL per sample (0.30 of the paper's 40 mL, so the
20:2:8:10 ratio holds) at 800 W, heated continuously — door shut throughout** — in a vessel of at least
200 mL (borosilicate jug or plain thick ceramic; **not** a thin tumbler). **Labels carry the on-time in
seconds.** The log is `data/2026-12-08-synthesis/log.md`, written as you go: `data/**` is append-only.

| Sample | Charge | On-time |
|---|---|---|
| **C0** | 6.60 mL juice mix + 5.40 mL water — **no ammonia** | **3.12 × t_d**, measured tonight |
| **A** | 6.60 mL juice mix + 2.40 mL water + 2.415 mL ammonia + 0.585 mL water | **1.87 × t_d** |
| **B** | same as A | **2.50 × t_d** |
| **C** | same as A | **3.12 × t_d** |
| **D** | same as A | **4.06 × t_d** |

`t_d` is the drying time measured on C0 tonight, **in seconds**. The oven goes on the **800 W** setting
(the Arçelik MD 820 dial: 160 / 320 / 480 / 640 / 800 W, no percentage), and the ammonia is the supplied
**31.5 % w/w** stock.

**C0 carries the same on-time as C** — 3.12 × t_d — so C0 vs C is a matched pair: same charge, same
vessel, same setting, same duration, one variable (ammonia present or absent). C0 is also the run that
supplies t_d, which is why it goes first.

## 0. Why 800 W and why continuous — both were changed at 01:10

**The 320 W setting is retired for this run.** At that setting the charge dried at t_d = 230 s, which means
the oven delivered 31.1 kJ in 230 s — **0.135 kW into the charge, 41 % of the dial's 0.32 kW**. Holding the
dose at that delivery rate stretched the on-times to 7:10 / 9:35 / 12:00 / 15:35, and the residue spent
**29 minutes dry and hot** across the series. **A thin soda-lime tumbler fractured at 11:50 of the first
(C0) run, after roughly 8 minutes with the charge already dry.** At 800 W the same dose needs about a third
of the time, and dry-hot time across the series drops to about **14 minutes**. No ammoniated sample existed
before the change; the series is uniform at 800 W.

**Heating is continuous, not bursted, for every run.** Two reasons. The published protocol being scaled is a
**single continuous 6-minute ramp** — Monte-Filho et al. heat a 40 mL charge in a 250 mL Erlenmeyer for one
uninterrupted 6 min at 1450 W, with no cycles and no door openings — so continuous is the faithful
reproduction and bursts are the deviation. And every door opening vents vapour into the room at chest
height: the charge holds **0.68 g of NH₃**, the vessel headspace releases **10–20 mg of it per opening**, and
15–16 openings per run therefore push **150–320 mg — a quarter to a half of the charge's nitrogen — out
through the door** instead of leaving it in the charge, which would unpair C0 from C. **The door stays shut;
you read everything through the door window.** (Continuous also happens to be the lower-exposure pattern for
you: the same total NH₃, but it exits diluted through the rear chassis vents rather than as undiluted puffs
at your face.)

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

## 2. The vessel — check it before anything goes in it

**Borosilicate is best; a plain thick-walled ceramic mug is acceptable; a thin soda-lime tumbler is not.**
A tumbler already fractured tonight — 8 minutes of dry-hot residue is a thermal-stress test, and thin
soda-lime loses it.

**Why, in numbers.** Dry fired glass and dry fired ceramic are *both* nearly transparent at 2.45 GHz
(loss tangent ~10⁻⁴–10⁻³, against ~10⁻¹ for liquid water), so neither vessel self-heats in the field —
**the base is heated by conduction from the charring residue**. What decides whether it survives is the
coefficient of thermal expansion, and therefore how big a temperature difference across the wall it
tolerates before the tension face cracks:

| Material | CTE (×10⁻⁶/K) | Tolerated ΔT |
|---|---|---|
| Soda-lime glass (tumblers, most cheap cookware) | 8.5–9.3 | **~55 K** |
| Borosilicate 3.3 (Pyrex/DURAN-type) | 3.3 | **~120 K** (up to 183 K by some analyses) |
| Stoneware / porcelain mug body | 4–6.5 | not measured; strength and mass carry it |

A residue at 250–400 °C against a rim at ~100 °C is a 150–300 K gradient — **four to five times what
soda-lime tolerates, and about twice what borosilicate does.** That is exactly why the tumbler failed at
8 dry minutes, and it is why **the D rung, at 5:40 dry, is marginal even in borosilicate**. Bursting does
not fix this: for glass, crack growth is governed by *time-at-stress*, not by cycle count, and bursting
spends 1.5× the wall-clock time at temperature for the same on-time. **The setting change, not the heating
pattern, is what buys you the margin.**

**A hostile glaze is the other trap.** Iron-oxide pigments are genuine microwave susceptors, and a crazed
glaze admits water into a porous body — either turns a cheap mug into something that heats itself. That is
what the no-gold-rim rule above is really guarding against.

- **No gold rim, no metallic glaze, no painted band** — metal arcs.
- **Hold it to a lamp: any hairline crack or rim chip and it goes back in the cupboard.**
- **Pre-warm it:** fill with hot tap water, stand 1 min, empty, dry. A wall that starts warm has a gentler
  gradient than one starting at room temperature.
- **Nothing is ever added to a hot vessel.** The 5.0 mL of water in §5 goes in after the 10-minute cool,
  never before.

**A vessel that has held ammonia is never used for C0.** C0 goes first, so this is automatic — keep it that
way.

## 3. C0 — the drying probe, and the only run you watch

1. **The oven is already characterised — do not test it again.** Two boiling tests stand as the record,
   and they are the first two lines of the log:
   - **100 mL water, 320 W setting, 3 min: no rolling boil, vapour only** → below 0.21 kW delivered to a
     100 g load (nominal 0.32 kW).
   - **100 mL water, 800 W setting: rolling boil at 1:10** → about 0.54 kW delivered (nominal 0.80 kW).

   Both are what the ratings predict when the load is small: the 800 W figure is specified with a ~1 kg
   load (IEC 60705), and a 100 g load takes up roughly 60–70 % of the dial. **No absolute wattage is
   claimed, no thermometer is needed, and no further oven test is run.**
2. **Make C0 in the vessel: 6.60 mL juice mix + 5.40 mL water = 12.00 mL.** No ammonia. Swirl.
3. **Set 800 W, close the door, and start one continuous stopwatch.** Do not open the door, do not burst,
   do not stir. Watch through the window. **Note the exact second the visible liquid disappears and the
   residue turns from wet to a dull crust. That is t_d. Write it in the log immediately, in seconds.**
4. **Keep going. Stop C0 at 3.12 × t_d** (nearest 5 s) — the same multiple as rung C, so the control is
   time-matched to the optimum. **Log the seconds actually delivered, not the planned ones.**
5. **Open the door slowly, step back, and let the kitchen clear for 15 s** before reaching in — the cavity
   holds the run's whole vapour load. Then out, cool, work up (§6). Tube `C0 <seconds> s` into the fridge.

**Prediction, not a target: t_d falls between 90 and 150 s at this setting.** The charge needs 31.1 kJ to
dry, and a 12 g load couples poorly — a third of the 0.54 kW the oven gave a 100 g load would put t_d at
about 110 s. Whatever it reads, the four multiples follow it.

**What being the probe costs.** Drying is set by water content. The ammonia-free charge needs **~1.5 kJ
more** to dry than a doped one (+4.8 % of the 31.1 kJ): the stock brings its own 1.48 g of water, and C0
replaces the whole 2.415 mL of it with water, while the 0.68 g of NH₃ that C0 does not have to vapourise
is worth only 0.93 kJ. **So C0 dries about 5 % slower than a doped charge**, which makes every rung about
5 % long. That is stated rather than hidden, and it is smaller than the spacing between the four
multiples.

**C0 and C will not have identical temperature histories, and that is expected.** While either charge still
holds free water its temperature is pinned at its own boiling point, and the two boiling points differ by
about **2 K** — C0 is essentially pure juice plus water, C carries 3.3 mol/kg of NH₃ (ΔT_b = K_b × m =
0.512 × 3.3 ≈ 1.7 K) plus the juices' dissolved solids. **A 2 K offset under evaporative buffering is not a
variable.** After dryness the residue temperature is set by absorbed power against losses, which is not
measurable here at all, and both runs then receive the same on-time. The honest statement for the paper is
that C0 is matched on charge volume, vessel, setting and duration — **not on composition** — so it controls
for the *presence of ammonia*, not for a temperature. Nothing more is claimed.

## 4. The four on-times — compute, then label, before you mix

Multiply the **measured** t_d by the four multiples and round to the nearest 5 s:

| Sample | Multiple | At a predicted t_d = 110 s |
|---|---|---|
| A | 1.87 × t_d | 3:25 (205 s) |
| B | 2.50 × t_d | 4:35 (275 s) |
| C | 3.12 × t_d | 5:45 (343 s) |
| D | 4.06 × t_d | 7:25 (447 s) |

**The right-hand column is the prediction for t_d = 110 s and nothing more.** The moment t_d is measured,
the computed seconds replace it: write the four numbers on the four tubes now, and work to those, not to
this table.

**Dry-hot time per rung at these numbers:** A 1:35 · B 2:45 · C 3:55 · D 5:40 — **14 minutes across the
series**, against 29 at the old setting.

All four are **past dryness** — 1.87 / 2.50 / 3.12 / 4.06 × the drying time — so the series varies the
**degree of charring**, not the presence of water. **C and D are dry well before their on-time by
design**: do not stop them early, and do not "rescue" them. D in particular is deliberately over-heated.

## 5. The mix for A, B, C and D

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

**Stock consumption:** the four charges draw 4 × 2.415 = **9.66 mL of the 12.5 mL** (77 %), and the
50.00 mL mix draws 10.06 mL because it carries 4 % margin. C0 draws none. Spare: 2.84 mL.

## 6. Heat, cool, and work up — the same for all five

**Charging:** 12.00 mL into the vessel, vessel centred in the oven, clear of the walls, **never covered**,
**one vessel at a time**.

**Heating A–D: continuous, exactly as C0.** Set 800 W, close the door, one stopwatch, watch through the
window. **No bursting, no stirring, no opening the door mid-run.** The following are the only reasons to
interrupt:

- **Foam reaches the vessel rim** → open, step back, let it fall, close, resume. Log it. If it climbs
  twice, stop the run.
- **Heavy smoke or a red glow** → stop the run at once.

**Cool:** out of the oven, **uncovered, on wood, about 10 min** — never cold water, never a cold steel
sink.

**Work up:**
1. Add **5.0 mL of water** to the vessel (cake ~0.5 mL, paper ~0.6 mL, 0.2 mL spare → 3.7 mL through).
   **Only after the 10-minute cool.**
2. Scrape the cake with the **silicone** spatula until the vessel is visibly clean of solid. **Never
   metal.**
3. Pour it all through **a quarter of a coffee filter, pre-wetted with 0.5 mL of water**, into a **mug**
   — not into the tube. Drain 3–5 min. **Never press or squeeze** the filter.
4. Draw **3.7 mL of grit-free filtrate** with the 5 mL syringe, **needle off**, from the top of the mug,
   leaving the last millimetre behind. **The syringe never takes slurry.** Expect about 3.9 mL in the mug.
5. Cap the labelled tube, into the fridge at 4 °C, dark. Write the volume delivered, the colour and the
   foam in the log.

**Wash the vessel between every run:** hot water, a drop of washing-up liquid and a brush, until it is
**visually clean** inside and out, then rinse twice and dry. A swill is not a wash — burnt sugar and
ammonia both survive it. **One vessel must never carry A, B and C in turn without being washed between
them**, or the residue of one rung is cooked into the next and the series no longer differs only in time.
**Check the vessel for a new crack after every run** before it is used again.

## 7. The order to work in

**Work the order, not a clock**, and write the real time on every tube and in the log as you go. The
durations are what each step actually takes; the heating steps stretch with the measured t_d.

| # | Step | How long |
|---|---|---|
| 1 | label five tubes (C0 · A · B · C · D, seconds blank), open the log, write the two boiling tests | 10 min |
| 2 | juice: 36.4 mL lemon + 3.6 mL onion → 40.0 mL mix | 20 min |
| 3 | **C0** made and started; watch for t_d; stop at 3.12 × t_d | 3.12 × t_d + 5 min |
| 4 | C0 cooled and worked up → fridge; **compute the four seconds and write them on the tubes** | 25 min |
| 5 | mix 50.00 mL for A–D | 10 min |
| 6 | **A**, then **B**, then **C**, then **D** — each: heat its on-time, cool 10 min, work up, wash the vessel | on-time + 30 min each |

At a t_d of 110 s the four rungs are about 26 min of oven on-time and close to two hours of handling. If
the evening is running past 04:00 after C, run **A, B and C only**, and log D as not run — three rungs
plus the time-matched C0–C pair is still a time series with its control.

## 8. Stop rules — no exceptions

- **C0 is not visibly dry by 3:00:** log `t_d > 180 s, not reached`, work C0 up anyway, and **do not start
  A–D tonight**. At 800 W that means the oven is delivering under 0.17 kW into this charge and the series
  would run to eleven minutes a rung. Re-plan on the findings, with a fresh C0.
- **Foam reaches the rim:** open, step back, let it fall, resume. If it climbs twice, stop, record it, and
  re-charge 12.00 mL in a clean vessel.
- **The residue smokes heavily or glows red:** stop that run at once, record the on-time it reached, and
  do not re-run it in that vessel. On D this may happen near its stop time — record it as the endpoint,
  not as a failure.
- **The vessel cracks or crazes:** abort, discard it, record the failed run. It is never reused, and the
  sample is discarded — **a charge that has touched fractured glass is never delivered**.
- **Never extend a run past its planned on-time because the residue looks dry.** C and D are supposed to
  be dry before their stop time; that planned overshoot is the experiment. Unplanned extra heating is
  not.
- **Never change the oven setting mid-series.** All five samples carry 800 W; a second setting is a second
  variable, and the series would no longer differ only in time.

## 9. Write in the log

Run ID · the charge as measured (juice mix, water, ammonia, make-up) **with the assay on the bottle** ·
whether the portion came from the 50.00 mL mix and when it was made · **which vessel, and whether it is
borosilicate or ceramic** · oven setting, **continuous**, and the two boiling tests that characterise the
oven · **t_d, and the planned versus the actual on-time** · colour and foam at the end · whether the
residue smoked · any door opening and why · dispersion volume added and volume delivered · whether the
filtrate was clear · the time into the fridge.
