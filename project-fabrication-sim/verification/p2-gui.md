# P2 Tkinter GUI (#181)

## What this checks

`project-fabrication-sim/fabsim/gui.py` has a pure compute path and a Tkinter window. The tests
in `tests/test_gui.py` cover `compute`, `format_sections` and `format_report` with no display. They
cover the six input groups: temperature, duration or multi-step sequence, ambient, orientation,
dopant species and background C_B, and initial oxide x_i or tau. They cover the four outputs: oxide
thickness, dopant profile, junction depth and thermal budget. They also cover the D04 wet-dry
multi-step sequence, the Arrhenius fallback at untabulated temperatures, invalid inputs, a headless
import with `tkinter` blocked, `--gui` in `--help` with `DISPLAY` unset, the CLI call into
`launch_gui`, and the missing Tkinter error path.

The oxidation checks assume the D04 s13 table rows when the ambient and temperature are tabulated
and the D04 s16 Table 6.2 Arrhenius fit otherwise. The dopant profile assumes the constant-source
erfc predeposition branch at the fixed surface concentration C_s = 1.3e20 cm^-3 from the D05
example, evaluated at the accumulated thermal budget divided by D at the last leg's temperature.
The checks do not cover interactive mouse editing, alternate widget themes, display servers other
than Xvfb, or drive-in Gaussian profiles.

## Commands and outputs

Run from `project-fabrication-sim/` in the `work/gui` worktree:

```text
$ uv run pytest -q tests/test_gui.py
...............                                                          [100%]
15 passed in 0.17s

$ uv run pytest -q
........................................................................ [ 33%]
........................................................................ [ 66%]
........................................................................ [ 99%]
.                                                                        [100%]
217 passed in 0.70s

$ env -u DISPLAY uv run python -m fabsim --help
usage: fabsim [-h] [--gui] [--ambient {dry,wet}]
              [--temperature-c TEMPERATURE_C] [--orientation {100,111}]
              [--rate-model {table,arrhenius}]
              [--initial-oxide-nm INITIAL_OXIDE_NM]
              [--thickness-nm THICKNESS_NM | --time-h TIME_H]
exit 0

$ env -u DISPLAY uv run python -c "from fabsim.gui import compute; print(f'{compute().thickness_nm:.1f}')"
49.1

$ xvfb-run -a -s "-screen 0 1320x900x24" bash -c '
.venv/bin/python -c "from fabsim.gui import launch_gui; raise SystemExit(launch_gui())" &
PID=$!
sleep 3
import -window root figures/gui_screenshot.png
kill $PID 2>/dev/null
wait $PID 2>/dev/null
'

$ file figures/gui_screenshot.png
figures/gui_screenshot.png: PNG image data, 1320 x 900, 8-bit grayscale, non-interlaced
```

The Xvfb capture ran the real Tkinter window and saved the rendered window to
`project-fabrication-sim/figures/gui_screenshot.png`. The image is 1320 by 900 pixels.

## Failure check for the headless compute test

The mutation ran in a scratch copy at `/home/oboda/.hermes/cache/scratch/w181-mut`. The worktree
stayed unmodified. In the scratch copy, `fabsim/gui.py` converted the thermal-budget leg with
`leg.duration_h * 3000.0` in place of `leg.duration_h * 3600.0`, then the target test ran against
the copied tree:

```text
$ .../w181/project-fabrication-sim/.venv/bin/python -m pytest -q tests/test_gui.py::test_compute_default_matches_oxidation_diffusion_and_budget
E         comparison failed
E         Obtained: 4.232716870125695e-11
E         Expected: 5.079260244150833e-11 ± 1.0e-12
tests/test_gui.py:66: AssertionError
1 failed in 0.06s
```

The clean worktree passes the same test:

```text
$ uv run pytest -q tests/test_gui.py::test_compute_default_matches_oxidation_diffusion_and_budget
.                                                                        [100%]
1 passed in 0.03s
```
