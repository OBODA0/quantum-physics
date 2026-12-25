# Log — DLS sizing, 12 December 2026

**Append-only.** A wrong row is superseded by a later row, never edited. A failed run stays, marked
failed.

**Provenance of this file.** Written on 25 December 2026. Instrument, sample names in the reports,
record numbers, settings and all measured values are read from the nine PDF reports in this folder.
The sample labels B / C / D correspond to on-times 75 / 93 / 122 s from the project record
(`project-carbon-dots/experiment-plan.md:233`, `project-carbon-dots/data/2026-12-08-synthesis/log.md`),
not from the PDFs, which name the samples only `b75`, `c93`, `d122`. Values not present in the PDFs
are marked *not recorded*. The PDFs print decimal commas; the values below are the same numbers
written with decimal points.

## Session

- Instrument: Malvern Zetasizer (reports: Malvern Panalytical, Zetasizer Ver. 8.02,
  Serial Number MAL1075092; Size Distribution Report v2.2).
- Measurement date: **12 December 2026** (measurement date line reads 12 Aralık 2026 Cumartesi).
  Report-footer timestamps, `-1` / `-2` / `-3` report: b75 14:07:22 / 14:07:25 / 14:07:28,
  c93 14:16:08 / 14:16:11 / 14:16:14, d122 14:24:29 / 14:24:33 / 14:24:36.
- Dispersant Name: **Water**; dispersant RI 1.330, viscosity 0.8872 cP. System
  Temperature (°C): **25.0**; material RI 1.70, material absorption 0.010; cell Disposable sizing
  cuvette; duration used 70 s; attenuator 7.
- File name in every report: **`Talha Erdem.dts`**; SOP name `Cdot msü.sop`.

## Files, records and replicates

Nine PDFs, three per sample: `*-1.pdf` is Size Distribution Report by Intensity, `*-2.pdf` by Number,
`*-3.pdf` by Volume. The three PDFs of one sample are three analysis passes on **one measurement**
(n = 1 per sample): record number, Z-average, PdI, intercept, count rate and measurement position are
identical across the three passes.

| sample | report Sample Name | Record Number | Z-average (d.nm) | PdI | Count Rate (kcps) | Intercept | Measurement Position (mm) |
|---|---|---|---|---|---|---|---|
| B = b75 | b75 CDot 1 | 645 | 2261 | 0.645 | 207.7 | 0.868 | 4.65 |
| C = c93 | c93 CDot 2 | 648 | 1892 | 0.137 | 214.2 | 0.902 | 1.05 |
| D = d122 | d122 CDot 2 | 650 | 1427 | 0.112 | 192.9 | 0.908 | 4.65 |

**Record numbers.** The archived PDFs carry Record Numbers 645 (b75), 648 (c93) and 650 (d122). The
report footers also name a sibling record per sample — `Record 645: b75 CDot 1` / `Record 646: b75
CDot 2`, `Record 647: c93 CDot 1` / `Record 648: c93 CDot 2`, `Record 649: d122 CDot 1` / `Record 650:
d122 CDot 2` — so the source `.dts` file holds a second record per sample (646, 647, 649) that is not
among these nine PDFs. Only one measurement per sample (n = 1) is archived here.

## Size peaks

From the three analysis reports (peak size in d.nm, % of the distribution):

| sample | by Intensity | by Number | by Volume |
|---|---|---|---|
| b75 | 981.8 nm, 84.5 % + 5457 nm, 15.5 % | 887.9 nm, 99.5 % + 5487 nm, 0.5 % | 935.7 nm, 45.4 % + 5520 nm, 54.6 % |
| c93 | 1980 nm, 100.0 % | 1746 nm, 100.0 % | 2132 nm, 100.0 % |
| d122 | 1558 nm, 100.0 % | 1497 nm, 100.0 % | 1581 nm, 100.0 % |

Intensity-report St Dev: b75 peaks 145.7 and 259.4 nm; c93 490.2 nm; d122 211.1 nm.

## Caveats

- **Measurement position confound.** b75 and d122 were measured at position 4.65 mm; c93 at
  1.05 mm. The cell position differs for c93, so any comparison of c93 against b75 and d122 carries
  that confound. Why the position differed is *not recorded* in the exports.
- **Not measured:** A (`a56`) and the control (C0) were **not measured** by DLS. Only b75, c93 and
  d122 are present.
- **Not recorded:** dilution, sample preparation, and replicate measurements (n = 1 per sample in
  these exports).
