# Verification - fabsim launchers (#242)

State on 2026-12-29. Commands ran in `project-fabrication-sim/` on branch
`work/p2-launchers`, in a scratch worktree, with `uv` and Python 3.14.9. No
file under `fabsim/` changed.

## What this checks

`fabsim.bat` and `fabsim.desktop` start the simulator in its Tkinter GUI from
the repo folder, through `uv run python -m fabsim --gui` with a `python`
fallback when `uv` is missing. This file records what was run and what was
not.

## Desktop entry validation

Command:

```bash
desktop-file-validate fabsim.desktop; echo "exit=$?"
```

Exact output:

```text
fabsim.desktop: hint: value "Science;Education;" for key "Categories" in group "Desktop Entry" contains more than one main category; application might appear more than once in the application menu
exit=0
```

Exit status 0. The only message is a hint, not an error: `Science` and
`Education` are both main categories, as the issue asked for, so both stay in
`Categories` and the entry may show under both menus. The `bash -c "cd '...' &&
uv run ..."` form of `Exec` validates as written, with the single-quoted path
inside the double-quoted argument. The comment above the group says the path
in `Exec` is this machine's and must be edited if the repo moves.

## Help through the launcher command

The launcher runs `cd <repo>/project-fabrication-sim && uv run python -m fabsim
--gui`. The same prefix was run with `--help` in place of `--gui`, from the
worktree:

```bash
bash -c "cd '/home/oboda/.hermes/cache/scratch/w242/project-fabrication-sim' && uv run python -m fabsim --help"
```

First output line and exit status:

```text
usage: fabsim [-h] [--gui] [--ambient {dry,wet}] [--temperature-c TEMPERATURE]
exit 0
```

## Test suite

```bash
uv run pytest -q
```

Output tail:

```text
........................................................................ [ 98%]
....                                                                     [100%]
220 passed in 1.92s
```

## Not verified

- `fabsim.bat` was not run. There is no Windows host in this environment, so
  `%~dp0`, `where uv`, the `python` fallback and `pause` are untested.
- The GUI window was not opened. The launchers pass `--gui`, and the help run
  and the test suite exercise the CLI and the pure compute path instead.
- The `Exec` path is `/home/oboda/Projects/Nano capsule/quantum-physics/...`.
  The help run used the scratch worktree path, so the absolute path in
  `fabsim.desktop` itself was not executed.
