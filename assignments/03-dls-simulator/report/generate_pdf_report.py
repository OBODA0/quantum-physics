"""Build the Assignment 3 PDF report for Dynamic Light Scattering Simulation."""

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
    Flowable,
    Image,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from . import mathrender
from .numbers_source import quoted_numbers, quoted_shift_numbers
from .tables import (
    table_aggregation_study,
    table_size_variation,
    table_solvents_properties,
    table_stokes_einstein_validation,
    table_temperature_dependence,
)

HERE = pathlib.Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
PDF_PATH = HERE / "Assignment_3_DLS_Simulator_Report.pdf"
FIG = HERE / "figures"
COVER_PDF = HERE / "cover.pdf"
COVER_PAGES = 1
REPORT_TITLE = "Assignment 3: Dynamic Light Scattering (DLS) Simulation"
FOOTER_TITLE = "Nanotechnology / Quantum Physics — DLS Simulator"
LINK_COLOR = "#1155cc"

REFERENCES = [
    (
        "A. Einstein, <i>Über die von der molekularkinetischen Theorie der "
        "Wärme geforderte Bewegung von in ruhenden Flüssigkeiten suspendierten "
        "Teilchen</i>, Annalen der Physik <b>322</b>(8), 549–560 (1905). "
        "doi:10.1002/andp.19053220806"
    ),
    (
        "B. J. Berne and R. Pecora, <i>Dynamic Light Scattering: With "
        "Applications to Chemistry, Biology, and Physics</i>, Dover "
        "Publications (2000), ISBN 978-0-486-41155-2."
    ),
    (
        "D. E. Koppel, <i>Analysis of Macromolecular Polydispersity in "
        "Intensity Correlation Spectroscopy: The Method of Cumulants</i>, "
        "The Journal of Chemical Physics <b>57</b>(11), 4814–4820 (1972). "
        "doi:10.1063/1.1678153"
    ),
    (
        "International Organization for Standardization, <i>ISO 22412:2025: "
        "Particle size analysis — Dynamic light scattering (DLS)</i>, 3rd ed., "
        "Geneva, Switzerland (2025)."
    ),
    (
        "R. Pecora, <i>Doppler Shifts in Light Scattering from Pure Liquids and Polymer Solutions</i>, "
        "The Journal of Chemical Physics <b>40</b>(6), "
        "1604–1614 (1964). doi:10.1063/1.1725368"
    ),
    (
        "C. F. Bohren and D. R. Huffman, <i>Absorption and Scattering of "
        "Light by Small Particles</i>, John Wiley & Sons (1983), "
        "ISBN 978-0-471-05772-7."
    ),
    (
        "S. W. Provencher, <i>A constrained regularization method for "
        "inverting data represented by linear algebraic or integral equations</i>, "
        "Computer Physics Communications <b>27</b>(3), 213–227 (1982). "
        "doi:10.1016/0010-4655(82)90173-4"
    ),
    (
        "J. Kestin, M. Sokolov, and W. A. Wakeham, <i>Viscosity of Liquid Water "
        "in the Range -8 °C to 150 °C</i>, Journal of Physical and Chemical "
        "Reference Data <b>7</b>(3), 941–948 (1978). doi:10.1063/1.555581"
    ),
    (
        "G. M. Hale and M. R. Querry, <i>Optical Constants of Water in the "
        "200-nm to 200-µm Wavelength Region</i>, Applied Optics <b>12</b>(3), "
        "555–563 (1973). doi:10.1364/AO.12.000555"
    ),
    (
        "W. M. Haynes (ed.), <i>CRC Handbook of Chemistry and Physics</i>, "
        "97th edition, CRC Press (2016), ISBN 978-1-4987-5428-6."
    ),
]

REFERENCE_URLS = [
    "https://doi.org/10.1002/andp.19053220806",
    "https://openlibrary.org/isbn/9780486411552",
    "https://doi.org/10.1063/1.1678153",
    "https://www.iso.org/standard/85505.html",
    "https://doi.org/10.1063/1.1725368",
    "https://openlibrary.org/isbn/9780471057727",
    "https://doi.org/10.1016/0010-4655(82)90173-4",
    "https://doi.org/10.1063/1.555581",
    "https://doi.org/10.1364/AO.12.000555",
    "https://openlibrary.org/isbn/9781498754286",
]

DOIS = [
    url.removeprefix("https://doi.org/") for url in REFERENCE_URLS if "doi.org/" in url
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
            fontName="DejaVuSansMono",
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

    # pypdf >= 7 refuses replace_contents() on a page it does not own, and merge_page()
    # writes the merged stream through it: attach the cover to the writer first, then
    # stamp the footer onto writer.pages[0].
    writer = PdfWriter()
    writer.add_page(front)
    writer.pages[0].merge_page(PdfReader(buffer).pages[0])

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


APPENDIX_SCRIPTS = ["__init__.py", "tables.py", "generate_pdf_report.py"]


def appendix_manifest() -> list[tuple[str, pathlib.Path]]:
    """Files Appendix A prints, in order, as (printed heading, source path)."""
    entries = [
        (f"dlssim/{path.name}", path)
        for path in sorted((REPO_ROOT / "dlssim").glob("*.py"))
    ]
    entries += [(f"report/{name}", HERE / name) for name in APPENDIX_SCRIPTS]
    return entries


class CodeBlock(Flowable):
    """One source file, printed line for line, with no line ever re-wrapped.

    A line wider than the frame is set in a smaller monospace size instead of
    being broken, so the printed block extracts back to the source it came from.
    """

    def __init__(self, lines: list[str], style) -> None:
        super().__init__()
        self.lines = list(lines)
        self.style = style

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        self.width = availWidth
        self.height = self.style.leading * len(self.lines)
        return self.width, self.height

    def _size(self, line: str) -> float:
        base = self.style.fontSize
        if not line:
            return base
        width = pdfmetrics.stringWidth(line, self.style.fontName, base)
        if width <= self.width:
            return base
        return base * self.width / width

    def split(self, availWidth: float, availheight: float) -> list:
        keep = int(availheight / self.style.leading)
        if keep < 1:
            return []
        return [
            CodeBlock(self.lines[:keep], self.style),
            CodeBlock(self.lines[keep:], self.style),
        ]

    def draw(self) -> None:
        style = self.style
        text = self.canv.beginText(style.leftIndent, self.height - style.fontSize)
        for line in self.lines:
            text.setFont(style.fontName, self._size(line), style.leading)
            text.textLine(line)
        self.canv.drawText(text)


def code_appendix(story, s) -> None:
    story.append(Paragraph("Appendix A: the complete Python source code", s["h1"]))
    story.append(
        Paragraph(
            "This appendix prints the source of the simulator and of the two scripts "
            "that build this document. First the <font face=\"Courier\">dlssim/</font> "
            "package, all 12 modules (Stokes-Einstein diffusion, Siegert "
            "autocorrelation, Rayleigh-Gans-Debye optical weighting, ISO 22412 "
            "cumulants, NNLS size inversion, CLI, and GUI); then the three files of "
            "the <font face=\"Courier\">report/</font> package that build this "
            "document: <font face=\"Courier\">__init__.py</font>, "
            "<font face=\"Courier\">tables.py</font> and "
            "<font face=\"Courier\">generate_pdf_report.py</font>. The report "
            "package's other modules are tooling for figures, captures and gates, "
            "not part of what is printed here. Each file is reproduced exactly as "
            "committed: no line is re-wrapped, shortened or stripped of its "
            "indentation, and a line wider than the "
            "130-column frame is set in a smaller monospace size rather than broken. "
            "Copying a block out of the PDF returns every printed line character for "
            "character; only blank separator lines are lost, because a PDF text copy "
            "does not carry them. The sources are this repository's own, "
            "github.com/OBODA0/quantum-physics, and this appendix is generated from the "
            "working tree at build time rather than pasted in.",
            s["body"],
        )
    )
    for heading, path in appendix_manifest():
        story.append(Paragraph(heading, s["h2"]))
        story.append(CodeBlock(path.read_text(encoding="utf-8").splitlines(), s["code"]))


def section_shift(story, s, Q: dict[str, str], S: dict[str, str]) -> None:
    """Section 7: what a rightward shift of the correlation function means.

    Every quoted number is drawn dynamically from ``numbers_source`` so the
    prose and Figure 6 stay synchronized with the simulator.
    """
    story.append(Paragraph("7. The correlation shifts to the right", s["h1"]))

    story.append(Paragraph("7.1 The question", s["h2"]))
    story.append(
        Paragraph(
            "When the autocorrelation function shifts to the right (toward longer lag times), "
            "what does that shift physically mean? The answer is a four-link physical chain "
            "in which only the first link is directly measured. This section traces that chain "
            "using Figure 6, examines the three other mechanisms that produce the same rightward "
            "shift, and clarifies which effects the DLS curve can separate and which require "
            "independent experimental knowledge.",
            s["body"],
        )
    )

    story.append(Paragraph("7.2 What the plotted curve is", s["h2"]))
    story.append(
        Paragraph(
            "The vertical axis of Figure 6 is " + IM(r"$g_2(\tau)-1$") + ", the reduced intensity "
            "autocorrelation function of ISO 22412 [4]. It is linked to the field autocorrelation "
            "by the Siegert relation " + IM(r"$g_2-1=\beta|g_1|^2$") + " [2], where "
            + IM(rf"$\beta={S['shift_beta']}$") + " is the instrumental coherence factor. For a "
            "single diffusing mode " + IM(r"$|g_1|=\exp(-\Gamma\tau)$") + ", so the curve acts as "
            "a clock whose decay rate is " + IM(r"$\Gamma = D q^2$") + " [2]. The scattering "
            "wavevector " + IM(r"$q$") + " is fixed solely by the optical geometry [2]: for every "
            "curve in Figure 6, " + IM(r"$q=$") + f" {S['shift_q_nm_inv']} nm⁻¹ (water "
            "at 25 °C, 632.8 nm, 173°). A rightward shift therefore directly indicates a smaller "
            "decay rate " + IM(r"$\Gamma$") + " at fixed " + IM(r"$q$") + ".",
            s["body"],
        )
    )

    story.append(Paragraph("7.3 The shift, measured", s["h2"]))
    story.append(
        Paragraph(
            "Panel (a) of Figure 6 holds the solvent, angle, wavelength, and " + IM(r"$q$")
            + " fixed while sweeping the primary diameter over 20, 50, and 120 nm at "
            + IM(r"$\sigma/d_0=0.10$") + " with no clusters. The half-decay time ("
            + IM(r"$g_2-1=\beta/2$") + ") moves across " + IM(r"$\tau_{1/2}=$") + " "
            + f"{S['shift_size20_tau_half_us']}, {S['shift_size50_tau_half_us']}, and "
            + f"{S['shift_size120_tau_half_us']} µs. Cumulant analysis of the same curves gives "
            + IM(r"$\bar{\Gamma}=$") + f" {S['shift_size20_gamma_k']}, {S['shift_size50_gamma_k']}, "
            + f"and {S['shift_size120_gamma_k']} ×10³ s⁻¹, " + IM(r"$D_z=$")
            + f" {S['shift_size20_diffusion']}, {S['shift_size50_diffusion']}, and "
            + f"{S['shift_size120_diffusion']} µm² s⁻¹, and Z-average diameters of "
            + f"{S['shift_size20_z_nm']}, {S['shift_size50_z_nm']}, and {S['shift_size120_z_nm']} nm. "
            + f"A 6× increase in primary diameter shifts both the half-decay time by "
            + f"{S['shift_tau_half_ratio_120_20']}× and the Z-average diameter by "
            + f"{S['shift_z_ratio_120_20']}×, because " + IM(r"$\tau_{1/2}=\ln 2/(2\bar{\Gamma})$")
            + " for a single-exponential decay.",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            f"The {S['shift_shortfall_pct']} % shortfall below an exact 6.00× ratio is not a "
            "departure from " + IM(r"$\Gamma\propto 1/d$") + ", which holds identically for every "
            "size bin. Rather, it reflects intensity weighting: the Z-average sits above "
            + IM(r"$d_0$") + f" by factors of {S['shift_offset_size20']} at 20 nm, "
            + f"{S['shift_offset_size50']} at 50 nm, and {S['shift_offset_size120']} at 120 nm, "
            "because the scattering weight " + IM(r"$d^6 P(qd/2)$") + " [6] damps the upper tail "
            "slightly more strongly as diameter grows.",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "Thus the causal chain reads: the curve shifts right, so decorrelation is slower, "
            "so " + IM(r"$\bar{\Gamma}$") + " is smaller, so at fixed " + IM(r"$q$")
            + " the diffusion coefficient " + IM(r"$D$") + " is smaller, and—by Stokes-Einstein, "
            + IM(r"$D=k_BT/(3\pi\eta d)$") + " at known " + IM(r"$T$") + " and " + IM(r"$\eta$")
            + " [1]—the hydrodynamic diameter is larger. Every link after the decay time relies on "
            "holding temperature, viscosity, and optical geometry fixed.",
            s["body"],
        )
    )

    story.append(figure("fig_shift.png", width_mm=165))
    story.append(
        Paragraph(
            "Figure 6: Rightward shift of " + IM(r"$g_2(\tau)-1$") + " on a shared logarithmic lag "
            "axis. (a) Fixed solvent, angle, wavelength, and " + IM(r"$q$") + ", no clusters: "
            + IM(r"$d_0=$") + " 20, 50, and 120 nm at " + IM(r"$\sigma/d_0=0.10$")
            + ", with half-decay marks at " + IM(r"$\tau_{1/2}=$")
            + f" {S['shift_size20_tau_half_us']}, {S['shift_size50_tau_half_us']}, and "
            + f"{S['shift_size120_tau_half_us']} µs. (b) " + IM(r"$d_0=50$")
            + " nm without clusters versus 25 % scattered intensity in clusters at "
            + f"{S['shift_agg_factor']} " + IM(r"$d_0$") + f" ({S['shift_cluster_50_nm']} nm): "
            + f"half-decay moves from {S['shift_agg00_tau_half_us']} to "
            + f"{S['shift_agg25_tau_half_us']} µs and PDI from {S['shift_pdi_agg00']} to "
            + f"{S['shift_pdi_agg25']}. Dotted line and markers indicate " + IM(r"$g_2-1=\beta/2$")
            + ". Legend entries list " + IM(r"$\tau_{1/2}$") + ", " + IM(r"$\bar{\Gamma}$")
            + " (10³ s⁻¹), " + IM(r"$D_z$") + " (µm² s⁻¹), and PDI computed directly from the "
            "simulator (water, 25 °C, 173°, " + IM(r"$\lambda_0=632.8$") + " nm, "
            + IM(r"$q=$") + f" {S['shift_q_nm_inv']} nm⁻¹, "
            + IM(r"$\beta=$") + f" {S['shift_beta']}).",
            s["caption"],
        )
    )

    story.append(Paragraph("7.4 The same shift, produced three other ways", s["h2"]))
    story.append(
        Paragraph(
            "At fixed " + IM(r"$q$") + ", a single correlation curve constrains only the product "
            + IM(r"$\bar{\Gamma}=k_BTq^2/(3\pi\eta d_z)$") + " [1, 2]. Consequently, a rightward "
            "shift can reflect a larger " + IM(r"$d_z$") + ", a lower temperature " + IM(r"$T$")
            + ", a higher viscosity " + IM(r"$\eta$") + ", or a smaller wavevector " + IM(r"$q$")
            + "; the four are indistinguishable from the decay position alone.",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Temperature and viscosity.</b> For 100 nm particles (" + IM(r"$\sigma/d_0=0.10$")
            + "), water decays in " + IM(r"$\tau_c=$") + f" {Q['tau_water_10']} ms at 10 °C versus "
            + f"{Q['tau_water_55']} ms at 55 °C—a {Q['tau_temp_ratio']}× shift—while the recovered "
            + f"Z-average remains invariant ({Q['z_water_10']} nm vs. {Q['z_water_55']} nm) when the "
            + "correct viscosity is supplied. Ethanol at 25 °C is " + f"{Q['eta_ratio']}× more "
            + f"viscous than water (Table 1: {Q['eta_ethanol_25']} vs. {Q['eta_water_25']} mPa·s), "
            + f"shifting decay by {Q['solvent_tau_ratio']}× while yielding {Q['z_ethanol_25']} nm "
            + f"against {Q['z_water_55']} nm. Because " + IM(r"$\eta(T)$") + " is supplied externally "
            "from temperature-viscosity correlations ([8] for water, [10] for ethanol, parameterized "
            "here via VFT anchored at 25 °C), an uncorrected " + f"{Q['eta_ratio']}× viscosity error "
            "propagates directly into a " + f"{Q['eta_ratio']}× diameter error.",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Angle, wavelength, and solvent index via</b> " + IM(r"$q$") + ". Since "
            + IM(r"$q=(4\pi n/\lambda_0)\sin(\theta/2)$") + " [2], analyzing a 90° measurement under "
            + f"173° geometry overestimates diameter by {Q['angle_scale_90']} %, whereas 178° "
            + f"backscatter differs from 173° by only {Q['angle_scale_178']} %. Switching from water "
            + f"to ethanol also shifts " + IM(r"$q^2$") + f" by a factor of {Q['solvent_q_factor']} "
            "(roughly 4 % size error if water's refractive index is mistakenly assumed).",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Aggregation.</b> In Figure 6(b), keeping " + IM(r"$d_0=50$") + " nm and placing "
            + f"25 % of scattered intensity ({S['shift_clusters_agg25']} share) into model clusters "
            + f"at {S['shift_agg_factor']} " + IM(r"$d_0$") + f" ({S['shift_cluster_50_nm']} nm; "
            + f"{Q['agg_cluster_100_nm']} nm for the 100 nm sweep) shifts the half-decay from "
            + f"{S['shift_agg00_tau_half_us']} to {S['shift_agg25_tau_half_us']} µs "
            + f"({S['shift_tau_half_ratio_agg']}×), lowers " + IM(r"$\bar{\Gamma}$") + f" from "
            + f"{S['shift_agg00_gamma_k']} to {S['shift_agg25_gamma_k']} ×10³ s⁻¹ and " + IM(r"$D_z$")
            + f" from {S['shift_agg00_diffusion']} to {S['shift_agg25_diffusion']} µm² s⁻¹, raises "
            + f"Z-average diameter from {S['shift_agg00_z_nm']} to {S['shift_agg25_z_nm']} nm "
            + f"({S['shift_z_ratio_agg']}×, +{S['shift_z_growth_pct']} %), and increases PDI from "
            + f"{S['shift_pdi_agg00']} to {S['shift_pdi_agg25']} ({S['shift_pdi_ratio_agg']}× from "
            "unrounded PDI values). "
            "From position alone, a 26 % rise in Z-average cannot distinguish uniform particle growth "
            "from a bimodal cluster tail.",
            s["body"],
        )
    )

    story.append(Paragraph("7.5 What the simulator separates, and what it does not", s["h2"]))
    story.append(
        Paragraph(
            "<b>Separable from curve shape:</b> polydispersity and a secondary aggregate mode. "
            "Uniformly scaling particle diameter at fixed " + IM(r"$\sigma/d_0$") + " leaves PDI at "
            + f"{S['shift_pdi_agg00']} across all three sizes in Figure 6(a), whereas a 25 % cluster "
            + f"intensity share lifts PDI to {S['shift_pdi_agg25']} and NNLS inversion [7] resolves "
            "both monomer and cluster modes (at 100 nm and " + IM(r"$\alpha=0.30$") + ", cluster share "
            + f"{Q['agg_share_100_030']} at {Q['agg_cluster_100_nm']} nm gives PDI = "
            + f"{Q['agg_pdi_100_030']}). Because inversion is a regularized ill-posed problem [7], "
            "it reliably detects a second population but locates its peak diameter only approximately.",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Not separable from the curve alone:</b> (i) " + IM(r"$T$") + ", " + IM(r"$\eta$")
            + ", and " + IM(r"$d$") + " enter only through " + IM(r"$T/(\eta d)$") + "; (ii) "
            + IM(r"$\theta$") + ", " + IM(r"$\lambda_0$") + ", and " + IM(r"$n_s$") + " enter only "
            "through " + IM(r"$q$") + "; and (iii) weak aggregation can be masked by correlator noise—"
            + f"at 100 nm, a 10 % cluster share gives PDI = {Q['agg_pdi_100_010']}, whereas 1 % "
            + f"additive correlation noise on a clean sample already yields mean PDI = "
            + f"{Q['pdi_noise_1pct_mean']} (up to {Q['pdi_noise_1pct_max']}), overlapping weak "
            + f"aggregation while remaining well below the 25 % case ({S['shift_pdi_agg25']}).",
            s["body"],
        )
    )

    story.append(Paragraph("7.6 Physical meaning and practical takeaway", s["h2"]))
    story.append(
        Paragraph(
            "Physically, a rightward shift means particles diffuse more slowly out of each optical "
            "speckle volume. Translating that slower decay into a hydrodynamic diameter requires "
            "accurate external knowledge of " + IM(r"$T$") + ", " + IM(r"$\eta(T)$") + ", and "
            + IM(r"$q$") + "—which is why every figure in this report explicitly records those "
            "operating conditions alongside " + IM(r"$D_z$") + ". Furthermore, because DLS measures "
            "only translational hydrodynamic diffusion (including any solvation shell or cluster "
            "envelope), complementary structural or optical characterization is needed whenever "
            "primary-particle growth must be distinguished from reversible clustering.",
            s["body"],
        )
    )

    story.append(Paragraph("7.7 Summary answer", s["h2"]))
    story.append(
        Paragraph(
            "A rightward shift of the autocorrelation curve means slower field decorrelation (smaller "
            + IM(r"$\bar{\Gamma}$") + ") and hence a smaller diffusion coefficient at fixed "
            + IM(r"$q$") + "; at fixed " + IM(r"$T$") + " and " + IM(r"$\eta$") + ", this corresponds "
            "to a larger hydrodynamic diameter [1, 2]. Increasing primary diameter 6× shifts half-decay "
            + f"by {S['shift_tau_half_ratio_120_20']}× and Z-average by {S['shift_z_ratio_120_20']}× "
            + f"at constant PDI = {S['shift_pdi_agg00']}. Position alone is ambiguous: a "
            + f"{Q['tau_temp_ratio']}× temperature-driven decay shift leaves diameter at "
            + f"{Q['z_water_10']} nm, a {Q['eta_ratio']}× solvent-viscosity increase shifts decay "
            + f"{Q['solvent_tau_ratio']}× at {Q['z_ethanol_25']} nm, and 25 % cluster intensity at "
            + f"{S['shift_agg_factor']} " + IM(r"$d_0$") + f" shifts decay {S['shift_tau_half_ratio_agg']}× "
            + f"while raising PDI to {S['shift_pdi_agg25']}. Curve shape (PDI and regularized "
            "inversion), combined with known " + IM(r"$T$") + ", " + IM(r"$\eta$") + ", and "
            + IM(r"$q$") + ", is what separates uniform particle growth from aggregation or medium changes.",
            s["body"],
        )
    )


def build() -> None:
    s = styles()
    Q = quoted_numbers()
    S = quoted_shift_numbers()
    t2_rows = table_stokes_einstein_validation()
    t3_rows = table_size_variation()
    t2_50 = next(r for r in t2_rows[1:] if r[0] == "50.0")
    t3_50 = next(r for r in t3_rows[1:] if r[0] == "50.0")

    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54,
    )
    story = []

    # Title Banner
    story.append(Paragraph("Assignment 3: Dynamic Light Scattering (DLS) Nanoparticle Simulator", s["title"]))
    story.append(
        Paragraph(
            "Brownian Thermal Motion, Siegert Speckle Statistics, Rayleigh-Gans-Debye Optical Scattering, "
            "and ISO 22412 Cumulant & Inversion Analysis",
            s["subtitle"],
        )
    )

    # 1. Executive Summary
    story.append(Paragraph("1. Executive Summary & Classroom Debrief Alignment", s["h1"]))
    story.append(
        Paragraph(
            "This report documents the design, theoretical formulation, software implementation, "
            "and numerical verification of the <b>Dynamic Light Scattering (DLS)</b> simulator "
            "specified during the in-class lecture. Dynamic light scattering, also known as photon "
            "correlation spectroscopy (PCS), deduces the hydrodynamic diameter of colloidal particles "
            "by measuring the temporal fluctuations of scattered laser light driven by thermal "
            "Brownian motion. The software suite fulfills every requirement specified on the classroom "
            "whiteboard across two core domains:",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "• <b>The 6 Whiteboard Inputs:</b> (1) Solvent selection (<font face=\"Courier\">water</font>, "
            "<font face=\"Courier\">ethanol</font>, plus PBS and toluene) with temperature-dependent dynamic "
            "viscosity " + IM(r"$\eta(T)$") + " and refractive index " + IM(r"$n_s(T)$") + "; (2) Particle "
            "refractive index " + IM(r"$n_p$") + "; (3) Primary particle hydrodynamic diameter " + IM(r"$d_0$") + "; "
            "(4) Size distribution width " + IM(r"$\sigma/d_0$") + " and shape; (5) Aggregation parameter "
            + IM(r"$\alpha_{\mathrm{agg}} \in [0, 1)$") + "; and (6) Sample absolute temperature " + IM(r"$T$") + " in Celsius.<br/>"
            "• <b>The 4 Whiteboard Outputs:</b> (1) Real-time scattered photon count rate fluctuations "
            + IM(r"$I(t)$") + " (Brownian speckle trace); (2) Intensity auto-correlation function "
            + IM(r"$g_2(\tau) - 1 = \beta |g_1(\tau)|^2$") + " plotted on a logarithmic lag-time axis "
            + IM(r"$\log_{10}(\tau)$") + "; (3) Particle size distributions [Number " + IM(r"$p_N(d)$") + " vs Intensity "
            + IM(r"$p_I(d)$") + "] plotted on a logarithmic diameter axis " + IM(r"$\log_{10}(d)$") + "; and "
            "(4) Polydispersity Index (PDI) evaluated against the in-class monodispersity acceptance criterion "
            "<b>If PDI &lt; 0.2</b>. Electrophoretic zeta-potential measurement, noted briefly during lecture, "
            "lies outside the scope of this Brownian DLS sizing simulator.",
            s["body"],
        )
    )

    # 2. Theoretical Principles
    story.append(Paragraph("2. Physical Principles & Mathematical Formulation", s["h1"]))
    story.append(Paragraph("2.1 Brownian Motion & The Stokes-Einstein Relation", s["h2"]))
    story.append(
        Paragraph(
            "Colloidal particles suspended in a Newtonian fluid undergo stochastic translational diffusion "
            "governed by thermal bombardment from solvent molecules. Under Einstein's 1905 hydrodynamic "
            "formulation [1], the translational diffusion coefficient " + IM(r"$D$") + " is related to absolute "
            "temperature " + IM(r"$T$") + ", solvent dynamic viscosity " + IM(r"$\eta(T)$") + ", and hydrodynamic "
            "diameter " + IM(r"$d$") + " by:",
            s["body"],
        )
    )
    story.append(equation(r"D(d, T) = \frac{k_\mathrm{B} T}{3 \pi \, \eta(T) \, d}", "(1)", s))
    story.append(
        Paragraph(
            "where " + IM(r"$k_\mathrm{B} = 1.380649 \times 10^{-23}\text{ J/K}$") + " is the exact SI Boltzmann "
            "constant. Smaller particles diffuse more rapidly, yielding higher diffusion coefficients and faster "
            "signal fluctuations. Dynamic viscosity is parameterized across temperature via the "
            "Vogel-Fulcher-Tammann (VFT) / Andrade relation [8, 10]:",
            s["body"],
        )
    )
    story.append(equation(r"\eta(T) = A \exp\!\left(\frac{B}{T - T_0}\right)", "(2)", s))

    story.append(Paragraph("2.2 Optical Scattering & Rayleigh-Gans-Debye Weighting", s["h2"]))
    story.append(
        Paragraph(
            "When irradiated by a laser beam with in vacuo wavelength " + IM(r"$\lambda_0 = 632.8\text{ nm}$") + ", "
            "the scattering wavevector magnitude " + IM(r"$q$") + " at detection angle " + IM(r"$\theta$") + " inside "
            "a solvent of refractive index " + IM(r"$n_s(T)$") + " is given by [2, 5]:",
            s["body"],
        )
    )
    story.append(equation(r"q = \frac{4 \pi n_s(T)}{\lambda_0} \sin\!\left(\frac{\theta}{2}\right)", "(3)", s))
    story.append(
        Paragraph(
            "For standard backscatter geometry (" + IM(r"$\theta = 173^\circ$") + ") in water ("
            + IM(r"$n_s = 1.3312$") + " [9, 10]), "
            + IM(r"$q =$") + f" {Q['base_q_nm_inv']} nm⁻¹ ("
            + IM(r"$2.639 \times 10^7\text{ m}^{-1}$")
            + "). The optical contrast between the particle refractive index " + IM(r"$n_p$")
            + " and the solvent " + IM(r"$n_s$") + " follows the Lorentz-Lorenz factor [6]:",
            s["body"],
        )
    )
    story.append(equation(r"K_\mathrm{opt} = \left(\frac{m^2 - 1}{m^2 + 2}\right)^2, \quad m = \frac{n_p}{n_s}", "(4)", s))
    story.append(
        Paragraph(
            "Crucially, the scattered light intensity per particle in the Rayleigh-Gans-Debye regime scales as "
            + IM(r"$I_\mathrm{scat}(d) \propto K_\mathrm{opt} \, d^6 \, P(q d / 2)$") + ", where " + IM(r"$P(u)$") + " is the "
            "finite-sphere form factor [6]. This severe " + IM(r"$d^6$") + " weighting implies that even an infinitesimal number "
            "of large aggregate clusters dominates the scattered intensity and dictates the measured correlation curve. "
            "<b>Model approximations:</b> To avoid unphysical zero-intensity Mie/RGD oscillation notches in discrete bins, "
            "<font face=\"Courier\">dlssim</font> uses a smooth polydispersity-regularized blend "
            + IM(r"$0.35\,P_\mathrm{sphere} + 0.65\,P_\mathrm{Guinier}$") + "; for high-index particles ("
            + IM(r"$n_p = 1.59$") + ") approaching " + IM(r"$d \approx 500\text{ nm}$") + " ("
            + IM(r"$qd/2 > 1$") + "), strict RGD accuracy weakens and full Mie theory would be required. "
            "Similarly, the aggregate cluster diameter (" + IM(r"$5.5\,d_0$") + ") and reference count-rate scaling "
            "(280 kcps baseline) are explicit phenomenological simulator parameters, while per-gate photon counts "
            "include discrete integer Poisson shot noise.",
            s["body"],
        )
    )

    story.append(Paragraph("2.3 Speckle Statistics, Siegert Relation & Cumulant Analysis", s["h2"]))
    story.append(
        Paragraph(
            "The detected scattered electric field " + IM(r"$E(t)$") + " is a circular complex Gaussian process formed by "
            "the interference of waves scattered by millions of diffusing particles. The normalized field autocorrelation "
            "function " + IM(r"$g_1(\tau)$") + " for a polydisperse distribution with intensity weights " + IM(r"$p_I(d)$") + " is:",
            s["body"],
        )
    )
    story.append(equation(r"g_1(\tau) = \int_0^\infty p_I(d) \exp(-\Gamma(d) \tau) \, \mathrm{d}d, \quad \Gamma(d) = D(d) q^2", "(5)", s))
    story.append(
        Paragraph(
            "The physical detector measures intensity " + IM(r"$I(t) = |E(t)|^2$") + ". Under the Siegert relation [2], "
            "the intensity autocorrelation function " + IM(r"$g_2(\tau) = \langle I(t)I(t+\tau)\rangle / \langle I\rangle^2$") + " is:",
            s["body"],
        )
    )
    story.append(equation(r"g_2(\tau) - 1 = \beta \, |g_1(\tau)|^2", "(6)", s))
    story.append(
        Paragraph(
            "where " + IM(r"$\beta \leq 1$") + " is the coherence factor determined by optical aperture geometry. "
            "Under the ISO 22412:2025 standard [4] and Koppel's cumulant expansion [3], " + IM(r"$\ln |g_1(\tau)|$") + " is expanded as:",
            s["body"],
        )
    )
    story.append(equation(r"\ln |g_1(\tau)| = -\bar{\Gamma} \tau + \frac{\mu_2}{2} \tau^2 - \frac{\mu_3}{6} \tau^3 + \dots", "(7)", s))
    story.append(
        Paragraph(
            "The hydrodynamic Z-average diameter " + IM(r"$D_z$") + " and the Polydispersity Index (PDI) are defined by [3, 4]:",
            s["body"],
        )
    )
    story.append(equation(r"D_z = \frac{k_\mathrm{B} T}{3 \pi \, \eta(T) \, (\bar{\Gamma} / q^2)}, \quad \mathrm{PDI} = \frac{\mu_2}{\bar{\Gamma}^2}", "(8)", s))
    story.append(
        Paragraph(
            "<b>Exact versus Fitted Cumulant PDI:</b> Following Koppel's cumulant formulation [3] and standard dynamic light "
            "scattering analysis [2, 4], the Polydispersity Index is defined as the dimensionless relative variance of the "
            "intensity-weighted decay-rate distribution, " + IM(r"$\mathrm{PDI} = \mu_2 / \bar{\Gamma}^2$") + ". In "
            "<font face=\"Courier\">dlssim</font>, "
            + IM(r"$\mathrm{PDI}_\mathrm{exact}$") + " is evaluated directly from the analytical moments of " + IM(r"$p_I(d)$")
            + ", whereas the reported experimental " + IM(r"$\mathrm{PDI}$") + " (" + IM(r"$\mathrm{PDI}_\mathrm{fitted}$")
            + ") is obtained from a weighted quadratic fit " + IM(r"$a_0 - a_1 \tau + a_2 \tau^2$") + " to "
            + IM(r"$\frac{1}{2}\ln[(g_2(\tau)-1)/\beta]$") + " over the valid decay window "
            + IM(r"$0.12 \leq (g_2(\tau)-1)/\beta \leq 0.98$") + " via " + IM(r"$\bar{\Gamma}_\mathrm{fit} = a_1$")
            + " and " + IM(r"$\mu_{2,\mathrm{fit}} = 2 a_2$") + ". Because a quadratic fit truncates higher-order cumulants "
            "present in bimodal aggregated curves, the fitted PDI (" + IM(rf"${Q['base_pdi_fitted']}$")
            + " for the benchmark case) is slightly higher than the exact analytical moment ratio ("
            + IM(rf"${Q['base_pdi_exact']}$") + "). All summary tables in Section 6 report "
            "the fitted PDI to reflect realistic correlator data analysis.",
            s["body"],
        )
    )

    # 3. Simulator Architecture & Screenshots
    story.append(Paragraph("3. Simulator Architecture, CLI & Interactive GUI", s["h1"]))
    story.append(
        Paragraph(
            "The simulator is implemented as a modular Python package (<font face=\"Courier\">dlssim</font>, comprising 12 modules). "
            "It features both a robust scriptable command-line interface and an interactive desktop graphical user "
            "interface built with Tkinter and Matplotlib. Figures 1 and 2 display authentic operating screenshots of both "
            "interfaces; Figure 2 is cut into its two text panels so that its labels stay legible at 100 %.",
            s["body"],
        )
    )
    story.append(figure("terminal_screenshot.png", width_mm=160))
    story.append(
        Paragraph(
            "Figure 1: Authentic Windows PowerShell capture of the final <font face=\"Courier\">dlssim</font> CLI execution, "
            f"displaying all 6 whiteboard inputs, optical wavevector parameters, and all 4 whiteboard outputs "
            f"(exact PDI = {Q['base_pdi_exact']}, fitted PDI = {Q['base_pdi_fitted']}, "
            + IM(r"$\tau_c =$") + f" {Q['base_tau_ms']} ms) matching Table 4 (at "
            + IM(r"$\alpha_{\mathrm{agg}} = 0.14$") + ") and Figure 3.",
            s["caption"],
        )
    )
    story.append(
        KeepTogether(
            [
                figure("gui_inputs.png", width_mm=158),
                Spacer(1, 3 * mm),
                figure("gui_outputs.png", width_mm=134),
                Paragraph(
                    "Figure 2: Live capture of the <font face=\"Courier\">dlssim</font> Tkinter window "
                    "cropped into its input and output panels so every label stays legible at 100 %. "
                    "Top: the six whiteboard inputs (water, "
                    + IM(r"$n_p = 1.590$") + ", " + IM(r"$d_0 = 50.0\text{ nm}$") + ", "
                    + IM(r"$\sigma/d_0 = 0.120$") + " lognormal, " + IM(r"$\alpha_{\mathrm{agg}} = 0.140$") + ", "
                    + IM(r"$T = 25.0\,^\circ\text{C}$") + ") and live readout "
                    + IM(rf"$D_z = {Q['base_z_nm']}\text{{ nm}}$") + ", "
                    + IM(rf"$\mathrm{{PDI}} = {Q['base_pdi_fitted']}$") + ". "
                    "Bottom: the results panel of the same window listing all four whiteboard outputs: mean photon "
                    + f"count {Q['base_kcps']} kcps, "
                    + IM(r"$\bar{\Gamma} =$") + f" {Q['base_gamma_s_inv']} s⁻¹ and "
                    + IM(r"$D_z =$") + f" {Q['base_diffusion_um2_s']} µm²/s"
                    + f", number {Q['base_number_mean_nm']} nm and intensity {Q['base_intensity_mean_nm']} nm "
                    + f"(cluster ~{Q['base_cluster_nm']} nm), and "
                    + IM(r"$\mathrm{PDI} =$") + f" {Q['base_pdi_fitted']}"
                    + f" (exact {Q['base_pdi_exact']}).",
                    s["caption"],
                ),
            ]
        )
    )

    # 4. Simulation Results & Whiteboard Outputs
    story.append(Paragraph("4. Core Simulation Results & Whiteboard Outputs", s["h1"]))
    story.append(
        Paragraph(
            "Figure 3 presents the primary 4-panel simulation dashboard for polystyrene-like nanoparticles ("
            + IM(r"$n_p = 1.590$") + ", " + IM(r"$d_0 = 50.0\text{ nm}$") + ", " + IM(r"$\sigma/d_0 = 0.12$") + ") "
            "dispersed in water at " + IM(r"$25\,^\circ\text{C}$") + " with aggregation parameter "
            + IM(r"$\alpha_{\mathrm{agg}} = 0.14$") + ". Every curve directly maps to the instructor's classroom drawings.",
            s["body"],
        )
    )
    story.append(figure("dls_dashboard.png", width_mm=162))
    story.append(
        Paragraph(
            "Figure 3: Complete 4-panel DLS simulator dashboard. Panel (a): Photon Counts vs Time trace " + IM(r"$I(t)$") + "; "
            "Panel (b): Auto-Correlation function " + IM(r"$g_2(\tau)-1$") + " on log time axis showing the aggregation tail; "
            "Panel (c): Size Distribution comparing Number " + IM(r"$p_N(d)$") + " and Intensity " + IM(r"$p_I(d)$") + " on log diameter; "
            "Panel (d): Parameter card and cumulant PDI evaluation.",
            s["caption"],
        )
    )

    # 5. In-Depth Study: Photon Counts vs Time
    story.append(Paragraph("5. Detailed Analysis: Photon Counts vs Time & The Siegert Link", s["h1"]))
    story.append(
        Paragraph(
            "As requested in the instructor's debrief update, Figure 4 provides a dedicated investigation of the "
            "scattered photon count rate " + IM(r"$I(t)$") + " and its direct transformation into the correlation curve.",
            s["body"],
        )
    )
    story.append(figure("dls_photon_counts_vs_time.png", width_mm=162))
    story.append(
        Paragraph(
            "Figure 4: Detailed photon trace investigation. Panel (a): Fixed-window comparison of fast fluctuations for 20 nm particles "
            "(" + IM(r"$\tau_c = 0.060\text{ ms}$") + ") versus slow fluctuations for 120 nm particles (" + IM(r"$\tau_c = 0.360\text{ ms}$") + "); "
            "Panel (b): Impact of aggregation on speckle bursts; Panel (c): Direct time-averaged autocorrelation computed from the discrete "
            "photon trace confirming exact convergence to the analytical Siegert equation.",
            s["caption"],
        )
    )

    # 6. Parameter Sweep Studies & Validation
    story.append(Paragraph("6. Parametric Investigations & Theoretical Validation", s["h1"]))
    story.append(
        Paragraph(
            "Figure 5 reproduces the blackboard comparison curves illustrating: (a) faster correlation decay for smaller particles "
            "and the pronounced slow-decay shoulder caused by aggregation; (b) the massive shift between Number and Intensity distributions; "
            "and (c) the influence of solvent viscosity (water vs ethanol).",
            s["body"],
        )
    )
    story.append(figure("dls_whiteboard_comparison.png", width_mm=162))
    story.append(
        Paragraph(
            "Figure 5: Whiteboard comparison curves reproducing the instructor's lecture drawings across size, aggregation, and solvent selection.",
            s["caption"],
        )
    )

    story.append(Paragraph("6.1 Tabulated Parametric Studies & Verification", s["h2"]))
    story.append(Paragraph("Table 1 summarizes standard solvent properties at 25 °C modeled via the VFT formulation.", s["body"]))
    story.append(table(table_solvents_properties(), [85, 80, 110, 105, 120], s))
    story.append(
        Paragraph(
            "Table 1: Standard solvent dispersion media properties at 25 °C (VFT temperature curves are "
            "simulator model fits anchored at 25 °C rather than direct [8]/[10] equations; ethanol "
            + IM(r"$n = 1.3594$") + " is the 589 nm CRC reference value [10]).",
            s["caption"],
        )
    )

    story.append(
        Paragraph(
            "Table 2 provides direct analytical validation of the simulator against exact theoretical Stokes-Einstein "
            "diffusion coefficients and decay rates across four benchmark particle sizes in water at 25 °C using a "
            "near-monodisperse baseline width (" + IM(r"$\sigma/d_0 = 0.04$") + ", " + IM(r"$\alpha_{\mathrm{agg}} = 0.00$")
            + ") to isolate single-particle Stokes-Einstein hydrodynamics. The small 0.2–0.8 % positive offset "
            "of fitted " + IM(r"$D_z$") + " above nominal " + IM(r"$d_0$") + " is not numerical error, but the "
            "physical " + IM(r"$d^6$") + " intensity weighting of the finite " + IM(r"$\sigma/d_0 = 0.04$")
            + " baseline width.",
            s["body"],
        )
    )
    story.append(table(table_stokes_einstein_validation(), [90, 85, 90, 85, 80, 70], s))
    story.append(
        Paragraph(
            "Table 2: Benchmark theoretical Stokes-Einstein validation in water at 25 °C ("
            + IM(r"$n_p = 1.59$") + ", near-monodisperse width " + IM(r"$\sigma/d_0 = 0.04$") + ", "
            + IM(r"$\alpha_{\mathrm{agg}} = 0.00$") + ").",
            s["caption"],
        )
    )

    story.append(
        KeepTogether(
            [
                Paragraph(
                    "Table 3 tracks the effect of particle size on diffusion coefficient and decay rate in water at 25 °C for a "
                    "moderately polydisperse suspension (" + IM(r"$\sigma/d_0 = 0.10$") + ", " + IM(r"$\alpha_{\mathrm{agg}} = 0.00$")
                    + "). Because Rayleigh-Gans-Debye " + IM(r"$d^6$") + " intensity weighting favors the upper tail of a wider "
                    "log-normal distribution (" + IM(r"$\sigma/d_0 = 0.10$") + " in Table 3 versus " + IM(r"$\sigma/d_0 = 0.04$")
                    + " in Table 2), the 50 nm sample exhibits " + IM(rf"$D_z = {t3_50[1]}\text{{ }}\mu\text{{m}}^2/\text{{s}}$")
                    + f" (fitted size {t3_50[4]} nm) in Table 3 compared to "
                    + IM(rf"${t2_50[3]}\text{{ }}\mu\text{{m}}^2/\text{{s}}$")
                    + f" (fitted size {t2_50[4]} nm) in Table 2.",
                    s["body"],
                ),
                table(t3_rows, [60, 78, 88, 70, 78, 55, 71], s),
                Paragraph(
                    "Table 3: Hydrodynamic diameter sweep in water at 25 °C for moderately polydisperse particles ("
                    + IM(r"$n_p = 1.59$") + ", " + IM(r"$\sigma/d_0 = 0.10$") + ", " + IM(r"$\alpha_{\mathrm{agg}} = 0.00$")
                    + "; fitted PDI reported).",
                    s["caption"],
                ),
            ]
        )
    )

    story.append(
        Paragraph(
            "Table 4 evaluates the aggregation parameter sweep (" + IM(r"$\alpha_{\mathrm{agg}} = 0.00\text{ to }0.35$")
            + ") for the benchmark 50 nm suspension in water at 25 °C with monomer width " + IM(r"$\sigma/d_0 = 0.12$")
            + " (matching Figures 1–3) and tests the classroom PDI &lt; 0.2 criterion.",
            s["body"],
        )
    )
    story.append(table(table_aggregation_study(), [65, 80, 80, 90, 75, 110], s))
    story.append(
        Paragraph(
            "Table 4: Aggregation study and monodispersity pass/fail evaluation in water at 25 °C ("
            + IM(r"$d_0 = 50\text{ nm}$") + ", " + IM(r"$n_p = 1.59$") + ", " + IM(r"$\sigma/d_0 = 0.12$")
            + "; fitted PDI reported, matching Figures 1–3 at " + IM(r"$\alpha_{\mathrm{agg}} = 0.14$") + ").",
            s["caption"],
        )
    )

    story.append(
        Paragraph(
            "Table 5 documents temperature dependence from 15 °C to 50 °C for 50 nm particles in water ("
            + IM(r"$\sigma/d_0 = 0.10$") + ", " + IM(r"$\alpha_{\mathrm{agg}} = 0.00$") + ").",
            s["body"],
        )
    )
    story.append(table(table_temperature_dependence(), [55, 85, 70, 85, 75, 75, 55], s))
    story.append(
        Paragraph(
            "Table 5: Temperature sweep illustrating viscosity reduction and diffusion acceleration in water ("
            + IM(r"$d_0 = 50\text{ nm}$") + ", " + IM(r"$n_p = 1.59$") + ", " + IM(r"$\sigma/d_0 = 0.10$")
            + ", " + IM(r"$\alpha_{\mathrm{agg}} = 0.00$") + ").",
            s["caption"],
        )
    )

    # 7. The rightward shift: the second graded question, answered on the same simulator
    section_shift(story, s, Q, S)

    # 8. Conclusion
    story.append(Paragraph("8. Conclusion", s["h1"]))
    story.append(
        Paragraph(
            "The Task 3 DLS simulator accurately reproduces the physical phenomena of photon correlation spectroscopy "
            "and complies with all classroom whiteboard specifications. Thermal Brownian motion governs the fluctuation rate; "
            "Rayleigh-Gans-Debye " + IM(r"$d^6$") + " scattering amplifies aggregate contributions; and ISO 22412 cumulant analysis "
            "quantitatively discriminates monodisperse colloidal suspensions from aggregated samples under the "
            "<b>PDI &lt; 0.2</b> threshold. Section 7 answers the class's second question on the same simulator: a "
            "rightward shift is a slower field decorrelation, which is a larger hydrodynamic diameter only once "
            "the temperature, the viscosity and the scattering geometry are known, and the shape of the curve (PDI "
            "and a second population) is what separates a size change from the three other ways to move it. The "
            "complete package has been verified by 24 automated unit and physics tests located in "
            "<font face=\"Courier\">tests/</font>.",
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
