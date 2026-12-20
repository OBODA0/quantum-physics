# Simulator typography (#201)

State on 2026-12-20. Commands ran in `project-fabrication-sim/` on branch
`work/sim-typography`. This file records #201; `VERIFICATION.md` stays
untouched.

## Method

`fabsim/gui.py` defines `typeset_text` and `_typography_segments`. The helper
splits source lines at `_...` and `^...` markers. Plain text output, including
the CLI, `format_sections` and `format_report`, maps the markers to Unicode
subscript and superscript glyphs. The base text also maps `um` to `µm`, a
temperature `C` after a number to `°C`, `H2O` and `O2` to `H₂O` and `O₂`, and
`tau` to `τ`. Capital `B` has no Unicode subscript glyph, so plain text uses
U+0299 small capital B (`Cʙ`) as the fallback; capital `A` uses U+1D00 (`ᴀ`).

The GUI result panels and the three rich input labels use Tk `Text` tags
`sub` and `sup` with a smaller DejaVu font and a baseline offset. The running
window therefore shows true lowered and raised spans for `C` with subscript
`B`, `C` with subscript `s`, `A` with subscript `100`, `(Dt)` with subscript
`eff`, `x` with subscript `i`, and superscript `-3` or `2`. The input labels
`Background C_B (cm^-3)`, `x_i (nm), blank to skip`, and
`tau (h), blank for tabulated tau` use the same tag renderer through
`_rich_label`. Font selection prefers DejaVu Sans and DejaVu Sans Mono. When
the Tk build exposes only the X core `fixed` font, the label falls back to
the text `tau` and the tags keep the baseline offset.

The final screenshot uses `/usr/bin/python3` (Tk 8.6.16 with Xft fonts)
because the uv CPython 3.14.9 build of Tk 9.0.4 on this host lists only the
core `fixed` family under Xvfb. The same GUI code runs under the uv
interpreter with the fixed-font fallback and still shows no raw `_` or `^`.

## Help output

Command:

```bash
uv run python -m fabsim --help
```

Exact stdout:

```text
usage: fabsim [-h] [--gui] [--ambient {dry,wet}] [--temperature-c TEMPERATURE]
              [--orientation {100,111}] [--rate-model {table,arrhenius}]
              [--initial-oxide-nm NM] [--thickness-nm NM | --time-h HOURS]
              [--step AMBIENT:TEMPERATURE:HOURS] [--species {B,P,As}]
              [--background-cm3 CONCENTRATION] [--surface-cm3 CONCENTRATION]
              [--predep-temp-c TEMPERATURE] [--predep-time-s SECONDS]
              [--drivein-temp-c TEMPERATURE] [--drivein-time-s SECONDS]
              [--dose-cm2 DOSE] [--budget-step TEMPERATURE:SECONDS]

Silicon thermal-budget simulator (Project II). Deal-Grove oxidation and two-
step dopant diffusion.

options:
  -h, --help            show this help message and exit
  --gui                 Open the Tkinter GUI window instead of running a CLI
                        calculation.

oxidation parameters:
  --ambient {dry,wet}   Oxidation ambient: dry (O₂) or wet (H₂O).
  --temperature-c TEMPERATURE
                        Process temperature in degrees Celsius; an exact D04
                        s13 table row for the table model, or 700-1200 °C for
                        the Arrhenius fits.
  --orientation {100,111}
                        Silicon crystal orientation (default: 100).
  --rate-model {table,arrhenius}
                        Rate-constant source: 'table' uses D04 s13 (111) rows
                        with tabulated τ (default); 'arrhenius' uses D04 s16
                        Table 6.2 fits with τ = 0 unless --initial-oxide-nm is
                        given.
  --initial-oxide-nm NM
                        Initial oxide thickness in nm; sets τ = (xᵢ² + A xᵢ)/B
                        and overrides the tabulated τ.
  --thickness-nm NM     Target oxide thickness in nm; prints the time to reach
                        it.
  --time-h HOURS        Oxidation time in hours; prints the oxide thickness
                        reached.

multi-step oxidation sequence:
  --step AMBIENT:TEMPERATURE:HOURS
                        Repeatable oxidation leg, for example wet:920:1 or
                        dry:1000:1. Each leg chains its final thickness into
                        the next leg as the initial oxide; --orientation and
                        --rate-model apply to every leg.

dopant diffusion parameters:
  --species {B,P,As}    Dopant species (intrinsic diffusivity table D05 s20).
  --background-cm3 CONCENTRATION
                        Background concentration Cʙ in cm⁻³ for the junction
                        depth.
  --surface-cm3 CONCENTRATION
                        Constant-source surface concentration Cₛ in cm⁻³ for
                        the erfc predeposition step.
  --predep-temp-c TEMPERATURE
                        Predeposition temperature in degrees Celsius (600-1200
                        °C).
  --predep-time-s SECONDS
                        Predeposition time in seconds.
  --drivein-temp-c TEMPERATURE
                        Drive-in temperature in degrees Celsius (600-1200 °C).
  --drivein-time-s SECONDS
                        Drive-in time in seconds.
  --dose-cm2 DOSE       Predeposition dose Q in cm⁻² for a standalone drive-
                        in; when a predeposition leg runs in the same command,
                        its dose is used.

thermal budget:
  --budget-step TEMPERATURE:SECONDS
                        Repeatable thermal-budget leg, for example 900:600.
                        Steps accumulate (Dt)ₑff = sum D(Tᵢ) tᵢ for --species.
```

## Sample CLI runs

Command and stdout for the dry oxidation hand check:

```text
$ uv run python -m fabsim --ambient dry --temperature-c 1000 --orientation 100 --thickness-nm 100
Deal-Grove oxidation (single step)
Ambient: dry O₂
Temperature: 1000 °C
Orientation: (100)
Target thickness: 100 nm
B: 0.0117 µm²/h
A: 0.2772 µm
τ: 0.37 h
Constants: D04 s13 Table 2 ((111) row; A₁₀₀ = 1.68 * A₁₁₁, D04 s16/s17)
Time: 2.85 h
```

Command and stdout for the boron predeposition and drive-in case:

```text
$ uv run python -m fabsim --species B --background-cm3 1e16 --surface-cm3 1.3e20 --predep-temp-c 900 --predep-time-s 600 --drivein-temp-c 1100 --drivein-time-s 3600
Dopant diffusion (two step, intrinsic)
Species: B
Background Cʙ: 1e+16 cm⁻³

Predeposition: 900 °C for 600 s, Cₛ = 1.3e+20 cm⁻³
D: 9.308e-16 cm²/s
Q: 1.096e+14 cm⁻²
Regime: constant-source (unlimited source, surface held at Cₛ)
Source: D05 s11-s12, s19-s20; Plummer Ch. 7 sections 7.2.5-7.2.9 Table 7.3 p. 349; constants.md sections 2.2 and 4.6-4.7
Predep junction xⱼ: 41.8 nm

Drive-in: 1100 °C for 3600 s, Q = 1.096e+14 cm⁻²
D: 1.439e-13 cm²/s
C(0,t): 2.717e+18 cm⁻³
Regime: limited-source (fixed dose Q, Gaussian drive-in)
Source: D05 s15, s19-s20, s22; Plummer Ch. 7 sections 7.2.5-7.2.9 Table 7.3 p. 349; constants.md sections 2.2, 4.8-4.9
Drive-in junction xⱼ: 1.0778 µm
```

Command and stdout for the two-step thermal budget:

```text
$ uv run python -m fabsim --species B --budget-step 900:600 --budget-step 1100:3600
Dopant diffusion (two step, intrinsic)
Species: B

Thermal budget: 2 steps
Step 1: 900 °C for 600 s, D = 9.308e-16 cm²/s, D*t = 5.585e-13 cm²
Step 2: 1100 °C for 3600 s, D = 1.439e-13 cm²/s, D*t = 5.182e-10 cm²
(Dt)ₑff: 5.187e-10 cm²
Diffusion length sqrt((Dt)ₑff): 227.8 nm
Source: D05 s22; constants.md sections 2.2 and 4.9
```

Combined grep over the help output and the three sample runs:

```text
$ { uv run python -m fabsim --help; uv run python -m fabsim --ambient dry --temperature-c 1000 --orientation 100 --thickness-nm 100; uv run python -m fabsim --species B --background-cm3 1e16 --surface-cm3 1.3e20 --predep-temp-c 900 --predep-time-s 600 --drivein-temp-c 1100 --drivein-time-s 3600; uv run python -m fabsim --species B --budget-step 900:600 --budget-step 1100:3600; } | grep -nE '[_^]'; echo "grep exit: $?"
grep exit: 1
```

The helper in `fabsim/gui.py` is called at the CLI print boundary, so the
`A_100` and `A_111` tokens in the constants source line and `C_s` in the
diffusion regime line are typeset without editing the kernel modules.

## GUI text dump

Command:

```bash
PYTHONPATH=. xvfb-run -a -s "-screen 0 1320x900x24" /usr/bin/python3 - <<'PY'
import tkinter as tk
from tkinter import ttk
from fabsim.gui import FabricationGUI


def walk(widget):
    yield widget
    for child in widget.winfo_children():
        yield from walk(child)


root = tk.Tk()
app = FabricationGUI(root)
root.update_idletasks()
root.update()
visible = []
lines = []
sub_spans = []
sup_spans = []
for widget in walk(root):
    if isinstance(widget, ttk.LabelFrame):
        text = widget.cget("text")
        lines.append(f"group: {text}")
        visible.append(text)
    elif isinstance(widget, ttk.Label):
        text = widget.cget("text")
        if text:
            lines.append(f"label: {text}")
            visible.append(text)
    elif isinstance(widget, ttk.Button):
        text = widget.cget("text")
        lines.append(f"button: {text}")
        visible.append(text)
    elif isinstance(widget, ttk.Combobox):
        text = widget.get()
        lines.append(f"combo: {text}")
        visible.append(text)
    elif isinstance(widget, ttk.Entry):
        text = widget.get()
        lines.append(f"entry: {text}")
        visible.append(text)
    elif isinstance(widget, tk.Text):
        text = widget.get("1.0", "end-1c")
        lines.append(f"text: {text!r}")
        visible.append(text)
        for tag, bucket in (("sub", sub_spans), ("sup", sup_spans)):
            ranges = widget.tag_ranges(tag)
            for start, end in zip(ranges[::2], ranges[1::2]):
                bucket.append(widget.get(start, end))
print("\n".join(lines))
print(f"visible strings: {len(visible)}")
print(f"raw underscore count: {sum(s.count('_') for s in visible)}")
print(f"raw caret count: {sum(s.count('^') for s in visible)}")
print(f"subscript tag spans: {sub_spans}")
print(f"superscript tag spans: {sup_spans}")
assert not any("_" in s or "^" in s for s in visible)
assert sub_spans == ["B", "i", "100", "111", "s", "B", "eff", "eff"]
assert sup_spans == ["-3", "-3", "2", "-2", "-3", "-3", "2"]
print("PASS: no raw underscore or caret in any visible label, entry, button or result text")
root.destroy()
PY
```

Exact stdout:

```text
group: Inputs
group: 1. Temperature T (°C)
entry: 1000
group: 2. Duration t (h) or sequence
entry: 1
label: Sequence: ambient T h; ...
entry:
group: 3. Ambient
combo: dry
group: 4. Orientation
combo: 100
group: 5. Dopant species and background
combo: B
text: 'Background CB (cm-3)'
entry: 1e16
group: 6. Initial oxide or time shift
text: 'xi (nm), blank to skip'
entry:
text: 'τ (h), blank for tabulated τ'
entry:
button: Compute
group: Oxide thickness
text: '49.1 nm after 1 h\nRegime: linear\nConstants: D04 s13 Table 2 ((111) row; A100 = 1.68 * A111, D04 s16/s17)\nStep: dry at 1000 °C for 1 h: 14.8 to 49.1 nm (linear)'
group: Dopant profile
text: 'Species: B\nConstant-source erfc predeposition at Cs = 1.300e+20 cm-3\nD = 1.411e-14 cm2/s, Q = 1.045e+15 cm-2\n\n    x (nm)  C (cm-3)     profile\n      0.00    1.3000e+20  ####################\n     99.63    4.1981e+19  ######\n    199.25    6.2470e+18  #\n    298.88    3.9305e+17  \n    398.50    1.0000e+16  \n    498.13    1.0040e+14  \n    597.75    3.9218e+11  \n    697.38    5.9075e+08  \n    797.00    3.4118e+05  '
group: Junction depth
text: '398.50 nm\nwhere C(x) = CB = 1.000e+16 cm-3'
group: Thermal budget
text: '(Dt)eff = 5.0793e-11 cm2\nsqrt((Dt)eff) = 71.27 nm\nStep: 1000 °C for 1 h'
visible strings: 29
raw underscore count: 0
raw caret count: 0
subscript tag spans: ['B', 'i', '100', '111', 's', 'B', 'eff', 'eff']
superscript tag spans: ['-3', '-3', '2', '-2', '-3', '-3', '2']
PASS: no raw underscore or caret in any visible label, entry, button or result text
```

The `subscript` and `superscript` tag spans show the parts that render at the
smaller font and offset. For example, `CB` in the Background label is `C`
plus a subscript-tagged `B`, and `cm-3` is `cm` plus a superscript-tagged
`-3`.

## Screenshot

Command:

```bash
xvfb-run -a -s "-screen 0 1320x900x24" bash -c '
PYTHONPATH=. /usr/bin/python3 -c "from fabsim.gui import launch_gui; raise SystemExit(launch_gui())" &
PID=$!
sleep 3
import -window root figures/gui_screenshot.png
kill $PID 2>/dev/null
wait $PID 2>/dev/null
'
```

Result:

```text
$ file figures/gui_screenshot.png
figures/gui_screenshot.png: PNG image data, 1320 x 900, 8-bit grayscale, non-interlaced

$ grep -n gui_screenshot README.md
80:![Fabrication simulator window with six input groups and four output panels](figures/gui_screenshot.png)
```

The image was inspected at full size and in zoomed crops. The input labels
show `1. Temperature T (°C)`, `Background C` with a lowered `B` subscript and
`cm⁻³` with a raised `-3`, `x` with a lowered `i` subscript, and Greek `τ`.
The four result panels show `A₁₀₀`, `A₁₁₁`, `Cₛ`, `C_B`, `(Dt)_eff`, `cm⁻³`,
`cm⁻²` and `cm²` with smaller offset subscripts and superscripts. The image
keeps the 1320 by 900 size of the previous capture.

## Tests

Command and full-suite result:

```text
$ uv run pytest -q
...
220 passed in 0.78s
```

The suite had 217 tests before this branch; three tests were added for the
typography mappings, the report with no raw `_` or `^`, and the CLI help and
output with no raw `_` or `^`. The old assertions in `tests/test_cli.py` and
`tests/test_gui.py` now expect the typographic strings.

Focused clean run:

```text
$ uv run pytest -q tests/test_cli.py::test_cli_help_and_output_have_no_raw_typography_markers tests/test_gui.py::test_typeset_text_maps_ascii_notation tests/test_gui.py::test_format_report_has_no_raw_underscore_or_caret
...                                                                      [100%]
3 passed in 0.18s
```

## Verify can fail

A scratch copy at `/home/oboda/.hermes/cache/scratch/w201-mut` changed the
`--background-cm3` help label in `fabsim/cli.py` back to the raw ASCII form:

```text
-    help="Background concentration Cʙ in cm⁻³ for the junction depth."
+    help="Background concentration C_B in cm^-3 for the junction depth."
```

The target test failed against the copy:

```text
$ /home/oboda/.hermes/cache/scratch/w201/project-fabrication-sim/.venv/bin/python -m pytest -q tests/test_cli.py::test_cli_help_and_output_have_no_raw_typography_markers
F                                                                        [100%]
...
>       assert "_" not in help_result.stdout
E       AssertionError: assert '_' not in 'usage: fabs...--species.\n'
E         '_' is contained here:
E           ntration C_B in cm^-3 for the junction
E         ?           +
...
1 failed in 0.18s
```

The worktree stayed unmodified. The clean worktree passes the same test, and
the full suite passes at `220 passed in 0.78s`.

## Not verified

- The screenshot and text dump cover the default window under Xvfb. Interactive mouse editing, alternate ttk themes, and display servers other than Xvfb were not checked.
- The screenshot used `/usr/bin/python3` with Tk 8.6.16 for the full DejaVu glyph set. The uv CPython 3.14.9 Tk 9.0.4 build lists only the core `fixed` family under Xvfb, so its labels show `tau` instead of Greek `τ` and the tag font stays at the core font size. That build was inspected separately and has no raw `_` or `^`.
- Error panels that print kernel messages were not screenshot. The CLI and GUI apply `typeset_text` to those messages at the output boundary.
- `project-fabrication-sim/VERIFICATION.md` was not edited, as the ticket required.
