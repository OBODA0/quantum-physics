"""Pure typography and report formatting helpers for `fabsim`.

This module does not import Tkinter or `fabsim.gui`, so the CLI and the
headless tests can format output without the GUI module.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - typing only, avoids a runtime cycle
    from .gui import GuiResult

# Plain-text Unicode glyphs for subscripts and superscripts. Capital letters
# have no Unicode subscript form, so plain text falls back to a small capital
# (B -> U+0299, A -> U+1D00) while the Tkinter Text widget uses a smaller font
# plus a baseline offset for a true subscript.
_SUBSCRIPT_GLYPHS = {
    **dict(zip("0123456789", "₀₁₂₃₄₅₆₇₈₉")),
    "a": "ₐ",
    "e": "ₑ",
    "h": "ₕ",
    "i": "ᵢ",
    "j": "ⱼ",
    "k": "ₖ",
    "l": "ₗ",
    "m": "ₘ",
    "n": "ₙ",
    "o": "ₒ",
    "p": "ₚ",
    "r": "ᵣ",
    "s": "ₛ",
    "t": "ₜ",
    "u": "ᵤ",
    "v": "ᵥ",
    "x": "ₓ",
    "A": "ᴀ",
    "B": "ʙ",
}
_SUPERSCRIPT_GLYPHS = {
    **dict(zip("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")),
    "+": "⁺",
    "-": "⁻",
    "i": "ⁱ",
    "n": "ⁿ",
}
_MARK_RE = re.compile(r"(?P<mark>[_^])(?P<body>[A-Za-z0-9+-]+)")


def _typeset_base_text(text: str) -> str:
    """Replace ASCII unit and symbol spellings with their Unicode forms."""
    text = re.sub(r"\bH2O\b", "H₂O", text)
    text = re.sub(r"\bO2\b", "O₂", text)
    text = re.sub(r"(?<![A-Za-z])um(?![A-Za-z])", "µm", text)
    text = re.sub(r"(?<=\d) C\b", " °C", text)
    text = re.sub(r"(?<![A-Za-z])tau(?![A-Za-z])", "τ", text)
    return text


def _typography_segments(text: str) -> list[tuple[str, str | None]]:
    """Split raw notation into base, subscript and superscript runs.

    `_body` and `^body` mark subscripts and superscripts; the body runs until
    the next character outside letters, digits, plus or minus. The returned
    runs never include the marker characters themselves.
    """
    runs: list[tuple[str, str | None]] = []
    cursor = 0
    for match in _MARK_RE.finditer(text):
        base = text[cursor : match.start()]
        if base:
            runs.append((_typeset_base_text(base), None))
        body = match.group("body")
        kind = "sub" if match.group("mark") == "_" else "sup"
        runs.append((body, kind))
        cursor = match.end()
    tail = text[cursor:]
    if tail:
        runs.append((_typeset_base_text(tail), None))
    return runs


def typeset_text(text: str) -> str:
    """Return `text` with Unicode subscripts and superscripts for plain output."""
    pieces: list[str] = []
    for chunk, kind in _typography_segments(text):
        if kind is None:
            pieces.append(chunk)
        elif kind == "sub":
            pieces.append("".join(_SUBSCRIPT_GLYPHS.get(char, char) for char in chunk))
        else:
            pieces.append("".join(_SUPERSCRIPT_GLYPHS.get(char, char) for char in chunk))
    return "".join(pieces)


def format_sections_raw(result: "GuiResult") -> dict[str, str]:
    """Return the four output panels as raw ASCII heading-to-text pairs."""
    oxide_lines = [
        f"{result.thickness_nm:.1f} nm after {result.total_time_h:g} h",
        f"Regime: {result.oxidation_regime}",
        f"Constants: {result.oxidation_source}",
    ]
    oxide_lines.extend(f"Step: {line}" for line in result.oxidation_steps)

    profile_width = max(
        12,
        max(len(f"{sample.concentration_cm3:.4e}") for sample in result.profile),
    )
    profile_lines = [
        f"Species: {result.species}",
        "Constant-source erfc predeposition at "
        f"C_s = {result.surface_concentration_cm3:.3e} cm^-3",
        f"D = {result.diffusivity_cm2_per_s:.3e} cm^2/s, "
        f"Q = {result.dose_cm2:.3e} cm^-2",
        "",
        f"{'x (nm)':>10}  {'C (cm^-3)':<{profile_width}}  profile",
    ]
    denominator = result.surface_concentration_cm3
    for sample in result.profile:
        ratio = sample.concentration_cm3 / denominator if denominator > 0 else 0.0
        bar = "#" * max(0, min(20, int(round(ratio * 20))))
        profile_lines.append(
            f"{sample.x_nm:10.2f}  "
            f"{sample.concentration_cm3:>{profile_width}.4e}  {bar}"
        )

    junction_lines = [
        f"{result.junction_depth_nm:.2f} nm",
        f"where C(x) = C_B = {result.background_cm3:.3e} cm^-3",
    ]

    budget_lines = [
        f"(Dt)_eff = {result.thermal_dt_cm2:.4e} cm^2",
        f"sqrt((Dt)_eff) = {result.thermal_diffusion_length_nm:.2f} nm",
    ]
    budget_lines.extend(f"Step: {line}" for line in result.thermal_steps)

    return {
        "Oxide thickness": "\n".join(oxide_lines),
        "Dopant profile": "\n".join(profile_lines),
        "Junction depth": "\n".join(junction_lines),
        "Thermal budget": "\n".join(budget_lines),
    }


def format_sections(result: "GuiResult") -> dict[str, str]:
    """Return the four output panels as heading-to-typographic-text pairs."""
    return {
        heading: typeset_text(text)
        for heading, text in format_sections_raw(result).items()
    }


def format_report(result: "GuiResult") -> str:
    """Return the four outputs as one plain-text report."""
    sections = format_sections(result)
    return "\n\n".join(f"{heading}\n{text}" for heading, text in sections.items())
