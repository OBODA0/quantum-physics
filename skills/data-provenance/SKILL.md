---
name: data-provenance
description: Keep every number in the paper attached to the instrument file and the script that made it.
---

# Data provenance

The chain is: instrument file -> processing script -> figure or table -> sentence. Every hop is
committed, so a reader can walk the chain backwards from a sentence to a raw file.

## Naming

```
data/2026-12-09-uvvis/          one session, one folder
  S1-2min.csv                   sample ID and condition in the filename
  blank.csv
  log.md                        what was run, settings, observations, failures
figures/make_uvvis.py           reads data/, writes figures/uvvis_series.png
paper/tables/uvvis_peaks.tex    generated; carries "% source: data/2026-12-09-uvvis"
```

## Rules

- A number enters the paper only from a committed table or a sentence backed by one, never typed
  from a spreadsheet by hand.
- The script that produced a table writes the file, and the file carries a `% source:` line naming
  its inputs. The gate checks this.
- Measured, inferred and literature values are labelled in the text, and the label survives editing.
- Uncertainty comes from repeats or from the instrument's resolution; say which.
- Significant figures come from the resolution, not from the calculator.
- A fitted quantity names the model and its inputs: "DLS, cumulant fit" is not the same claim as
  "DLS, size distribution by intensity".
- Raw files are append-only. A reprocessed file goes to a new name, with the script that made it.
- A failed run stays in `data/` with its `log.md` entry marked failed.

## Pitfalls

- A number copied from an email or a chat message, with no file behind it.
- A figure regenerated after the text was written, so the text quotes the old peak.
- An average of two samples that were not the same condition.
- Units changed in the caption and not in the axis.

## Verify

Delete the generated figure or table and run its script: the same file comes back, from the same
inputs. If the script cannot do that on a clean checkout, the provenance is broken.
