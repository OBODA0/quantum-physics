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
import math
import sys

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

try:  # Tkinter is optional so the compute path works on a headless machine.
    import tkinter as tk
    from tkinter import font as tkfont
    from tkinter import ttk
except ImportError:  # pragma: no cover - exercised by the blocked-import test
    tk = None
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
        width=max(16, len(text) + 2),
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
        self.root.geometry("1320x900")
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
        self.style = ttk.Style(root)
        self._configure_styles()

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
        self.error_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="")
        self.headline_var = tk.StringVar(value="")
        self.sentence_var = tk.StringVar(value="")
        self.details_var = tk.StringVar(value="")
        self.section_texts: dict[str, "tk.Text"] = {}
        self.tooltips: list[Tooltip] = []
        self.menus: dict[str, "tk.Menu"] = {}
        self.last_result: GuiResult | None = None
        self.dialog: "tk.Toplevel | None" = None
        self.dialog_text_widget: "ttk.Label | None" = None
        self._build_layout()
        self._build_menubar()
        self._bind_shortcuts()
        self.update_outputs()
        self.root.after_idle(self._focus_first_input)

    def _configure_styles(self) -> None:
        for style_name in (
            "TLabel",
            "TLabelframe.Label",
            "TButton",
            "TEntry",
            "TCombobox",
        ):
            self.style.configure(style_name, font=self.ui_font)

    def _apply_font_sizes(self) -> None:
        step = self.font_step
        for attr, base_key in (
            ("ui_font", "ui"),
            ("ui_small_font", "ui_small"),
            ("mono_font", "mono"),
            ("mono_small_font", "mono_small"),
            ("headline_font", "headline"),
        ):
            size = max(6, BASE_FONT_SIZES[base_key] + step)
            getattr(self, attr).configure(size=size)
        self._configure_styles()

    def increase_font(self) -> int:
        """Raise the font scale one step and return the UI font size."""
        self.font_step = min(self.font_step + 1, 12)
        self._apply_font_sizes()
        return int(self.ui_font.cget("size"))

    def decrease_font(self) -> int:
        """Lower the font scale one step and return the UI font size."""
        self.font_step = max(self.font_step - 1, -3)
        self._apply_font_sizes()
        return int(self.ui_font.cget("size"))

    def reset_font(self) -> int:
        """Return the font scale to its base size."""
        self.font_step = 0
        self._apply_font_sizes()
        return int(self.ui_font.cget("size"))

    def _add_tooltip(self, widget: "tk.Widget", text: str) -> None:
        self.tooltips.append(Tooltip(widget, text))

    def _build_layout(self) -> None:
        inputs = ttk.LabelFrame(self.root, text="Inputs", padding=(12, 8))
        inputs.pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=8)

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
            else:
                widget = ttk.Label(parent, text=text)
            widget.pack(anchor="w", pady=(2, 0))
            self._add_tooltip(widget, tip)
            return widget

        # 1. Temperature and rate model.
        group = add_group("1. Temperature and rate model")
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
        group = add_group("2. Duration or sequence")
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
        group = add_group("5. Dopant species and background")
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
        group = add_group("6. Initial oxide or time shift")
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
        self.compute_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))
        self.reset_button = ttk.Button(
            button_row, text="Reset", command=self.reset_inputs
        )
        self.reset_button.pack(side=tk.LEFT)
        self.copy_button = ttk.Button(
            inputs, text="Copy report", command=self.copy_report
        )
        self.copy_button.pack(fill=tk.X, pady=(0, 4))
        ttk.Label(
            inputs,
            textvariable=self.error_var,
            foreground="red",
            wraplength=240,
        ).pack(anchor="w")
        ttk.Label(
            inputs,
            textvariable=self.status_var,
            wraplength=240,
        ).pack(anchor="w")

        right = ttk.Frame(self.root)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=8, pady=8)

        card = ttk.LabelFrame(right, text="Result", padding=(12, 8))
        card.pack(fill=tk.X, pady=(0, 6))
        self.headline_label = ttk.Label(
            card,
            textvariable=self.headline_var,
            font=self.headline_font,
        )
        self.headline_label.pack(anchor="w")
        self.sentence_label = ttk.Label(
            card,
            textvariable=self.sentence_var,
            wraplength=850,
            justify="left",
        )
        self.sentence_label.pack(anchor="w", pady=(2, 0))

        details = ttk.LabelFrame(right, text="Details", padding=(8, 4))
        details.pack(fill=tk.X, pady=(0, 6))
        self.details_label = ttk.Label(
            details,
            textvariable=self.details_var,
            wraplength=850,
            justify="left",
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
                width=40,
                height=10,
                wrap="word",
                font=self.mono_font,
            )
            _configure_typography_tags(text, self.mono_small_font)
            text.pack(fill=tk.BOTH, expand=True)
            text.configure(state="disabled")
            self.section_texts[heading] = text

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
        menubar.add_cascade(label="View", menu=view_menu, underline=0)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(
            label="Quick start", command=self.show_quick_start
        )
        help_menu.add_command(label="Shortcuts", command=self.show_shortcuts)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu, underline=0)

        self.root.configure(menu=menubar)
        self.menus = {
            "File": file_menu,
            "Presets": presets_menu,
            "Load example": examples_menu,
            "View": view_menu,
            "Help": help_menu,
        }

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Return>", self._on_return)
        self.root.bind("<KP_Enter>", self._on_return)
        self.root.bind("<Control-Shift-C>", self._on_copy)
        self.root.bind("<Control-Shift-c>", self._on_copy)
        self.root.bind("<Control-r>", self._on_reset)
        self.root.bind("<Control-q>", lambda _event: self.root.destroy())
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

    def _on_return(self, _event: "tk.Event | None" = None) -> str:
        self.update_outputs()
        return "break"

    def _on_copy(self, _event: "tk.Event | None" = None) -> str:
        self.copy_report()
        return "break"

    def _on_reset(self, _event: "tk.Event | None" = None) -> str:
        self.reset_inputs()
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
            inputs = self.current_inputs()
            result = compute(inputs)
        except ValueError as exc:
            self.last_result = None
            self._clear_outputs()
            self.error_var.set(f"error: {typeset_text(str(exc))}")
            self.status_var.set("Old outputs cleared after failed compute.")
            return
        self.error_var.set("")
        self.status_var.set("")
        self.last_result = result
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

    def _set_input_values(self, values: dict[str, str]) -> None:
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
        if self.last_result is None:
            self.error_var.set("error: no current result to copy")
            return
        text = format_report(self.last_result)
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
            "Ctrl+Shift+C: Copy report\n"
            "Ctrl+R: Reset inputs\n"
            "Ctrl++: Increase font size\n"
            "Ctrl+-: Decrease font size\n"
            "Ctrl+Q: Quit"
        )

    def about_text(self) -> str:
        return (
            f"fabsim {__version__}\n\n"
            "Models and sources:\n"
            "- Deal-Grove thermal oxidation: Deal & Grove 1965, "
            "doi:10.1063/1.1713945; D04 s11-s16; Plummer et al. 2000, Table 6.2.\n"
            "- Intrinsic dopant diffusion: D05 s11-s12 and s20; "
            "Plummer et al. 2000, Table 7.3.\n"
            "- Thermal budget: D05 s22; Plummer et al. 2000, Table 7.3.\n\n"
            "Full constants and references: constants.md and references.md."
        )

    def _show_dialog(self, title: str, text: str) -> "tk.Toplevel":
        if tk is None or ttk is None:  # pragma: no cover - GUI only
            raise RuntimeError("Tkinter is not available")
        if self.dialog is not None:
            try:
                self.dialog.destroy()
            except tk.TclError:  # pragma: no cover - already closed
                pass
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.transient(self.root)
        label = ttk.Label(
            dialog,
            text=text,
            justify="left",
            wraplength=560,
            padding=12,
        )
        label.pack(anchor="w")
        ttk.Button(dialog, text="Close", command=dialog.destroy).pack(
            pady=(0, 10)
        )
        dialog.bind("<Return>", lambda _event: dialog.destroy())
        dialog.bind("<Escape>", lambda _event: dialog.destroy())
        self.dialog = dialog
        self.dialog_text_widget = label
        return dialog

    def show_quick_start(self) -> "tk.Toplevel":
        return self._show_dialog("Quick start", self.quick_start_text())

    def show_shortcuts(self) -> "tk.Toplevel":
        return self._show_dialog("Shortcuts", self.shortcuts_text())

    def show_about(self) -> "tk.Toplevel":
        return self._show_dialog("About fabsim", self.about_text())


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
