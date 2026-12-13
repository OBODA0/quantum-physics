"""Interactive Tkinter + Matplotlib GUI for the graphene Raman simulator."""

from __future__ import annotations

import math
import pathlib
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from .cli import export_csv, export_signed_csv
from .optics import DEFAULT_LASER_NM, DEFAULT_TEMP_K, stokes_delta_lambda_nm
from .plot import plot_raman_dashboard
from .spectrum import RamanInputs, RamanResult, simulate_raman


class RamanApp(tk.Tk):
    """Desktop GUI for exploring graphene Raman spectra vs. layers and defects."""

    def __init__(
        self,
        layers: int = 1,
        vacancy_pct: float = 0.2,
        impurity_pct: float = 0.0,
        laser_nm: float = DEFAULT_LASER_NM,
        temperature_k: float = DEFAULT_TEMP_K,
    ) -> None:
        super().__init__()
        self.title("Assignment 5 — Graphene Raman Spectroscopy Simulator (ramansim)")
        self.geometry("1420x860")
        self.minsize(1160, 740)
        self.configure(bg="#f8fafc")

        self.var_layers = tk.IntVar(value=layers)
        self.var_vac = tk.DoubleVar(value=vacancy_pct)
        self.var_imp = tk.DoubleVar(value=impurity_pct)
        self.var_laser = tk.DoubleVar(value=laser_nm)
        self.var_temp = tk.DoubleVar(value=temperature_k)
        self.var_noise = tk.DoubleVar(value=0.0)
        self.var_signed = tk.BooleanVar(value=False)
        self.var_log = tk.BooleanVar(value=False)
        self.result: RamanResult | None = None

        self._build_layout()
        self._update_simulation()

    def _build_layout(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Panel.TFrame", background="#f8fafc")
        style.configure("Card.TLabelframe", background="#ffffff")
        style.configure(
            "Card.TLabelframe.Label",
            background="#ffffff",
            foreground="#0f172a",
            font=("Segoe UI", 9, "bold"),
        )

        # Left control column
        left = ttk.Frame(self, padding=10, style="Panel.TFrame")
        left.pack(side=tk.LEFT, fill=tk.Y)

        header = tk.Label(
            left,
            text="Graphene Raman Simulator",
            font=("Segoe UI", 13, "bold"),
            bg="#f8fafc",
            fg="#1e3a5f",
        )
        header.pack(anchor="w", pady=(0, 2))

        sub = tk.Label(
            left,
            text="Bernal 1-10L | Vacancy & Large Impurity | Anti-Stokes",
            font=("Segoe UI", 9),
            bg="#f8fafc",
            fg="#475569",
        )
        sub.pack(anchor="w", pady=(0, 6))

        # Inputs card
        inputs_card = ttk.LabelFrame(
            left, text="Sample & Optical Inputs", padding=8, style="Card.TLabelframe"
        )
        inputs_card.pack(fill=tk.X, pady=(0, 6))

        self.lbl_layers = self._add_slider(
            inputs_card, "Graphene layers (1-10):", self.var_layers, 1, 10, True
        )
        self.lbl_vac = self._add_slider(
            inputs_card, "Vacancy defects (0-10%):", self.var_vac, 0.0, 10.0, False
        )
        self.lbl_imp = self._add_slider(
            inputs_card, "Large impurity (0-10%):", self.var_imp, 0.0, 10.0, False
        )
        self.lbl_temp = self._add_slider(
            inputs_card, "Temperature T (100-800 K):", self.var_temp, 100.0, 800.0, True
        )
        self.lbl_noise = self._add_slider(
            inputs_card, "Detector noise (0-0.05):", self.var_noise, 0.0, 0.05, False
        )

        laser_row = tk.Frame(inputs_card, bg="#ffffff")
        laser_row.pack(fill=tk.X, pady=(4, 2))
        tk.Label(
            laser_row, text="Laser wavelength (nm):", bg="#ffffff", font=("Segoe UI", 9)
        ).pack(side=tk.LEFT)
        laser_box = ttk.Combobox(
            laser_row,
            textvariable=self.var_laser,
            values=(532.0, 500.0, 514.5, 632.8),
            width=10,
            state="readonly",
        )
        laser_box.pack(side=tk.RIGHT)
        laser_box.bind("<<ComboboxSelected>>", lambda _e: self._update_simulation())

        # Display mode checkboxes
        view_row = tk.Frame(inputs_card, bg="#ffffff")
        view_row.pack(fill=tk.X, pady=(4, 0))
        ttk.Checkbutton(
            view_row,
            text="Signed dLam (AS+Rayleigh+S)",
            variable=self.var_signed,
            command=self._update_simulation,
        ).pack(side=tk.LEFT)
        ttk.Checkbutton(
            view_row,
            text="Log Y",
            variable=self.var_log,
            command=self._update_simulation,
        ).pack(side=tk.RIGHT)

        # Presets card (2-column grid)
        presets_card = ttk.LabelFrame(
            left, text="Quick Presets", padding=6, style="Card.TLabelframe"
        )
        presets_card.pack(fill=tk.X, pady=(0, 6))

        presets = [
            ("Pristine 1L", 1, 0.0, 0.0, 532.0),
            ("Bilayer 2L", 2, 0.0, 0.0, 532.0),
            ("Graphite 10L", 10, 0.0, 0.0, 532.0),
            ("Vac S1 (0.2%)", 1, 0.2, 0.0, 532.0),
            ("Vac S2 (3.0%)", 1, 3.0, 0.0, 532.0),
            ("Impurity (2%)", 1, 0.0, 2.0, 532.0),
            ("Board 500 nm", 1, 0.2, 0.0, 500.0),
            ("Mixed 0.2/0.2", 1, 0.2, 0.2, 532.0),
        ]
        presets_grid = tk.Frame(presets_card, bg="#ffffff")
        presets_grid.pack(fill=tk.X)
        presets_grid.columnconfigure(0, weight=1)
        presets_grid.columnconfigure(1, weight=1)
        for idx, (label, lay, vac, imp, lam) in enumerate(presets):
            btn = ttk.Button(
                presets_grid,
                text=label,
                command=lambda l=lay, v=vac, i=imp, w=lam: self._apply_preset(l, v, i, w),
            )
            btn.grid(row=idx // 2, column=idx % 2, sticky="ew", padx=2, pady=1.5)

        # Live readout panel
        readout_card = ttk.LabelFrame(
            left, text="Live Spectral Readout", padding=6, style="Card.TLabelframe"
        )
        readout_card.pack(fill=tk.BOTH, expand=True, pady=(0, 6))

        self.readout_text = tk.Label(
            readout_card,
            text="",
            justify=tk.LEFT,
            anchor="nw",
            font=("Consolas", 9),
            bg="#dcfce7",
            fg="#0f172a",
            padx=8,
            pady=5,
            relief=tk.GROOVE,
        )
        self.readout_text.pack(fill=tk.BOTH, expand=True)

        # Action buttons
        actions = tk.Frame(left, bg="#f8fafc")
        actions.pack(fill=tk.X)
        ttk.Button(actions, text="Save PNG", command=self._save_png).pack(
            side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4)
        )
        ttk.Button(actions, text="Export CSV", command=self._save_csv).pack(
            side=tk.LEFT, expand=True, fill=tk.X, padx=(4, 0)
        )

        # Right plot area
        right = ttk.Frame(self, padding=6, style="Panel.TFrame")
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.fig = Figure(figsize=(9.8, 7.0), dpi=115)
        self.canvas = FigureCanvasTkAgg(self.fig, master=right)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        toolbar = NavigationToolbar2Tk(self.canvas, right)
        toolbar.update()

    def _add_slider(
        self,
        parent: ttk.Widget,
        title: str,
        var: tk.Variable,
        lo: float,
        hi: float,
        is_int: bool,
    ) -> tk.Label:
        row = tk.Frame(parent, bg="#ffffff")
        row.pack(fill=tk.X, pady=(1, 0))
        tk.Label(row, text=title, bg="#ffffff", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        val_lbl = tk.Label(
            row, text="", bg="#ffffff", fg="#1d4ed8", font=("Segoe UI", 9, "bold")
        )
        val_lbl.pack(side=tk.RIGHT)

        def on_move(raw_val: str) -> None:
            if is_int:
                var.set(int(round(float(raw_val))))
            else:
                var.set(round(float(raw_val), 3))
            self._update_simulation()

        scale = ttk.Scale(
            parent, from_=lo, to=hi, orient=tk.HORIZONTAL, variable=var, command=on_move
        )
        scale.pack(fill=tk.X, pady=(0, 3))
        return val_lbl

    def _apply_preset(
        self, layers: int, vacancy_pct: float, impurity_pct: float, laser_nm: float
    ) -> None:
        self.var_layers.set(layers)
        self.var_vac.set(vacancy_pct)
        self.var_imp.set(impurity_pct)
        self.var_laser.set(laser_nm)
        self._update_simulation()

    def _update_simulation(self) -> None:
        lay = int(self.var_layers.get())
        vac = round(float(self.var_vac.get()), 3)
        imp = round(float(self.var_imp.get()), 3)
        lam = float(self.var_laser.get())
        temp_k = float(self.var_temp.get())
        noise = round(float(self.var_noise.get()), 4)

        self.lbl_layers.config(text=f"{lay} L")
        self.lbl_vac.config(text=f"{vac:.2f} %")
        self.lbl_imp.config(text=f"{imp:.2f} %")
        self.lbl_temp.config(text=f"{temp_k:.0f} K")
        self.lbl_noise.config(text=f"{noise:.3f}")

        inputs = RamanInputs(
            layers=lay,
            vacancy_pct=vac,
            impurity_pct=imp,
            laser_nm=lam,
            temperature_k=temp_k,
            noise_level=noise,
            seed=42 if noise > 0 else None,
        )
        self.result = simulate_raman(inputs)
        plot_raman_dashboard(
            self.result,
            fig=self.fig,
            show_signed_dlambda=bool(self.var_signed.get()),
            log_scale=bool(self.var_log.get()),
        )
        self.canvas.draw_idle()

        m = self.result.metrics
        ld_str = "inf" if math.isinf(m.l_d_nm) else f"{m.l_d_nm:.2f} nm"
        i2d_s = "not detectable" if m.i_2d_i_g is None else f"{m.i_2d_i_g:.3f}"
        id_s = "not detectable" if m.i_d_i_g is None else f"{m.i_d_i_g:.3f}"
        id_idp = "not detectable" if m.i_d_i_dp is None else f"{m.i_d_i_dp:.2f}"
        w_g = "not detectable" if m.omega_g_cm1 is None else f"{m.omega_g_cm1:.1f} cm^-1"
        w_2d = "not detectable" if m.omega_2d_cm1 is None else f"{m.omega_2d_cm1:.1f} cm^-1"
        fw_2d = "not detectable" if m.fwhm_2d_cm1 is None else f"{m.fwhm_2d_cm1:.1f} cm^-1"
        dlam_1k = float(stokes_delta_lambda_nm(lam, 1000.0))
        text = (
            f"Regime  : {m.stage}\n"
            f"I_2D/I_G: {i2d_s} | I_D/I_G: {id_s}\n"
            f"I_D/I_D': {id_idp}\n"
            f"omega_G : {w_g}\n"
            f"omega_2D: {w_2d}\n"
            f"FWHM_2D : {fw_2d}\n"
            f"L_D     : {ld_str}\n"
            f"I_AS/I_S: {m.i_as_i_s_g:.2e} (G @ {temp_k:.0f}K)\n"
            f"dLam@1k : {dlam_1k:.2f} nm"
        )
        self.readout_text.config(text=text)

    def _save_png(self) -> None:
        if self.result is None:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png", filetypes=[("PNG image", "*.png")]
        )
        if path:
            self.fig.savefig(path, dpi=200, bbox_inches="tight")
            messagebox.showinfo("Saved", f"Saved figure to:\n{path}")

    def _save_csv(self) -> None:
        if self.result is None:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV table", "*.csv")]
        )
        if path:
            out_p = pathlib.Path(path)
            export_csv(self.result, out_p)
            signed_p = out_p.with_name(f"{out_p.stem}_signed{out_p.suffix}")
            export_signed_csv(self.result, signed_p)
            messagebox.showinfo(
                "Saved", f"Saved Stokes & signed CSVs:\n{out_p}\n{signed_p}"
            )


def launch_gui(
    layers: int = 1,
    vacancy_pct: float = 0.2,
    impurity_pct: float = 0.0,
    laser_nm: float = DEFAULT_LASER_NM,
    temperature_k: float = DEFAULT_TEMP_K,
) -> None:
    """Start the interactive graphene Raman GUI."""
    app = RamanApp(
        layers=layers,
        vacancy_pct=vacancy_pct,
        impurity_pct=impurity_pct,
        laser_nm=laser_nm,
        temperature_k=temperature_k,
    )
    app.mainloop()
