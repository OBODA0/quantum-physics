#!/usr/bin/env python3
"""Build the fabsim presentation deck from the report figures and numbers.

The script reads the report figures, the study CSVs and the hand-check table
so every slide number traces to the report. Run from project-fabrication-sim:

    uv run python presentation/build_deck.py
"""

from __future__ import annotations

import csv
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

PROJECT = Path(__file__).resolve().parent.parent
PRESENTATION = Path(__file__).resolve().parent
FIGURES = PROJECT / "report" / "figures"
DATA = PROJECT / "figures"
TABLE_II_PATH = PROJECT / "report" / "tables" / "table_handcheck.md"
DIFFUSION_RESULTS = DATA / "diffusion_results.md"

OUTPUT = PRESENTATION / "deck.pptx"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

NAVY = RGBColor(0x1F, 0x38, 0x64)
TEAL = RGBColor(0x0F, 0x6B, 0x63)
INK = RGBColor(0x22, 0x22, 0x22)
MUTED = RGBColor(0x5A, 0x5A, 0x5A)
PALE = RGBColor(0xF3, 0xF6, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xD5, 0xDD, 0xE5)

FONT = "Arial"
MONO = "Consolas"

# Per-slide talk times in seconds. Slides 1 to 7 are Speaker 1, slides 8 to 13
# are Speaker 2. Content sums to 12:00 and the slot keeps a 3:00 buffer.
TIMES = [20, 40, 60, 60, 35, 50, 95, 70, 75, 70, 95, 35, 15]
SPEAKERS = ["Speaker 1"] * 7 + ["Speaker 2"] * 6
HANDOVER = "[Speaker 1] hands over to [Speaker 2] after the oxidation results"

assert len(TIMES) == 13
assert sum(TIMES) == 720
assert sum(TIMES[:7]) == 360 and sum(TIMES[7:]) == 360


def mmss(seconds: int) -> str:
    return f"{seconds // 60}:{seconds % 60:02d}"


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def parse_md_table(path: Path) -> list[list[str]]:
    """Return the first markdown table in a file as rows of cell strings."""
    rows: list[list[str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            if rows:
                break
            continue
        cells = [
            cell.strip().replace("\u00a0", " ")
            for cell in line.strip().strip("|").split("|")
        ]
        if cells and all(cell and set(cell) <= set("-: ") for cell in cells):
            continue
        rows.append(cells)
    return rows


def parse_all_md_tables(path: Path) -> list[list[list[str]]]:
    tables: list[list[list[str]]] = []
    rows: list[list[str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("|"):
            cells = [
                cell.strip().replace("\u00a0", " ")
                for cell in line.strip().strip("|").split("|")
            ]
            if cells and all(cell and set(cell) <= set("-: ") for cell in cells):
                continue
            rows.append(cells)
        elif rows:
            tables.append(rows)
            rows = []
    if rows:
        tables.append(rows)
    return tables


def table_records(table: list[list[str]]) -> list[dict[str, str]]:
    header = table[0]
    return [dict(zip(header, row)) for row in table[1:]]


def sci(value: float, precision: int = 5) -> str:
    return f"{value:.{precision}e}".replace("e+", "e")


OXIDATION = read_csv_rows(DATA / "oxidation_sweep.csv")
DIFFUSION = read_csv_rows(DATA / "diffusion_sweep.csv")
TABLE_II = table_records(parse_md_table(TABLE_II_PATH))
DIFFUSION_TABLES = parse_all_md_tables(DIFFUSION_RESULTS)
DIFFUSION_CHECKS = table_records(DIFFUSION_TABLES[0])
DIFFUSION_RECIPES = table_records(DIFFUSION_TABLES[1])


def oxidation_row(temp_c: float, ambient: str, orientation: str, model: str):
    for row in OXIDATION:
        if (
            float(row["temperature_c"]) == temp_c
            and row["ambient"] == ambient
            and row["orientation"] == orientation
            and row["rate_model"] == model
        ):
            return row
    raise KeyError((temp_c, ambient, orientation, model))


def diffusion_row(case: str, species: str | None = None, cb: str | None = None):
    for row in DIFFUSION:
        if row["case"] != case:
            continue
        if species is not None and row["species"] != species:
            continue
        if cb is not None and row["background_C_B_cm3"] != cb:
            continue
        return row
    raise KeyError((case, species, cb))


def table_ii_row(fragment: str):
    for row in TABLE_II:
        if fragment in row["Case"]:
            return row
    raise KeyError(fragment)


def thickness(row: dict[str, str]) -> str:
    return f"{float(row['thickness_after_1h_nm']):.1f} nm"


def recipe_ratio(species: str) -> str:
    for row in DIFFUSION_RECIPES:
        if row["Species"] == species:
            return row["sqrt(D1 t1)/sqrt(D2 t2)"]
    raise KeyError(species)


def thermal_share() -> str:
    for row in DIFFUSION_CHECKS:
        if row["Check"].startswith("Drive-in step share"):
            return f"{float(row['Expected']) * 100:.1f} %"
    raise KeyError("Drive-in step share")


# Figures and values used on the slides.
ox_dry_1000 = oxidation_row(1000, "dry", "100", "arrhenius")
ox_wet_1000 = oxidation_row(1000, "wet", "100", "arrhenius")
ox_dry_111_1000 = oxidation_row(1000, "dry", "111", "arrhenius")
ox_wet_111_1000 = oxidation_row(1000, "wet", "111", "arrhenius")
ox_dry_1200 = oxidation_row(1200, "dry", "100", "arrhenius")
ox_wet_1200 = oxidation_row(1200, "wet", "100", "arrhenius")

ox_dry_hand = table_ii_row("100 nm dry")
ox_wet_hand = table_ii_row("500 nm wet")
hand_xj = table_ii_row("Predep x_j")
hand_q = table_ii_row("Predep Q")
hand_drivein = table_ii_row("Drive-in x_j")
hand_budget = table_ii_row("Thermal budget")

deck = diffusion_row("deck05_handcheck")
sweep_b_14 = diffusion_row("sweep", "B", "1e+14")
sweep_b_17 = diffusion_row("sweep", "B", "1e+17")
sweep_p_14 = diffusion_row("sweep", "P", "1e+14")
sweep_p_17 = diffusion_row("sweep", "P", "1e+17")
sweep_as_14 = diffusion_row("sweep", "As", "1e+14")
sweep_as_17 = diffusion_row("sweep", "As", "1e+17")

DECK_D = sci(float(deck["predep_D_cm2_per_s"]))
DECK_Q = sci(float(deck["predep_Q_cm2"]))
DECK_XJ_PREDEP = f"{float(deck['predep_xj_nm']):.2f} nm"
DECK_C0 = sci(float(deck["drivein_C0_cm3"]))
DECK_XJ_DRIVEIN = f"{float(deck['drivein_xj_um']):.3f} µm"
DECK_BUDGET = f"{float(hand_budget['Tool'].split()[0]):.1f} nm"
B_14 = f"{float(sweep_b_14['drivein_xj_um']):.2f} µm"
B_17 = f"{float(sweep_b_17['drivein_xj_um']):.3f} µm"
P_14 = f"{float(sweep_p_14['drivein_xj_um']):.5f} µm"
P_17 = f"{float(sweep_p_17['drivein_xj_um']):.5f} µm"
AS_14 = f"{float(sweep_as_14['drivein_xj_um']):.2f} µm"
AS_17 = f"{float(sweep_as_17['drivein_xj_um']):.3f} µm"
AS_PREDEP_14 = f"{float(sweep_as_14['predep_xj_nm']):.3f} nm"
AS_PREDEP_17 = f"{float(sweep_as_17['predep_xj_nm']):.3f} nm"


def set_background(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_text(
    slide,
    left,
    top,
    width,
    height,
    text,
    size=18,
    color=INK,
    bold=False,
    align=PP_ALIGN.LEFT,
    font=FONT,
):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_title(slide, title: str) -> None:
    add_text(slide, Inches(0.55), Inches(0.32), Inches(12.2), Inches(0.7), title, 28, NAVY, True)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.06), Inches(1.7), Inches(0.055))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()
    bar.shadow.inherit = False


def add_footer(slide, number: int, source: str = "", dark: bool = False) -> None:
    color = RGBColor(0xC9, 0xD4, 0xE0) if dark else MUTED
    if source:
        add_text(slide, Inches(0.55), Inches(7.12), Inches(10.4), Inches(0.25), source, 10, color)
    add_text(
        slide,
        Inches(11.65),
        Inches(7.12),
        Inches(1.15),
        Inches(0.25),
        f"{number} / 13",
        10,
        color,
        align=PP_ALIGN.RIGHT,
    )


def add_bullets(slide, items, left, top, width, height, size=17, color=INK, space_after=9):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    first = True
    for text in items:
        paragraph = frame.paragraphs[0] if first else frame.add_paragraph()
        first = False
        paragraph.space_after = Pt(space_after)
        paragraph.line_spacing = 1.05
        run = paragraph.add_run()
        run.text = "• " + text
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.color.rgb = color
    return box


def add_callout(slide, left, top, width, height, lines, size=22, fill=PALE, color=NAVY):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = LINE
    shape.line.width = Pt(0.75)
    shape.shadow.inherit = False
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = Inches(0.22)
    frame.margin_right = Inches(0.22)
    frame.margin_top = Inches(0.12)
    frame.margin_bottom = Inches(0.12)
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    first = True
    for line in lines:
        paragraph = frame.paragraphs[0] if first else frame.add_paragraph()
        first = False
        paragraph.alignment = PP_ALIGN.LEFT
        paragraph.space_after = Pt(6)
        run = paragraph.add_run()
        run.text = line
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.color.rgb = color
    return shape


def add_figure(slide, path: Path, top=Inches(0.98), height=Inches(6.1), right=Inches(12.85)):
    picture = slide.shapes.add_picture(str(path), 0, top, height=height)
    picture.left = int(right - picture.width)
    return picture


def add_notes(slide, index: int, body: str) -> None:
    notes = slide.notes_slide.notes_text_frame
    notes.text = f"{SPEAKERS[index - 1]}, {mmss(TIMES[index - 1])}. {body}"


prs = Presentation()
prs.slide_width = SLIDE_W
prs.slide_height = SLIDE_H
blank = prs.slide_layouts[6]


def new_slide(dark: bool = False):
    slide = prs.slides.add_slide(blank)
    set_background(slide, NAVY if dark else WHITE)
    return slide


# 1. Title
slide = new_slide(dark=True)
add_text(slide, Inches(0.85), Inches(1.35), Inches(11.7), Inches(0.45), "EE4005 Nano- and Micro-Scale System Design, Fall 2026-2027", 16, RGBColor(0xB9, 0xCB, 0xD8))
add_text(
    slide,
    Inches(0.85),
    Inches(1.95),
    Inches(11.6),
    Inches(1.95),
    "Silicon Thermal Oxidation and Two-Step Dopant Diffusion: A Closed-Form Thermal-Budget Simulator",
    36,
    WHITE,
    True,
)
bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(4.05), Inches(2.2), Inches(0.07))
bar.fill.solid()
bar.fill.fore_color.rgb = RGBColor(0x4F, 0xC3, 0xB4)
bar.line.fill.background()
bar.shadow.inherit = False
add_text(slide, Inches(0.85), Inches(4.35), Inches(11.4), Inches(0.5), "Mohamed Oboda (2111011090) and Mert Solmaz (2311011039)", 22, WHITE)
add_text(slide, Inches(0.85), Inches(4.95), Inches(11.4), Inches(0.45), "fabsim: closed forms, no discretized solver", 17, RGBColor(0xB9, 0xCB, 0xD8))
add_footer(slide, 1, "Source: report title block", dark=True)
add_notes(
    slide,
    1,
    "Good morning. We present fabsim, a closed-form thermal-budget simulator for silicon "
    "oxidation and two-step dopant diffusion. The work comes from our EE4005 report by "
    "Mohamed Oboda and Mert Solmaz.",
)

# 2. Aim
slide = new_slide()
add_title(slide, "Aim: closed-form process checks before wafer time")
add_bullets(
    slide,
    [
        "fabsim evaluates closed forms instead of a discretized solver. The kernels cover Deal-Grove oxidation with Arrhenius dry and wet rate constants, erfc predeposition and Gaussian drive-in for B, P and As, and the (Dt)_eff thermal-budget sum.",
        "The oxidation study sweeps 900 to 1200 °C in dry O2 and wet H2O on (100) and (111) silicon. The diffusion study sweeps ten log-spaced values of C_B from 1e14 to 1e17 cm^-3 for B, P and As.",
        f"At 1000 °C after 1 h on (100) silicon, wet H2O gives {thickness(ox_wet_1000)} against {thickness(ox_dry_1000)} dry. The report checks six hand calculations in Table II.",
        "A process engineer needs oxide thickness and junction depth before committing furnace time. The tool returns them from sourced constants at the precision of the tables.",
    ],
    Inches(0.65),
    Inches(1.38),
    Inches(12.0),
    Inches(5.25),
    19,
    space_after=14,
)
add_footer(slide, 2, "Source: report abstract and sections a, b, e")
add_notes(
    slide,
    2,
    "The aim is a quick process check before wafer time. fabsim evaluates closed forms, not a "
    "discretized solver: Deal-Grove oxidation with Arrhenius rate constants, erfc predeposition "
    "and Gaussian drive-in for B, P and As, and the thermal-budget sum. The oxidation sweep runs "
    "900 to 1200 °C in dry O2 and wet H2O on (100) and (111) silicon. The diffusion sweep runs ten "
    "C_B values from 1e14 to 1e17 cm^-3. At 1000 °C after 1 h on (100), wet H2O gives 389.5 nm "
    "against 38.7 nm dry.",
)

# 3. Theory: oxidation
slide = new_slide()
add_title(slide, "Theory: Deal-Grove oxidation")
add_callout(
    slide,
    Inches(0.55),
    Inches(1.38),
    Inches(12.2),
    Inches(0.95),
    ["x0^2/B + x0/(B/A) = t + τ"],
    25,
)
add_bullets(
    slide,
    [
        "Deal-Grove linear-parabolic relation: B is the parabolic rate constant, B/A is the linear rate constant, A = B/(B/A), and τ is the initial-oxide offset.",
        "Arrhenius rate constants: B = C1 exp(-E1/kT) and B/A = C2 exp(-E2/kT), with k = 8.62e-5 eV/K and T in kelvin.",
        "Orientation: (B/A)_111 = 1.68 (B/A)_100 and (B/A)_110 = 1.45 (B/A)_100. B and τ do not change with orientation. The tool implements (100) and (111) only.",
        "Small x0 is reaction-limited, x0 ≈ (B/A)(t + τ). Large x0 is diffusion-limited, x0 ≈ √(B(t + τ)).",
    ],
    Inches(0.65),
    Inches(2.62),
    Inches(12.0),
    Inches(4.0),
    18,
    space_after=14,
)
add_footer(slide, 3, "Source: report sections a and c")
add_notes(
    slide,
    3,
    "Oxide thickness follows the Deal-Grove relation, x0^2/B + x0/(B/A) = t + τ. The parabolic "
    "constant B and the linear constant B/A follow Arrhenius forms in temperature. On (111) "
    "silicon the linear constant is 1.68 times the (100) value, while B and τ stay unchanged. "
    "That raises the thin-oxide branch. For small x0 the relation is reaction-limited and for "
    "large x0 it is diffusion-limited. The kernel uses the D04 slide 13 table rows and the "
    "slide 16 Arrhenius fits, and records the inferred 5 to 15 % spread between them.",
)

# 4. Theory: diffusion and budget
slide = new_slide()
add_title(slide, "Theory: two-step dopant diffusion")
add_callout(
    slide,
    Inches(0.55),
    Inches(1.36),
    Inches(12.2),
    Inches(1.55),
    [
        "erfc predep: C(x,t) = C_s erfc(x/(2√(Dt))),   Q = 2 C_s √(Dt/π)",
        "Gaussian drive-in: C(x,t) = Q/√(πDt) exp[-(x/(2√(Dt)))^2]",
        "Thermal budget: (Dt)_eff = Σ D_i t_i,   √((Dt)_eff)",
    ],
    20,
)
add_bullets(
    slide,
    [
        "Junction conditions: C_B/C_s = erfc(x_j/(2√(D1 t1))) for predeposition and C_B = C(0,t) exp[-(x_j/(2√(D2 t2)))^2] for drive-in.",
        "Diffusivity D = D0 exp(-EA/kT). The D0 and EA pairs are B 1.0 cm^2/s, 3.5 eV; P 4.70 cm^2/s, 3.68 eV; As 9.17 cm^2/s, 3.99 eV.",
        "Assumptions: intrinsic diffusion, semi-infinite wafer, constant D over a step, no dopant loss through the surface.",
        "High background concentration, field-enhanced diffusion and polysilicon grain-boundary diffusion sit outside this intrinsic kernel.",
    ],
    Inches(0.65),
    Inches(3.25),
    Inches(12.0),
    Inches(3.4),
    18,
    space_after=13,
)
add_footer(slide, 4, "Source: report sections a and c")
add_notes(
    slide,
    4,
    "Predeposition is a constant-source erfc profile, C(x,t) = C_s erfc(x/(2 sqrt(Dt))), with "
    "dose Q = 2 C_s sqrt(Dt/pi). Drive-in is a limited-source Gaussian, C(x,t) = Q/sqrt(pi Dt) "
    "exp[-(x/(2 sqrt(Dt)))^2]. The junction sits where the profile equals C_B. The thermal "
    "budget is (Dt)_eff = sum D_i t_i, and sqrt((Dt)_eff) is the effective diffusion length. "
    "D follows the Arrhenius form D0 exp(-EA/kT), with the B, P and As constants from Plummer "
    "Table 7.3 and Deck 05 slide 20.",
)

# 5. Set A
slide = new_slide()
add_title(slide, "Set A: five parameters")
cards = [
    ("1  Temperature", "T, 900 to 1200 °C in the sweeps"),
    ("2  Ambient", "dry O2 or wet H2O"),
    ("3  Orientation", "(100) or (111) silicon"),
    ("4  Dopant species", "B, P or As"),
    ("5  Background", "C_B from 1e14 to 1e17 cm^-3"),
]
card_w = Inches(2.24)
gap = Inches(0.15)
left0 = Inches(0.55)
for i, (heading, value) in enumerate(cards):
    left = left0 + i * (card_w + gap)
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(1.75), card_w, Inches(3.55))
    shape.fill.solid()
    shape.fill.fore_color.rgb = PALE
    shape.line.color.rgb = LINE
    shape.line.width = Pt(0.75)
    shape.shadow.inherit = False
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = Inches(0.16)
    frame.margin_right = Inches(0.12)
    frame.margin_top = Inches(0.35)
    frame.margin_bottom = Inches(0.2)
    p1 = frame.paragraphs[0]
    r1 = p1.add_run()
    r1.text = heading
    r1.font.name = FONT
    r1.font.size = Pt(15)
    r1.font.bold = True
    r1.font.color.rgb = TEAL
    p2 = frame.add_paragraph()
    p2.space_before = Pt(18)
    r2 = p2.add_run()
    r2.text = value
    r2.font.name = FONT
    r2.font.size = Pt(19)
    r2.font.color.rgb = NAVY
add_text(
    slide,
    Inches(0.65),
    Inches(5.8),
    Inches(12.0),
    Inches(0.5),
    "Every oxidation and diffusion result in this talk uses these five conditions.",
    18,
    MUTED,
)
add_footer(slide, 5, "Source: report Table I; #78 resolution on the five parameters")
add_notes(
    slide,
    5,
    "We fix one parameter set, Set A. Temperature T, ambient dry O2 or wet H2O, orientation "
    "(100) or (111), dopant species B, P or As, and background concentration C_B from 1e14 to "
    "1e17 cm^-3. Every result that follows uses these five conditions.",
)

# 6. Methods and tool
slide = new_slide()
add_title(slide, "Methods: six-parameter CLI and Tkinter GUI")
add_bullets(
    slide,
    [
        "Package fabsim with three kernels: fabsim.oxidation, fabsim.diffusion and fabsim.drivein.",
        "Six parameter groups: temperature, time and sequence, dry or wet ambient, orientation, species with C_B, and initial oxide x_i through τ.",
        "Oxidation flags: --ambient, --temperature-c, --orientation, --rate-model, --initial-oxide-nm, and --thickness-nm or --time-h.",
        "Multi-leg sequence: --step AMBIENT:TEMP_C:TIME_H, repeatable.",
        "Diffusion flags: --species, --background-cm3, --surface-cm3, --predep-temp-c, --predep-time-s, --drivein-temp-c, --drivein-time-s, --dose-cm2.",
        "Thermal budget: --budget-step TEMP_C:TIME_S, repeatable.",
        "GUI: python -m fabsim --gui opens a Tkinter window with six input groups and four outputs: oxide thickness, profile table, junction depth and thermal budget.",
        "GUI dopant panel: fixed C_s = 1.3e20 cm^-3 erfc predeposition profile at the last leg temperature, not a two-step Gaussian drive-in.",
        "Suite: 220 tests pass with uv run pytest -q.",
    ],
    Inches(0.6),
    Inches(1.32),
    Inches(7.35),
    Inches(5.6),
    14,
    space_after=7,
)
code_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.22), Inches(1.38), Inches(4.55), Inches(5.35))
code_box.fill.solid()
code_box.fill.fore_color.rgb = RGBColor(0xF6, 0xF8, 0xFA)
code_box.line.color.rgb = LINE
code_box.line.width = Pt(0.75)
code_box.shadow.inherit = False
frame = code_box.text_frame
frame.word_wrap = True
frame.margin_left = Inches(0.18)
frame.margin_right = Inches(0.12)
frame.margin_top = Inches(0.2)
frame.margin_bottom = Inches(0.15)
code_lines = [
    "python -m fabsim --ambient dry \\",
    "  --temperature-c 1000 \\",
    "  --orientation 100 \\",
    "  --thickness-nm 100",
    "Time: 2.85 h",
    "",
    "# repeatable oxidation legs",
    "python -m fabsim --step dry:1000:0.5 \\",
    "  --step wet:1100:1.0",
    "",
    "# repeatable budget legs",
    "python -m fabsim --species B \\",
    "  --budget-step 900:600 \\",
    "  --budget-step 1100:3600",
    "",
    "# desktop window",
    "python -m fabsim --gui",
]
first = True
for line in code_lines:
    p = frame.paragraphs[0] if first else frame.add_paragraph()
    first = False
    p.space_after = Pt(2)
    run = p.add_run()
    run.text = line if line else " "
    run.font.name = MONO
    run.font.size = Pt(11)
    run.font.color.rgb = INK if not line.startswith("#") else MUTED
add_footer(slide, 6, "Source: report section d; README Tkinter GUI; pytest run in this branch")
add_notes(
    slide,
    6,
    "The package is fabsim with three kernels: oxidation, diffusion and drivein. The CLI "
    "python -m fabsim exposes six parameter groups. Oxidation takes --ambient, "
    "--temperature-c, --orientation, --rate-model, --initial-oxide-nm and --thickness-nm or "
    "--time-h. The --step AMBIENT:TEMP_C:TIME_H flag repeats for multi-leg recipes. Diffusion "
    "takes --species, --background-cm3, --predep-temp-c, --predep-time-s, --drivein-temp-c, "
    "--drivein-time-s and --dose-cm2. The --budget-step TEMP_C:TIME_S flag repeats for the "
    "thermal budget. python -m fabsim --gui opens a Tkinter window with six input groups and "
    "four outputs. The dopant panel shows a fixed C_s = 1.3e20 cm^-3 erfc predeposition "
    "profile at the last leg temperature, not a two-step Gaussian drive-in. The suite has "
    "220 passing tests.",
)

# 7. Oxidation results
slide = new_slide()
add_title(slide, "Oxidation results: ambient and orientation")
add_bullets(
    slide,
    [
        "Fig. 1 panel (a): oxide thickness after 1 h; panel (b): time to 100 nm dry or 500 nm wet, from 900 to 1200 °C.",
        f"Wet H2O grows faster: at 1000 °C on (100), {thickness(ox_wet_1000)} against {thickness(ox_dry_1000)} dry. At 1200 °C, {thickness(ox_wet_1200)} against {thickness(ox_dry_1200)} dry.",
        f"Orientation factor: (B/A)_111 = 1.68 (B/A)_100. At 1000 °C the (111) wafer gives {thickness(ox_dry_111_1000)} dry and {thickness(ox_wet_111_1000)} wet.",
        f"Hand check: 100 nm dry at 1000 °C on (100) takes {ox_dry_hand['Tool']} tool against {ox_dry_hand['Analytic']} analytic, offset {ox_dry_hand['Difference']} inside {ox_dry_hand['Tolerance']}.",
        "Lines use the Arrhenius fit with τ = 0. Open markers are the D04 slide 13 table rows; the inferred 5 to 15 % spread between the two sources stays recorded.",
    ],
    Inches(0.6),
    Inches(1.38),
    Inches(7.3),
    Inches(5.5),
    16,
    space_after=10,
)
add_figure(slide, FIGURES / "fig_oxidation.png")
add_footer(slide, 7, "Sources: report Fig. 1, Table II; figures/oxidation_sweep.csv rows T = 1000, 1200 °C")
add_notes(
    slide,
    7,
    "Fig. 1 shows the oxidation sweep. Panel (a) is thickness after 1 h and panel (b) is time "
    "to 100 nm dry or 500 nm wet. Wet oxidation is much faster: at 1000 °C on (100), 389.5 nm "
    "wet against 38.7 nm dry. At 1200 °C, 868.1 nm against 178.8 nm dry. Orientation changes "
    "the thickness because (B/A)_111 is 1.68 times (B/A)_100. At 1000 °C the (111) wafer reaches "
    "54.4 nm dry and 450.5 nm wet. The hand check is 100 nm dry oxide at 1000 °C on (100): the "
    "tool returns 2.854 h against the analytic 2.85 h, a +0.0039 h offset inside ±0.005 h. The "
    "lines use the Arrhenius fit with τ = 0, and the open markers are the tabulated rows; the "
    "inferred 5 to 15 % spread between them is recorded. "
    + HANDOVER,
)

# 8. Thermal budget
slide = new_slide()
add_title(slide, "Thermal budget: (Dt)_eff is dominated by the hottest step")
add_callout(
    slide,
    Inches(0.55),
    Inches(1.38),
    Inches(12.2),
    Inches(0.9),
    ["(Dt)_eff = Σ D_i t_i,   √((Dt)_eff) = 227.8 nm tool against 227 nm analytic"],
    22,
)
stats = [
    ("Analytic", "227 nm"),
    ("Tool", "227.8 nm"),
    ("Offset", "+0.75 nm"),
    ("Tolerance", "±1 nm"),
]
stat_w = Inches(2.85)
stat_gap = Inches(0.25)
for i, (label, value) in enumerate(stats):
    left = Inches(0.55) + i * (stat_w + stat_gap)
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(2.58), stat_w, Inches(1.15))
    shape.fill.solid()
    shape.fill.fore_color.rgb = PALE
    shape.line.color.rgb = LINE
    shape.line.width = Pt(0.75)
    shape.shadow.inherit = False
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_top = Inches(0.1)
    frame.margin_bottom = Inches(0.08)
    p1 = frame.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    r1 = p1.add_run()
    r1.text = label
    r1.font.name = FONT
    r1.font.size = Pt(13)
    r1.font.color.rgb = MUTED
    p2 = frame.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run()
    r2.text = value
    r2.font.name = FONT
    r2.font.size = Pt(24)
    r2.font.bold = True
    r2.font.color.rgb = NAVY
add_bullets(
    slide,
    [
        "Deck 05 boron recipe: C_B = 1e16 cm^-3, predeposition at 900 °C for 600 s, drive-in at 1100 °C for 3600 s.",
        "D is exponential in 1/T, so the highest-temperature step contributes most of the budget. The 1100 °C drive-in holds " + thermal_share() + " of (Dt)_eff.",
        "At constant temperature the sum is (Dt)_eff = D(T) Σ t_i. The kernel computes the sum over (temperature, time) steps for one species.",
        "The offset +0.75 nm is inside the ±1 nm Table II tolerance. Every hand-check row stays inside its tolerance.",
    ],
    Inches(0.65),
    Inches(4.0),
    Inches(12.0),
    Inches(2.7),
    18,
    space_after=10,
)
add_footer(slide, 8, "Sources: report Table II; figures/diffusion_results.md Table 1, Drive-in step share row")
add_notes(
    slide,
    8,
    "The thermal budget of a sequence is (Dt)_eff = sum D_i t_i. For the Deck 05 boron recipe, "
    "900 °C for 600 s then 1100 °C for 3600 s, sqrt((Dt)_eff) is 227.8 nm from the tool against "
    "227 nm analytic. The offset is +0.75 nm against the Table II tolerance of ±1 nm. Because D "
    "is exponential in 1/T, the highest-temperature step dominates: the 1100 °C drive-in holds "
    "99.9 % of (Dt)_eff. At constant temperature the sum is D(T) times total time.",
)

# 9. Two-step profiles
slide = new_slide()
add_title(slide, "Two-step profiles: Deck 05 boron and the sweep recipes")
add_bullets(
    slide,
    [
        "Fig. 2 panel (a): Deck 05 boron at C_B = 1e16 cm^-3. Predeposition at 900 °C for 600 s with C_s = 1.3e20 cm^-3, then drive-in at 1100 °C for 3600 s with the inherited dose Q.",
        f"Tool values: D(B, 900 °C) = {DECK_D} cm^2/s, Q = {DECK_Q} cm^-2, predeposition x_j = {DECK_XJ_PREDEP}, drive-in C(0,t) = {DECK_C0} cm^-3, drive-in x_j = {DECK_XJ_DRIVEIN}.",
        "Panel (b): sweep recipes for B, P and As. B and P predeposit at 900 °C for 600 s with C_s = 1.20e20 and 7.00e20 cm^-3; As predeposits at 1100 °C with C_s = 2.00e21 cm^-3 because Fig. 7.4 has no As C_s below 1100 °C.",
        "Drive-in runs at 1100 °C for B and P and at 1200 °C for As, 3600 s each. Predeposition doses are 1.01193e14, 5.25532e14 and 8.01492e15 cm^-2 for B, P and As.",
        f"Validity ratio √(D1 t1)/√(D2 t2): B {recipe_ratio('B')}, P {recipe_ratio('P')}, As {recipe_ratio('As')}. The As drive-in sits furthest from the shallow-source assumption.",
    ],
    Inches(0.6),
    Inches(1.38),
    Inches(7.25),
    Inches(5.55),
    15,
    space_after=9,
)
add_figure(slide, FIGURES / "fig_diffusion_profiles.png")
add_footer(slide, 9, "Sources: report Fig. 2; figures/diffusion_sweep.csv row deck05_handcheck; diffusion_results.md Table 2")
add_notes(
    slide,
    9,
    "Fig. 2 shows the two-step profiles. Panel (a) is the Deck 05 boron example at C_B = 1e16 "
    "cm^-3: a 900 °C, 600 s predeposition with C_s = 1.3e20 cm^-3, then a 1100 °C, 3600 s "
    "drive-in with the inherited dose. The tool gives D(B, 900 °C) = 9.30836e-16 cm^2/s, "
    "Q = 1.09625e14 cm^-2, a predeposition junction of 41.79 nm, a drive-in surface "
    "concentration of 2.71708e18 cm^-3, and a drive-in junction of 1.078 µm. Panel (b) is the "
    "sweep recipes. B and P predeposit at 900 °C, As at 1100 °C because Plummer Fig. 7.4 plots "
    "no As C_s below 1100 °C. The predeposition doses are 1.01193e14, 5.25532e14 and "
    "8.01492e15 cm^-2 for B, P and As. The validity ratio sqrt(D1 t1)/sqrt(D2 t2) is 0.03283 "
    "for B, 0.02884 for P and 0.130 for As, so the As drive-in departs furthest from the "
    "shallow-source assumption.",
)

# 10. Junction depth vs C_B
slide = new_slide()
add_title(slide, "Junction depth falls as background concentration rises")
add_bullets(
    slide,
    [
        "Fig. 3: predeposition junction depth in nm and drive-in junction depth in µm, over ten log-spaced C_B values from 1e14 to 1e17 cm^-3 for the sweep recipes.",
        f"Boron drive-in depth falls from {B_14} at 1e14 cm^-3 to {B_17} at 1e17 cm^-3.",
        f"Arsenic drive-in depth falls from {AS_14} to {AS_17}; phosphorus falls from {P_14} to {P_17}.",
        f"The As curve sits deepest because its predeposition runs at 1100 °C and its drive-in at 1200 °C. Predeposition depths are {AS_PREDEP_14} to {AS_PREDEP_17} for As.",
        "The open star is the Deck 05 hand check at C_s = 1.3e20 cm^-3, kept separate from the sweep rows that use C_s = 1.20e20 cm^-3. At C_B = 1e16 the gap is 41.584 nm and 1.07008 µm sweep against 41.79 nm and 1.078 µm hand check.",
    ],
    Inches(0.6),
    Inches(1.38),
    Inches(7.25),
    Inches(5.55),
    15,
    space_after=9,
)
add_figure(slide, FIGURES / "fig_diffusion_junction.png")
add_footer(slide, 10, "Sources: report Fig. 3, Table 3; figures/diffusion_sweep.csv rows case = sweep")
add_notes(
    slide,
    10,
    "Fig. 3 plots junction depth against C_B over ten log-spaced values from 1e14 to 1e17 cm^-3. "
    "Panel (a) is predeposition depth in nm and panel (b) is drive-in depth in µm. As C_B rises, "
    "the junction shallows. For B the drive-in depth falls from 1.45 µm to 0.817 µm; for As, "
    "from 2.07 µm to 1.487 µm. P falls from 1.58259 µm to 1.01680 µm. The As curve sits deepest "
    "because its predeposition runs at 1100 °C and its drive-in at 1200 °C. The open star is "
    "the Deck 05 hand check at C_s = 1.3e20 cm^-3, kept separate from the sweep rows that use "
    "C_s = 1.20e20 cm^-3. At C_B = 1e16 that explains the gap: the sweep B point is 41.584 nm "
    "and 1.07008 µm against the hand check 41.79 nm and 1.078 µm.",
)

# 11. Hand-check
slide = new_slide()
add_title(slide, "Hand-check: Deck 05 boron arithmetic")
rows_data = [
    ("Predep junction x_j", "x_j = 2√(D1 t1) erfc^-1(C_B/C_s)", hand_xj),
    ("Predep dose Q", "Q = 2 C_s √(D1 t1/π)", hand_q),
    ("Drive-in junction x_j", "x_j = 2√(D2 t2) √ln(C(0,t)/C_B)", hand_drivein),
    ("Thermal budget", "√(D1 t1 + D2 t2)", hand_budget),
]
table_shape = slide.shapes.add_table(5, 6, Inches(0.55), Inches(1.38), Inches(12.23), Inches(3.35))
table = table_shape.table
widths = [2.05, 4.05, 1.55, 1.7, 1.55, 1.33]
for i, w in enumerate(widths):
    table.columns[i].width = Inches(w)
table.rows[0].height = Inches(0.45)
for r in range(1, 5):
    table.rows[r].height = Inches(0.72)
headers = ["Quantity", "Arithmetic", "Analytic", "Tool", "Offset", "Tolerance"]
for c, text in enumerate(headers):
    cell = table.cell(0, c)
    cell.fill.solid()
    cell.fill.fore_color.rgb = NAVY
    cell.margin_left = Inches(0.06)
    cell.margin_right = Inches(0.05)
    cell.margin_top = Inches(0.04)
    cell.margin_bottom = Inches(0.03)
    frame = cell.text_frame
    frame.word_wrap = True
    p = frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT if c < 2 else PP_ALIGN.RIGHT
    run = p.add_run()
    run.text = text
    run.font.name = FONT
    run.font.size = Pt(13)
    run.font.bold = True
    run.font.color.rgb = WHITE
for r, (quantity, arithmetic, record) in enumerate(rows_data, start=1):
    values = [
        quantity,
        arithmetic,
        record["Analytic"],
        record["Tool"],
        record["Difference"],
        record["Tolerance"],
    ]
    for c, text in enumerate(values):
        cell = table.cell(r, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = PALE if r % 2 == 0 else WHITE
        cell.margin_left = Inches(0.06)
        cell.margin_right = Inches(0.05)
        cell.margin_top = Inches(0.04)
        cell.margin_bottom = Inches(0.03)
        frame = cell.text_frame
        frame.word_wrap = True
        p = frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c < 2 else PP_ALIGN.RIGHT
        run = p.add_run()
        run.text = text
        run.font.name = FONT
        run.font.size = Pt(11 if c == 1 else 12)
        run.font.bold = c == 0
        run.font.color.rgb = INK
add_bullets(
    slide,
    [
        "Recipe: B into n-type silicon, C_B = 1e16 cm^-3, C_s = 1.3e20 cm^-3. Predeposition at 900 °C for 600 s with D1 = 9.3e-16 cm^2/s; drive-in at 1100 °C for 3600 s with D2 = 1.43e-13 cm^2/s.",
        "Offset is tool minus analytic. The largest relative offset in the 13-row cross-check is 0.84 % on the drive-in C(0,t): 2.74e18 cm^-3 hand against 2.71708e18 cm^-3 tool.",
        "Every row of Table II is inside its tolerance. The six hand checks cover oxidation and diffusion.",
    ],
    Inches(0.65),
    Inches(5.02),
    Inches(12.0),
    Inches(1.95),
    15,
    space_after=7,
)
add_footer(slide, 11, "Source: report Table II; figures/diffusion_results.md Table 1, Drive-in C(0,t) row (0.84 %)")
add_notes(
    slide,
    11,
    "This is the one hand-check slide, Deck 05 boron only. The recipe is B into n-type silicon "
    "with C_B = 1e16 cm^-3 and C_s = 1.3e20 cm^-3. The 900 °C, 600 s predeposition uses "
    "D1 = 9.3e-16 cm^2/s. The erfc junction gives 41.8 nm analytic against 41.79 nm tool, offset "
    "-0.013 nm inside ±0.05 nm. The dose Q = 2 C_s sqrt(D1 t1/pi) gives 1.1e14 cm^-2 analytic "
    "against 1.096e14 cm^-2 tool, offset -3.7e11 inside ±5e12. The 1100 °C, 3600 s drive-in uses "
    "D2 = 1.43e-13 cm^2/s. The Gaussian junction gives 1.076 µm analytic against 1.078 µm tool, "
    "offset +0.0018 µm inside ±0.005 µm. The thermal budget sqrt(D1 t1 + D2 t2) gives 227 nm "
    "analytic against 227.8 nm tool, offset +0.75 nm inside ±1 nm. Every row is inside "
    "tolerance. The largest relative offset in the 13-row cross-check is 0.84 % on the drive-in "
    "C(0,t), 2.74e18 hand against 2.71708e18 cm^-3 tool.",
)

# 12. Conclusion
slide = new_slide()
add_title(slide, "Conclusion")
add_bullets(
    slide,
    [
        "fabsim implements the closed-form Deal-Grove relation, erfc predeposition, Gaussian drive-in and thermal-budget sum in three Python kernels.",
        "Oxidation sweep: at 1000 °C after 1 h on (100), wet H2O grows 389.5 nm against 38.7 nm dry; at 1200 °C, 868.1 nm against 178.8 nm. The (111) wafer grows 54.4 nm dry and 450.5 nm wet because its linear rate constant is 1.68 times the (100) value.",
        "Diffusion sweep: boron drive-in depth falls from 1.44899 µm at 1e14 cm^-3 to 0.81721 µm at 1e17 cm^-3; arsenic falls from 2.06714 µm to 1.48720 µm.",
        "Six hand checks agree within tolerance and 13 cross-checks stay inside 1 % relative tolerance.",
        "Limits: one dimension, constant intrinsic diffusivity, no dopant loss or segregation at the oxide, semi-infinite wafer.",
        "Recorded source differences: D04 slide 13 table against slide 16 fit by an inferred 5 to 15 %; Deck 05 C_s = 1.3e20 cm^-3 against Plummer Fig. 7.4 1.20e20 cm^-3; As validity ratio 0.130 against 0.03283 for B and 0.02884 for P.",
    ],
    Inches(0.65),
    Inches(1.38),
    Inches(12.0),
    Inches(5.55),
    16,
    space_after=10,
)
add_footer(slide, 12, "Source: report section f")
add_notes(
    slide,
    12,
    "fabsim implements the Deal-Grove relation, erfc predeposition, Gaussian drive-in and "
    "thermal-budget sum in three kernels. The oxidation sweep shows wet H2O grows 389.5 nm "
    "against 38.7 nm dry after 1 h at 1000 °C on (100), and the (111) wafer grows faster "
    "because its linear rate constant is 1.68 times larger. The boron drive-in depth falls from "
    "1.44899 µm to 0.81721 µm and arsenic from 2.06714 µm to 1.48720 µm across C_B. All six "
    "hand checks stay inside tolerance and all 13 cross-checks stay within 1 %. Limits remain "
    "one dimension, constant intrinsic D, no dopant loss or segregation at the oxide, and a "
    "semi-infinite wafer. Source differences stay recorded: the inferred D04 table against fit spread, "
    "the Deck 05 C_s against Fig. 7.4, and the As 0.130 validity ratio.",
)

# 13. References
slide = new_slide()
add_title(slide, "References")
references = [
    '[1] B. E. Deal and A. S. Grove, "General Relationship for the Thermal Oxidation of Silicon," Journal of Applied Physics, vol. 36, no. 12, pp. 3770-3778, Dec. 1965, doi: 10.1063/1.1713945.',
    "[2] J. D. Plummer, M. D. Deal, and P. B. Griffin, Silicon VLSI Technology: Fundamentals, Practice and Modeling. Upper Saddle River, NJ: Prentice Hall, 2000.",
    '[3] D. Hah, "4. Oxidation," EE4005 Nano- and Micro-Scale System Design, Fall 2026-2027, deck 04, 28 slides, AGU, 2026.',
    '[4] D. Hah, "5. Dopant introduction," EE4005 Nano- and Micro-Scale System Design, Fall 2026-2027, deck 05, 64 slides, AGU, 2026.',
    '[5] EE4005 Nano- and Micro-Scale System Design, "In-class work #4: predeposition and drive-in design," Fall 2026-2027, AGU, issued Nov. 30, 2026.',
    '[6] R. B. Fair, "Concentration Profiles of Diffused Dopants in Silicon," in Impurity Doping Processes in Silicon, F. F. Y. Wang, Ed. Amsterdam, The Netherlands: North-Holland, 1981, pp. 315-442, doi: 10.1016/B978-0-444-86095-8.50012-4.',
]
add_bullets(slide, references, Inches(0.65), Inches(1.38), Inches(12.0), Inches(5.55), 13.5, space_after=10)
add_footer(slide, 13, "Source: report References [1]-[6]")
add_notes(
    slide,
    13,
    "The report references are listed here: Deal and Grove, Plummer, Deal and Griffin, deck 04, "
    "deck 05, in-class work #4, and Fair. Thank you. We can take questions.",
)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(str(OUTPUT))
print(f"Wrote {OUTPUT} with {len(prs.slides)} slides")
