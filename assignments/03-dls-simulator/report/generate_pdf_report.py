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
    "https://www.iso.org/standard/83549.html",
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


def section_shift(story, s) -> None:
    """Section 7: what a rightward shift of the correlation function means.

    Every number in this section is one of the strings ``numbers_source`` produces and
    ``report.check_numbers.py`` searches the built PDF for; the tag in parentheses says
    what kind of claim it is - measured on the simulator, cited from an audited source,
    or inferred from the two.
    """
    story.append(Paragraph("7. The correlation shifts to the right", s["h1"]))

    story.append(Paragraph("7.1 The question", s["h2"]))
    story.append(
        Paragraph(
            "The observation put to the class was that the autocorrelation function shifts "
            "towards the right, to longer durations, and the question was what that means. "
            "The answer is a chain with four links, and only the first is a measurement. This "
            "section walks the chain on Figure 6, then lists the three other ways to produce "
            "the same shift, then says which of them this simulator can separate and which it "
            "cannot. Each claim is marked <i>measured</i> if it is an output of the simulator "
            "plotted or tabulated in this report, <i>cited</i> if it is a relation taken from "
            "an audited source, and <i>inferred</i> if it is our reading of those two and "
            "nothing more.",
            s["body"],
        )
    )

    story.append(Paragraph("7.2 What the plotted curve is", s["h2"]))
    story.append(
        Paragraph(
            "The ordinate of Figure 6 is " + IM(r"$g_2(\tau)-1$") + ", the intensity "
            "correlation reduced as the correlation analysis of ISO 22412 prescribes [4]. It "
            "is tied to the field correlation by the Siegert relation " + IM(r"$g_2-1=\beta|g_1|^2$")
            + " [2], where " + IM(r"$\beta=0.85$") + " is the coherence factor of the modelled "
            "instrument: instrumental, not a property of the sample (<i>measured</i>: a run "
            "input; the convention is [2]). For one diffusing mode "
            + IM(r"$|g_1|=\exp(-\Gamma\tau)$") + ", so the curve is a clock and "
            + IM(r"$\Gamma$") + " is the rate at which the field decorrelates. That rate is "
            "fixed by the diffusion coefficient through " + IM(r"$\Gamma=Dq^2$") + " [2], and "
            + IM(r"$q$") + " is set by the scattering geometry alone [2]: for every curve of "
            "Figure 6, " + IM(r"$q=0.02639\text{ nm}^{-1}$") + ", from water at 25 °C, "
            "632.8 nm and 173° (<i>measured</i>). A shift to the right is therefore a smaller "
            + IM(r"$\Gamma$") + ", on one axis, at one " + IM(r"$q$") + " (<i>inferred</i> "
            "from the two cited relations).",
            s["body"],
        )
    )

    story.append(Paragraph("7.3 The shift, measured", s["h2"]))
    story.append(
        Paragraph(
            "Panel (a) of Figure 6 holds the liquid, the angle, the wavelength and "
            + IM(r"$q$") + " fixed and moves the primary diameter over 20, 50 and 120 nm, with "
            "the relative width at " + IM(r"$\sigma/d_0=0.10$") + " and no clusters. The "
            "half-decay mark on each curve is " + IM(r"$g_2-1=\beta/2$") + "; it sits at "
            + IM(r"$\tau_{1/2}=$") + " 21.1, 52.7 and 125.3 µs (<i>measured</i>). The cumulant "
            "fit over the same three curves gives " + IM(r"$\bar{\Gamma}=$") + " 16.42, 6.58 and "
            "2.77 ×10³ s⁻¹, " + IM(r"$D_z=$") + " 23.58, 9.45 and 3.98 µm² s⁻¹, and a z-average "
            "diameter of 20.8, 51.9 and 123.3 nm (<i>measured</i>). Six times the diameter "
            "moves the half-decay time by 5.93× and the z-average by the same 5.93× "
            "(<i>measured</i>); the two are the same number because "
            + IM(r"$\tau_{1/2}=\ln 2/(2\bar{\Gamma})$") + " for the single-exponential form the "
            "cumulant fit summarises, so the marker is a readout of the curve, not a second "
            "experiment (<i>inferred</i>: arithmetic on the cited form).",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "The 1.2 % by which 5.93 falls short of 6.00 is not a departure from "
            + IM(r"$\Gamma\propto 1/d$") + ": inside the simulator that relation is applied "
            "exactly, dimension by dimension. It is the intensity weighting. The z-average sits "
            "above " + IM(r"$d_0$") + " by 1.040 at 20 nm, by 1.038 at 50 nm and by 1.027 at "
            "120 nm (<i>measured</i>), because the weight is " + IM(r"$d^6$") + " times the "
            "Rayleigh-Gans form factor " + IM(r"$P(qd/2)$") + " [6], and " + IM(r"$P$")
            + " is not constant over the sweep: it damps the large-diameter tail harder at "
            "120 nm, so the offset falls as the diameter rises. The ratio of two z-averages is "
            "therefore not the ratio of the two diameters.",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "So the chain reads: the curve moves right, therefore the decay takes longer, "
            "therefore " + IM(r"$\bar{\Gamma}$") + " is smaller, therefore at fixed "
            + IM(r"$q$") + " the diffusion coefficient is smaller, and therefore — by "
            "Stokes-Einstein, " + IM(r"$D=k_BT/(3\pi\eta d)$") + " at fixed " + IM(r"$T$")
            + " and " + IM(r"$\eta$") + " [1] — the hydrodynamic diameter is larger. Four "
            "links, one measurement and three cited relations; the whole chain is only as good "
            "as the three quantities it holds fixed.",
            s["body"],
        )
    )

    story.append(figure("fig_shift.png", width_mm=165))
    story.append(
        Paragraph(
            "Figure 6: The correlation curve shifts to the right, and by how much. "
            + IM(r"$g_2(\tau)-1$") + " on one logarithmic lag axis, both panels from the same "
            "simulation. (a) Same liquid, angle, wavelength and " + IM(r"$q$") + ", no "
            "clusters: " + IM(r"$d_0=$") + " 20, 50 and 120 nm at "
            + IM(r"$\sigma/d_0=0.10$") + ", with the half-decay marks at "
            + IM(r"$\tau_{1/2}=$") + " 21.1, 52.7 and 125.3 µs. (b) " + IM(r"$d_0=50$")
            + " nm with no clusters against 25 % of the scattered intensity in clusters at "
            "5.5 " + IM(r"$d_0$") + ": the half-decay moves from 52.7 to 68.8 µs and the PDI "
            "from 0.010 to 0.240. Dotted line and dot mark " + IM(r"$g_2-1=\beta/2$")
            + ". Each legend row prints " + IM(r"$\tau_{1/2}$") + ", the cumulant "
            + IM(r"$\bar{\Gamma}$") + " in 10³ s⁻¹, " + IM(r"$D_z$") + " in µm² s⁻¹ and the "
            "PDI of that curve; every printed value is recomputed from the simulator by the "
            "build's number gate and compared with the block this figure carries, so no value "
            "in this caption is typed by hand. Conditions for every curve: water, 25 °C, "
            "173°, " + IM(r"$\lambda_0=632.8$") + " nm, " + IM(r"$q=0.02639\text{ nm}^{-1}$")
            + ", " + IM(r"$\beta=0.85$") + ".",
            s["caption"],
        )
    )

    story.append(Paragraph("7.4 The same shift, produced three other ways", s["h2"]))
    story.append(
        Paragraph(
            "This is where the measured part of the answer ends, because at fixed "
            + IM(r"$q$") + " the curve constrains one combination and no more: "
            + IM(r"$\bar{\Gamma}=k_BTq^2/(3\pi\eta d_z)$") + " (<i>inferred</i>: algebra on [1] "
            "and [2]). A shift to the right can be a larger " + IM(r"$d_z$") + ", a smaller "
            + IM(r"$T$") + ", a larger " + IM(r"$\eta$") + ", or a different " + IM(r"$q$")
            + " — and the four are indistinguishable on the curve alone.",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Temperature and viscosity</b> (<i>measured</i>). Holding the particle at 100 nm "
            "and the width at " + IM(r"$\sigma/d_0=0.10$") + ", water at 10 °C decays in "
            + IM(r"$\tau_c=$") + " 0.4627 ms and at 55 °C in 0.1550 ms — 2.99× to the left for "
            "the same particles — and the size the analysis reports does not move: 103.06 nm "
            "at both ends of the sweep (<i>measured</i>). Ethanol at 25 °C is 1.206× the "
            "viscosity of water at the same temperature (Table 1: 1.074 against 0.890 mPa s), "
            "its curve decays 1.156× later, and the recovered size is 103.03 nm against "
            "103.06 nm (<i>measured</i>). The curve did not change identity; the number handed "
            "to the analysis changed. On a bench " + IM(r"$\eta$") + " comes from a thermometer "
            "and a tabulated correlation ([8] for water, [10] for ethanol), not from the curve, "
            "so an uncorrected 1.206× error in " + IM(r"$\eta$") + " is a 1.206× error in "
            + IM(r"$d$") + " (<i>inferred</i>). Both temperatures are inside the −8 to 150 °C "
            "range of [8], but the temperature dependence here is the model's VFT form anchored "
            "at the 25 °C values of [8] and [10], not [8]'s own correlation equation "
            "(<i>measured</i>: the model; the provenance limit is stated, not hidden).",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Angle, wavelength and solvent through</b> " + IM(r"$q$") + " (<i>measured</i>, "
            "on a cited relation). " + IM(r"$q$") + " depends on the scattering angle, the "
            "vacuum wavelength and the solvent index through "
            + IM(r"$q=(4\pi n/\lambda_0)\sin(\theta/2)$") + " [2]. Reading a curve taken at 90° "
            "with this report's 173° geometry — which is what an instrument with a mis-set or "
            "unrecorded angle does — would report diameters 41.2 % too large; the class page's "
            "178° against our 173° is 0.171 %, so our choice of angle is immaterial, but the "
            "angle has to be known (<i>measured</i>). A solvent change moves " + IM(r"$q$")
            + " as well as " + IM(r"$\eta$") + ": ethanol's index takes the two " + IM(r"$q$")
            + " values apart by 0.959 in " + IM(r"$q^2$") + ", about a 4 % error in "
            + IM(r"$d$") + " if the solvent is assumed to be water (<i>measured</i>).",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Aggregation</b> (<i>measured</i>: a model output of this simulator, not a "
            "literature claim). Panel (b) holds " + IM(r"$d_0=50$") + " nm and switches 25 % of "
            "the scattered intensity into clusters at 5.5 " + IM(r"$d_0$") + " — the cluster "
            "size this simulator declares, 275 nm for panel (b)'s primary mode and 550 nm for "
            "the 100 nm mode of the aggregation sweep (<i>measured</i>: the model's own "
            "parameter and output; no external source is claimed for the factor). The "
            "half-decay time moves from 52.7 to 68.8 µs, 1.30× to the right; "
            + IM(r"$\bar{\Gamma}$") + " from 6.58 to 5.24 ×10³ s⁻¹; " + IM(r"$D_z$") + " from "
            "9.45 to 7.53 µm² s⁻¹; the z-average from 51.9 to 65.1 nm, 1.26×; and the PDI from "
            "0.010 to 0.240, 24.4× (<i>measured</i>). The clustered share is 0.250 "
            "(<i>measured</i>). Since " + IM(r"$d_z$") + " is an intensity-weighted mean, the "
            "mixture's mean rate is by construction the rate of a single particle of its own "
            "z-average diameter, so the 1.30× shift says only that the intensity-weighted mean "
            "diameter rises by 26 %. It cannot say whether 25 % of the light comes off 5.5 "
            + IM(r"$d_0$") + " clusters or every particle is 26 % larger (<i>inferred</i>: the "
            "algebra is the definition of " + IM(r"$d_z$") + ").",
            s["body"],
        )
    )

    story.append(Paragraph("7.5 What the simulator separates, and what it does not", s["h2"]))
    story.append(
        Paragraph(
            "What it separates (<i>measured</i>): the width and the second population. A size "
            "change at fixed relative width leaves the PDI at its floor — 0.010 at all three "
            "diameters in panel (a) — while the 25 % cluster share takes it to 0.240, and the "
            "inversion of that same curve returns two populations, the monomer mode and a "
            "cluster mode near the 5.5 " + IM(r"$d_0$") + " the model declares; at 100 nm the "
            "declared cluster sits at 550 nm with a 0.300 intensity share at "
            + IM(r"$\alpha=0.30$") + " and a PDI of 0.2832 (<i>measured</i>). The recovered "
            "second peak is displaced a few percent from the declared cluster size, so the "
            "inversion locates a second population; it does not measure that population's "
            "diameter to single-digit percent (<i>inferred</i> from the comparison inside the "
            "model). And the inversion is a regularised solution, so \"two populations\" is a "
            "statement about the regularised best fit, not a unique decomposition of the curve "
            "[7].",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "What it does not separate (<i>measured</i>, with the algebra of 7.4). First, "
            + IM(r"$T$") + ", " + IM(r"$\eta$") + " and " + IM(r"$d$") + ": only the product "
            "enters, and the same curve is a colder, more viscous or larger sample. Second, "
            + IM(r"$\theta$") + ", " + IM(r"$\lambda$") + ", " + IM(r"$n$") + " and "
            + IM(r"$d$") + ": only through " + IM(r"$q$") + ", and the same curve is a "
            "differently-angled or differently-solvated sample. Third, a small cluster share "
            "from a modest size increase: at the 100 nm base a 10 % cluster share gives PDI "
            "0.1033, while 1 % count noise on an apparently clean sample already produces a "
            "fitted PDI of 0.0613 on average and up to 0.1113 — the small second mode sits "
            "inside the noise band, while the 25 % case of panel (b) at 0.240 does not "
            "(<i>measured</i>). What the simulator can do, it does because it is told "
            + IM(r"$T$") + ", " + IM(r"$\eta$") + ", " + IM(r"$\theta$") + ", "
            + IM(r"$\lambda$") + " and " + IM(r"$n$") + "; none of those comes out of the "
            "curve (<i>inferred</i>).",
            s["body"],
        )
    )

    story.append(Paragraph("7.6 What it means, and one tie to the other half of the course", s["h2"]))
    story.append(
        Paragraph(
            "In words (<i>inferred</i>): the curve moves right because the particles take "
            "longer to diffuse out of one speckle, they take longer because they are bigger, "
            "and how much bigger only follows once the temperature, the viscosity and the "
            "scattering geometry are known — which is why this report states " + IM(r"$q$")
            + ", " + IM(r"$T$") + " and " + IM(r"$\eta$") + " on every figure rather than only "
            "the size. DLS measures the translational diffusion of whatever scatters. It says "
            "nothing about electronic structure. If the same suspension were carried to the "
            "photoluminescence instrument of assignment 1, the two ways of producing this shift "
            "would part company: aggregation raises the hydrodynamic diameter while leaving the "
            "emission band where it was, because the emitting species has not changed, whereas "
            "growth of the emitting species would move the band as well. That is a prediction "
            "the two instruments could test together. It is not a measurement in this report: "
            "nothing in the simulator models electronic states, and no spectrum is recorded or "
            "modelled here.",
            s["body"],
        )
    )

    story.append(Paragraph("7.7 The answer, in one paragraph", s["h2"]))
    story.append(
        Paragraph(
            "The autocorrelation function shifts to the right because the field decorrelation "
            "is slower, " + IM(r"$\bar{\Gamma}$") + " is smaller, and at fixed " + IM(r"$q$")
            + " the diffusion coefficient is smaller; at fixed " + IM(r"$T$") + " and "
            + IM(r"$\eta$") + " that is a larger hydrodynamic diameter (<i>measured</i> chain, "
            "on cited relations [1] and [2]). Measured here, six times the diameter moves the "
            "half-decay time 5.93× and the z-average by the same factor, with the PDI unchanged "
            "at 0.010 (<i>measured</i>). The shift alone is not a size: a 2.99× change in "
            "temperature at fixed diameter moves the decay and leaves the reported diameter at "
            "103.06 nm, a 1.206× change of solvent viscosity moves it 1.156× with the diameter "
            "at 103 nm, and 25 % of the scattered intensity in clusters at 5.5 "
            + IM(r"$d_0$") + " moves it 1.30× while taking the PDI to 0.240 (<i>measured</i>). "
            "What decides between them is the shape of the curve, not its position: the PDI and "
            "the second population after inversion (<i>measured</i>), once " + IM(r"$T$") + ", "
            + IM(r"$\eta$") + ", " + IM(r"$\theta$") + ", " + IM(r"$\lambda$") + " and "
            + IM(r"$n$") + " are known from outside the measurement (<i>inferred</i>).",
            s["body"],
        )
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
            "and experimental verification of the <b>Dynamic Light Scattering (DLS)</b> simulator "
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
            "<b>If PDI &lt; 0.2</b>.",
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
            "For standard backscatter geometry (" + IM(r"$\theta = 173^\circ$") + ") in water (" + IM(r"$n_s = 1.3312$") + "), "
            + IM(r"$q = 0.02639\text{ nm}^{-1} = 2.639 \times 10^7\text{ m}^{-1}$") + ". The optical contrast between the particle "
            "refractive index " + IM(r"$n_p$") + " and the solvent " + IM(r"$n_s$") + " follows the Lorentz-Lorenz factor [6]:",
            s["body"],
        )
    )
    story.append(equation(r"K_\mathrm{opt} = \left(\frac{m^2 - 1}{m^2 + 2}\right)^2, \quad m = \frac{n_p}{n_s}", "(4)", s))
    story.append(
        Paragraph(
            "Crucially, the scattered light intensity per particle in the Rayleigh-Gans-Debye regime scales as "
            + IM(r"$I_\mathrm{scat}(d) \propto K_\mathrm{opt} \, d^6 \, P(q d / 2)$") + ", where " + IM(r"$P(u)$") + " is the "
            "finite-sphere form factor [6]. This severe " + IM(r"$d^6$") + " weighting implies that even an infinitesimal number "
            "of large aggregate clusters dominates the scattered intensity and dictates the measured correlation curve.",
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
            "intensity-weighted decay-rate distribution, " + IM(r"$\mathrm{PDI} = \mu_2 / \bar{\Gamma}^2$") + " (noting that some "
            "alternative conventions scale this ratio by a factor of 2). In <font face=\"Courier\">dlssim</font>, "
            + IM(r"$\mathrm{PDI}_\mathrm{exact}$") + " is evaluated directly from the analytical moments of " + IM(r"$p_I(d)$")
            + ", whereas the reported experimental " + IM(r"$\mathrm{PDI}$") + " (" + IM(r"$\mathrm{PDI}_\mathrm{fitted}$")
            + ") is obtained from a weighted quadratic fit " + IM(r"$a_0 - a_1 \tau + a_2 \tau^2$") + " to "
            + IM(r"$\frac{1}{2}\ln[(g_2(\tau)-1)/\beta]$") + " over the valid decay window "
            + IM(r"$0.12 \leq (g_2(\tau)-1)/\beta \leq 0.98$") + " via " + IM(r"$\bar{\Gamma}_\mathrm{fit} = a_1$")
            + " and " + IM(r"$\mu_{2,\mathrm{fit}} = 2 a_2$") + ". Because a quadratic fit truncates higher-order cumulants "
            "present in bimodal aggregated curves, the fitted PDI (" + IM(r"$0.1433$") + " for the benchmark case) is slightly "
            "higher than the exact analytical moment ratio (" + IM(r"$0.1164$") + "). All summary tables in Section 6 report "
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
    story.append(figure("terminal_screenshot.png", width_mm=174))
    story.append(
        Paragraph(
            "Figure 1: Authentic Windows PowerShell capture of the final <font face=\"Courier\">dlssim</font> CLI execution, "
            "displaying all 6 whiteboard inputs, optical wavevector parameters, and all 4 whiteboard outputs (exact PDI = 0.1164, "
            "fitted PDI = 0.1433) matching Table 4 (at " + IM(r"$\alpha_{\mathrm{agg}} = 0.14$") + ") and Figure 3.",
            s["caption"],
        )
    )
    story.append(
        KeepTogether(
            [
                figure("gui_inputs.png", width_mm=174),
                Spacer(1, 4 * mm),
                figure("gui_outputs.png", width_mm=150),
                Paragraph(
                    "Figure 2: The <font face=\"Courier\">dlssim</font> Tkinter window captured on a virtual display "
                    "(Xvfb, 1500 x 940) and cut into its two text panels so the labels stay legible at 100 %. "
                    "Top: the input column in two halves, carrying the six whiteboard inputs (water, "
                    + IM(r"$n_p = 1.590$") + ", " + IM(r"$d_0 = 50.0\text{ nm}$") + ", "
                    + IM(r"$\sigma/d_0 = 0.120$") + " lognormal, " + IM(r"$\alpha_{\mathrm{agg}} = 0.140$") + ", "
                    + IM(r"$T = 25.0\,^\circ\text{C}$") + ") and the live readout "
                    + IM(r"$D_z = 59.5\text{ nm}$") + ", " + IM(r"$\mathrm{PDI} = 0.1433$") + ". "
                    "Bottom: the results panel of the same window, listing all four whiteboard outputs: mean photon "
                    "count 173.6 kcps, " + IM(r"$\bar{\Gamma} = 5743.4\text{ s}^{-1}$") + " and "
                    + IM(r"$D_z = 8.249\,\mu\text{m}^2/\text{s}$") + ", number 49.3 nm and intensity 86.2 nm, and "
                    + IM(r"$\mathrm{PDI} = 0.1433$") + " (exact 0.1164). Both panels are crops of one window; "
                    "no pixel is retouched.",
                    s["caption"],
                ),
            ]
        )
    )

    # 4. Simulation Results & Whiteboard Outputs
    story.append(Paragraph("4. Core Simulation Results & Whiteboard Outputs", s["h1"]))
    story.append(
        Paragraph(
            "Figure 3 presents the primary 4-panel simulation dashboard for polystyrene nanoparticles ("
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
            "(" + IM(r"$\tau_c = 0.060\text{ ms}$") + ") versus slow fluctuations for 120 nm particles (" + IM(r"$\tau_c = 0.357\text{ ms}$") + "); "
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
    story.append(Paragraph("Table 1: Standard solvent dispersion media properties at 25 °C.", s["caption"]))

    story.append(
        Paragraph(
            "Table 2 provides direct analytical validation of the simulator against exact theoretical Stokes-Einstein "
            "diffusion coefficients and decay rates across four benchmark particle sizes in water at 25 °C using a "
            "near-monodisperse baseline width (" + IM(r"$\sigma/d_0 = 0.04$") + ", " + IM(r"$\alpha_{\mathrm{agg}} = 0.00$")
            + ") to isolate single-particle Stokes-Einstein hydrodynamics.",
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
        Paragraph(
            "Table 3 tracks the effect of particle size on diffusion coefficient and decay rate in water at 25 °C for a "
            "moderately polydisperse suspension (" + IM(r"$\sigma/d_0 = 0.10$") + ", " + IM(r"$\alpha_{\mathrm{agg}} = 0.00$")
            + "). Because Rayleigh-Gans-Debye " + IM(r"$d^6$") + " intensity weighting favors the upper tail of a wider "
            "log-normal distribution (" + IM(r"$\sigma/d_0 = 0.10$") + " in Table 3 versus " + IM(r"$\sigma/d_0 = 0.04$")
            + " in Table 2), the 50 nm sample exhibits " + IM(r"$D_z = 9.455\text{ }\mu\text{m}^2/\text{s}$")
            + " (fitted size 51.9 nm) in Table 3 compared to " + IM(r"$9.752\text{ }\mu\text{m}^2/\text{s}$")
            + " (fitted size 50.30 nm) in Table 2.",
            s["body"],
        )
    )
    story.append(table(table_size_variation(), [60, 78, 88, 70, 78, 55, 71], s))
    story.append(
        Paragraph(
            "Table 3: Hydrodynamic diameter sweep in water at 25 °C for moderately polydisperse particles ("
            + IM(r"$n_p = 1.59$") + ", " + IM(r"$\sigma/d_0 = 0.10$") + ", " + IM(r"$\alpha_{\mathrm{agg}} = 0.00$")
            + "; fitted PDI reported).",
            s["caption"],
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
    section_shift(story, s)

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
