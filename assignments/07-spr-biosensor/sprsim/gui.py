"""Interactive Tkinter GUI for the Kretschmer SPR Biosensor Simulator."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import matplotlib
import numpy as np

matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from .biosensor import DEFAULT_STOICHIOMETRY
from .materials import WAVELENGTH_MAX_NM, WAVELENGTH_MIN_NM
from .simulator import (
    DEFAULT_ANGLE_MAX_DEG,
    DEFAULT_ANGLE_MIN_DEG,
    DEFAULT_GOLD_THICKNESS_NM,
    DEFAULT_KD_NM,
    DEFAULT_WAVELENGTH_NM,
    SPRInputs,
    simulate_spr,
)


class SPRBiosensorApp:
    """Interactive Tkinter application for Kretschmer SPR biosensor analysis."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Kretschmer SPR Biosensor Simulator (Human IgG / Anti-Human IgG)")
        self.root.geometry("1260x820")
        self.root.minsize(1100, 740)

        self.wavelength_var = tk.DoubleVar(value=DEFAULT_WAVELENGTH_NM)
        self.angle_min_var = tk.DoubleVar(value=DEFAULT_ANGLE_MIN_DEG)
        self.angle_max_var = tk.DoubleVar(value=DEFAULT_ANGLE_MAX_DEG)
        self.conc_min_var = tk.DoubleVar(value=0.0)
        self.conc_max_var = tk.DoubleVar(value=500.0)
        self.conc_steps_var = tk.IntVar(value=6)
        self.gold_nm_var = tk.DoubleVar(value=DEFAULT_GOLD_THICKNESS_NM)
        self.stoich_var = tk.DoubleVar(value=DEFAULT_STOICHIOMETRY)
        self.show_spol_var = tk.BooleanVar(value=True)

        self._build_layout()
        self.update_simulation()

    def _build_layout(self) -> None:
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        controls = ttk.LabelFrame(main, text="SPR Biosensor Inputs", padding=8)
        controls.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        ttk.Label(
            controls,
            text=(
                "Pair: Human IgG (antigen)\n"
                "       + Anti-Human IgG (antibody)\n"
                f"Validated range: {WAVELENGTH_MIN_NM:.0f}-{WAVELENGTH_MAX_NM:.0f} nm (SF10 / Au)"
            ),
            font=("Segoe UI", 9, "bold"),
            foreground="#1a2a40",
        ).pack(anchor=tk.W, pady=(0, 5))

        self._add_slider(
            controls,
            "Wavelength (nm):",
            self.wavelength_var,
            WAVELENGTH_MIN_NM,
            WAVELENGTH_MAX_NM,
            1.0,
            "{:.0f} nm",
        )
        self._add_slider(
            controls,
            "Angle Min (deg):",
            self.angle_min_var,
            40.0,
            60.0,
            0.5,
            "{:.1f} deg",
        )
        self._add_slider(
            controls,
            "Angle Max (deg):",
            self.angle_max_var,
            60.0,
            85.0,
            0.5,
            "{:.1f} deg",
        )
        self._add_slider(
            controls,
            "Antibody Conc Min (nM):",
            self.conc_min_var,
            0.0,
            200.0,
            5.0,
            "{:.0f} nM",
        )
        self._add_slider(
            controls,
            "Antibody Conc Max (nM):",
            self.conc_max_var,
            25.0,
            1000.0,
            25.0,
            "{:.0f} nM",
        )
        self._add_slider(
            controls,
            "Gold Thickness (nm):",
            self.gold_nm_var,
            30.0,
            70.0,
            1.0,
            "{:.0f} nm",
        )
        self._add_slider(
            controls,
            "Stoichiometry (Ab/Ag):",
            self.stoich_var,
            0.5,
            2.0,
            0.1,
            "{:.1f}",
        )

        steps_frame = ttk.Frame(controls)
        steps_frame.pack(fill=tk.X, pady=(3, 2))
        ttk.Label(steps_frame, text="Concentration curves:").pack(side=tk.LEFT)
        ttk.Spinbox(
            steps_frame,
            from_=2,
            to=10,
            width=5,
            textvariable=self.conc_steps_var,
            command=self.update_simulation,
        ).pack(side=tk.RIGHT)

        ttk.Checkbutton(
            controls,
            text="Show s-polarization (TE) control",
            variable=self.show_spol_var,
            command=self.update_simulation,
        ).pack(anchor=tk.W, pady=(2, 5))

        preset_frame = ttk.LabelFrame(controls, text="Wavelength Presets", padding=4)
        preset_frame.pack(fill=tk.X, pady=(0, 5))
        preset_row = ttk.Frame(preset_frame)
        preset_row.pack(fill=tk.X)
        for label, wl, amin, amax in [
            ("580 nm", 580.0, 50.0, 74.0),
            ("633 nm", 633.0, 48.0, 68.0),
            ("780 nm", 780.0, 48.0, 62.0),
        ]:
            ttk.Button(
                preset_row,
                text=label,
                command=lambda w=wl, a0=amin, a1=amax: self._apply_preset(w, a0, a1),
            ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        readout_frame = ttk.LabelFrame(controls, text="Live SPR Readout", padding=5)
        readout_frame.pack(fill=tk.BOTH, expand=True)
        scroll = ttk.Scrollbar(readout_frame, orient=tk.VERTICAL)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.readout_text = tk.Text(
            readout_frame,
            width=36,
            height=17,
            font=("Consolas", 9),
            state=tk.DISABLED,
            bg="#f8fafc",
            relief=tk.FLAT,
            yscrollcommand=scroll.set,
        )
        self.readout_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.config(command=self.readout_text.yview)

        plot_frame = ttk.Frame(main)
        plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.fig = Figure(figsize=(8.6, 7.2), dpi=100)
        self.ax_r = self.fig.add_subplot(2, 1, 1)
        self.ax_c = self.fig.add_subplot(2, 1, 2)
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def _add_slider(
        self,
        parent: ttk.Widget,
        label: str,
        var: tk.DoubleVar,
        vmin: float,
        vmax: float,
        step: float,
        fmt: str,
    ) -> None:
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=1)
        top = ttk.Frame(frame)
        top.pack(fill=tk.X)
        ttk.Label(top, text=label).pack(side=tk.LEFT)
        val_lbl = ttk.Label(top, text=fmt.format(var.get()), font=("Consolas", 9))
        val_lbl.pack(side=tk.RIGHT)

        def _on_move(_val: str) -> None:
            snapped = round(var.get() / step) * step
            var.set(snapped)
            val_lbl.config(text=fmt.format(snapped))
            self.update_simulation()

        ttk.Scale(
            frame,
            from_=vmin,
            to=vmax,
            orient=tk.HORIZONTAL,
            variable=var,
            command=_on_move,
        ).pack(fill=tk.X)

    def _apply_preset(self, wl: float, amin: float, amax: float) -> None:
        self.wavelength_var.set(wl)
        self.angle_min_var.set(amin)
        self.angle_max_var.set(amax)
        self.update_simulation()

    def update_simulation(self) -> None:
        amin = float(self.angle_min_var.get())
        amax = float(self.angle_max_var.get())
        if amax <= amin + 1.0:
            amax = amin + 2.0
            self.angle_max_var.set(amax)

        cmin = float(self.conc_min_var.get())
        cmax = float(self.conc_max_var.get())
        if cmax <= cmin:
            cmax = cmin + 25.0
            self.conc_max_var.set(cmax)

        steps = max(2, min(10, int(self.conc_steps_var.get())))
        if cmin == 0.0 and steps >= 4:
            nonzero = np.geomspace(max(cmax / 50.0, 5.0), cmax, steps - 1)
            concs = tuple([0.0] + [round(float(x), 1) for x in nonzero])
        else:
            concs = tuple(round(float(x), 1) for x in np.linspace(cmin, cmax, steps))

        inputs = SPRInputs(
            wavelength_nm=float(self.wavelength_var.get()),
            angle_min_deg=amin,
            angle_max_deg=amax,
            angle_points=1201,
            concentrations_nm=concs,
            gold_thickness_nm=float(self.gold_nm_var.get()),
            kd_nm=DEFAULT_KD_NM,
            stoichiometry=float(self.stoich_var.get()),
        )
        result = simulate_spr(inputs)

        self.ax_r.clear()
        cmap = matplotlib.colormaps["viridis"]
        n_curves = len(result.curves)
        if self.show_spol_var.get():
            c0 = result.curves[0]
            self.ax_r.plot(
                c0.angles_deg,
                c0.reflectance_s,
                color="#94a3b8",
                linestyle="--",
                linewidth=1.2,
                label="s-pol (TE, no SPR)",
            )
        for i, curve in enumerate(result.curves):
            col = cmap(0.10 + 0.80 * (i / max(n_curves - 1, 1)))
            lbl = (
                f"{curve.concentration_nm:g} nM ($\\theta_{{SP}}$={curve.theta_sp_deg:.2f}$^\\circ$)"
                if curve.valid_resonance
                else f"{curve.concentration_nm:g} nM (no valid SPR)"
            )
            self.ax_r.plot(
                curve.angles_deg,
                curve.reflectance_p,
                color=col,
                linewidth=1.8,
                label=lbl,
            )
        self.ax_r.axvline(
            result.critical_angle_deg,
            color="#dc2626",
            linestyle=":",
            linewidth=1.1,
            label=f"$\\theta_c$={result.critical_angle_deg:.2f}$^\\circ$",
        )
        self.ax_r.set_title(
            f"Reflection vs. Incident Angle ($\\lambda$={inputs.wavelength_nm:.0f} nm, "
            f"SF10 n={result.n_prism:.3f}, Au={inputs.gold_thickness_nm:.0f} nm, "
            f"stoich={inputs.stoichiometry:.1f})",
            fontsize=9.8,
            fontweight="bold",
        )
        self.ax_r.set_xlabel("Incident Angle $\\theta$ (deg)", fontsize=9)
        self.ax_r.set_ylabel("Reflectance $R$", fontsize=9)
        self.ax_r.set_ylim(-0.02, 1.05)
        self.ax_r.set_xlim(amin, amax)
        self.ax_r.grid(True, alpha=0.3)
        self.ax_r.legend(fontsize=7.5, loc="lower left", ncol=2, framealpha=0.92)

        self.ax_c.clear()
        xs = [c.concentration_nm for c in result.curves]
        ys = [c.delta_theta_sp_deg for c in result.curves]
        self.ax_c.plot(
            xs,
            ys,
            color="#1d4ed8",
            marker="o",
            linewidth=2.0,
            markersize=5.5,
            label="SPR resonance shift $\\Delta\\theta_{\\mathrm{SP}}(C)$",
        )
        if max(xs) >= inputs.kd_nm:
            self.ax_c.axvline(
                inputs.kd_nm,
                color="#d97706",
                linestyle="--",
                linewidth=1.2,
                label=f"$K_D$ = {inputs.kd_nm:g} nM",
            )
        self.ax_c.set_title(
            "Anti-Human IgG Concentration Response (Langmuir Binding)",
            fontsize=10,
            fontweight="bold",
        )
        self.ax_c.set_xlabel("Antibody Concentration $C$ (nM)", fontsize=9)
        self.ax_c.set_ylabel("$\\Delta\\theta_{\\mathrm{SP}}$ (deg)", fontsize=9)
        self.ax_c.grid(True, alpha=0.3)
        self.ax_c.legend(fontsize=8, loc="lower right", framealpha=0.92)

        self.fig.tight_layout(pad=1.6)
        self.canvas.draw_idle()

        c_first = result.curves[0]
        c_last = result.curves[-1]
        warn_line = (
            f"WARNING: {c_first.warning}\n"
            if not c_first.valid_resonance
            else "Status     : Valid SPR valley\n"
        )
        summary = (
            f"Wavelength : {inputs.wavelength_nm:.1f} nm\n"
            f"SF10 prism : n = {result.n_prism:.4f}\n"
            f"Gold film  : {inputs.gold_thickness_nm:.1f} nm\n"
            f"eps_Au     : {result.eps_gold.real:.2f}{result.eps_gold.imag:+.2f}j\n"
            f"theta_c    : {result.critical_angle_deg:.3f} deg\n"
            f"Stoich     : {inputs.stoichiometry:.1f} Ab/Ag (max {c_first.biolayer.max_antibody_mass_ng_mm2:.1f} ng/mm2)\n"
            f"{warn_line}"
            f"-----------------------------\n"
            f"Baseline ({c_first.concentration_nm:g} nM):\n"
            f"  theta_SP : {c_first.theta_sp_deg:.3f} deg\n"
            f"  R_min    : {c_first.r_min:.4f}\n"
            f"  FWHM     : {c_first.fwhm_deg:.3f} deg\n"
            f"  S (bulk) : {c_first.bulk_sensitivity_deg_per_riu:.1f} deg/RIU\n"
            f"  FOM      : {c_first.fom_per_riu:.2f} RIU^-1\n"
            f"  LOD_RI   : {c_first.lod_ri_riu:.2e} RIU\n"
            f"  LOD_C    : {result.lod_conc_nm:.3f} nM\n"
            f"Max Conc ({c_last.concentration_nm:g} nM):\n"
            f"  Coverage : {100.0 * c_last.biolayer.coverage:.1f} %\n"
            f"  Mass     : {c_last.biolayer.surface_mass_ng_mm2:.2f} ng/mm2\n"
            f"  dTheta   : {c_last.delta_theta_sp_deg:+.4f} deg\n"
        )
        self.readout_text.config(state=tk.NORMAL)
        self.readout_text.delete("1.0", tk.END)
        self.readout_text.insert(tk.END, summary)
        self.readout_text.config(state=tk.DISABLED)


def launch_gui() -> None:
    root = tk.Tk()
    SPRBiosensorApp(root)
    root.mainloop()
