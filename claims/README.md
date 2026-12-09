# Claims

The write lock. One file per task, committed straight to `main`:

```markdown
- task:   Results: PL peak against heating time
- owner:  Oboda (started 2026-12-02 00:20)
- files:  paper/main.tex § Results and discussion, figures/make_pl.py
- release: deleted by the commit that finishes it
```

`git push` refuses a non-fast-forward, and that refusal is the lock: whoever pushes second loses and
picks another task. Never force-push, never "just add one line" to a file you did not claim.

Name the section, not the whole file, when the sections are disjoint. `paper/main.tex` is the usual
case; `data/` and `figures/` are claimed per file.

More than one claim is allowed if the files do not overlap. Delete the claim in the commit that
finishes the work; a stale claim blocks a teammate.

## Before you delete one, prove the work is on `main`

"Finished" means the change is an ancestor of `origin/main`, not that a commit exists somewhere, and
not that a section in the file sounds like the task. Check both:

```
git log --oneline -S "<a phrase the work adds>" origin/main -- <the file>
git merge-base --is-ancestor <commit> origin/main && echo on-main || echo NOT-on-main
```

A commit on a branch nobody merged is not done work. Releasing its claim removes the lock while the
edit is still pending, which is the one failure `claims/` exists to prevent — and it is invisible,
because the claim simply disappears from a tree that looks tidier.

The trap that actually caught us: the claim's `task:` line and a nearby `##` heading in `AGENTS.md`
described the same subject, so the claim was released on the resemblance. The commit that made the
change lived on an unmerged branch and `merge-base --is-ancestor` would have said `NOT-on-main` in
one line. Match commits, not prose.

Its own file is the one exception worth knowing: a claim whose work is to edit `AGENTS.md` needs a
human, because an agent can be blocked from writing that file and a blocked write is not a finished
task.

