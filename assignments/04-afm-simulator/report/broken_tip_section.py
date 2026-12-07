"""Appendix B: the broken-tip discussion, as pages that join the report.

The brief's second graded clause (5 of the 10 points) asks what an AFM image
looks like before and after the tip breaks, and how the sharpness of the tip
changes. The report that answers the first clause — ``generate_pdf_report.py``
and the seven sections it builds — belongs to Mert, and this map does not edit
it. So the answer is built here, beside it, and appended after it:

    report/broken_tip.py            the study (task #50): six runs, one surface
    report/tables/broken_tip.csv    the study's numbers, machine-readable
    report/figures/*.png            the study's two figures
    report/broken_tip_section.py    this module: the pages that read the study

Nothing in the appendix is typed by hand. The prose is assembled from the
study's table, its constants and its inputs, and every number that reaches the
page is registered in a ledger with its source before it is rendered. The
``check`` command walks the built PDF's text layer and fails if a number on the
page is not in the ledger, or a registered number is no longer on the page.
That is what keeps the sentences from drifting away from the numbers after the
study is rerun.

Sources, all committed:

  report/tables/broken_tip.csv   the six runs: Ra, Rt, dz bias, dz RMSE,
                                 smallest resolved feature, per mode and radius
  report/broken_tip.py           SEED, RADII_NM, CONE_HALF_ANGLE_DEG, and the
                                 inputs every run shares; imported, not retyped
  afmsim/tip.py                  sharpness_label and the boundary it turns at
  docs/brief_intake.md           the clause, quoted from the record of Canvas
  10.6028/jres.102.030           Villarrubia: the image is the surface dilated
                                 by the tip (abstract read 2026-12-07)

Commands, run from ``assignments/04-afm-simulator``:

    uv run python report/broken_tip_section.py pages
        Build the appendix alone: report/broken_tip_appendix.pdf

    uv run python report/broken_tip_section.py flow
        Build the appendix with the report's page numbers continuing, merge it
        after Appendix A, and record the merged document's sections in
        report/broken_tip_sections.json

    uv run python report/broken_tip_section.py check [--pdf PATH]
        Audit the appendix's text inside a standalone or a merged PDF; exit 1
        on any missing heading, missing clause, unregistered number, or
        registered number that is no longer printed.

``flows`` writes a preview of the single file. The submitted single file, its
recorded path and its md5 belong to ticket #53, which owns that merge; this
module supplies the pages and the section map.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import pathlib
import re
import sys
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
ASSIGNMENT_ROOT = HERE.parent
if str(ASSIGNMENT_ROOT) not in sys.path:  # runnable as a plain script
    sys.path.insert(0, str(ASSIGNMENT_ROOT))

# Importing the report generator registers the DejaVu fonts and, with
# rl_config.invariant, makes reportlab's output reproducible: two builds of the
# same pages are byte-identical, so the committed PDF can be checked by md5.
from report import generate_pdf_report as base_report  # noqa: E402
from report import broken_tip as study  # noqa: E402
from report.check_pdf import REQUIRED_SECTIONS as BASE_SECTIONS  # noqa: E402
from afmsim.tip import sharpness_label  # noqa: E402

from pypdf import PdfReader, PdfWriter  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.pagesizes import letter  # noqa: E402
from reportlab.pdfgen import canvas  # noqa: E402
from reportlab.platypus import (  # noqa: E402
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)

APPENDIX_TITLE = "Appendix B: Broken Tip During Imaging, Before and After"
TABLE_HEADERS = (
    "R_tip (nm)",
    "Ra (nm)",
    "Rt (nm)",
    "dz bias (nm)",
    "dz RMSE (nm)",
    "Resolved feature (nm)",
)
APPENDIX_HEADINGS = (
    "B.1 The clause, as the brief words it",
    "B.2 The short answer",
    "B.3 What is held fixed",
    "B.4 The six runs the answer rests on",
    "B.5 Sharpness: one number, and what moves with it",
    "B.6 Model output and literature expectation, kept apart",
    "B.7 What this appendix does not model",
    "B.8 Status of the decision",
)

STUDY_CSV = HERE / "tables" / "broken_tip.csv"
STUDY_MD = HERE / "tables" / "broken_tip.md"
BRIEF_INTAKE = ASSIGNMENT_ROOT / "docs" / "brief_intake.md"
BASE_PDF = HERE / "Assignment_4_AFM_Simulator_Report.pdf"
PAGES_PDF = HERE / "broken_tip_appendix.pdf"
MERGED_PREVIEW = HERE / "Assignment_4_AFM_Simulator_Report_with_appendix_B.pdf"
SECTION_MAP = HERE / "broken_tip_sections.json"
FIGURE_DIR = HERE / "figures"

MODES = ("contact", "noncontact")
MODE_TITLE = {"contact": "Contact mode", "noncontact": "Non-contact mode"}
CITATIONS = {
    2: "Johnson, the report's second reference",
    3: "Villarrubia, the report's third reference",
}
FOOTER_TITLE = base_report.FOOTER_TITLE
PAGE_TITLE = base_report.REPORT_TITLE
MARGINS = {"leftMargin": 50, "rightMargin": 50, "topMargin": 48, "bottomMargin": 48}


# --------------------------------------------------------------------------
# the study, read from its committed table
# --------------------------------------------------------------------------


class Run:
    """One row of the study: one mode, one tip radius, one deterministic scan."""

    __slots__ = ("mode", "radius_nm", "label", "ra_nm", "rt_nm", "bias_nm", "rmse_nm", "feature_nm")

    def __init__(self, mode, radius_nm, label, ra_nm, rt_nm, bias_nm, rmse_nm, feature_nm):
        self.mode = mode
        self.radius_nm = radius_nm
        self.label = label
        self.ra_nm = ra_nm
        self.rt_nm = rt_nm
        self.bias_nm = bias_nm
        self.rmse_nm = rmse_nm
        self.feature_nm = feature_nm

    def __repr__(self) -> str:
        return f"Run({self.mode}, {self.radius_nm} nm)"


CSV_FIELDS = (
    "mode",
    "R_tip_nm",
    "tip_label",
    "Ra_meas_nm",
    "Rt_meas_nm",
    "dz_bias_nm",
    "dz_rmse_nm",
    "min_feature_nm",
)


def load_study(path: pathlib.Path = STUDY_CSV) -> dict[tuple[str, float], Run]:
    """Read the study's six runs and refuse a table the sentences cannot match.

    The appendix writes "Ra falls, the resolved feature grows, the error rises"
    in both modes. Those are relations, not just numbers, so the relations are
    checked here: a rerun that flattens or reverses one of them stops the build
    instead of printing a sentence the table contradicts.
    """
    if not path.exists():
        raise SystemExit(f"missing study table {path}; run report/broken_tip.py first")
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != CSV_FIELDS:
            raise SystemExit(f"{path}: unexpected columns {reader.fieldnames}")
        runs: dict[tuple[str, float], Run] = {}
        for row in reader:
            run = Run(
                mode=row["mode"],
                radius_nm=float(row["R_tip_nm"]),
                label=row["tip_label"],
                ra_nm=float(row["Ra_meas_nm"]),
                rt_nm=float(row["Rt_meas_nm"]),
                bias_nm=float(row["dz_bias_nm"]),
                rmse_nm=float(row["dz_rmse_nm"]),
                feature_nm=float(row["min_feature_nm"]),
            )
            runs[(run.mode, run.radius_nm)] = run

    expected = {(mode, radius) for mode in MODES for radius in study.RADII_NM}
    if set(runs) != expected:
        raise SystemExit(f"{path}: expected {sorted(expected)}, found {sorted(runs)}")

    for mode in MODES:
        ordered = [runs[(mode, radius)] for radius in study.RADII_NM]
        for field, falls in (("ra_nm", True), ("rt_nm", True), ("feature_nm", False),
                             ("bias_nm", False), ("rmse_nm", False)):
            values = [getattr(run, field) for run in ordered]
            monotone = all(a > b for a, b in zip(values, values[1:])) if falls else all(
                a < b for a, b in zip(values, values[1:])
            )
            if not monotone:
                raise SystemExit(
                    f"{path}: {mode} {field} is not monotone in R_tip ({values}); "
                    "the appendix's sentences assume it is"
                )
    return runs


def sharpness_boundary_nm() -> float:
    """The radius where ``sharpness_label`` stops saying "Moderate".

    Bisection on the label function itself, so the number printed in the
    appendix is read from the code rather than typed beside it.
    """
    lo, hi = 5.0, 100.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if sharpness_label(mid) == sharpness_label(hi):
            hi = mid
        else:
            lo = mid
    return round(hi, 6)


# --------------------------------------------------------------------------
# numbers: registered before they are printed, then audited in the built PDF
# --------------------------------------------------------------------------


class Claim:
    __slots__ = ("claim_id", "token", "unit", "kind", "source")

    def __init__(self, claim_id: str, token: str, unit: str, kind: str, source: str):
        self.claim_id = claim_id
        self.token = token
        self.unit = unit
        self.kind = kind
        self.source = source

    def as_dict(self) -> dict:
        return {
            "claim_id": self.claim_id,
            "value": self.token,
            "unit": self.unit,
            "kind": self.kind,
            "source": self.source,
        }


class Ledger:
    """Every number the appendix prints, with where it came from.

    ``add`` returns the string to put in the prose ("8.93 nm"), so a sentence
    cannot carry a number that did not pass through the ledger.
    """

    def __init__(self) -> None:
        self.claims: list[Claim] = []

    def add(self, claim_id: str, value, decimals: int, unit: str, kind: str, source: str) -> str:
        token = f"{value:.{decimals}f}" if decimals else f"{value:.0f}"
        if any(claim.claim_id == claim_id for claim in self.claims):
            raise SystemExit(f"claim id printed twice: {claim_id}")
        self.claims.append(Claim(claim_id, token, unit, kind, source))
        return f"{token} {unit}".strip()

    def tokens(self) -> Counter:
        return Counter(claim.token for claim in self.claims)

    def find(self, claim_id: str) -> Claim:
        for claim in self.claims:
            if claim.claim_id == claim_id:
                return claim
        raise KeyError(claim_id)


def clause_text() -> tuple[str, str]:
    """The graded clause, read out of the record rather than retyped.

    Returns the clause and the file it came from. ``docs/brief_intake.md``
    quotes the Canvas item verbatim; taking the text from there means a typo
    cannot enter the appendix.
    """
    if not BRIEF_INTAKE.exists():
        raise SystemExit(f"missing {BRIEF_INTAKE}; the clause is quoted from it")
    for line in BRIEF_INTAKE.read_text(encoding="utf-8").splitlines():
        if line.startswith("> -(5p) to discuss"):
            return line.removeprefix("> ").strip(), "docs/brief_intake.md"
    raise SystemExit(f"{BRIEF_INTAKE}: the second graded clause was not found")


def _ledger(runs: dict[tuple[str, float], Run]) -> Ledger:
    """Register every number the pages print, from the study's own sources."""
    ledger = Ledger()
    radii = study.RADII_NM
    before, middle, after = radii[0], radii[1], radii[-1]

    # inputs shared by every run (from the study's own input builder)
    inputs = study.base_inputs("contact", before)
    ledger.add("seed", study.SEED, 0, "", "input", "report/broken_tip.py SEED")
    ledger.add("scan", inputs.scan_size_nm, 0, "nm", "input", "broken_tip.base_inputs scan_size_nm")
    ledger.add("grid", inputs.grid_n, 0, "", "input", "broken_tip.base_inputs grid_n")
    ledger.add("nominal_ra", inputs.roughness_ra_nm, 1, "nm", "input", "broken_tip.base_inputs roughness_ra_nm")
    ledger.add("cone", inputs.cone_half_angle_deg, 0, "degrees", "input",
               "report/broken_tip.py CONE_HALF_ANGLE_DEG")
    ledger.add("contrast_pct", 100.0 * study.CONTRAST, 0, "%", "input",
               "report/broken_tip.py CONTRAST")
    ledger.add("boundary", sharpness_boundary_nm(), 1, "nm", "derived",
               "bisection on afmsim.tip.sharpness_label")
    ledger.add("points", 5, 0, "points", "document",
               "Canvas brief, two clauses at 5 points each (docs/brief_intake.md)")
    ledger.add("decision", 52, 0, "", "document", "issue #52, the physics decision")

    for mode in MODES:
        for radius in radii:
            run = runs[(mode, radius)]
            tag = f"{mode}/{radius:.0f}"
            ledger.add(f"{tag}/R", run.radius_nm, 0, "nm", "model", f"broken_tip.csv {tag} R_tip_nm")
            ledger.add(f"{tag}/Ra", run.ra_nm, 2, "nm", "model", f"broken_tip.csv {tag} Ra_meas_nm")
            ledger.add(f"{tag}/Rt", run.rt_nm, 2, "nm", "model", f"broken_tip.csv {tag} Rt_meas_nm")
            ledger.add(f"{tag}/bias", run.bias_nm, 2, "nm", "model", f"broken_tip.csv {tag} dz_bias_nm")
            ledger.add(f"{tag}/rmse", run.rmse_nm, 2, "nm", "model", f"broken_tip.csv {tag} dz_rmse_nm")
            ledger.add(f"{tag}/feature", run.feature_nm, 1, "nm", "model",
                       f"broken_tip.csv {tag} min_feature_nm")

    # a few differences and ratios, computed from the table's rounded values
    for mode in MODES:
        first = runs[(mode, before)]
        last = runs[(mode, after)]
        ledger.add(f"{mode}/dRa", first.ra_nm - last.ra_nm, 2, "nm", "derived",
                   f"broken_tip.csv {mode}: {before:.0f} nm Ra minus {after:.0f} nm Ra")
        ledger.add(f"{mode}/dRt", first.rt_nm - last.rt_nm, 2, "nm", "derived",
                   f"broken_tip.csv {mode}: {before:.0f} nm Rt minus {after:.0f} nm Rt")
        ledger.add(f"{mode}/feature_ratio", last.feature_nm / first.feature_nm, 1, "x", "derived",
                   f"broken_tip.csv {mode}: {after:.0f} nm feature / {before:.0f} nm feature")

    contact_before = runs[("contact", before)]
    ledger.add("before_R", radii[0], 0, "nm", "model", "broken_tip.py RADII_NM[0]")
    ledger.add("after_R", radii[-1], 0, "nm", "model", "broken_tip.py RADII_NM[-1]")
    ledger.add("contact/Ra_short_pct", 100.0 * (1.0 - runs[("contact", after)].ra_nm / contact_before.ra_nm),
               0, "%", "derived", "broken_tip.csv contact Ra: 1 - after/before")
    return ledger


# --------------------------------------------------------------------------
# the pages
# --------------------------------------------------------------------------


def _quote(text: str, styles: dict) -> Paragraph:
    style = base_report.ParagraphStyle(
        "ClauseQuote",
        parent=styles["body"],
        fontName="DejaVuSans-Oblique",
        leftIndent=14,
        rightIndent=14,
        spaceBefore=3,
        spaceAfter=5,
        textColor=colors.HexColor("#1b365d"),
    )
    return Paragraph(text.replace("&", "&amp;").replace("<", "&lt;"), style)


def _data_table(runs: dict[tuple[str, float], Run], styles: dict):
    header = [
        "Mode", "R_tip (nm)", "Class", "Ra (nm)", "Rt (nm)",
        "dz bias (nm)", "dz RMSE (nm)", "Resolved feature (nm)",
    ]
    body = [header]
    for mode in MODES:
        for radius in study.RADII_NM:
            run = runs[(mode, radius)]
            body.append([
                MODE_TITLE[mode].replace(" mode", ""),
                f"{run.radius_nm:.0f}",
                run.label,
                f"{run.ra_nm:.2f}",
                f"{run.rt_nm:.2f}",
                f"{run.bias_nm:+.2f}",
                f"{run.rmse_nm:.2f}",
                f"{run.feature_nm:.1f}",
            ])
    widths = [56, 44, 92, 46, 46, 54, 56, 88]
    return base_report.table(body, widths, styles)


def build_story(runs: dict[tuple[str, float], Run], ledger: Ledger) -> list:
    """The appendix as reportlab flowables, in the order it is read."""
    styles = base_report.styles()
    radii = study.RADII_NM
    before, middle, after = radii[0], radii[1], radii[-1]
    cb, ca = runs[("contact", before)], runs[("contact", after)]
    nb, na = runs[("noncontact", before)], runs[("noncontact", after)]
    clause, clause_source = clause_text()
    get = ledger.find

    story: list = []
    story.append(Paragraph(APPENDIX_TITLE, styles["h1"]))
    story.append(
        Paragraph(
            "This appendix answers the second graded clause of the brief. It does not change the "
            "simulator and it does not touch the report generator: <font face=\"Courier\">afmsim</font> "
            "is called with the tip apex radius as the variable, and the pages you are reading are "
            "built beside the report and appended after it. Every number below is produced by "
            "<font face=\"Courier\">report/broken_tip.py</font> and stored in "
            "<font face=\"Courier\">report/tables/broken_tip.csv</font>; the prose is assembled from "
            "that table, and <font face=\"Courier\">report/broken_tip_section.py check</font> fails if "
            "a number on this page is not in it.",
            styles["body"],
        )
    )

    # B.1 --------------------------------------------------------------
    story.append(Paragraph(APPENDIX_HEADINGS[0], styles["h2"]))
    story.append(_quote(f"“{clause}”", styles))
    story.append(
        Paragraph(
            f"Quoted from <font face=\"Courier\">{clause_source}</font>, which records the Canvas item "
            f"verbatim. The item carries {get('points').token} points, split evenly across its two "
            "clauses; this appendix is the half that asks about the broken tip.",
            styles["small"],
        )
    )

    # B.2 --------------------------------------------------------------
    story.append(Paragraph(APPENDIX_HEADINGS[1], styles["h2"]))
    story.append(
        Paragraph(
            "Before the break the apex radius is "
            f"{get('before_R').token} nm — "
            f"“{cb.label}” in the simulator's own classification — and the image of the fixed surface "
            f"reads Ra {get('contact/15/Ra').token} nm and Rt {get('contact/15/Rt').token} nm, with the "
            f"narrowest groove it still resolves at half its depth measuring "
            f"{get('contact/15/feature').token} nm. After the break the apex radius is "
            f"{get('after_R').token} nm and the same surface reads "
            f"Ra {get('contact/80/Ra').token} nm and Rt {get('contact/80/Rt').token} nm, and the "
            f"smallest feature resolved is {get('contact/80/feature').token} nm.",
            styles["body"],
        )
    )
    story.append(
        Paragraph(
            "So the image gets smoother and coarser at once. The height scale shrinks — Ra by "
            f"{get('contact/dRa').token} nm ({get('contact/Ra_short_pct').token} %), Rt by "
            f"{get('contact/dRt').token} nm — while the lateral scale grows: the narrowest feature the "
            f"run resolves at half depth is {get('contact/feature_ratio').token} times wider after the "
            "break than before it, so every groove narrower than that is now imaged at less than half "
            "its depth. The blunt apex also reads above the true surface rather than on it: the mean "
            f"error z_meas − z_real is positive for every tip radius and grows from "
            f"{get('contact/15/bias').token} nm to {get('contact/80/bias').token} nm, with RMSE "
            f"rising from {get('contact/15/rmse').token} nm to {get('contact/80/rmse').token} nm. The direction is the same in non-contact mode — Ra "
            f"{get('noncontact/15/Ra').token} nm falling to {get('noncontact/80/Ra').token} nm, the "
            f"resolved feature widening from {get('noncontact/15/feature').token} nm to "
            f"{get('noncontact/80/feature').token} nm — so the result is a property of the tip, not of "
            "the imaging mode.",
            styles["body"],
        )
    )

    # B.3 --------------------------------------------------------------
    story.append(Paragraph(APPENDIX_HEADINGS[2], styles["h2"]))
    story.append(
        Paragraph(
            "Before and after are the same surface, not two samples. Every run here shares one "
            f"simulated surface — seed {get('seed').token}, soft LDPE, a {get('scan').token} nm scan at "
            f"{get('grid').token} × {get('grid').token} pixels, nominal Ra {get('nominal_ra').token} nm "
            f"— and one shank half-angle of {get('cone').token} degrees. Only the apex radius moves. A "
            "difference between the two images therefore cannot come from a different sample, a "
            "different seed or a different scan size. The measured Ra of even the sharpest run is "
            f"{get('contact/15/Ra').token} nm against the {get('nominal_ra').token} nm the surface was "
            "asked for, so the tip's own smoothing error is present before any break: the after-image "
            "is not being compared against a perfect instrument.",
            styles["body"],
        )
    )

    # B.4 --------------------------------------------------------------
    story.append(Spacer(1, 10))
    story.append(Paragraph(APPENDIX_HEADINGS[3], styles["h2"]))
    story.append(
        Paragraph(
            "Six runs: two modes, three radii, and one fixed surface. The 'before' column is the "
            f"{before:.0f} nm run, the 'after' column the {after:.0f} nm run; "
            f"{middle:.0f} nm is shown because it is where the classification already changes.",
            styles["body"],
        )
    )
    story.append(_data_table(runs, styles))
    story.append(
        Paragraph(
            "Table B.1: the six runs of <font face=\"Courier\">report/broken_tip.py</font>, read here "
            "from <font face=\"Courier\">report/tables/broken_tip.csv</font>. dz = z_meas − z_real, so a "
            "positive bias means the image reads above the true surface. “Resolved feature” is the "
            "study's own definition: the narrowest straight groove one Ra deep that the run still "
            f"images at {get('contrast_pct').token} % of its depth, measured through the same mode "
            "function that produced the image beside it.",
            styles["caption"],
        )
    )

    # B.5 --------------------------------------------------------------
    story.append(Paragraph(APPENDIX_HEADINGS[4], styles["h2"]))
    story.append(
        Paragraph(
            "Sharpness is one number in this model, and it is the apex radius. "
            "<font face=\"Courier\">afmsim</font> labels it in words: "
            f"{before:.0f} nm is “{cb.label}”, and the label turns to “{ca.label}” above "
            f"{get('boundary').token} nm — a boundary this appendix reads by bisecting "
            "<font face=\"Courier\">sharpness_label</font> rather than typing. It is a label in this "
            "code, not a physical constant, and the label is the least interesting part: what changes "
            f"is every quantity in the table. At {middle:.0f} nm the tip is already “{runs[('contact', middle)].label}”, "
            f"the image already reads Ra {get('contact/40/Ra').token} nm and Rt "
            f"{get('contact/40/Rt').token} nm, and the resolved feature has already grown to "
            f"{get('contact/40/feature').token} nm. The {after:.0f} nm run is not a different regime, "
            "only further along the same one. In both modes the table is monotone in the radius — Ra "
            "and Rt down, dz bias and RMSE up, resolved feature up — and the module refuses to write "
            "these sentences if a rerun breaks that.",
            styles["body"],
        )
    )

    # figures: image above its caption, the same order the report uses; each pair
    # is kept together so a caption never lands on the page before its figure
    story.append(Spacer(1, 10))
    figure_one = [
        base_report.figure("broken_tip_before_after.png", width_mm=170),
        Paragraph(
            "Figure B.1: one surface, three tips, two modes. The left-hand panel is the true "
            "topography; the next three are what the simulator measured at "
            f"{before:.0f}, {middle:.0f} and {after:.0f} nm, and the last is the change between the "
            f"{after:.0f} nm and {before:.0f} nm images (red = the blunt tip reads higher). Same seed, "
            "same surface, same scan in every panel.",
            styles["caption"],
        ),
    ]
    story.append(KeepTogether(figure_one))
    story.append(Spacer(1, 12))
    figure_two = [
        base_report.figure("broken_tip_difference.png", width_mm=160),
        Paragraph(
            "Figure B.2: the simulator's own error, z_meas − z_real, at the three radii in both modes. "
            "The error is not noise: it is structured along the scan, largest where the surface turns "
            f"sharply, and it grows with the radius (bias {get('contact/15/bias').token} nm → "
            f"{get('contact/40/bias').token} nm → {get('contact/80/bias').token} nm in contact mode). A "
            "blunt tip loses the detail it cannot reach and reports a smoother, higher surface in its "
            "place.",
            styles["caption"],
        ),
    ]
    story.append(KeepTogether(figure_two))
    story.append(PageBreak())

    # B.6 --------------------------------------------------------------
    story.append(Paragraph(APPENDIX_HEADINGS[5], styles["h2"]))
    story.append(
        Paragraph(
            "<b>Model output — computed here, from this simulator, on this surface.</b> The numbers "
            "in the sections above are this study's, and they move the same way in both modes. In "
            f"contact mode Ra falls from {get('contact/15/Ra').token} nm to "
            f"{get('contact/80/Ra').token} nm, a drop of {get('contact/dRa').token} nm; Rt falls by "
            f"{get('contact/dRt').token} nm; the smallest resolved feature grows from "
            f"{get('contact/15/feature').token} nm to {get('contact/80/feature').token} nm, a factor of "
            f"{get('contact/feature_ratio').token}. In non-contact mode Ra falls from "
            f"{get('noncontact/15/Ra').token} nm to {get('noncontact/80/Ra').token} nm, a drop of "
            f"{get('noncontact/dRa').token} nm; Rt falls by {get('noncontact/dRt').token} nm; and the "
            f"resolved feature grows from {get('noncontact/15/feature').token} nm to "
            f"{get('noncontact/80/feature').token} nm, a factor of "
            f"{get('noncontact/feature_ratio').token}. The dz error rises with the radius in both. All "
            "of that is model output: a deterministic scan through a single-apex tip model, one seed, "
            "one material, no measured image behind it.",
            styles["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Literature expectation — what the references say, not what was computed here.</b> "
            "Probe images are, to the extent that tips are not perfectly sharp, only approximations of "
            "the surface: the standard treatment takes the tip–surface interaction as a geometrical "
            "exclusion, so the image is the surface <i>dilated</i> by the tip, and the distortions "
            "matter whenever the specimen carries features whose aspect ratio is comparable to the "
            f"tip's [{CITATIONS[3]}]. That fixes the direction and not the size — it says a blunter "
            "apex widens and fills features and can never sharpen an image, and it says nothing about "
            "how many nanometres a particular surface loses. In contact mode the elastic part of the "
            "response is the Hertzian contact of an apex of given radius, so the radius enters twice, "
            f"through the geometry and through the indentation [{CITATIONS[2]}]. The references are "
            "cited here for the shape of the expectation only: no number in this appendix is a "
            "literature value, and the predictive claim is the study's, not theirs.",
            styles["body"],
        )
    )

    # B.7 --------------------------------------------------------------
    story.append(Paragraph(APPENDIX_HEADINGS[6], styles["h2"]))
    story.append(
        Paragraph(
            "Everything in this section is a declaration of scope, so that a reader knows what the "
            "numbers above do not cover. None of it is simulated here and none of it is measured: each "
            "item is the behaviour a real instrument shows when the model's assumption fails.",
            styles["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Asymmetric break.</b> The model has one apex with one radius. A real break often "
            "leaves two or more asperities of unequal radius, which streak along the slow-scan axis and "
            "repeat features that are not there. Nothing above shows that, and a blunt symmetric tip is "
            "the milder outcome: an asymmetric break distorts more, not less. The numbers here are "
            "therefore a floor on the damage a break does, not a ceiling.",
            styles["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Double-tip ghosting.</b> Two apexes a few tens of nanometres apart image every feature "
            "twice, at the offset between them, and the two copies interfere where features are close. "
            "This model is single-apex and cannot produce it.",
            styles["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Wear over time.</b> Each run holds one radius for a whole scan. Real blunting is "
            "continuous while the tip scans, so a real after-image is not uniform: the apex at the end "
            "of a scan differs from the apex at the start, and the same feature is degraded differently "
            "depending on when it was imaged. The report's limitations section already declares "
            "blunting omitted from the equilibrium scan model; this appendix does not change that: it "
            "reads the same model at a grown radius and reports what that radius costs.",
            styles["body"],
        )
    )
    story.append(
        Paragraph(
            "Also outside this appendix: adhesion, plasticity and viscoelasticity, cantilever noise, "
            "feedback dynamics and drift — the report's own list of declared approximations. And the "
            "study is one seed, one material and one surface, so each number is one realisation, not a "
            "distribution; no error bar is quoted because none was measured.",
            styles["body"],
        )
    )

    # B.8 --------------------------------------------------------------
    story.append(Paragraph(APPENDIX_HEADINGS[7], styles["h2"]))
    story.append(
        Paragraph(
            "The physics decision is open: whether a broken tip is modelled as pure blunting (a larger "
            "apex radius) or as an asymmetric break with two apexes. This appendix takes the default "
            "and the milder reading, a blunter tip; the images above are the simulator's statement of "
            f"what that costs. If #{get('decision').token} lands differently, this appendix is the place "
            "that changes — and it cannot change quietly, because the module reads the study's table "
            "and fails if the table stops supporting the sentences it writes.",
            styles["body"],
        )
    )
    return story


def _footer_canvas(start_page: int, total: int):
    """Canvas factory: the report's own footer, with this appendix's page numbers."""

    class _AppendixCanvas(canvas.Canvas):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._states: list[dict] = []

        def showPage(self):
            self._states.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            for index, state in enumerate(self._states):
                self.__dict__.update(state)
                self._draw_footer(start_page + index, total)
                super().showPage()
            super().save()

        def _draw_footer(self, number: int, total: int) -> None:
            self.saveState()
            self.setFont("DejaVuSans", 8)
            self.setFillColor(colors.HexColor("#555555"))
            self.drawString(50, 34, FOOTER_TITLE)
            self.drawRightString(8.5 * 72 - 50, 34, f"Page {number} of {total}")
            self.setStrokeColor(colors.HexColor("#dddddd"))
            self.setLineWidth(0.6)
            self.line(50, 46, 8.5 * 72 - 50, 46)
            self.restoreState()

    return _AppendixCanvas


def _render(path: pathlib.Path, runs, ledger, start_page: int, total: int | None) -> int:
    """Render the pages; return the number of pages.

    With ``total`` None the page count is discovered by a first pass, so a
    standalone build and a merged build print the same footer format.
    """
    story = build_story(runs, ledger)
    if total is None:
        buffer = io.BytesIO()
        document = SimpleDocTemplate(buffer, pagesize=letter, **MARGINS)
        document.build(story, canvasmaker=_footer_canvas(start_page, 0))
        pages = len(PdfReader(io.BytesIO(buffer.getvalue())).pages)
        total = start_page + pages - 1
        story = build_story(runs, ledger)
    document = SimpleDocTemplate(str(path), pagesize=letter, **MARGINS)
    document.build(story, canvasmaker=_footer_canvas(start_page, total))
    return len(PdfReader(str(path)).pages)


def build_pages(path: pathlib.Path = PAGES_PDF) -> pathlib.Path:
    """Build the appendix on its own, page 1 to page n."""
    runs = load_study()
    ledger = _ledger(runs)
    pages = _render(path, runs, ledger, start_page=1, total=None)
    print(f"wrote {path} ({pages} pages, md5 {md5(path)})")
    return path


# --------------------------------------------------------------------------
# the audit: what the built pages actually say
# --------------------------------------------------------------------------

NUMBER_RE = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?!\w|\.\d)")
FURNITURE = (
    (re.compile(r"Page \d+ of \d+"), " "),      # footer
    (re.compile(r"\bFigure B\.\d+"), "Figure B"),
    (re.compile(r"\bTable B\.\d+"), "Table B"),
    (re.compile(r"\bB\.\d+"), "B"),
    (re.compile(r"\[\d+\]"), "[ref]"),
)


# Units that are printed straight after the value, so "8.93 nm" can be looked
# for as a string. A ratio is written "a factor of 2.8" instead of "2.8 x"," so
# its unit is not one of these and only the token is compared.
ADJACENT_UNITS = ("nm", "%", "degrees", "points")


def audit(text: str, ledger: Ledger) -> list[str]:
    """Every number printed is registered, and every registration is printed.

    The comparison is on the set of tokens, not their counts: a value may be
    quoted twice in the prose. Document furniture — page numbers, the B.1-style
    heading numbers, Figure/Table B.n labels and citation brackets — is stripped
    first; a fabricated or drifted number is not. A registered value whose unit
    is printed with it must keep that unit: 8.93 nm printed as 8.93 µm fails
    even though the token is registered.
    """
    flat = re.sub(r"\s+", " ", text)

    def without_furniture(chunk: str) -> str:
        for pattern, replacement in FURNITURE:
            chunk = pattern.sub(replacement, chunk)
        return chunk

    stripped = without_furniture(flat)
    found = Counter(NUMBER_RE.findall(stripped))
    registered = ledger.tokens()

    problems = [f"printed but not registered: {token}" for token in sorted(set(found) - set(registered))]
    problems += [f"registered but not printed: {token}" for token in sorted(set(registered) - set(found))]

    # A value printed in the running text must carry its unit; a value printed
    # only inside Table B.1 takes its unit from the column header, which the
    # check asserts separately.
    prose = without_furniture(_outside_table(flat))
    in_prose = set(NUMBER_RE.findall(prose))
    for claim in ledger.claims:
        if claim.unit not in ADJACENT_UNITS or claim.token not in in_prose:
            continue
        if f"{claim.token} {claim.unit}" not in prose:
            problems.append(
                f"{claim.claim_id}: {claim.token} is printed in the text without its unit "
                f"({claim.token} {claim.unit} not found)"
            )
    return problems


def _outside_table(text: str) -> str:
    """The text with Table B.1's body cut out, so prose can be checked apart."""
    start = text.find("Mode R_tip (nm)")
    end = text.find("Table B.1")
    if start < 0 or end < 0 or end < start:
        return text
    return text[:start] + text[end:]


def _page_texts(reader) -> list[str]:
    return [(page.extract_text() or "") for page in reader.pages]


def appendix_start_page(texts: list[str]) -> int:
    """Index of the first page carrying the appendix heading, or -1."""
    for index, text in enumerate(texts):
        if APPENDIX_TITLE in re.sub(r"\s+", " ", text):
            return index
    return -1


def check(pdf_path: pathlib.Path = PAGES_PDF) -> int:
    """Audit the appendix where it is: standalone or inside a merged PDF."""
    runs = load_study()
    ledger = _ledger(runs)
    reader = PdfReader(str(pdf_path))
    texts = _page_texts(reader)
    start = appendix_start_page(texts)
    if start < 0:
        print(f"FAIL  {pdf_path}: no page carries {APPENDIX_TITLE!r}")
        return 1

    appendix = "\n".join(texts[start:])
    lines = {re.sub(r"\s+", " ", line).strip() for line in appendix.splitlines()}
    problems: list[str] = []
    for heading in (APPENDIX_TITLE, *APPENDIX_HEADINGS):
        if heading not in lines:
            problems.append(f"heading reflowed or missing: {heading}")
    clause, _ = clause_text()
    if clause not in re.sub(r"\s+", " ", appendix):
        problems.append("the graded clause is not quoted verbatim")
    for phrase in ("Asymmetric break", "Double-tip ghosting", "Wear over time"):
        if phrase not in appendix:
            problems.append(f"unmodelled case not declared: {phrase}")
    if "Model output" not in appendix or "Literature expectation" not in appendix:
        problems.append("model output and literature expectation are not labelled apart")
    flat = re.sub(r"\s+", " ", appendix)
    for header in TABLE_HEADERS:
        if header not in flat:
            problems.append(f"table column missing: {header}")
    problems += audit(appendix, ledger)

    printed = set(NUMBER_RE.findall(flat))
    print(f"{pdf_path}: appendix at pages {start + 1}-{len(texts)} of {len(texts)}")
    print(f"{len(ledger.claims)} numbers registered; {len(printed)} distinct printed")
    if problems:
        for problem in problems:
            print(f"FAIL  {problem}")
        return 1
    print("ok    headings, clause, declared omissions, model/literature split, every number")
    return 0


# --------------------------------------------------------------------------
# the flow: the pages as part of the report, and where they landed
# --------------------------------------------------------------------------


def _display(path: pathlib.Path) -> str:
    """Repo-relative when the file is in the assignment, absolute when it is not."""
    try:
        return str(path.resolve().relative_to(ASSIGNMENT_ROOT))
    except ValueError:
        return str(path.resolve())


def md5(path: pathlib.Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def _whole_lines(text: str) -> set[str]:
    return {re.sub(r"\s+", " ", line).strip() for line in text.splitlines()}


def locate_headings(texts: list[str], headings) -> list[dict]:
    """The 1-based page of the pages handed in where each heading sits.

    A heading counts only as a whole line of the text layer, the same rule
    ``report/check_pdf.py`` applies: a heading reflowed into a paragraph is not
    a heading a reader sees, and it must not quietly anchor a page range.
    """
    per_page = [_whole_lines(text) for text in texts]
    found = []
    for order, heading in enumerate(headings, start=1):
        page = next((index + 1 for index, lines in enumerate(per_page) if heading in lines), None)
        if page is None:
            raise SystemExit(f"heading not found as a whole line: {heading}")
        found.append({"order": order, "heading": heading, "first_page": page})
    return found


def span_order(entries: list[dict], total_pages: int) -> list[dict]:
    """Give each entry the page where it ends.

    Sections can share a page — section 6 and section 7 both open on the report's
    page 9 — so the end of a section is the page where the next heading appears,
    not one page before it, and the last section ends on the document's last
    page. ``first_page`` is exact; ``last_page`` is inclusive and may repeat the
    next section's first page.
    """
    for current, following in zip(entries, entries[1:]):
        current["last_page"] = max(current["first_page"], following["first_page"])
    entries[-1]["last_page"] = total_pages
    return entries


def flow(base_pdf: pathlib.Path = BASE_PDF, out_pdf: pathlib.Path = MERGED_PREVIEW,
         section_map: pathlib.Path = SECTION_MAP) -> dict:
    """Append the appendix to the report and record where every section landed."""
    runs = load_study()
    ledger = _ledger(runs)
    base = PdfReader(str(base_pdf))
    base_pages = len(base.pages)

    staging = HERE / ".broken_tip_appendix_tmp.pdf"
    pages = _render(staging, runs, ledger, start_page=base_pages + 1, total=None)
    appendix_pages = len(PdfReader(str(staging)).pages)

    writer = PdfWriter()
    for page in base.pages:
        writer.add_page(page)
    for page in PdfReader(str(staging)).pages:
        writer.add_page(page)
    with out_pdf.open("wb") as handle:
        writer.write(handle)
    staging.unlink()

    merged = PdfReader(str(out_pdf))
    texts = _page_texts(merged)
    total_pages = len(merged.pages)
    base_texts, appendix_texts = texts[:base_pages], texts[base_pages:]

    sections = locate_headings(base_texts, BASE_SECTIONS)
    for entry in sections:
        entry["source"] = "report/Assignment_4_AFM_Simulator_Report.pdf"
    subsections = locate_headings(appendix_texts, APPENDIX_HEADINGS)
    for entry in subsections:
        entry["first_page"] += base_pages
        entry["source"] = "report/broken_tip_appendix.pdf"

    appendix_entry = {
        "heading": APPENDIX_TITLE,
        "first_page": base_pages + 1,
        "source": "report/broken_tip_appendix.pdf",
    }
    ordered = span_order(sections + [appendix_entry] + subsections, total_pages)
    for order, entry in enumerate(ordered, start=1):
        entry["order"] = order

    record = {
        "base": {"path": _display(base_pdf), "pages": base_pages,
                 "md5": md5(base_pdf)},
        "appendix": {"page_count": appendix_pages, "first_page": base_pages + 1,
                     "last_page": base_pages + appendix_pages},
        "merged_preview": {"path": _display(out_pdf),
                           "pages": len(merged.pages), "md5": md5(out_pdf),
                           "committed": False,
                           "note": "preview of the single file; the submitted artefact and its "
                                   "recorded path belong to ticket #53"},
        "sections": ordered,
        "numbers_registered": [claim.as_dict() for claim in ledger.claims],
    }
    section_map.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")

    print(f"appendix: {appendix_pages} pages, merged at pages {base_pages + 1}-"
          f"{base_pages + appendix_pages} of {len(merged.pages)}")
    print(f"wrote {out_pdf} (md5 {record['merged_preview']['md5']})")
    print(f"wrote {section_map} ({len(ordered)} sections recorded)")
    for entry in ordered:
        where = "base" if entry["source"].endswith("Report.pdf") else "appendix"
        print(f"  {entry['order']:>2}. p{entry['first_page']}-{entry['last_page']}  [{where}] "
              f"{entry['heading']}")
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    pages = sub.add_parser("pages", help="build the appendix on its own")
    pages.add_argument("--out", type=pathlib.Path, default=PAGES_PDF)
    flow_cmd = sub.add_parser("flow", help="merge the appendix after the report and record the sections")
    flow_cmd.add_argument("--base", type=pathlib.Path, default=BASE_PDF)
    flow_cmd.add_argument("--out", type=pathlib.Path, default=MERGED_PREVIEW)
    flow_cmd.add_argument("--map", type=pathlib.Path, default=SECTION_MAP)
    check_cmd = sub.add_parser("check", help="audit the appendix's text in a PDF")
    check_cmd.add_argument("--pdf", type=pathlib.Path, default=PAGES_PDF)

    args = parser.parse_args(argv)
    if args.command == "pages":
        build_pages(args.out)
        return 0
    if args.command == "flow":
        flow(args.base, args.out, args.map)
        return 0
    return check(args.pdf)


if __name__ == "__main__":
    raise SystemExit(main())
