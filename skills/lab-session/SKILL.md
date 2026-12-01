---
name: lab-session
description: Book, prepare, run and record one characterisation session with the TA.
---

# Lab session

The brief allows at most two characterisation sessions. They are the scarcest resource in the
project, so each one is planned as a set of claims it has to settle.

## Before booking

Write down what each session must decide. If the parameter study is "heating time 2, 4, 6 min", the
session has to produce a spectrum per sample, plus a blank, plus the settings used. Pick the
techniques that answer the claim:

| Technique | What it settles | What it does not |
|---|---|---|
| UV-Vis absorbance | absorption spectrum, edge position, relative concentration | emission, size |
| PL (emission and excitation spectra) | emission peak, shift with excitation, relative intensity | absolute quantum yield without a standard |
| DLS | hydrodynamic diameter and polydispersity of the diluted colloid | the dry particle or the emitting core |
| XRD | phase and crystallite size, if the sample is a powder | optical properties |
| Photo under UV lamp | qualitative emission colour, nothing numeric | anything you can put in a table |

Then email the TA (Müzeyyen Savaş) with: course and project, group members, the samples and their
labels, the techniques, the time each needs, and two proposed slots in the week of Dec 7. Ask what
the instrument needs from you (volume, solvent, dilution, cuvette type).

## Before the session

- Label every sample: ID, precursor, conditions, synthesis date. Write the label on the tube, not
  only in the notebook.
- Bring a one-page table of what varied between samples, on paper.
- Bring the dilution plan: DLS and UV-Vis often need different concentrations from the stock.
- Carry a USB stick, and ask for the raw instrument files, not screenshots.
- Know the settings you want and why: wavelength range and step for UV-Vis and PL, excitation
  wavelength, slit or passband, integration time for PL, temperature and solvent viscosity for DLS.

## During the session

Record, in this order: instrument model, all settings, blank or background measurement, sample order,
dilutions, anything that looked wrong. Photograph the screen and the sample rack. Note the operator
and the time. If a sample scatters too much or is too dilute, that is a result, so write it down.

## After the session, the same day

1. Copy the raw files into `data/<YYYY-MM-DD>-<instrument>/` with the sample ID in the filename.
2. Write `data/<YYYY-MM-DD>-<instrument>/log.md`: what was run, settings, observations, failures,
   what is missing and what the next session would need.
3. Commit, with the claim deleted in the same push.
4. Update `experiment-plan.md` § Lab log.

## Pitfalls

- Fingerprints and bubbles in the cuvette: wipe it, check the blank, and say if it was redone.
- Solvent background not subtracted, so the edge moves.
- A dilution that changes the apparent peak, because scattering or inner filtering changed.
- A software size from DLS quoted as a measurement without naming the model and the distribution.
- Leaving the raw data on the instrument PC, so the only copy is a screenshot.

## Verify

The paper's figure or table can be regenerated from the files in `data/<date>-<instrument>/` alone.
If it cannot, the session is not recorded.
