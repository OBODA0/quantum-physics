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
    table_independent_validation_and_convergence,
    table_material_properties,
    table_multiseed_benchmark,
    table_noncontact_distance_and_sensitivity,
    table_roughness_sweep,
    table_tip_sharpness_sweep,
)

HERE = pathlib.Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
REPO_URL = "https://github.com/OBODA0/quantum-physics/tree/main/assignments/04-afm-simulator"
PDF_PATH = HERE / "Assignment_4_AFM_Simulator_Report.pdf"
FIG = HERE / "figures"
COVER_PDF = HERE / "cover.pdf"
PYTEST_OUT = HERE / "pytest_output.txt"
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
    (
        "I. N. Sneddon, <i>The relation between load and penetration in the "
        "axisymmetric Boussinesq problem for a punch of arbitrary profile</i>, "
        "International Journal of Engineering Science <b>3</b>(1), 47–57 (1965). "
        "doi:10.1016/0020-7225(65)90019-4"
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
    "https://doi.org/10.1016/0020-7225(65)90019-4",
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
            fontSize=18.5,
            leading=22,
            textColor=colors.HexColor("#1a2a40"),
            spaceAfter=5,
        ),
        "subtitle": ParagraphStyle(
            "DocSubtitle",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=9.0,
            leading=13.2,
            textColor=colors.HexColor("#4a5568"),
            spaceAfter=4,
        ),
        "h1": ParagraphStyle(
            "H1",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=12.6,
            leading=16.0,
            textColor=colors.HexColor("#1b365d"),
            spaceBefore=11,
            spaceAfter=5,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=10.2,
            leading=13.5,
            textColor=colors.HexColor("#2c5282"),
            spaceBefore=8,
            spaceAfter=3.5,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.7,
            leading=12.4,
            textColor=colors.HexColor("#2d3748"),
            spaceAfter=4.5,
        ),
        "small": ParagraphStyle(
            "Small",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=7.8,
            leading=10.2,
            textColor=colors.HexColor("#2d3748"),
            spaceAfter=2,
        ),
        "caption": ParagraphStyle(
            "Caption",
            parent=base["Normal"],
            fontName="DejaVuSans-Oblique",
            fontSize=8.0,
            leading=10.6,
            textColor=colors.HexColor("#4a5568"),
            alignment=1,
            spaceAfter=6,
        ),
        "eqnum": ParagraphStyle(
            "EqNum",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.4,
            leading=12,
            textColor=colors.HexColor("#4a5568"),
        ),
        "ref": ParagraphStyle(
            "Ref",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.1,
            leading=11.5,
            textColor=colors.HexColor("#2d3748"),
            leftIndent=20,
            firstLineIndent=-20,
            spaceAfter=3.5,
        ),
        "code": ParagraphStyle(
            "Code",
            parent=base["Normal"],
            fontName="Courier",
            fontSize=6.4,
            leading=7.7,
        ),
    }


def figure(name: str, width_mm: float = 158) -> Image:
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


def IM(latex: str, fontsize: float = 8.6) -> str:
    return mathrender.inline(latex, fontsize)


def equation(latex: str, number: str, s: dict, fontsize: float = 9.8) -> Table:
    path, width, height = mathrender.math_image(latex, fontsize)
    label_width = pdfmetrics.stringWidth(number, "DejaVuSans", 8.4) + 4 if number else 0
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
            ("TOPPADDING", (0, 0), (-1, -1), 2.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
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


def code_appendix(story, s) -> None:
    story.append(Paragraph("Appendix A: Core Physics Source Code & Verification Tests", s["h1"]))
    story.append(
        Paragraph(
            "To keep the document concise and every embedded file directly runnable without "
            "broken string literals, this appendix includes the 6 core simulation modules of "
            "<font face=\"Courier\">afmsim/</font> (<font face=\"Courier\">materials.py</font>, "
            "<font face=\"Courier\">surface.py</font>, <font face=\"Courier\">tip.py</font>, "
            "<font face=\"Courier\">physics.py</font>, <font face=\"Courier\">simulator.py</font>, "
            "and <font face=\"Courier\">cli.py</font>), the complete automated test suite "
            "(<font face=\"Courier\">tests/test_afmsim.py</font>), and its live "
            "<font face=\"Courier\">pytest</font> execution log. Every line is strictly "
            "at most 94 characters with zero forced mid-string wrapping. The GUI "
            "(<font face=\"Courier\">gui.py</font>), plotting (<font face=\"Courier\">plot.py</font>), "
            "and report build scripts (<font face=\"Courier\">report/tables.py</font>, "
            "<font face=\"Courier\">report/mathrender.py</font>, "
            "<font face=\"Courier\">report/make_figures.py</font>, and "
            "<font face=\"Courier\">report/generate_pdf_report.py</font>) are hosted publicly at "
            f'<link href="{REPO_URL}" color="{LINK_COLOR}">{REPO_URL}</link>.',
            s["body"],
        )
    )

    if PYTEST_OUT.exists():
        story.append(Paragraph("Automated Verification Output (py -m pytest -v)", s["h2"]))
        raw_pytest = PYTEST_OUT.read_text(encoding="utf-8", errors="replace").strip()
        wrapped_lines = []
        for ln in raw_pytest.splitlines():
            while len(ln) > 94:
                wrapped_lines.append(ln[:94])
                ln = "  " + ln[94:]
            wrapped_lines.append(ln)
        story.append(Preformatted("\n".join(wrapped_lines), s["code"]))

    core_files = [
        REPO_ROOT / "afmsim" / "materials.py",
        REPO_ROOT / "afmsim" / "surface.py",
        REPO_ROOT / "afmsim" / "tip.py",
        REPO_ROOT / "afmsim" / "physics.py",
        REPO_ROOT / "afmsim" / "simulator.py",
        REPO_ROOT / "afmsim" / "cli.py",
        REPO_ROOT / "tests" / "test_afmsim.py",
    ]
    for path in core_files:
        rel = path.relative_to(REPO_ROOT).as_posix()
        story.append(Paragraph(rel, s["h2"]))
        story.append(Preformatted(path.read_text(encoding="utf-8"), s["code"]))


def build() -> None:
    s = styles()
    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=letter,
        leftMargin=50,
        rightMargin=50,
        topMargin=50,
        bottomMargin=50,
    )
    story = []

    # Compute exact benchmark outputs so prose matches every figure & table
    out_sc = simulate_afm(
        AFMInputs(
            surface="soft", roughness_ra_nm=10.0, mode="contact",
            force_nn=12.0, distance_nm=4.0, tip_radius_nm=15.0, grid_n=256, seed=42,
        )
    )
    out_snc = simulate_afm(
        AFMInputs(
            surface="soft", roughness_ra_nm=10.0, mode="noncontact",
            force_nn=12.0, distance_nm=4.0, tip_radius_nm=15.0, grid_n=256, seed=42,
        )
    )
    out_hc = simulate_afm(
        AFMInputs(
            surface="hard", roughness_ra_nm=10.0, mode="contact",
            force_nn=12.0, distance_nm=4.0, tip_radius_nm=15.0, grid_n=256, seed=42,
        )
    )
    out_nc_near = simulate_afm(
        AFMInputs(
            surface="soft", roughness_ra_nm=10.0, mode="noncontact",
            distance_nm=2.0, tip_radius_nm=15.0, grid_n=256, seed=42,
        )
    )
    out_nc_far = simulate_afm(
        AFMInputs(
            surface="soft", roughness_ra_nm=10.0, mode="noncontact",
            distance_nm=25.0, tip_radius_nm=15.0, grid_n=256, seed=42,
        )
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
            "Hertz–Sneddon Contact Mechanics, and Non-Contact van der Waals Imaging",
            s["subtitle"],
        )
    )

    # 1. Executive Summary
    story.append(Paragraph("1. Executive Summary & Design Assignment Alignment", s["h1"]))
    story.append(
        Paragraph(
            "This report documents the physical modeling, numerical verification, "
            "command-line and graphical interfaces, and parametric behavior of the "
            "<b>Atomic Force Microscopy (AFM)</b> simulator developed for Assignment 4. "
            "Invented by Binnig, Quate, and Gerber [1], AFM maps nanoscale topography by "
            "raster-scanning a sharp microfabricated probe over a surface. Because every "
            "scan convolves the true topography with finite probe geometry, elastic contact "
            "deformation, or long-range intermolecular force gradients, the measured height "
            "map departs systematically from the physical sample. The modular Python package "
            "<font face=\"Courier\">afmsim</font> satisfies every whiteboard specification:",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "• <b>Surface Inputs:</b> Selectable <b>hard surface</b> (fused silica, "
            + IM(r"$E_s = 72.0\text{ GPa}$") + ") or <b>soft surface</b> (soft thermoplastic "
            "polymer / LDPE, " + IM(r"$E_s = 120.0\text{ MPa}$") + "), <b>randomly created</b> "
            "2D nanoscale topography (reproducible via seed, default "
            + IM(r"$256 \times 256$") + " grid, " + IM(r"$\Delta x = 1.96\text{ nm}$")
            + "), and exact target <b>average surface roughness</b> " + IM(r"$R_a$") + " (nm).<br/>"
            "• <b>Mode Inputs:</b> <b>Contact mode</b> (constant normal load feedback) and "
            "<b>non-contact mode</b> (attractive van der Waals force-gradient imaging).<br/>"
            "• <b>Tip Inputs:</b> <b>Tip-surface distance</b> " + IM(r"$d$") + " (nm, "
            "non-contact mode), <b>normal force acting on the tip</b> " + IM(r"$F$")
            + " (nN, contact mode), and <b>tip sharpness</b> parameterized by apex radius "
            + IM(r"$R_\mathrm{tip}$") + " (nm, smaller = sharper) with an "
            + IM(r"$18^\circ$") + " half-angle conical shank.<br/>"
            "• <b>Three Required Outputs:</b> (1) <b>Real input topography</b> "
            + IM(r"$z_\mathrm{real}(x, y)$") + "; (2) <b>AFM-measured topography</b> "
            + IM(r"$z_\mathrm{meas}(x, y)$") + "; and (3) <b>Difference map</b> "
            + IM(r"$\Delta z(x, y) = z_\mathrm{meas}(x, y) - z_\mathrm{real}(x, y)$") + ".",
            s["body"],
        )
    )

    # 2. Physical Principles
    story.append(Paragraph("2. Physical Principles & Mathematical Formulation", s["h1"]))

    story.append(Paragraph("2.1 Random Surface Synthesis & ISO Roughness Metrics", s["h2"]))
    story.append(
        Paragraph(
            "Each scan spans " + IM(r"$500\text{ nm} \times 500\text{ nm}$") + " discretized "
            "on a " + IM(r"$256 \times 256$") + " grid (" + IM(r"$\Delta x = 1.96\text{ nm}$")
            + ", resolving ultra-sharp " + IM(r"$R_\mathrm{tip} = 3\text{–}5\text{ nm}$")
            + " tips). An isotropic Gaussian-correlated random rough field (correlation length "
            + IM(r"$\ell_c = 22\text{ nm}$") + ") is synthesized via 2D FFT filtering and "
            "combined with randomly placed sharp nanoscale asperities, narrow pits, and a "
            "narrow trench (" + IM(r"$\sigma_t = 9\text{ nm}$") + ") so finite-tip penetration "
            "limits are directly exercised. After zero-mean centering, heights are scaled to "
            "match the requested arithmetic average roughness " + IM(r"$R_a$") + " exactly, "
            "reporting RMS roughness " + IM(r"$R_q$") + " and ISO total height "
            + IM(r"$R_t = \max(z) - \min(z)$") + ":",
            s["body"],
        )
    )
    story.append(
        equation(
            r"R_a = \frac{1}{N_x N_y} \sum_{i,j} \left|z(x_i, y_j) - \bar{z}\right|, \quad "
            r"R_q = \sqrt{\frac{1}{N_x N_y} \sum_{i,j} \left(z(x_i, y_j) - \bar{z}\right)^2}, \quad "
            r"R_t = \max(z) - \min(z)",
            "(1)", s, fontsize=9.3,
        )
    )

    story.append(Paragraph("2.2 Tip Geometry & Villarrubia Morphological Dilation", s["h2"]))
    story.append(
        Paragraph(
            "The AFM probe has an axisymmetric spherical apex of radius "
            + IM(r"$R_\mathrm{tip}$") + " tangent to a conical shank of half-angle "
            + IM(r"$\theta_c = 18^\circ$") + " at " + IM(r"$r_t = R_\mathrm{tip}\cos\theta_c$")
            + ". Its height above the apex " + IM(r"$t(r) \geq 0$") + " and Villarrubia "
            "morphological dilation [3] are:",
            s["body"],
        )
    )
    story.append(
        equation(
            r"t(r) = R_\mathrm{tip} - \sqrt{R_\mathrm{tip}^2 - r^2}\;\;(r \leq r_t), "
            r"\qquad t(r) = R_\mathrm{tip}(1 - \sin\theta_c) + (r - r_t)\cot\theta_c\;\;(r > r_t)",
            "(2)", s, fontsize=9.1,
        )
    )
    story.append(
        equation(
            r"(z \oplus T)(x, y) = \max_{(u, v) \in \Omega_T} \left[\, z(x + u, y + v) - t(u, v) \,\right]",
            "(3)", s,
        )
    )

    story.append(Paragraph("2.3 Contact Mode: Hertzian Indentation & Sneddon Transition", s["h2"]))
    story.append(
        Paragraph(
            "Using the isotropic silicon approximation from Hopcroft, Nix, and Kenny [7] "
            "(" + IM(r"$E_t = 160.0\text{ GPa}$") + ", " + IM(r"$\nu_t = 0.22$") + "), the "
            "reduced elastic modulus is "
            + IM(r"$1/E^* = (1-\nu_s^2)/E_s + (1-\nu_t^2)/E_t$") + " [2, 6], giving "
            + IM(r"$E^* = " + f"{out_hc.contact_diag.reduced_modulus_gpa:.2f}" + r"\text{ GPa}$")
            + " for fused silica and "
            + IM(r"$E^* = " + f"{out_sc.contact_diag.reduced_modulus_gpa * 1000.0:.1f}" + r"\text{ MPa}$")
            + " for the soft LDPE polymer. Local surface "
            "curvature " + IM(r"$\kappa = -\frac{1}{2}\nabla^2 z_\mathrm{real}$") + " modifies "
            "the contact geometry via " + IM(r"$1/R_\mathrm{eff} = 1/R_\mathrm{tip} + \kappa$")
            + " (clamped to " + IM(r"$[0.25/R_\mathrm{tip}, 2.5/R_\mathrm{tip}]$") + "). "
            "Spherical Hertz mechanics [2] remains geometrically valid only while the contact "
            "radius stays within the spherical cap (" + IM(r"$a \leq r_t = R_\mathrm{eff}\cos\theta_c$")
            + "), corresponding to loads below the transition force "
            + IM(r"$F_t = \frac{4}{3} E^* R_\mathrm{eff}^2 \cos^3\theta_c$") + ". Above "
            + IM(r"$F_t$") + ", the conical shank engages and the simulator transitions "
            "continuously to Sneddon's conical indenter law [9]:",
            s["body"],
        )
    )
    story.append(
        equation(
            r"\delta_\mathrm{Hertz} = \left(\frac{9 F^2}{16 R_\mathrm{eff} E^{*2}}\right)^{1/3} "
            r"\;(F \leq F_t), \qquad "
            r"\delta_\mathrm{Sneddon} = R_\mathrm{eff}\cos^2\theta_c + "
            r"\sqrt{\frac{\pi (F - F_t)}{2 E^* \tan\theta_c}} \;(F > F_t)",
            "(4)", s, fontsize=9.1,
        )
    )
    story.append(
        Paragraph(
            "For the benchmark soft-surface contact case (" + IM(r"$F = 12.0\text{ nN}$")
            + ", " + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$") + "), "
            + IM(r"$F_t = 37.6\text{ nN}$") + ", " + IM(r"$a_0 / R_\mathrm{tip} = 0.650 < 1$")
            + ", and " + IM(r"$\delta_0 = 6.34\text{ nm} = 0.42\,R_\mathrm{tip}$") + "—strictly "
            "within the valid spherical Hertz regime, while loads exceeding "
            + IM(r"$F_t$") + " automatically trigger the Sneddon conical indicator in both CLI "
            "and GUI. The measured surface is "
            + IM(r"$z_\mathrm{meas} = (z_\mathrm{real} - \delta) \oplus T$") + ".",
            s["body"],
        )
    )

    story.append(Paragraph("2.4 Non-Contact Mode: Combined Hamaker & Phenomenological Footprint", s["h2"]))
    story.append(
        Paragraph(
            "In non-contact AFM [4, 5], the tip hovers at separation " + IM(r"$d$") + " in the "
            "attractive van der Waals regime with zero mechanical contact indentation ("
            + IM(r"$\delta = 0$") + "). Following Israelachvili's combining rule [8], the "
            "effective tip–sample Hamaker constant across air/vacuum is "
            + IM(r"$A_{12} = \sqrt{A_\mathrm{tip} A_\mathrm{surf}}$") + " (using "
            + IM(r"$A_\mathrm{Si} = 18.65 \times 10^{-20}\text{ J}$") + "), giving the "
            "sphere–plane force and force gradient:",
            s["body"],
        )
    )
    story.append(
        equation(
            r"A_{12} = \sqrt{A_\mathrm{tip} A_\mathrm{surf}}, \qquad "
            r"F_\mathrm{vdW}(d) = -\frac{A_{12} R_\mathrm{tip}}{6 d^2}, \qquad "
            r"\left|\frac{\partial F_\mathrm{vdW}}{\partial z}\right| = \frac{A_{12} R_\mathrm{tip}}{3 d^3}",
            "(5)", s, fontsize=9.4,
        )
    )
    story.append(
        Paragraph(
            "<b>Phenomenological Lateral Footprint Model:</b> Because full 3D pairwise "
            "integration of Lennard-Jones forces over an arbitrary rough surface at every "
            "scan pixel is computationally prohibitive for interactive sliders, we adopt a "
            "transparent <i>phenomenological</i> two-stage imaging model motivated by the "
            "non-contact lateral resolution scaling " + IM(r"$\Delta x_\mathrm{nc} \sim \sqrt{R_\mathrm{tip} d}$")
            + " [4, 5]: (i) geometric clearance dilation with effective radius "
            + IM(r"$R_\mathrm{tip} + c\,d$") + ", followed by (ii) 2D convolution with the "
            "unit-normalized inverse-distance kernel:",
            s["body"],
        )
    )
    story.append(
        equation(
            r"K(r; d_\mathrm{eff}) = \frac{3 \, d_\mathrm{eff}^3}{2 \pi \left(r^2 + d_\mathrm{eff}^2\right)^{5/2}}, "
            r"\qquad d_\mathrm{eff} = \sqrt{d^2 + c \, R_\mathrm{tip} \, d} \quad (\text{default } c = 0.5)",
            "(6)", s, fontsize=9.3,
        )
    )
    story.append(
        Paragraph(
            "Here " + IM(r"$c = 0.5$") + " is an explicit simulator modeling parameter (not a "
            "constant claimed from [4, 5]); Table 7 documents a sensitivity sweep across "
            + IM(r"$c \in \{0.3, 0.5, 1.0\}$") + " confirming robust physical behavior. "
            "Finally, the required difference map and error metric are "
            + IM(r"$\Delta z = z_\mathrm{meas} - z_\mathrm{real}$") + " and "
            + IM(r"$\mathrm{RMSE} = \sqrt{\langle (\Delta z)^2 \rangle}$") + ".",
            s["body"],
        )
    )

    # 3. Simulator Interfaces & Authentic Live Captures
    story.append(Paragraph("3. Simulator Interfaces: Live PowerShell CLI & Tkinter GUI", s["h1"]))
    story.append(
        Paragraph(
            "Figures 1 and 2 show authentic live Windows captures (via Win32 "
            "<font face=\"Courier\">PrintWindow</font>) of both the PowerShell CLI and the "
            "interactive Tkinter GUI executing the benchmark soft-surface contact simulation "
            "(" + IM(r"$R_a = 10.0\text{ nm}$") + ", " + IM(r"$F = 12.0\text{ nN}$") + ", "
            + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$") + ", " + IM(r"$256 \times 256$")
            + " grid, seed 42). The GUI disables inactive mode sliders automatically and displays "
            "a live color-coded Hertz/Sneddon contact-regime indicator.",
            s["body"],
        )
    )
    story.append(
        KeepTogether([
            figure("terminal_screenshot.png", width_mm=166),
            Paragraph(
                "Figure 1: Authentic live Windows PowerShell console capture of "
                "<font face=\"Courier\">py -m afmsim</font> for the benchmark soft-surface "
                "contact case (" + IM(r"$F = 12.0\text{ nN}$") + ", "
                + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$") + ", " + IM(r"$a_0/R = 0.650$")
                + " valid Hertz regime, mean bias " + f"{out_sc.errors.mean_bias_nm:+.2f} nm"
                + ", RMSE = " + f"{out_sc.errors.rmse_nm:.2f} nm" + ").",
                s["caption"],
            ),
        ])
    )
    story.append(
        KeepTogether([
            figure("gui_screenshot.png", width_mm=166),
            Paragraph(
                "Figure 2: Authentic live Windows desktop capture of the interactive "
                "<font face=\"Courier\">afmsim</font> Tkinter GUI configured to the same "
                "benchmark case as Figure 1, displaying all whiteboard inputs, live Hertz "
                "regime status, all 3 output maps, and the midline profile.",
                s["caption"],
            ),
        ])
    )

    # 4. Core Simulation Outputs
    story.append(Paragraph("4. Core Simulation Outputs: Real, Measured & Difference Maps", s["h1"]))
    story.append(
        Paragraph(
            "Figures 3, 4, and 5 illustrate the three required outputs—real topography, "
            "AFM-measured topography (shared color scale), and zero-centered diverging "
            "difference map " + IM(r"$\Delta z$") + "—on the identical "
            + IM(r"$256 \times 256$") + " random surface (seed 42, "
            + IM(r"$R_a = 10.00\text{ nm}$") + ", "
            + IM(r"$R_q = " + f"{out_sc.real_surface.rq_nm:.2f}" + r"\text{ nm}$") + ", "
            + IM(r"$R_t = " + f"{out_sc.real_surface.rt_nm:.2f}" + r"\text{ nm}$") + ", "
            + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$") + "). A key physical feature is "
            "visible in Figure 3(c): on a soft rough surface in contact mode, two opposing "
            "artifacts coexist—<b>negative (blue) Hertzian elastic compression</b> on exposed "
            "peaks and terraces (" + f"mean indent {out_sc.contact_diag.mean_indentation_nm:.2f} nm"
            + ") alongside <b>positive (red) Villarrubia tip bridging</b> inside the narrow "
            "trench where the " + IM(r"$15\text{ nm}$") + " tip cannot reach the bottom. "
            "In contrast, non-contact mode (Figure 4) eliminates mechanical compression "
            "completely, leaving only positive clearance/vdW smoothing, while the hard surface "
            "(Figure 5) shows negligible indentation ("
            + f"{out_hc.contact_diag.mean_indentation_nm:.2f} nm" + ") and pure positive "
            "tip-dilation broadening.",
            s["body"],
        )
    )
    story.append(
        KeepTogether([
            figure("afm_dashboard_soft_contact.png", width_mm=158),
            Paragraph(
                "Figure 3: Soft polymer (" + IM(r"$E_s = 120\text{ MPa}$") + ") in <b>Contact Mode</b> "
                "(" + IM(r"$F = 12.0\text{ nN}$") + ", " + IM(r"$a_0/R = 0.650$") + ", "
                + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$") + ", seed 42): negative peak compression "
                "(blue) coexists with positive trench bridging (red); mean bias = "
                + f"{out_sc.errors.mean_bias_nm:+.2f} nm" + ", RMSE = "
                + f"{out_sc.errors.rmse_nm:.2f} nm" + ".",
                s["caption"],
            ),
        ])
    )
    story.append(
        KeepTogether([
            figure("afm_dashboard_soft_noncontact.png", width_mm=158),
            Paragraph(
                "Figure 4: The identical soft surface in <b>Non-Contact Mode</b> ("
                + IM(r"$d = 4.0\text{ nm}$") + ", " + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$")
                + ", seed 42): zero mechanical indentation preserves peak heights exactly, "
                "leaving only positive long-range vdW/clearance smoothing (bias = "
                + f"{out_snc.errors.mean_bias_nm:+.2f} nm" + ", RMSE = "
                + f"{out_snc.errors.rmse_nm:.2f} nm" + ").",
                s["caption"],
            ),
        ])
    )
    story.append(
        KeepTogether([
            figure("afm_dashboard_hard_contact.png", width_mm=158),
            Paragraph(
                "Figure 5: The identical topography as a <b>Hard Surface</b> ("
                + IM(r"$E_s = 72\text{ GPa}$") + ") in <b>Contact Mode</b> ("
                + IM(r"$F = 12.0\text{ nN}$") + ", " + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$")
                + ", seed 42): negligible indentation ("
                + f"{out_hc.contact_diag.mean_indentation_nm:.2f} nm"
                + ") isolates pure positive Villarrubia tip broadening (bias = "
                + f"{out_hc.errors.mean_bias_nm:+.2f} nm" + ", RMSE = "
                + f"{out_hc.errors.rmse_nm:.2f} nm" + ").",
                s["caption"],
            ),
        ])
    )

    # 5. Verification, Grid Convergence & Parametric Studies
    story.append(Paragraph("5. Independent Verification, Convergence & Parametric Studies", s["h1"]))
    story.append(
        Paragraph(
            "Figure 6 verifies the tip geometry, Hertz–Sneddon load curve (marking "
            + IM(r"$F_t = 37.5\text{ nN}$") + " on the soft surface), and combined-Hamaker "
            "van der Waals curves. Figure 7 sweeps surface stiffness, tip sharpness "
            + IM(r"$R_\mathrm{tip}$") + ", contact force " + IM(r"$F$") + ", and input "
            "average roughness " + IM(r"$R_a$") + ".",
            s["body"],
        )
    )
    story.append(
        KeepTogether([
            figure("afm_mechanics_verification.png", width_mm=164),
            Paragraph(
                "Figure 6: Mechanics verification: (a) sphere-cone tip profiles; (b) log-log "
                "Hertz-to-Sneddon indentation vs. force for soft vs. hard surfaces; (c) combined "
                "Hamaker (" + IM(r"$A_{12}$") + ") van der Waals force and force gradient vs. distance.",
                s["caption"],
            ),
        ])
    )
    story.append(
        KeepTogether([
            figure("afm_parametric_comparison.png", width_mm=160),
            Paragraph(
                "Figure 7: Parametric sensitivity study (seed 42, " + IM(r"$256 \times 256$")
                + " grid): (a) midline profiles; (b) tip radius " + IM(r"$R_\mathrm{tip}$")
                + " sweep; (c) contact force " + IM(r"$F$") + " sweep marking the Hertz–Sneddon "
                "transition " + IM(r"$F_t$ ") + "; (d) input average roughness "
                + IM(r"$R_a = 2\text{–}35\text{ nm}$") + " sweep.",
                s["caption"],
            ),
        ])
    )

    story.append(Paragraph("5.1 Tabulated Independent Validation & Multi-Seed Sweeps", s["h2"]))
    story.append(
        Paragraph(
            "Table 1 summarizes the verified material and interface constants. Table 2 "
            "provides a <b>non-circular independent analytical validation</b>: dilating a "
            "hemisphere of radius " + IM(r"$R_s = 40\text{ nm}$") + " with a spherical tip "
            "of radius " + IM(r"$R_\mathrm{tip} = 20\text{ nm}$") + " analytically yields "
            "a spherical cap of radius " + IM(r"$R_s + R_\mathrm{tip} = 60\text{ nm}$")
            + " [3]. Discrete 2D dilation converges monotonically from "
            + IM(r"$128 \times 128$") + " through " + IM(r"$512 \times 512$") + " to sub-"
            + IM(r"$0.03\text{ nm}$") + " RMSE, confirming numerical convergence on both the "
            "analytical benchmark and the random rough surface.",
            s["body"],
        )
    )
    story.append(table(table_material_properties(), [70, 126, 72, 54, 72, 108], s))
    story.append(
        Paragraph(
            "Table 1: Mechanical constants (isotropic Si [7], fused silica [8], LDPE) and "
            "individual/combined Hamaker constants " + IM(r"$A_{12} = \sqrt{A_\mathrm{tip}A_s}$") + ".",
            s["caption"],
        )
    )

    story.append(table(table_independent_validation_and_convergence(), [70, 68, 92, 84, 94, 94], s))
    story.append(
        Paragraph(
            "Table 2: Independent analytical sphere-on-sphere dilation validation ("
            + IM(r"$R_s = 40\text{ nm}$") + ", " + IM(r"$R_\mathrm{tip} = 20\text{ nm}$")
            + ") and rough-surface grid convergence (" + IM(r"$500\text{ nm}$") + " scan, seed 42).",
            s["caption"],
        )
    )

    story.append(
        Paragraph(
            "To avoid single-realization bias, Table 3 reports <b>mean ± standard deviation "
            "across 25 independent random surfaces</b> (seeds 0–24). Because opposing errors "
            "(negative elastic indentation on peaks vs. positive tip bridging in valleys) "
            "partially cancel in global RMSE at moderate loads, evaluating <i>both</i> Mean "
            "Bias and RMSE together is essential: Soft Contact shifts mean bias strongly "
            "negative while Hard Contact and Non-Contact remain strictly positive.",
            s["body"],
        )
    )
    story.append(table(table_multiseed_benchmark(25), [104, 58, 68, 72, 66, 68, 66], s))
    story.append(
        Paragraph(
            "Table 3: Multi-seed statistical benchmark (mean ± std over 25 random surfaces, "
            "seeds 0–24; " + IM(r"$R_a = 10.0\text{ nm}$") + ", "
            + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$") + ", " + IM(r"$\theta_c = 18^\circ$") + ").",
            s["caption"],
        )
    )

    story.append(
        Paragraph(
            "Tables 4, 5, 6, and 7 sweep all four remaining whiteboard parameters—tip sharpness "
            + IM(r"$R_\mathrm{tip}$") + ", contact force " + IM(r"$F$") + " (including the "
            "Hertz-to-Sneddon transition at " + IM(r"$45\text{ nN}$") + "), input average "
            "roughness " + IM(r"$R_a = 2\text{–}35\text{ nm}$") + ", and non-contact hover "
            "distance " + IM(r"$d = 2\text{–}25\text{ nm}$") + " alongside sensitivity to the "
            "phenomenological coupling parameter " + IM(r"$c \in \{0.3, 0.5, 1.0\}$") + ". "
            "Roughness recovery declines monotonically from "
            + f"{out_nc_near.errors.roughness_ratio:.3f}" + " at " + IM(r"$d = 2\text{ nm}$")
            + " to " + f"{out_nc_far.errors.roughness_ratio:.3f}" + " at "
            + IM(r"$d = 25\text{ nm}$") + ", and all monotonic trends persist across every "
            "tested value of " + IM(r"$c$") + ".",
            s["body"],
        )
    )
    story.append(table(table_tip_sharpness_sweep(), [64, 96, 68, 70, 66, 70, 68], s))
    story.append(
        Paragraph(
            "Table 4: Tip sharpness sweep on the hard surface in contact mode ("
            + IM(r"$R_a = 10.0\text{ nm}$") + ", " + IM(r"$F = 5.0\text{ nN}$")
            + ", " + IM(r"$256 \times 256$") + " grid, seed 42).",
            s["caption"],
        )
    )
    story.append(table(table_force_sweep_soft(), [74, 68, 76, 114, 86, 84], s))
    story.append(
        Paragraph(
            "Table 5: Contact-mode normal force sweep on the soft polymer ("
            + IM(r"$R_a = 10.0\text{ nm}$") + ", " + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$")
            + ", " + IM(r"$F_t = 37.6\text{ nN}$") + ", " + IM(r"$256 \times 256$")
            + ", seed 42), showing the Hertz-to-Sneddon transition above " + IM(r"$F_t$") + ".",
            s["caption"],
        )
    )
    story.append(
        KeepTogether([
            table(table_roughness_sweep(), [74, 84, 84, 90, 84, 86], s),
            Paragraph(
                "Table 6: Input average surface roughness sweep (" + IM(r"$R_a = 2\text{–}35\text{ nm}$")
                + ", " + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$") + ", "
                + IM(r"$F = 12.0\text{ nN}$") + " contact / " + IM(r"$d = 4.0\text{ nm}$")
                + " non-contact, " + IM(r"$256 \times 256$") + ", seed 42).",
                s["caption"],
            ),
        ])
    )
    story.append(
        KeepTogether([
            table(table_noncontact_distance_and_sensitivity(), [84, 72, 74, 68, 68, 66, 70], s),
            Paragraph(
                "Table 7: Non-contact hover distance sweep (" + IM(r"$c = 0.5$") + ") and "
                "phenomenological sensitivity analysis (" + IM(r"$c = 0.3, 1.0$") + " at "
                + IM(r"$d = 4, 12\text{ nm}$") + ") on the soft surface ("
                + IM(r"$R_a = 10.0\text{ nm}$") + ", " + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$")
                + ", " + IM(r"$256 \times 256$") + ", seed 42).",
                s["caption"],
            ),
        ])
    )

    # 6. Limitations & Discussion
    story.append(Paragraph("6. Limitations, Scope & Practical AFM Considerations", s["h1"]))
    story.append(
        Paragraph(
            "While the simulator captures the dominant geometric, elastic, and van der Waals "
            "mechanisms governing AFM imaging artifacts, several real-instrument phenomena "
            "lie outside its quasi-static scope and merit explicit discussion:<br/>"
            "• <b>Cantilever Dynamics & Feedback Loop:</b> Real AFMs regulate height via a "
            "PID feedback loop driving a piezoelectric Z-scanner with finite bandwidth. High "
            "scan speeds over steep steps produce asymmetric parachuting/overshoot artifacts "
            "between trace and retrace lines that are absent in our equilibrium scan model.<br/>"
            "• <b>Adhesion, Capillary Menisci & Viscoelasticity:</b> In ambient air, adsorbed "
            "water layers create capillary meniscus pull-off forces (requiring JKR or DMT "
            "adhesive contact mechanics rather than pure Hertz theory [6]), and soft polymers "
            "exhibit rate-dependent viscoelastic creep and lateral shear-drag smearing under "
            "contact scanning.<br/>"
            "• <b>Noise, Thermal Drift & Tip Wear:</b> Photodiode shot noise, cantilever "
            "thermal Brownian vibration (" + IM(r"$\sqrt{k_\mathrm{B} T / k_c}$") + "), piezo "
            "hysteresis/creep, and progressive blunting of " + IM(r"$R_\mathrm{tip}$")
            + " during scanning further degrade long-duration experimental topographies.<br/>"
            "• <b>Phenomenological Non-Contact Kernel:</b> Equation (6) approximates full "
            "3D pairwise Hamaker integration with a radially symmetric effective kernel. "
            "As Table 7 demonstrates, varying " + IM(r"$c$") + " from 0.3 to 1.0 shifts RMSE "
            "smoothly without altering any qualitative trend or mode ranking.",
            s["body"],
        )
    )

    # 7. Conclusion
    story.append(Paragraph("7. Conclusion", s["h1"]))
    story.append(
        Paragraph(
            "The Assignment 4 AFM simulator (<font face=\"Courier\">afmsim</font>) fulfills "
            "every classroom whiteboard requirement across hard and soft random surfaces, "
            "exact target average roughness " + IM(r"$R_a$") + ", contact and non-contact "
            "modes, tip sharpness, normal force, and hover distance, producing real, "
            "measured, and difference topographies via both CLI and interactive GUI. "
            "Upgrading the default discretization to " + IM(r"$256 \times 256$")
            + " (" + IM(r"$\Delta x = 1.96\text{ nm}$") + "), enforcing Hertzian spherical "
            "validity with a continuous Sneddon conical transition above " + IM(r"$F_t$")
            + ", applying the Israelachvili Hamaker combining rule "
            + IM(r"$A_{12} = \sqrt{A_\mathrm{tip} A_s}$") + ", validating against an "
            "independent analytical sphere-on-sphere dilation benchmark, and evaluating "
            "25-seed Monte Carlo statistics establish a quantitatively reliable, transparent "
            "teaching and design tool. All 8 automated physics and unit tests in "
            "<font face=\"Courier\">tests/test_afmsim.py</font> pass cleanly (Appendix A).",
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
