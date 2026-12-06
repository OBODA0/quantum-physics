"""Build the Assignment 4 PDF report for the Atomic Force Microscopy Simulator."""

from __future__ import annotations

import pathlib
import re

import matplotlib
import reportlab.rl_config

reportlab.rl_config.invariant = 1

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    Image,
    KeepTogether,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Table,
    TableStyle,
)

from afmsim.simulator import AFMInputs, simulate_afm

from . import mathrender
from .tables import (
    table_force_sweep_soft,
    table_hertz_validation,
    table_material_properties,
    table_mode_surface_benchmark,
    table_noncontact_distance_sweep,
    table_tip_sharpness_sweep,
)

HERE = pathlib.Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
PDF_PATH = HERE / "Assignment_4_AFM_Simulator_Report.pdf"
FIG = HERE / "figures"
COVER_PDF = HERE / "cover.pdf"
COVER_PAGES = 1
REPORT_TITLE = "Assignment 4: Atomic Force Microscopy (AFM) Simulator"
FOOTER_TITLE = "Nanotechnology / Quantum Physics — AFM Simulator"
LINK_COLOR = "#1155cc"

REFERENCES = [
    (
        "G. Binnig, C. F. Quate, and Ch. Gerber, <i>Atomic Force Microscope</i>, "
        "Physical Review Letters <b>56</b>(9), 930–933 (1986). "
        "doi:10.1103/PhysRevLett.56.930"
    ),
    (
        "K. L. Johnson, <i>Contact Mechanics</i>, Cambridge University Press "
        "(1985), ISBN 978-0-521-25576-9. doi:10.1017/CBO9781139171731"
    ),
    (
        "J. S. Villarrubia, <i>Algorithms for Scanned Probe Microscope Image "
        "Simulation, Surface Reconstruction, and Tip Estimation</i>, Journal of "
        "Research of the National Institute of Standards and Technology "
        "<b>102</b>(4), 425–454 (1997). doi:10.6028/jres.102.030"
    ),
    (
        "R. García and R. Pérez, <i>Dynamic atomic force microscopy methods</i>, "
        "Surface Science Reports <b>47</b>(6–8), 197–301 (2002). "
        "doi:10.1016/S0167-5729(02)00077-8"
    ),
    (
        "F. J. Giessibl, <i>Advances in atomic force microscopy</i>, Reviews of "
        "Modern Physics <b>75</b>(3), 949–983 (2003). "
        "doi:10.1103/RevModPhys.75.949"
    ),
    (
        "H.-J. Butt, B. Cappella, and M. Kappl, <i>Force measurements with the "
        "atomic force microscope: Technique, interpretation and applications</i>, "
        "Surface Science Reports <b>59</b>(1–6), 1–152 (2005). "
        "doi:10.1016/j.surfrep.2005.08.003"
    ),
    (
        "M. A. Hopcroft, W. D. Nix, and T. W. Kenny, <i>What is the Young's "
        "Modulus of Silicon?</i>, Journal of Microelectromechanical Systems "
        "<b>19</b>(2), 229–238 (2010). doi:10.1109/JMEMS.2009.2039697"
    ),
    (
        "J. N. Israelachvili, <i>Intermolecular and Surface Forces</i>, 3rd ed., "
        "Academic Press (2011), ISBN 978-0-12-391927-4."
    ),
]

REFERENCE_URLS = [
    "https://doi.org/10.1103/PhysRevLett.56.930",
    "https://doi.org/10.1017/CBO9781139171731",
    "https://doi.org/10.6028/jres.102.030",
    "https://doi.org/10.1016/S0167-5729(02)00077-8",
    "https://doi.org/10.1103/RevModPhys.75.949",
    "https://doi.org/10.1016/j.surfrep.2005.08.003",
    "https://doi.org/10.1109/JMEMS.2009.2039697",
    "https://openlibrary.org/isbn/9780123919274",
]


def _register_fonts() -> None:
    ttf = pathlib.Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    pdfmetrics.registerFont(TTFont("DejaVuSans", str(ttf / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVuSans-Bold", str(ttf / "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVuSans-Oblique", str(ttf / "DejaVuSans-Oblique.ttf")))
    pdfmetrics.registerFont(
        TTFont("DejaVuSans-BoldOblique", str(ttf / "DejaVuSans-BoldOblique.ttf"))
    )
    pdfmetrics.registerFont(TTFont("DejaVuSansMono", str(ttf / "DejaVuSansMono.ttf")))
    pdfmetrics.registerFontFamily(
        "DejaVuSans",
        normal="DejaVuSans",
        bold="DejaVuSans-Bold",
        italic="DejaVuSans-Oblique",
        boldItalic="DejaVuSans-BoldOblique",
    )


def styles() -> dict:
    _register_fonts()
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "DocTitle",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=19,
            leading=23,
            textColor=colors.HexColor("#1a2a40"),
            spaceAfter=6,
        ),
        "subtitle": ParagraphStyle(
            "DocSubtitle",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=9.2,
            leading=14,
            textColor=colors.HexColor("#4a5568"),
            spaceAfter=5,
        ),
        "h1": ParagraphStyle(
            "H1",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=13.0,
            leading=16.5,
            textColor=colors.HexColor("#1b365d"),
            spaceBefore=13,
            spaceAfter=6,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=10.5,
            leading=14,
            textColor=colors.HexColor("#2c5282"),
            spaceBefore=9,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.8,
            leading=12.8,
            textColor=colors.HexColor("#2d3748"),
            spaceAfter=5,
        ),
        "small": ParagraphStyle(
            "Small",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.0,
            leading=10.5,
            textColor=colors.HexColor("#2d3748"),
            spaceAfter=3,
        ),
        "caption": ParagraphStyle(
            "Caption",
            parent=base["Normal"],
            fontName="DejaVuSans-Oblique",
            fontSize=8.2,
            leading=11.0,
            textColor=colors.HexColor("#4a5568"),
            alignment=1,
            spaceAfter=8,
        ),
        "eqnum": ParagraphStyle(
            "EqNum",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.5,
            leading=12,
            textColor=colors.HexColor("#4a5568"),
        ),
        "ref": ParagraphStyle(
            "Ref",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.2,
            leading=11.8,
            textColor=colors.HexColor("#2d3748"),
            leftIndent=20,
            firstLineIndent=-20,
            spaceAfter=4,
        ),
        "code": ParagraphStyle(
            "Code",
            parent=base["Normal"],
            fontName="Courier",
            fontSize=6.4,
            leading=7.8,
        ),
    }


def figure(name: str, width_mm: float = 165) -> Image:
    path = FIG / name
    image = Image(str(path))
    scale = (width_mm * mm) / image.imageWidth
    image.drawWidth = width_mm * mm
    image.drawHeight = image.imageHeight * scale
    return image


def table(rows, widths, s):
    data = [[Paragraph(str(cell), s["small"]) for cell in row] for row in rows]
    grid = Table(data, colWidths=widths, repeatRows=1)
    grid.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#999999")),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef1f6")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 3),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ])
    )
    return grid


class NumberedCanvas(canvas.Canvas):
    """Canvas that stamps running header and footer with exact total page count."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_states = []

    def showPage(self):
        self._saved_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved_states) + COVER_PAGES
        for state in self._saved_states:
            self.__dict__.update(state)
            self._draw_footer(total)
            super().showPage()
        super().save()

    def _draw_footer(self, total: int) -> None:
        self.saveState()
        self.setFont("DejaVuSans", 8)
        self.setFillColor(colors.HexColor("#555555"))
        if self._pageNumber > 1:
            self.drawString(54, 11 * 72 - 36, REPORT_TITLE)
        self.drawString(54, 34, FOOTER_TITLE)
        self.drawRightString(
            8.5 * 72 - 54, 34, f"Page {self._pageNumber + COVER_PAGES} of {total}"
        )
        self.setStrokeColor(colors.HexColor("#dddddd"))
        self.setLineWidth(0.6)
        if self._pageNumber > 1:
            self.line(54, 11 * 72 - 42, 8.5 * 72 - 54, 11 * 72 - 42)
        self.line(54, 46, 8.5 * 72 - 54, 46)
        self.restoreState()


def _prepend_cover(report_path: pathlib.Path, cover_path: pathlib.Path, total: int) -> None:
    import io
    from pypdf import PdfReader, PdfWriter

    buffer = io.BytesIO()
    overlay = canvas.Canvas(buffer, pagesize=letter)
    overlay.setFont("DejaVuSans", 8)
    overlay.setFillColor(colors.HexColor("#555555"))
    overlay.drawString(54, 34, FOOTER_TITLE)
    overlay.drawRightString(8.5 * 72 - 54, 34, f"Page 1 of {total}")
    overlay.setStrokeColor(colors.HexColor("#dddddd"))
    overlay.setLineWidth(0.6)
    overlay.line(54, 46, 8.5 * 72 - 54, 46)
    overlay.showPage()
    overlay.save()
    buffer.seek(0)

    front = PdfReader(str(cover_path)).pages[0]
    front.merge_page(PdfReader(buffer).pages[0])

    writer = PdfWriter()
    writer.add_page(front)
    for page in PdfReader(str(report_path)).pages:
        writer.add_page(page)
    temporary = report_path.with_suffix(".with-cover.pdf")
    with open(temporary, "wb") as handle:
        writer.write(handle)
    temporary.replace(report_path)


def IM(latex: str, fontsize: float = 8.8) -> str:
    return mathrender.inline(latex, fontsize)


def equation(latex: str, number: str, s: dict, fontsize: float = 10.0) -> Table:
    path, width, height = mathrender.math_image(latex, fontsize)
    label_width = pdfmetrics.stringWidth(number, "DejaVuSans", 8.5) + 4 if number else 0
    number_width = max(41.0, min(140.0, label_width))
    grid = Table(
        [[Image(str(path), width=width, height=height), Paragraph(number, s["eqnum"])]],
        colWidths=[497 - number_width, number_width],
    )
    grid.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (0, 0), "CENTER"),
            ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ])
    )
    return grid


def linked_reference(text: str, url: str) -> str:
    if not url:
        return text
    link = f'<link href="{url}" color="{LINK_COLOR}">{{token}}</link>'
    match = re.search(r"doi:10\.\d{4,9}/\S+", text)
    if match:
        token = match.group(0).rstrip(".,;")
        return text.replace(token, link.format(token=token), 1)
    match = re.search(r"ISBN [0-9][0-9-]*[0-9X]", text)
    if match:
        token = match.group(0)
        return text.replace(token, link.format(token=token), 1)
    match = re.search(r"<i>(.+?)</i>", text)
    if match:
        return text.replace(match.group(0), link.format(token=match.group(0)), 1)
    return text


def _wrap_code(text: str, width: int = 94) -> str:
    lines = []
    for raw in text.splitlines():
        if len(raw) <= width:
            lines.append(raw)
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        prefix = " " * (indent + 4)
        line = raw
        while len(line) > width:
            cut = line.rfind(" ", indent + 1, width + 1)
            if cut <= indent:
                cut = width
            lines.append(line[:cut].rstrip())
            line = prefix + line[cut:].lstrip()
        lines.append(line)
    return "\n".join(lines)


def code_appendix(story, s) -> None:
    story.append(Paragraph("Appendix A: Complete Python Source Code", s["h1"]))
    story.append(
        Paragraph(
            "This appendix embeds all 10 Python source modules of the "
            "<font face=\"Courier\">afmsim/</font> simulation package "
            "(material presets, random rough surface synthesis, tip geometry "
            "and Villarrubia morphological dilation, contact-mode Hertzian "
            "mechanics, non-contact van der Waals imaging, unified pipeline, "
            "plotting, CLI, and Tkinter GUI) followed by the report table and "
            "PDF build scripts (<font face=\"Courier\">report/tables.py</font> "
            "and <font face=\"Courier\">report/generate_pdf_report.py</font>). "
            "Automated verification tests reside in "
            "<font face=\"Courier\">tests/test_afmsim.py</font>. Every line is "
            "wrapped strictly to at most 94 characters.",
            s["body"],
        )
    )
    for path in sorted((REPO_ROOT / "afmsim").glob("*.py")):
        story.append(Paragraph(f"afmsim/{path.name}", s["h2"]))
        story.append(Preformatted(_wrap_code(path.read_text(encoding="utf-8")), s["code"]))
    for script_name in ["tables.py", "generate_pdf_report.py"]:
        script_path = HERE / script_name
        if script_path.exists():
            story.append(Paragraph(f"report/{script_name}", s["h2"]))
            story.append(
                Preformatted(_wrap_code(script_path.read_text(encoding="utf-8")), s["code"])
            )


def build() -> None:
    s = styles()
    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54,
    )
    story = []

    # Compute exact benchmark outputs so prose matches tables and figures identically
    out_sc = simulate_afm(
        AFMInputs(surface="soft", roughness_ra_nm=12.0, mode="contact",
                  force_nn=15.0, distance_nm=4.0, tip_radius_nm=10.0, seed=42)
    )
    out_snc = simulate_afm(
        AFMInputs(surface="soft", roughness_ra_nm=12.0, mode="noncontact",
                  force_nn=15.0, distance_nm=4.0, tip_radius_nm=10.0, seed=42)
    )
    out_hc = simulate_afm(
        AFMInputs(surface="hard", roughness_ra_nm=12.0, mode="contact",
                  force_nn=15.0, distance_nm=4.0, tip_radius_nm=10.0, seed=42)
    )
    out_nc_near = simulate_afm(
        AFMInputs(surface="soft", roughness_ra_nm=12.0, mode="noncontact",
                  distance_nm=2.0, tip_radius_nm=10.0, seed=42)
    )
    out_nc_far = simulate_afm(
        AFMInputs(surface="soft", roughness_ra_nm=12.0, mode="noncontact",
                  distance_nm=25.0, tip_radius_nm=10.0, seed=42)
    )
    assert out_sc.contact_diag is not None
    assert out_hc.contact_diag is not None
    assert out_snc.noncontact_diag is not None

    # Title Banner
    story.append(
        Paragraph("Assignment 4: Atomic Force Microscopy (AFM) Simulator", s["title"])
    )
    story.append(
        Paragraph(
            "Random Hard/Soft Nanoscale Topography, Villarrubia Tip-Sample Dilation, "
            "Hertzian Contact Indentation, and Non-Contact van der Waals Force-Gradient Imaging",
            s["subtitle"],
        )
    )

    # 1. Executive Summary
    story.append(Paragraph("1. Executive Summary & Design Assignment Alignment", s["h1"]))
    story.append(
        Paragraph(
            "This report documents the physical modeling, software architecture, "
            "graphical and command-line interfaces, and quantitative verification of the "
            "<b>Atomic Force Microscopy (AFM)</b> simulator designed for Assignment 4. "
            "Invented by Binnig, Quate, and Gerber [1], AFM maps nanoscale surface "
            "topography by scanning a sharp microfabricated cantilever probe across a "
            "sample. Because the recorded image is shaped by finite probe geometry, "
            "local elastic deformation, and long-range intermolecular forces, the measured "
            "topography systematically departs from the true surface. The software package "
            "(<font face=\"Courier\">afmsim</font>) directly implements every input and "
            "output specified on the classroom whiteboard:",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "• <b>Surface Inputs:</b> Selectable <b>hard surface</b> (fused silica, "
            + IM(r"$E_s = 72.0\text{ GPa}$") + ") or <b>soft surface</b> (representative "
            "compliant polymer/elastomer film, " + IM(r"$E_s = 50.0\text{ MPa}$") + "), "
            "<b>randomly generated</b> 2D nanoscale topography (reproducible via seed), "
            "and user-specified <b>average surface roughness</b> " + IM(r"$R_a$") + " (nm).<br/>"
            "• <b>Mode Inputs:</b> <b>Contact mode</b> (constant normal load feedback) and "
            "<b>non-contact mode</b> (attractive van der Waals force-gradient tracking).<br/>"
            "• <b>Tip Inputs:</b> <b>Tip-surface distance</b> " + IM(r"$d$") + " (nm, "
            "active in non-contact mode), <b>normal force acting on the tip</b> "
            + IM(r"$F$") + " (nN, active in contact mode), and <b>tip sharpness</b> "
            "parameterized by apex radius of curvature " + IM(r"$R_\mathrm{tip}$")
            + " (nm, smaller = sharper) with a " + IM(r"$18^\circ$") + " conical shank.<br/>"
            "• <b>The 3 Required Outputs:</b> (1) <b>Real input topography</b> "
            + IM(r"$z_\mathrm{real}(x, y)$") + "; (2) <b>AFM-measured topography</b> "
            + IM(r"$z_\mathrm{meas}(x, y)$") + " governed by the selected settings; and "
            "(3) <b>Difference map</b> " + IM(r"$\Delta z(x, y) = z_\mathrm{meas}(x, y) - z_\mathrm{real}(x, y)$")
            + " separating positive tip-broadening artifacts from negative indentation errors.",
            s["body"],
        )
    )

    # 2. Physical Principles
    story.append(Paragraph("2. Physical Principles & Mathematical Formulation", s["h1"]))

    story.append(Paragraph("2.1 Random Nanoscale Surface Synthesis & Roughness Normalization", s["h2"]))
    story.append(
        Paragraph(
            "Each simulated scan covers a square " + IM(r"$500\text{ nm} \times 500\text{ nm}$")
            + " area sampled on a " + IM(r"$128 \times 128$") + " grid (pixel pitch "
            + IM(r"$\Delta x = 3.94\text{ nm}$") + "). A random rough field is synthesized by "
            "filtering 2D Gaussian white noise in Fourier space with an isotropic Gaussian "
            "power spectral filter of correlation length " + IM(r"$\ell_c = 28\text{ nm}$")
            + ", superposed with randomly placed localized nanoscale bumps and pits. After "
            "centering to zero mean, the height field is rescaled to match the user's target "
            "arithmetic average roughness " + IM(r"$R_a$") + " exactly:",
            s["body"],
        )
    )
    story.append(
        equation(
            r"R_a = \frac{1}{N_x N_y} \sum_{i,j} \left|z_\mathrm{real}(x_i, y_j) - \bar{z}\right|, "
            r"\quad R_q = \sqrt{\frac{1}{N_x N_y} \sum_{i,j} \left(z_\mathrm{real}(x_i, y_j) - \bar{z}\right)^2}",
            "(1)", s,
        )
    )

    story.append(Paragraph("2.2 Tip Geometry & Villarrubia Morphological Dilation", s["h2"]))
    story.append(
        Paragraph(
            "The silicon cantilever probe is modeled as an axisymmetric spherical apex of "
            "radius " + IM(r"$R_\mathrm{tip}$") + " smoothly tangent to a conical shank of "
            "half-angle " + IM(r"$\theta_c = 18^\circ$") + " at radial coordinate "
            + IM(r"$r_t = R_\mathrm{tip}\cos\theta_c$") + ". The vertical height "
            + IM(r"$t(r) \geq 0$") + " of the probe surface above its apex is:",
            s["body"],
        )
    )
    story.append(
        equation(
            r"t(r) = R_\mathrm{tip} - \sqrt{R_\mathrm{tip}^2 - r^2}\;\;(r \leq r_t), "
            r"\qquad t(r) = R_\mathrm{tip}(1 - \sin\theta_c) + (r - r_t)\cot\theta_c\;\;(r > r_t)",
            "(2)", s, fontsize=9.2,
        )
    )
    story.append(
        Paragraph(
            "Because a finite probe cannot penetrate beneath any point of the sample, "
            "the scanned envelope follows Villarrubia's mathematical morphology dilation [3]:",
            s["body"],
        )
    )
    story.append(
        equation(
            r"(z \oplus T)(x, y) = \max_{(u, v) \in \Omega_T} \left[\, z(x + u, y + v) - t(u, v) \,\right]",
            "(3)", s,
        )
    )
    story.append(
        Paragraph(
            "Tip dilation is exact and non-negative on rigid features: it leaves a flat plane "
            "strictly unchanged, broadens isolated peaks by the inverted tip profile, and "
            "prevents blunt tips from reaching the bottom of narrow valleys ("
            + IM(r"$\Delta z > 0$") + ").",
            s["body"],
        )
    )

    story.append(Paragraph("2.3 Contact Mode: Hertzian Elastic Indentation", s["h2"]))
    story.append(
        Paragraph(
            "In contact mode, the feedback loop maintains a constant normal load "
            + IM(r"$F$") + " between the silicon tip (" + IM(r"$E_t = 169\text{ GPa}$")
            + " along the " + IM(r"$\langle 110 \rangle$") + " wafer direction [7], "
            + IM(r"$\nu_t = 0.22$") + ") and the sample (" + IM(r"$E_s, \nu_s$") + "). "
            "The reduced (effective) elastic contact modulus " + IM(r"$E^*$") + " is [2, 6]:",
            s["body"],
        )
    )
    story.append(
        equation(
            r"\frac{1}{E^*} = \frac{1 - \nu_s^2}{E_s} + \frac{1 - \nu_t^2}{E_t}",
            "(4)", s,
        )
    )
    story.append(
        Paragraph(
            "To capture the greater local stress on convex asperities compared to concave "
            "valleys, the local effective radius combines the probe radius with the local "
            "surface mean curvature " + IM(r"$\kappa(x, y) = -\frac{1}{2}\nabla^2 z_\mathrm{real}$")
            + " via " + IM(r"$1/R_\mathrm{eff}(x,y) = 1/R_\mathrm{tip} + \kappa(x,y)$")
            + " (clamped to " + IM(r"$[0.25/R_\mathrm{tip}, 3/R_\mathrm{tip}]$") + "). "
            "Under Hertzian contact mechanics [2, 6], the local elastic indentation depth "
            + IM(r"$\delta(x, y)$") + " and flat-plane contact radius " + IM(r"$a_0$") + " are:",
            s["body"],
        )
    )
    story.append(
        equation(
            r"\delta(x, y) = \left(\frac{9 F^2}{16 \, R_\mathrm{eff}(x, y) \, E^{*2}}\right)^{1/3}, "
            r"\qquad a_0 = \left(\frac{3 F R_\mathrm{tip}}{4 E^*}\right)^{1/3}",
            "(5)", s,
        )
    )
    story.append(
        Paragraph(
            "The AFM probe then scans the elastically depressed topography "
            + IM(r"$z_\mathrm{def}(x, y) = z_\mathrm{real}(x, y) - \delta(x, y)$")
            + " through Eq. (3), yielding " + IM(r"$z_\mathrm{meas} = z_\mathrm{def} \oplus T$")
            + ". On fused silica (" + IM(r"$E^* = 52.31\text{ GPa}$") + "), "
            + IM(r"$F = 15\text{ nN}$") + " causes only " + IM(r"$\delta_0 = 0.167\text{ nm}$")
            + " indentation, whereas on the soft polymer (" + IM(r"$E^* = 62.67\text{ MPa}$")
            + "), the exact same force indents by " + IM(r"$\delta_0 = 14.77\text{ nm}$")
            + "—an " + IM(r"$88.6\times$") + " increase matching "
            + IM(r"$(E^*_\mathrm{hard}/E^*_\mathrm{soft})^{2/3}$") + ".",
            s["body"],
        )
    )

    story.append(Paragraph("2.4 Non-Contact Mode: van der Waals Force-Gradient Imaging", s["h2"]))
    story.append(
        Paragraph(
            "In non-contact AFM [4, 5], the tip hovers at a nominal separation distance "
            + IM(r"$d$") + " above the sample in the attractive van der Waals (vdW) regime, "
            "avoiding mechanical contact indentation. For a sphere of radius "
            + IM(r"$R_\mathrm{tip}$") + " above a flat half-space with Hamaker constant "
            + IM(r"$A_H$") + " [8], the attractive force and force gradient are:",
            s["body"],
        )
    )
    story.append(
        equation(
            r"F_\mathrm{vdW}(d) = -\frac{A_H R_\mathrm{tip}}{6 d^2}, \qquad "
            r"\left|\frac{\partial F_\mathrm{vdW}}{\partial z}\right| = \frac{A_H R_\mathrm{tip}}{3 d^3}",
            "(6)", s,
        )
    )
    story.append(
        Paragraph(
            "Because long-range dispersion interactions integrate over a finite lateral "
            "footprint whose characteristic width grows with both hover distance "
            + IM(r"$d$") + " and tip radius " + IM(r"$R_\mathrm{tip}$") + " [4, 5], the "
            "simulator models non-contact imaging in two physically coupled stages: (i) "
            "geometric clearance dilation with effective envelope radius "
            + IM(r"$R_\mathrm{tip} + 0.5\,d$") + " (including the sub-nanometer attractive "
            "vdW pull-up computed from Eq. (5) using " + IM(r"$|F_\mathrm{vdW}|$") + "), "
            "followed by (ii) 2D convolution with the normalized inverse-distance vdW "
            "force-gradient kernel:",
            s["body"],
        )
    )
    story.append(
        equation(
            r"K(r; d_\mathrm{eff}) = \frac{3 \, d_\mathrm{eff}^3}{2 \pi \left(r^2 + d_\mathrm{eff}^2\right)^{5/2}}, "
            r"\qquad d_\mathrm{eff} = \sqrt{d^2 + 0.5 \, R_\mathrm{tip} \, d}",
            "(7)", s,
        )
    )
    story.append(
        Paragraph(
            "Because " + IM(r"$\iint_{\mathbb{R}^2} K(r)\, \mathrm{d}^2r = 1$") + ", a flat "
            "surface yields zero bias while larger hover distances " + IM(r"$d$") + " widen "
            + IM(r"$d_\mathrm{eff}$") + ", progressively smoothing fine peaks and valleys. "
            "Finally, the required difference map and root-mean-square error are evaluated as:",
            s["body"],
        )
    )
    story.append(
        equation(
            r"\Delta z(x, y) = z_\mathrm{meas}(x, y) - z_\mathrm{real}(x, y), \qquad "
            r"\mathrm{RMSE} = \sqrt{\frac{1}{N_x N_y} \sum_{i,j} \left[\Delta z(x_i, y_j)\right]^2}",
            "(8)", s,
        )
    )

    # 3. Simulator Interfaces & Screenshots
    story.append(Paragraph("3. Simulator Architecture, CLI & Interactive Desktop GUI", s["h1"]))
    story.append(
        Paragraph(
            "The AFM simulator is implemented as a modular Python package ("
            "<font face=\"Courier\">afmsim/</font>, 10 source modules) providing both a "
            "scriptable command-line interface (<font face=\"Courier\">python -m afmsim</font>) "
            "and a live interactive desktop GUI (<font face=\"Courier\">python -m afmsim --gui</font>) "
            "built with Tkinter and Matplotlib. In the GUI, switching between Contact and "
            "Non-Contact mode automatically enables the active control (Normal Force "
            + IM(r"$F$") + " or Tip-Surface Distance " + IM(r"$d$") + ") and disables the "
            "inactive one, while a dedicated <i>New Random Surface</i> button generates new "
            "random topographies on demand. Figures 1 and 2 show the CLI output and a live "
            "Windows capture of the interactive GUI for the benchmark soft-surface contact case.",
            s["body"],
        )
    )
    story.append(
        KeepTogether([
            figure("terminal_screenshot.png", width_mm=174),
            Paragraph(
                "Figure 1: Formatted Windows PowerShell output of the <font face=\"Courier\">afmsim</font> "
                "CLI for the benchmark soft-surface contact case ("
                + IM(r"$R_a = 12.0\text{ nm}$") + ", " + IM(r"$F = 15.0\text{ nN}$") + ", "
                + IM(r"$R_\mathrm{tip} = 10.0\text{ nm}$") + ", seed 42), reporting exact inputs, "
                "Hertzian indentation (" + f"{out_sc.contact_diag.mean_indentation_nm:.2f} nm mean"
                + "), and difference-map metrics (bias = " + f"{out_sc.errors.mean_bias_nm:+.2f} nm"
                + ", RMSE = " + f"{out_sc.errors.rmse_nm:.2f} nm" + ") matching Table 3 and Figure 3.",
                s["caption"],
            ),
        ])
    )
    story.append(
        KeepTogether([
            figure("gui_screenshot.png", width_mm=174),
            Paragraph(
                "Figure 2: Live Windows desktop capture of the interactive "
                "<font face=\"Courier\">afmsim</font> Tkinter GUI configured to the same benchmark "
                "parameters as Figure 1, exposing all whiteboard controls on the left and all three "
                "output maps plus the midline cross-section profile on the right.",
                s["caption"],
            ),
        ])
    )

    # 4. Core Simulation Outputs (Real, Measured, Difference Maps)
    story.append(Paragraph("4. Core Simulation Outputs: Real, Measured & Difference Maps", s["h1"]))
    story.append(
        Paragraph(
            "Figures 3, 4, and 5 present the three required whiteboard outputs—(a) real input "
            "topography, (b) AFM-measured topography on a shared height color scale, and (c) "
            "the zero-centered diverging difference map " + IM(r"$\Delta z = z_\mathrm{meas} - z_\mathrm{real}$")
            + "—accompanied by a 1D midline profile in panel (d) for the same randomly generated "
            "nanoscale surface (seed 42, " + IM(r"$R_a = 12.00\text{ nm}$") + ", "
            + IM(r"$R_q = " + f"{out_sc.real_surface.rq_nm:.2f}" + r"\text{ nm}$")
            + ", " + IM(r"$R_\mathrm{tip} = 10.0\text{ nm}$") + ").",
            s["body"],
        )
    )

    story.append(
        KeepTogether([
            figure("afm_dashboard_soft_contact.png", width_mm=166),
            Paragraph(
                "Figure 3: Soft surface (" + IM(r"$E_s = 50\text{ MPa}$") + ") imaged in <b>Contact Mode</b> "
                "(" + IM(r"$F = 15.0\text{ nN}$") + ", " + IM(r"$R_\mathrm{tip} = 10.0\text{ nm}$")
                + ", seed 42). Severe Hertzian indentation produces a strongly negative (blue) "
                "difference map with mean bias " + f"{out_sc.errors.mean_bias_nm:+.2f} nm"
                + " and RMSE = " + f"{out_sc.errors.rmse_nm:.2f} nm" + ".",
                s["caption"],
            ),
        ])
    )

    story.append(
        KeepTogether([
            figure("afm_dashboard_soft_noncontact.png", width_mm=166),
            Paragraph(
                "Figure 4: The identical soft surface imaged in <b>Non-Contact Mode</b> ("
                + IM(r"$d = 4.0\text{ nm}$") + ", " + IM(r"$R_\mathrm{tip} = 10.0\text{ nm}$")
                + ", seed 42). Avoiding mechanical indentation eliminates the negative compression "
                "bias, cutting RMSE from " + f"{out_sc.errors.rmse_nm:.2f} nm" + " down to "
                + f"{out_snc.errors.rmse_nm:.2f} nm" + " (" + IM(r"$r = $")
                + f"{out_snc.errors.pearson_r:.4f}" + ").",
                s["caption"],
            ),
        ])
    )

    story.append(
        KeepTogether([
            figure("afm_dashboard_hard_contact.png", width_mm=166),
            Paragraph(
                "Figure 5: The identical random topography configured as a <b>Hard Surface</b> ("
                + IM(r"$E_s = 72\text{ GPa}$") + ") in <b>Contact Mode</b> ("
                + IM(r"$F = 15.0\text{ nN}$") + ", " + IM(r"$R_\mathrm{tip} = 10.0\text{ nm}$")
                + ", seed 42). Indentation is negligible (" + f"{out_hc.contact_diag.mean_indentation_nm:.2f} nm"
                + "), leaving pure positive (red) Villarrubia tip-broadening in narrow valleys "
                "(bias = " + f"{out_hc.errors.mean_bias_nm:+.2f} nm" + ", RMSE = "
                + f"{out_hc.errors.rmse_nm:.2f} nm" + ", " + IM(r"$r = $")
                + f"{out_hc.errors.pearson_r:.4f}" + ").",
                s["caption"],
            ),
        ])
    )

    # 5. Parametric Studies & Physical Verification
    story.append(Paragraph("5. Parametric Investigations & Analytical Verification", s["h1"]))
    story.append(
        Paragraph(
            "Figure 6 summarizes the physical verification of the underlying tip geometry, "
            "Hertzian power-law scaling (" + IM(r"$\delta \propto F^{2/3}$") + "), and van der "
            "Waals force/gradient decay (" + IM(r"$|F_\mathrm{vdW}| \propto d^{-2}$") + ", "
            + IM(r"$|\partial F/\partial z| \propto d^{-3}$") + "). Figure 7 systematically sweeps "
            "surface stiffness, mode, tip sharpness, contact force, and non-contact hover distance.",
            s["body"],
        )
    )
    story.append(
        KeepTogether([
            figure("afm_mechanics_verification.png", width_mm=168),
            Paragraph(
                "Figure 6: Fundamental physics verification. (a) Axisymmetric sphere-cone AFM tip "
                "profiles for sharp (" + IM(r"$3\text{ nm}$") + "), standard (" + IM(r"$10\text{ nm}$")
                + "), and blunt (" + IM(r"$30\text{ nm}$") + ") radii; (b) Log-log Hertzian indentation "
                "depth vs. normal force showing exact " + IM(r"$F^{2/3}$") + " slope and two-order-of-magnitude "
                "stiffness separation between soft and hard surfaces; (c) Attractive van der Waals force "
                "and force gradient vs. separation distance.",
                s["caption"],
            ),
        ])
    )
    story.append(
        KeepTogether([
            figure("afm_parametric_comparison.png", width_mm=166),
            Paragraph(
                "Figure 7: Parametric sensitivity study (seed 42, " + IM(r"$R_a = 12.0\text{ nm}$")
                + "). (a) Midline profile comparison across hard contact, soft non-contact, and soft "
                "contact; (b) Topography RMSE vs. tip apex radius " + IM(r"$R_\mathrm{tip}$")
                + "; (c) Contact-mode RMSE vs. normal force " + IM(r"$F$") + " for hard vs. soft "
                "surfaces; (d) Non-contact RMSE and roughness recovery ratio "
                + IM(r"$R_{a,\mathrm{meas}}/R_{a,\mathrm{real}}$") + " vs. hover distance "
                + IM(r"$d$") + ".",
                s["caption"],
            ),
        ])
    )

    # 5.1 Tabulated Results
    story.append(Paragraph("5.1 Tabulated Verification & Parameter Sweeps", s["h2"]))

    story.append(
        Paragraph(
            "Table 1 lists the mechanical and van der Waals constants assigned to the silicon "
            "probe [7] and the hard (fused silica [8]) and soft (representative compliant polymer) "
            "surface presets. Table 2 validates the simulator's Hertzian indentation engine "
            "against closed-form analytical calculations across four forces and both surfaces.",
            s["body"],
        )
    )
    story.append(table(table_material_properties(), [72, 118, 78, 52, 82, 95], s))
    story.append(Paragraph("Table 1: Mechanical and van der Waals parameters of the AFM tip and surfaces.", s["caption"]))

    story.append(table(table_hertz_validation(), [65, 65, 90, 95, 95, 87], s))
    story.append(
        Paragraph(
            "Table 2: Analytical verification of flat-plane Hertzian elastic indentation "
            "and contact radius at " + IM(r"$R_\mathrm{tip} = 10.0\text{ nm}$") + ".",
            s["caption"],
        )
    )

    story.append(
        Paragraph(
            "Table 3 compares all four combinations of surface stiffness and imaging mode on the "
            "identical random surface (seed 42, " + IM(r"$R_a = 12.00\text{ nm}$") + ", "
            + IM(r"$R_\mathrm{tip} = 10.0\text{ nm}$") + "). On the hard surface, contact mode "
            "achieves slightly better roughness fidelity than non-contact mode at "
            + IM(r"$d = 4.0\text{ nm}$") + " because elastic indentation is negligible and no "
            "long-range lateral vdW averaging occurs. On the soft surface, the trade-off reverses "
            "dramatically: contact mode at " + IM(r"$15\text{ nN}$") + " compresses the surface "
            "by " + f"{out_sc.contact_diag.mean_indentation_nm:.2f} nm" + " (RMSE = "
            + f"{out_sc.errors.rmse_nm:.2f} nm" + "), whereas non-contact mode reduces RMSE by "
            "more than a factor of three (to " + f"{out_snc.errors.rmse_nm:.2f} nm" + ").",
            s["body"],
        )
    )
    story.append(table(table_mode_surface_benchmark(), [105, 62, 62, 68, 60, 62, 78], s))
    story.append(
        Paragraph(
            "Table 3: Benchmark comparison across all four surface/mode combinations "
            "(" + IM(r"$R_a = 12.00\text{ nm}$") + ", " + IM(r"$R_\mathrm{tip} = 10.0\text{ nm}$")
            + ", " + IM(r"$\theta_c = 18^\circ$") + ", seed 42).",
            s["caption"],
        )
    )

    story.append(
        Paragraph(
            "Tables 4, 5, and 6 quantify the individual roles of tip sharpness ("
            + IM(r"$R_\mathrm{tip} = 2\text{ to }50\text{ nm}$") + "), contact force ("
            + IM(r"$F = 1\text{ to }40\text{ nN}$") + "), and non-contact hover distance ("
            + IM(r"$d = 2\text{ to }25\text{ nm}$") + "). Blunter tips introduce monotonically "
            "larger positive valley-bridging bias; higher contact loads deepen indentation on "
            "soft surfaces as " + IM(r"$F^{2/3}$") + "; and larger non-contact distances widen "
            + IM(r"$d_\mathrm{eff}$") + ", lowering apparent roughness recovery from "
            + f"{out_nc_near.errors.roughness_ratio:.3f}" + " at " + IM(r"$d = 2\text{ nm}$")
            + " down to " + f"{out_nc_far.errors.roughness_ratio:.3f}" + " at "
            + IM(r"$d = 25\text{ nm}$") + ".",
            s["body"],
        )
    )
    story.append(table(table_tip_sharpness_sweep(), [68, 95, 66, 68, 66, 68, 66], s))
    story.append(
        Paragraph(
            "Table 4: Tip sharpness sweep on the hard surface in contact mode ("
            + IM(r"$R_a = 12.00\text{ nm}$") + ", " + IM(r"$F = 10.0\text{ nN}$")
            + ", " + IM(r"$\theta_c = 18^\circ$") + ", seed 42).",
            s["caption"],
        )
    )

    story.append(table(table_force_sweep_soft(), [85, 85, 85, 80, 82, 80], s))
    story.append(
        Paragraph(
            "Table 5: Contact-mode normal force sweep on the soft surface ("
            + IM(r"$R_a = 12.00\text{ nm}$") + ", " + IM(r"$R_\mathrm{tip} = 10.0\text{ nm}$")
            + ", " + IM(r"$\theta_c = 18^\circ$") + ", seed 42).",
            s["caption"],
        )
    )

    story.append(table(table_noncontact_distance_sweep(), [68, 72, 74, 68, 68, 68, 79], s))
    story.append(
        Paragraph(
            "Table 6: Non-contact hover distance sweep on the soft surface ("
            + IM(r"$R_a = 12.00\text{ nm}$") + ", " + IM(r"$R_\mathrm{tip} = 10.0\text{ nm}$")
            + ", " + IM(r"$\theta_c = 18^\circ$") + ", seed 42).",
            s["caption"],
        )
    )

    # 6. Conclusion
    story.append(Paragraph("6. Conclusion", s["h1"]))
    story.append(
        Paragraph(
            "The Assignment 4 AFM simulator captures the essential tip-sample physics of "
            "atomic force microscopy across all whiteboard-specified inputs and outputs. "
            "Randomly synthesized surfaces hit the exact requested average roughness "
            + IM(r"$R_a$") + "; finite tip radius induces asymmetric positive dilation artifacts "
            "in narrow valleys; Hertzian contact mechanics quantifies why contact mode excels "
            "on stiff inorganic wafers yet severely compresses soft polymers; and non-contact "
            "van der Waals force-gradient modeling demonstrates the fundamental trade-off "
            "between non-destructive soft-sample imaging and distance-dependent lateral "
            "resolution. All mathematical invariants and physical trends are verified by "
            "9 automated unit and physics tests in <font face=\"Courier\">tests/test_afmsim.py</font>.",
            s["body"],
        )
    )

    # References
    story.append(Paragraph("References", s["h1"]))
    for index, entry in enumerate(REFERENCES):
        story.append(
            Paragraph(f"[{index + 1}] {linked_reference(entry, REFERENCE_URLS[index])}", s["ref"])
        )

    # Appendix A
    code_appendix(story, s)

    doc.build(story, canvasmaker=NumberedCanvas)
    from pypdf import PdfReader
    report_pages = len(PdfReader(str(PDF_PATH)).pages)
    if COVER_PDF.exists():
        _prepend_cover(PDF_PATH, COVER_PDF, report_pages + COVER_PAGES)
        print(f"Prepended cover page: {report_pages + COVER_PAGES} pages total")
    print(f"Wrote {PDF_PATH}")


if __name__ == "__main__":
    build()
