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

from afmsim.materials import SURFACES, reduced_modulus_pa
from afmsim.physics import hertz_transition_force_nn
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
    (
        "L. Bergström, <i>Hamaker constants of inorganic materials</i>, "
        "Advances in Colloid and Interface Science <b>70</b>, 125–169 (1997). "
        "doi:10.1016/S0001-8686(97)00003-1"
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
    "https://doi.org/10.1016/S0001-8686(97)00003-1",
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
            leading=13.0,
            textColor=colors.HexColor("#4a5568"),
            spaceAfter=4,
        ),
        "h1": ParagraphStyle(
            "H1",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=12.4,
            leading=15.8,
            textColor=colors.HexColor("#1b365d"),
            spaceBefore=10,
            spaceAfter=4.5,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=10.1,
            leading=13.2,
            textColor=colors.HexColor("#2c5282"),
            spaceBefore=7,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.6,
            leading=12.2,
            textColor=colors.HexColor("#2d3748"),
            spaceAfter=4,
        ),
        "small": ParagraphStyle(
            "Small",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=7.6,
            leading=10.0,
            textColor=colors.HexColor("#2d3748"),
            spaceAfter=2,
        ),
        "caption": ParagraphStyle(
            "Caption",
            parent=base["Normal"],
            fontName="DejaVuSans-Oblique",
            fontSize=7.9,
            leading=10.4,
            textColor=colors.HexColor("#4a5568"),
            alignment=1,
            spaceAfter=5.5,
        ),
        "eqnum": ParagraphStyle(
            "EqNum",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.3,
            leading=11.5,
            textColor=colors.HexColor("#4a5568"),
        ),
        "ref": ParagraphStyle(
            "Ref",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.0,
            leading=11.3,
            textColor=colors.HexColor("#2d3748"),
            leftIndent=20,
            firstLineIndent=-20,
            spaceAfter=3,
        ),
        "code": ParagraphStyle(
            "Code",
            parent=base["Normal"],
            fontName="Courier",
            fontSize=6.3,
            leading=7.5,
        ),
    }


def figure(name: str, width_mm: float = 152) -> Image:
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
            self.drawString(50, 11 * 72 - 36, REPORT_TITLE)
        self.drawString(50, 34, FOOTER_TITLE)
        self.drawRightString(
            8.5 * 72 - 50, 34, f"Page {self._pageNumber + COVER_PAGES} of {total}"
        )
        self.setStrokeColor(colors.HexColor("#dddddd"))
        self.setLineWidth(0.6)
        if self._pageNumber > 1:
            self.line(50, 11 * 72 - 42, 8.5 * 72 - 50, 11 * 72 - 42)
        self.line(50, 46, 8.5 * 72 - 50, 46)
        self.restoreState()


def _prepend_cover(report_path: pathlib.Path, cover_path: pathlib.Path, total: int) -> None:
    import io
    from pypdf import PdfReader, PdfWriter

    buffer = io.BytesIO()
    overlay = canvas.Canvas(buffer, pagesize=letter)
    overlay.setFont("DejaVuSans", 8)
    overlay.setFillColor(colors.HexColor("#555555"))
    overlay.drawString(50, 34, FOOTER_TITLE)
    overlay.drawRightString(8.5 * 72 - 50, 34, f"Page 1 of {total}")
    overlay.setStrokeColor(colors.HexColor("#dddddd"))
    overlay.setLineWidth(0.6)
    overlay.line(50, 46, 8.5 * 72 - 50, 46)
    overlay.showPage()
    overlay.save()
    buffer.seek(0)

    writer = PdfWriter()
    # pypdf 7.0.0 removed merge_page/replace_contents on a page that is not attached to a
    # writer, which is what the older builds above did. Attach the cover first, then merge.
    writer.add_page(PdfReader(str(cover_path)).pages[0])
    writer.pages[0].merge_page(PdfReader(buffer).pages[0])
    for page in PdfReader(str(report_path)).pages:
        writer.add_page(page)
    temporary = report_path.with_suffix(".with-cover.pdf")
    with open(temporary, "wb") as handle:
        writer.write(handle)
    temporary.replace(report_path)


def IM(latex: str, fontsize: float = 8.5) -> str:
    return mathrender.inline(latex, fontsize)


def equation(latex: str, number: str, s: dict, fontsize: float = 9.6) -> Table:
    path, width, height = mathrender.math_image(latex, fontsize)
    label_width = pdfmetrics.stringWidth(number, "DejaVuSans", 8.3) + 4 if number else 0
    number_width = max(41.0, min(140.0, label_width))
    grid = Table(
        [[Image(str(path), width=width, height=height), Paragraph(number, s["eqnum"])]],
        colWidths=[505 - number_width, number_width],
    )
    grid.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (0, 0), "CENTER"),
            ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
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
    story.append(
        Paragraph("Appendix A: Complete Runnable afmsim Package & Verification Suite", s["h1"])
    )
    story.append(
        Paragraph(
            "This appendix embeds the <b>complete, self-contained</b> "
            "<font face=\"Courier\">afmsim/</font> package (all 10 modules: "
            "<font face=\"Courier\">__init__.py</font>, <font face=\"Courier\">__main__.py</font>, "
            "<font face=\"Courier\">materials.py</font>, <font face=\"Courier\">surface.py</font>, "
            "<font face=\"Courier\">tip.py</font>, <font face=\"Courier\">physics.py</font>, "
            "<font face=\"Courier\">simulator.py</font>, <font face=\"Courier\">plot.py</font>, "
            "<font face=\"Courier\">gui.py</font>, and <font face=\"Courier\">cli.py</font>), "
            "the full automated test suite (<font face=\"Courier\">tests/test_afmsim.py</font>), "
            "and its live UTF-8 <font face=\"Courier\">pytest</font> execution log. Every line "
            "in all 11 Python files is strictly at most 94 characters with zero forced mid-string "
            "wrapping, so every file is directly runnable. The full repository (including PDF "
            "report scripts) is hosted publicly at "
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

    all_files = sorted((REPO_ROOT / "afmsim").glob("*.py")) + [
        REPO_ROOT / "tests" / "test_afmsim.py"
    ]
    for path in all_files:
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
        topMargin=48,
        bottomMargin=48,
    )
    story = []

    # Compute exact dynamic benchmark values (zero hardcoded drift)
    e_soft = reduced_modulus_pa(SURFACES["soft"])
    f_t_soft = hertz_transition_force_nn(15.0, e_soft)

    out_sc = simulate_afm(
        AFMInputs(
            surface="soft", roughness_ra_nm=10.0, mode="contact",
            force_nn=2.5, distance_nm=4.0, tip_radius_nm=15.0, grid_n=256, seed=42,
        )
    )
    out_snc = simulate_afm(
        AFMInputs(
            surface="soft", roughness_ra_nm=10.0, mode="noncontact",
            force_nn=2.5, distance_nm=4.0, tip_radius_nm=15.0, grid_n=256, seed=42,
        )
    )
    out_hc = simulate_afm(
        AFMInputs(
            surface="hard", roughness_ra_nm=10.0, mode="contact",
            force_nn=2.5, distance_nm=4.0, tip_radius_nm=15.0, grid_n=256, seed=42,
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
            "Hertz–Sneddon Contact Mechanics, and Constant Force-Gradient Non-Contact Imaging",
            s["subtitle"],
        )
    )

    # 1. Executive Summary
    story.append(Paragraph("1. Executive Summary & Design Assignment Alignment", s["h1"]))
    story.append(
        Paragraph(
            "This report presents the physical modeling, independent numerical validation, "
            "CLI and interactive GUI implementation, and parametric analysis of the "
            "<b>Atomic Force Microscopy (AFM)</b> simulator designed for Assignment 4. "
            "Introduced by Binnig, Quate, and Gerber [1], AFM maps nanoscale topography by "
            "raster-scanning a sharp microfabricated probe over a surface. Measured images "
            "differ systematically from true topography due to finite tip geometry, local "
            "elastic contact deformation, and long-range van der Waals forces. The complete "
            "Python package <font face=\"Courier\">afmsim</font> implements every classroom "
            "whiteboard requirement:",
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
            "<b>non-contact mode</b> (constant attractive van der Waals force-gradient feedback).<br/>"
            "• <b>Tip Inputs:</b> <b>Tip-surface distance</b> " + IM(r"$d$") + " (nm, "
            "non-contact mode), <b>normal force acting on the tip</b> " + IM(r"$F$")
            + " (nN, contact mode), and <b>tip sharpness</b> parameterized by apex radius "
            + IM(r"$R_\mathrm{tip}$") + " (nm, smaller = sharper) with an "
            + IM(r"$18^\circ$") + " conical shank.<br/>"
            "• <b>Three Required Outputs:</b> (1) <b>Real input topography</b> "
            + IM(r"$z_\mathrm{real}(x, y)$") + "; (2) <b>AFM-measured topography</b> "
            + IM(r"$z_\mathrm{meas}(x, y)$") + "; and (3) <b>Difference map</b> "
            + IM(r"$\Delta z = z_\mathrm{meas} - z_\mathrm{real}$") + " quantified by both "
            "raw RMSE and mean-leveled shape RMSE (" + IM(r"$\mathrm{std}(\Delta z)$")
            + "). Appendix B further evaluates the <b>broken-tip imaging scenario</b> "
            "(sharp vs. fractured blunt apex in both contact and non-contact modes).",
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
            + "). An isotropic Gaussian-correlated random rough field ("
            + IM(r"$\ell_c = 22\text{ nm}$") + ") is synthesized in 2D Fourier space and "
            "combined with randomly placed sharp nanoscale asperities, narrow pits, and a "
            "<b>randomly oriented</b> narrow trench (" + IM(r"$\phi \sim \mathcal{U}(0,\pi)$")
            + ", width " + IM(r"$\sigma_t = 9\text{ nm}$") + "). After zero-mean centering, "
            "the height field is normalized to hit the target arithmetic average roughness "
            + IM(r"$R_a$") + " exactly, alongside RMS roughness " + IM(r"$R_q$") + " and ISO "
            "total peak-to-valley height " + IM(r"$R_t = \max(z) - \min(z)$") + ":",
            s["body"],
        )
    )
    story.append(
        equation(
            r"R_a = \frac{1}{N_x N_y} \sum_{i,j} \left|z(x_i, y_j) - \bar{z}\right|, \quad "
            r"R_q = \sqrt{\frac{1}{N_x N_y} \sum_{i,j} \left(z(x_i, y_j) - \bar{z}\right)^2}, \quad "
            r"R_t = \max(z) - \min(z)",
            "(1)", s, fontsize=9.1,
        )
    )

    story.append(Paragraph("2.2 Tip Geometry & Villarrubia Morphological Dilation", s["h2"]))
    story.append(
        Paragraph(
            "The AFM probe consists of an axisymmetric spherical apex of radius "
            + IM(r"$R_\mathrm{tip}$") + " smoothly tangent to a conical shank of half-angle "
            + IM(r"$\theta_c = 18^\circ$") + " at " + IM(r"$r_t = R_\mathrm{tip}\cos\theta_c$")
            + ". Its profile " + IM(r"$t(r) \geq 0$") + " and Villarrubia dilation [3] are:",
            s["body"],
        )
    )
    story.append(
        equation(
            r"t(r) = R_\mathrm{tip} - \sqrt{R_\mathrm{tip}^2 - r^2}\;\;(r \leq r_t), "
            r"\qquad t(r) = R_\mathrm{tip}(1 - \sin\theta_c) + (r - r_t)\cot\theta_c\;\;(r > r_t)",
            "(2)", s, fontsize=9.0,
        )
    )
    story.append(
        equation(
            r"(z \oplus T)(x, y) = \max_{(u, v) \in \Omega_T} \left[\, z(x + u, y + v) - t(u, v) \,\right]",
            "(3)", s,
        )
    )

    story.append(Paragraph("2.3 Contact Mode: Hertz–Sneddon Mechanics & Plasticity Check", s["h2"]))
    story.append(
        Paragraph(
            "For the silicon probe we adopt the recommended isotropic polycrystalline silicon "
            "approximation from Hopcroft, Nix, and Kenny [7] (" + IM(r"$E_t = 160.0\text{ GPa}$")
            + ", " + IM(r"$\nu_t = 0.22$") + "). Although commercial AFM probes are typically "
            "single-crystal silicon, crystallographic orientation varies across vendors and the "
            "reduced modulus " + IM(r"$1/E^* = (1-\nu_s^2)/E_s + (1-\nu_t^2)/E_t$") + " [2, 6] "
            "is dominated by the sample (varying " + IM(r"$E_t$") + " across Si's anisotropic "
            "range " + IM(r"$130\text{–}188\text{ GPa}$") + " shifts LDPE " + IM(r"$E^*$")
            + " by " + IM(r"$< 0.03\%$") + " and silica by up to " + IM(r"$\approx 7\%$")
            + " [" + IM(r"$-6.6\%$") + " to " + IM(r"$+4.8\%$") + "]), yielding "
            + IM(r"$E^* = " + f"{out_hc.contact_diag.reduced_modulus_gpa:.2f}" + r"\text{ GPa}$")
            + " for fused silica and "
            + IM(r"$E^* = " + f"{out_sc.contact_diag.reduced_modulus_gpa * 1000.0:.1f}" + r"\text{ MPa}$")
            + " for LDPE. To reflect higher local stress on sharp convex "
            "asperities than in concave valleys, we introduce a <i>heuristic local-curvature "
            "coupling</i> " + IM(r"$1/R_\mathrm{eff} = 1/R_\mathrm{tip} + \kappa$") + " (where "
            + IM(r"$\kappa = -\frac{1}{2}\nabla^2 z_\mathrm{smooth}$") + " after tip-scale "
            "Gaussian pre-smoothing, clamped to "
            + IM(r"$[0.25/R_\mathrm{tip}, 2.5/R_\mathrm{tip}]$") + "; note that this local "
            "coupling is a simulator heuristic, not an exact 3D Boussinesq solution). "
            "Classical spherical Hertz contact [2] is strictly small-strain when "
            + IM(r"$a_0 / R_\mathrm{tip} \ll 1$") + " (flagged here at "
            + IM(r"$a_0 / R_\mathrm{tip} < 0.40$") + ") and reaches the cone tangency at "
            + IM(r"$F_t = \frac{4}{3} E^* R_\mathrm{eff}^2 \cos^3\theta_c$") + " ("
            + f"{f_t_soft:.1f} nN" + " on flat LDPE at " + IM(r"$R_\mathrm{tip}=15\text{ nm}$")
            + "). For deep loads " + IM(r"$F > F_t$") + ", we switch via a <i>value-continuous "
            "piecewise approximation</i> to Sneddon's conical asymptote [9] (note: because "
            + IM(r"$\delta - \delta_t \propto \sqrt{F - F_t}$") + ", the derivative "
            + IM(r"$\mathrm{d}\delta/\mathrm{d}F \to \infty$") + " as " + IM(r"$F \to F_t^+$")
            + "; this branch is an approximate transition rather than an exact blunt-cone solution):",
            s["body"],
        )
    )
    story.append(
        equation(
            r"\delta_\mathrm{Hertz} = \left(\frac{9 F^2}{16 R_\mathrm{eff} E^{*2}}\right)^{1/3} "
            r"\;(F \leq F_t), \qquad "
            r"\delta_\mathrm{Sneddon,approx} = R_\mathrm{eff}\cos^2\theta_c + "
            r"\sqrt{\frac{\pi (F - F_t)}{2 E^* \tan\theta_c}} \;(F > F_t)",
            "(4)", s, fontsize=8.9,
        )
    )
    story.append(
        Paragraph(
            "In addition, within the spherical Hertz regime (" + IM(r"$F \leq F_t$") + "), the "
            "simulator evaluates the peak Hertzian contact pressure "
            + IM(r"$p_0 = \frac{3 F}{2 \pi a_0^2}$") + " against Johnson's [2] initial subsurface "
            "yielding criterion " + IM(r"$p_0 \approx 1.6\,\sigma_y$") + " ("
            + IM(r"$19.2\text{ MPa}$") + " for bulk LDPE with " + IM(r"$\sigma_y \approx 12\text{ MPa}$")
            + " vs. " + IM(r"$11.2\text{ GPa}$") + " for fused silica). Because effective nanoscale "
            "indentation hardness typically exceeds macroscopic bulk " + IM(r"$\sigma_y$")
            + " (indentation size effect), the flag " + IM(r"$p_0 > 1.6\,\sigma_y$") + " serves "
            "strictly as a <i>conservative macroscopic indicator</i> of potential plastic onset "
            "rather than an exact nanoscale failure threshold. At our representative contact-AFM "
            "benchmark (" + IM(r"$F = 2.5\text{ nN}$") + ", " + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$")
            + "), " + IM(r"$a_0 / R_\mathrm{tip} = " + f"{out_sc.contact_diag.a_over_r_ratio:.3f}" + r" < 0.40$")
            + " (near the upper edge of small-strain Hertz; Table 5 also evaluates "
            + IM(r"$1.0\text{ nN}$") + " at " + IM(r"$a_0/R = 0.284$") + ") and "
            + IM(r"$\delta_0 = " + f"{out_sc.contact_diag.flat_indentation_nm:.2f}" + r"\text{ nm}$")
            + ", while " + IM(r"$p_0 = " + f"{out_sc.contact_diag.peak_pressure_mpa:.1f}" + r"\text{ MPa}$")
            + " triggers the coarse plasticity flag in both CLI and GUI; in the conical Sneddon "
            "branch (" + IM(r"$F > F_t$") + "), Hertz " + IM(r"$p_0$") + " is omitted because a "
            "sharp cone has a logarithmic apex pressure singularity. The measured topography is "
            + IM(r"$z_\mathrm{meas} = (z_\mathrm{real} - \delta) \oplus T$") + ".",
            s["body"],
        )
    )

    story.append(Paragraph("2.4 Non-Contact Mode: Constant Force-Gradient & Material Coupling", s["h2"]))
    story.append(
        Paragraph(
            "In non-contact AFM [4, 5], mechanical indentation vanishes (" + IM(r"$\delta = 0$")
            + "). Using Israelachvili's combining rule [8] "
            + IM(r"$A_{12} = \sqrt{A_\mathrm{tip} A_\mathrm{surf}}$") + " with "
            + IM(r"$A_{\mathrm{SiO}_2} = 6.5 \times 10^{-20}\text{ J}$") + " [8, 10], "
            + IM(r"$A_\mathrm{LDPE} = 5.0 \times 10^{-20}\text{ J}$") + " [8], and a "
            "representative simulator value for bulk silicon "
            + IM(r"$A_\mathrm{Si} = 18.65 \times 10^{-20}\text{ J}$") + " (literature Lifshitz "
            "estimates vary with dielectric model [6, 8, 10]), a <b>constant force-gradient "
            "feedback setpoint</b> referenced to hard "
            "silica at nominal distance " + IM(r"$d$") + " ("
            + IM(r"$k_\mathrm{set} = A_{12,\mathrm{ref}} R_\mathrm{tip} / (3 d^3)$")
            + ") adjusts the equilibrium separation on any sample to (referencing "
            + IM(r"$k_\mathrm{set}$") + " to silica at user input " + IM(r"$d$")
            + " preserves direct compatibility with the assignment's distance parameter "
            "while introducing material-dependent Hamaker coupling):",
            s["body"],
        )
    )
    story.append(
        equation(
            r"d_\mathrm{eq} = d \left(\frac{A_{12}}{A_{12,\mathrm{ref}}}\right)^{1/3}, \qquad "
            r"F_\mathrm{vdW}(d_\mathrm{eq}) = -\frac{A_{12} R_\mathrm{tip}}{6 d_\mathrm{eq}^2}, \qquad "
            r"\left|\frac{\partial F_\mathrm{vdW}}{\partial z}\right| = \frac{A_{12} R_\mathrm{tip}}{3 d_\mathrm{eq}^3}",
            "(5)", s, fontsize=9.1,
        )
    )
    story.append(
        Paragraph(
            "Thus " + IM(r"$A_{12}$") + " directly governs the imaged topography: LDPE "
            "(" + IM(r"$A_{12} = 9.66 \times 10^{-20}\text{ J}$") + ") tracks "
            + IM(r"$4.3\%$") + " closer (" + IM(r"$d_\mathrm{eq} = 3.83\text{ nm}$") + " at "
            + IM(r"$d = 4.0\text{ nm}$") + ") than silica (" + IM(r"$4.00\text{ nm}$") + ") to "
            "maintain constant force gradient. We then apply a <i>phenomenological lateral "
            "footprint model</i> motivated by " + IM(r"$\Delta x_\mathrm{nc} \sim \sqrt{R_\mathrm{tip} d}$")
            + " [4, 5]—clearance dilation at " + IM(r"$R_\mathrm{tip} + c\,d_\mathrm{eq}$")
            + " followed by convolution with the normalized kernel (Table 7 tests "
            + IM(r"$c \in \{0.3, 0.5, 1.0\}$") + "):",
            s["body"],
        )
    )
    story.append(
        equation(
            r"K(r; d_\mathrm{eff}) = \frac{3 \, d_\mathrm{eff}^3}{2 \pi \left(r^2 + d_\mathrm{eff}^2\right)^{5/2}}, "
            r"\qquad d_\mathrm{eff} = \sqrt{d_\mathrm{eq}^2 + c \, R_\mathrm{tip} \, d_\mathrm{eq}} \quad (\text{default } c = 0.5)",
            "(6)", s, fontsize=9.1,
        )
    )
    story.append(
        Paragraph(
            "Because experimental AFM images typically undergo offset removal (and first-order "
            "tilt subtraction), we apply <b>mean-leveling</b> (" + IM(r"$\Delta z - \langle\Delta z\rangle$")
            + ") to decompose the difference map via the exact Pythagorean identity "
            + IM(r"$\mathrm{RMSE}^2 = \langle\Delta z\rangle^2 + \mathrm{RMSE}_\mathrm{leveled}^2$")
            + ", where " + IM(r"$\mathrm{RMSE}_\mathrm{leveled} = \mathrm{std}(\Delta z)$")
            + " isolates shape distortion from uniform vertical indentation bias.",
            s["body"],
        )
    )

    # 3. Live Interfaces
    story.append(Paragraph("3. Simulator Interfaces: Live PowerShell CLI & Tkinter GUI", s["h1"]))
    story.append(
        Paragraph(
            "Figures 1 and 2 show live Windows captures of the PowerShell CLI and Tkinter GUI "
            "running the soft-contact benchmark ("
            + IM(r"$R_a = 10.0\text{ nm}$") + ", " + IM(r"$F = 2.5\text{ nN}$") + ", "
            + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$") + ", " + IM(r"$256 \times 256$")
            + ", seed 42). The GUI displays live Hertz/Sneddon regime classification and a "
            "red coarse plasticity flag whenever " + IM(r"$p_0 > 1.6\,\sigma_y$") + ".",
            s["body"],
        )
    )
    story.append(
        KeepTogether([
            figure("terminal_screenshot.png", width_mm=164),
            Paragraph(
                "Figure 1: Authentic live Windows PowerShell capture of "
                "<font face=\"Courier\">py -m afmsim</font> for the soft-surface small-strain "
                "benchmark (" + IM(r"$F = 2.5\text{ nN}$") + ", "
                + IM(r"$a_0/R = " + f"{out_sc.contact_diag.a_over_r_ratio:.3f}" + r" < 0.40$")
                + ", " + IM(r"$p_0 = " + f"{out_sc.contact_diag.peak_pressure_mpa:.1f}" + r"\text{ MPa}$")
                + " yield alert, Raw RMSE = " + f"{out_sc.errors.rmse_nm:.2f} nm"
                + ", Leveled RMSE = " + f"{out_sc.errors.leveled_rmse_nm:.2f} nm" + ").",
                s["caption"],
            ),
        ])
    )
    story.append(
        KeepTogether([
            figure("gui_screenshot.png", width_mm=164),
            Paragraph(
                "Figure 2: Authentic live Windows desktop capture of the interactive "
                "<font face=\"Courier\">afmsim</font> Tkinter GUI for the same benchmark as "
                "Figure 1, displaying all controls, small-strain Hertz status, yield alert, "
                "and all three output maps plus the midline cross-section.",
                s["caption"],
            ),
        ])
    )

    # 4. Core Simulation Outputs (tight layout, zero half-blank pages)
    story.append(Paragraph("4. Core Simulation Outputs: Real, Measured & Difference Maps", s["h1"]))
    story.append(
        Paragraph(
            "Figures 3, 4, and 5 present the three required outputs—real topography, "
            "AFM-measured topography (shared height scale), and zero-centered difference map "
            + IM(r"$\Delta z$") + "—on the identical randomly generated "
            + IM(r"$256 \times 256$") + " surface (seed 42, "
            + IM(r"$R_a = 10.00\text{ nm}$") + ", "
            + IM(r"$R_q = " + f"{out_sc.real_surface.rq_nm:.2f}" + r"\text{ nm}$") + ", "
            + IM(r"$R_t = " + f"{out_sc.real_surface.rt_nm:.2f}" + r"\text{ nm}$") + ", "
            + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$") + ", randomly oriented trench). "
            "On the soft surface in contact mode (Figure 3), negative Hertzian compression "
            "(" + f"mean indent {out_sc.contact_diag.mean_indentation_nm:.2f} nm" + ") "
            "partially offsets positive tip-bridging in the narrow trench, lowering Raw RMSE "
            "to " + f"{out_sc.errors.rmse_nm:.2f} nm" + " even though Leveled RMSE ("
            + f"{out_sc.errors.leveled_rmse_nm:.2f} nm" + ") clearly reveals the true shape "
            "distortion.",
            s["body"],
        )
    )
    story.append(
        KeepTogether([
            figure("afm_dashboard_soft_contact.png", width_mm=132),
            Paragraph(
                "Figure 3: Soft polymer (" + IM(r"$E_s = 120\text{ MPa}$") + ") in <b>Contact Mode</b> "
                "(" + IM(r"$F = 2.5\text{ nN}$") + ", "
                + IM(r"$a_0/R = " + f"{out_sc.contact_diag.a_over_r_ratio:.3f}" + r"$") + ", "
                + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$") + "): Bias = "
                + f"{out_sc.errors.mean_bias_nm:+.2f} nm" + ", Raw RMSE = "
                + f"{out_sc.errors.rmse_nm:.2f} nm" + ", Leveled RMSE = "
                + f"{out_sc.errors.leveled_rmse_nm:.2f} nm" + ".",
                s["caption"],
            ),
        ])
    )
    story.append(
        Paragraph(
            "Switching the identical soft surface to <b>Non-Contact Mode</b> (Figure 4, "
            + IM(r"$d = 4.0\text{ nm}$") + ", "
            + IM(r"$d_\mathrm{eq} = " + f"{out_snc.noncontact_diag.equilibrium_distance_nm:.2f}" + r"\text{ nm}$")
            + ") eliminates mechanical indentation and plastic-yield risk completely, "
            "yielding purely positive long-range vdW/clearance smoothing. Scanning the "
            "identical topography as a <b>Hard Surface</b> in contact mode (Figure 5, "
            + f"mean indent {out_hc.contact_diag.mean_indentation_nm:.2f} nm" + ", strictly "
            "elastic " + IM(r"$p_0 \ll 1.6\,\sigma_y$") + ") isolates pure positive Villarrubia "
            "tip-broadening.",
            s["body"],
        )
    )
    story.append(
        KeepTogether([
            figure("afm_dashboard_soft_noncontact.png", width_mm=132),
            Paragraph(
                "Figure 4: The identical soft surface in <b>Non-Contact Mode</b> ("
                + IM(r"$d = 4.0\text{ nm}$") + ", "
                + IM(r"$d_\mathrm{eq} = 3.83\text{ nm}$") + ", "
                + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$") + "): zero indentation, Bias = "
                + f"{out_snc.errors.mean_bias_nm:+.2f} nm" + ", Raw RMSE = "
                + f"{out_snc.errors.rmse_nm:.2f} nm" + ", Leveled RMSE = "
                + f"{out_snc.errors.leveled_rmse_nm:.2f} nm" + ".",
                s["caption"],
            ),
        ])
    )
    story.append(
        KeepTogether([
            figure("afm_dashboard_hard_contact.png", width_mm=132),
            Paragraph(
                "Figure 5: The identical topography as a <b>Hard Surface</b> ("
                + IM(r"$E_s = 72\text{ GPa}$") + ") in <b>Contact Mode</b> ("
                + IM(r"$F = 2.5\text{ nN}$") + ", " + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$")
                + "): negligible indentation (" + f"{out_hc.contact_diag.mean_indentation_nm:.2f} nm"
                + "), Bias = " + f"{out_hc.errors.mean_bias_nm:+.2f} nm" + ", Raw RMSE = "
                + f"{out_hc.errors.rmse_nm:.2f} nm" + ", Leveled RMSE = "
                + f"{out_hc.errors.leveled_rmse_nm:.2f} nm" + ".",
                s["caption"],
            ),
        ])
    )

    # 5. Verification, Grid Convergence & Parametric Studies
    story.append(Paragraph("5. Independent Verification, Convergence & Parametric Studies", s["h1"]))
    story.append(
        Paragraph(
            "Figure 6 verifies tip profiles, the Hertz-to-Sneddon approximation (marking "
            + IM(r"$F_t = " + f"{f_t_soft:.1f}" + r"\text{ nN}$") + " on soft LDPE), and "
            "combined-Hamaker van der Waals curves for both hard and soft surfaces. Figure 7 "
            "sweeps mode/stiffness profiles, tip sharpness " + IM(r"$R_\mathrm{tip}$")
            + ", contact force " + IM(r"$F$") + ", and input average roughness "
            + IM(r"$R_a$") + " using leveled shape RMSE.",
            s["body"],
        )
    )
    story.append(
        KeepTogether([
            figure("afm_mechanics_verification.png", width_mm=164),
            Paragraph(
                "Figure 6: Mechanics verification: (a) sphere-cone tip profiles; (b) log-log "
                "Hertz–Sneddon approximation marking " + IM(r"$F_t = " + f"{f_t_soft:.1f}" + r"\text{ nN}$")
                + " (note slope kink at " + IM(r"$F_t$") + "); (c) combined Hamaker ("
                + IM(r"$A_{12}$") + ") van der Waals curves for hard vs. soft surfaces.",
                s["caption"],
            ),
        ])
    )
    story.append(
        KeepTogether([
            figure("afm_parametric_comparison.png", width_mm=158),
            Paragraph(
                "Figure 7: Parametric sensitivity study (seed 42, " + IM(r"$256 \times 256$")
                + " grid): (a) midline profiles; (b) Leveled RMSE vs. tip radius "
                + IM(r"$R_\mathrm{tip}$") + "; (c) contact force sweep showing Raw RMSE, Mean "
                "Indentation, and " + IM(r"$F_t = " + f"{f_t_soft:.1f}" + r"\text{ nN}$")
                + "; (d) Leveled RMSE vs. input roughness " + IM(r"$R_a = 2\text{–}35\text{ nm}$") + ".",
                s["caption"],
            ),
        ])
    )

    story.append(Paragraph("5.1 Tabulated Independent Validation & Multi-Seed Sweeps", s["h2"]))
    story.append(
        Paragraph(
            "Table 1 lists all mechanical, yield, and Hamaker constants. Table 2 "
            "performs <b>two independent grid-convergence checks on the identical "
            + IM(r"$500\text{ nm}$") + " domain</b>: (i) analytical sphere-on-sphere dilation "
            "(" + IM(r"$R_s = 40\text{ nm}$") + " dilated by " + IM(r"$R_\mathrm{tip} = 20\text{ nm}$")
            + " yields exact radius " + IM(r"$60\text{ nm}$") + " [3]), converging monotonically "
            "as " + IM(r"$O(\Delta x^2)$") + "; and (ii) a single high-resolution "
            + IM(r"$512 \times 512$") + " rough master surface (seed 42) downsampled via "
            "striding to " + IM(r"$256 \times 256$") + " and " + IM(r"$128 \times 128$")
            + " so every grid resolves the exact same topography, converging smoothly toward "
            "the " + IM(r"$512 \times 512$") + " reference.",
            s["body"],
        )
    )
    story.append(
        KeepTogether([
            table(table_material_properties(), [66, 118, 66, 48, 60, 54, 93], s),
            Paragraph(
                "Table 1: Mechanical constants (isotropic poly-Si [7], fused silica [8, 10], "
                "LDPE), macroscopic yield strengths, and individual/combined Hamaker constants "
                + IM(r"$A_{12} = \sqrt{A_\mathrm{tip}A_s}$") + " (using representative simulator "
                "value " + IM(r"$18.65 \times 10^{-20}\text{ J}$") + " for bulk Si [6, 8, 10]).",
                s["caption"],
            ),
        ])
    )
    story.append(
        KeepTogether([
            table(table_independent_validation_and_convergence(), [60, 74, 86, 78, 104, 103], s),
            Paragraph(
                "Table 2: Independent analytical sphere-on-sphere dilation ("
                + IM(r"$R_s = 40\text{ nm}$") + ", " + IM(r"$R_\mathrm{tip} = 20\text{ nm}$")
                + ") and downsampled same-surface rough convergence on a "
                + IM(r"$500\text{ nm}$") + " domain (seed 42). *Parenthetical Δx denotes exact "
                "strided master spacing (stride × 500/511 nm) vs. 500/(N−1) nm.",
                s["caption"],
            ),
        ])
    )

    story.append(
        Paragraph(
            "Table 3 reports <b>25-seed Monte Carlo statistics</b> (seeds 0–24) across five "
            "operating cases, plus the <b>paired</b> difference (Hard NC − Soft NC) across "
            "identical seeds. Hard Contact preserves the highest roughness fidelity ("
            + IM(r"$R_{a,\mathrm{meas}}/R_{a,\mathrm{real}} = 0.939 \pm 0.026$") + ") "
            "under strictly elastic contact. Between Hard and Soft Non-Contact, the "
            + IM(r"$4.3\%$") + " shift in " + IM(r"$d_\mathrm{eq}$") + " produces a <i>small "
            "but strictly systematic</i> paired difference across all 25 seeds (last row). "
            "In Table 5, comparing heuristic curvature coupling (" + IM(r"$\kappa \neq 0$")
            + ") against uniform flat-plane Hertz (" + IM(r"$\kappa = 0$") + ") directly "
            "demonstrates that the slight Leveled RMSE dip near " + IM(r"$12\text{ nN}$")
            + " (" + IM(r"$4.21\text{ nm}$") + " vs. constant " + IM(r"$4.56\text{ nm}$")
            + " at " + IM(r"$\kappa = 0$") + ") and the excess of mean " + IM(r"$\delta$")
            + " over flat " + IM(r"$\delta_0$") + " at high load are <b>model artifacts of "
            "the heuristic curvature coupling</b> rather than a physical improvement in "
            "imaging accuracy at higher forces.",
            s["body"],
        )
    )
    story.append(
        KeepTogether([
            table(table_multiseed_benchmark(25), [114, 72, 79, 79, 81, 80], s),
            Paragraph(
                "Table 3: 25-seed statistical benchmark (mean ± std, seeds 0–24; "
                + IM(r"$R_a = 10.0\text{ nm}$") + ", " + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$")
                + ", " + IM(r"$\theta_c = 18^\circ$") + "), including paired Hard NC − Soft NC "
                "statistics across identical random surfaces.",
                s["caption"],
            ),
        ])
    )

    story.append(
        Paragraph(
            "Tables 4–7 sweep tip sharpness (" + IM(r"$R_\mathrm{tip} = 3\text{–}50\text{ nm}$")
            + "), contact force (" + IM(r"$F = 1\text{–}45\text{ nN}$") + ", crossing the "
            "transition threshold " + IM(r"$F_t = " + f"{f_t_soft:.1f}" + r"\text{ nN}$")
            + " at the " + IM(r"$45.0\text{ nN}$") + " test point), input roughness "
            + IM(r"$R_a = 2\text{–}35\text{ nm}$") + ", and non-contact hover distance "
            + IM(r"$d = 2\text{–}25\text{ nm}$") + " plus phenomenological sensitivity "
            + IM(r"$c \in \{0.3, 0.5, 1.0\}$") + ". Non-contact roughness recovery drops "
            "monotonically from " + f"{out_nc_near.errors.roughness_ratio:.3f}" + " at "
            + IM(r"$d = 2\text{ nm}$") + " to " + f"{out_nc_far.errors.roughness_ratio:.3f}"
            + " at " + IM(r"$d = 25\text{ nm}$") + ".",
            s["body"],
        )
    )
    story.append(
        KeepTogether([
            table(table_tip_sharpness_sweep(), [62, 94, 68, 70, 70, 74, 67], s),
            Paragraph(
                "Table 4: Tip sharpness sweep on the hard surface in contact mode ("
                + IM(r"$R_a = 10.0\text{ nm}$") + ", " + IM(r"$F = 2.5\text{ nN}$")
                + ", " + IM(r"$256 \times 256$") + ", seed 42).",
                s["caption"],
            ),
        ])
    )
    story.append(
        KeepTogether([
            table(table_force_sweep_soft(), [60, 56, 94, 74, 106, 115], s),
            Paragraph(
                "Table 5: Contact-mode normal force sweep on soft LDPE ("
                + IM(r"$R_a = 10.0\text{ nm}$") + ", " + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$")
                + ", " + IM(r"$F_t = " + f"{f_t_soft:.1f}" + r"\text{ nN}$")
                + ", " + IM(r"$1.6\,\sigma_y = 19.2\text{ MPa}$") + ", seed 42). Flat "
                + IM(r"$\delta_0$") + " is the analytical flat-plane value; Mean "
                + IM(r"$\delta$") + " reflects heuristic curvature coupling ("
                + IM(r"$\kappa \neq 0$") + "), compared directly against uniform Hertz ("
                + IM(r"$\kappa = 0$") + "). Hertz " + IM(r"$p_0$") + " is N/A in conical contact.",
                s["caption"],
            ),
        ])
    )
    story.append(
        KeepTogether([
            table(table_roughness_sweep(), [74, 86, 86, 86, 87, 86], s),
            Paragraph(
                "Table 6: Input average surface roughness sweep (" + IM(r"$R_a = 2\text{–}35\text{ nm}$")
                + ", " + IM(r"$R_\mathrm{tip} = 15.0\text{ nm}$") + ", "
                + IM(r"$F = 2.5\text{ nN}$") + " contact / " + IM(r"$d = 4.0\text{ nm}$")
                + " non-contact, " + IM(r"$256 \times 256$") + ", seed 42).",
                s["caption"],
            ),
        ])
    )
    story.append(
        KeepTogether([
            table(table_noncontact_distance_and_sensitivity(), [78, 60, 72, 74, 66, 78, 77], s),
            Paragraph(
                "Table 7: Non-contact hover distance sweep (" + IM(r"$c = 0.5$") + ") and "
                "phenomenological sensitivity (" + IM(r"$c = 0.3, 1.0$") + " at "
                + IM(r"$d = 4, 12\text{ nm}$") + ") on soft LDPE ("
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
            "Several practical AFM phenomena lie outside this quasi-static simulator and are "
            "noted transparently:<br/>"
            "• <b>Plasticity, Adhesion & Viscoelasticity:</b> Pure elastic Hertz–Sneddon "
            "mechanics neglects plastic yielding (coarsely flagged via Johnson's macroscopic "
            + IM(r"$p_0 > 1.6\,\sigma_y$") + " criterion, ignoring nanoscale size strengthening), "
            "capillary meniscus adhesion in humid air (JKR/DMT models [6]), and polymer "
            "viscoelastic creep/lateral shear drag.<br/>"
            "• <b>Approximate Transitions, Heuristics & Leveling:</b> The piecewise Sneddon "
            "branch for " + IM(r"$F > F_t$") + " (value-continuous at " + IM(r"$F_t$")
            + " with infinite slope " + IM(r"$\mathrm{d}\delta/\mathrm{d}F \to \infty$")
            + " as " + IM(r"$F \to F_t^+$") + "), the "
            "local-curvature coupling " + IM(r"$1/R_\mathrm{eff} = 1/R_\mathrm{tip} + \kappa$")
            + " (which creates the apparent Leveled RMSE dip in Table 5 vs. force-invariant "
            + IM(r"$\kappa = 0$") + "), and the non-contact lateral kernel (Eq. 6) are deliberate "
            "approximations. Our Leveled RMSE applies mean-leveling (constant offset removal) "
            "rather than full 2D linear tilt-plane subtraction.<br/>"
            "• <b>Instrument Dynamics, Noise & Drift:</b> PID Z-feedback bandwidth, trace/"
            "retrace parachuting over steep steps, thermal Brownian cantilever noise "
            "(" + IM(r"$\sqrt{k_\mathrm{B} T / k_c}$") + "), piezo creep, and gradual tip "
            "blunting are omitted from the equilibrium scan model.",
            s["body"],
        )
    )

    # 7. Conclusion
    story.append(Paragraph("7. Conclusion", s["h1"]))
    story.append(
        Paragraph(
            "The Assignment 4 AFM simulator (<font face=\"Courier\">afmsim</font>) fulfills "
            "every classroom whiteboard requirement—hard/soft random surfaces with exact "
            "target roughness " + IM(r"$R_a$") + ", contact and non-contact modes, normal "
            "force, hover distance, and tip sharpness—outputting real, AFM-measured, and "
            "difference topographies through both a live PowerShell CLI and an interactive "
            "Tkinter GUI. Separating raw and mean-leveled RMSE, checking Hertz small-strain "
            "validity (" + IM(r"$a_0/R < 0.4$") + ") and yield pressure (" + IM(r"$p_0$")
            + "), coupling combined Hamaker constants into constant force-gradient non-contact "
            "tracking, and verifying convergence on both analytical sphere-on-sphere dilation "
            "and a downsampled " + IM(r"$512 \times 512$") + " rough surface produce a "
            "transparent, reproducible simulation tool verified by 8 automated tests "
            "(Appendix A). Appendix B applies the same simulator to the broken-tip before/after "
            "study (sharp vs. fractured blunt apex), demonstrating that tip fracture lowers measured "
            + IM(r"$R_a$") + ", substantially widens the minimum resolved feature, "
            "and increases positive height bias (alongside mid-scan fracture and z-offset step "
            "effects).",
            s["body"],
        )
    )

    # References
    story.append(Paragraph("References", s["h1"]))
    for index, entry in enumerate(REFERENCES):
        story.append(
            Paragraph(f"[{index + 1}] {linked_reference(entry, REFERENCE_URLS[index])}", s["ref"])
        )

    # Appendix A (complete runnable package + tests)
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
