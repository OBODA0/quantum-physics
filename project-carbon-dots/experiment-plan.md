# Experiment plan (Project I)

Status: **draft for the make-up meeting with Asst. Prof. Talha Erdem. The precursor is not decided.**
Nothing here is measured. Citations are the audited sources in `literature/AUDIT.md`; keys match
`paper/references.bib`.

## Precursor (open)

The screening ticket decides this. Until it closes, every protocol below is written for **the chosen
precursor**, and the numbers in the "why" section are evidence for the candidates, not a decision.

| Candidate | Evidence | Status |
|---|---|---|
| Green tea leaves | microwave pyrolysis in water, ~2 nm, quantum yield ~45 %, excitation-dependent (10.1002/cnma.202500140, abstract read; not yet in the bib) | leading, thin literature, conditions still unread |
| Lemon juice | microwave carbonisation of lemon and onion juice, quantum yield 23.6 %, mean size 6.15 nm [montefilho2019lemon]; hydrothermal lemon at 14.9-24.9 % depending on temperature [he2018lemon] | fallback, best documented |
| Milk | microwave cooking gives fluorescent dots, but the reported details are paywalled | screened only, no usable number |

## Question

Does microwave heating time change the optical properties of carbon dots made from the chosen
household precursor, and is the change consistent with a surface-state picture rather than with size
confinement?

Second question, only if the first is answered: does the emission survive dilution, i.e. is the
observed colour a property of the particles rather than of concentration?

## Why this route

- **A household precursor**, because the brief says so, and both candidates have a documented
  microwave route: lemon at 23.6 % quantum yield and 6.15 nm mean size [montefilho2019lemon], green
  tea leaves at ~45 % and ~2 nm. Lemon has the thicker literature; green tea the stronger numbers.
- **Lemon juice**, if the screening picks it, also has hydrothermal particles of about 3 nm whose
  emission is attributed to oxygen-containing surface groups [he2018lemon].
- **Microwave** needs no autoclave: minutes instead of hours, a domestic appliance, one vessel. The
  same route is reported for coffee grounds at 5-10 min with a 455 nm emission [nazar2024coffee].
- **Heating time** is the cheapest variable that should move the product monotonically, and reaction
  time is reported to control the optical properties of citric-acid dots [ren2020citric].
- **One parameter only.** The brief allows more, but one clean series with a control is what a
  three-page paper can defend.

## Design

| Sample | Heating time (800 W) | Everything else |
|---|---|---|
| S0 | 0 min (unheated control) | same juice, same work-up, no heating |
| S1 | 2 min | |
| S2 | 4 min | |
| S3 | 6 min | |
| S4 | 8 min | |

Fixed, and recorded in the log:

- 20.0 mL lemon juice, pressed and filtered through a paper coffee filter, same batch of lemons.
- 100 mL borosilicate beaker, covered with a watch glass left ajar so steam escapes; heated in 2-min
  bursts with a 1-min pause, stirred once between bursts.
- Cooled to room temperature, 10 min; diluted 1:10 with deionised water; filtered through a 0.22 um
  syringe filter.
- Stored in amber vials at 4 C, measured within 48 h.
- Two independent batches if the week allows. If only one, the paper says n = 1 and does not claim a
  trend beyond what one series can support.

Assumption to check on the appliance: the microwave is 800 W. If the label says otherwise, the power
is recorded and the bursts adjusted, and the plan says what was actually used.

## Measurement

Session 1 (TA, week of Dec 7), all five samples:

- UV-Vis absorbance, 250-700 nm, 1 nm step, 1 cm quartz cuvette, deionised-water blank.
- PL emission, 380-700 nm, excitation at 350 nm; slit and integration time recorded.
- PL excitation scan, 300-420 nm, at the emission maximum of S2.
- Photograph of all five vials under a 365 nm lamp, same exposure, same distance.

Session 2, only if granted and only if it changes the paper:

- DLS of S2 and S4, to compare the hydrodynamic diameter with the optical change.
- XRD only if a dried powder is available; a liquid sample cannot be measured.

## Analysis

- Peak position, FWHM and integrated intensity from the raw files by a committed script.
- Intensity normalised by the absorbance at the excitation wavelength, because a brighter sample may
  only be a more concentrated one.
- Plots: spectra overlay, peak position against time, normalised intensity against time.
- A shift in peak position with time supports a change in the emitting state. A change in intensity
  alone, with a fixed peak, is a change in yield, and is reported as such.

Hypothesis, stated so it can fail: the emission red-shifts and its intensity changes non-monotonically
with heating time, and the excitation dependence stays broad, consistent with surface states
[ding2020surface, dhenadhayalan2016states]. If the emission is instead an excitation-independent
narrow band, the emitting species may be a molecular fluorophore rather than a particle
[gurel2026fluorophores], and the paper says so rather than forcing the surface-state story.

## Safety

Hot liquid, steam, and a vessel that can superheat. Never a sealed container. Heat in bursts behind a
closed microwave door, use heat-resistant gloves, vent the beaker away from the face, and label every
vial before it is hot.

## Timeline

| When | What |
|---|---|
| Dec 2 | this plan, the email to the instructor, the make-up slot |
| Dec 3-6 | finish the survey; buy lemons, filters, vials, 365 nm lamp; trial run with water |
| Dec 7-11 | synthesis of both batches; TA session 1; second session if granted |
| Dec 12-18 | analysis, figures, paper draft, internal review |
| Dec 19-21 | final compile on Overleaf, gate, submit the PDF |

## Questions for the instructor

1. Is lemon juice and a domestic microwave acceptable as "items you can find at home", or do you
   expect a laboratory route?
2. Is one varied parameter, heating time with an unheated control, enough, or should the precursor
   concentration be varied too?
3. Which techniques will the TA support inside two sessions: UV-Vis, PL, DLS? Is XRD possible on a
   dried powder?
4. Do you expect a quantum yield value, or is relative intensity normalised to absorbance enough?
5. What safety documentation do you want for a synthesis done at home?

## Decisions log

| Date | Decision | Why | Source |
|---|---|---|---|
| 2026-12-02 | lemon juice as precursor | household, documented in both a hydrothermal and a microwave route | he2018lemon, montefilho2019lemon |
| 2026-12-02 | microwave, not hydrothermal | no autoclave, minutes not hours | montefilho2019lemon, nazar2024coffee |
| 2026-12-02 | heating time as the varied parameter | cheap, documented to control the optical properties | ren2020citric |
| 2026-12-02 | surface states as the mechanism to test | lemon-derived emission is attributed to oxygen-containing surface groups | he2018lemon, ding2020surface |

## Lab log

| Date | Sample | Conditions | Observations |
|---|---|---|---|
| | | | |
