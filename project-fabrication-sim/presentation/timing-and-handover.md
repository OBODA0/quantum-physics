# Timing and handover

Deck: `presentation/deck.pptx`, 14 slides, 16:9 (13.333 × 7.5 in).

Slot: 15:00. Content: 12:00. Buffer: 3:00.

Speaker split: [Speaker 1] takes slides 1 to 7, [Speaker 2] takes slides 8 to 14, 6:00 each. The split is contiguous, and the handover lands after the oxidation results and before the thermal-budget slide.

| # | Slide | Speaker | Time | Running total |
|:---:|:---|:---|:---:|:---:|
| 1 | Title | [Speaker 1] | 0:20 | 0:20 |
| 2 | Why simulate oxidation & diffusion together? (`fabsim`) | [Speaker 1] | 0:40 | 1:00 |
| 3 | Theory I: Deal–Grove oxidation & Si consumption | [Speaker 1] | 0:55 | 1:55 |
| 4 | Theory II: two-step dopant diffusion & thermal budget | [Speaker 1] | 0:55 | 2:50 |
| 5 | Study design: six parameter families (Set A + $x_i$) | [Speaker 1] | 0:35 | 3:25 |
| 6 | Tool architecture: kernels, CLI, tabbed GUI & CI | [Speaker 1] | 0:55 | 4:20 |
| 7 | Results I: thermal oxidation kinetics (Fig. 1) | [Speaker 1] | 1:40 | 6:00 |
| Handover | After slide 7, before slide 8 | [Speaker 1] to [Speaker 2] | 0:00 | 6:00 |
| 8 | Results II: cumulative thermal budget $(Dt)_{\text{eff}}$ | [Speaker 2] | 1:00 | 7:00 |
| 9 | Results III: two-step diffusion profiles (Fig. 2) | [Speaker 2] | 1:10 | 8:10 |
| 10 | Results IV: junction depth vs. $C_B$ (Fig. 3) | [Speaker 2] | 1:05 | 9:15 |
| 11 | Results V: six-parameter sensitivity overview | [Speaker 2] | 0:55 | 10:10 |
| 12 | Verification: Deck 05 boron arithmetic & Table II | [Speaker 2] | 1:05 | 11:15 |
| 13 | Conclusions, scope & limitations | [Speaker 2] | 0:30 | 11:45 |
| 14 | References & Q&A | [Speaker 2] | 0:15 | 12:00 |
| | **Content total** | | **12:00** | |
| | **Buffer** | | **3:00** | |
| | **Slot total** | | **15:00** | |

The slide times sum to 12:00. [Speaker 1] holds 6:00 on slides 1 to 7. [Speaker 2] holds 6:00 on slides 8 to 14.

## Scripted handover

Spoken at the end of slide 7, before slide 8:

> [Speaker 1] hands over to [Speaker 2] after the oxidation results

The same line closes the speaker notes of slide 7.

## Speaker notes

Every slide carries speaker notes opening with the speaker and allotted time (e.g. `Speaker 1, 0:20.`). Presenter names stay as [Speaker 1] and [Speaker 2] until rehearsal assigns them.
