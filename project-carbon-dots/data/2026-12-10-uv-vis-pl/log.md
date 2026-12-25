# Log — UV-Vis absorption and PL, 10 December 2026

**Append-only.** A wrong row is superseded by a later row, never edited. A failed run stays, marked
failed.

**Provenance of this file.** Written on 25 December 2026 from the returned instrument exports only.
Measurements by TA Müzeyyen Savaş; the exports were returned on 10 December 2026. Values the exports
do not contain are marked *not recorded* rather than reconstructed.

## Sample-to-file map

| run | on-time | UV-Vis file | PL column | note |
|---|---|---|---|---|
| C0 | 93 s | `co_ref.csv` | `co ref` | no-ammonia control |
| A | 56 s | `a56.csv` | `a96` | source export was named `mert a96.csv` by the TA; A was run at 56 s on-time, so the destination file is `a56.csv`; content is byte-identical to the source, including its header line, which still reads `mert a96.csv` |
| B | 75 s | `b75.csv` | `b75` | source `mert b75.csv` |
| C | 93 s | `c93.csv` | `c93` | |
| D | 122 s | `d122.csv` | `d122` | |

## UV-Vis — GENESYS 10S UV-Vis

- Instrument: GENESYS 10S UV-Vis, serial **2L9T304213** (header line of every export:
  `<file>,,User,10-Dec-26 11:18:xx AM,GENESYS 10S UV-Vis,2L9T304213,4.006`).
- Five CSVs, each 300–800 nm at 1 nm step: two header lines (`nm,A`) then 501 data rows (300 to 800
  inclusive, 503 lines total). Absorbance column is `A`.
- Header timestamps: `co_ref.csv` 11:18:10, `d122.csv` 11:18:16, `c93.csv` 11:18:22,
  `b75.csv` 11:18:28, `a56.csv` 11:18:34 (10-Dec-26).

## PL — Cary Eclipse

- Instrument: Cary Eclipse, serial **MY15320001** (parameter block in `mert.csv` and `mert.FBSW`;
  Scan Software Version 1.2(147)).
- Settings read off `mert.FBSW` and the parameter block inside `mert.csv`: scan mode Emission1,
  data mode Fluorescence, X mode Wavelength (nm), start 360.00 nm, stop 700.00 nm,
  Ex. Wavelength 350.00 nm, Ex. Slit 5 nm, Em. Slit 5 nm, scan rate 600.00 nm/min,
  data interval 1.0000 nm, averaging time 0.1000 s, excitation filter Auto, emission filter Auto,
  PMT voltage Medium, corrected spectra OFF. Method `Default`, date/time stamp
  10-Dec-26 11:06:41 AM (method modifications at 11:06:55: emission wavelength 400.00 → 360.00,
  stop wavelength 600.00 → 700.00, emission filter Open → Auto).
- Five collection times in `mert.FBSW`: 11:10:26 (`a96`), 11:11:33 (`b75`), 11:13:11 (`c93`),
  11:14:29 (`d122`), 11:16:20 (`co ref`). Operator name field is blank.
- `mert.csv`: row 1 `Wavelength (nm),Intensity (a.u.),Z Axis,`; row 2
  `,a96,b75,c93,d122,co ref`; row 3 `,1,2,3,4,5`; 341 data rows from 360 to 700 nm on the exported
  instrument wavelength axis (not an exact 1.00 nm grid: e.g. 360, 361.070007324219, 362, …). The
  rest of the file is the per-scan parameter block; it names the fifth block `co ref`.
- **PL column order:** `a96`, `b75`, `c93`, `d122`, `co ref`.

## Visible-range blank

The visible-range blank is the reference **`co ref`** — the no-ammonia control C0 (93 s). No solvent
blank was measured: the exports show only these five columns (`co ref`, and the four samples), so no
solvent-blank subtraction exists or is implied.

## What was not recorded

- room temperature — *not recorded*
- cuvette path length — *not recorded*
- dilution — *not recorded*
- solvent blank — **not measured** (only the five columns above exist)
- operator name — *not recorded* (the Operator / Operator Name fields are blank in the PL exports)
