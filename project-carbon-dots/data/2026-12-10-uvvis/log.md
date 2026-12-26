# Log — UV-Vis absorbance session, 10 December 2026

**Append-only.** Raw files exported from instrument and copied unmodified from TA Canvas distribution.

- **Instrument:** Thermo Scientific GENESYS 10S UV-Vis spectrophotometer (serial `2L9T304213`, firmware `4.006`)
- **Date / time:** 10 December 2026, 11:18:10–11:18:34 AM
- **Scan range:** 300–800 nm, 1 nm step (501 points)
- **Blank / cuvette:** deionised water blank, standard cuvette (TA lab session)
- **Operator / TA:** Müzeyyen Savaş (characterisation session 1)

## Files

| File | Timestamp | Planned sample | Notes |
|---|---|---|---|
| `co ref.csv` | 11:18:10 AM | C0 (93 s, no NH3) | Ammonia-free control |
| `d122.csv` | 11:18:16 AM | D (122 s) | Longest heating time |
| `c93.csv` | 11:18:22 AM | C (93 s) | Matched on-time pair with C0 |
| `mert b75.csv` | 11:18:28 AM | B (75 s) | See label-ambiguity note below |
| `mert a96.csv` | 11:18:34 AM | A (56 s) | Filename reads `a96` (likely misread of handwritten `56`); see note below |

## Label-ambiguity note

The shortest doped rung was synthesised at 56 s (`A`). In both the UV-Vis and PL exports, this file is named `a96`. In addition, the team noted after receiving the Canvas files that tubes `A` and `B` may have been swapped during transfer or measurement. Raw files are kept unmodified as exported; all analysis scripts report data under the exported labels and discuss the ambiguity explicitly.
