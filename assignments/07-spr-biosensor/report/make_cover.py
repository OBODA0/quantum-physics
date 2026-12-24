"""Generate the clean vector AGU cover page for Assignment 7."""

from __future__ import annotations

import pathlib

import matplotlib
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = pathlib.Path(__file__).resolve().parent
TARGET = HERE / "cover.pdf"
LOGO_PATH = HERE / "figures" / "agu_logo.png"


def generate_cover() -> None:
    """Create a clean AGU cover page with course name and assignment title."""
    ttf = pathlib.Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    pdfmetrics.registerFont(TTFont("DejaVuSans", str(ttf / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVuSans-Bold", str(ttf / "DejaVuSans-Bold.ttf")))

    c = canvas.Canvas(str(TARGET), pagesize=letter)
    width, _ = letter

    if LOGO_PATH.exists():
        c.drawImage(
            str(LOGO_PATH),
            250.0,
            625.0,
            width=112.2,
            height=112.2,
            preserveAspectRatio=True,
            mask="auto",
        )

    c.setFont("DejaVuSans", 20)
    c.drawCentredString(width / 2.0, 586, "Department of")
    c.drawCentredString(width / 2.0, 558, "Electrical & Electronics Engineering")

    c.setFont("DejaVuSans-Bold", 17)
    c.drawCentredString(width / 2.0, 522, "Abdullah Gül University")

    c.setFont("DejaVuSans", 13)
    c.drawCentredString(
        width / 2.0, 466, "EE4005: Nano- and Micro-Scale System Design (Fall 2026)"
    )

    c.setFont("DejaVuSans-Bold", 15)
    c.drawCentredString(
        width / 2.0, 428, "Assignment 7: Surface Plasmon Resonance Biosensor Simulator"
    )
    c.setFont("DejaVuSans", 11.5)
    c.drawCentredString(
        width / 2.0, 405, "Kretschmer Geometry — Human IgG / Anti-Human IgG Detection"
    )

    c.setFont("DejaVuSans-Bold", 12)
    c.drawCentredString(width / 2.0, 355, "Submitted on: 24.12.2026")

    c.drawCentredString(width / 2.0, 290, "Students:")
    c.drawCentredString(width / 2.0, 265, "Mohamed Oboda (2111011090)")
    c.drawCentredString(width / 2.0, 240, "Mert Solmaz (2311011039)")

    c.showPage()
    c.save()
    print(f"Generated clean cover page: {TARGET}")


if __name__ == "__main__":
    generate_cover()
