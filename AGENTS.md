# AGENTS.md

Read this file first, then `skills/README.md`. The rules live here; the procedures live in
`skills/<name>/SKILL.md` and are read before they are followed, not improvised. If a rule needs more
than two lines, it belongs in a skill.

Two students share this repository and each of them may run an agent at the same time. The rules
exist so two agents never edit the same file, and so nothing invented reaches a graded document.

## The project

EE4005 Nano- and Micro-Scale System Design, Fall 2026. **Project I: carbon dots.**

Synthesise carbon dots from household materials, change one or more synthesis parameters, characterise
the product, and report the result as a short paper: RSC LaTeX template, at most three pages for the
main article, plus a supporting-information document with no page limit.

| Step | What | Weight | Deadline |
|---|---|---|---|
| 1 | Literature survey, experiment design, discussion with Asst. Prof. Talha Erdem | 3/20 | week of Nov 30 |
| 2 | Synthesis and characterisation with TA Müzeyyen Savaş, at most two sessions | 7/20 | week of Dec 7 |
| 3 | Paper: title, abstract (max 50 words), introduction, experimental methods, results and discussion, conclusions, references | 10/20 | end of week of Dec 21 |

Team: Mohamed Oboda (2111011090), Mert Solmaz (2311011039). Two members, no third. One member
attends each meeting.

**Where things live.**

```
AGENTS.md                    the rules (this file)
CLAUDE.md                    one line, imports this file
skills/                      the team's procedures, one folder per skill
claims/                      one file per open claim, the write lock
docs/agents/tracker.md       how the GitHub issues work: map, tickets, blocking, claims
project-carbon-dots/
  README.md                  folder map
  VERIFICATION.md            what was run, what it proves, what is not verified
  experiment-plan.md         the plan of record: precursor, method, varied parameter, technique
  literature/notes.md        survey notes, one section per source
  literature/AUDIT.md        every reference and how it was verified
  data/<date>-<instrument>/  raw files, photos, log.md for one session
  figures/make_*.py          figure scripts; the PNGs are generated, never hand-edited
  paper/main.tex             the article (RSC template), references.bib, exported PDF
  tools/check_paper.py       the gate
assignments/                 the finished simulator assignments
```

`assignments/` is a different kind of work: per-assignment venvs, Python simulators, reportlab PDF
builders, generated appendices. It is finished. Do not extend it for Project I, do not move its files,
and do not copy its report style into the paper.

Read-only context on Alfred (the MAIN vault): `~/MAIN/02-UNI/Sem_11/EE4005 Nano-and Micro-Scale
System Design/`. The brief is `unfiled/EE 4005 Project I.pdf`. The quantum half of the talk is
`Study/Quantum/W8 Project I - quantum talk track.md`.

## Live state

Do not snapshot status in this file; a dated snapshot goes stale. Read it where it lives: the open
wayfinder maps (`gh issue list --label work:map --state open`) and `docs/agents/tracker.md` for
the work and its decisions; `project-carbon-dots/experiment-plan.md` (plan of record and
§ Questions) and `project-carbon-dots/VERIFICATION.md` (what was run, what it proves) for Project I;
and Canvas course 741, assignments tab, for deadlines and graded briefs (the assignment's note is the
brief).

## Non-negotiables

- **Never invent a reference.** A reference ships only when it resolves, was read at least to its
  abstract, is cited where it does the work, and has a row in `literature/AUDIT.md`. One fabricated
  citation is worse than a missing one.
- **Never write a number you did not measure or compute.** Every number in `paper/` traces to a file
  under `data/` or to a committed script. If you cannot name the instrument or the script, drop the
  number.
- **Skills, notes and this file are procedure, not sources.** Never cite them, and never let a claim
  in them reach the paper uncited.
- **Raw data is append-only.** Never edit an instrument export, never delete a run, never interpolate
  across a gap. A bad run stays, marked failed in its `log.md`.
- **One writer per file.** Claim it (see Claims) and touch only what the claim names.
- **One purpose per change.** A diff that fixes two unrelated things is two changes.
- **Say what you could not verify.** An unverified statement in the paper or the PR is a defect.
- **Every issue, PR and map names its effort.** Exactly one `effort:<slug>` label, set when the item
  is created — never inferred later, never left to the project view to guess. A new effort gets its
  `effort:<slug>` label in the same pass that creates its map. The live list is
  `gh label list --search 'effort:'` (map conventions in `docs/agents/tracker.md`), not a list copied
  into this file. An untagged item is invisible in those views, which is how work gets lost.
  `tools/check_tracker_tags.py` and the `tracker labels` workflow enforce the label, so a pull
  request that arrives without one fails rather than drifts.
- **Assignment work is graded work.** `assignments/**` lands through a branch `<initials>/<slug>` and
  a PR, with a claim — never straight to `main`, whatever the size. Starting one has its own
  procedure: `skills/assignment-intake/SKILL.md`.
- **Graded work is reviewed before merge.** A human or a fresh agent given only the diff posts its
  verdict at the head sha (`REVIEW: pass|block <sha>`; `@gitreviewer` is the usual reviewer); the
  author merges only after a pass at that sha.
- **Never guess a decision.** Write the question in `experiment-plan.md` § Questions, say what is
  blocked, and move to another task.
- **English only.** `README.md`, `AGENTS.md`, `skills/`, `literature/` and every submission are
  written once, in English.
- **Do not fabricate a lab session.** If a measurement was not taken, the paper says so.
- **Human-read prose is unslopped.** Report sections, deck slides, README and paper prose run through
  `skills/unslop/SKILL.md` before they ship; machine-flavoured prose is a defect.
- **Orchestrators guard their context.** Any session that fans out sub-work — the main session or a
  worker — reads `skills/guard-the-context-window/SKILL.md` before dispatching: size phases, route bulk
  into workers, keep summaries in the main thread, never raw payloads.

## The loop

1. `git pull`. Read `experiment-plan.md`; it is the plan of record, and the brief is its source.
2. Claim the file or the section you will write (see Claims).
3. Work in small commits. Build the number, then the figure, then the sentence.
4. Run the gate (see Gates) before you say anything is done.
5. Update `VERIFICATION.md` and, if a decision changed, `experiment-plan.md`.
6. Push. Delete the claim in the push that finishes the work.

## Starting a new assignment

Follow `skills/assignment-intake/SKILL.md`. In one line: the brief of record is the Canvas course 741
assignment record and its description note (assignments tab); if the item is not posted, the
whiteboard or class note is the requirement statement and the absence is recorded. Scaffold
`assignments/<NN>-<slug>/` (README, TASK, docs source, pyproject), open the effort's map,
its `effort:<slug>` label and its Projects board (`docs/agents/tracker.md`), claim the files, and land the brief verbatim in
`docs/brief_intake.md` before solving. Assignment work is graded: branch `<initials>/<slug>` and a
PR, never straight to `main`.

## Claims

The lock is a file, `claims/<initials>-<slug>.md`, committed straight to `main`:

```
- task:   Results: PL peak shift versus heating time
- owner:  Oboda (started 2026-12-02 00:20)
- files:  paper/main.tex § Results and discussion, figures/make_pl.py
- release: deleted by the commit that finishes it
```

Push it; git's non-fast-forward rejection is what makes it a lock. If your push is refused, someone
claimed first: pull, pick another file, never force-push.

Claim sections, not whole files, when the sections are disjoint; `paper/main.tex` is the usual case.
If a file you need appears in someone else's claim, ask, do not edit around them.

## Branches and review

- **Everything lands through a branch `<initials>/<slug>` and a PR.** Documentation, tools, this file,
  scaffolding — one PR, one purpose. Direct commits to `main` are the exception and the only one is
  `claims/*.md`: the claim is the lock, and a lock that arrives through review is not a lock.
- The PR body: what changed, the gate output, every number added and where it came from, what is
  unverified. Template in `skills/pr/SKILL.md`.
- A PR names the issue it finishes: the body opens with `Closes #<n>`, one issue per PR. A graded
  change with no issue behind it is a task with no record, and is sent back at review.
- The author merges only after a review verdict at the head sha from a human or a fresh agent given
  only the diff (see Non-negotiables); its findings are fixed in the same PR or argued in the thread.

## Doors

One-way: a human reads it before merge.

| Path | Why |
|---|---|
| `data/**` | a session cannot be repeated in the same week; a deleted row is gone |
| `literature/AUDIT.md`, `paper/references.bib` | one fabricated citation is worse than a missing one |
| `paper/main.tex`, `paper/*.pdf` at submission time | it is the graded record |
| `AGENTS.md`, `skills/**`, `claims/README.md` | the rulebook |

Two-way: everything else.

## Gates

Run the gate in `skills/verify/SKILL.md` (`python3 project-carbon-dots/tools/check_paper.py`; tracker
labels: `python3 tools/check_tracker_tags.py`). The checks and what each cannot prove live there.
The gate cannot check the page count, because there is no TeX here: compile on Overleaf after the
last change, record the page count and Overleaf URL in `VERIFICATION.md`, and download the PDF into
`paper/`.

## Numbers and data

Follow `skills/data-provenance/SKILL.md`: the chain is instrument file -> processing script ->
figure or table -> sentence, and the Non-negotiables above are not waived by it.

## References

Follow `skills/literature-survey/SKILL.md`: a reference exists only when it resolves, was read at
least to its abstract, is cited where it does the work, and has a row in `literature/AUDIT.md` with
the date and service that resolved it. Never cite a source you saw only inside another source; cite
the primary standard, datasheet or paper.

## The quantum half

Project I is a synthesis project, but the course's quantum half asks one thing of the report: tie the
measurement to a mechanism. State one mechanism (size confinement, surface energy, or defect
emission), say which instrument produced each number, and separate measured from inferred out loud. A
PL peak is an emission energy, not the band gap. A radius from the Brus equation is an estimate, never
a measurement.

## Skills

| Situation | Skill |
|---|---|
| Before you report anything as done | `skills/verify/SKILL.md` |
| Choosing a precursor, method or varied parameter | `skills/literature-survey/SKILL.md` |
| A reference may enter the paper | `skills/literature-survey/SKILL.md` |
| Booking, preparing or recording a session with the TA | `skills/lab-session/SKILL.md` |
| Turning instrument files into numbers, figures, tables | `skills/data-provenance/SKILL.md` |
| Writing, building or restructuring the paper | `skills/paper-rsc/SKILL.md` |
| Writing a PR body | `skills/pr/SKILL.md` |
| A diff that grew a second purpose | `skills/change-scope/SKILL.md` |
| A file someone else may be editing | `skills/live-document-edit/SKILL.md` |
| A check or a measurement you have never seen fail | `skills/verify-can-fail/SKILL.md` |
| Reporting a number | `skills/principle-explain-the-number/SKILL.md` |
| Deciding when to check in with the human | `skills/checkpoints/SKILL.md` |
| Ending a session mid-thought | `skills/handoff/SKILL.md` |
| Choosing a topic, scope or design, and the terms it settles | `skills/grill-with-docs/SKILL.md` (with `skills/domain-modeling/SKILL.md`) |
| A fact that lives outside this repo | `skills/research/SKILL.md` |
| Starting a new assignment (brief, folder, map, claim) | `skills/assignment-intake/SKILL.md` |
| Structuring and tracking an assignment or project, from its opening map to its closed record | `skills/wayfinder/SKILL.md` + `docs/agents/tracker.md` |
| Anything a human reads — report, deck, README, paper: cut AI tells before it ships | `skills/unslop/SKILL.md` |
| Orchestrating: keep your context lean while routing bulk into workers | `skills/guard-the-context-window/SKILL.md` |

A skill is added only when a task has already repeated without it.

## When blocked

Stop. Write the question in `experiment-plan.md` § Questions, say what you tried and what you need,
and move to another task. Do not guess, do not widen the scope, do not "fix it while you are there".
