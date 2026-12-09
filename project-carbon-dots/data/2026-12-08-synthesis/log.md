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

## A · B · C · D — not yet run

Charges and on-times are on the bench card, `project-carbon-dots/experiment-steps.md`. Run order
**C, A, B, D**. Four tubes remain and there is no spare.

| run | on-time | status |
|---|---|---|
| C | 93 s | not run |
| A | 56 s | not run |
| B | 75 s | not run |
| D | 122 s | not run |

Each row is added when the run finishes, with the `t_d` read on that tube, the actual on-time
delivered to the second, the colour, the foam, the water added, the volume recovered and the fridge
time.
