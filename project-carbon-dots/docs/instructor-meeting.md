# Instructor make-up meeting: one page

**Held 2026-12-02. Outcome at the end of this page; the email draft and the question list below are
kept for the record only.**

Slot missed: 2026-12-01 09:50, five minutes, one member per group. This page is what to send and
what to say when the make-up is granted. It is not a script to read aloud; it is the order of the
answers so the five minutes carry the design.

## Email to request the slot

To: Asst. Prof. Talha Erdem. Subject: `EE4005 Project I - group <N> - make-up appointment request`

> Dear Prof. Erdem,
>
> We are the Project I group of <names> (EE4005). We missed yesterday's five-minute slot and we are
> sorry for it. We have the design ready and would like to use the make-up to check it with you
> before we synthesise.
>
> In short: carbon dots from filtered lemon juice, one-step microwave heating at 800 W, heating time
> varied at 0, 2, 4, 6 and 8 minutes with an unheated control; UV-Vis and photoluminescence as the
> main characterisation, DLS if the TA can support it.
>
> Could we take five minutes on <two specific days and times>? We can come to your office.
>
> Best regards,
> <names>, <student numbers>
>
> Attachment: `experiment-plan.md`, one page.

Send it the same day, with the two slots named. A request without proposed times costs a round trip.

## The five minutes

| Time | Say |
|---|---|
| 0:00-0:30 | What we make and why: carbon dots from lemon juice, because it is a household precursor with a documented microwave route, and we vary one thing, heating time. |
| 0:30-2:30 | The design table: five samples, 0-8 min, everything else fixed. How the synthesis is done: 20 mL filtered juice, 100 mL beaker, ajar lid, 2-min bursts, then dilution and 0.22 um filtration. |
| 2:30-3:30 | What we measure: UV-Vis and PL for every sample, excitation scan on the middle sample, a 365 nm photo. Second session only for DLS if it changes the paper. |
| 3:30-4:00 | The claim we expect to test: peak position and intensity against time, and whether the emission behaves like surface states. Say that either outcome is reportable. |
| 4:00-5:00 | The five questions below, and the two we most need answered: is this route acceptable, and which techniques the TA will support. |

## Answers to have ready

- **Why lemon?** It is in the household, and both a hydrothermal and a microwave synthesis are
  reported for it; the microwave route reports a 23.6 % quantum yield and a 6 nm particle.
- **Why one parameter?** A three-page paper can defend one clean series with a control. A second
  parameter would double the samples and the sessions.
- **Why not quantum yield?** It needs a standard and matched absorbances; if he wants it, it is the
  relative method against quinine sulfate, and we would ask the TA whether the spectrofluorimeter
  can do it.
- **What if nothing changes with time?** That is a result: the parameter does not control the
  optical properties in this window, and the paper reports it with the spectra.
- **What if the emission is molecular, not particulate?** We test it: an excitation-independent
  narrow band would point to molecular fluorophores, and the paper would say so. The dilution series
  and the filtration step are there for the same reason.
- **Safety?** No sealed vessel, ajar lid, 2-min bursts, gloves, labelled vials, synthesis at home
  with the kitchen ventilated.

## The five questions, in the order to ask

1. Is lemon juice plus a domestic microwave acceptable as "items you can find at home"?
2. Is one varied parameter enough, or do you want precursor concentration varied as well?
3. Which techniques will the TA support in two sessions: UV-Vis, PL, DLS? Is XRD possible from a
   dried powder?
4. Do you expect a quantum yield, or is relative intensity normalised to absorbance enough?
5. What safety documentation do you want for a synthesis done at home?

## After the meeting

Write what he decided into `experiment-plan.md` § Decisions log and § Questions, delete the questions
he answered, and change the status line from "draft for the make-up meeting" to the date agreed.
If he changes the design, the plan changes before any lemon is bought.


## Outcome, 2026-12-02

Present: both members and the instructor.

- **Route agreed:** lemon + onion juice + 25 % ammonia, one step in a domestic microwave, after
  Monte-Filho 2019 (`10.1016/j.jpha.2019.02.003`). Lemon juice alone was dropped: too dim to carry a
  three-page paper.
- **Household reading:** the precursor and the synthesis are household items; the isolation and the
  measurement happen in the TA lab. This is the reading the paper will state.
- **Dialysis is skipped**, by decision. The plan records what that costs: the quantum yield will be
  crude and undialysed, and the paper will say so next to the published 23.6 %.
- **Varied parameter:** heating time, 4 / 6 / 8 minutes, plus a no-ammonia control batch.
  *Superseded 2026-12-08:* with the oven measured at 800 W output, those times are only 37-55-74 % of
  the published energy dose; the ladder as run is 7 / 11 / 15 min on-time (`synthesis/synthesis-day-plan.md` §4a).

Open, still to confirm at the TA booking: the oven's rated power, the centrifuge, the filters, and
which techniques the two sessions cover.
