"""Tkinter GUI for the Project II fabrication simulator.

The window takes the six input groups and shows four outputs:

1. Temperature T in degrees Celsius.
2. Duration t in hours, or an optional multi-step oxidation sequence.
3. Ambient, dry O2 or wet H2O.
4. Crystal orientation, (100) or (111).
5. Dopant species B, P or As and background concentration C_B.
6. Initial oxide x_i in nm or a time shift tau in hours.

The four outputs are oxide thickness, a dopant profile table, junction depth
and the thermal budget. Oxidation uses the D04 s13 table row when the
ambient and temperature are tabulated and falls back to the D04 s16 Table 6.2
Arrhenius fit over 700-1200 C otherwise. The dopant profile is the
constant-source erfc predeposition branch from `fabsim.diffusion` at the
fixed surface concentration stated in `PREDEPOSITION_SURFACE_CONCENTRATION_CM3`,
and the thermal budget is the multi-step sum from `fabsim.drivein`.

The pure compute and format functions at the top of this module do not import
Tkinter and run headless. The Tkinter import is guarded so importing this
module or running `python -m fabsim --help` works without a display.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path
import queue
import sys
import threading
from typing import Any

from collections.abc import Mapping, Sequence

from . import __version__
from .diffusion import (
    ARRHENIUS_SOURCE,
    diffusivity,
    predeposition,
)
from .drivein import (
    THERMAL_BUDGET_SOURCE,
    thermal_budget,
)
from .format import (
    _typography_segments,
    format_report,
    format_sections,
    format_sections_raw,
    typeset_text,
)
from .oxidation import (
    NM_PER_UM,
    OxidationStep,
    oxidize_step,
    run_oxidation_sequence,
)
from .palette import (
    PALETTES,
    THEME_CHOICES,
    load_theme_preference,
    resolve_theme,
    save_theme_preference,
)
from .recipe import (
    AMBIENTS,
    DriveIn,
    OxidationLeg,
    Predeposition,
    Recipe,
    SPECIES,
)
from .study import (
    SWEEP_TARGETS,
    build_sweep_manifest,
    compare,
    format_compare_text,
    format_result_text,
    list_runs,
    load_run,
    parse_sweep_spec,
    provenance_text,
    run_recipe,
    save_run,
    sweep as study_sweep,
    write_csv,
    write_json,
)

try:  # Tkinter is optional so the compute path works on a headless machine.
    import tkinter as tk
    from tkinter import filedialog
    from tkinter import font as tkfont
    from tkinter import ttk
except ImportError:  # pragma: no cover - exercised by the blocked-import test
    tk = None
    filedialog = None
    tkfont = None
    ttk = None

# Fixed surface concentration for the GUI predeposition profile. Source:
# D05 s23-s24 boron worked example; constants.md section 4.7 gives
# C_s = 1.3e20 cm^-3 (the value in the Deck 05 example on research/p2-constants).
PREDEPOSITION_SURFACE_CONCENTRATION_CM3 = 1.3e20

PROFILE_SAMPLE_COUNT = 9

# Validity and assumption line shown at the bottom of each result panel.
PANEL_VALIDITY = {
    "Oxide thickness": (
        "Valid: Deal-Grove, 1 atm, 700-1200 C; (100) from (111) by 1.68. "
        "Source: Deal & Grove 1965, doi:10.1063/1.1713945; D04 s11-s16."
    ),
    "Dopant profile": (
        "Valid: intrinsic, C < n_i, 600-1200 C; constant-source erfc. "
        "Source: D05 s11-s12, s20; Plummer et al. 2000, Table 7.3."
    ),
    "Junction depth": (
        "Valid: 0 < C_B < C_s; intrinsic, 600-1200 C. "
        "Source: D05 s23-s24; Plummer et al. 2000, Table 7.3."
    ),
    "Thermal budget": (
        "Valid: intrinsic D(T), 600-1200 C. "
        "Source: D05 s22; Plummer et al. 2000, Table 7.3."
    ),
}

# Raised base font sizes; the font-scale control adds the same step to each.
BASE_FONT_SIZES = {
    "ui": 11,
    "ui_small": 9,
    "mono": 10,
    "mono_small": 8,
    "headline": 20,
}


def _insert_typeset(widget: "tk.Text", text: str, *, greek: bool = True) -> None:
    """Insert `text` into a Tk Text widget using `sub` and `sup` tags."""
    for chunk, kind in _typography_segments(text):
        if kind is None:
            widget.insert(tk.END, chunk if greek else chunk.replace("τ", "tau"))
        else:
            widget.insert(tk.END, chunk, kind)


def _configure_typography_tags(
    widget: "tk.Text",
    small_font: "tkfont.Font",
) -> None:
    """Give `sub` and `sup` tags a smaller font and a baseline offset."""
    widget.tag_configure("sub", font=small_font, offset=-3)
    widget.tag_configure("sup", font=small_font, offset=3)


def _fit_rich_label(label: "tk.Text", text: str, font: "tkfont.Font") -> None:
    """Size a rich Text label to at most about 240 px at the current font."""
    char_width = max(1, font.measure("0"))
    max_chars = max(12, min(36, int(240 / char_width)))
    natural = int(font.measure(text) / char_width) + 2
    width_chars = max(12, min(max_chars, natural))
    lines = max(
        1,
        min(3, math.ceil(font.measure(text) / max(1, width_chars * char_width))),
    )
    label.configure(
        width=width_chars,
        height=lines,
        wrap="word" if lines > 1 else "none",
    )


def _rich_label(
    parent: "tk.Widget",
    text: str,
    *,
    font: "tkfont.Font",
    small_font: "tkfont.Font",
    greek: bool = True,
    wraplength: int | None = None,
) -> "tk.Text":
    """Build a single-line Tk Text label that renders rich typography."""
    if tk is None or ttk is None or tkfont is None:  # pragma: no cover - GUI only
        raise RuntimeError("Tkinter is not available")
    style = ttk.Style()
    background = style.lookup("TFrame", "background") or parent.winfo_toplevel().cget(
        "background"
    )
    label = tk.Text(
        parent,
        height=1,
        width=16,
        wrap="word" if wraplength else "none",
        font=font,
        borderwidth=0,
        highlightthickness=0,
        background=background,
        cursor="arrow",
        takefocus=0,
        padx=0,
        pady=0,
        spacing1=0,
        spacing2=0,
        spacing3=0,
    )
    label._rich_text = text  # type: ignore[attr-defined]
    _fit_rich_label(label, text, font)
    _configure_typography_tags(label, small_font)
    _insert_typeset(label, text, greek=greek)
    label.configure(state="disabled")
    return label


@dataclass(frozen=True)
class GuiInputs:
    """Inputs of the six-parameter GUI form."""

    temperature_c: float = 1000.0
    duration_h: float = 1.0
    ambient: str = "dry"
    orientation: str = "100"
    rate_model: str = "table"
    species: str = "B"
    background_cm3: float = 1.0e16
    initial_oxide_nm: float | None = None
    tau_h: float | None = None
    sequence: str = ""


@dataclass(frozen=True)
class StepRow:
    """One oxidation leg in the GUI step table."""

    ambient: str
    temperature_c: float
    time_h: float


def build_recipe(
    *,
    name: str = "gui_recipe",
    oxidation_steps: tuple[StepRow, ...] = (),
    predeposition: Predeposition | None = None,
    drivein: DriveIn | None = None,
    background_cm3: float = 1.0e16,
    orientation: str = "100",
    rate_model: str = "table",
    initial_oxide_nm: float = 0.0,
    tau_override_h: float | None = None,
) -> Recipe:
    """Build a validated Recipe from GUI step-table values."""
    legs = tuple(
        OxidationLeg(row.ambient, row.temperature_c, row.time_h)
        for row in oxidation_steps
    )
    return Recipe(
        name=name,
        oxidation_steps=legs,
        predeposition=predeposition,
        drivein=drivein,
        background_cm3=background_cm3,
        orientation=orientation,
        rate_model=rate_model,
        initial_oxide_nm=initial_oxide_nm,
        tau_override_h=tau_override_h,
    )


def run_gui_recipe(recipe: Recipe) -> dict[str, Any]:
    """Run a Recipe through the same study path as the CLI."""
    return run_recipe(recipe)


def format_recipe_card(result: dict[str, Any]) -> tuple[str, str]:
    """Return a headline and one sentence for a workflow run result."""
    outputs = result["outputs"]
    oxidation = outputs.get("oxidation")
    if oxidation is not None:
        thickness = oxidation["final_thickness_nm"]
        headline = f"{thickness:.1f} nm"
        sentence = (
            f"Recipe {result['inputs']['name']} grows {thickness:.1f} nm of "
            f"oxide in {oxidation['total_time_h']:g} h on "
            f"({result['inputs']['orientation']}) silicon."
        )
        return headline, typeset_text(sentence)
    drive = outputs.get("drivein")
    if drive is not None:
        headline = f"{drive['junction_depth_nm']:.1f} nm"
        sentence = (
            f"Recipe {result['inputs']['name']} gives a drive-in junction depth "
            f"of {drive['junction_depth_nm']:.1f} nm at "
            f"C_B = {result['inputs']['background_cm3']:.3e} cm^-3."
        )
        return headline, typeset_text(sentence)
    predep = outputs.get("predeposition")
    if predep is not None:
        headline = f"{predep['diffusivity_cm2_per_s']:.3e} cm^2/s"
        sentence = (
            f"Recipe {result['inputs']['name']} gives a predeposition "
            f"diffusivity of {predep['diffusivity_cm2_per_s']:.3e} cm^2/s."
        )
        return headline, typeset_text(sentence)
    return "—", "Recipe has no oxidation or diffusion steps."


def format_recipe_panels(result: dict[str, Any]) -> dict[str, str]:
    """Return the four GUI panels for a workflow run result."""
    outputs = result["outputs"]
    oxidation = outputs.get("oxidation")
    if oxidation is not None:
        oxide_lines = [
            f"{oxidation['final_thickness_nm']:.4f} nm after "
            f"{oxidation['total_time_h']:g} h",
            f"Regime: {oxidation['regime']}",
        ]
        for index, leg in enumerate(oxidation["legs"], start=1):
            oxide_lines.append(
                f"Step {index}: {leg['ambient']} at "
                f"{leg['temperature_c']:g} C for {leg['time_h']:g} h, "
                f"{leg['start_thickness_nm']:.2f} to "
                f"{leg['thickness_nm']:.2f} nm, tau {leg['tau_h']:g} h"
            )
            oxide_lines.append(f"Source: {leg['source']}")
    else:
        oxide_lines = ["Not in recipe."]

    predep = outputs.get("predeposition")
    if predep is not None:
        profile_lines = [
            f"Species: {predep['species']}",
            f"Predeposition: {predep['temperature_c']:g} C for "
            f"{predep['time_s']:g} s",
            f"D = {predep['diffusivity_cm2_per_s']:.3e} cm^2/s",
            f"Regime: {predep['regime']}",
            f"Source: {predep['source']}",
        ]
        if predep.get("surface_cm3") is not None:
            profile_lines.insert(
                2, f"Surface C_s = {predep['surface_cm3']:.3e} cm^-3"
            )
        if predep.get("dose_cm2") is not None:
            profile_lines.append(f"Q = {predep['dose_cm2']:.3e} cm^-2")
    else:
        profile_lines = ["Not in recipe."]

    drive = outputs.get("drivein")
    if drive is not None:
        junction_lines = [
            f"{drive['junction_depth_nm']:.2f} nm",
            f"where C(x) = C_B = {result['inputs']['background_cm3']:.3e} cm^-3",
            f"Drive-in: {drive['temperature_c']:g} C for {drive['time_s']:g} s",
            f"C(0,t) = {drive['surface_cm3']:.3e} cm^-3",
            f"Source: {drive['source']}",
        ]
    elif predep is not None and predep.get("junction_depth_nm") is not None:
        junction_lines = [
            f"{predep['junction_depth_nm']:.2f} nm",
            f"where C(x) = C_B = {result['inputs']['background_cm3']:.3e} cm^-3",
            f"Source: {predep['source']}",
        ]
    else:
        junction_lines = ["Not in recipe."]

    budget = outputs.get("thermal_budget")
    if budget is not None:
        budget_lines = [
            f"(Dt)_eff = {budget['dt_eff_cm2']:.4e} cm^2",
            f"sqrt((Dt)_eff) = {budget['sqrt_dt_nm']:.2f} nm",
            f"Species: {budget['species']}",
            f"Source: {budget['source']}",
        ]
    else:
        budget_lines = ["Not in recipe."]

    sections = {
        "Oxide thickness": "\n".join(oxide_lines),
        "Dopant profile": "\n".join(profile_lines),
        "Junction depth": "\n".join(junction_lines),
        "Thermal budget": "\n".join(budget_lines),
    }
    for heading, line in PANEL_VALIDITY.items():
        sections[heading] = f"{sections[heading]}\n{line}"
    return sections


def _load_run_or_recipe_file(path: str | Path) -> dict[str, Any]:
    """Load a recipe or saved run JSON as a run_recipe result."""
    source = Path(path)
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {source}: {exc}") from exc
    if isinstance(data, dict) and data.get("kind") == "fabsim.saved_run":
        return load_run(source)["result"]
    if isinstance(data, dict) and "outputs" in data and "inputs" in data:
        return data
    return run_recipe(Recipe.from_dict(data))


def format_sweep_table(rows: Sequence[dict[str, Any]]) -> str:
    """Return a plain-text table for sweep rows, one row per line."""
    if not rows:
        return ""
    keys = sorted({str(key) for row in rows for key in row})
    if "target" in keys:
        keys.remove("target")
        keys.insert(0, "target")
    if "value" in keys:
        keys.remove("value")
        keys.insert(1 if "target" in keys else 0, "value")
    lines = [" | ".join(keys)]
    for row in rows:
        lines.append(" | ".join(str(row.get(key, "")) for key in keys))
    return "\n".join(lines)


def format_compare_table(diff: Mapping[str, Any]) -> str:
    """Return a side-by-side numeric table with relative differences."""
    meta_a = diff.get("a", {})
    meta_b = diff.get("b", {})
    lines = [
        "Compare A vs B",
        f"A: version={meta_a.get('version')} timestamp={meta_a.get('timestamp_utc')} "
        f"rate_model={meta_a.get('rate_model')}",
        f"B: version={meta_b.get('version')} timestamp={meta_b.get('timestamp_utc')} "
        f"rate_model={meta_b.get('rate_model')}",
        f"Identical: {diff.get('identical')}",
        f"Max abs diff: {diff.get('max_abs_diff'):.6g}",
        f"Changed outputs: {len(diff.get('changed', []))}",
        "",
        "path | a | b | diff | relative_diff",
    ]
    differences = diff.get("differences", {})
    for path in sorted(differences):
        entry = differences[path]
        lines.append(
            f"{path} | {entry.get('a')} | {entry.get('b')} | "
            f"{entry.get('diff')} | {entry.get('relative_diff')}"
        )
    if not differences:
        lines.append("No numeric outputs to compare.")
    return "\n".join(lines)


@dataclass(frozen=True)
class ProfileSample:
    """One row of the displayed dopant profile."""

    x_nm: float
    concentration_cm3: float


@dataclass(frozen=True)
class GuiResult:
    """Computed outputs shown in the four GUI panels."""

    # Oxidation output.
    thickness_nm: float
    total_time_h: float
    oxidation_regime: str
    oxidation_source: str
    oxidation_steps: tuple[str, ...]
    # Dopant profile output.
    species: str
    surface_concentration_cm3: float
    diffusivity_cm2_per_s: float
    dose_cm2: float
    profile: tuple[ProfileSample, ...]
    # Junction depth output.
    junction_depth_nm: float
    background_cm3: float
    # Thermal budget output.
    thermal_dt_cm2: float
    thermal_diffusion_length_nm: float
    thermal_steps: tuple[str, ...]


@dataclass(frozen=True)
class _ThermalLeg:
    ambient: str
    temperature_c: float
    duration_h: float


def _parse_sequence(text: str) -> tuple[_ThermalLeg, ...]:
    """Parse `ambient temperature_c hours; ...` into oxidation/diffusion legs."""
    legs: list[_ThermalLeg] = []
    for raw in text.split(";"):
        part = raw.strip()
        if not part:
            continue
        fields = part.split()
        if len(fields) != 3:
            raise ValueError(
                "sequence must list 'ambient temperature_c duration_h' legs "
                f"separated by ';'; got {part!r}"
            )
        ambient, temperature_text, duration_text = fields
        if ambient not in {"dry", "wet"}:
            raise ValueError(
                f"sequence ambient must be 'dry' or 'wet'; got {ambient!r}"
            )
        try:
            temperature_c = float(temperature_text)
            duration_h = float(duration_text)
        except ValueError as exc:
            raise ValueError(
                f"sequence temperature and duration must be numbers; got {part!r}"
            ) from exc
        if not math.isfinite(temperature_c):
            raise ValueError(
                f"sequence temperature must be finite; got {temperature_c!r}"
            )
        if not math.isfinite(duration_h) or duration_h < 0.0:
            raise ValueError(
                f"sequence duration must be finite and nonnegative; got {duration_h!r}"
            )
        legs.append(
            _ThermalLeg(
                ambient=ambient,
                temperature_c=temperature_c,
                duration_h=duration_h,
            )
        )
    if not legs:
        raise ValueError("sequence is empty")
    return tuple(legs)


def _format_leg_number(value: float) -> str:
    """Format a leg temperature or time without dropping input digits."""
    if float(value).is_integer() and abs(value) < 1e15:
        return str(int(value))
    return f"{value:.15g}"


def _thermal_legs(inputs: GuiInputs) -> tuple[_ThermalLeg, ...]:
    """Return the single-step leg or the parsed multi-step sequence."""
    if inputs.sequence.strip():
        return _parse_sequence(inputs.sequence)
    if not math.isfinite(inputs.duration_h) or inputs.duration_h < 0.0:
        raise ValueError(
            f"duration_h must be finite and nonnegative; got {inputs.duration_h!r}"
        )
    return (
        _ThermalLeg(
            ambient=inputs.ambient,
            temperature_c=inputs.temperature_c,
            duration_h=inputs.duration_h,
        ),
    )


def compute(inputs: GuiInputs | None = None) -> GuiResult:
    """Run the pure simulator path and return the four GUI outputs.

    No Tkinter or display is needed. Raises ValueError for invalid inputs or
    domain errors from the oxidation, diffusion and thermal-budget kernels.
    """
    if inputs is None:
        inputs = GuiInputs()
    if inputs.initial_oxide_nm is not None and inputs.tau_h is not None:
        raise ValueError("give either initial oxide x_i or tau, not both")

    legs = _thermal_legs(inputs)
    oxidation_steps = tuple(
        OxidationStep(
            ambient=leg.ambient,
            temperature_c=leg.temperature_c,
            duration_h=leg.duration_h,
            orientation=inputs.orientation,
            rate_model=inputs.rate_model,
        )
        for leg in legs
    )
    initial_thickness_um = (
        inputs.initial_oxide_nm / NM_PER_UM
        if inputs.initial_oxide_nm is not None
        else None
    )
    try:
        ox_result = run_oxidation_sequence(
            oxidation_steps,
            initial_thickness_um=initial_thickness_um,
            initial_tau_h=inputs.tau_h,
        )
    except ValueError as exc:
        if "not tabulated" in str(exc):
            raise ValueError(
                f"{exc}; choose rate model 'arrhenius' or a tabulated temperature"
            ) from exc
        raise

    # Thermal budget sums D(T) * t over every leg.
    budget_steps = [
        (leg.temperature_c, leg.duration_h * 3600.0) for leg in legs
    ]
    budget = thermal_budget(inputs.species, budget_steps)

    # Predeposition uses the accumulated Dt at the last leg's temperature:
    # t_eff = (Dt)_eff / D(T_last). For a single leg this is exactly t.
    last = legs[-1]
    D_last = diffusivity(inputs.species, last.temperature_c)
    effective_time_s = budget.Dt_cm2 / D_last
    predep = predeposition(
        last.temperature_c,
        effective_time_s,
        inputs.species,
        PREDEPOSITION_SURFACE_CONCENTRATION_CM3,
    )
    x_j_cm = predep.profile.junction_depth_cm(inputs.background_cm3)
    x_j_nm = x_j_cm * 1.0e7
    diffusion_length_nm = predep.profile.diffusion_length_cm * 1.0e7
    x_max_nm = max(2.0 * x_j_nm, 2.0 * diffusion_length_nm)
    if x_max_nm <= 0.0:
        x_max_nm = 100.0
    samples = tuple(
        ProfileSample(
            x_nm=x_max_nm * index / (PROFILE_SAMPLE_COUNT - 1),
            concentration_cm3=predep.profile.concentration_at(
                x_max_nm * index / (PROFILE_SAMPLE_COUNT - 1) * 1.0e-7
            ),
        )
        for index in range(PROFILE_SAMPLE_COUNT)
    )

    step_text = tuple(
        f"{step.step.ambient} at {step.step.temperature_c:g} C for "
        f"{step.elapsed_h:g} h: {step.start_thickness_um * NM_PER_UM:.1f} "
        f"to {step.end_thickness_um * NM_PER_UM:.1f} nm ({step.regime})"
        for step in ox_result.steps
    )
    thermal_text = tuple(
        f"{leg.temperature_c:g} C for {leg.duration_h:g} h"
        for leg in legs
    )
    return GuiResult(
        thickness_nm=ox_result.final_thickness_um * NM_PER_UM,
        total_time_h=ox_result.total_time_h,
        oxidation_regime=ox_result.regime,
        oxidation_source=ox_result.steps[-1].constants.source,
        oxidation_steps=step_text,
        species=predep.species,
        surface_concentration_cm3=predep.surface_concentration_cm3,
        diffusivity_cm2_per_s=predep.D_cm2_per_s,
        dose_cm2=predep.Q_cm2,
        profile=samples,
        junction_depth_nm=x_j_nm,
        background_cm3=inputs.background_cm3,
        thermal_dt_cm2=budget.Dt_cm2,
        thermal_diffusion_length_nm=budget.diffusion_length_cm * 1.0e7,
        thermal_steps=thermal_text,
    )


_AMBIENT_PLAIN = {"dry": "Dry O2", "wet": "Wet H2O"}


def format_result_card(
    result: GuiResult,
    inputs: GuiInputs,
) -> tuple[str, str]:
    """Return the headline number with units and one plain sentence."""
    headline = f"{result.thickness_nm:.1f} nm"
    if inputs.sequence.strip():
        sentence = (
            f"Oxide grows to {result.thickness_nm:.1f} nm in "
            f"{result.total_time_h:g} h on ({inputs.orientation}) silicon; "
            "the dopant profile and junction depth use the same thermal budget."
        )
    else:
        ambient = _AMBIENT_PLAIN.get(inputs.ambient, inputs.ambient)
        sentence = (
            f"{ambient} at {inputs.temperature_c:g} C for "
            f"{inputs.duration_h:g} h on ({inputs.orientation}) silicon grows "
            f"{result.thickness_nm:.1f} nm of oxide; the dopant profile and "
            "junction depth use the same thermal budget."
        )
    return headline, typeset_text(sentence)


def format_details(result: GuiResult) -> str:
    """Return the folded model-source and constants row text."""
    text = (
        f"Oxidation constants: {result.oxidation_source} | "
        f"Diffusion: {ARRHENIUS_SOURCE} | "
        "Predeposition: constant-source erfc at "
        f"C_s = {result.surface_concentration_cm3:.3e} cm^-3 (D05 s23-s24) | "
        f"Thermal budget: {THERMAL_BUDGET_SOURCE}"
    )
    return typeset_text(text)


def format_panels(result: GuiResult) -> dict[str, str]:
    """Return panel text with source strings folded out and validity lines in."""
    sections = format_sections_raw(result)
    oxide_lines = [
        line
        for line in sections["Oxide thickness"].splitlines()
        if not line.startswith("Constants:")
    ]
    sections["Oxide thickness"] = "\n".join(oxide_lines)
    for heading, line in PANEL_VALIDITY.items():
        sections[heading] = f"{sections[heading]}\n{line}"
    return sections


DEFAULT_INPUT_VALUES = {
    "temperature": "1000",
    "duration": "1",
    "sequence": "",
    "ambient": "dry",
    "orientation": "100",
    "rate_model": "table",
    "species": "B",
    "background": "1e16",
    "initial_oxide": "",
    "tau": "",
    "predep_enabled": False,
    "predep_species": "B",
    "predep_temp": "900",
    "predep_time": "600",
    "predep_surface": "1.3e20",
    "drivein_enabled": False,
    "drivein_temp": "1100",
    "drivein_time": "3600",
}

DRY_100NM_NAME = "Dry oxidation 100 nm at 1000 °C (100)"
WET_500NM_NAME = "Wet oxidation 500 nm at 1100 °C (100)"
DECK05_NAME = "Deck 05 boron predeposition + drive-in"

# The three worked cases from constants.md sections 4.1, 4.2 and 4.7-4.9.
PRESET_VALUES = {
    DRY_100NM_NAME: {
        **DEFAULT_INPUT_VALUES,
        "temperature": "1000",
        "duration": "2.8539",
        "ambient": "dry",
        "orientation": "100",
        "rate_model": "table",
    },
    WET_500NM_NAME: {
        **DEFAULT_INPUT_VALUES,
        "temperature": "1100",
        "duration": "0.6714",
        "ambient": "wet",
        "orientation": "100",
        "rate_model": "table",
    },
    DECK05_NAME: {
        **DEFAULT_INPUT_VALUES,
        "temperature": "1100",
        "duration": "1",
        "ambient": "dry",
        "orientation": "100",
        "rate_model": "arrhenius",
        "species": "B",
        "background": "1e16",
        "sequence": "dry 900 0.1666667; dry 1100 1",
        "predep_enabled": True,
        "predep_species": "B",
        "predep_temp": "900",
        "predep_time": "600",
        "predep_surface": "1.3e20",
        "drivein_enabled": True,
        "drivein_temp": "1100",
        "drivein_time": "3600",
    },
}

EXAMPLES = {
    "Default: dry 1000 °C for 1 h": dict(DEFAULT_INPUT_VALUES),
    "D04 wet-dry cycle: wet 920 1; dry 1000 1": {
        **DEFAULT_INPUT_VALUES,
        "orientation": "100",
        "sequence": "wet 920 1; dry 1000 1",
    },
    **PRESET_VALUES,
}


class Tooltip:
    """Small hover tooltip for a Tk widget."""

    def __init__(self, widget: "tk.Widget", text: str) -> None:
        self.widget = widget
        self.text = text
        self.tip: "tk.Toplevel | None" = None
        widget.tooltip_text = text  # type: ignore[attr-defined]
        widget.bind("<Enter>", self._show, add="+")
        widget.bind("<Leave>", self._hide, add="+")
        widget.bind("<ButtonPress>", self._hide, add="+")

    def _show(self, _event: "tk.Event | None" = None) -> None:
        if self.tip is not None or tk is None or ttk is None:
            return
        x = self.widget.winfo_rootx() + 16
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f"+{x}+{y}")
        ttk.Label(
            self.tip,
            text=self.text,
            padding=(6, 3),
            relief="solid",
            borderwidth=1,
            wraplength=320,
            takefocus=0,
        ).pack()

    def _hide(self, _event: "tk.Event | None" = None) -> None:
        if self.tip is not None:
            self.tip.destroy()
            self.tip = None


class FabricationGUI:
    """Tkinter window with six input groups and four output panels."""

    def __init__(self, root: "tk.Tk") -> None:
        if tk is None or ttk is None:  # pragma: no cover - guarded by launch_gui
            raise RuntimeError("Tkinter is not available")
        self.root = root
        self.root.title(f"Fabrication simulator (fabsim) {__version__}")
        self.root.geometry("1280x800")
        self.root.minsize(960, 640)
        if tkfont is None:  # pragma: no cover - guarded by launch_gui
            raise RuntimeError("Tkinter is not available")
        families = set(tkfont.families(root))

        def pick_family(candidates: tuple[str, ...]) -> str:
            for family in candidates:
                if family in families:
                    return family
            return "fixed"

        ui_family = pick_family(("DejaVu Sans", "Liberation Sans", "Noto Sans"))
        mono_family = pick_family(
            ("DejaVu Sans Mono", "Liberation Mono", "Noto Sans Mono")
        )
        self.greek = ui_family != "fixed"
        self.font_step = 0
        self.font_scale_percent: int | None = 100
        self.ui_font = tkfont.Font(
            root=root, family=ui_family, size=BASE_FONT_SIZES["ui"]
        )
        self.ui_small_font = tkfont.Font(
            root=root, family=ui_family, size=BASE_FONT_SIZES["ui_small"]
        )
        self.mono_font = tkfont.Font(
            root=root, family=mono_family, size=BASE_FONT_SIZES["mono"]
        )
        self.mono_small_font = tkfont.Font(
            root=root, family=mono_family, size=BASE_FONT_SIZES["mono_small"]
        )
        self.headline_font = tkfont.Font(
            root=root,
            family=ui_family,
            size=BASE_FONT_SIZES["headline"],
            weight="bold",
        )
        self.theme_preference = load_theme_preference()
        self.theme_name = resolve_theme(self.theme_preference)
        self.palette = PALETTES[self.theme_name]
        self.style = ttk.Style(root)
        self._configure_styles()

        self.theme_var = tk.StringVar(value=self.theme_preference)
        self.font_scale_var = tk.IntVar(value=100)
        self.temperature_var = tk.StringVar(value="1000")
        self.duration_var = tk.StringVar(value="1")
        self.sequence_var = tk.StringVar(value="")
        self.ambient_var = tk.StringVar(value="dry")
        self.orientation_var = tk.StringVar(value="100")
        self.rate_model_var = tk.StringVar(value="table")
        self.species_var = tk.StringVar(value="B")
        self.background_var = tk.StringVar(value="1e16")
        self.initial_oxide_var = tk.StringVar(value="")
        self.tau_var = tk.StringVar(value="")
        self.predep_enabled_var = tk.BooleanVar(value=False)
        self.predep_species_var = tk.StringVar(value="B")
        self.predep_temp_var = tk.StringVar(value="900")
        self.predep_time_var = tk.StringVar(value="600")
        self.predep_surface_var = tk.StringVar(value="1.3e20")
        self.drivein_enabled_var = tk.BooleanVar(value=False)
        self.drivein_temp_var = tk.StringVar(value="1100")
        self.drivein_time_var = tk.StringVar(value="3600")
        self.error_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="")
        self.headline_var = tk.StringVar(value="")
        self.sentence_var = tk.StringVar(value="")
        self.details_var = tk.StringVar(value="")
        self.section_texts: dict[str, "tk.Text"] = {}
        self.rich_labels: list["tk.Text"] = []
        self.tooltips: list[Tooltip] = []
        self.menus: dict[str, "tk.Menu"] = {}
        self.all_menus: list["tk.Menu"] = []
        self.last_result: GuiResult | None = None
        self.last_recipe: Recipe | None = None
        self.last_run_result: dict[str, Any] | None = None
        self.dialog: "tk.Toplevel | None" = None
        self.dialog_text_widget: "ttk.Label | None" = None
        self.oxidation_rows: list[dict[str, Any]] = []
        self.table_dirty = False
        self.recipe_name = "gui_recipe"
        self._syncing = False
        self._sequence_error: str | None = None
        self.sweep_dialog: "SweepDialog | None" = None
        self.extra_texts: list["tk.Text"] = []
        self.last_bundle: dict[str, Any] | None = None
        self.report_override: str | None = None
        self.saved_runs: list[dict[str, Any]] = []
        self.runs_store_dir: Path | None = None
        self._run_choice_map: dict[str, str] = {}
        self.sweep_rows: list[dict[str, Any]] | None = None
        self.sweep_spec: dict[str, Any] | None = None
        self.sweep_manifest: dict[str, Any] | None = None
        self.sweep_tab_done = True
        self.sweep_tab_error: str | None = None
        self._sweep_recipe: Recipe | None = None
        self._sweep_thread: threading.Thread | None = None
        self._sweep_queue: "queue.Queue[tuple[str, Any, Any]]" = queue.Queue()
        self.sweep_target_var = tk.StringVar(value="oxidation_temperature_c")
        self.sweep_start_var = tk.StringVar(value="900")
        self.sweep_stop_var = tk.StringVar(value="1100")
        self.sweep_steps_var = tk.StringVar(value="10")
        self.sweep_progress_var = tk.DoubleVar(value=0.0)
        self.sweep_status_var = tk.StringVar(value="Ready.")
        self.compare_a_var = tk.StringVar(value="")
        self.compare_b_var = tk.StringVar(value="")
        self.compare_summary_var = tk.StringVar(
            value="Choose two saved runs or the current recipe."
        )
        self.recent_runs_var = tk.StringVar(value="")
        self.runs_path_var = tk.StringVar(value="")
        self._build_layout()
        self._build_menubar()
        self._bind_shortcuts()
        for variable in (
            self.temperature_var,
            self.duration_var,
            self.ambient_var,
        ):
            variable.trace_add("write", self._sync_row0_from_legacy)
        self.sequence_var.trace_add("write", self._on_sequence_edit)
        self.set_oxidation_rows(
            [("dry", self.temperature_var.get(), self.duration_var.get())]
        )
        self._apply_theme()
        self._name_controls()
        self.update_outputs()
        self.root.after_idle(self._focus_first_input)

    def _configure_styles(self) -> None:
        """Map the active palette onto ttk styles and Tk option defaults."""
        palette = self.palette
        if "clam" in self.style.theme_names():
            self.style.theme_use("clam")
        self.style.configure(
            ".",
            background=palette.window_bg,
            foreground=palette.text_fg,
            fieldbackground=palette.text_bg,
            bordercolor=palette.border,
            focuscolor=palette.focus_ring,
            troughcolor=palette.panel_bg,
            selectbackground=palette.selection_bg,
            selectforeground=palette.selection_fg,
            font=self.ui_font,
        )
        for name in ("TFrame", "TLabelframe"):
            self.style.configure(
                name,
                background=palette.window_bg,
                bordercolor=palette.border,
                lightcolor=palette.panel_bg,
                darkcolor=palette.border,
            )
        self.style.configure(
            "TLabel",
            background=palette.window_bg,
            foreground=palette.text_fg,
            font=self.ui_font,
        )
        self.style.configure(
            "TLabelframe.Label",
            background=palette.window_bg,
            foreground=palette.text_fg,
            font=self.ui_font,
        )
        self.style.configure(
            "TButton",
            background=palette.button_bg,
            foreground=palette.button_fg,
            bordercolor=palette.border,
            focuscolor=palette.focus_ring,
            lightcolor=palette.panel_bg,
            darkcolor=palette.border,
            padding=(6, 3),
            font=self.ui_font,
            relief="raised",
        )
        self.style.map(
            "TButton",
            background=[
                ("active", palette.active_bg),
                ("pressed", palette.active_bg),
                ("disabled", palette.button_bg),
            ],
            foreground=[
                ("active", palette.active_fg),
                ("disabled", palette.disabled_fg),
            ],
            bordercolor=[("focus", palette.focus_ring)],
            lightcolor=[("focus", palette.focus_ring)],
            darkcolor=[("focus", palette.focus_ring)],
            focuscolor=[("focus", palette.focus_ring)],
        )
        self.style.configure(
            "TEntry",
            fieldbackground=palette.text_bg,
            foreground=palette.text_fg,
            bordercolor=palette.border,
            insertcolor=palette.text_fg,
            lightcolor=palette.panel_bg,
            darkcolor=palette.border,
            focuscolor=palette.focus_ring,
            selectbackground=palette.selection_bg,
            selectforeground=palette.selection_fg,
            padding=(4, 2),
            font=self.ui_font,
        )
        self.style.map(
            "TEntry",
            fieldbackground=[
                ("readonly", palette.panel_bg),
                ("disabled", palette.panel_bg),
            ],
            foreground=[("disabled", palette.disabled_fg)],
            bordercolor=[("focus", palette.focus_ring)],
            lightcolor=[("focus", palette.focus_ring)],
            darkcolor=[("focus", palette.focus_ring)],
            focuscolor=[("focus", palette.focus_ring)],
        )
        self.style.configure(
            "TCombobox",
            fieldbackground=palette.text_bg,
            background=palette.button_bg,
            foreground=palette.text_fg,
            arrowcolor=palette.text_fg,
            bordercolor=palette.border,
            lightcolor=palette.panel_bg,
            darkcolor=palette.border,
            focuscolor=palette.focus_ring,
            selectbackground=palette.selection_bg,
            selectforeground=palette.selection_fg,
            padding=(4, 2),
            font=self.ui_font,
        )
        self.style.map(
            "TCombobox",
            fieldbackground=[
                ("readonly", palette.text_bg),
                ("disabled", palette.panel_bg),
            ],
            foreground=[("disabled", palette.disabled_fg)],
            background=[("active", palette.active_bg)],
            arrowcolor=[("disabled", palette.disabled_fg)],
            bordercolor=[("focus", palette.focus_ring)],
            lightcolor=[("focus", palette.focus_ring)],
            darkcolor=[("focus", palette.focus_ring)],
            focuscolor=[("focus", palette.focus_ring)],
        )
        self.style.configure(
            "TCheckbutton",
            background=palette.window_bg,
            foreground=palette.text_fg,
            focuscolor=palette.focus_ring,
            indicatorcolor=palette.text_bg,
            font=self.ui_font,
        )
        self.style.map(
            "TCheckbutton",
            background=[("active", palette.window_bg)],
            foreground=[("disabled", palette.disabled_fg)],
            indicatorcolor=[
                ("selected", palette.accent),
                ("disabled", palette.border),
            ],
            focuscolor=[("focus", palette.focus_ring)],
        )
        self.style.configure(
            "TProgressbar",
            background=palette.accent,
            troughcolor=palette.panel_bg,
            bordercolor=palette.border,
            lightcolor=palette.accent,
            darkcolor=palette.accent,
        )
        self.style.configure(
            "TScrollbar",
            background=palette.button_bg,
            troughcolor=palette.panel_bg,
            bordercolor=palette.border,
            arrowcolor=palette.text_fg,
            lightcolor=palette.button_bg,
            darkcolor=palette.border,
        )
        self.style.configure("TSeparator", background=palette.border)
        self.style.configure(
            "TNotebook",
            background=palette.window_bg,
            bordercolor=palette.border,
            tabmargins=(2, 2, 2, 0),
        )
        self.style.configure(
            "TNotebook.Tab",
            background=palette.button_bg,
            foreground=palette.button_fg,
            padding=(10, 4),
            font=self.ui_font,
        )
        self.style.map(
            "TNotebook.Tab",
            background=[
                ("selected", palette.panel_bg),
                ("active", palette.active_bg),
            ],
            foreground=[
                ("selected", palette.text_fg),
                ("active", palette.active_fg),
            ],
        )
        self.root.option_add("*Menu.background", palette.menu_bg)
        self.root.option_add("*Menu.foreground", palette.menu_fg)
        self.root.option_add("*Menu.activeBackground", palette.menu_active_bg)
        self.root.option_add("*Menu.activeForeground", palette.menu_active_fg)
        self.root.option_add("*Menu.disabledForeground", palette.disabled_fg)
        self.root.option_add("*TCombobox*Listbox.background", palette.text_bg)
        self.root.option_add("*TCombobox*Listbox.foreground", palette.text_fg)
        self.root.option_add(
            "*TCombobox*Listbox.selectBackground", palette.selection_bg
        )
        self.root.option_add(
            "*TCombobox*Listbox.selectForeground", palette.selection_fg
        )

    def _style_text_widget(
        self,
        widget: "tk.Text",
        *,
        background: str | None = None,
        border: bool = True,
    ) -> None:
        palette = self.palette
        widget.configure(
            background=background or palette.text_bg,
            foreground=palette.text_fg,
            insertbackground=palette.text_fg,
            selectbackground=palette.selection_bg,
            selectforeground=palette.selection_fg,
            highlightbackground=palette.border,
            highlightcolor=palette.focus_ring,
            highlightthickness=1 if border else 0,
        )

    def _configure_menus(self) -> None:
        palette = self.palette
        for menu in self.all_menus:
            try:
                menu.configure(
                    background=palette.menu_bg,
                    foreground=palette.menu_fg,
                    activebackground=palette.menu_active_bg,
                    activeforeground=palette.menu_active_fg,
                    disabledforeground=palette.disabled_fg,
                    selectcolor=palette.accent,
                    activeborderwidth=0,
                    borderwidth=0,
                )
            except tk.TclError:  # pragma: no cover - closed menu
                pass

    def _apply_theme(self) -> None:
        """Resolve and apply the current theme preference."""
        self.theme_name = resolve_theme(self.theme_preference)
        self.palette = PALETTES[self.theme_name]
        self._configure_styles()
        self.root.configure(background=self.palette.window_bg)
        self._configure_menus()
        if hasattr(self, "theme_var"):
            self.theme_var.set(self.theme_preference)
        if hasattr(self, "theme_toggle_button"):
            self.theme_toggle_button.configure(
                text=f"Theme: {self.theme_preference.title()}"
            )
        if hasattr(self, "error_label"):
            self.error_label.configure(
                foreground=self.palette.error_fg,
                background=self.palette.window_bg,
            )
        if hasattr(self, "status_label"):
            self.status_label.configure(
                foreground=self.palette.muted_fg,
                background=self.palette.window_bg,
            )
        if hasattr(self, "font_scale_label"):
            self.font_scale_label.configure(foreground=self.palette.muted_fg)
        if hasattr(self, "inputs_canvas"):
            self.inputs_canvas.configure(
                background=self.palette.window_bg,
                highlightbackground=self.palette.border,
                highlightcolor=self.palette.focus_ring,
            )
        for widget in getattr(self, "rich_labels", []):
            try:
                self._style_text_widget(
                    widget, background=self.palette.window_bg, border=False
                )
            except tk.TclError:  # pragma: no cover - destroyed widget
                pass
        for widget in getattr(self, "section_texts", {}).values():
            try:
                self._style_text_widget(widget)
            except tk.TclError:  # pragma: no cover - destroyed widget
                pass
        for widget in getattr(self, "extra_texts", []):
            try:
                self._style_text_widget(widget)
            except tk.TclError:  # pragma: no cover - destroyed widget
                pass
        if getattr(self, "dialog", None) is not None:
            try:
                self.dialog.configure(background=self.palette.window_bg)
            except tk.TclError:  # pragma: no cover - closed dialog
                pass
        if getattr(self, "sweep_dialog", None) is not None:
            try:
                self.sweep_dialog.apply_theme(self.palette)
            except tk.TclError:  # pragma: no cover - closed dialog
                pass

    def set_theme(self, preference: str) -> str:
        """Apply light, dark or system and remember the choice."""
        if preference not in THEME_CHOICES:
            return self.theme_name
        self.theme_preference = preference
        save_theme_preference(preference)
        self._apply_theme()
        return self.theme_name

    def cycle_theme(self) -> str:
        """Cycle light, dark and system from the toolbar or Ctrl+Shift+T."""
        order = ("light", "dark", "system")
        current = (
            order.index(self.theme_preference)
            if self.theme_preference in order
            else 2
        )
        return self.set_theme(order[(current + 1) % len(order)])

    def _apply_font_sizes(self) -> None:
        step = self.font_step
        percent = self.font_scale_percent
        for attr, base_key in (
            ("ui_font", "ui"),
            ("ui_small_font", "ui_small"),
            ("mono_font", "mono"),
            ("mono_small_font", "mono_small"),
            ("headline_font", "headline"),
        ):
            if percent is not None and step == 0:
                size = max(
                    6, int(BASE_FONT_SIZES[base_key] * percent / 100.0 + 0.5)
                )
            else:
                size = max(6, BASE_FONT_SIZES[base_key] + step)
            getattr(self, attr).configure(size=size)
        self._configure_styles()
        for widget in getattr(self, "rich_labels", []):
            _fit_rich_label(
                widget,
                getattr(widget, "_rich_text", widget.get("1.0", "end-1c")),
                self.ui_font,
            )
        if hasattr(self, "font_scale_label"):
            label = (
                f"{self.font_scale_percent}%"
                if self.font_scale_percent is not None and self.font_step == 0
                else "custom"
            )
            self.font_scale_label.configure(text=f"Font scale: {label}")

    def set_font_scale(self, percent: int) -> int:
        """Set 100, 125 or 150 percent text scale and return UI size."""
        if percent not in (100, 125, 150):
            raise ValueError("font scale must be 100, 125 or 150 percent")
        self.font_step = 0
        self.font_scale_percent = percent
        self.font_scale_var.set(percent)
        self._apply_font_sizes()
        return int(self.ui_font.cget("size"))

    def increase_font(self) -> int:
        """Raise the font scale one step and return the UI font size."""
        if self.font_scale_percent is not None:
            self.font_step = int(self.ui_font.cget("size")) - BASE_FONT_SIZES["ui"]
            self.font_scale_percent = None
        self.font_step = min(self.font_step + 1, 12)
        self._apply_font_sizes()
        return int(self.ui_font.cget("size"))

    def decrease_font(self) -> int:
        """Lower the font scale one step and return the UI font size."""
        if self.font_scale_percent is not None:
            self.font_step = int(self.ui_font.cget("size")) - BASE_FONT_SIZES["ui"]
            self.font_scale_percent = None
        self.font_step = max(self.font_step - 1, -3)
        self._apply_font_sizes()
        return int(self.ui_font.cget("size"))

    def reset_font(self) -> int:
        """Return the font scale to its base size."""
        self.font_step = 0
        self.font_scale_percent = 100
        if hasattr(self, "font_scale_var"):
            self.font_scale_var.set(100)
        self._apply_font_sizes()
        return int(self.ui_font.cget("size"))

    def _set_accessible(self, widget: "tk.Widget", name: str) -> None:
        """Attach a readable name and make interactive widgets focusable."""
        widget.accessible_name = name  # type: ignore[attr-defined]
        try:
            widget.configure(takefocus=True)
        except tk.TclError:  # pragma: no cover - non-focusable widget
            pass

    def _add_tooltip(self, widget: "tk.Widget", text: str) -> None:
        self.tooltips.append(Tooltip(widget, text))

    def _build_layout(self) -> None:
        toolbar = ttk.Frame(self.root, padding=(8, 4))
        toolbar.pack(side=tk.TOP, fill=tk.X)
        ttk.Label(toolbar, text="Appearance", takefocus=0).pack(
            side=tk.LEFT, padx=(0, 6)
        )
        self.theme_toggle_button = ttk.Button(
            toolbar, text="Theme: System", command=self.cycle_theme
        )
        self.theme_toggle_button.pack(side=tk.LEFT)
        self._set_accessible(self.theme_toggle_button, "Toggle theme")
        self._add_tooltip(
            self.theme_toggle_button,
            "Cycle light, dark and system themes (Ctrl+Shift+T).",
        )
        self.font_scale_label = ttk.Label(
            toolbar, text="Font scale: 100%", takefocus=0
        )
        self.font_scale_label.pack(side=tk.LEFT, padx=(12, 0))

        self.notebook = ttk.Notebook(self.root)
        self.notebook.configure(takefocus=0)
        self.notebook.pack(
            side=tk.TOP, fill=tk.BOTH, expand=True, padx=0, pady=(0, 4)
        )
        recipe_tab = ttk.Frame(self.notebook)
        self.recipe_tab = recipe_tab
        self.notebook.add(recipe_tab, text="Recipe")

        inputs_outer = ttk.LabelFrame(
            recipe_tab, text="Inputs", padding=(4, 4)
        )
        inputs_outer.pack(side=tk.LEFT, fill=tk.Y, padx=6, pady=8)
        self.inputs_canvas = tk.Canvas(
            inputs_outer,
            width=300,
            highlightthickness=0,
            borderwidth=0,
        )
        self.inputs_scrollbar = ttk.Scrollbar(
            inputs_outer,
            orient="vertical",
            command=self.inputs_canvas.yview,
        )
        self.inputs_canvas.configure(yscrollcommand=self.inputs_scrollbar.set)
        self.inputs_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.inputs_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        inputs = ttk.Frame(self.inputs_canvas, padding=(8, 4))
        self.inputs_inner = inputs
        self._inputs_window_id = self.inputs_canvas.create_window(
            (0, 0), window=inputs, anchor="nw"
        )
        inputs.bind("<Configure>", self._on_inputs_configure)
        self.inputs_canvas.bind("<Configure>", self._on_inputs_canvas_configure)

        def add_group(title: str) -> ttk.Frame:
            frame = ttk.LabelFrame(inputs, text=title, padding=(8, 4))
            frame.pack(fill=tk.X, pady=(0, 6))
            return frame

        def add_label(
            parent: "tk.Widget",
            text: str,
            tip: str,
            *,
            rich: bool = False,
        ) -> "tk.Widget":
            if rich:
                widget: tk.Widget = _rich_label(
                    parent,
                    text,
                    font=self.ui_font,
                    small_font=self.ui_small_font,
                    greek=self.greek,
                )
                self.rich_labels.append(widget)
                widget.accessible_name = text  # type: ignore[attr-defined]
            else:
                widget = ttk.Label(
                    parent, text=text, wraplength=250, takefocus=0
                )
            widget.pack(anchor="w", pady=(2, 0))
            self._add_tooltip(widget, tip)
            return widget

        # 1. Temperature and rate model.
        group = add_group("1. Temperature, rate")
        add_label(
            group,
            "Temperature T (°C)",
            "Process temperature T in degrees Celsius. The table model needs "
            "an exact D04 s13 row; the Arrhenius model covers 700-1200 °C.",
        )
        self.temperature_entry = ttk.Entry(
            group, textvariable=self.temperature_var, width=16
        )
        self.temperature_entry.pack(anchor="w")
        self._add_tooltip(
            self.temperature_entry,
            "Temperature T in °C; 1000 °C dry on (100) gives 49.1 nm after 1 h.",
        )
        add_label(
            group,
            "Rate model",
            "Rate-constant source: table uses D04 s13 (111) rows with "
            "tabulated tau; arrhenius uses D04 s16 Table 6.2 fits with tau = 0 "
            "unless initial oxide is set.",
        )
        self.rate_model_combo = ttk.Combobox(
            group,
            textvariable=self.rate_model_var,
            values=["table", "arrhenius"],
            state="readonly",
            width=12,
        )
        self.rate_model_combo.pack(anchor="w")
        self._add_tooltip(
            self.rate_model_combo,
            "Rate model selector, matching the CLI --rate-model choice.",
        )

        # 2. Duration or multi-step sequence.
        group = add_group("2. Duration, sequence")
        add_label(
            group,
            "Duration t (h)",
            "Duration t in hours for a single-step run; ignored when the "
            "sequence field is filled.",
        )
        self.duration_entry = ttk.Entry(
            group, textvariable=self.duration_var, width=16
        )
        self.duration_entry.pack(anchor="w")
        self._add_tooltip(self.duration_entry, "Duration t in hours.")
        add_label(
            group,
            "Sequence: ambient T h; ...",
            "Optional multi-step sequence; each leg lists ambient (dry or "
            "wet), temperature in °C and duration in hours, separated by "
            "semicolons. Example: wet 920 1; dry 1000 1.",
        )
        self.sequence_entry = ttk.Entry(
            group, textvariable=self.sequence_var, width=24
        )
        self.sequence_entry.pack(anchor="w")
        self._add_tooltip(
            self.sequence_entry,
            "Multi-step oxidation sequence, for example wet 920 1; dry 1000 1.",
        )

        # 2b. Editable oxidation step table.
        group = add_group("2b. Oxidation steps")
        ttk.Label(
            group,
            text="Ambient   T (°C)    t (h)",
            font=self.ui_small_font,
            wraplength=240,
            takefocus=0,
        ).pack(anchor="w")
        self.oxidation_rows_frame = ttk.Frame(group)
        self.oxidation_rows_frame.pack(fill=tk.X)
        self.add_step_button = ttk.Button(
            group,
            text="Add oxidation step",
            command=lambda: self.add_oxidation_row(),
        )
        self.add_step_button.pack(fill=tk.X, pady=(2, 0))
        self._add_tooltip(
            self.add_step_button,
            "Append another oxidation leg row to the step table.",
        )

        # 2c. Explicit predeposition and drive-in rows.
        group = add_group("2c. Predeposition, drive-in")
        self.predep_enabled_check = ttk.Checkbutton(
            group,
            text="Include predeposition",
            variable=self.predep_enabled_var,
            command=self._on_workflow_edit,
        )
        self.predep_enabled_check.pack(anchor="w")
        predep_row = ttk.Frame(group)
        predep_row.pack(fill=tk.X)
        self.predep_species_combo = ttk.Combobox(
            predep_row,
            textvariable=self.predep_species_var,
            values=list(SPECIES),
            state="readonly",
            width=4,
        )
        self.predep_species_combo.pack(side=tk.LEFT)
        self.predep_temp_entry = ttk.Entry(
            predep_row, textvariable=self.predep_temp_var, width=6
        )
        self.predep_temp_entry.pack(side=tk.LEFT, padx=(2, 0))
        self.predep_time_entry = ttk.Entry(
            predep_row, textvariable=self.predep_time_var, width=7
        )
        self.predep_time_entry.pack(side=tk.LEFT, padx=(2, 0))
        self.predep_surface_entry = ttk.Entry(
            predep_row, textvariable=self.predep_surface_var, width=8
        )
        self.predep_surface_entry.pack(side=tk.LEFT, padx=(2, 0))
        ttk.Label(
            group,
            text="species, T (°C), t (s), C_s (cm^-3)",
            font=self.ui_small_font,
            wraplength=240,
            takefocus=0,
        ).pack(anchor="w")
        self.drivein_enabled_check = ttk.Checkbutton(
            group,
            text="Include drive-in",
            variable=self.drivein_enabled_var,
            command=self._on_workflow_edit,
        )
        self.drivein_enabled_check.pack(anchor="w")
        drivein_row = ttk.Frame(group)
        drivein_row.pack(fill=tk.X)
        self.drivein_temp_entry = ttk.Entry(
            drivein_row, textvariable=self.drivein_temp_var, width=6
        )
        self.drivein_temp_entry.pack(side=tk.LEFT)
        self.drivein_time_entry = ttk.Entry(
            drivein_row, textvariable=self.drivein_time_var, width=7
        )
        self.drivein_time_entry.pack(side=tk.LEFT, padx=(2, 0))
        ttk.Label(
            group,
            text="drive-in T (°C), t (s)",
            font=self.ui_small_font,
            wraplength=240,
            takefocus=0,
        ).pack(anchor="w")

        # 3. Ambient.
        group = add_group("3. Ambient")
        add_label(
            group,
            "Ambient",
            "Oxidation ambient: dry O2 or wet H2O at 1 atm.",
        )
        self.ambient_combo = ttk.Combobox(
            group,
            textvariable=self.ambient_var,
            values=["dry", "wet"],
            state="readonly",
            width=10,
        )
        self.ambient_combo.pack(anchor="w")
        self._add_tooltip(self.ambient_combo, "Ambient: dry O2 or wet H2O.")

        # 4. Orientation.
        group = add_group("4. Orientation")
        add_label(
            group,
            "Orientation",
            "Silicon crystal orientation: (100) or (111). Tabulated constants "
            "are (111); (100) applies the 1.68 factor.",
        )
        self.orientation_combo = ttk.Combobox(
            group,
            textvariable=self.orientation_var,
            values=["100", "111"],
            state="readonly",
            width=10,
        )
        self.orientation_combo.pack(anchor="w")
        self._add_tooltip(
            self.orientation_combo,
            "Crystal orientation: (100) or (111).",
        )

        # 5. Dopant species and background concentration.
        group = add_group("5. Dopant, background")
        add_label(
            group,
            "Species",
            "Dopant species B, P or As; intrinsic diffusivity from D05 s20 "
            "and Plummer Table 7.3.",
        )
        self.species_combo = ttk.Combobox(
            group,
            textvariable=self.species_var,
            values=["B", "P", "As"],
            state="readonly",
            width=10,
        )
        self.species_combo.pack(anchor="w")
        self._add_tooltip(self.species_combo, "Dopant species: B, P or As.")
        add_label(
            group,
            "Background C_B (cm^-3)",
            "Background concentration C_B in cm^-3 where the profile equals "
            "the substrate, C(x) = C_B.",
            rich=True,
        )
        self.background_entry = ttk.Entry(
            group, textvariable=self.background_var, width=16
        )
        self.background_entry.pack(anchor="w")
        self._add_tooltip(
            self.background_entry,
            "Background concentration C_B in cm^-3, for example 1e16.",
        )

        # 6. Initial oxide or time shift.
        group = add_group("6. Initial oxide, tau")
        add_label(
            group,
            "x_i (nm), blank to skip",
            "Initial oxide thickness x_i in nm; blank skips it. Sets tau = "
            "(x_i^2 + A x_i)/B and overrides the tabulated tau.",
            rich=True,
        )
        self.initial_oxide_entry = ttk.Entry(
            group, textvariable=self.initial_oxide_var, width=16
        )
        self.initial_oxide_entry.pack(anchor="w")
        self._add_tooltip(
            self.initial_oxide_entry,
            "Initial oxide x_i in nm; blank skips it.",
        )
        add_label(
            group,
            "tau (h), blank for tabulated tau",
            "Deal-Grove time shift tau in hours; blank uses the tabulated tau "
            "for the table model or 0 for Arrhenius.",
            rich=True,
        )
        self.tau_entry = ttk.Entry(group, textvariable=self.tau_var, width=16)
        self.tau_entry.pack(anchor="w")
        self._add_tooltip(
            self.tau_entry,
            "Time shift tau in hours; blank for the tabulated value.",
        )

        button_row = ttk.Frame(inputs)
        button_row.pack(fill=tk.X, pady=(4, 4))
        self.compute_button = ttk.Button(
            button_row, text="Compute", command=self.update_outputs
        )
        self.compute_button.pack(fill=tk.X, pady=(0, 4))
        self.reset_button = ttk.Button(
            button_row, text="Reset", command=self.reset_inputs
        )
        self.reset_button.pack(fill=tk.X)
        self.copy_button = ttk.Button(
            inputs, text="Copy report", command=self.copy_report
        )
        self.copy_button.pack(fill=tk.X, pady=(0, 4))
        self.error_label = ttk.Label(
            inputs,
            textvariable=self.error_var,
            foreground=self.palette.error_fg,
            wraplength=240,
            takefocus=0,
        )
        self.error_label.pack(anchor="w")
        self.status_label = ttk.Label(
            inputs,
            textvariable=self.status_var,
            foreground=self.palette.muted_fg,
            wraplength=240,
            takefocus=0,
        )
        self.status_label.pack(anchor="w")

        right = ttk.Frame(recipe_tab)
        self.right_frame = right
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=6, pady=4)
        right.bind("<Configure>", self._on_right_configure)

        card = ttk.LabelFrame(right, text="Result", padding=(12, 4))
        card.pack(fill=tk.X, pady=(0, 4))
        self.headline_label = ttk.Label(
            card,
            textvariable=self.headline_var,
            font=self.headline_font,
            takefocus=0,
        )
        self.headline_label.pack(anchor="w")
        self.sentence_label = ttk.Label(
            card,
            textvariable=self.sentence_var,
            wraplength=780,
            justify="left",
            takefocus=0,
        )
        self.sentence_label.pack(anchor="w", pady=(2, 0))

        details = ttk.LabelFrame(right, text="Details", padding=(8, 2))
        details.pack(fill=tk.X, pady=(0, 4))
        self.details_label = ttk.Label(
            details,
            textvariable=self.details_var,
            wraplength=780,
            justify="left",
            takefocus=0,
        )
        self.details_label.pack(anchor="w")

        outputs = ttk.Frame(right)
        outputs.pack(fill=tk.BOTH, expand=True)
        outputs.columnconfigure(0, weight=1, uniform="output")
        outputs.columnconfigure(1, weight=1, uniform="output")
        outputs.rowconfigure(0, weight=1, uniform="output")
        outputs.rowconfigure(1, weight=1, uniform="output")

        headings = (
            "Oxide thickness",
            "Dopant profile",
            "Junction depth",
            "Thermal budget",
        )
        for index, heading in enumerate(headings):
            frame = ttk.LabelFrame(outputs, text=heading, padding=6)
            frame.grid(
                row=index // 2,
                column=index % 2,
                sticky="nsew",
                padx=4,
                pady=4,
            )
            text = tk.Text(
                frame,
                width=1,
                height=3,
                wrap="word",
                font=self.mono_font,
                takefocus=0,
            )
            scrollbar = ttk.Scrollbar(
                frame,
                orient="vertical",
                command=text.yview,
                takefocus=0,
            )
            text.configure(yscrollcommand=scrollbar.set)
            _configure_typography_tags(text, self.mono_small_font)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            text.configure(state="disabled")
            text.accessible_name = f"{heading} output"  # type: ignore[attr-defined]
            self.section_texts[heading] = text
        self._build_sweep_tab()
        self._build_compare_tab()
        self._build_report_tab()
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        self._bind_focus_scroll(self.inputs_inner)

    # ------------------------------------------------------------------
    # Workspace tabs: Sweep, Compare and Report
    # ------------------------------------------------------------------

    def _make_scrolled_text(
        self,
        parent: "tk.Widget",
        *,
        height: int,
        wrap: str = "word",
    ) -> "tk.Text":
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True)
        text = tk.Text(
            frame,
            height=height,
            width=1,
            wrap=wrap,
            font=self.mono_font,
            takefocus=0,
        )
        scrollbar = ttk.Scrollbar(
            frame, orient="vertical", command=text.yview, takefocus=0
        )
        text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        text.configure(state="disabled")
        self.extra_texts.append(text)
        return text

    def _set_text(self, widget: "tk.Text", text: str) -> None:
        widget.configure(state="normal")
        widget.delete("1.0", tk.END)
        widget.insert("1.0", text)
        widget.configure(state="disabled")

    def _build_sweep_tab(self) -> None:
        tab = ttk.Frame(self.notebook, padding=10)
        self.sweep_tab = tab
        self.notebook.add(tab, text="Sweep")
        controls = ttk.LabelFrame(
            tab, text="Sweep one recipe parameter", padding=(8, 4)
        )
        controls.pack(fill=tk.X)
        row = ttk.Frame(controls)
        row.pack(fill=tk.X)
        ttk.Label(row, text="Target", takefocus=0).pack(side=tk.LEFT)
        self.sweep_target_combo = ttk.Combobox(
            row,
            textvariable=self.sweep_target_var,
            values=list(SWEEP_TARGETS),
            state="readonly",
            width=24,
        )
        self.sweep_target_combo.pack(side=tk.LEFT, padx=(4, 8))
        ttk.Label(row, text="Start", takefocus=0).pack(side=tk.LEFT)
        self.sweep_start_entry = ttk.Entry(
            row, textvariable=self.sweep_start_var, width=10
        )
        self.sweep_start_entry.pack(side=tk.LEFT, padx=(4, 8))
        ttk.Label(row, text="Stop", takefocus=0).pack(side=tk.LEFT)
        self.sweep_stop_entry = ttk.Entry(
            row, textvariable=self.sweep_stop_var, width=10
        )
        self.sweep_stop_entry.pack(side=tk.LEFT, padx=(4, 8))
        ttk.Label(row, text="Steps", takefocus=0).pack(side=tk.LEFT)
        self.sweep_steps_entry = ttk.Entry(
            row, textvariable=self.sweep_steps_var, width=6
        )
        self.sweep_steps_entry.pack(side=tk.LEFT, padx=(4, 8))

        buttons = ttk.Frame(tab)
        buttons.pack(fill=tk.X, pady=(6, 4))
        self.sweep_run_button = ttk.Button(
            buttons, text="Run sweep", command=self.run_sweep_tab
        )
        self.sweep_run_button.pack(side=tk.LEFT)
        self.sweep_export_csv_button = ttk.Button(
            buttons,
            text="Export CSV...",
            command=lambda: self.export_sweep_csv(),
            state="disabled",
        )
        self.sweep_export_csv_button.pack(side=tk.LEFT, padx=(6, 0))
        self.sweep_export_png_button = ttk.Button(
            buttons,
            text="Export PNG...",
            command=lambda: self.export_sweep_plot("png"),
            state="disabled",
        )
        self.sweep_export_png_button.pack(side=tk.LEFT, padx=(6, 0))
        self.sweep_export_pdf_button = ttk.Button(
            buttons,
            text="Export PDF...",
            command=lambda: self.export_sweep_plot("pdf"),
            state="disabled",
        )
        self.sweep_export_pdf_button.pack(side=tk.LEFT, padx=(6, 0))
        self.sweep_export_bundle_button = ttk.Button(
            buttons,
            text="Export study bundle...",
            command=lambda: self.export_study_bundle(),
        )
        self.sweep_export_bundle_button.pack(side=tk.LEFT, padx=(6, 0))

        self.sweep_progress = ttk.Progressbar(
            tab, variable=self.sweep_progress_var, maximum=100.0
        )
        self.sweep_progress.pack(fill=tk.X, pady=(2, 2))
        self.sweep_status_label = ttk.Label(
            tab, textvariable=self.sweep_status_var, takefocus=0
        )
        self.sweep_status_label.pack(anchor="w")
        self.sweep_table_text = self._make_scrolled_text(
            tab, height=16, wrap="none"
        )

    def _build_compare_tab(self) -> None:
        tab = ttk.Frame(self.notebook, padding=10)
        self.compare_tab = tab
        self.notebook.add(tab, text="Compare")
        controls = ttk.LabelFrame(
            tab, text="Compare two runs or recipes", padding=(8, 4)
        )
        controls.pack(fill=tk.X)
        row_a = ttk.Frame(controls)
        row_a.pack(fill=tk.X, pady=(0, 3))
        ttk.Label(row_a, text="Run A", takefocus=0).pack(side=tk.LEFT)
        self.compare_a_combo = ttk.Combobox(
            row_a,
            textvariable=self.compare_a_var,
            values=["Current Recipe tab"],
            state="readonly",
            width=28,
        )
        self.compare_a_combo.pack(side=tk.LEFT, padx=(4, 6))
        self.compare_a_button = ttk.Button(
            row_a,
            text="Load A file...",
            command=lambda: self.load_compare_file("a"),
        )
        self.compare_a_button.pack(side=tk.LEFT)
        row_b = ttk.Frame(controls)
        row_b.pack(fill=tk.X, pady=(0, 3))
        ttk.Label(row_b, text="Run B", takefocus=0).pack(side=tk.LEFT)
        self.compare_b_combo = ttk.Combobox(
            row_b,
            textvariable=self.compare_b_var,
            values=["Current Recipe tab"],
            state="readonly",
            width=28,
        )
        self.compare_b_combo.pack(side=tk.LEFT, padx=(4, 6))
        self.compare_b_button = ttk.Button(
            row_b,
            text="Load B file...",
            command=lambda: self.load_compare_file("b"),
        )
        self.compare_b_button.pack(side=tk.LEFT)
        buttons = ttk.Frame(tab)
        buttons.pack(fill=tk.X, pady=(6, 4))
        self.compare_refresh_button = ttk.Button(
            buttons, text="Refresh saved runs", command=self.refresh_saved_runs
        )
        self.compare_refresh_button.pack(side=tk.LEFT)
        self.compare_run_button = ttk.Button(
            buttons, text="Compare selected", command=self.compare_selected
        )
        self.compare_run_button.pack(side=tk.LEFT, padx=(6, 0))
        self.compare_summary_label = ttk.Label(
            tab, textvariable=self.compare_summary_var, takefocus=0
        )
        self.compare_summary_label.pack(anchor="w", pady=(2, 2))
        self.compare_text = self._make_scrolled_text(tab, height=16)

    def _build_report_tab(self) -> None:
        tab = ttk.Frame(self.notebook, padding=10)
        self.report_tab = tab
        self.notebook.add(tab, text="Report")
        buttons = ttk.Frame(tab)
        buttons.pack(fill=tk.X, pady=(0, 6))
        self.report_copy_button = ttk.Button(
            buttons, text="Copy report", command=self.copy_report
        )
        self.report_copy_button.pack(side=tk.LEFT)
        self.report_export_json_button = ttk.Button(
            buttons,
            text="Export JSON...",
            command=lambda: self.export_json(),
        )
        self.report_export_json_button.pack(side=tk.LEFT, padx=(6, 0))
        self.report_export_bundle_button = ttk.Button(
            buttons,
            text="Export study bundle...",
            command=lambda: self.export_study_bundle(),
        )
        self.report_export_bundle_button.pack(side=tk.LEFT, padx=(6, 0))
        self.report_import_bundle_button = ttk.Button(
            buttons,
            text="Import study bundle...",
            command=lambda: self.import_bundle(),
        )
        self.report_import_bundle_button.pack(side=tk.LEFT, padx=(6, 0))

        saved = ttk.LabelFrame(
            tab, text="Saved runs (local store)", padding=(8, 4)
        )
        saved.pack(fill=tk.X, pady=(0, 6))
        saved_row = ttk.Frame(saved)
        saved_row.pack(fill=tk.X)
        ttk.Label(saved_row, text="Recent runs", takefocus=0).pack(side=tk.LEFT)
        self.recent_runs_combo = ttk.Combobox(
            saved_row,
            textvariable=self.recent_runs_var,
            values=[],
            state="readonly",
            width=28,
        )
        self.recent_runs_combo.pack(side=tk.LEFT, padx=(4, 6))
        self.recent_refresh_button = ttk.Button(
            saved_row, text="Refresh", command=self.refresh_saved_runs
        )
        self.recent_refresh_button.pack(side=tk.LEFT)
        self.save_run_button = ttk.Button(
            saved_row, text="Save current run", command=self.save_current_run
        )
        self.save_run_button.pack(side=tk.LEFT, padx=(6, 0))
        self.load_run_button = ttk.Button(
            saved_row, text="Load selected", command=self.load_selected_run
        )
        self.load_run_button.pack(side=tk.LEFT, padx=(6, 0))
        self.runs_path_label = ttk.Label(
            saved, textvariable=self.runs_path_var, takefocus=0
        )
        self.runs_path_label.pack(anchor="w", pady=(2, 0))

        report_frame = ttk.LabelFrame(tab, text="Report block", padding=6)
        report_frame.pack(fill=tk.BOTH, expand=True)
        self.report_text = self._make_scrolled_text(report_frame, height=16)

    def _tab_id_for(self, name: str) -> str:
        for tab_id in self.notebook.tabs():
            if self.notebook.tab(tab_id, "text") == name:
                return tab_id
        raise ValueError(f"unknown tab {name!r}")

    def select_tab(self, name: str) -> None:
        """Select the named workspace tab and refresh its content."""
        self.notebook.select(self._tab_id_for(name))
        self._on_tab_changed()

    def current_tab_name(self) -> str:
        selected = self.notebook.select()
        if not selected:
            return ""
        return str(self.notebook.tab(selected, "text"))

    def _on_tab_changed(self, _event: "tk.Event | None" = None) -> None:
        if tk is None or not hasattr(self, "notebook"):
            return
        try:
            name = self.current_tab_name()
        except tk.TclError:  # pragma: no cover - closing window
            return
        if name == "Report":
            self.refresh_report_text()
        elif name == "Compare":
            self.refresh_saved_runs()
        elif name == "Sweep" and self.sweep_rows is None and self.sweep_tab_done:
            self._sync_sweep_defaults()

    def _sync_sweep_defaults(self) -> None:
        try:
            recipe = self.current_recipe(self.recipe_name)
        except ValueError:
            return
        target, start, stop = SweepDialog._defaults(recipe)
        self.sweep_target_var.set(target)
        self.sweep_start_var.set(f"{start:g}")
        self.sweep_stop_var.set(f"{stop:g}")
        if not self.sweep_steps_var.get().strip():
            self.sweep_steps_var.set("10")

    # ------------------------------------------------------------------
    # Sweep tab actions
    # ------------------------------------------------------------------

    def run_sweep_tab(self) -> None:
        """Start the current recipe sweep in the Sweep tab."""
        if self._sweep_thread is not None and self._sweep_thread.is_alive():
            return
        try:
            recipe = self.current_recipe(self.recipe_name)
            target = self.sweep_target_var.get().strip()
            start = float(self.sweep_start_var.get())
            stop = float(self.sweep_stop_var.get())
            steps = int(self.sweep_steps_var.get())
            spec = parse_sweep_spec(f"{target}:{start:g}:{stop:g}:{steps}")
        except (ValueError, TypeError) as exc:
            self.sweep_tab_error = str(exc)
            self.sweep_tab_done = True
            self.sweep_status_var.set(f"error: {exc}")
            self._set_text(self.sweep_table_text, f"error: {exc}")
            return
        self._sweep_recipe = recipe
        self.sweep_spec = spec
        self.sweep_rows = None
        self.sweep_manifest = None
        self.sweep_tab_done = False
        self.sweep_tab_error = None
        self.sweep_progress_var.set(0.0)
        self.sweep_status_var.set("Running sweep...")
        self.sweep_run_button.configure(state="disabled")
        for button in (
            self.sweep_export_csv_button,
            self.sweep_export_png_button,
            self.sweep_export_pdf_button,
        ):
            button.configure(state="disabled")
        self._set_text(self.sweep_table_text, "")
        self._sweep_queue = queue.Queue()
        self._sweep_thread = threading.Thread(
            target=self._sweep_worker,
            args=(recipe, spec["target"], spec["values"]),
            daemon=True,
        )
        self._sweep_thread.start()
        self.root.after(20, self._poll_sweep_tab)

    def _sweep_worker(
        self,
        recipe: Recipe,
        target: str,
        values: list[float],
    ) -> None:
        try:
            rows: list[dict[str, Any]] = []
            for index, value in enumerate(values):
                row = study_sweep(recipe, target, [value])[0]
                rows.append(row)
                self._sweep_queue.put(("progress", index + 1, len(values)))
            self._sweep_queue.put(("done", rows, None))
        except Exception as exc:  # pragma: no cover - surfaced in the tab
            self._sweep_queue.put(("error", str(exc), None))

    def _poll_sweep_tab(self) -> None:
        finished = False
        try:
            while True:
                kind, first, second = self._sweep_queue.get_nowait()
                if kind == "progress":
                    total = second or 1
                    self.sweep_progress_var.set(100.0 * first / total)
                    self.sweep_status_var.set(f"Running sweep: {first}/{total}")
                elif kind == "done":
                    rows = first
                    assert self.sweep_spec is not None
                    self.sweep_rows = rows
                    recipe = self._sweep_recipe or self.current_recipe(
                        self.recipe_name
                    )
                    self.sweep_manifest = build_sweep_manifest(
                        recipe,
                        self.sweep_spec["target"],
                        self.sweep_spec["values"],
                        rows,
                        sweep_spec=self.sweep_spec,
                        files=["sweep.csv", "manifest.json"],
                    )
                    self.sweep_progress_var.set(100.0)
                    self.sweep_status_var.set(f"Done: {len(rows)} rows.")
                    self._set_text(
                        self.sweep_table_text, format_sweep_table(rows)
                    )
                    self.sweep_run_button.configure(state="normal")
                    for button in (
                        self.sweep_export_csv_button,
                        self.sweep_export_png_button,
                        self.sweep_export_pdf_button,
                    ):
                        button.configure(state="normal")
                    self.sweep_tab_done = True
                    self.status_var.set(f"Sweep finished: {len(rows)} rows.")
                    finished = True
                elif kind == "error":
                    self.sweep_tab_error = first
                    self.sweep_status_var.set(f"error: {first}")
                    self._set_text(self.sweep_table_text, f"error: {first}")
                    self.sweep_run_button.configure(state="normal")
                    self.sweep_tab_done = True
                    finished = True
        except queue.Empty:
            pass
        if not finished and not self.sweep_tab_done:
            self.root.after(20, self._poll_sweep_tab)

    def wait_for_sweep(self, timeout: float = 5.0) -> None:
        """Process Tk events until the Sweep tab worker finishes."""
        import time

        deadline = time.monotonic() + timeout
        while not self.sweep_tab_done and time.monotonic() < deadline:
            try:
                self.root.update()
            except tk.TclError:  # pragma: no cover - window closed
                break
            time.sleep(0.005)
        if not self.sweep_tab_done:
            raise TimeoutError("sweep tab did not finish in time")

    def export_sweep_csv(self, out_dir: str | Path | None = None) -> Path | None:
        """Write sweep.csv and manifest.json for the Sweep tab result."""
        if self.sweep_rows is None or self.sweep_spec is None:
            raise ValueError("run the sweep before exporting CSV")
        if out_dir is None:
            if filedialog is None:  # pragma: no cover - GUI only
                raise RuntimeError("Tkinter is not available")
            selected = filedialog.askdirectory(title="Export sweep CSV")
            if not selected:
                return None
            out_dir = selected
        target_dir = Path(out_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        write_csv(self.sweep_rows, target_dir / "sweep.csv")
        recipe = self._sweep_recipe or self.current_recipe(self.recipe_name)
        self.sweep_manifest = build_sweep_manifest(
            recipe,
            self.sweep_spec["target"],
            self.sweep_spec["values"],
            self.sweep_rows,
            sweep_spec=self.sweep_spec,
            files=["sweep.csv", "manifest.json"],
        )
        write_json(self.sweep_manifest, target_dir / "manifest.json")
        self.sweep_status_var.set(f"Exported sweep to {target_dir}.")
        self.status_var.set(f"Exported sweep to {target_dir}.")
        return target_dir

    def export_sweep_plot(
        self,
        kind: str,
        path: str | Path | None = None,
    ) -> Path | None:
        """Export the Sweep tab curve as PNG or PDF."""
        if self.sweep_rows is None or self.sweep_spec is None:
            raise ValueError("run the sweep before exporting a plot")
        suffix = kind.lower().lstrip(".")
        if suffix not in {"png", "pdf"}:
            raise ValueError(f"plot kind must be png or pdf; got {kind!r}")
        if path is None:
            if filedialog is None:  # pragma: no cover - GUI only
                raise RuntimeError("Tkinter is not available")
            selected = filedialog.asksaveasfilename(
                title=f"Export sweep {suffix.upper()}",
                defaultextension=f".{suffix}",
                filetypes=[
                    (f"{suffix.upper()} file", f"*.{suffix}"),
                    ("All files", "*"),
                ],
            )
            if not selected:
                return None
            path = selected
        from .bundle import export_sweep_plot as _export_sweep_plot

        written = _export_sweep_plot(
            self.sweep_rows, self.sweep_spec["target"], path
        )
        if written.suffix.lower() == ".txt":
            self.sweep_status_var.set(
                f"Matplotlib unavailable; wrote text fallback {written}."
            )
        else:
            self.sweep_status_var.set(f"Exported sweep plot to {written}.")
        self.status_var.set(self.sweep_status_var.get())
        return written

    # ------------------------------------------------------------------
    # Saved runs, Compare tab and Report tab
    # ------------------------------------------------------------------

    def _run_label(self, entry: Mapping[str, Any]) -> str:
        summary = entry.get("summary") or ""
        label = (
            f"{entry.get('saved_utc')} | {entry.get('name')}"
            f" | {summary}"
        )
        return label

    def refresh_saved_runs(self) -> list[dict[str, Any]]:
        """Reload the recent-runs list and update Compare and Report controls."""
        self.saved_runs = list_runs(self.runs_store_dir)
        labels = [self._run_label(entry) for entry in self.saved_runs]
        self._run_choice_map = {
            label: str(entry["path"])
            for label, entry in zip(labels, self.saved_runs)
        }
        if hasattr(self, "recent_runs_combo"):
            self.recent_runs_combo.configure(values=labels)
            if self.recent_runs_var.get() not in labels:
                self.recent_runs_var.set(labels[0] if labels else "")
        compare_values = ["Current Recipe tab", *labels]
        for combo, var in (
            (getattr(self, "compare_a_combo", None), self.compare_a_var),
            (getattr(self, "compare_b_combo", None), self.compare_b_var),
        ):
            if combo is not None:
                combo.configure(values=compare_values)
            if var.get() not in compare_values:
                if len(compare_values) >= 3:
                    var.set(
                        compare_values[1]
                        if var is self.compare_a_var
                        else compare_values[2]
                    )
                elif len(compare_values) == 2 and var is self.compare_b_var:
                    var.set(compare_values[1])
                else:
                    var.set(compare_values[0])
        if hasattr(self, "runs_path_var"):
            if self.runs_store_dir is not None:
                location = str(self.runs_store_dir)
            else:
                from .study import default_runs_dir

                location = str(default_runs_dir())
            self.runs_path_var.set(f"Store: {location} ({len(labels)} recent)")
        return self.saved_runs

    def save_current_run(
        self,
        store_dir: str | Path | None = None,
    ) -> Path | None:
        """Save the current recipe run to the local run store."""
        try:
            recipe = self.current_recipe(self.recipe_name)
            result = run_gui_recipe(recipe)
            path = save_run(
                recipe,
                result,
                store_dir=store_dir if store_dir is not None else self.runs_store_dir,
            )
        except (ValueError, OSError) as exc:
            self.error_var.set(f"error: {typeset_text(str(exc))}")
            return None
        self.last_recipe = recipe
        self.last_run_result = result
        self.refresh_saved_runs()
        self.status_var.set(f"Saved run to {path}.")
        return path

    def load_selected_run(
        self,
        path: str | Path | None = None,
    ) -> Recipe | None:
        """Load a saved run's recipe into the form and recompute."""
        if path is None:
            selected = self.recent_runs_var.get()
            path = self._run_choice_map.get(selected, selected)
        if not path:
            self.error_var.set("error: choose a saved run first")
            return None
        try:
            document = load_run(path)
            recipe = Recipe.from_dict(document["recipe"])
        except (ValueError, OSError) as exc:
            self.error_var.set(f"error: {typeset_text(str(exc))}")
            return None
        self.apply_recipe(recipe)
        self.update_outputs()
        self.status_var.set(f"Loaded saved run from {path}.")
        return recipe

    def _resolve_compare_source(self, source: Any) -> dict[str, Any]:
        if isinstance(source, Mapping):
            return dict(source)
        text = str(source).strip()
        if not text:
            raise ValueError("choose a run or recipe to compare")
        if text == "Current Recipe tab":
            return run_gui_recipe(self.current_recipe(self.recipe_name))
        mapped = self._run_choice_map.get(text)
        if mapped is not None:
            text = mapped
        return _load_run_or_recipe_file(text)

    def compare_runs(
        self,
        source_a: Any,
        source_b: Any,
    ) -> dict[str, Any]:
        """Compare two runs or recipes and show numeric/relative differences."""
        result_a = self._resolve_compare_source(source_a)
        result_b = self._resolve_compare_source(source_b)
        diff = compare(result_a, result_b)
        self._set_text(self.compare_text, format_compare_table(diff))
        summary = (
            "Identical outputs."
            if diff["identical"]
            else f"{len(diff['changed'])} changed outputs; "
            f"max abs diff {diff['max_abs_diff']:.6g}."
        )
        self.compare_summary_var.set(summary)
        self.status_var.set("Compared two runs: " + summary)
        return diff

    def compare_saved_runs(
        self,
        a_path: str | Path,
        b_path: str | Path,
    ) -> dict[str, Any]:
        """Compare two saved run paths and display the diff in the Compare tab."""
        return self.compare_runs(a_path, b_path)

    def compare_selected(self) -> dict[str, Any] | None:
        try:
            return self.compare_runs(
                self.compare_a_var.get(), self.compare_b_var.get()
            )
        except (ValueError, OSError) as exc:
            self.error_var.set(f"error: {typeset_text(str(exc))}")
            self.compare_summary_var.set(f"error: {exc}")
            return None

    def load_compare_file(self, which: str) -> None:
        if filedialog is None:  # pragma: no cover - GUI only
            raise RuntimeError("Tkinter is not available")
        selected = filedialog.askopenfilename(
            title=f"Compare: choose {which.upper()}",
            filetypes=[("Recipe or run JSON", "*.json"), ("All files", "*")],
        )
        if not selected:
            return
        if which == "a":
            self.compare_a_var.set(selected)
        else:
            self.compare_b_var.set(selected)
        self.compare_selected()

    def current_report_text(self) -> str:
        if self.last_run_result is not None:
            return format_result_text(self.last_run_result)
        if self.last_result is not None:
            return format_report(self.last_result)
        return "No current result. Press Compute."

    def refresh_report_text(self) -> None:
        if not hasattr(self, "report_text"):
            return
        text = (
            self.report_override
            if self.report_override is not None
            else self.current_report_text()
        )
        self._set_text(self.report_text, text)

    def export_study_bundle(
        self,
        path: str | Path | None = None,
        sweep_spec: str | Mapping[str, Any] | None = None,
    ) -> Path | None:
        """Export the current recipe and sweep as a study bundle ZIP."""
        if path is None:
            if filedialog is None:  # pragma: no cover - GUI only
                raise RuntimeError("Tkinter is not available")
            selected = filedialog.asksaveasfilename(
                title="Export study bundle",
                defaultextension=".zip",
                filetypes=[("Study bundle", "*.zip"), ("All files", "*")],
            )
            if not selected:
                return None
            path = selected
        try:
            recipe = self.current_recipe(self.recipe_name)
            if sweep_spec is None:
                if (
                    self.sweep_spec is not None
                    and self._sweep_recipe is not None
                    and self._sweep_recipe.to_dict() == recipe.to_dict()
                ):
                    sweep_spec = self.sweep_spec
                else:
                    target, start, stop = SweepDialog._defaults(recipe)
                    sweep_spec = f"{target}:{start:g}:{stop:g}:5"
            from .bundle import create_bundle

            written = create_bundle(recipe, path, sweep=sweep_spec)
        except (ValueError, OSError) as exc:
            self.error_var.set(f"error: {typeset_text(str(exc))}")
            return None
        self.status_var.set(f"Exported study bundle to {written}.")
        return written

    def import_bundle(self, path: str | Path | None = None) -> dict[str, Any] | None:
        """Open a study bundle read-only after verifying its hashes."""
        if path is None:
            if filedialog is None:  # pragma: no cover - GUI only
                raise RuntimeError("Tkinter is not available")
            selected = filedialog.askopenfilename(
                title="Import study bundle",
                filetypes=[("Study bundle", "*.zip"), ("All files", "*")],
            )
            if not selected:
                return None
            path = selected
        try:
            from .bundle import bundle_summary_text, open_bundle

            bundle = open_bundle(path)
        except (ValueError, OSError) as exc:
            self.error_var.set(f"error: {typeset_text(str(exc))}")
            self.status_var.set("Study bundle import failed.")
            return None
        self.last_bundle = bundle
        self.report_override = bundle_summary_text(bundle)
        self.select_tab("Report")
        self.refresh_report_text()
        self.status_var.set(
            f"Opened study bundle {path} read-only; hashes verified."
        )
        return bundle

    def _on_inputs_configure(self, _event: "tk.Event | None" = None) -> None:
        if tk is None or not hasattr(self, "inputs_canvas"):
            return
        self.inputs_canvas.configure(scrollregion=self.inputs_canvas.bbox("all"))
        reqwidth = self.inputs_inner.winfo_reqwidth()
        if reqwidth > int(self.inputs_canvas.cget("width")):
            self.inputs_canvas.configure(width=reqwidth)
        width = max(self.inputs_canvas.winfo_width(), reqwidth)
        self.inputs_canvas.itemconfigure(self._inputs_window_id, width=width)
        self._bind_focus_scroll(self.inputs_inner)

    def _on_inputs_canvas_configure(self, event: "tk.Event") -> None:
        if tk is None or not hasattr(self, "inputs_inner"):
            return
        width = max(event.width, self.inputs_inner.winfo_reqwidth())
        self.inputs_canvas.itemconfigure(self._inputs_window_id, width=width)
        self.inputs_canvas.configure(scrollregion=self.inputs_canvas.bbox("all"))
        wrap = max(160, event.width - 28)
        if hasattr(self, "error_label"):
            self.error_label.configure(wraplength=wrap)
            self.status_label.configure(wraplength=wrap)

    def _on_right_configure(self, event: "tk.Event") -> None:
        wrap = min(780, max(240, event.width - 48))
        if hasattr(self, "sentence_label"):
            self.sentence_label.configure(wraplength=wrap)
            self.details_label.configure(wraplength=wrap)

    def _bind_focus_scroll(self, widget: "tk.Widget") -> None:
        if tk is None:
            return
        if not getattr(widget, "_fabsim_focus_bound", False):
            widget.bind(
                "<FocusIn>",
                lambda _event, target=widget: self.root.after_idle(
                    lambda: self._scroll_inputs_to(target)
                ),
                add="+",
            )
            setattr(widget, "_fabsim_focus_bound", True)
        for child in widget.winfo_children():
            self._bind_focus_scroll(child)

    def _scroll_inputs_to(self, widget: "tk.Widget") -> None:
        if tk is None or not hasattr(self, "inputs_canvas"):
            return
        try:
            if not widget.winfo_exists():
                return
            canvas_height = self.inputs_canvas.winfo_height()
            total = self.inputs_inner.winfo_height()
            if canvas_height <= 1 or total <= canvas_height:
                return
            top = widget.winfo_rooty() - self.inputs_inner.winfo_rooty()
            height = max(widget.winfo_height(), 1)
            view_top = self.inputs_canvas.yview()[0] * total
            view_bottom = self.inputs_canvas.yview()[1] * total
            if top < view_top:
                self.inputs_canvas.yview_moveto(max(0.0, top / total))
            elif top + height > view_bottom:
                self.inputs_canvas.yview_moveto(
                    min(1.0, max(0.0, (top + height - canvas_height) / total))
                )
        except tk.TclError:  # pragma: no cover - widget destroyed
            pass

    def _remove_container_focus(self, widget: "tk.Widget") -> None:
        """Keep frames, canvases and scrollbars out of the tab order."""
        for child in widget.winfo_children():
            if child.winfo_class() in (
                "TFrame",
                "TLabelframe",
                "Frame",
                "Labelframe",
                "Canvas",
                "Scrollbar",
                "TScrollbar",
            ):
                try:
                    child.configure(takefocus=0)
                except tk.TclError:  # pragma: no cover - no option
                    pass
            self._remove_container_focus(child)

    def _name_controls(self) -> None:
        self._remove_container_focus(self.root)
        names = {
            "theme_toggle_button": "Toggle theme",
            "temperature_entry": "Temperature T in degrees Celsius",
            "rate_model_combo": "Rate model",
            "duration_entry": "Duration t in hours",
            "sequence_entry": "Oxidation sequence",
            "add_step_button": "Add oxidation step",
            "predep_enabled_check": "Include predeposition",
            "predep_species_combo": "Predeposition species",
            "predep_temp_entry": "Predeposition temperature in degrees Celsius",
            "predep_time_entry": "Predeposition time in seconds",
            "predep_surface_entry": "Predeposition surface concentration in cm^-3",
            "drivein_enabled_check": "Include drive-in",
            "drivein_temp_entry": "Drive-in temperature in degrees Celsius",
            "drivein_time_entry": "Drive-in time in seconds",
            "ambient_combo": "Ambient",
            "orientation_combo": "Crystal orientation",
            "species_combo": "Dopant species",
            "background_entry": "Background concentration C_B in cm^-3",
            "initial_oxide_entry": "Initial oxide x_i in nm",
            "tau_entry": "Time shift tau in hours",
            "compute_button": "Compute",
            "reset_button": "Reset inputs",
            "copy_button": "Copy report",
            "sweep_target_combo": "Sweep target",
            "sweep_start_entry": "Sweep start",
            "sweep_stop_entry": "Sweep stop",
            "sweep_steps_entry": "Sweep steps",
            "sweep_run_button": "Run sweep in Sweep tab",
            "sweep_export_csv_button": "Export sweep CSV",
            "sweep_export_png_button": "Export sweep PNG plot",
            "sweep_export_pdf_button": "Export sweep PDF plot",
            "sweep_export_bundle_button": "Export study bundle from Sweep tab",
            "compare_a_combo": "Compare run A",
            "compare_b_combo": "Compare run B",
            "compare_a_button": "Load compare A file",
            "compare_b_button": "Load compare B file",
            "compare_refresh_button": "Refresh saved runs for compare",
            "compare_run_button": "Compare selected runs",
            "report_copy_button": "Copy report from Report tab",
            "report_export_json_button": "Export JSON from Report tab",
            "report_export_bundle_button": "Export study bundle from Report tab",
            "report_import_bundle_button": "Import study bundle",
            "recent_runs_combo": "Recent saved runs",
            "recent_refresh_button": "Refresh recent runs",
            "save_run_button": "Save current run",
            "load_run_button": "Load selected saved run",
        }
        for attr, name in names.items():
            widget = getattr(self, attr, None)
            if widget is not None:
                self._set_accessible(widget, name)
        self._refresh_row_accessible_names()

    def _refresh_row_accessible_names(self) -> None:
        for index, row in enumerate(self.oxidation_rows, start=1):
            self._set_accessible(
                row["ambient_combo"], f"Step {index} ambient"
            )
            self._set_accessible(
                row["temp_entry"], f"Step {index} temperature in degrees Celsius"
            )
            self._set_accessible(
                row["time_entry"], f"Step {index} time in hours"
            )
            self._set_accessible(
                row["remove_button"], f"Remove oxidation step {index}"
            )

    def _build_menubar(self) -> None:
        menubar = tk.Menu(self.root)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(
            label="Compute", accelerator="Return", command=self.update_outputs
        )
        file_menu.add_command(
            label="Copy report",
            accelerator="Ctrl+Shift+C",
            command=self.copy_report,
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="Save recipe...",
            accelerator="Ctrl+S",
            command=lambda: self.save_recipe(),
        )
        file_menu.add_command(
            label="Load recipe...",
            accelerator="Ctrl+O",
            command=lambda: self.load_recipe(),
        )
        file_menu.add_command(label="Copy JSON", command=self.copy_json)
        file_menu.add_command(
            label="Export JSON...",
            accelerator="Ctrl+E",
            command=lambda: self.export_json(),
        )
        file_menu.add_command(
            label="Export oxidation plot...",
            command=lambda: self.export_plot("oxidation"),
        )
        file_menu.add_command(
            label="Export profile plot...",
            command=lambda: self.export_plot("profile"),
        )
        file_menu.add_command(
            label="Sweep...",
            accelerator="Ctrl+Shift+R",
            command=lambda: self.open_sweep_dialog(),
        )
        file_menu.add_command(
            label="Compare recipes...", command=self.compare_dialog
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="Save run", command=self.save_current_run
        )
        file_menu.add_command(
            label="Export study bundle...",
            command=lambda: self.export_study_bundle(),
        )
        file_menu.add_command(
            label="Import study bundle...",
            command=lambda: self.import_bundle(),
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="Reset", accelerator="Ctrl+R", command=self.reset_inputs
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="Quit", accelerator="Ctrl+Q", command=self.root.destroy
        )
        menubar.add_cascade(label="File", menu=file_menu, underline=0)

        presets_menu = tk.Menu(menubar, tearoff=0)
        for name in PRESET_VALUES:
            presets_menu.add_command(
                label=name,
                command=lambda chosen=name: self.apply_preset(chosen),
            )
        menubar.add_cascade(label="Presets", menu=presets_menu, underline=0)

        examples_menu = tk.Menu(menubar, tearoff=0)
        for name in EXAMPLES:
            examples_menu.add_command(
                label=name,
                command=lambda chosen=name: self.apply_preset(chosen),
            )
        menubar.add_cascade(label="Load example", menu=examples_menu, underline=0)

        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_command(
            label="Increase font",
            accelerator="Ctrl++",
            command=self.increase_font,
        )
        view_menu.add_command(
            label="Decrease font",
            accelerator="Ctrl+-",
            command=self.decrease_font,
        )
        view_menu.add_command(label="Reset font", command=self.reset_font)
        font_scale_menu = tk.Menu(view_menu, tearoff=0)
        for percent in (100, 125, 150):
            font_scale_menu.add_radiobutton(
                label=f"{percent}%",
                variable=self.font_scale_var,
                value=percent,
                command=lambda chosen=percent: self.set_font_scale(chosen),
            )
        view_menu.add_cascade(label="Font scale", menu=font_scale_menu)
        view_menu.add_separator()
        theme_menu = tk.Menu(view_menu, tearoff=0)
        for choice in ("light", "dark", "system"):
            theme_menu.add_radiobutton(
                label=choice.title(),
                variable=self.theme_var,
                value=choice,
                command=lambda chosen=choice: self.set_theme(chosen),
            )
        view_menu.add_cascade(label="Theme", menu=theme_menu)
        view_menu.add_command(
            label="Toggle theme",
            accelerator="Ctrl+Shift+T",
            command=self.cycle_theme,
        )
        menubar.add_cascade(label="View", menu=view_menu, underline=0)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(
            label="Quick start",
            accelerator="F1",
            command=self.show_quick_start,
        )
        help_menu.add_command(label="Shortcuts", command=self.show_shortcuts)
        help_menu.add_command(
            label="About",
            accelerator="F2",
            command=self.show_about,
        )
        help_menu.add_command(
            label="Provenance", command=self.show_provenance
        )
        menubar.add_cascade(label="Help", menu=help_menu, underline=0)

        self.root.configure(menu=menubar)
        self.menus = {
            "File": file_menu,
            "Presets": presets_menu,
            "Load example": examples_menu,
            "View": view_menu,
            "Help": help_menu,
        }
        self.all_menus = [
            menubar,
            file_menu,
            presets_menu,
            examples_menu,
            view_menu,
            font_scale_menu,
            theme_menu,
            help_menu,
        ]

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Return>", self._on_return)
        self.root.bind("<KP_Enter>", self._on_return)
        self.root.bind("<Control-Shift-C>", self._on_copy)
        self.root.bind("<Control-Shift-c>", self._on_copy)
        self.root.bind("<Control-r>", self._on_reset)
        self.root.bind("<Control-R>", self._on_reset)
        self.root.bind("<Control-q>", lambda _event: self.root.destroy())
        self.root.bind("<Control-o>", self._on_load_recipe)
        self.root.bind("<Control-O>", self._on_load_recipe)
        self.root.bind("<Control-s>", self._on_save_recipe)
        self.root.bind("<Control-S>", self._on_save_recipe)
        self.root.bind("<Control-e>", self._on_export_json)
        self.root.bind("<Control-E>", self._on_export_json)
        for sequence in (
            "<Control-Shift-R>",
            "<Control-Shift-r>",
        ):
            self.root.bind(sequence, self._on_open_sweep)
        for sequence in (
            "<Control-Shift-T>",
            "<Control-Shift-t>",
        ):
            self.root.bind(sequence, self._on_toggle_theme)
        self.root.bind("<F1>", self._on_quick_start)
        self.root.bind("<F2>", self._on_about)
        for sequence in (
            "<Control-plus>",
            "<Control-equal>",
            "<Control-KP_Add>",
        ):
            self.root.bind(sequence, self._on_increase_font)
        for sequence in (
            "<Control-minus>",
            "<Control-KP_Subtract>",
        ):
            self.root.bind(sequence, self._on_decrease_font)
        for widget_class in ("TEntry", "TCombobox"):
            self.root.bind_class(
                widget_class, "<Control-a>", self._select_all
            )
            self.root.bind_class(
                widget_class, "<Control-A>", self._select_all
            )

    def _select_all(self, event: "tk.Event") -> str:
        widget = event.widget
        try:
            widget.selection_range(0, tk.END)
            widget.icursor(tk.END)
        except (tk.TclError, AttributeError):  # pragma: no cover
            pass
        return "break"

    def _on_return(self, _event: "tk.Event | None" = None) -> str:
        self.update_outputs()
        return "break"

    def _on_copy(self, _event: "tk.Event | None" = None) -> str:
        self.copy_report()
        return "break"

    def _on_reset(self, _event: "tk.Event | None" = None) -> str:
        self.reset_inputs()
        return "break"

    def _on_load_recipe(self, _event: "tk.Event | None" = None) -> str:
        self.load_recipe()
        return "break"

    def _on_save_recipe(self, _event: "tk.Event | None" = None) -> str:
        self.save_recipe()
        return "break"

    def _on_export_json(self, _event: "tk.Event | None" = None) -> str:
        self.export_json()
        return "break"

    def _on_open_sweep(self, _event: "tk.Event | None" = None) -> str:
        try:
            self.open_sweep_dialog()
        except ValueError as exc:
            self.error_var.set(f"error: {typeset_text(str(exc))}")
        return "break"

    def _on_toggle_theme(self, _event: "tk.Event | None" = None) -> str:
        self.cycle_theme()
        return "break"

    def _on_quick_start(self, _event: "tk.Event | None" = None) -> str:
        self.show_quick_start()
        return "break"

    def _on_about(self, _event: "tk.Event | None" = None) -> str:
        self.show_about()
        return "break"

    def _on_increase_font(self, _event: "tk.Event | None" = None) -> str:
        self.increase_font()
        return "break"

    def _on_decrease_font(self, _event: "tk.Event | None" = None) -> str:
        self.decrease_font()
        return "break"

    def _focus_first_input(self) -> None:
        self.temperature_entry.focus_set()

    def _read_float(
        self,
        var: "tk.StringVar",
        label: str,
        *,
        optional: bool = False,
    ) -> float | None:
        text = var.get().strip()
        if not text:
            if optional:
                return None
            raise ValueError(f"{label} is required")
        try:
            value = float(text)
        except ValueError:
            raise ValueError(f"{label} must be a number; got {text!r}") from None
        if not math.isfinite(value):
            raise ValueError(f"{label} must be a finite number; got {text!r}")
        return value

    def current_inputs(self) -> GuiInputs:
        """Read the six input groups into a GuiInputs record."""
        return GuiInputs(
            temperature_c=self._read_float(
                self.temperature_var, "Temperature T (°C)"
            ),
            duration_h=self._read_float(self.duration_var, "Duration t (h)"),
            ambient=self.ambient_var.get(),
            orientation=self.orientation_var.get(),
            rate_model=self.rate_model_var.get(),
            species=self.species_var.get(),
            background_cm3=self._read_float(
                self.background_var, "Background C_B (cm^-3)"
            ),
            initial_oxide_nm=self._read_float(
                self.initial_oxide_var,
                "Initial oxide x_i (nm)",
                optional=True,
            ),
            tau_h=self._read_float(
                self.tau_var, "tau (h)", optional=True
            ),
            sequence=self.sequence_var.get(),
        )

    def _parse_text_float(
        self,
        text: str,
        label: str,
        *,
        optional: bool = False,
    ) -> float | None:
        cleaned = text.strip()
        if not cleaned:
            if optional:
                return None
            raise ValueError(f"{label} is required")
        try:
            value = float(cleaned)
        except ValueError:
            raise ValueError(f"{label} must be a number; got {cleaned!r}") from None
        if not math.isfinite(value):
            raise ValueError(f"{label} must be a finite number; got {cleaned!r}")
        return value

    def _sync_row0_from_legacy(self, *_args: Any) -> None:
        if self._syncing or len(self.oxidation_rows) != 1:
            return
        row = self.oxidation_rows[0]
        self._syncing = True
        try:
            row["ambient_var"].set(self.ambient_var.get())
            row["temp_var"].set(self.temperature_var.get())
            row["time_var"].set(self.duration_var.get())
        finally:
            self._syncing = False
        self._sequence_error = None
        self._sync_sequence_from_rows()

    def _format_sequence(self) -> str:
        return "; ".join(
            f"{row['ambient_var'].get().strip()} "
            f"{row['temp_var'].get().strip()} "
            f"{row['time_var'].get().strip()}"
            for row in self.oxidation_rows
        )

    def _sync_sequence_from_rows(self) -> None:
        """Write the step table legs into the sequence box."""
        text = self._format_sequence()
        if len(self.oxidation_rows) < 2 and not self.sequence_var.get().strip():
            text = ""
        if self.sequence_var.get() == text:
            return
        self._syncing = True
        try:
            self.sequence_var.set(text)
        finally:
            self._syncing = False

    def _on_sequence_edit(self, *_args: Any) -> None:
        if self._syncing:
            return
        text = self.sequence_var.get().strip()
        if not text:
            self._sequence_error = None
            self.set_oxidation_rows(
                [
                    (
                        self.ambient_var.get(),
                        self.temperature_var.get(),
                        self.duration_var.get(),
                    )
                ]
            )
            self.status_var.set(
                "Sequence cleared; using the single-step fields."
            )
            return
        try:
            legs = _parse_sequence(text)
        except ValueError as exc:
            self._sequence_error = str(exc)
            self.status_var.set(
                "Sequence text is not valid yet; fix it or edit the step table."
            )
            return
        self._sequence_error = None
        rows = [
            (
                leg.ambient,
                _format_leg_number(leg.temperature_c),
                _format_leg_number(leg.duration_h),
            )
            for leg in legs
        ]
        self.set_oxidation_rows(rows)
        self._sync_sequence_from_rows()
        self.table_dirty = True
        self.status_var.set("Sequence edited; press Compute to run the recipe.")

    def _on_row_edit(self, *_args: Any) -> None:
        if self._syncing:
            return
        self.table_dirty = True
        self._sequence_error = None
        self._sync_sequence_from_rows()
        self.status_var.set("Step table edited; press Compute to run the recipe.")

    def _on_workflow_edit(self) -> None:
        if self._syncing:
            return
        self.table_dirty = True
        self.status_var.set("Recipe inputs edited; press Compute to run the recipe.")

    def set_oxidation_rows(
        self,
        rows: list[tuple[str, str, str]],
    ) -> None:
        """Replace the oxidation step table without marking it dirty."""
        for row in self.oxidation_rows:
            row["frame"].destroy()
        self.oxidation_rows = []
        self._syncing = True
        try:
            for ambient, temperature, time_h in rows:
                self.add_oxidation_row(
                    ambient=ambient,
                    temperature=temperature,
                    time_h=time_h,
                    mark_dirty=False,
                )
        finally:
            self._syncing = False
        self.table_dirty = False

    def add_oxidation_row(
        self,
        ambient: str = "dry",
        temperature: str = "1000",
        time_h: str = "1",
        *,
        mark_dirty: bool = True,
    ) -> None:
        """Append one editable oxidation leg row to the step table."""
        if tk is None or ttk is None:  # pragma: no cover - GUI only
            raise RuntimeError("Tkinter is not available")
        frame = ttk.Frame(self.oxidation_rows_frame)
        frame.pack(fill=tk.X, pady=(1, 0))
        ambient_var = tk.StringVar(value=ambient)
        temp_var = tk.StringVar(value=str(temperature))
        time_var = tk.StringVar(value=str(time_h))
        combo = ttk.Combobox(
            frame,
            textvariable=ambient_var,
            values=list(AMBIENTS),
            state="readonly",
            width=4,
        )
        combo.pack(side=tk.LEFT)
        temp_entry = ttk.Entry(frame, textvariable=temp_var, width=7)
        temp_entry.pack(side=tk.LEFT, padx=(2, 0))
        time_entry = ttk.Entry(frame, textvariable=time_var, width=7)
        time_entry.pack(side=tk.LEFT, padx=(2, 0))
        remove = ttk.Button(
            frame,
            text="x",
            width=2,
            command=lambda: self.remove_oxidation_row(
                self.oxidation_rows.index(row_record)
            ),
        )
        remove.pack(side=tk.LEFT, padx=(2, 0))
        row_record: dict[str, Any] = {
            "frame": frame,
            "ambient_var": ambient_var,
            "temp_var": temp_var,
            "time_var": time_var,
            "ambient_combo": combo,
            "temp_entry": temp_entry,
            "time_entry": time_entry,
            "remove_button": remove,
        }
        self.oxidation_rows.append(row_record)
        self._remove_container_focus(frame)
        self._bind_focus_scroll(frame)
        self._refresh_row_accessible_names()
        ambient_var.trace_add("write", self._on_row_edit)
        temp_var.trace_add("write", self._on_row_edit)
        time_var.trace_add("write", self._on_row_edit)
        if mark_dirty and not self._syncing:
            self.table_dirty = True
            self._sequence_error = None
            self._sync_sequence_from_rows()

    def remove_oxidation_row(self, index: int) -> None:
        """Remove one oxidation row by index."""
        if not (0 <= index < len(self.oxidation_rows)):
            return
        row = self.oxidation_rows.pop(index)
        row["frame"].destroy()
        self._refresh_row_accessible_names()
        if not self._syncing:
            self.table_dirty = True
            self._sequence_error = None
            self._sync_sequence_from_rows()

    def get_oxidation_rows(self) -> tuple[StepRow, ...]:
        """Read and validate the oxidation step table rows."""
        rows: list[StepRow] = []
        for index, row in enumerate(self.oxidation_rows, start=1):
            ambient = row["ambient_var"].get()
            temperature = self._parse_text_float(
                row["temp_var"].get(), f"Step {index} temperature"
            )
            time_h = self._parse_text_float(
                row["time_var"].get(), f"Step {index} time"
            )
            assert temperature is not None and time_h is not None
            rows.append(StepRow(ambient, temperature, time_h))
        return tuple(rows)

    def _workflow_active(self) -> bool:
        return (
            self.table_dirty
            or bool(self.predep_enabled_var.get())
            or bool(self.drivein_enabled_var.get())
        )

    def current_recipe(self, name: str | None = None) -> Recipe:
        """Build the current GUI state as a validated Recipe."""
        if self._sequence_error:
            raise ValueError(self._sequence_error)
        legs = tuple(
            OxidationLeg(row.ambient, row.temperature_c, row.time_h)
            for row in self.get_oxidation_rows()
        )
        predeposition = None
        if self.predep_enabled_var.get():
            surface_text = self.predep_surface_var.get().strip()
            surface = (
                None
                if not surface_text
                else self._parse_text_float(
                    surface_text, "Predeposition surface C_s"
                )
            )
            predep_temp = self._read_float(
                self.predep_temp_var, "Predeposition temperature"
            )
            predep_time = self._read_float(
                self.predep_time_var, "Predeposition time"
            )
            assert predep_temp is not None and predep_time is not None
            predeposition = Predeposition(
                self.predep_species_var.get(),
                predep_temp,
                predep_time,
                surface,
            )
        drivein = None
        if self.drivein_enabled_var.get():
            drive_temp = self._read_float(
                self.drivein_temp_var, "Drive-in temperature"
            )
            drive_time = self._read_float(
                self.drivein_time_var, "Drive-in time"
            )
            assert drive_temp is not None and drive_time is not None
            drivein = DriveIn(drive_temp, drive_time)
        background = self._read_float(
            self.background_var, "Background C_B (cm^-3)"
        )
        assert background is not None
        initial_oxide = self._read_float(
            self.initial_oxide_var,
            "Initial oxide x_i (nm)",
            optional=True,
        )
        tau = self._read_float(
            self.tau_var, "tau (h)", optional=True
        )
        return build_recipe(
            name=name or self.recipe_name,
            oxidation_steps=tuple(
                StepRow(leg.ambient, leg.temperature_c, leg.time_h)
                for leg in legs
            ),
            predeposition=predeposition,
            drivein=drivein,
            background_cm3=background,
            orientation=self.orientation_var.get(),
            rate_model=self.rate_model_var.get(),
            initial_oxide_nm=0.0 if initial_oxide is None else initial_oxide,
            tau_override_h=tau,
        )

    def apply_recipe(self, recipe: Recipe) -> None:
        """Load a Recipe into the GUI form and step table."""
        if not isinstance(recipe, Recipe):
            raise ValueError(
                f"recipe must be a fabsim.recipe.Recipe; got {type(recipe).__name__}"
            )
        self.recipe_name = recipe.name
        self._syncing = True
        try:
            self.orientation_var.set(recipe.orientation)
            self.rate_model_var.set(recipe.rate_model)
            self.background_var.set(f"{recipe.background_cm3:g}")
            self.initial_oxide_var.set(
                "" if recipe.initial_oxide_nm == 0.0 else f"{recipe.initial_oxide_nm:g}"
            )
            self.tau_var.set(
                "" if recipe.tau_override_h is None else f"{recipe.tau_override_h:g}"
            )
            if recipe.oxidation_steps:
                first = recipe.oxidation_steps[0]
                self.temperature_var.set(f"{first.temperature_c:g}")
                self.duration_var.set(f"{first.time_h:g}")
                self.ambient_var.set(first.ambient)
                if len(recipe.oxidation_steps) > 1:
                    self.sequence_var.set(
                        "; ".join(
                            f"{leg.ambient} {_format_leg_number(leg.temperature_c)} "
                            f"{_format_leg_number(leg.time_h)}"
                            for leg in recipe.oxidation_steps
                        )
                    )
                else:
                    self.sequence_var.set("")
            else:
                self.sequence_var.set("")
            predep = recipe.predeposition
            self.predep_enabled_var.set(predep is not None)
            if predep is not None:
                self.predep_species_var.set(predep.species)
                self.predep_temp_var.set(f"{predep.temperature_c:g}")
                self.predep_time_var.set(f"{predep.time_s:g}")
                self.predep_surface_var.set(
                    "" if predep.surface_cm3 is None else f"{predep.surface_cm3:g}"
                )
                self.species_var.set(predep.species)
            drive = recipe.drivein
            self.drivein_enabled_var.set(drive is not None)
            if drive is not None:
                self.drivein_temp_var.set(f"{drive.temperature_c:g}")
                self.drivein_time_var.set(f"{drive.time_s:g}")
        finally:
            self._syncing = False
        self.set_oxidation_rows(
            [
                (
                    leg.ambient,
                    _format_leg_number(leg.temperature_c),
                    _format_leg_number(leg.time_h),
                )
                for leg in recipe.oxidation_steps
            ]
        )
        self.table_dirty = True

    def save_recipe(self, path: str | Path | None = None) -> Path | None:
        """Save the current GUI state as a recipe JSON file."""
        if path is None:
            if filedialog is None:  # pragma: no cover - GUI only
                raise RuntimeError("Tkinter is not available")
            selected = filedialog.asksaveasfilename(
                title="Save recipe",
                defaultextension=".json",
                filetypes=[("Recipe JSON", "*.json"), ("All files", "*")],
            )
            if not selected:
                return None
            path = selected
        recipe = self.current_recipe(self.recipe_name)
        written = recipe.save(path)
        self.last_recipe = recipe
        self.status_var.set(f"Saved recipe to {written}.")
        return written

    def load_recipe(self, path: str | Path | None = None) -> Recipe | None:
        """Load a recipe JSON file into the form and recompute."""
        if path is None:
            if filedialog is None:  # pragma: no cover - GUI only
                raise RuntimeError("Tkinter is not available")
            selected = filedialog.askopenfilename(
                title="Load recipe",
                filetypes=[("Recipe JSON", "*.json"), ("All files", "*")],
            )
            if not selected:
                return None
            path = selected
        recipe = Recipe.load(path)
        self.apply_recipe(recipe)
        self.update_outputs()
        self.status_var.set(f"Loaded recipe from {path}.")
        return recipe

    def export_json(self, path: str | Path | None = None) -> Path | None:
        """Run the current recipe and export its JSON result."""
        if path is None:
            if filedialog is None:  # pragma: no cover - GUI only
                raise RuntimeError("Tkinter is not available")
            selected = filedialog.asksaveasfilename(
                title="Export run JSON",
                defaultextension=".json",
                filetypes=[("Run JSON", "*.json"), ("All files", "*")],
            )
            if not selected:
                return None
            path = selected
        recipe = self.current_recipe(self.recipe_name)
        result = run_gui_recipe(recipe)
        written = write_json(result, path)
        self.last_recipe = recipe
        self.last_run_result = result
        self.status_var.set(f"Exported JSON to {written}.")
        return written

    def copy_json(self) -> None:
        """Copy the current recipe run result as JSON to the clipboard."""
        try:
            recipe = self.current_recipe(self.recipe_name)
            result = run_gui_recipe(recipe)
        except ValueError as exc:
            self.error_var.set(f"error: {typeset_text(str(exc))}")
            return
        self.last_recipe = recipe
        self.last_run_result = result
        text = json.dumps(result, indent=2, sort_keys=True)
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update_idletasks()
        self.root.update()
        self.status_var.set("Run JSON copied to clipboard.")

    def export_plot(
        self,
        kind: str,
        path: str | Path | None = None,
    ) -> Path | None:
        """Export the current recipe's oxidation or profile plot."""
        if path is None:
            if filedialog is None:  # pragma: no cover - GUI only
                raise RuntimeError("Tkinter is not available")
            selected = filedialog.asksaveasfilename(
                title=f"Export {kind} plot",
                defaultextension=".png",
                filetypes=[
                    ("PNG image", "*.png"),
                    ("PDF document", "*.pdf"),
                    ("All files", "*"),
                ],
            )
            if not selected:
                return None
            path = selected
        recipe = self.current_recipe(self.recipe_name)
        from .plotting import export_plot as _export_plot

        written = _export_plot(recipe, kind, path)
        if written.suffix.lower() == ".txt":
            self.status_var.set(
                f"Matplotlib unavailable; wrote text fallback {written}."
            )
        else:
            self.status_var.set(f"Exported {kind} plot to {written}.")
        return written

    def compare_files(
        self,
        a_path: str | Path,
        b_path: str | Path,
    ) -> dict[str, Any]:
        """Compare two recipe or run JSON files and show the diff dialog."""
        result_a = _load_run_or_recipe_file(a_path)
        result_b = _load_run_or_recipe_file(b_path)
        diff = compare(result_a, result_b)
        self._show_dialog("Compare", format_compare_text(diff))
        self.status_var.set(
            "Compared two recipes: "
            + ("identical." if diff["identical"] else f"{len(diff['changed'])} changed outputs.")
        )
        return diff

    def compare_dialog(self) -> None:
        if filedialog is None:  # pragma: no cover - GUI only
            raise RuntimeError("Tkinter is not available")
        first = filedialog.askopenfilename(
            title="Compare: choose A",
            filetypes=[("Recipe or run JSON", "*.json"), ("All files", "*")],
        )
        if not first:
            return
        second = filedialog.askopenfilename(
            title="Compare: choose B",
            filetypes=[("Recipe or run JSON", "*.json"), ("All files", "*")],
        )
        if not second:
            return
        self.compare_files(first, second)

    def open_sweep_dialog(self, recipe: Recipe | None = None) -> "SweepDialog":
        """Open the sweep dialog for the current recipe."""
        if self.sweep_dialog is not None:
            try:
                self.sweep_dialog.window.destroy()
            except tk.TclError:  # pragma: no cover - already closed
                pass
        self.sweep_dialog = SweepDialog(
            self, recipe if recipe is not None else self.current_recipe(self.recipe_name)
        )
        return self.sweep_dialog

    def provenance_text(self) -> str:
        """Return provenance for the current recipe or last run."""
        result = self.last_run_result
        if result is None:
            try:
                recipe = self.current_recipe(self.recipe_name)
                result = run_gui_recipe(recipe)
            except ValueError:
                result = None
        if result is None:
            return f"fabsim {__version__}\nNo current result."
        return provenance_text(result)

    def _clear_outputs(self) -> None:
        self.headline_var.set("—")
        self.sentence_var.set(
            "No current result; fix the input error and press Compute."
        )
        self.details_var.set("")
        for text_widget in self.section_texts.values():
            text_widget.configure(state="normal")
            text_widget.delete("1.0", tk.END)
            text_widget.configure(state="disabled")

    def update_outputs(self) -> None:
        """Recompute and refresh the result card and four output panels."""
        try:
            if self._workflow_active():
                recipe = self.current_recipe(self.recipe_name)
                result = run_gui_recipe(recipe)
                self.last_recipe = recipe
                self.last_run_result = result
                self.last_result = None
                self.report_override = None
                self.error_var.set("")
                self.status_var.set("Recipe run.")
                headline, sentence = format_recipe_card(result)
                self.headline_var.set(headline)
                self.sentence_var.set(sentence)
                self.details_var.set(
                    typeset_text(
                        f"Version {result['version']} | rate model "
                        f"{result['rate_model']} | UTC {result['timestamp_utc']}"
                    )
                )
                sections = format_recipe_panels(result)
                for heading, text_widget in self.section_texts.items():
                    text_widget.configure(state="normal")
                    text_widget.delete("1.0", tk.END)
                    _insert_typeset(
                        text_widget, sections[heading], greek=self.greek
                    )
                    text_widget.configure(state="disabled")
                self.refresh_report_text()
                return
            inputs = self.current_inputs()
            result = compute(inputs)
        except ValueError as exc:
            self.last_result = None
            self.last_recipe = None
            self.last_run_result = None
            self.report_override = None
            self._clear_outputs()
            self.error_var.set(f"error: {typeset_text(str(exc))}")
            self.status_var.set("Old outputs cleared after failed compute.")
            self.refresh_report_text()
            return
        self.error_var.set("")
        self.status_var.set("")
        self.last_result = result
        self.last_recipe = None
        self.last_run_result = None
        self.report_override = None
        headline, sentence = format_result_card(result, inputs)
        self.headline_var.set(headline)
        self.sentence_var.set(sentence)
        self.details_var.set(format_details(result))
        sections = format_panels(result)
        for heading, text_widget in self.section_texts.items():
            text_widget.configure(state="normal")
            text_widget.delete("1.0", tk.END)
            _insert_typeset(text_widget, sections[heading], greek=self.greek)
            text_widget.configure(state="disabled")
        self.refresh_report_text()

    def _set_input_values(self, values: dict[str, Any]) -> None:
        self._syncing = True
        try:
            self.temperature_var.set(values["temperature"])
            self.duration_var.set(values["duration"])
            self.sequence_var.set(values["sequence"])
            self.ambient_var.set(values["ambient"])
            self.orientation_var.set(values["orientation"])
            self.rate_model_var.set(values["rate_model"])
            self.species_var.set(values["species"])
            self.background_var.set(values["background"])
            self.initial_oxide_var.set(values["initial_oxide"])
            self.tau_var.set(values["tau"])
            self.predep_enabled_var.set(
                bool(values.get("predep_enabled", False))
            )
            self.predep_species_var.set(
                str(values.get("predep_species", "B"))
            )
            self.predep_temp_var.set(str(values.get("predep_temp", "900")))
            self.predep_time_var.set(str(values.get("predep_time", "600")))
            self.predep_surface_var.set(
                str(values.get("predep_surface", "1.3e20"))
            )
            self.drivein_enabled_var.set(
                bool(values.get("drivein_enabled", False))
            )
            self.drivein_temp_var.set(
                str(values.get("drivein_temp", "1100"))
            )
            self.drivein_time_var.set(
                str(values.get("drivein_time", "3600"))
            )
        finally:
            self._syncing = False
        self.recipe_name = "gui_recipe"
        sequence = str(values["sequence"]).strip()
        if sequence:
            try:
                parsed = _parse_sequence(sequence)
                rows = [
                    (
                        leg.ambient,
                        _format_leg_number(leg.temperature_c),
                        _format_leg_number(leg.duration_h),
                    )
                    for leg in parsed
                ]
            except ValueError:
                rows = [
                    (
                        values["ambient"],
                        values["temperature"],
                        values["duration"],
                    )
                ]
        else:
            rows = [
                (
                    values["ambient"],
                    values["temperature"],
                    values["duration"],
                )
            ]
        self.set_oxidation_rows(rows)

    def apply_preset(self, name: str) -> None:
        """Load a named preset or example and recompute."""
        values = PRESET_VALUES.get(name) or EXAMPLES[name]
        self._set_input_values(values)
        self.update_outputs()

    def reset_inputs(self) -> None:
        """Return the input form to the default dry 1000 C 1 h case."""
        self._set_input_values(DEFAULT_INPUT_VALUES)
        self.error_var.set("")
        self.status_var.set("")
        self.update_outputs()

    def copy_report(self) -> None:
        """Copy the current result's format_report text to the clipboard."""
        if self.report_override is not None:
            text = self.report_override
        elif self.last_result is not None:
            text = format_report(self.last_result)
        elif self.last_run_result is not None:
            text = format_result_text(self.last_run_result)
        else:
            self.error_var.set("error: no current result to copy")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update_idletasks()
        self.root.update()
        self.status_var.set("Report copied to clipboard.")

    def quick_start_text(self) -> str:
        return (
            "1. Set the temperature, duration or sequence, ambient, orientation, "
            "dopant species and background concentration.\n"
            "2. Press Compute or Return. The result card shows the headline oxide "
            "thickness and the four panels show the details.\n"
            "3. Use the Presets or Load example menu for the worked cases: dry "
            "100 nm at 1000 °C, wet 500 nm at 1100 °C and Deck 05 boron.\n"
            "4. Press Copy report to copy the four panels as text.\n"
            "5. Use the Details row for model sources and constants."
        )

    def shortcuts_text(self) -> str:
        return (
            "Return: Compute\n"
            "Ctrl+A: Select all text in a field\n"
            "Ctrl+Shift+C: Copy report\n"
            "Ctrl+O: Load recipe\n"
            "Ctrl+S: Save recipe\n"
            "Ctrl+E: Export JSON\n"
            "Ctrl+Shift+R: Open sweep dialog\n"
            "Ctrl+Shift+E: Export sweep CSV (in sweep dialog)\n"
            "Ctrl+R: Reset inputs\n"
            "Ctrl++: Increase font size\n"
            "Ctrl+-: Decrease font size\n"
            "Ctrl+Shift+T: Cycle light, dark and system themes\n"
            "F1: Quick start\n"
            "F2: About\n"
            "Escape: Close a dialog\n"
            "Ctrl+Q: Quit"
        )

    def about_text(self) -> str:
        base = (
            f"fabsim {__version__}\n\n"
            "Models and sources:\n"
            "- Deal-Grove thermal oxidation: Deal & Grove 1965, "
            "doi:10.1063/1.1713945; D04 s11-s16; Plummer et al. 2000, Table 6.2.\n"
            "- Intrinsic dopant diffusion: D05 s11-s12 and s20; "
            "Plummer et al. 2000, Table 7.3.\n"
            "- Thermal budget: D05 s22; Plummer et al. 2000, Table 7.3.\n\n"
            "Full constants and references: constants.md and references.md."
        )
        return base + "\n\nCurrent provenance:\n" + self.provenance_text()

    def _show_dialog(self, title: str, text: str) -> "tk.Toplevel":
        if tk is None or ttk is None:  # pragma: no cover - GUI only
            raise RuntimeError("Tkinter is not available")
        if self.dialog is not None:
            try:
                self.dialog.destroy()
            except tk.TclError:  # pragma: no cover - already closed
                pass
        previous = self.root.focus_get()
        if previous is None:
            previous = getattr(self, "temperature_entry", None)
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.transient(self.root)
        dialog.configure(background=self.palette.window_bg)

        def close_dialog(_event: "tk.Event | None" = None) -> str:
            try:
                dialog.destroy()
            except tk.TclError:  # pragma: no cover - already closed
                pass
            if previous is not None:
                def restore() -> None:
                    try:
                        self.root.focus_force()
                        if previous.winfo_exists():
                            previous.focus_set()
                    except tk.TclError:  # pragma: no cover - old widget gone
                        pass

                self.root.after_idle(restore)
            return "break"

        label = ttk.Label(
            dialog,
            text=text,
            justify="left",
            wraplength=560,
            padding=12,
            takefocus=0,
        )
        label.pack(anchor="w")
        close_button = ttk.Button(dialog, text="Close", command=close_dialog)
        close_button.pack(pady=(0, 10))
        self._set_accessible(close_button, f"Close {title}")
        dialog.bind("<Return>", close_dialog)
        dialog.bind("<Escape>", close_dialog)
        self.dialog = dialog
        self.dialog_text_widget = label
        dialog.after_idle(close_button.focus_set)
        return dialog

    def show_quick_start(self) -> "tk.Toplevel":
        return self._show_dialog("Quick start", self.quick_start_text())

    def show_shortcuts(self) -> "tk.Toplevel":
        return self._show_dialog("Shortcuts", self.shortcuts_text())

    def show_about(self) -> "tk.Toplevel":
        return self._show_dialog("About fabsim", self.about_text())

    def show_provenance(self) -> "tk.Toplevel":
        return self._show_dialog("Provenance", self.provenance_text())


class SweepDialog:
    """Tkinter sweep dialog that runs a recipe sweep in a background thread."""

    def __init__(self, app: FabricationGUI, recipe: Recipe) -> None:
        if tk is None or ttk is None:  # pragma: no cover - GUI only
            raise RuntimeError("Tkinter is not available")
        self.app = app
        self.recipe = recipe
        self.window = tk.Toplevel(app.root)
        self.window.title(f"Sweep: {recipe.name}")
        self.window.transient(app.root)
        self.done = False
        self.error: str | None = None
        self.rows: list[dict[str, Any]] | None = None
        self.manifest: dict[str, Any] | None = None
        self.spec: dict[str, Any] | None = None
        self._queue: queue.Queue[tuple[str, Any, Any]] = queue.Queue()
        self._thread: threading.Thread | None = None

        target, start, stop = self._defaults(recipe)
        self.target_var = tk.StringVar(value=target)
        self.start_var = tk.StringVar(value=f"{start:g}")
        self.stop_var = tk.StringVar(value=f"{stop:g}")
        self.steps_var = tk.StringVar(value="10")
        self.progress_var = tk.DoubleVar(value=0.0)
        self.status_var = tk.StringVar(value="Ready.")

        frame = ttk.Frame(self.window, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        row = ttk.Frame(frame)
        row.pack(fill=tk.X)
        ttk.Label(row, text="Target", takefocus=0).pack(side=tk.LEFT)
        self.target_combo = ttk.Combobox(
            row,
            textvariable=self.target_var,
            values=list(SWEEP_TARGETS),
            state="readonly",
            width=24,
        )
        self.target_combo.pack(side=tk.LEFT, padx=(4, 8))
        ttk.Label(row, text="Start", takefocus=0).pack(side=tk.LEFT)
        self.start_entry = ttk.Entry(row, textvariable=self.start_var, width=10)
        self.start_entry.pack(side=tk.LEFT, padx=(4, 8))
        ttk.Label(row, text="Stop", takefocus=0).pack(side=tk.LEFT)
        self.stop_entry = ttk.Entry(row, textvariable=self.stop_var, width=10)
        self.stop_entry.pack(side=tk.LEFT, padx=(4, 8))
        ttk.Label(row, text="Steps", takefocus=0).pack(side=tk.LEFT)
        self.steps_entry = ttk.Entry(row, textvariable=self.steps_var, width=6)
        self.steps_entry.pack(side=tk.LEFT, padx=(4, 8))

        buttons = ttk.Frame(frame)
        buttons.pack(fill=tk.X, pady=(8, 4))
        self.run_button = ttk.Button(buttons, text="Run sweep", command=self.run)
        self.run_button.pack(side=tk.LEFT)
        self.export_button = ttk.Button(
            buttons,
            text="Export CSV...",
            command=lambda: self.export_csv(),
            state="disabled",
        )
        self.export_button.pack(side=tk.LEFT, padx=(6, 0))

        self.progress = ttk.Progressbar(
            frame,
            variable=self.progress_var,
            maximum=100.0,
        )
        self.progress.pack(fill=tk.X, pady=(4, 4))
        self.status_label = ttk.Label(
            frame, textvariable=self.status_var, takefocus=0
        )
        self.status_label.pack(anchor="w")
        self.result_text = tk.Text(
            frame,
            height=12,
            width=78,
            wrap="word",
            font=app.mono_font,
            takefocus=0,
        )
        self.result_text.pack(fill=tk.BOTH, expand=True, pady=(4, 0))
        self.result_text.configure(state="disabled")
        for widget, name in (
            (self.target_combo, "Sweep target"),
            (self.start_entry, "Sweep start"),
            (self.stop_entry, "Sweep stop"),
            (self.steps_entry, "Sweep steps"),
            (self.run_button, "Run sweep"),
            (self.export_button, "Export sweep CSV"),
        ):
            app._set_accessible(widget, name)
        self.window.bind("<Return>", self._on_return)
        self.window.bind("<Escape>", self._on_escape)
        self.window.bind("<Control-e>", self._on_export)
        self.window.bind("<Control-E>", self._on_export)
        self.window.bind("<Control-Shift-E>", self._on_export)
        self.window.bind("<Control-Shift-e>", self._on_export)
        app._remove_container_focus(self.window)
        self.apply_theme(app.palette)
        self.window.after_idle(self.target_combo.focus_set)

    def apply_theme(self, palette: Any) -> None:
        """Apply the current palette to this dialog's plain Tk widgets."""
        self.window.configure(background=palette.window_bg)
        self.app._style_text_widget(self.result_text)

    def _on_return(self, _event: "tk.Event | None" = None) -> str:
        self.run()
        return "break"

    def _on_escape(self, _event: "tk.Event | None" = None) -> str:
        try:
            self.window.destroy()
        except tk.TclError:  # pragma: no cover - already closed
            pass
        try:
            self.app.root.focus_force()
            self.app.temperature_entry.focus_set()
        except tk.TclError:  # pragma: no cover - app closing
            pass
        return "break"

    def _on_export(self, _event: "tk.Event | None" = None) -> str:
        if self.rows is not None:
            self.export_csv()
        return "break"

    @staticmethod
    def _defaults(recipe: Recipe) -> tuple[str, float, float]:
        if recipe.oxidation_steps:
            temp = recipe.oxidation_steps[0].temperature_c
            return (
                "oxidation_temperature_c",
                max(700.0, temp - 100.0),
                min(1200.0, temp + 100.0),
            )
        if recipe.predeposition is not None:
            temp = recipe.predeposition.temperature_c
            return (
                "predep_temperature_c",
                max(700.0, temp - 50.0),
                min(1200.0, temp + 50.0),
            )
        if recipe.drivein is not None:
            temp = recipe.drivein.temperature_c
            return (
                "drivein_temperature_c",
                max(700.0, temp - 50.0),
                min(1200.0, temp + 50.0),
            )
        return ("background_cm3", 1.0e15, 1.0e17)

    def _set_result_text(self, text: str) -> None:
        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert("1.0", text)
        self.result_text.configure(state="disabled")

    def run(self) -> None:
        """Start the sweep in a background thread."""
        if self._thread is not None and self._thread.is_alive():
            return
        try:
            target = self.target_var.get().strip()
            start = float(self.start_var.get())
            stop = float(self.stop_var.get())
            steps = int(self.steps_var.get())
            from .study import parse_sweep_spec

            spec = parse_sweep_spec(f"{target}:{start:g}:{stop:g}:{steps}")
        except (ValueError, TypeError) as exc:
            self.error = str(exc)
            self.status_var.set(f"error: {exc}")
            self._set_result_text(f"error: {exc}")
            return
        self.spec = spec
        self.done = False
        self.error = None
        self.rows = None
        self.manifest = None
        self.progress_var.set(0.0)
        self.export_button.configure(state="disabled")
        self.run_button.configure(state="disabled")
        self.status_var.set("Running sweep...")
        self._set_result_text("")
        self._thread = threading.Thread(
            target=self._worker,
            args=(spec["target"], spec["values"]),
            daemon=True,
        )
        self._thread.start()
        self.window.after(20, self._poll)

    def _worker(self, target: str, values: list[float]) -> None:
        try:
            rows: list[dict[str, Any]] = []
            for index, value in enumerate(values):
                row = study_sweep(self.recipe, target, [value])[0]
                rows.append(row)
                self._queue.put(("progress", index + 1, len(values)))
            self._queue.put(("done", rows, None))
        except Exception as exc:  # pragma: no cover - surfaced in dialog
            self._queue.put(("error", str(exc), None))

    def _poll(self) -> None:
        finished = False
        try:
            while True:
                kind, first, second = self._queue.get_nowait()
                if kind == "progress":
                    total = second or 1
                    self.progress_var.set(100.0 * first / total)
                    self.status_var.set(f"Running sweep: {first}/{total}")
                elif kind == "done":
                    rows = first
                    assert self.spec is not None
                    self.rows = rows
                    self.manifest = build_sweep_manifest(
                        self.recipe,
                        self.spec["target"],
                        self.spec["values"],
                        rows,
                        sweep_spec=self.spec,
                        files=["sweep.csv", "manifest.json"],
                    )
                    self.progress_var.set(100.0)
                    self.status_var.set(f"Done: {len(rows)} rows.")
                    lines = [
                        f"Target: {self.spec['target']}",
                        f"Rows: {len(rows)}",
                        f"First: {rows[0]}",
                        f"Last: {rows[-1]}",
                    ]
                    self._set_result_text("\n".join(lines))
                    self.export_button.configure(state="normal")
                    self.run_button.configure(state="normal")
                    self.done = True
                    self.app.status_var.set(
                        f"Sweep finished: {len(rows)} rows."
                    )
                    finished = True
                elif kind == "error":
                    self.error = first
                    self.status_var.set(f"error: {first}")
                    self._set_result_text(f"error: {first}")
                    self.run_button.configure(state="normal")
                    self.done = True
                    finished = True
        except queue.Empty:
            pass
        if not finished and not self.done:
            self.window.after(20, self._poll)

    def wait(self, timeout: float = 5.0) -> None:
        """Process Tk events until the worker finishes (for tests/scripts)."""
        import time

        deadline = time.monotonic() + timeout
        while not self.done and time.monotonic() < deadline:
            try:
                self.app.root.update()
            except tk.TclError:  # pragma: no cover - window closed
                break
            time.sleep(0.005)
        if not self.done:
            raise TimeoutError("sweep dialog did not finish in time")

    def export_csv(self, out_dir: str | Path | None = None) -> Path | None:
        """Write sweep.csv and manifest.json for the completed sweep."""
        if self.rows is None or self.spec is None:
            raise ValueError("run the sweep before exporting CSV")
        if out_dir is None:
            if filedialog is None:  # pragma: no cover - GUI only
                raise RuntimeError("Tkinter is not available")
            selected = filedialog.askdirectory(title="Export sweep CSV")
            if not selected:
                return None
            out_dir = selected
        target_dir = Path(out_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        write_csv(self.rows, target_dir / "sweep.csv")
        self.manifest = build_sweep_manifest(
            self.recipe,
            self.spec["target"],
            self.spec["values"],
            self.rows,
            sweep_spec=self.spec,
            files=["sweep.csv", "manifest.json"],
        )
        write_json(self.manifest, target_dir / "manifest.json")
        self.status_var.set(f"Exported sweep to {target_dir}.")
        self.app.status_var.set(f"Exported sweep to {target_dir}.")
        return target_dir


def launch_gui() -> int:
    """Open the Tkinter window and return 0 when it closes."""
    if tk is None or ttk is None:
        print(
            "error: tkinter is not available; install Python with Tk support "
            "to use --gui",
            file=sys.stderr,
        )
        return 2
    try:
        root = tk.Tk()
        FabricationGUI(root)
        root.mainloop()
    except tk.TclError as exc:
        message = " ".join(str(exc).split())
        print(f"error: cannot open GUI display: {message}", file=sys.stderr)
        return 1
    return 0


def main() -> int:
    """Entry point for the `fabsim-gui` script."""
    return launch_gui()
