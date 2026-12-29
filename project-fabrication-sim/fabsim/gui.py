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

from .diffusion import diffusivity, predeposition
from .drivein import thermal_budget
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


class FabricationGUI:
    """Tkinter window with six input groups and four output panels."""

    def __init__(self, root: "tk.Tk") -> None:
        if tk is None or ttk is None:  # pragma: no cover - guarded by launch_gui
            raise RuntimeError("Tkinter is not available")
        self.root = root
        self.root.title("Fabrication simulator (fabsim)")
        self.root.geometry("1280x820")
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
        self.ui_font = tkfont.Font(root=root, family=ui_family, size=9)
        self.ui_small_font = tkfont.Font(root=root, family=ui_family, size=7)
        self.mono_font = tkfont.Font(root=root, family=mono_family, size=9)
        self.mono_small_font = tkfont.Font(root=root, family=mono_family, size=7)
        style = ttk.Style(root)
        for style_name in (
            "TLabel",
            "TLabelframe.Label",
            "TButton",
            "TEntry",
            "TCombobox",
        ):
            style.configure(style_name, font=self.ui_font)

        self.temperature_var = tk.StringVar(value="1000")
        self.duration_var = tk.StringVar(value="1")
        self.sequence_var = tk.StringVar(value="")
        self.ambient_var = tk.StringVar(value="dry")
        self.orientation_var = tk.StringVar(value="100")
        self.species_var = tk.StringVar(value="B")
        self.background_var = tk.StringVar(value="1e16")
        self.initial_oxide_var = tk.StringVar(value="")
        self.tau_var = tk.StringVar(value="")
        self.error_var = tk.StringVar(value="")
        self.section_texts: dict[str, "tk.Text"] = {}
        self._build_layout()
        self.update_outputs()

    def _build_layout(self) -> None:
        inputs = ttk.LabelFrame(self.root, text="Inputs", padding=(12, 8))
        inputs.pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=8)

        def add_group(title: str) -> ttk.Frame:
            frame = ttk.LabelFrame(inputs, text=title, padding=(8, 4))
            frame.pack(fill=tk.X, pady=(0, 6))
            return frame

        # 1. Temperature.
        group = add_group("1. Temperature T (°C)")
        ttk.Entry(group, textvariable=self.temperature_var, width=16).pack(
            anchor="w"
        )

        # 2. Duration or multi-step sequence.
        group = add_group("2. Duration t (h) or sequence")
        ttk.Entry(group, textvariable=self.duration_var, width=16).pack(
            anchor="w"
        )
        ttk.Label(
            group,
            text="Sequence: ambient T h; ...",
            wraplength=220,
        ).pack(anchor="w", pady=(4, 0))
        ttk.Entry(group, textvariable=self.sequence_var, width=24).pack(anchor="w")

        # 3. Ambient.
        group = add_group("3. Ambient")
        ttk.Combobox(
            group,
            textvariable=self.ambient_var,
            values=["dry", "wet"],
            state="readonly",
            width=10,
        ).pack(anchor="w")

        # 4. Orientation.
        group = add_group("4. Orientation")
        ttk.Combobox(
            group,
            textvariable=self.orientation_var,
            values=["100", "111"],
            state="readonly",
            width=10,
        ).pack(anchor="w")

        # 5. Dopant species and background concentration.
        group = add_group("5. Dopant species and background")
        ttk.Combobox(
            group,
            textvariable=self.species_var,
            values=["B", "P", "As"],
            state="readonly",
            width=10,
        ).pack(anchor="w")
        _rich_label(
            group,
            "Background C_B (cm^-3)",
            font=self.ui_font,
            small_font=self.ui_small_font,
            greek=self.greek,
        ).pack(anchor="w", pady=(4, 0))
        ttk.Entry(group, textvariable=self.background_var, width=16).pack(
            anchor="w"
        )

        # 6. Initial oxide or time shift.
        group = add_group("6. Initial oxide or time shift")
        _rich_label(
            group,
            "x_i (nm), blank to skip",
            font=self.ui_font,
            small_font=self.ui_small_font,
            greek=self.greek,
        ).pack(anchor="w")
        ttk.Entry(group, textvariable=self.initial_oxide_var, width=16).pack(
            anchor="w"
        )
        _rich_label(
            group,
            "tau (h), blank for tabulated tau",
            font=self.ui_font,
            small_font=self.ui_small_font,
            greek=self.greek,
        ).pack(anchor="w", pady=(4, 0))
        ttk.Entry(group, textvariable=self.tau_var, width=16).pack(anchor="w")

        ttk.Button(
            inputs,
            text="Compute",
            command=self.update_outputs,
        ).pack(fill=tk.X, pady=(4, 4))
        ttk.Label(
            inputs,
            textvariable=self.error_var,
            foreground="red",
            wraplength=240,
        ).pack(anchor="w")

        outputs = ttk.Frame(self.root)
        outputs.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=8, pady=8)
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

    def _optional_float(self, text: str) -> float | None:
        stripped = text.strip()
        if not stripped:
            return None
        return float(stripped)

    def current_inputs(self) -> GuiInputs:
        """Read the six input groups into a GuiInputs record."""
        try:
            background = float(self.background_var.get().strip())
        except ValueError as exc:
            raise ValueError("background C_B must be a number") from exc
        return GuiInputs(
            temperature_c=float(self.temperature_var.get().strip()),
            duration_h=float(self.duration_var.get().strip()),
            ambient=self.ambient_var.get(),
            orientation=self.orientation_var.get(),
            species=self.species_var.get(),
            background_cm3=background,
            initial_oxide_nm=self._optional_float(self.initial_oxide_var.get()),
            tau_h=self._optional_float(self.tau_var.get()),
            sequence=self.sequence_var.get(),
        )

    def update_outputs(self) -> None:
        """Recompute and refresh the four output panels."""
        try:
            result = compute(self.current_inputs())
        except ValueError as exc:
            self.error_var.set(f"error: {typeset_text(str(exc))}")
            return
        self.error_var.set("")
        sections = format_sections_raw(result)
        for heading, text_widget in self.section_texts.items():
            text_widget.configure(state="normal")
            text_widget.delete("1.0", tk.END)
            _insert_typeset(text_widget, sections[heading], greek=self.greek)
            text_widget.configure(state="disabled")


def launch_gui() -> int:
    """Open the Tkinter window and return 0 when it closes."""
    if tk is None or ttk is None:
        print(
            "error: tkinter is not available; install Python with Tk support "
            "to use --gui",
            file=sys.stderr,
        )
        return 2
    root = tk.Tk()
    FabricationGUI(root)
    root.mainloop()
    return 0


def main() -> int:
    """Entry point for the `fabsim-gui` script."""
    return launch_gui()
