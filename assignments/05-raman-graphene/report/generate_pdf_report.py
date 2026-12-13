"""Build the Assignment 5 PDF report for the Graphene Raman Spectroscopy Simulator."""

from __future__ import annotations

import math
import pathlib

import matplotlib
import reportlab.rl_config

reportlab.rl_config.invariant = 1

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from ramansim import (
    SUPPORTED_LASERS_NM,
    RamanInputs,
    laser_energy_ev,
    notch_filter_transmission,
    simulate_raman,
    whiteboard_verification,
)

from . import mathrender

HERE = pathlib.Path(__file__).resolve().parent
ASSIGNMENT_DIR = HERE.parent
FIG = HERE / "figures"
COVER_PDF = HERE / "cover.pdf"
PYTEST_OUT = HERE / "pytest_output.txt"
BODY_PDF = HERE / "_body_temp.pdf"
FINAL_PDF = HERE / "Assignment_5_Raman_Graphene_Report.pdf"

REPORT_TITLE = "Assignment 5: Graphene Raman Spectroscopy Simulator"
FOOTER_TITLE = "EE4005 Nano- and Micro-Scale System Design — Graphene Raman Simulator"
NAVY = colors.HexColor("#1a2a40")
LIGHT_BG = colors.HexColor("#f1f5f9")
BORDER = colors.HexColor("#cbd5e1")
LINK_COLOR = "#1155cc"

# All 10 DOIs verified live via doi.org Handle API (responseCode == 1) and Crossref
REFERENCES = [
    (
        "A. C. Ferrari, J. C. Meyer, V. Scardaci, C. Casiraghi, M. Lazzeri, F. Mauri, "
        "S. Piscanec, D. Jiang, K. S. Novoselov, S. Roth, and A. K. Geim, "
        "<i>Raman Spectrum of Graphene and Graphene Layers</i>, "
        "Physical Review Letters <b>97</b>(18), 187401 (2006). "
        "doi:10.1103/PhysRevLett.97.187401",
        "https://doi.org/10.1103/PhysRevLett.97.187401",
    ),
    (
        "D. Graf, F. Molitor, K. Ensslin, C. Stampfer, A. Jungen, C. Hierold, and "
        "L. Wirtz, <i>Spatially Resolved Raman Spectroscopy of Single- and Few-Layer "
        "Graphene</i>, Nano Letters <b>7</b>(2), 238-242 (2007). "
        "doi:10.1021/nl061702a",
        "https://doi.org/10.1021/nl061702a",
    ),
    (
        "H. Wang, Y. Wang, X. Cao, M. Feng, and G. Lan, "
        "<i>Vibrational properties of graphene and graphene layers</i>, "
        "Journal of Raman Spectroscopy <b>40</b>(12), 1791-1796 (2009). "
        "doi:10.1002/jrs.2321",
        "https://doi.org/10.1002/jrs.2321",
    ),
    (
        "L. M. Malard, M. A. Pimenta, G. Dresselhaus, and M. S. Dresselhaus, "
        "<i>Raman spectroscopy in graphene</i>, Physics Reports <b>473</b>(5-6), "
        "51-87 (2009). doi:10.1016/j.physrep.2009.02.003",
        "https://doi.org/10.1016/j.physrep.2009.02.003",
    ),
    (
        "M. M. Lucchese, F. Stavale, E. H. Martins Ferreira, C. Vilani, M. V. O. "
        "Moutinho, R. B. Capaz, C. A. Achete, and A. Jorio, <i>Quantifying ion-induced "
        "defects and Raman relaxation length in graphene</i>, Carbon <b>48</b>(5), "
        "1592-1597 (2010). doi:10.1016/j.carbon.2009.12.057",
        "https://doi.org/10.1016/j.carbon.2009.12.057",
    ),
    (
        "L. G. Cancado, A. Jorio, E. H. Martins Ferreira, F. Stavale, C. A. Achete, "
        "R. B. Capaz, M. V. O. Moutinho, A. Lombardo, T. S. Kulmala, and A. C. Ferrari, "
        "<i>Quantifying Defects in Graphene via Raman Spectroscopy at Different "
        "Excitation Energies</i>, Nano Letters <b>11</b>(8), 3190-3196 (2011). "
        "doi:10.1021/nl201432g",
        "https://doi.org/10.1021/nl201432g",
    ),
    (
        "A. Eckmann, A. Felten, A. Mishchenko, L. Britnell, R. Krupke, K. S. Novoselov, "
        "and C. Casiraghi, <i>Probing the Nature of Defects in Graphene by Raman "
        "Spectroscopy</i>, Nano Letters <b>12</b>(8), 3925-3930 (2012). "
        "doi:10.1021/nl300901a",
        "https://doi.org/10.1021/nl300901a",
    ),
    (
        "A. C. Ferrari and D. M. Basko, <i>Raman spectroscopy as a versatile tool for "
        "studying the properties of graphene</i>, Nature Nanotechnology <b>8</b>(4), "
        "235-246 (2013). doi:10.1038/nnano.2013.46",
        "https://doi.org/10.1038/nnano.2013.46",
    ),
    (
        "A. C. Ferrari and J. Robertson, <i>Interpretation of Raman spectra of disordered "
        "and amorphous carbon</i>, Physical Review B <b>61</b>(20), 14095-14107 (2000). "
        "doi:10.1103/PhysRevB.61.14095",
        "https://doi.org/10.1103/PhysRevB.61.14095",
    ),
    (
        "A. Das, S. Pisana, B. Chakraborty, S. Piscanec, S. K. Saha, U. V. Waghmare, "
        "K. S. Novoselov, H. R. Krishnamurthy, A. K. Geim, A. C. Ferrari, and A. K. Sood, "
        "<i>Monitoring dopants by Raman scattering in an electrochemically top-gated "
        "graphene transistor</i>, Nature Nanotechnology <b>3</b>(4), 210-215 (2008). "
        "doi:10.1038/nnano.2008.67",
        "https://doi.org/10.1038/nnano.2008.67",
    ),
]


def _fmt_opt(val: float | None, fmt: str = ".1f", suffix: str = "") -> str:
    if val is None:
        return "not detectable"
    return f"{val:{fmt}}{suffix}"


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


def build_styles() -> dict[str, ParagraphStyle]:
    _register_fonts()
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "DocTitle",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=17.0,
            leading=21.0,
            textColor=NAVY,
            spaceAfter=4,
        ),
        "subtitle": ParagraphStyle(
            "DocSubtitle",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.8,
            leading=12.0,
            textColor=colors.HexColor("#475569"),
            spaceAfter=8,
        ),
        "h1": ParagraphStyle(
            "H1",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=12.2,
            leading=15.5,
            textColor=NAVY,
            spaceBefore=10,
            spaceAfter=4.5,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=10.0,
            leading=13.2,
            textColor=colors.HexColor("#1e3a5f"),
            spaceBefore=7,
            spaceAfter=3.5,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.8,
            leading=12.6,
            textColor=colors.HexColor("#1e293b"),
            spaceAfter=5.0,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=8.6,
            leading=12.2,
            leftIndent=12,
            bulletIndent=4,
            textColor=colors.HexColor("#1e293b"),
            spaceAfter=3.2,
        ),
        "caption": ParagraphStyle(
            "Caption",
            parent=base["Normal"],
            fontName="DejaVuSans-Oblique",
            fontSize=8.0,
            leading=10.8,
            textColor=colors.HexColor("#475569"),
            alignment=1,
            spaceBefore=3,
            spaceAfter=7,
        ),
        "ref": ParagraphStyle(
            "Ref",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=7.9,
            leading=11.0,
            leftIndent=16,
            firstLineIndent=-16,
            textColor=colors.HexColor("#1e293b"),
            spaceAfter=3.5,
        ),
        "code": ParagraphStyle(
            "Code",
            parent=base["Normal"],
            fontName="DejaVuSansMono",
            fontSize=6.6,
            leading=8.1,
            textColor=colors.HexColor("#0f172a"),
        ),
        "th": ParagraphStyle(
            "TH",
            parent=base["Normal"],
            fontName="DejaVuSans-Bold",
            fontSize=7.6,
            leading=9.6,
            textColor=colors.white,
            alignment=1,
        ),
        "td": ParagraphStyle(
            "TD",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=7.5,
            leading=9.5,
            textColor=colors.HexColor("#0f172a"),
            alignment=1,
        ),
        "td_left": ParagraphStyle(
            "TDL",
            parent=base["Normal"],
            fontName="DejaVuSans",
            fontSize=7.5,
            leading=9.5,
            textColor=colors.HexColor("#0f172a"),
            alignment=0,
        ),
    }


def _styled_table(
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    st: dict[str, ParagraphStyle],
    left_cols: set[int] | None = None,
) -> Table:
    left_cols = left_cols or set()
    data = [[Paragraph(h, st["th"]) for h in headers]]
    for row in rows:
        data.append(
            [
                Paragraph(val, st["td_left"] if idx in left_cols else st["td"])
                for idx, val in enumerate(row)
            ]
        )
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 3.2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
                ("LEFTPADDING", (0, 0), (-1, -1), 3.8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3.8),
            ]
        )
    )
    return tbl


def _eq_block(latex: str, fontsize: float = 9.8) -> Table:
    path, w, h = mathrender.math_image(latex, fontsize=fontsize)
    max_w = 165 * mm
    if w > max_w:
        scale = max_w / w
        w *= scale
        h *= scale
    img = Image(str(path), width=w, height=h)
    tbl = Table([[img]], colWidths=[172 * mm])
    tbl.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
                ("BOX", (0, 0), (-1, -1), 0.4, BORDER),
                ("TOPPADDING", (0, 0), (-1, -1), 4.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
            ]
        )
    )
    return tbl


def _figure_block(
    img_path: pathlib.Path,
    caption: str,
    width_mm: float,
    st: dict[str, ParagraphStyle],
    max_height_mm: float = 115.0,
) -> KeepTogether:
    from PIL import Image as PILImage

    with PILImage.open(img_path) as im:
        iw, ih = im.size
    w_pt = width_mm * mm
    h_pt = w_pt * (ih / iw)
    if h_pt > max_height_mm * mm:
        h_pt = max_height_mm * mm
        w_pt = h_pt * (iw / ih)
    img = Image(str(img_path), width=w_pt, height=h_pt)
    img.hAlign = "CENTER"
    return KeepTogether([img, Paragraph(caption, st["caption"])])


def _on_page(canvas_obj, doc) -> None:
    canvas_obj.saveState()
    page_num = doc.page + 1
    w, _ = letter
    canvas_obj.setStrokeColor(BORDER)
    canvas_obj.setLineWidth(0.5)
    canvas_obj.line(22 * mm, 14 * mm, w - 22 * mm, 14 * mm)
    canvas_obj.setFont("DejaVuSans", 7.8)
    canvas_obj.setFillColor(colors.HexColor("#64748b"))
    canvas_obj.drawString(22 * mm, 10 * mm, FOOTER_TITLE)
    canvas_obj.drawRightString(w - 22 * mm, 10 * mm, f"Page {page_num}")
    canvas_obj.restoreState()


def build_report() -> None:
    st = build_styles()
    doc = SimpleDocTemplate(
        str(BODY_PDF),
        pagesize=letter,
        leftMargin=22 * mm,
        rightMargin=22 * mm,
        topMargin=17 * mm,
        bottomMargin=18 * mm,
        title=REPORT_TITLE,
    )
    story: list = []
    mi = mathrender.inline

    # Title block
    story.append(Paragraph(REPORT_TITLE, st["title"]))
    story.append(
        Paragraph(
            "EE4005: Nano- and Micro-Scale System Design (Fall 2026) | "
            "Mohamed Oboda (2111011090) &amp; Mert Solmaz (2311011039)",
            st["subtitle"],
        )
    )

    # 1. Introduction
    story.append(Paragraph("1. Introduction", st["h1"]))
    story.append(
        Paragraph(
            "Raman spectroscopy is a non-destructive optical probe of phonon energies and "
            "electronic structure in two-dimensional carbon lattices [1, 4, 8]. Because "
            "graphene lacks a band gap, its inelastic light scattering is resonant across "
            "visible excitation wavelengths, yielding distinct signatures of layer count "
            "(via the G and 2D bands) and structural disorder (via the defect-activated D, "
            "D', and D+D' bands). In this assignment, we implement <b>ramansim</b>, a "
            "modular Python simulator with both CLI and interactive Tkinter GUI interfaces "
            "that models the complete optical chain specified on the classroom whiteboard: "
            "excitation laser, focusing/collection objectives, graphene sheet (1-10 layers, "
            "0-10% vacancy defects, 0-10% large-impurity defects), Rayleigh-blocking filter, "
            "and spectrometer outputting intensity versus signed wavelength shift "
            f"{mi(r'\Delta\lambda = \lambda' + chr(39) + r' - \lambda_0')} and Raman shift "
            f"{mi(r'\Delta\tilde{\nu}')}.",
            st["body"],
        )
    )

    # 2. Optical Setup, Anti-Stokes Scattering & Rayleigh Filtering
    story.append(
        Paragraph("2. Optical Setup, Anti-Stokes Scattering &amp; Rayleigh Filtering", st["h1"])
    )
    story.append(
        _figure_block(
            FIG / "fig0_optical_diagram.png",
            "Figure 1: Block diagram of the simulated Raman optical chain matching the "
            "Assignment 5 whiteboard specification.",
            width_mm=170.0,
            st=st,
            max_height_mm=48.0,
        )
    )

    wb = whiteboard_verification()
    nu_p_img = mi(r"\tilde{\nu}' = 19000\,\mathrm{cm}^{-1}")
    lam_s_img = mi(r"\lambda_S = 10^4/19\,\mathrm{nm}")
    lam_as_img = mi(r"\lambda_{AS} = 10^4/21\,\mathrm{nm}")
    story.append(
        Paragraph(
            "Light scattered by the sample contains intense elastic Rayleigh scatter at "
            f"{mi(r'\lambda_0')} together with inelastic Stokes ({mi(r'\lambda_S > \lambda_0')}, "
            f"{mi(r'\Delta\lambda > 0')}) and anti-Stokes ({mi(r'\lambda_{AS} < \lambda_0')}, "
            f"{mi(r'\Delta\lambda < 0')}) sidebands. For a phonon of positive shift "
            f"{mi(r'\Delta\tilde{\nu}')} and sample temperature <i>T</i> (default 300 K), "
            "the exact wavelengths and thermal anti-Stokes-to-Stokes intensity ratio are:",
            st["body"],
        )
    )
    story.append(
        _eq_block(
            r"\lambda_S = \left(\frac{1}{\lambda_0} - \Delta\tilde{\nu}\right)^{-1}, \quad "
            r"\lambda_{AS} = \left(\frac{1}{\lambda_0} + \Delta\tilde{\nu}\right)^{-1}, \quad "
            r"\frac{I_{AS}}{I_S} = \left(\frac{\tilde{\nu}_0 + \Delta\tilde{\nu}}"
            r"{\tilde{\nu}_0 - \Delta\tilde{\nu}}\right)^4 "
            r"\exp\!\left(-\frac{h c \,\Delta\tilde{\nu}}{k_B T}\right)"
        )
    )
    story.append(Spacer(1, 3))
    r300_g = simulate_raman(RamanInputs(layers=1, laser_nm=532.0, temperature_k=300.0)).metrics
    r600_g = simulate_raman(RamanInputs(layers=1, laser_nm=532.0, temperature_k=600.0)).metrics
    t_zero = float(notch_filter_transmission(0.0))
    t_200 = float(notch_filter_transmission(200.0))
    story.append(
        Paragraph(
            "<b>Whiteboard Numerical Check.</b> At "
            f"{mi(r'\lambda_0 = 500\,\mathrm{nm}')} ({mi(r'\tilde{\nu}_0 = 20000\,\mathrm{cm}^{-1}')}) "
            f"and {mi(r'\Delta\tilde{\nu} = 1000\,\mathrm{cm}^{-1}')}: {nu_p_img}, "
            f"{lam_s_img} = <b>{wb['lambda_prime_nm']:.6f} nm</b> "
            f"({mi(r'\Delta\lambda_S = +10^4/380')} = <b>+{wb['delta_lambda_nm']:.6f} nm</b>), "
            f"and {lam_as_img} = <b>{wb['lambda_as_nm']:.6f} nm</b> "
            f"({mi(r'\Delta\lambda_{AS} = -10^4/420')} = <b>{wb['delta_lambda_as_nm']:.6f} nm</b>). "
            f"At 532 nm, the G-band thermal ratio rises from "
            f"<b>{r300_g.i_as_i_s_g:.3e}</b> at 300 K to <b>{r600_g.i_as_i_s_g:.3e}</b> at 600 K. "
            "Because the elastic Rayleigh line at 0 cm<sup>-1</sup> is modeled at 10<sup>5</sup> "
            "times the G-band peak (phenomenological ratio), a symmetric OD-6 notch filter "
            f"(cutoff = 140 cm<sup>-1</sup>, edge width = 9 cm<sup>-1</sup>, giving "
            f"<i>T</i>(0) = <b>{t_zero:.2e}</b> and <i>T</i>(200 cm<sup>-1</sup>) = "
            f"<b>{t_200 * 100.0:.2f}%</b>) is required to reveal the Raman bands (Figures 2 and 3).",
            st["body"],
        )
    )
    story.append(
        _figure_block(
            FIG / "fig1_optical_conversion.png",
            "Figure 2: Signed Stokes (+) and anti-Stokes (-) wavelength shifts across four "
            "lasers (left) and the symmetric OD-6 Rayleigh-blocking notch filter (right).",
            width_mm=168.0,
            st=st,
            max_height_mm=66.0,
        )
    )
    story.append(
        _figure_block(
            FIG / "fig1b_rayleigh_antistokes.png",
            "Figure 3: Full signed Delta_lambda spectrum (1L, 0.20% vacancy, 532 nm) before "
            "and after the OD-6 Rayleigh filter on log scale (300 K vs. 600 K, left) and linear "
            "scale (right), demonstrating Rayleigh suppression and thermal anti-Stokes scaling.",
            width_mm=168.0,
            st=st,
            max_height_mm=66.0,
        )
    )

    # 3. Physical Model & Explicit Assumptions
    story.append(PageBreak())
    story.append(Paragraph("3. Physical Model &amp; Explicit Assumptions", st["h1"]))
    story.append(Paragraph("3.1 Layer-Count Model (1-10 Bernal Layers)", st["h2"]))
    r_1l = simulate_raman(RamanInputs(layers=1))
    r_2l = simulate_raman(RamanInputs(layers=2))
    r_10l = simulate_raman(RamanInputs(layers=10))
    story.append(
        Paragraph(
            "In AB-stacked Bernal graphene, interlayer coupling modifies both the G and 2D "
            "bands [1, 2, 4, 8]. For the pristine G-band frequency, we adopt the relation "
            "reported by H. Wang et al. [3] — a theoretical lattice-dynamics calculation "
            "compared against experimental graphene Raman data:",
            st["body"],
        )
    )
    story.append(_eq_block(r"\omega_G(N) = 1581.6 + \frac{11.0}{1 + N^{1.6}}\;\mathrm{cm}^{-1}"))
    story.append(Spacer(1, 2))
    story.append(
        Paragraph(
            f"This yields {mi(r'\omega_G')} = <b>{r_1l.metrics.omega_g_cm1:.2f} cm<sup>-1</sup></b> "
            f"(1L) converging to <b>{r_10l.metrics.omega_g_cm1:.2f} cm<sup>-1</sup></b> (10L). "
            "For the 2D band, electronic band splitting converts the single sharp monolayer "
            f"Lorentzian (FWHM = <b>{r_1l.metrics.fwhm_2d_cm1:.1f} cm<sup>-1</sup></b>, "
            f"{mi(r'I_{2D}/I_G')} = <b>{r_1l.metrics.i_2d_i_g:.2f}</b>) into four double-"
            f"resonance sub-peaks in bilayer graphene (FWHM = <b>{r_2l.metrics.fwhm_2d_cm1:.1f} "
            "cm<sup>-1</sup></b>) [1, 2, 4] and progressively into the asymmetric graphite "
            f"2D<sub>1</sub>/2D<sub>2</sub> doublet (10L FWHM = "
            f"<b>{r_10l.metrics.fwhm_2d_cm1:.1f} cm<sup>-1</sup></b>). Sub-peak positions and "
            "weights for 2L-10L were calibrated as phenomenological model assumptions so that "
            "FWHM<sub>2D</sub> increases monotonically across 1L-10L in agreement with "
            "Ferrari et al. [1], Graf et al. [2], and Malard et al. [4].",
            st["body"],
        )
    )

    story.append(Paragraph("3.2 Defect Physics, Layer Independence &amp; Impurity Definition", st["h2"]))
    story.append(
        Paragraph(
            "<b>Layer-independence assumption:</b> In <b>ramansim</b>, defect activation and "
            "disorder shifts are assumed <i>independent of layer count N</i> (uniform point-"
            "defect density across Bernal layers without interlayer defect-coupling terms). "
            "From the graphene lattice (<i>a</i><sub>0</sub> = 2.46 A, "
            "<i>n</i><sub>C</sub> = 3.818 x 10<sup>15</sup> cm<sup>-2</sup>) [4], we compute "
            "mean inter-defect distance "
            f"{mi(r'L_D = n_D^{-1/2}')} and evaluate the Lucchese et al. [5] Stage 1 to "
            "Stage 2 disorder trajectory with Cancado et al. [6] "
            f"{mi(r'E_L^{-4}')} scaling applied <i>only</i> to <i>C</i><sub>A</sub> "
            "(while <i>C</i><sub>S</sub> is held constant across laser energies, since [6] "
            "does not establish an excitation scaling law for Stage-2 saturation):",
            st["body"],
        )
    )
    story.append(
        _eq_block(
            r"\frac{I_D}{I_G} = C_A(E_L)\frac{r_A^2 - r_S^2}{r_A^2 - 2r_S^2}"
            r"\!\left(e^{-\pi r_S^2/L_D^2} - e^{-\pi(r_A^2 - r_S^2)/L_D^2}\right)"
            r"+ C_S\!\left(1 - e^{-\pi r_S^2/L_D^2}\right)"
        )
    )
    story.append(Spacer(1, 2))
    story.append(
        Paragraph(
            "<b>Explicit definition of large impurity %:</b> Vacancy percentage "
            "<i>p</i><sub>vac</sub> counts individual missing carbon atoms "
            "(<i>n</i><sub>vac</sub> = (<i>p</i><sub>vac</sub>/100)<i>n</i><sub>C</sub>). "
            "By contrast, a <i>large impurity</i> (e.g., an adsorbed organic/metal cluster "
            "or multi-site substitutional complex) perturbs multiple neighbouring carbon "
            "sites; we therefore define <i>p</i><sub>imp</sub> as the percentage of carbon "
            "sites covered/perturbed, with a configurable cluster footprint "
            "<i>m</i><sub>imp</sub> (default 4.0 C-sites per scattering centre), giving "
            "<i>n</i><sub>imp</sub> = (<i>p</i><sub>imp</sub>/100)<i>n</i><sub>C</sub> / "
            "<i>m</i><sub>imp</sub>. Following Eckmann et al. [7], vacancies are assigned "
            f"{mi(r'I_D/I_{D\prime} \approx 7.0')} and large extended impurities "
            f"{mi(r'I_D/I_{D\prime} \approx 3.5')} (boundary/extended-defect class), "
            "accompanied by Stage-2 vacancy G-softening [9] versus impurity charge-transfer "
            "G-stiffening [10]. Table 1 classifies every physical vs. phenomenological parameter; "
            "Table 2 quantifies the sensitivity to setting <i>m</i><sub>imp</sub> = 1.0 "
            "(each impurity atom = one scattering centre).",
            st["body"],
        )
    )

    param_rows = [
        ["Graphene lattice constant a_0", "2.46 A (n_C = 3.818e15 cm^-2)", "Physical constant [4]"],
        ["Stokes/anti-Stokes & Boltzmann", "Exact kinematics + nu^4 * exp(-hc dnu/kBT)", "Physical law"],
        ["2D / D / D' laser dispersion", "100 / 50 / 10 cm^-1/eV", "Experimental literature [4, 8]"],
        ["Pristine G shift omega_G(N)", "1581.6 + 11/(1 + N^1.6) cm^-1", "Calculation vs. exp. [3]"],
        ["Lucchese vacancy (r_S, r_A, C_A)", "1.0 nm, 3.0 nm; C_A=4.2*(E_ref/E_L)^4", "Experimental model [5, 6]"],
        ["Stage-2 saturation C_S", "0.87 (vac), 0.55 (imp); constant vs. E_L", "Model assumption (unscaled)"],
        ["Defect-type ratio I_D / I_D'", "7.0 (vac), 3.5 (large impurity)", "Lit. [7] / class assumption"],
        ["2D sub-peaks (2L-10L) & I_2D/I_G", "Monotonic FWHM 26 -> 67 cm^-1", "Phenomenological assumption"],
        ["Impurity footprint m_imp, r_S, r_A", "m_imp=4 (configurable), r_S=1.5, r_A=3.4", "Phenomenological assumption"],
        ["Layer-independent defects & Rayleigh", "No N-defect coupling; Rayleigh/G=10^5", "Phenomenological assumption"],
    ]
    story.append(
        KeepTogether(
            [
                _styled_table(
                    ["Parameter / Mechanism", "Value / Functional Form", "Classification"],
                    param_rows,
                    [56 * mm, 66 * mm, 50 * mm],
                    st,
                    left_cols={0, 1, 2},
                ),
                Paragraph(
                    "Table 1: Explicit classification of physical laws, literature relations, "
                    "and phenomenological model assumptions in ramansim.",
                    st["caption"],
                ),
            ]
        )
    )

    # Table 2: Impurity footprint sensitivity (m_imp = 4 vs m_imp = 1)
    sens_rows = []
    for ip in (0.05, 0.25, 1.0, 3.0):
        m4 = simulate_raman(RamanInputs(layers=1, impurity_pct=ip, impurity_footprint_sites=4.0)).metrics
        m1 = simulate_raman(RamanInputs(layers=1, impurity_pct=ip, impurity_footprint_sites=1.0)).metrics
        sens_rows.append(
            [
                f"{ip:.2f}%",
                f"{m4.l_d_nm:.2f}",
                f"{m1.l_d_nm:.2f}",
                _fmt_opt(m4.i_d_i_g, ".2f"),
                _fmt_opt(m1.i_d_i_g, ".2f"),
                _fmt_opt(m4.i_2d_i_g, ".2f"),
                _fmt_opt(m1.i_2d_i_g, ".2f"),
            ]
        )
    story.append(
        KeepTogether(
            [
                _styled_table(
                    [
                        "Impurity %",
                        "L_D (m=4)",
                        "L_D (m=1)",
                        "I_D/I_G (m=4)",
                        "I_D/I_G (m=1)",
                        "I_2D/I_G (m=4)",
                        "I_2D/I_G (m=1)",
                    ],
                    sens_rows,
                    [24 * mm, 24 * mm, 24 * mm, 25 * mm, 25 * mm, 25 * mm, 25 * mm],
                    st,
                ),
                Paragraph(
                    "Table 2: Sensitivity of 1L graphene (532 nm) to large-impurity counting: "
                    "m_imp = 4 (4-site cluster footprint) vs. m_imp = 1 (single-site centre). "
                    "Setting m_imp = 1 increases n_imp by 4x, halves L_D, and shifts the "
                    "Lucchese turnover to 4x lower impurity percentage.",
                    st["caption"],
                ),
            ]
        )
    )

    # 4. Software Architecture, Requirements & Usage
    story.append(Paragraph("4. Software Architecture, Requirements &amp; Usage", st["h1"]))
    story.append(
        Paragraph(
            "<b>Requirements:</b> Python &gt;= 3.10 with <b>numpy &gt;= 1.26</b>, "
            "<b>matplotlib &gt;= 3.8</b>, and standard-library <b>tkinter</b> "
            "(plus <b>pytest</b>, <b>reportlab</b>, <b>pypdf</b>, <b>pillow</b>, and "
            "<b>pymupdf</b> for testing and PDF generation).",
            st["body"],
        )
    )
    usage_cmd = (
        "cd assignments/05-raman-graphene\n"
        "py -m ramansim --layers 1 --vacancy-pct 0.2 --laser-nm 500 --whiteboard-check\n"
        "py -m ramansim --layers 1 --vacancy-pct 0.2 --signed-dlambda --log-scale --export-csv out.csv\n"
        "py -m ramansim --gui\n"
        "py -m pytest -v"
    )
    story.append(Preformatted(usage_cmd, st["code"]))
    story.append(Spacer(1, 3))
    story.append(
        Paragraph(
            "<b>Detectability &amp; Metric Extraction:</b> Band detectability is "
            "<i>model-assisted</i>: a band is counted as detected only if both its measured "
            "amplitude and its noise-free component peak are &gt;= max(2% of G peak, "
            "3 x noise_sigma). Undetectable bands report <b>not detectable</b> (Python None) "
            "for positions, widths, and intensity ratios rather than 0.00. When "
            "noise_level = 0, reported metrics are exact <i>noise-free model values</i>. "
            "When noise_level &gt; 0, band heights and ratios are estimated from the "
            "<i>total (noisy) spectrum</i> by matched-filter template projection — for each "
            "band <i>b</i>, the other noise-free components are subtracted to form a residual "
            "<i>r</i>, which is projected onto the unit-peak template "
            "<i>t</i> = component<sub><i>b</i></sub> / max(component<sub><i>b</i></sub>) as "
            "amplitude = (<i>r</i> &middot; <i>t</i>) / (<i>t</i> &middot; <i>t</i>), "
            "preventing the G-band wing from biasing D' — while band positions and FWHM "
            "values are reported as noise-free model values. Exporting CSV via --export-csv "
            "writes both the Stokes spectrum and the full signed anti-Stokes + Rayleigh + "
            "Stokes spectrum (&lt;stem&gt;_signed.csv). Figures 4 and 5 show live Windows "
            "captures taken via Win32 PrintWindow.",
            st["body"],
        )
    )
    story.append(
        _figure_block(
            FIG / "gui_screenshot.png",
            "Figure 4: Live Tkinter + Matplotlib GUI (1L Bernal, 0.20% vacancy, 532 nm, 300 K) "
            "with layer, vacancy, impurity, temperature, noise controls, signed Delta_lambda "
            "and log-Y toggles, quick presets, and non-overlapping spectral panels.",
            width_mm=170.0,
            st=st,
            max_height_mm=112.0,
        )
    )
    story.append(PageBreak())
    story.append(
        _figure_block(
            FIG / "cli_screenshot.png",
            "Figure 5: Live PowerShell CLI output showing exact whiteboard Stokes/anti-Stokes "
            "verification at 500 nm, band metrics, thermal I_AS/I_S ratio, and metric source.",
            width_mm=168.0,
            st=st,
            max_height_mm=110.0,
        )
    )

    # 5. Parametric Results & Combined Sweeps
    story.append(Paragraph("5. Parametric Simulation Results &amp; Combined Sweeps", st["h1"]))
    story.append(Paragraph("5.1 Layer-Count Sweep (1-10 Layers, Pristine, 532 nm)", st["h2"]))
    layer_rows = []
    for n in range(1, 11):
        m = simulate_raman(RamanInputs(layers=n, laser_nm=532.0)).metrics
        layer_rows.append(
            [
                f"{n}L",
                _fmt_opt(m.omega_g_cm1, ".2f"),
                _fmt_opt(m.fwhm_g_cm1, ".2f"),
                _fmt_opt(m.omega_2d_cm1, ".1f"),
                _fmt_opt(m.fwhm_2d_cm1, ".1f"),
                _fmt_opt(m.i_2d_i_g, ".2f"),
                _fmt_opt(m.delta_lambda_g_nm, ".2f"),
                _fmt_opt(m.delta_lambda_2d_nm, ".2f"),
            ]
        )
    story.append(
        KeepTogether(
            [
                _styled_table(
                    [
                        "Layers",
                        "w_G (cm^-1)",
                        "FWHM_G",
                        "w_2D (cm^-1)",
                        "FWHM_2D",
                        "I_2D/I_G",
                        "dLam_G (nm)",
                        "dLam_2D (nm)",
                    ],
                    layer_rows,
                    [16 * mm, 23 * mm, 19 * mm, 24 * mm, 20 * mm, 19 * mm, 25 * mm, 26 * mm],
                    st,
                ),
                Paragraph(
                    "Table 3: Noise-free model metrics for pristine Bernal graphene (1L-10L, "
                    "532 nm). FWHM_2D rises monotonically from 26.0 cm^-1 (1L) to 67.2 cm^-1 (10L).",
                    st["caption"],
                ),
            ]
        )
    )
    story.append(PageBreak())
    story.append(
        _figure_block(
            FIG / "fig2_layer_evolution.png",
            "Figure 6: Evolution of pristine Bernal graphene spectra (1L-10L, 532 nm), showing "
            "2D splitting/blueshift, monotonic FWHM_2D growth, I_2D/I_G drop, and G redshift.",
            width_mm=168.0,
            st=st,
            max_height_mm=104.0,
        )
    )

    # 5.2 Vacancy sweep
    story.append(Paragraph("5.2 Vacancy Sweep &amp; Band Detectability (1L, 532 nm)", st["h2"]))
    vac_rows = []
    for vp in (0.0, 0.05, 0.25, 1.0, 3.0, 10.0):
        m = simulate_raman(RamanInputs(layers=1, vacancy_pct=vp, laser_nm=532.0)).metrics
        ld_s = "inf" if math.isinf(m.l_d_nm) else f"{m.l_d_nm:.2f}"
        vac_rows.append(
            [
                f"{vp:.2f}%",
                ld_s,
                m.stage.replace(" (Low-disorder)", " (Low)").replace(" (High-disorder)", " (High)"),
                _fmt_opt(m.i_d_i_g, ".2f"),
                _fmt_opt(m.i_d_i_dp, ".2f"),
                _fmt_opt(m.omega_g_cm1, ".1f"),
                _fmt_opt(m.omega_2d_cm1, ".1f"),
                _fmt_opt(m.i_2d_i_g, ".2f"),
            ]
        )
    story.append(
        KeepTogether(
            [
                _styled_table(
                    ["Vacancy", "L_D (nm)", "Regime", "I_D/I_G", "I_D/I_D'", "w_G", "w_2D", "I_2D/I_G"],
                    vac_rows,
                    [16 * mm, 15 * mm, 33 * mm, 21 * mm, 21 * mm, 16 * mm, 28 * mm, 22 * mm],
                    st,
                    left_cols={2},
                ),
                Paragraph(
                    "Table 4: Vacancy concentration sweep (1L, 532 nm). At 10.0% vacancy, the "
                    "heavily damped 2D band falls below the 2% threshold and reports 'not detectable'.",
                    st["caption"],
                ),
            ]
        )
    )
    story.append(
        _figure_block(
            FIG / "fig3_vacancy_lucchese.png",
            "Figure 7: Vacancy-induced spectral evolution (left) and Lucchese turnover with "
            "Cancado E_L^-4 scaling on C_A and constant C_S in Stage 2 (right).",
            width_mm=168.0,
            st=st,
            max_height_mm=72.0,
        )
    )

    # 5.3 Vacancy vs Large Impurity
    story.append(Paragraph("5.3 Vacancy vs. Large Impurity &amp; Footprint Sensitivity", st["h2"]))
    cmp_cases = [
        ("Pristine 1L", 0.0, 0.0),
        ("0.25% Vacancy", 0.25, 0.0),
        ("0.25% Large Impurity", 0.0, 0.25),
        ("Mixed (0.25% + 0.25%)", 0.25, 0.25),
        ("3.00% Vacancy", 3.0, 0.0),
        ("3.00% Large Impurity", 0.0, 3.0),
    ]
    cmp_rows = []
    for label, vp, ip in cmp_cases:
        m = simulate_raman(RamanInputs(layers=1, vacancy_pct=vp, impurity_pct=ip)).metrics
        cmp_rows.append(
            [
                label,
                _fmt_opt(m.i_d_i_g, ".2f"),
                _fmt_opt(m.i_dp_i_g, ".2f"),
                _fmt_opt(m.i_d_i_dp, ".2f"),
                _fmt_opt(m.omega_g_cm1, ".1f"),
                _fmt_opt(m.fwhm_g_cm1, ".1f"),
                _fmt_opt(m.i_2d_i_g, ".2f"),
            ]
        )
    story.append(
        KeepTogether(
            [
                _styled_table(
                    ["Case (1L, 532 nm)", "I_D/I_G", "I_D'/I_G", "I_D/I_D'", "w_G", "FWHM_G", "I_2D/I_G"],
                    cmp_rows,
                    [44 * mm, 19 * mm, 19 * mm, 25 * mm, 21 * mm, 22 * mm, 22 * mm],
                    st,
                    left_cols={0},
                ),
                Paragraph(
                    "Table 5: Spectroscopic contrast between vacancy, large-impurity (m_imp = 4), "
                    "and mixed defects in monolayer graphene at 532 nm.",
                    st["caption"],
                ),
            ]
        )
    )
    story.append(
        _figure_block(
            FIG / "fig4_vacancy_vs_impurity.png",
            "Figure 8: D/G/D' contrast at 0.25% loading (left), opposing G-band shift "
            "trajectories (center), and impurity definition sensitivity m_imp = 4 vs. m_imp = 1 (right).",
            width_mm=170.0,
            st=st,
            max_height_mm=66.0,
        )
    )

    # 5.4 Combined sweeps (Layers x Vacancy x Impurity)
    comb_cases = [
        (1, 0.0, 0.0),
        (1, 0.25, 0.25),
        (1, 3.0, 1.0),
        (2, 0.25, 0.25),
        (2, 3.0, 1.0),
        (5, 0.25, 0.25),
        (5, 3.0, 1.0),
        (10, 0.25, 0.25),
        (10, 3.0, 1.0),
    ]
    comb_rows = []
    for lay, vp, ip in comb_cases:
        m = simulate_raman(RamanInputs(layers=lay, vacancy_pct=vp, impurity_pct=ip)).metrics
        comb_rows.append(
            [
                f"{lay}L",
                f"{vp:.2f}%",
                f"{ip:.2f}%",
                _fmt_opt(m.omega_g_cm1, ".1f"),
                _fmt_opt(m.omega_2d_cm1, ".1f"),
                _fmt_opt(m.i_d_i_g, ".2f"),
                _fmt_opt(m.i_2d_i_g, ".2f"),
            ]
        )
    story.append(
        KeepTogether(
            [
                Paragraph("5.4 Combined Sweeps: Layers (1-10) x Vacancy x Large Impurity", st["h2"]),
                _styled_table(
                    ["Layers", "Vacancy", "Impurity", "w_G (cm^-1)", "w_2D (cm^-1)", "I_D/I_G", "I_2D/I_G"],
                    comb_rows,
                    [18 * mm, 21 * mm, 21 * mm, 26 * mm, 34 * mm, 26 * mm, 26 * mm],
                    st,
                ),
                Paragraph(
                    "Table 6: Combined 3-factor sweep (layers x vacancy x large impurity, 532 nm). "
                    "Under the layer-independent defect assumption, I_D/I_G is invariant across N "
                    "while w_G, w_2D, and I_2D/I_G vary jointly with layer count and disorder.",
                    st["caption"],
                ),
            ]
        )
    )
    story.append(PageBreak())
    story.append(
        _figure_block(
            FIG / "fig5_combined_heatmaps.png",
            "Figure 9: Combined 2D heatmaps across Layers (1-10) x Vacancy (0-10%) at fixed "
            "0.25% large impurity (532 nm). Gray regions denote undetectable 2D peaks.",
            width_mm=168.0,
            st=st,
            max_height_mm=104.0,
        )
    )
    story.append(
        _figure_block(
            FIG / "fig6_vac_imp_heatmaps.png",
            "Figure 10: Combined Vacancy (0-10%) x Large Impurity (0-10%) heatmaps for 1L "
            "graphene at 532 nm, showing opposing G shifts and the undetectable 2D region (gray).",
            width_mm=168.0,
            st=st,
            max_height_mm=104.0,
        )
    )

    # 5.5 Laser dispersion
    story.append(PageBreak())
    story.append(Paragraph("5.5 Laser Wavelength Dispersion (500 - 632.8 nm)", st["h2"]))
    laser_rows = []
    for lam in SUPPORTED_LASERS_NM:
        m = simulate_raman(RamanInputs(layers=1, vacancy_pct=0.2, laser_nm=lam)).metrics
        laser_rows.append(
            [
                f"{lam:.1f} nm",
                f"{laser_energy_ev(lam):.3f} eV",
                _fmt_opt(m.omega_d_cm1, ".1f"),
                _fmt_opt(m.omega_g_cm1, ".1f"),
                _fmt_opt(m.omega_2d_cm1, ".1f"),
                _fmt_opt(m.i_d_i_g, ".2f"),
                _fmt_opt(m.delta_lambda_2d_nm, ".2f", " nm"),
            ]
        )
    story.append(
        KeepTogether(
            [
                _styled_table(
                    ["Laser", "E_L", "w_D (cm^-1)", "w_G (cm^-1)", "w_2D (cm^-1)", "I_D/I_G", "dLam_2D"],
                    laser_rows,
                    [23 * mm, 23 * mm, 25 * mm, 25 * mm, 26 * mm, 22 * mm, 28 * mm],
                    st,
                ),
                Paragraph(
                    "Table 7: Laser-energy dispersion of D and 2D bands, G-band invariance, "
                    "and Cancado E_L^-4 Stage-1 intensity scaling (1L, 0.20% vacancy).",
                    st["caption"],
                ),
            ]
        )
    )
    story.append(
        _figure_block(
            FIG / "fig7_laser_dispersion.png",
            "Figure 11: Laser-dependent dispersion in Raman shift (left) and the same spectra "
            "plotted on the spectrometer Stokes wavelength shift axis Delta_lambda (right).",
            width_mm=168.0,
            st=st,
            max_height_mm=72.0,
        )
    )

    # 6. Automated Verification Suite
    story.append(Paragraph("6. Automated Verification Suite", st["h1"]))
    pytest_txt = PYTEST_OUT.read_text(encoding="utf-8").strip()
    story.append(
        Paragraph(
            "Thirty-six automated pytest checks verify exact Stokes and anti-Stokes optical "
            "conversions, Boltzmann thermal ratios, OD-6 Rayleigh filter suppression, "
            "pristine noisy non-detection of D and D', noisy template-projected I_D/I_D' "
            "accuracy within 5% of noise-free values across 0.25-3% vacancy and 0.005-0.05 "
            "noise, monotonic 1L-10L FWHM_2D growth, Lucchese Stage 1 -> Stage 2 turnover, "
            "constant C_S across lasers, detectability reporting, m_imp sensitivity, CLI/GUI "
            "plotting, signed CSV export, and 94-character source/test formatting:",
            st["body"],
        )
    )
    story.append(Preformatted(pytest_txt, st["code"], maxLineLength=94))

    # 7. Discussion & Model Limitations
    story.append(Paragraph("7. Discussion &amp; Model Limitations", st["h1"]))
    story.append(
        Paragraph(
            "It is important to separate <b>derived physical outcomes</b> from "
            "<b>hard-coded phenomenological trends</b>. The exact Stokes and anti-Stokes "
            "wavelength shifts, the Boltzmann thermal asymmetry I_AS/I_S(T), the need for an "
            "OD-6 Rayleigh notch filter to uncover bands 10^5 times weaker than elastic scatter, "
            "and the Stage 1 -> Stage 2 turnover location in vacancy percentage (emerging from "
            "the graphene carbon areal density n_C and Lucchese radii r_S, r_A) follow directly "
            "from physical equations. By contrast, the specific 2L-10L 2D sub-peak weights, "
            "the G-band vacancy softening vs. impurity stiffening curves, the 2D disorder "
            "damping rate, and the impurity cluster footprint m_imp = 4 are phenomenological "
            "assumptions chosen to reproduce literature trends rather than independent discoveries.",
            st["body"],
        )
    )
    limitations = [
        "<b>Layer-independent defect assumption:</b> Real multilayer graphene can exhibit "
        "non-uniform defect depth (e.g., top-layer-dominated ion irradiation) and interlayer "
        "screening of charged impurities; ramansim assumes uniform, layer-independent defects.",
        "<b>Stacking order:</b> The layer model assumes Bernal (AB) stacking across 1-10L; "
        "turbostratic or twisted bilayer graphene is not modeled.",
        "<b>Impurity chemistry &amp; footprint:</b> Real large impurities vary in charge "
        "transfer, bonding, and scattering cross-section. Table 2 shows that changing m_imp "
        "from 4 to 1 shifts the defect turnover by 4x in percentage.",
        "<b>Stage-2 saturation (C_S) &amp; amorphous limit:</b> Above ~2% defect loading "
        "(L_D &lt; 1.2 nm), graphene enters nanocrystalline/amorphous carbon where C_S is held "
        "constant (uncalibrated vs. E_L) and exact lineshapes depend on synthesis history.",
        "<b>Temperature &amp; substrate effects:</b> Temperature T enters only the "
        "anti-Stokes/Stokes Boltzmann ratio; anharmonic phonon redshift with T, silicon "
        "substrate peaks (520/960 cm^-1), and laser heating are omitted.",
    ]
    for item in limitations:
        story.append(Paragraph(f"&bull; {item}", st["bullet"]))

    # 8. Conclusion
    story.append(Paragraph("8. Conclusion", st["h1"]))
    story.append(
        Paragraph(
            "We implemented and verified <b>ramansim</b>, a modular Python simulator of "
            "graphene Raman spectroscopy covering 1-10 Bernal layers, 0-10% vacancy defects, "
            "and 0-10% large-impurity defects across 500-632.8 nm excitation. The simulator "
            "reproduces the full whiteboard optical chain — including elastic Rayleigh scatter, "
            "OD-6 notch filtering, signed wavelength shifts Delta_lambda for both Stokes and "
            "anti-Stokes bands, combined 3-factor parameter sweeps, and explicit detectability "
            "limits — backed by 36 passing automated tests and live CLI/GUI interfaces.",
            st["body"],
        )
    )

    # 9. References
    story.append(Paragraph("9. References", st["h1"]))
    for idx, (ref_html, url) in enumerate(REFERENCES, 1):
        linked = f"[{idx}] {ref_html} <a href='{url}' color='{LINK_COLOR}'>[Link]</a>"
        story.append(Paragraph(linked, st["ref"]))

    # Appendix A: Complete Source Code
    story.append(PageBreak())
    story.append(Paragraph("Appendix A: Complete Simulator Source Code (ramansim)", st["h1"]))
    story.append(
        Paragraph(
            "Every module below adheres to a 94-character maximum line width so code can "
            "be copied cleanly without wrapped lines.",
            st["body"],
        )
    )
    pkg_dir = ASSIGNMENT_DIR / "ramansim"
    for fname in (
        "__init__.py",
        "__main__.py",
        "optics.py",
        "layers.py",
        "defects.py",
        "spectrum.py",
        "plot.py",
        "cli.py",
        "gui.py",
    ):
        fpath = pkg_dir / fname
        story.append(Paragraph(f"ramansim/{fname}", st["h2"]))
        story.append(Preformatted(fpath.read_text(encoding="utf-8"), st["code"]))

    # Appendix B: Automated Test Suite
    story.append(PageBreak())
    story.append(Paragraph("Appendix B: Automated Test Suite (tests/test_ramansim.py)", st["h1"]))
    test_file = ASSIGNMENT_DIR / "tests" / "test_ramansim.py"
    story.append(Preformatted(test_file.read_text(encoding="utf-8"), st["code"]))

    doc.build(story, onFirstPage=_on_page, onLaterPages=_on_page)

    writer = PdfWriter()
    for pdf_in in (COVER_PDF, BODY_PDF):
        reader = PdfReader(str(pdf_in))
        for page in reader.pages:
            writer.add_page(page)
    with FINAL_PDF.open("wb") as out_fh:
        writer.write(out_fh)
    BODY_PDF.unlink(missing_ok=True)
    print(f"Built final PDF report ({len(writer.pages)} pages): {FINAL_PDF}")


if __name__ == "__main__":
    build_report()
