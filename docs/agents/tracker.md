# The tracker

GitHub Issues on `OBODA0/quantum-physics`. Every piece of work starts as a ticket here, and the
authority for how a ticket is shaped is `skills/wayfinder/SKILL.md`.

`gh` is authenticated as OBODA0 on the outpost and on Alfred. All commands below take
`--repo OBODA0/quantum-physics`; it is omitted here only for width.

## The map

One open issue labelled `wayfinder:map`, titled `Map: ...`. It carries the destination, the notes,
the decisions made, the fog, and what is out of scope. There is one map per effort:

```bash
gh issue list --label wayfinder:map --state open
```

## Tickets

A ticket is a child issue of the map, or of a phase issue that is itself a child of the map. Every
ticket carries exactly one `wayfinder:<type>` label: `research`, `prototype`, `grilling` or `task`,
and exactly one `effort:` label (next section). Nothing else. No triage labels.

## The effort tag

Efforts share this repository and more than one may be worked at the same time, by different people
and different agents. Every map, phase and ticket carries **exactly one** `effort:` label, set when
the map is charted, so different efforts never read as one queue.

- One effort label per issue, never two. A ticket carries the label of the map it hangs under.
- A new effort gets its label in the same pass that creates its map:
  `gh label create effort:<slug> --description "<effort>" --color <hex>`.
- The authoritative list is the GitHub labels themselves, never a table in a file:
  `gh label list --search 'effort:'`. Each effort's map is the open issue labelled `wayfinder:map`
  and that `effort:<slug>`: `gh issue list --state open --label wayfinder:map`.
- Filter before you work, and never read the whole list as your own backlog:
  `gh issue list --state open --label effort:<slug>`.
- The board repeats the tag on every item and every card, so a card and its issue match by tag
  alone. The board is still not a source of truth.

A **phase** issue is a container, labelled `wayfinder:phase` and its effort's label. It is never
worked as a ticket; its children are. Phases exist so a long effort reads as four or five groups in the GitHub UI.

## The shape of a map

Four levels, each a native GitHub sub-issue of the one above it, so the same tree reads in the issue
list, on the project board and in a session:

| Level | What it is | Label | Example (#3, Project I) |
|---|---|---|---|
| 1 | the major issue: one per effort, named for finishing it | `wayfinder:map` | #3 |
| 2 | the bigger groups inside it; never worked themselves | `wayfinder:phase` | #5 Phase 0 |
| 3 | the tickets: one decision or one piece of work | `wayfinder:<type>` | #15 Buy the kit |
| 4 | the steps inside a ticket | `wayfinder:step` | #102 Confirm the lab's items |

- An issue has **exactly one parent**. GitHub refuses a second, so reparent by removing the old
  parent before adding the new one, never by creating a duplicate issue.
- Every level appears on the project board: GitHub's auto-add workflow adds a new sub-issue to the
  effort's project as soon as it is created, steps included. Read the board grouped by **Parent
  issue**, or the flat list hides the tree it belongs to.
- A step is not a frontier ticket: it exists so the progress of one ticket is visible and so two
  sessions do not collide inside it. A ticket is claimed; its steps are worked under it.
- Steps are created when a ticket is claimed, not for the whole map in advance: a step nobody will
  read this week is noise, and a step written before the ticket is understood is usually wrong.
- Every level carries the effort's `effort:` label, so one filter still returns one effort.

Create a step and hang it under its ticket (the API wants the **child's** database id, not the
parent's):

```bash
gh issue create --title "<step>" --body-file /tmp/step.md \
  --label wayfinder:step --label effort:p1-carbon-dots
CID=$(gh api repos/OBODA0/quantum-physics/issues/<step> --jq .id)
gh api -X POST repos/OBODA0/quantum-physics/issues/<task>/sub_issues -F sub_issue_id=$CID
```

Read the tree back at any level with `gh api repos/OBODA0/quantum-physics/issues/<n>/sub_issues`.

Create a ticket:

```bash
gh issue create --title "<name>" --body-file /tmp/ticket.md --label wayfinder:task
```

Link it under its parent (GitHub native sub-issue; the API wants the child's database id, not its
number):

```bash
ID=$(gh api repos/OBODA0/quantum-physics/issues/<child> --jq .id)
gh api -X POST repos/OBODA0/quantum-physics/issues/<parent>/sub_issues -F sub_issue_id=$ID
```

List a parent's children:

```bash
gh api repos/OBODA0/quantum-physics/issues/<parent>/sub_issues --jq '.[] | "\(.number)\t\(.state)\t\(.title)"'
```

## Blocking

Native, so the frontier renders in GitHub's own UI:

```bash
BLOCKER=$(gh api repos/OBODA0/quantum-physics/issues/<blocker> --jq .id)
gh api -X POST repos/OBODA0/quantum-physics/issues/<blocked>/dependencies/blocked_by -F issue_id=$BLOCKER
```

Read them back:

```bash
gh api repos/OBODA0/quantum-physics/issues/<n>/dependencies/blocked_by --jq '.[] | "\(.number)\t\(.state)\t\(.title)"'
```

Wiring is always a **second pass**: issues need ids before they can reference each other.

## The frontier

Unblocked, open, unclaimed tickets. There is no repo-wide query, so loop over the open ones:

```bash
for n in $(gh issue list --state open --limit 200 --json number,labels \
  --jq '.[] | select([.labels[].name] | index("wayfinder:task") or index("wayfinder:research") or index("wayfinder:prototype") or index("wayfinder:grilling")) | .number'); do
  open_blocks=$(gh api repos/OBODA0/quantum-physics/issues/$n/dependencies/blocked_by \
    --jq '[.[] | select(.state=="open")] | length')
  assignee=$(gh issue view "$n" --json assignees --jq '.assignees | length')
  if [ "$open_blocks" = "0" ] && [ "$assignee" = "0" ]; then
    gh issue view "$n" --json number,title --jq '"\(.number)\t\(.title)"'
  fi
done
```

It takes about half a minute: one API call per open ticket.

`wayfinder:map` and `wayfinder:phase` issues are never frontier tickets.

## The board

**One Projects board per effort**, linked to this repository and named for what it finishes. A
teammate opens their own assignment's board and sees only their work. The board holds the **whole
tree** — the map, its tasks/phases, and every step — so one table reads the entire effort from its
opening map to its closed record:

| project | effort label | items |
| --- | --- | --- |
| [#5](https://github.com/users/OBODA0/projects/5) Project I: carbon dots | `effort:p1-carbon-dots` | map, phases and tickets #10–#37 |
| [#6](https://github.com/users/OBODA0/projects/6) Project II: fabrication simulation | `effort:p2-fabrication` | 24 items: map #61, 4 tasks, 19 steps |
| [#10](https://github.com/users/OBODA0/projects/10) Assignment 6: optical microscope | `effort:a6-optical-microscope` | 4 items: map #147 and 3 tasks |
| [#11](https://github.com/users/OBODA0/projects/11) Assignment 5: Raman graphene | `effort:a5-raman-graphene` | 0 — charted, no issues yet |

Create one with:

```bash
gh project create --owner OBODA0 --title "<what it finishes>" --format json
gh project link <number> --owner OBODA0 --repo OBODA0/quantum-physics
gh project item-add <number> --owner OBODA0 --url <issue url>
```

It is a **mirror**, not a source of truth. Every item carries a `Level` column (`Map`, `Task`,
`Step`) and a `Status`; the four statuses are `Todo`, `Blocked`, `In Progress`, `Done`.

Assignments 3 and 4 finished; their Projects 7 and 8 were closed and unlinked on 2026-12-19.

The board decides nothing: the frontier query above decides what is takeable. Keep the board honest
anyway, because a teammate reads it before reading the issues:

- claim a ticket -> move it to `In Progress`
- close it -> move it to `Done`
- a new blocker appears -> `Blocked`; when its blockers close -> back to `Todo`

GitHub's built-in `item closed -> Done` workflow does the second automatically once enabled in the
project's settings; do not rely on it without checking.

## Pull requests

A PR names the issue it finishes: its body opens with `Closes #<n>`, one issue per PR, one purpose
per change. A graded change with no issue behind it is a task with no record, and is sent back at
review. The PR body follows `skills/pr/SKILL.md`.

## Claiming

Two locks with different scopes, both needed:

- **The ticket**: assign yourself before any work. `gh issue edit <n> --add-assignee @me`. An open,
  unblocked, unassigned ticket is takeable.
- **The file**: when you are about to edit a file a teammate may also edit, write
  `claims/<initials>-<slug>.md` naming the file and the section, and push it to `main` (see
  `AGENTS.md` § Claims). The push is the lock.

Close a ticket by commenting the resolution (what was done, the numbers, the links) and closing it:

```bash
gh issue close <n> --comment "<resolution>"
```

Then append one line to the map's **Decisions so far**, linking the ticket by name.

## Research tickets

Resolve them in a subagent with a fresh context, on a throwaway branch `research/<slug>`: commit the
findings there and push it. Open no PR; the branch is never merged. The ticket body gains a pointer to
the file and a one-line summary, then closes.

## Working a ticket

Read `skills/wayfinder/SKILL.md` § "Work through the map". One ticket per session, except research.
Record the resolution on the ticket, not in the map.
