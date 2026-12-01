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
