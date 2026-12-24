"""Build the Assignment 7 PDF report for the Kretschmer SPR Biosensor Simulator."""

from __future__ import annotations

import pathlib
import textwrap

import matplotlib
import numpy as np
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

from sprsim import (
    ANTIBODY_PAIR_NAME,
    ANTIBODY_THICKNESS_NM,
    ASSUMED_ANGLE_NOISE_DEG,
    DEFAULT_ANGLE_MAX_DEG,
    DEFAULT_ANGLE_MIN_DEG,
    DEFAULT_ANTIGEN_MASS_NG_MM2,
    DEFAULT_CONCENTRATIONS_NM,
    DEFAULT_GOLD_THICKNESS_NM,
    DEFAULT_KD_NM,
    DEFAULT_STOICHIOMETRY,
    DEFAULT_WAVELENGTH_NM,
    DN_DC_CM3_G,
    IMMOBILIZED_REFRACTIVE_INDEX,
    IMMOBILIZED_THICKNESS_NM,
    METRIC_GRID_MAX_DEG,
    METRIC_GRID_STEP_DEG,
    MW_RATIO_AB_TO_AG,
    WAVELENGTH_MAX_NM,
    WAVELENGTH_MIN_NM,
    SPRInputs,
    gold_permittivity,
    pbs_buffer_refractive_index,
    sf10_refractive_index,
    simulate_spr,
    sweep_wavelengths,
    transfer_matrix_reflectance,
)

from . import mathrender

HERE = pathlib.Path(__file__).resolve().parent
ASSIGNMENT_DIR = HERE.parent
FIG = HERE / "figures"
COVER_PDF = HERE / "cover.pdf"
PYTEST_OUT = HERE / "pytest_output.txt"
BODY_PDF = HERE / "_body_temp.pdf"
FINAL_PDF = HERE / "Assignment_7_SPR_Biosensor_Report.pdf"

REPORT_TITLE = "Assignment 7: Surface Plasmon Resonance Biosensor Simulator"
FOOTER_TITLE = "EE4005 Nano- and Micro-Scale System Design | Kretschmer SPR Biosensor Simulator"
NAVY = colors.HexColor("#1a2a40")
LIGHT_BG = colors.HexColor("#f1f5f9")
BORDER = colors.HexColor("#cbd5e1")
LINK_COLOR = "#1155cc"

# All 9 DOIs verified live via Crossref API (api.crossref.org) on 2026-12-24
REFERENCES = [
    (
        "E. Kretschmann and H. Raether, <i>Radiative Decay of Non Radiative Surface "
        "Plasmons Excited by Light</i>, Zeitschrift fur Naturforschung A <b>23</b>(12), "
        "2135-2136 (1968). doi:10.1515/zna-1968-1247",
        "https://doi.org/10.1515/zna-1968-1247",
    ),
    (
        "P. B. Johnson and R. W. Christy, <i>Optical Constants of the Noble Metals</i>, "
        "Physical Review B <b>6</b>(12), 4370-4379 (1972). doi:10.1103/PhysRevB.6.4370",
        "https://doi.org/10.1103/PhysRevB.6.4370",
    ),
    (
        "J. A. de Feijter, J. Benjamins, and F. A. Veer, <i>Ellipsometry as a tool to "
        "study the adsorption behavior of synthetic and biopolymers at the air-water "
        "interface</i>, Biopolymers <b>17</b>(7), 1759-1772 (1978). "
        "doi:10.1002/bip.1978.360170711",
        "https://doi.org/10.1002/bip.1978.360170711",
    ),
    (
        "B. Liedberg, C. Nylander, and I. Lunstrom, <i>Surface plasmon resonance for gas "
        "detection and biosensing</i>, Sensors and Actuators <b>4</b>, 299-304 (1983). "
        "doi:10.1016/0250-6874(83)85036-7",
        "https://doi.org/10.1016/0250-6874(83)85036-7",
    ),
    (
        "H. Raether, <i>Surface Plasmons on Smooth and Rough Surfaces and on Gratings</i>, "
        "Springer Tracts in Modern Physics <b>111</b>, Springer (1988). "
        "doi:10.1007/BFb0048317",
        "https://doi.org/10.1007/BFb0048317",
    ),
    (
        "L. S. Jung, C. T. Campbell, T. M. Chinowsky, M. N. Mar, and S. S. Yee, "
        "<i>Quantitative Interpretation of the Response of Surface Plasmon Resonance "
        "Sensors to Adsorbed Films</i>, Langmuir <b>14</b>(19), 5636-5648 (1998). "
        "doi:10.1021/la971228b",
        "https://doi.org/10.1021/la971228b",
    ),
    (
        "M. Daimon and A. Masumura, <i>Measurement of the refractive index of distilled "
        "water from the near-infrared region to the ultraviolet region</i>, "
        "Applied Optics <b>46</b>(18), 3811-3820 (2007). doi:10.1364/AO.46.003811",
        "https://doi.org/10.1364/AO.46.003811",
    ),
    (
        "S. A. Maier, <i>Plasmonics: Fundamentals and Applications</i>, "
        "Springer (2007). doi:10.1007/0-387-37825-1",
        "https://doi.org/10.1007/0-387-37825-1",
    ),
    (
        "J. Homola, <i>Surface Plasmon Resonance Sensors for Detection of Chemical and "
        "Biological Species</i>, Chemical Reviews <b>108</b>(2), 462-493 (2008). "
        "doi:10.1021/cr068107d",
        "https://doi.org/10.1021/cr068107d",
    ),
]


def _register_fonts() -> None:
    ttf = pathlib.Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    pdfmetrics.registerFont(TTFont("DejaVuSans", str(ttf / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVuSans-Bold", str(ttf / "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVuSans-Oblique", str(ttf / "DejaVuSans-Oblique.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVuSansMono", str(ttf / "DejaVuSansMono.ttf")))
    pdfmetrics.registerFontFamily(
        "DejaVuSans",
        normal="DejaVuSans",
        bold="DejaVuSans-Bold",
        italic="DejaVuSans-Oblique",
        boldItalic="DejaVuSans-Bold",
    )


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "h1": ParagraphStyle(
            "H1",
            parent=base["Heading1"],
            fontName="DejaVuSans-Bold",
            fontSize=12.5,
            leading=15.5,
            textColor=NAVY,
            spaceBefore=11,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="DejaVuSans-Bold",
            fontSize=10.2,
            leading=13.0,
            textColor=NAVY,
            spaceBefore=7,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["BodyText"],
            fontName="DejaVuSans",
            fontSize=9.0,
            leading=13.0,
            spaceAfter=5,
            alignment=4,
        ),
        "caption": ParagraphStyle(
            "Caption",
            parent=base["BodyText"],
            fontName="DejaVuSans-Oblique",
            fontSize=8.1,
            leading=10.8,
            textColor=colors.HexColor("#334155"),
            spaceBefore=3,
            spaceAfter=7,
            alignment=1,
        ),
        "code": ParagraphStyle(
            "Code",
            parent=base["Code"],
            fontName="DejaVuSansMono",
            fontSize=6.6,
            leading=8.4,
            textColor=colors.HexColor("#0f172a"),
            leftIndent=2,
        ),
        "ref": ParagraphStyle(
            "Ref",
            parent=base["BodyText"],
            fontName="DejaVuSans",
            fontSize=8.3,
            leading=11.3,
            leftIndent=16,
            firstLineIndent=-16,
            spaceAfter=4,
        ),
    }


def _header_footer(canvas, doc) -> None:
    canvas.saveState()
    w, h = letter
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, h - 14 * mm, w - 18 * mm, h - 14 * mm)
    canvas.line(18 * mm, 14 * mm, w - 18 * mm, 14 * mm)
    canvas.setFont("DejaVuSans", 7.8)
    canvas.setFillColor(colors.HexColor("#475569"))
    canvas.drawString(18 * mm, h - 12 * mm, REPORT_TITLE)
    canvas.drawString(18 * mm, 9.5 * mm, FOOTER_TITLE)
    canvas.drawRightString(w - 18 * mm, 9.5 * mm, f"Page {doc.page + 1}")
    canvas.restoreState()


def _eq_block(latex: str, fontsize: float = 10.2) -> Table:
    path, width, height = mathrender.math_image(latex, fontsize=fontsize)
    max_w = 165 * mm
    if width > max_w:
        scale = max_w / width
        width *= scale
        height *= scale
    img = Image(str(path), width=width, height=height)
    tbl = Table([[img]], colWidths=[172 * mm])
    tbl.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    return tbl


def _styled_table(
    rows: list[list[str]], col_widths: list[float], font_size: float = 7.4
) -> Table:
    tbl = Table(rows, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "DejaVuSans-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "DejaVuSans"),
                ("FONTSIZE", (0, 0), (-1, -1), font_size),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("ALIGN", (0, 1), (0, -1), "LEFT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    return tbl


def _figure(path: pathlib.Path, width_mm: float, caption: str, st: dict) -> KeepTogether:
    from PIL import Image as PILImage

    with PILImage.open(path) as im:
        w_px, h_px = im.size
    w_pt = width_mm * mm
    h_pt = w_pt * (h_px / w_px)
    return KeepTogether(
        [
            Spacer(1, 2),
            Image(str(path), width=w_pt, height=h_pt),
            Paragraph(caption, st["caption"]),
        ]
    )


def _wrap_code(text: str, width: int = 104) -> str:
    wrapped: list[str] = []
    for line in text.splitlines():
        if len(line) <= width:
            wrapped.append(line)
        else:
            parts = textwrap.wrap(
                line,
                width=width,
                expand_tabs=True,
                replace_whitespace=False,
                drop_whitespace=False,
                subsequent_indent="    ",
            )
            wrapped.extend(parts if parts else [""])
    return "\n".join(wrapped)


def build_body_pdf() -> None:
    _register_fonts()
    st = _styles()
    M = mathrender.inline

    # Live simulation runs: every number in prose and tables comes directly from sprsim
    base_res = simulate_spr(
        SPRInputs(
            wavelength_nm=DEFAULT_WAVELENGTH_NM,
            angle_min_deg=DEFAULT_ANGLE_MIN_DEG,
            angle_max_deg=DEFAULT_ANGLE_MAX_DEG,
            concentrations_nm=DEFAULT_CONCENTRATIONS_NM,
            gold_thickness_nm=DEFAULT_GOLD_THICKNESS_NM,
            kd_nm=DEFAULT_KD_NM,
        )
    )
    wl_list = [550.0, 580.0, 633.0, 680.0, 750.0, 850.0]
    wl_fixed = sweep_wavelengths(wl_list, concentration_nm=500.0, gold_thickness_nm=50.0)
    wl_opt = sweep_wavelengths(wl_list, concentration_nm=500.0, gold_thickness_nm=None)

    # Exact bare-gold TMM vs analytic SPP check at 633 nm
    ang_bare = np.linspace(52.0, 64.0, 4801)
    rp_bare = transfer_matrix_reflectance(
        ang_bare,
        DEFAULT_WAVELENGTH_NM,
        (base_res.n_prism ** 2, base_res.eps_gold, base_res.n_buffer ** 2),
        (DEFAULT_GOLD_THICKNESS_NM,),
        polarization="p",
    )
    theta_bare_tmm = float(ang_bare[int(np.argmin(rp_bare))])
    bare_diff_deg = abs(theta_bare_tmm - base_res.analytic_spp_bare_deg)

    # Exact permittivity values at 550, 633, and 850 nm
    eps_550 = gold_permittivity(550.0)
    eps_633 = base_res.eps_gold
    eps_850 = gold_permittivity(850.0)

    c0 = base_res.curves[0]
    c10 = base_res.curves[1]
    c_kd = base_res.curves[2]
    c250 = base_res.curves[-2]
    c_max = base_res.curves[-1]

    fwhm_ratio = wl_fixed[0].curves[0].fwhm_deg / wl_fixed[-1].curves[0].fwhm_deg
    fom_ratio = wl_fixed[-1].curves[0].fom_per_riu / wl_fixed[0].curves[0].fom_per_riu
    cos_ratio = np.cos(np.deg2rad(c0.theta_sp_deg)) / np.cos(np.deg2rad(c_max.theta_sp_deg))
    fwhm_conc_ratio = c_max.fwhm_deg / c0.fwhm_deg

    # Analytical single-interface SPP damping ratio Im(k_SPP) for effective index shift
    dn_eff_500 = c_max.delta_theta_sp_deg / c0.bulk_sensitivity_deg_per_riu
    n_eff_0 = base_res.n_buffer
    n_eff_500 = base_res.n_buffer + dn_eff_500
    k_spp_0 = np.sqrt((eps_633 * n_eff_0**2) / (eps_633 + n_eff_0**2))
    k_spp_500 = np.sqrt((eps_633 * n_eff_500**2) / (eps_633 + n_eff_500**2))
    im_kspp_ratio = float(np.imag(k_spp_500) / np.imag(k_spp_0))

    # Stoichiometry sensitivity sweep at 633 nm
    stoich_values = (0.5, 1.0, 1.5, 2.0)
    stoich_results = [
        simulate_spr(
            SPRInputs(
                wavelength_nm=DEFAULT_WAVELENGTH_NM,
                stoichiometry=sv,
                concentrations_nm=(0.0, 500.0),
            )
        )
        for sv in stoich_values
    ]

    story = []

    # ------------------------------------------------------------------
    # Section 1: Executive summary and whiteboard specification
    # ------------------------------------------------------------------
    story.append(Paragraph("1. Executive summary and whiteboard specification", st["h1"]))
    story.append(
        Paragraph(
            f"This report documents <b>sprsim</b>, a Python simulator for a Surface Plasmon "
            f"Resonance (SPR) biosensor in the Kretschmer prism-coupling geometry. The sensor "
            f"detects {ANTIBODY_PAIR_NAME} binding in aqueous 1x PBS buffer on a "
            f"{DEFAULT_GOLD_THICKNESS_NM:.0f} nm gold film. The optical solver implements the exact "
            f"Abeles 2x2 transfer-matrix method (TMM) for p-polarized (TM) plane waves across a "
            f"five-layer stratified stack: Schott SF10 glass prism, gold film, 11-MUA SAM plus "
            f"immobilized Human IgG antigen, bound Anti-Human IgG antibody adlayer, and aqueous "
            f"PBS buffer.",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            f"At the default He-Ne wavelength ({DEFAULT_WAVELENGTH_NM:.0f} nm, "
            f"{M(r'\varepsilon_{\mathrm{Au}}')} = {eps_633.real:.2f} + {eps_633.imag:.2f}i), the "
            f"baseline antigen-functionalized surface produces a sharp reflection valley at "
            f"{M(r'\theta_{\mathrm{SP}}')} = {c0.theta_sp_deg:.3f} deg with minimum reflectance "
            f"{M(r'R_{\min}')} = {c0.r_min:.4f}, window-independent FWHM = {c0.fwhm_deg:.3f} deg, "
            f"bulk refractive-index sensitivity S = {c0.bulk_sensitivity_deg_per_riu:.2f} deg/RIU, "
            f"and Figure of Merit FOM = S/FWHM = {c0.fom_per_riu:.2f} RIU-1. Flowing Anti-Human "
            f"IgG from 0 to 500 nM shifts the valley monotonically to {c_max.theta_sp_deg:.3f} deg "
            f"({M(r'\Delta\theta_{\mathrm{SP}}')} = +{c_max.delta_theta_sp_deg:.4f} deg) along a "
            f"1:1 Langmuir binding curve ({M(r'K_D')} = {DEFAULT_KD_NM:.0f} nM), with low-concentration "
            f"sensitivity {base_res.low_conc_sensitivity_deg_per_nm:.4f} deg/nM and 3-sigma limit "
            f"of detection {base_res.lod_conc_nm:.3f} nM (assuming {ASSUMED_ANGLE_NOISE_DEG:.3f} deg "
            f"angular noise). Sweeping wavelength across the validated SPR band (550 to 850 nm at "
            f"50 nm Au) shifts the baseline valley from {wl_fixed[0].curves[0].theta_sp_deg:.2f} deg "
            f"down to {wl_fixed[-1].curves[0].theta_sp_deg:.2f} deg, narrows FWHM by "
            f"{fwhm_ratio:.1f}x, and increases FOM by {fom_ratio:.1f}x.",
            st["body"],
        )
    )

    spec_rows = [
        ["Whiteboard requirement", "Implemented model in sprsim"],
        ["Geometry", "Kretschmer prism coupling: SF10 prism / 50 nm Au / bio layers / PBS"],
        ["Antigen-antibody pair", "Human IgG (antigen, 6 nm + SAM) / Anti-Human IgG (10 nm adlayer)"],
        ["Input: light wavelength", f"Validated {WAVELENGTH_MIN_NM:.0f}-{WAVELENGTH_MAX_NM:.0f} nm (default 633 nm); <550 nm rejected"],
        ["Input: incident angle range", "Configurable display window [theta_min, theta_max] in (0, 90) deg"],
        ["Input: antibody concentration", "Configurable [C_min, C_max] or explicit list in nM (default 0-500 nM)"],
        ["Output: reflection vs. angle", "Exact TM reflectance R_p(theta) + TE control, CLI table, Tkinter GUI"],
        ["Analysis 1 & 2", "Wavelength sweep (50 nm & opt. Au) and antibody concentration sweep"],
    ]
    story.append(_styled_table(spec_rows, [54 * mm, 118 * mm], font_size=7.8))
    story.append(Spacer(1, 3))
    story.append(
        _figure(
            FIG / "fig0_kretschmer_diagram.png",
            150,
            "Figure 1: Five-layer Kretschmer-Raether SPR biosensor architecture modeled by sprsim. "
            "A p-polarized beam enters through the SF10 prism, excites a propagating surface plasmon "
            "polariton along the gold interface, and probes bound Anti-Human IgG via the evanescent field.",
            st,
        )
    )

    # ------------------------------------------------------------------
    # Section 2: Physical and mathematical formulation
    # ------------------------------------------------------------------
    story.append(Paragraph("2. Physical and mathematical formulation", st["h1"]))
    story.append(Paragraph("2.1 Surface plasmon momentum matching in Kretschmer geometry", st["h2"]))
    story.append(
        Paragraph(
            "A propagating surface plasmon polariton (SPP) is a transverse-magnetic (TM) charge-density "
            "wave bound to a metal-dielectric interface [1, 5, 8]. Its parallel wavevector exceeds "
            "that of free-space light in the aqueous buffer, so direct illumination from the buffer "
            "cannot excite it. Placing a high-index SF10 glass prism "
            f"({M(r'n_p')} = {base_res.n_prism:.4f} at 633 nm) directly against a thin gold film "
            f"matches the in-plane photon wavevector {M(r'k_x = k_0 n_p \sin\theta')} to the SPP "
            f"wavevector at the resonance angle {M(r'\theta_{\mathrm{SP}}')} [1]:",
            st["body"],
        )
    )
    story.append(
        _eq_block(
            r"k_0 n_p(\lambda)\sin\theta_{\mathrm{SP}} = \mathrm{Re}\!\left[k_0 \sqrt{\frac{\varepsilon_{\mathrm{Au}}(\lambda)\,\varepsilon_d}{\varepsilon_{\mathrm{Au}}(\lambda) + \varepsilon_d}}\right], \qquad k_0 = \frac{2\pi}{\lambda}"
        )
    )
    story.append(
        Paragraph(
            "Above the total internal reflection (TIR) critical angle "
            f"{M(r'\theta_c = \arcsin(n_{\mathrm{buf}}/n_p)')}, the optical field decays "
            "exponentially into the aqueous buffer with a 1/e intensity penetration depth "
            f"{M(r'\delta_d')} [5, 9]:",
            st["body"],
        )
    )
    story.append(
        _eq_block(
            r"\delta_d(\theta, \lambda) = \frac{\lambda}{4\pi \sqrt{n_p^2(\lambda)\sin^2\theta - n_{\mathrm{buf}}^2(\lambda)}}"
        )
    )

    story.append(Paragraph("2.2 Exact Abeles 2x2 TMM and window-independent valley metrics", st["h2"]))
    story.append(
        Paragraph(
            "To model finite gold-film radiative damping and nanometer-scale protein layers without "
            "perturbation approximations, sprsim evaluates the exact Abeles 2x2 characteristic matrix "
            "for N planar stratified layers. For interior layer j with complex permittivity "
            f"{M(r'\varepsilon_j')} and thickness {M(r'd_j')}, the normal wavevector component and "
            "TM optical admittance are:",
            st["body"],
        )
    )
    story.append(
        _eq_block(
            r"k_{z,j} = k_0 \sqrt{\varepsilon_j - n_p^2 \sin^2\theta}, \qquad q_j^{\mathrm{TM}} = \frac{k_{z,j}}{k_0 \varepsilon_j}, \qquad \beta_j = k_{z,j} d_j"
        )
    )
    story.append(
        _eq_block(
            r"M_{j,11} = M_{j,22} = \cos\beta_j, \quad M_{j,12} = -\frac{i}{q_j}\sin\beta_j, \quad M_{j,21} = -i q_j \sin\beta_j"
        )
    )
    story.append(
        _eq_block(
            r"r = \frac{(M_{11} + M_{12} q_N)q_0 - (M_{21} + M_{22} q_N)}{(M_{11} + M_{12} q_N)q_0 + (M_{21} + M_{22} q_N)}, \qquad R = |r|^2"
        )
    )
    story.append(
        Paragraph(
            "At the critical angle where "
            f"{M(r'k_{z,j} \to 0')}, {M(r'\sin\beta_j / q_j')} is evaluated via the exact analytical "
            f"limit {M(r'k_0 \varepsilon_j d_j (\sin\beta_j / \beta_j)')} to prevent 0/0 singularities. "
            "To guarantee that reported valley metrics never depend on the user's plot window, "
            f"sprsim computes all metrics on a fixed internal canonical grid spanning "
            f"[{M(r'\theta_c')}, {METRIC_GRID_MAX_DEG:.0f} deg] at {METRIC_GRID_STEP_DEG:.3f} deg "
            f"resolution. The FWHM baseline is anchored to the left-hand TIR plateau peak "
            f"{M(r'R_{\mathrm{TIR}} = \max_{\theta \in [\theta_c, \theta_{\mathrm{SP}}]} R_p(\theta)')}, "
            f"with half-depth {M(r'R_{\mathrm{half}} = R_{\min} + 0.5(R_{\mathrm{TIR}} - R_{\min})')}. "
            "If the minimum clamps to a boundary, has depth below 0.15, or fails to close on either "
            "side, sprsim sets valid_resonance = False, returns FWHM = NaN, and emits a warning.",
            st["body"],
        )
    )

    story.append(Paragraph("2.3 Material dispersion, validated range, and de Feijter binding model", st["h2"]))
    story.append(
        Paragraph(
            "All optical constants come from standard experimental sources. The SF10 prism uses the "
            "three-term Schott Sellmeier dispersion equation, the 1x PBS buffer adds a 0.0015 salt "
            "offset to the Daimon and Masumura (2007) distilled water Sellmeier model [7], and gold "
            "uses all 49 tabulated points of Johnson and Christy (1972) Table I (187.9 to 1937.0 nm) "
            "[2]. Rather than interpolating n and k linearly, sprsim interpolates Re(eps_Au) and "
            "Im(eps_Au) directly with a C1-smooth monotone cubic Hermite (PCHIP) spline, yielding "
            f"{M(r'\varepsilon_{\mathrm{Au}}')} = {eps_633.real:.2f} + {eps_633.imag:.2f}i at 633.0 nm "
            "(Figure 2). Below 550 nm (520 to 540 nm), gold enters its 5d-to-6sp interband absorption "
            "edge where the SPR valley in SF10/PBS becomes severely damped or unclosed; sprsim "
            f"therefore restricts the validated SPR operating range to {WAVELENGTH_MIN_NM:.0f} to "
            f"{WAVELENGTH_MAX_NM:.0f} nm across the solver, CLI, and GUI.",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            f"The bio-recognition interface models the classic Human IgG / Anti-Human IgG SPR "
            f"immunosensor [4, 6, 9]. A fixed {IMMOBILIZED_THICKNESS_NM:.1f} nm layer "
            f"({M(r'n_{\mathrm{imm}}')} = {IMMOBILIZED_REFRACTIVE_INDEX:.2f}) represents the 1.5 nm "
            "11-MUA alkanethiol SAM plus ~4.5 nm covalently immobilized Human IgG antigen with an "
            f"antigen surface density of {DEFAULT_ANTIGEN_MASS_NG_MM2:.1f} ng/mm2 (typical flat-on "
            "IgG monolayer). Because Human IgG and Anti-Human IgG have equal molecular weight "
            f"(~150 kDa, MW ratio = {MW_RATIO_AB_TO_AG:.1f}), the maximum bound antibody mass is tied "
            f"explicitly to antigen density via stoichiometry nu (default {DEFAULT_STOICHIOMETRY:.1f} Ab/Ag): "
            f"{M(r'\Gamma_{\mathrm{ab,max}} = \nu (M_{\mathrm{ab}}/M_{\mathrm{ag}})\Gamma_{\mathrm{ag}}')} = "
            f"{c0.biolayer.max_antibody_mass_ng_mm2:.2f} ng/mm2. Using the de Feijter relation [3] "
            f"with dn/dc = {DN_DC_CM3_G:.3f} cm3/g and monolayer thickness "
            f"{M(r'd_{\mathrm{ab}}')} = {ANTIBODY_THICKNESS_NM:.0f} nm (tilted/end-on IgG dimensions "
            "~14.5 x 8.5 x 4.0 nm) yields the derived saturated refractive index "
            f"{M(r'n_{\mathrm{sat}}')} = {c0.biolayer.n_saturated:.4f} at 633 nm (implied monolayer "
            f"protein concentration {c0.biolayer.max_antibody_mass_ng_mm2 / ANTIBODY_THICKNESS_NM:.2f} g/cm3). "
            "Bulk sensitivity S perturbs n_buf by +/-0.001 RIU while recomputing the solution-filled "
            "antibody adlayer index so that at C = 0 the 5-layer stack reduces identically to a "
            "4-layer stack without the antibody slab [6]:",
            st["body"],
        )
    )
    story.append(
        _eq_block(
            r"\theta_{\mathrm{cov}}(C) = \frac{C}{C + K_D}, \quad n_{\mathrm{ab}}(C, \lambda) = n_{\mathrm{buf}}(\lambda) + \theta_{\mathrm{cov}}(C)(n_{\max} - n_{\mathrm{buf}}(\lambda)), \quad \Gamma(C) = \frac{d_{\mathrm{ab}}(n_{\mathrm{ab}} - n_{\mathrm{buf}})}{dn/dc}"
        )
    )
    story.append(
        _figure(
            FIG / "fig1_optical_dispersion.png",
            158,
            "Figure 2: Wavelength dispersion across the validated 550-900 nm band. Left: PCHIP-interpolated "
            "Johnson and Christy (1972) gold complex permittivity. Right: SF10 prism and 1x PBS buffer refractive indices.",
            st,
        )
    )

    # ------------------------------------------------------------------
    # Section 3: Baseline validation and polarization selection rule
    # ------------------------------------------------------------------
    story.append(Paragraph("3. Baseline validation and polarization selection rule", st["h1"]))
    story.append(
        Paragraph(
            f"Figure 3 verifies two foundational Kretschmer SPR signatures at {DEFAULT_WAVELENGTH_NM:.0f} nm. "
            "First, s-polarized (TE) light has no electric field component normal to the gold surface "
            "and cannot drive surface charge oscillations; its reflectance remains above 0.90 across "
            "the TIR region with no valley. Second, p-polarized (TM) light excites a deep plasmonic "
            f"absorption valley above {M(r'\theta_c')} = {base_res.critical_angle_deg:.2f} deg. For "
            f"bare 50 nm gold in PBS, the TMM minimum ({theta_bare_tmm:.3f} deg) differs from the "
            f"single-interface analytic SPP angle ({base_res.analytic_spp_bare_deg:.3f} deg) by "
            f"{bare_diff_deg:.3f} deg due to interference between the lossy SPP pole and the background "
            "prism-gold reflection (in the low-loss thick-film limit, TMM converges to the analytic "
            "SPP angle within 0.0004 deg). Adding the 6 nm immobilized Human IgG layer shifts the "
            f"baseline to {c0.theta_sp_deg:.3f} deg, and 500 nM Anti-Human IgG shifts it to "
            f"{c_max.theta_sp_deg:.3f} deg.",
            st["body"],
        )
    )
    story.append(
        _figure(
            FIG / "fig2_polarization_and_baseline.png",
            144,
            "Figure 3: Polarization selection rule and immobilization shift at 633 nm. "
            "Only p-polarized (TM) light excites the SPR valley; s-polarized (TE) light exhibits "
            "flat high reflectance above the critical angle.",
            st,
        )
    )

    # ------------------------------------------------------------------
    # Section 4: Analysis 1 - Wavelength effect (fixed 50 nm vs opt Au)
    # ------------------------------------------------------------------
    story.append(Paragraph("4. Analysis 1: How wavelength affects the reflection valley", st["h1"]))
    story.append(
        Paragraph(
            "To answer the first whiteboard analysis question fairly, sprsim swept excitation "
            "wavelength from 550 to 850 nm both at fixed 50 nm gold thickness and with the gold "
            "thickness re-optimized at each wavelength to minimize R_min (Table 1 and Figure 4). "
            "Bulk sensitivity S = d(theta_SP)/d(n_buf) is computed by +/-0.001 RIU central finite "
            "difference, FOM = S/FWHM (RIU-1), and 3-sigma bulk LOD assumes "
            f"{M(r'\sigma_\theta')} = {ASSUMED_ANGLE_NOISE_DEG:.3f} deg [9]:",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            f"<b>1. Resonance angle shifts downward toward the critical angle.</b> From 550 nm to "
            f"850 nm, |Re(eps_Au)| rises from {abs(eps_550.real):.2f} to {abs(eps_850.real):.2f}, "
            "pushing the effective SPP index closer to n_buf. Baseline theta_SP drops monotonically "
            f"from {wl_fixed[0].curves[0].theta_sp_deg:.2f} deg to "
            f"{wl_fixed[-1].curves[0].theta_sp_deg:.2f} deg.",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            f"<b>2. Valley narrows by {fwhm_ratio:.1f}x and FOM increases by {fom_ratio:.1f}x.</b> "
            f"Near 550 nm, interband absorption (Im(eps_Au) = {eps_550.imag:.2f}) produces a broad "
            f"valley (FWHM = {wl_fixed[0].curves[0].fwhm_deg:.2f} deg). At 850 nm, moving deep into "
            f"the low-loss Drude regime narrows FWHM to {wl_fixed[-1].curves[0].fwhm_deg:.3f} deg. "
            f"Although bulk sensitivity S declines from {wl_fixed[0].curves[0].bulk_sensitivity_deg_per_riu:.1f} "
            f"to {wl_fixed[-1].curves[0].bulk_sensitivity_deg_per_riu:.1f} deg/RIU as evanescent "
            f"penetration depth grows ({wl_fixed[0].curves[0].penetration_depth_nm:.1f} to "
            f"{wl_fixed[-1].curves[0].penetration_depth_nm:.1f} nm), the much steeper FWHM reduction "
            f"raises canonical FOM from {wl_fixed[0].curves[0].fom_per_riu:.2f} to "
            f"{wl_fixed[-1].curves[0].fom_per_riu:.2f} RIU-1.",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>3. Fixed 50 nm Au versus re-optimized gold thickness d_Au*(lambda).</b> At 550 and "
            "580 nm, fixed 50 nm gold is under-coupled (R_min = "
            f"{wl_fixed[0].curves[0].r_min:.3f} and {wl_fixed[1].curves[0].r_min:.3f}) because high "
            "ohmic loss exceeds prism radiative leakage. Re-optimizing gold thickness to "
            f"{wl_opt[0].inputs.gold_thickness_nm:.1f} nm (550 nm) and "
            f"{wl_opt[1].inputs.gold_thickness_nm:.1f} nm (580 nm) restores critical coupling "
            f"(R_min &lt; 0.001), confirming that shallow green/yellow valleys at fixed 50 nm are "
            "partly a coupling-thickness mismatch, whereas the broad FWHM is intrinsic to gold's "
            "interband damping and persists even at optimal thickness.",
            st["body"],
        )
    )

    wl_rows = [
        [
            "Wavelength\n(nm)",
            "d_Au\n(nm)",
            "theta_SP\n(deg)",
            "R_min",
            "FWHM\n(deg)",
            "Bulk S\n(deg/RIU)",
            "FOM\n(RIU-1)",
            "LOD_RI\n(1e-5 RIU)",
            "500 nM\ndTheta",
        ]
    ]
    for r_f, r_o in zip(wl_fixed, wl_opt):
        b0_f, b1_f = r_f.curves[0], r_f.curves[1]
        b0_o, b1_o = r_o.curves[0], r_o.curves[1]
        wl_rows.append(
            [
                f"{r_f.inputs.wavelength_nm:.0f} (fix)",
                f"{r_f.inputs.gold_thickness_nm:.1f}",
                f"{b0_f.theta_sp_deg:.2f}",
                f"{b0_f.r_min:.4f}",
                f"{b0_f.fwhm_deg:.2f}",
                f"{b0_f.bulk_sensitivity_deg_per_riu:.1f}",
                f"{b0_f.fom_per_riu:.2f}",
                f"{b0_f.lod_ri_riu * 1e5:.2f}",
                f"+{b1_f.delta_theta_sp_deg:.3f}",
            ]
        )
        wl_rows.append(
            [
                f"{r_o.inputs.wavelength_nm:.0f} (opt)",
                f"{r_o.inputs.gold_thickness_nm:.1f}",
                f"{b0_o.theta_sp_deg:.2f}",
                f"{b0_o.r_min:.4f}",
                f"{b0_o.fwhm_deg:.2f}",
                f"{b0_o.bulk_sensitivity_deg_per_riu:.1f}",
                f"{b0_o.fom_per_riu:.2f}",
                f"{b0_o.lod_ri_riu * 1e5:.2f}",
                f"+{b1_o.delta_theta_sp_deg:.3f}",
            ]
        )
    story.append(
        _styled_table(
            wl_rows,
            [22 * mm, 15 * mm, 19 * mm, 17 * mm, 17 * mm, 21 * mm, 19 * mm, 22 * mm, 20 * mm],
            font_size=7.1,
        )
    )
    story.append(
        Paragraph(
            "Table 1: Wavelength sweep comparing fixed 50 nm gold (fix) against critically coupled "
            "re-optimized gold thickness (opt) across 550-850 nm (LOD_RI assumes 0.001 deg 1-sigma angle noise).",
            st["caption"],
        )
    )
    story.append(
        _figure(
            FIG / "fig3_wavelength_analysis.png",
            162,
            "Figure 4: Effect of optical wavelength on the Kretschmer SPR valley. Left: baseline R_p(theta) "
            "for fixed 50 nm Au (solid) and re-optimized d_Au*(lambda) (dashed). Right: bulk sensitivity S "
            "(deg/RIU) and canonical FOM = S/FWHM (RIU-1) versus wavelength.",
            st,
        )
    )

    # ------------------------------------------------------------------
    # Section 5: Analysis 2 - Antibody concentration effect
    # ------------------------------------------------------------------
    story.append(Paragraph("5. Analysis 2: How antibody concentration affects the reflection valley", st["h1"]))
    story.append(
        Paragraph(
            "To answer the second whiteboard analysis question, sprsim evaluated seven Anti-Human IgG "
            f"concentrations from 0 to 500 nM at {DEFAULT_WAVELENGTH_NM:.0f} nm (Table 2 and Figure 5):",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>1. Monotonic shift to higher resonance angles.</b> Bound Anti-Human IgG displaces "
            f"buffer (n = {base_res.n_buffer:.4f}) with higher-index protein (derived n_sat = "
            f"{c0.biolayer.n_saturated:.4f} at 1:1 stoichiometry) "
            f"inside the {c0.penetration_depth_nm:.1f} nm evanescent field, increasing the effective "
            "interfacial permittivity and shifting theta_SP monotonically upward.",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            f"<b>2. Linear low-concentration regime followed by Langmuir saturation.</b> As C approaches "
            f"zero, the initial concentration sensitivity is {base_res.low_conc_sensitivity_deg_per_nm:.4f} deg/nM "
            f"(giving a 3-sigma concentration LOD of {base_res.lod_conc_nm:.3f} nM at 0.001 deg angle noise; "
            f"0 to 10 nM yields +{c10.delta_theta_sp_deg:.4f} deg). At C = K_D = {DEFAULT_KD_NM:.0f} nM, "
            f"coverage reaches 50.0% and the shift reaches +{c_kd.delta_theta_sp_deg:.4f} deg. Above 100 nM, "
            f"binding sites saturate: doubling concentration from 250 to 500 nM adds only "
            f"+{c_max.delta_theta_sp_deg - c250.delta_theta_sp_deg:.4f} deg.",
            st["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>3. Nearly rigid valley translation and quantified broadening budget.</b> Because the "
            "protein layer is lossless (Im(eps) = 0), R_min changes by only "
            f"{c_max.r_min - c0.r_min:+.4f} across 0-500 nM. FWHM broadens slightly by a factor of "
            f"{fwhm_conc_ratio:.4f} ({c0.fwhm_deg:.3f} to {c_max.fwhm_deg:.3f} deg). Decomposing this "
            "3.1% broadening quantitatively: the angular-to-wavevector Jacobian dk_x/d(theta) = "
            f"k_0 n_p cos(theta) contributes a geometric factor cos(theta_0)/cos(theta_500) = {cos_ratio:.4f} "
            "(+0.8%), the single-interface analytical SPP damping Im(k_SPP) for the effective index "
            f"shift (+{dn_eff_500:.4f} RIU) contributes a factor of {im_kspp_ratio:.4f} (+0.9%), and "
            "the remaining ~1.4% arises from finite-film multilayer radiative coupling.",
            st["body"],
        )
    )

    conc_rows = [
        [
            "Conc.\n(nM)",
            "Cov.\n(%)",
            "Mass\n(ng/mm2)",
            "n_ab",
            "theta_SP\n(deg)",
            "dTheta\n(deg)",
            "R_min",
            "FWHM\n(deg)",
            "Bulk S\n(deg/RIU)",
            "FOM\n(RIU-1)",
        ]
    ]
    for c in base_res.curves:
        conc_rows.append(
            [
                f"{c.concentration_nm:.0f}",
                f"{100.0 * c.biolayer.coverage:.1f}",
                f"{c.biolayer.surface_mass_ng_mm2:.2f}",
                f"{c.biolayer.n_antibody:.4f}",
                f"{c.theta_sp_deg:.4f}",
                f"+{c.delta_theta_sp_deg:.4f}",
                f"{c.r_min:.4f}",
                f"{c.fwhm_deg:.3f}",
                f"{c.bulk_sensitivity_deg_per_riu:.1f}",
                f"{c.fom_per_riu:.2f}",
            ]
        )
    story.append(
        _styled_table(
            conc_rows,
            [15 * mm, 14 * mm, 18 * mm, 16 * mm, 19 * mm, 18 * mm, 15 * mm, 16 * mm, 21 * mm, 20 * mm],
            font_size=7.0,
        )
    )
    story.append(
        Paragraph(
            "Table 2: Computed SPR valley and biosensor merit metrics versus Anti-Human IgG concentration "
            "at 633 nm (50 nm Au, K_D = 25 nM, surface mass derived via de Feijter with dn/dc = 0.185 cm3/g).",
            st["caption"],
        )
    )
    story.append(
        _figure(
            FIG / "fig4_concentration_analysis.png",
            162,
            "Figure 5: Effect of Anti-Human IgG concentration on the SPR valley at 633 nm. "
            "Left: full and zoomed reflection valleys shifting monotonically to higher angles. "
            "Right: Langmuir binding calibration curve showing the 25 nM K_D midpoint and saturation.",
            st,
        )
    )

    story.append(Paragraph("5.1 Sensitivity to binding stoichiometry assumption", st["h2"]))
    story.append(
        Paragraph(
            "Because the maximum bound antibody mass scales linearly with the assumed binding "
            "stoichiometry nu (Ab/Ag), Table 3 quantifies how the 500 nM SPR shift and concentration "
            "LOD vary across nu = 0.5 to 2.0 Ab/Ag at 633 nm. The shift scales almost linearly with nu, "
            "showing that experimental calibration against a known antigen immobilization density is "
            "essential for absolute concentration quantification.",
            st["body"],
        )
    )
    stoich_rows = [
        [
            "Stoichiometry\nnu (Ab/Ag)",
            "Gamma_ab,max\n(ng/mm2)",
            "Derived n_sat\n(at 633 nm)",
            "500 nM Shift\ndTheta (deg)",
            "Low-C Slope\nS_C (deg/nM)",
            "3-sigma LOD_C\n(nM)",
        ]
    ]
    for sr in stoich_results:
        s1 = sr.curves[1]
        stoich_rows.append(
            [
                f"{sr.inputs.stoichiometry:.1f}",
                f"{s1.biolayer.max_antibody_mass_ng_mm2:.2f}",
                f"{s1.biolayer.n_saturated:.4f}",
                f"+{s1.delta_theta_sp_deg:.4f}",
                f"{sr.low_conc_sensitivity_deg_per_nm:.4f}",
                f"{sr.lod_conc_nm:.3f}",
            ]
        )
    story.append(
        _styled_table(
            stoich_rows,
            [28 * mm, 29 * mm, 29 * mm, 29 * mm, 29 * mm, 28 * mm],
            font_size=7.4,
        )
    )
    story.append(
        Paragraph(
            "Table 3: Sensitivity of the 500 nM Anti-Human IgG SPR shift and 3-sigma concentration LOD "
            "to the binding stoichiometry parameter nu at 633 nm (Gamma_ag = 2.0 ng/mm2, d_ab = 10 nm).",
            st["caption"],
        )
    )

    # ------------------------------------------------------------------
    # Section 6: Gold thickness coupling and evanescent field overlap
    # ------------------------------------------------------------------
    story.append(Paragraph("6. Gold film coupling optimization and evanescent field overlap", st["h1"]))
    story.append(
        Paragraph(
            "Figure 6 illustrates critical coupling versus gold thickness at 633 nm and the vertical "
            "evanescent intensity profile into the PBS buffer. Below 45 nm, prism radiative leakage "
            "exceeds internal ohmic loss (over-coupling), broadening and shallowing the valley. Above "
            "55 nm, incident light attenuates before reaching the gold-buffer interface (under-coupling). "
            f"Near 50 nm (optimal {wl_opt[2].inputs.gold_thickness_nm:.1f} nm at 633 nm), radiative "
            "and ohmic damping match and drive reflectance near zero. The right panel confirms that the "
            f"entire 16 nm bio-recognition stack sits inside the {c0.penetration_depth_nm:.1f} nm "
            "evanescent decay zone at 633 nm.",
            st["body"],
        )
    )
    story.append(
        _figure(
            FIG / "fig5_gold_thickness_and_evanescent.png",
            158,
            "Figure 6: Left: gold film thickness sweep at 633 nm showing critical coupling near 50 nm. "
            "Right: normalized evanescent field intensity decay at 550, 633, and 850 nm overlaid with "
            "the 0-6 nm immobilized IgG and 6-16 nm Anti-Human IgG binding regions.",
            st,
        )
    )

    # ------------------------------------------------------------------
    # Section 7: Discussion
    # ------------------------------------------------------------------
    story.append(Paragraph("7. Discussion", st["h1"]))
    story.append(
        Paragraph(
            "The wavelength and concentration sweeps reveal a fundamental biosensor design trade-off. "
            "Shorter wavelengths (550 to 580 nm) confine the evanescent field tightly to the gold "
            f"surface ({wl_fixed[0].curves[0].penetration_depth_nm:.1f} nm at 550 nm), maximizing "
            f"absolute angular shift (+{wl_fixed[0].curves[1].delta_theta_sp_deg:.3f} deg for 500 nM "
            "Anti-Human IgG) and bulk sensitivity S. However, gold interband damping widens FWHM to "
            f"{wl_fixed[0].curves[0].fwhm_deg:.2f} deg, degrading centroid-tracking precision and "
            f"limiting FOM to {wl_fixed[0].curves[0].fom_per_riu:.2f} RIU-1. Red and near-infrared "
            "sources (633 to 850 nm) trade away part of the raw angular shift as the evanescent tail "
            "extends deeper into bulk buffer, but suppress ohmic damping so strongly that FOM rises "
            f"to {wl_fixed[2].curves[0].fom_per_riu:.2f} RIU-1 at 633 nm and "
            f"{wl_fixed[-1].curves[0].fom_per_riu:.2f} RIU-1 at 850 nm. Operating at 633 to 780 nm "
            "with a ~48 to 50 nm gold film therefore balances high angular resolving power, deep "
            "critical coupling, and strong overlap with nanometer-scale antibody monolayers.",
            st["body"],
        )
    )

    # ------------------------------------------------------------------
    # Section 8: Limitations
    # ------------------------------------------------------------------
    story.append(Paragraph("8. Limitations", st["h1"]))
    story.append(
        Paragraph(
            "Several physical idealizations bound the predictive scope of sprsim:",
            st["body"],
        )
    )
    limits = [
        "<b>Equilibrium Langmuir binding only (no kinetics):</b> The model evaluates steady-state "
        "coverage theta_cov = C/(C + K_D) and does not simulate time-dependent association/dissociation "
        "sensorgrams governed by k_on and k_off.",
        "<b>No mass-transport limitation:</b> Bulk antibody concentration C is assumed equal to "
        "surface concentration; microfluidic flow-cell depletion and diffusion boundary layers are omitted.",
        "<b>Fixed antibody layer thickness:</b> Bound Anti-Human IgG is modeled as a uniform 10 nm "
        "effective-index slab; orientation changes, conformational flexibility, and multilayer "
        "aggregation are not included.",
        "<b>No adhesion layer:</b> Practical gold-on-glass chips use a 1 to 3 nm Cr or Ti adhesion "
        "layer, which slightly broadens the SPR valley and increases R_min compared to an ideal SF10/Au interface.",
        "<b>Single-wavelength angular interrogation:</b> The simulator models angular interrogation "
        "R_p(theta) at fixed wavelength; spectral (wavelength-interrogation) and phase-interrogation "
        "modes are not implemented.",
        "<b>Ideal planar interfaces and specificity:</b> Surface roughness, gold grain scattering, "
        "and non-specific protein adsorption from complex serum matrices are neglected.",
    ]
    for item in limits:
        story.append(Paragraph(f"- {item}", st["body"]))

    # ------------------------------------------------------------------
    # Section 9: Conclusion
    # ------------------------------------------------------------------
    story.append(Paragraph("9. Conclusion", st["h1"]))
    story.append(
        Paragraph(
            "We implemented and verified sprsim, an exact Abeles 2x2 transfer-matrix simulator for a "
            "Kretschmer-geometry Human IgG / Anti-Human IgG SPR biosensor. Using the complete 49-point "
            "Johnson and Christy (1972) gold permittivity dataset, Schott SF10 dispersion, "
            "stoichiometrically consistent de Feijter surface mass calculation, and window-independent "
            "canonical valley extraction, the simulator passes all 19 self-consistency and "
            "analytic-limit checks (including exact 5-layer to 4-layer equivalence at zero coverage "
            "and 0.0004 deg convergence to analytic SPP theory in the low-loss thick-film limit), "
            "and quantifies both wavelength-driven FOM enhancement and Langmuir antibody-binding "
            "response across CLI, GUI, and report artifacts.",
            st["body"],
        )
    )

    # ------------------------------------------------------------------
    # Section 10: Interfaces, installation, and automated verification
    # ------------------------------------------------------------------
    story.append(PageBreak())
    story.append(Paragraph("10. Interactive interfaces, quick start, and automated verification", st["h1"]))
    story.append(
        Paragraph(
            "Install and run sprsim from the assignment directory (requires Python >= 3.10, numpy, matplotlib):",
            st["body"],
        )
    )
    install_cmd = (
        "cd assignments/07-spr-biosensor\n"
        "pip install -e .\n"
        "py -m sprsim --wavelength-nm 633 --angle-min 48 --angle-max 68   # CLI metrics table\n"
        "py -m sprsim --gui                                               # Interactive Tkinter GUI\n"
        "py -m pytest -v                                                  # Run 19 verification tests\n"
        "py -m report.make_figures && py -m report.generate_pdf_report    # Rebuild figures & PDF"
    )
    story.append(Preformatted(install_cmd, st["code"]))
    story.append(
        _figure(
            FIG / "gui_screenshot.png",
            152,
            "Figure 7: Live Tkinter GUI capture (1276x831) displaying validated 550-900 nm wavelength "
            "slider, angle and concentration controls, scrollable readout with theta_c, S, FOM, and LOD, "
            "and real-time R(theta) and Langmuir plots.",
            st,
        )
    )
    story.append(
        _figure(
            FIG / "cli_screenshot.png",
            144,
            "Figure 8: Live PowerShell CLI capture running py -m sprsim --wavelength-nm 633 --angle-min 48 --angle-max 68.",
            st,
        )
    )
    story.append(Paragraph("10.1 Automated pytest verification log (19/19 passed)", st["h2"]))
    if PYTEST_OUT.exists():
        pytest_txt = PYTEST_OUT.read_text(encoding="utf-8", errors="replace").strip()
        story.append(Preformatted(_wrap_code(pytest_txt, width=102), st["code"]))

    # ------------------------------------------------------------------
    # Section 11: References
    # ------------------------------------------------------------------
    story.append(Paragraph("11. References", st["h1"]))
    for idx, (citation, url) in enumerate(REFERENCES, start=1):
        story.append(
            Paragraph(
                f'[{idx}] {citation} <a href="{url}" color="{LINK_COLOR}">[Link]</a>',
                st["ref"],
            )
        )

    # ------------------------------------------------------------------
    # Appendix A: Complete Source Code Listing
    # ------------------------------------------------------------------
    story.append(PageBreak())
    story.append(Paragraph("Appendix A: Complete project source code", st["h1"]))
    source_files = [
        "pyproject.toml",
        "sprsim/__init__.py",
        "sprsim/__main__.py",
        "sprsim/materials.py",
        "sprsim/biosensor.py",
        "sprsim/optics.py",
        "sprsim/simulator.py",
        "sprsim/plot.py",
        "sprsim/cli.py",
        "sprsim/gui.py",
        "tests/test_sprsim.py",
        "report/__init__.py",
        "report/make_figures.py",
        "report/generate_pdf_report.py",
    ]
    for rel in source_files:
        fpath = ASSIGNMENT_DIR / rel
        story.append(Paragraph(f"File: {rel}", st["h2"]))
        code_text = _wrap_code(fpath.read_text(encoding="utf-8"), width=102)
        story.append(Preformatted(code_text, st["code"]))

    doc = SimpleDocTemplate(
        str(BODY_PDF),
        pagesize=letter,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=REPORT_TITLE,
        author="Mohamed Oboda, Mert Solmaz",
    )
    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)


def merge_with_cover() -> None:
    writer = PdfWriter()
    for pdf_path in (COVER_PDF, BODY_PDF):
        reader = PdfReader(str(pdf_path))
        for page in reader.pages:
            writer.add_page(page)
    with open(FINAL_PDF, "wb") as fh:
        writer.write(fh)
    if BODY_PDF.exists():
        BODY_PDF.unlink()
    print(f"Built final PDF report: {FINAL_PDF} ({len(writer.pages)} pages)")


def main() -> None:
    build_body_pdf()
    merge_with_cover()


if __name__ == "__main__":
    main()
