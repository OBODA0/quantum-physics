"""Build the Assignment 6 PDF report for the Basic Optical Microscope Simulator."""

from __future__ import annotations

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

from microscopesim import (
    CAMERA_PIXEL_PITCH_UM,
    CAMERA_PIXELS,
    CAMERA_SENSOR_WIDTH_UM,
    HALOGEN_TEMP_K,
    PARTICLE_DIAMETER_UM,
    SUPPORTED_MAGNIFICATIONS,
    SUPPORTED_NAS,
    WATER_REFRACTIVE_INDEX,
    WORKING_DISTANCE_CM,
    MicroscopeInputs,
    abbe_resolution_um,
    collection_half_angle_deg,
    depth_of_field_um,
    field_of_view_um,
    object_pixel_size_um,
    rayleigh_resolution_um,
    simulate_microscope,
)

from . import mathrender

HERE = pathlib.Path(__file__).resolve().parent
ASSIGNMENT_DIR = HERE.parent
FIG = HERE / "figures"
COVER_PDF = HERE / "cover.pdf"
PYTEST_OUT = HERE / "pytest_output.txt"
BODY_PDF = HERE / "_body_temp.pdf"
FINAL_PDF = HERE / "Assignment_6_Optical_Microscope_Report.pdf"

REPORT_TITLE = "Assignment 6: Basic Optical Microscope Simulator"
FOOTER_TITLE = "EE4005 Nano- and Micro-Scale System Design — Basic Optical Microscope Simulator"
NAVY = colors.HexColor("#1a2a40")
LIGHT_BG = colors.HexColor("#f1f5f9")
BORDER = colors.HexColor("#cbd5e1")
LINK_COLOR = "#1155cc"

# All 7 DOIs verified live via Crossref API (api.crossref.org) on 2026-12-17
REFERENCES = [
    (
        "E. Abbe, <i>Beitrage zur Theorie des Mikroskops und der mikroskopischen "
        "Wahrnehmung</i>, Archiv fur Mikroskopische Anatomie <b>9</b>, 413-468 (1873). "
        "doi:10.1007/BF02956173",
        "https://doi.org/10.1007/BF02956173",
    ),
    (
        "Lord Rayleigh, <i>Investigations in optics, with special reference to the "
        "spectroscope</i>, Philosophical Magazine <b>8</b>(49), 261-274 (1879). "
        "doi:10.1080/14786447908639684",
        "https://doi.org/10.1080/14786447908639684",
    ),
    (
        "H. H. Hopkins, <i>On the diffraction theory of optical images</i>, "
        "Proceedings of the Royal Society of London A <b>217</b>(1130), 408-432 (1953). "
        "doi:10.1098/rspa.1953.0071",
        "https://doi.org/10.1098/rspa.1953.0071",
    ),
    (
        "P. A. Stokseth, <i>Properties of a Defocused Optical System</i>, "
        "Journal of the Optical Society of America <b>59</b>(10), 1314-1321 (1969). "
        "doi:10.1364/JOSA.59.001314",
        "https://doi.org/10.1364/JOSA.59.001314",
    ),
    (
        "M. Born and E. Wolf, <i>Principles of Optics</i>, 7th ed., "
        "Cambridge University Press (1999). doi:10.1017/CBO9781139644181",
        "https://doi.org/10.1017/CBO9781139644181",
    ),
    (
        "M. Daimon and A. Masumura, <i>Measurement of the refractive index of distilled "
        "water from the near-infrared region to the ultraviolet region</i>, "
        "Applied Optics <b>46</b>(18), 3811-3820 (2007). doi:10.1364/AO.46.003811",
        "https://doi.org/10.1364/AO.46.003811",
    ),
    (
        "D. B. Murphy and M. W. Davidson, <i>Fundamentals of Light Microscopy and "
        "Electronic Imaging</i>, 2nd ed., Wiley-Blackwell (2012). "
        "doi:10.1002/9781118382905",
        "https://doi.org/10.1002/9781118382905",
    ),
    (
        "C. Wyman, P.-P. Sloan, and P. Shirley, <i>Simple Analytic Approximations to "
        "the CIE XYZ Color Matching Functions</i>, Journal of Computer Graphics "
        "Techniques (JCGT) <b>2</b>(2), 1-11 (2013).",
        "https://jcgt.org/published/0002/02/01/",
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
            fontSize=13,
            leading=16,
            textColor=NAVY,
            spaceBefore=12,
            spaceAfter=5,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="DejaVuSans-Bold",
            fontSize=10.5,
            leading=13.5,
            textColor=NAVY,
            spaceBefore=8,
            spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["BodyText"],
            fontName="DejaVuSans",
            fontSize=9.2,
            leading=13.0,
            spaceAfter=5,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            parent=base["BodyText"],
            fontName="DejaVuSans",
            fontSize=9.0,
            leading=12.6,
            leftIndent=14,
            bulletIndent=6,
            spaceAfter=3,
        ),
        "caption": ParagraphStyle(
            "Caption",
            parent=base["BodyText"],
            fontName="DejaVuSans-Oblique",
            fontSize=8.3,
            leading=11.0,
            textColor=colors.HexColor("#334155"),
            spaceBefore=3,
            spaceAfter=8,
        ),
        "code": ParagraphStyle(
            "Code",
            parent=base["Code"],
            fontName="DejaVuSansMono",
            fontSize=6.8,
            leading=8.2,
        ),
        "ref": ParagraphStyle(
            "Ref",
            parent=base["BodyText"],
            fontName="DejaVuSans",
            fontSize=8.3,
            leading=11.2,
            leftIndent=16,
            firstLineIndent=-16,
            spaceAfter=3,
        ),
    }


def _header_footer(canvas, doc) -> None:
    canvas.saveState()
    w, h = letter
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(18 * mm, h - 14 * mm, w - 18 * mm, h - 14 * mm)
    canvas.line(18 * mm, 14 * mm, w - 18 * mm, 14 * mm)
    canvas.setFont("DejaVuSans", 7.8)
    canvas.setFillColor(colors.HexColor("#475569"))
    canvas.drawString(18 * mm, h - 12 * mm, FOOTER_TITLE)
    canvas.drawRightString(w - 18 * mm, 10 * mm, f"Page {doc.page + 1}")
    canvas.drawString(18 * mm, 10 * mm, "Mohamed Oboda (2111011090) & Mert Solmaz (2311011039)")
    canvas.restoreState()


def _img(path: pathlib.Path, width_mm: float) -> Image:
    im = Image(str(path))
    aspect = im.imageHeight / float(im.imageWidth)
    im.drawWidth = width_mm * mm
    im.drawHeight = width_mm * mm * aspect
    return im


def _eq(latex: str, fontsize: float = 10.5) -> Image:
    path, w_pt, h_pt = mathrender.math_image(latex, fontsize=fontsize)
    max_w_pt = 166.0 * mm
    if w_pt > max_w_pt:
        scale = max_w_pt / w_pt
        w_pt *= scale
        h_pt *= scale
    im = Image(str(path), width=w_pt, height=h_pt)
    im.hAlign = "CENTER"
    return im


def _table(data: list[list[str]], col_widths_mm: list[float]) -> Table:
    tbl = Table(data, colWidths=[w * mm for w in col_widths_mm], repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "DejaVuSans-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "DejaVuSans"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.2),
                ("LEADING", (0, 0), (-1, -1), 10.5),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                ("ALIGN", (1, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return tbl


def build_report() -> None:
    _register_fonts()
    st = _styles()

    doc = SimpleDocTemplate(
        str(BODY_PDF),
        pagesize=letter,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=REPORT_TITLE,
    )

    story: list = []

    # ------------------------------------------------------------------
    # Section 1: Executive Summary & Whiteboard Specification
    # ------------------------------------------------------------------
    story.append(Paragraph("1. Executive Summary &amp; Whiteboard Specification", st["h1"]))
    story.append(
        Paragraph(
            "This report documents the design, physical formulation, software architecture, and "
            "verification of <b>microscopesim</b>, a Python simulator for a <b>Basic Bright-Field "
            "Optical Microscope</b> developed for EE4005 Assignment 6. The simulator models a "
            f"tungsten-halogen white-light illuminator (T = {HALOGEN_TEMP_K:.0f} K Planck radiator), "
            "a focused Kohler condenser, selectable objective magnifications (<b>5x, 20x, 40x</b>), "
            "selectable objective numerical apertures (<b>NA = 0.25, 0.50, 1.00</b>), an interactive "
            "objective-to-sample distance slider over <b>[0, 5 cm]</b> to simulate focusing, and a "
            f"<b>{PARTICLE_DIAMETER_UM:.0f} um dielectric spherical microparticle</b> suspended in "
            f"water (n_water = {WATER_REFRACTIVE_INDEX:.2f}) with a refractive index slider over "
            "<b>[1.33, 2.00]</b>. The primary output is the polychromatic RGB bright-field microscope "
            "image formed on a 256 x 256 scientific CMOS camera sensor (3.45 um pixel pitch).",
            st["body"],
        )
    )

    spec_table = [
        ["Whiteboard Parameter", "Implemented Range / Model", "Physical Role in Simulator"],
        ["Light source", "Halogen lamp (T = 3200 K Planck, 7 bands)", "Polychromatic CIE 1931 -> sRGB rendering"],
        ["Condenser", "Focused Kohler (NA_c = 0.45 NA_o)", "5-point symmetric Abbe partial coherence"],
        ["Objective magnification", "5x, 20x, 40x (z_0 = 2.0, 1.0, 0.5 cm)", "Sets camera FOV and object pixel pitch"],
        ["Objective NA", "0.25, 0.50, 1.00 (in water, n = 1.33)", "Sets Abbe/Rayleigh limit, DOF, pupil cutoff"],
        ["Distance slider", "z in [0, 5 cm] + fine focus (+/-50 um)", "Wave-optical defocus + alias-free blur"],
        ["Sample", "5 um dielectric sphere in water (n = 1.33)", "Chord phase shift + Fresnel transmittance"],
        ["Refractive index slider", "n_p in [1.33, 2.00]", "Index matching at 1.33 to high-n at 2.00"],
        ["Output", "256 x 256 RGB camera image + I(x) profile", "Live Tkinter GUI, CLI, PNG/CSV export"],
    ]
    story.append(_table(spec_table, [42, 66, 68]))
    story.append(Spacer(1, 5))

    story.append(
        KeepTogether(
            [
                _img(FIG / "fig0_optical_diagram.png", 174),
                Paragraph(
                    "Figure 1: Optical layout of the simulated bright-field microscope. Light from a "
                    "3200 K halogen lamp passes through a focused Kohler condenser onto the 5 um "
                    "dielectric sphere in water, is collected within half-angle theta_max = arcsin(NA / n_m) "
                    "by the objective lens at distance z in [0, 5 cm], and is imaged onto a CMOS sensor.",
                    st["caption"],
                ),
            ]
        )
    )

    # ------------------------------------------------------------------
    # Section 2: Physical & Mathematical Model
    # ------------------------------------------------------------------
    story.append(Paragraph("2. Physical and Mathematical Model", st["h1"]))

    story.append(Paragraph("2.1 Halogen White-Light Spectrum and CIE 1931 Colorimetry", st["h2"]))
    story.append(
        Paragraph(
            "A tungsten-halogen microscope lamp emits thermal blackbody radiation characterized by "
            "Planck's law at filament temperature T = 3200 K (Wien peak near 906 nm, so spectral "
            "radiance rises monotonically from blue to red across 400-700 nm):",
            st["body"],
        )
    )
    story.append(
        _eq(
            r"B(\lambda, T) = \frac{2 h c^2}{\lambda^5} \frac{1}{\exp\!\left(\frac{h c}{\lambda k_B T}\right) - 1}",
            fontsize=11,
        )
    )
    story.append(
        Paragraph(
            "The microscope field is propagated independently at seven discrete visible bands "
            "(435, 475, 515, 550, 585, 620, and 660 nm). Each band's camera intensity I(x, y; lambda_k) "
            "is weighted by B(lambda_k, T) and the CIE 1931 2-degree color-matching functions "
            "(Wyman et al., 2013), transformed into linear sRGB via the IEC 61966-2-1 matrix with "
            "partial camera white balance preserving the warm halogen cast, and gamma-encoded to sRGB.",
            st["body"],
        )
    )

    story.append(
        KeepTogether(
            [
                _img(FIG / "fig1_halogen_spectrum.png", 174),
                Paragraph(
                    "Figure 2: (a) Normalized Planck spectral radiance at T = 3200 K with the seven "
                    "discrete polychromatic simulation wavelengths. (b) CIE 1931 color-matching "
                    "functions and resulting linear-sRGB channel weights per spectral band.",
                    st["caption"],
                ),
            ]
        )
    )

    story.append(Paragraph("2.2 Dielectric Microparticle in Water", st["h2"]))
    story.append(
        Paragraph(
            "The sample is a transparent dielectric sphere of diameter d = 5.0 um (radius a = 2.5 um) "
            "immersed in water (n_m = 1.33, matching the lower bound of the whiteboard slider and "
            "consistent with Daimon &amp; Masumura, 2007). At radial coordinate r &lt; a, the sphere "
            "chord thickness is h(r) = 2 sqrt(a^2 - r^2). A wave traversing the sphere acquires both "
            "an optical path phase delay and two-interface unpolarized Fresnel attenuation:",
            st["body"],
        )
    )
    story.append(
        _eq(
            r"t(x, y; \lambda) = \sqrt{T_F(r)}\,\exp\!\left(i \frac{2\pi}{\lambda}(n_p - n_m)\, 2\sqrt{a^2 - r^2}\right), \quad T_F(r) = \left(1 - \frac{R_s + R_p}{2}\right)^2",
            fontsize=10,
        )
    )
    story.append(
        Paragraph(
            "Crucially, at index matching (n_p = n_m = 1.33), both the phase shift and Fresnel "
            "reflectance vanish identically (t(x, y) = 1), rendering the particle completely invisible. "
            "For n_p &gt; 1.33, steep phase gradients near the sphere rim (r -&gt; a) diffract rays "
            "outside the objective's acceptance cone theta_max = arcsin(NA / n_m), naturally producing "
            "the classic bright-field dark rim surrounding a bright ball-lens center.",
            st["body"],
        )
    )

    story.append(Paragraph("2.3 Fourier-Optics Imaging, Partial Coherence, and Alias-Free Focusing", st["h2"]))
    story.append(
        Paragraph(
            "Because the condenser is focused in Kohler alignment, illumination consists of mutually "
            "incoherent plane waves filling condenser aperture NA_c = 0.45 NA_o (Hopkins, 1953). "
            "For each condenser source shift s_m and wavelength lambda, the non-paraxial angular-spectrum "
            "pupil transfer function for axial defocus dz = z - z_0 is:",
            st["body"],
        )
    )
    story.append(
        _eq(
            r"H(\mathbf{f}; \lambda, \Delta z) = P(\lambda |\mathbf{f} + \mathbf{f}_m| \leq \mathrm{NA})\,\exp\!\left(i \frac{2\pi}{\lambda}\Delta z \left[\sqrt{n_m^2 - \lambda^2|\mathbf{f} + \mathbf{f}_m|^2} - n_m\right]\right)",
            fontsize=9.5,
        )
    )
    story.append(
        Paragraph(
            "Near the working distance z_0, this exact wave propagator captures Abbe diffraction "
            "(d_Abbe = lambda / (2 NA)), Rayleigh resolution (r_Airy = 0.61 lambda / NA), wave-optical "
            "depth of field (DOF = lambda n_m / NA^2), and phase-object Becke-line asymmetry between "
            "+dz and -dz. Across the full macroscopic slider z in [0, 5 cm], naive FFT evaluation would "
            "suffer severe phase wrap-around once the geometric circle of confusion "
            "R_coc = |dz| NA / sqrt(n_m^2 - NA^2) exceeds FOV / 2. To eliminate aliasing completely, "
            "we cap coherent phase defocus at R_coc = 0.30 FOV and apply an analytical geometric-defocus "
            "Gaussian OTF roll-off plus flux-conserving dilution (Stokseth, 1969) for larger |dz|.",
            st["body"],
        )
    )

    # ------------------------------------------------------------------
    # Section 3: Quantitative Optical Performance & Simulation Results
    # ------------------------------------------------------------------
    story.append(PageBreak())
    story.append(Paragraph("3. Quantitative Optical Performance &amp; Simulation Results", st["h1"]))

    # Computed summary table for all 9 (mag, NA) combinations at n_p = 1.59, in focus
    perf_rows = [
        ["Mag", "NA", "z_0\n(cm)", "FOV\n(um)", "Pitch\n(um/px)", "d_Abbe\n(um)", "DOF\n(um)", "Contrast\nC_M", "Extinction\n(um^2)"],
    ]
    for mag in SUPPORTED_MAGNIFICATIONS:
        for na in SUPPORTED_NAS:
            res = simulate_microscope(
                MicroscopeInputs(
                    magnification=mag,
                    na=na,
                    distance_cm=WORKING_DISTANCE_CM[mag],
                    refractive_index=1.59,
                )
            )
            perf_rows.append(
                [
                    f"{mag}x",
                    f"{na:.2f}",
                    f"{res.working_distance_cm:.2f}",
                    f"{res.fov_um:.2f}",
                    f"{res.pixel_size_um:.4f}",
                    f"{res.abbe_limit_um:.3f}",
                    f"{res.dof_um:.2f}",
                    f"{res.michelson_contrast:.3f}",
                    f"{res.extinction_cross_section_um2:.2f}",
                ]
            )
    story.append(_table(perf_rows, [14, 14, 17, 20, 23, 21, 18, 22, 27]))
    story.append(
        Paragraph(
            "Table 1: Computed optical parameters and in-focus camera metrics for all nine whiteboard "
            "(Magnification, NA) combinations imaging a 5 um polystyrene sphere (n_p = 1.59) in water "
            "at reference wavelength lambda = 550 nm. Note that NA = 1.00 operates in water immersion "
            f"(theta_max = {collection_half_angle_deg(1.00):.2f} deg &lt; 90 deg because n_water = 1.33).",
            st["caption"],
        )
    )

    story.append(
        KeepTogether(
            [
                _img(FIG / "fig2_magnification_comparison.png", 174),
                Paragraph(
                    "Figure 3: Effect of objective magnification (5x, 20x, 40x) at NA = 0.50 and "
                    "n_p = 1.59 in exact focus. On the 256 x 256 CMOS sensor (883.2 um width), FOV "
                    "scales inversely with magnification (176.6 -> 44.2 -> 22.1 um), expanding the "
                    "5 um particle from ~7 pixels at 5x to ~58 pixels at 40x.",
                    st["caption"],
                ),
            ]
        )
    )

    story.append(
        KeepTogether(
            [
                _img(FIG / "fig3_na_comparison.png", 174),
                Paragraph(
                    "Figure 4: Effect of objective numerical aperture (0.25, 0.50, 1.00) at 40x, "
                    "n_p = 1.59, exact focus. Higher NA collects wider-angle refracted rays from the "
                    "sphere rim (theta_max rises from 10.8 deg to 48.8 deg), thinning the dark boundary "
                    "ring, reducing apparent extinction sigma_ext, and sharpening lateral resolution "
                    "fourfold (d_Abbe: 1.10 -> 0.275 um).",
                    st["caption"],
                ),
            ]
        )
    )

    story.append(PageBreak())
    story.append(
        KeepTogether(
            [
                _img(FIG / "fig4_refractive_index_sweep.png", 174),
                Paragraph(
                    "Figure 5: Refractive index sweep across the full whiteboard range n_p in [1.33, 2.00] "
                    "at 40x, NA = 0.50, exact focus. At n_p = 1.33 (water index-matched), the particle "
                    "vanishes completely (C_M = 0.000, sigma_ext = 0.00 um^2). Increasing n_p rapidly "
                    "builds dark-rim contrast and monotonically widens the bright-field extinction "
                    "cross-section as more rim rays deflect outside the objective acceptance cone.",
                    st["caption"],
                ),
            ]
        )
    )

    story.append(
        KeepTogether(
            [
                _img(FIG / "fig5_focusing_sweep.png", 174),
                Paragraph(
                    "Figure 6: Focusing behavior across fine axial defocus (top: dz in [-10, +10] um) "
                    "and the full whiteboard slider range [0, 5 cm] (bottom right). Because the sphere "
                    "acts as a micro ball lens, +dz and -dz exhibit classic Becke-line asymmetry. "
                    "Higher NA produces a sharply narrower focus curve (DOF proportional to 1 / NA^2), "
                    "while macroscopic defocus decays smoothly to uniform halogen illumination with "
                    "zero FFT aliasing.",
                    st["caption"],
                ),
            ]
        )
    )

    # ------------------------------------------------------------------
    # Section 4: Interactive GUI, CLI & Verification Suite
    # ------------------------------------------------------------------
    story.append(PageBreak())
    story.append(Paragraph("4. Interactive GUI, CLI, and Automated Verification", st["h1"]))
    story.append(
        Paragraph(
            "The package ships with both an interactive Tkinter desktop GUI (<code>py -m microscopesim --gui</code>) "
            "and a scriptable CLI (<code>py -m microscopesim --mag 40 --na 1.00 --distance-cm 0.50 "
            "--refractive-index 1.59</code>). Both interfaces expose every whiteboard parameter "
            "directly and report live optical telemetry (FOV, pixel pitch, Abbe/Rayleigh limits, "
            "DOF, circle of confusion, Michelson contrast, extinction cross-section, and focus sharpness).",
            st["body"],
        )
    )

    if (FIG / "gui_screenshot.png").exists():
        story.append(
            KeepTogether(
                [
                    _img(FIG / "gui_screenshot.png", 168),
                    Paragraph(
                        "Figure 7: Live Win32 PrintWindow capture of the interactive Tkinter GUI showing "
                        "the 40x, NA = 1.00 bright-field halogen camera view of a 5 um polystyrene sphere "
                        "(n_p = 1.59) at exact focus z = 0.50 cm, alongside its horizontal intensity profile.",
                        st["caption"],
                    ),
                ]
            )
        )

    if (FIG / "cli_screenshot.png").exists():
        story.append(
            KeepTogether(
                [
                    _img(FIG / "cli_screenshot.png", 156),
                    Paragraph(
                        "Figure 8: Live Win32 capture of the PowerShell CLI executing both a high-NA "
                        "polystyrene run (40x, NA 1.00, n = 1.59) and an index-matched water control "
                        "(20x, NA 0.25, n = 1.33, confirming C_M = 0.0000).",
                        st["caption"],
                    ),
                ]
            )
        )

    story.append(Paragraph("4.1 Automated Physics &amp; Regression Test Suite", st["h2"]))
    if PYTEST_OUT.exists():
        pytest_text = PYTEST_OUT.read_text(encoding="utf-8", errors="replace").strip()
        story.append(Preformatted(pytest_text, st["code"]))
    story.append(Spacer(1, 6))

    # ------------------------------------------------------------------
    # Section 5: References
    # ------------------------------------------------------------------
    story.append(Paragraph("5. References", st["h1"]))
    for idx, (citation_html, url) in enumerate(REFERENCES, start=1):
        story.append(
            Paragraph(
                f"[{idx}] {citation_html} "
                f'<a href="{url}" color="{LINK_COLOR}">[link]</a>',
                st["ref"],
            )
        )

    # ------------------------------------------------------------------
    # Appendix A: Complete Python Source Code
    # ------------------------------------------------------------------
    story.append(PageBreak())
    story.append(Paragraph("Appendix A: Complete Simulator Source Code", st["h1"]))
    source_files = [
        "microscopesim/source.py",
        "microscopesim/sample.py",
        "microscopesim/optics.py",
        "microscopesim/simulator.py",
        "microscopesim/cli.py",
    ]
    for rel in source_files:
        fp = ASSIGNMENT_DIR / rel
        if fp.exists():
            story.append(Paragraph(f"File: {rel}", st["h2"]))
            code_txt = fp.read_text(encoding="utf-8", errors="replace")
            story.append(Preformatted(code_txt, st["code"]))

    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)

    # Merge AGU cover page + report body
    writer = PdfWriter()
    for pdf_part in (COVER_PDF, BODY_PDF):
        reader = PdfReader(str(pdf_part))
        for page in reader.pages:
            writer.add_page(page)
    with FINAL_PDF.open("wb") as f_out:
        writer.write(f_out)

    if BODY_PDF.exists():
        BODY_PDF.unlink()

    print(f"Built final report: {FINAL_PDF} ({len(writer.pages)} pages)")


if __name__ == "__main__":
    build_report()
