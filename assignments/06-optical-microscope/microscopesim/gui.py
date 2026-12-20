"""Interactive Tkinter GUI for the Basic Optical Microscope Simulator."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import matplotlib

matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np

from .optics import (
    DISTANCE_MAX_CM,
    DISTANCE_MIN_CM,
    SUPPORTED_MAGNIFICATIONS,
    SUPPORTED_NAS,
    WORKING_DISTANCE_CM,
)
from .plot import add_scale_bar
from .sample import MATERIAL_PRESETS, REFRACTIVE_INDEX_MAX, REFRACTIVE_INDEX_MIN
from .simulator import MicroscopeInputs, simulate_microscope


class MicroscopeGUI(tk.Tk):
    """Real-time bright-field optical microscope simulator window."""

    def __init__(self) -> None:
        super().__init__()
        self.title("EE4005 Assignment 6 — Basic Optical Microscope Simulator")
        self.geometry("1220x830")
        self.minsize(1060, 760)
        self.configure(bg="#f8fafc")

        self.mag_var = tk.IntVar(value=40)
        self.na_var = tk.DoubleVar(value=1.00)
        self.dist_cm_var = tk.DoubleVar(value=WORKING_DISTANCE_CM[40])
        self.fine_um_var = tk.DoubleVar(value=0.0)
        self.n_var = tk.DoubleVar(value=1.59)
        self.noise_var = tk.BooleanVar(value=False)

        self._updating = False
        self._pending_redraw: str | None = None
        self._build_layout()
        self._redraw()

    def _build_layout(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass

        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Left control panel
        ctrl = ttk.Frame(main_frame, width=320)
        ctrl.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        ctrl.pack_propagate(False)

        ttk.Label(
            ctrl,
            text="Optical Microscope Controls",
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", pady=(0, 6))

        ttk.Label(
            ctrl,
            text="Halogen White Light (3200 K) | Focused Kohler Condenser\n"
            "Sample: 5 μm Dielectric Sphere in Water (n = 1.33)",
            font=("Segoe UI", 8),
            foreground="#475569",
        ).pack(anchor="w", pady=(0, 10))

        # 1. Objective Magnification
        mag_box = ttk.LabelFrame(ctrl, text="Objective Magnification", padding=5)
        mag_box.pack(fill=tk.X, pady=3)
        mag_row = ttk.Frame(mag_box)
        mag_row.pack(fill=tk.X)
        for m in SUPPORTED_MAGNIFICATIONS:
            ttk.Radiobutton(
                mag_row,
                text=f"{m}x (z₀={WORKING_DISTANCE_CM[m]:.1f} cm)",
                variable=self.mag_var,
                value=m,
                command=self._on_mag_changed,
            ).pack(anchor="w", pady=1)

        # 2. Objective Numerical Aperture
        na_box = ttk.LabelFrame(ctrl, text="Objective Numerical Aperture (NA)", padding=5)
        na_box.pack(fill=tk.X, pady=3)
        na_row = ttk.Frame(na_box)
        na_row.pack(fill=tk.X)
        for na in SUPPORTED_NAS:
            ttk.Radiobutton(
                na_row,
                text=f"{na:.2f}",
                variable=self.na_var,
                value=na,
                command=self._redraw,
            ).pack(side=tk.LEFT, expand=True)

        # 3. Distance slider [0, 5 cm] + fine focus
        dist_box = ttk.LabelFrame(ctrl, text="Objective-to-Sample Distance (Focusing)", padding=5)
        dist_box.pack(fill=tk.X, pady=3)

        self.dist_label = ttk.Label(dist_box, text="Coarse z: 0.5000 cm")
        self.dist_label.pack(anchor="w")
        ttk.Scale(
            dist_box,
            from_=DISTANCE_MIN_CM,
            to=DISTANCE_MAX_CM,
            variable=self.dist_cm_var,
            orient=tk.HORIZONTAL,
            command=self._on_coarse_slider,
        ).pack(fill=tk.X, pady=(2, 6))

        self.fine_label = ttk.Label(dist_box, text="Fine focus Δz: +0.0 μm")
        self.fine_label.pack(anchor="w")
        ttk.Scale(
            dist_box,
            from_=-50.0,
            to=50.0,
            variable=self.fine_um_var,
            orient=tk.HORIZONTAL,
            command=self._on_fine_slider,
        ).pack(fill=tk.X, pady=(2, 6))

        ttk.Button(
            dist_box,
            text="Snap to Exact Focus (z = z₀)",
            command=self._snap_focus,
        ).pack(fill=tk.X)

        # 4. Sample Refractive Index slider [1.33, 2.00]
        n_box = ttk.LabelFrame(ctrl, text="Sample Refractive Index n_p [1.33, 2.00]", padding=5)
        n_box.pack(fill=tk.X, pady=3)
        self.n_label = ttk.Label(n_box, text="n_p = 1.59 (Δn = +0.26)")
        self.n_label.pack(anchor="w")
        ttk.Scale(
            n_box,
            from_=REFRACTIVE_INDEX_MIN,
            to=REFRACTIVE_INDEX_MAX,
            variable=self.n_var,
            orient=tk.HORIZONTAL,
            command=lambda _v: self._schedule_redraw(),
        ).pack(fill=tk.X, pady=(2, 6))

        preset_frame = ttk.Frame(n_box)
        preset_frame.pack(fill=tk.X)
        for idx, (label, val) in enumerate(MATERIAL_PRESETS.items()):
            short = label.split(" ")[0]
            btn = ttk.Button(
                preset_frame,
                text=f"{short}\n{val:.2f}",
                width=9,
                command=lambda v=val: self._set_n(v),
            )
            btn.grid(row=idx // 3, column=idx % 3, padx=2, pady=2, sticky="ew")
        for c in range(3):
            preset_frame.columnconfigure(c, weight=1)

        # 5. Noise toggle & Telemetry
        ttk.Checkbutton(
            ctrl,
            text="Enable Poisson Camera Shot Noise",
            variable=self.noise_var,
            command=self._redraw,
        ).pack(anchor="w", pady=(6, 4))

        metrics_box = ttk.LabelFrame(ctrl, text="Optical Readout", padding=5)
        metrics_box.pack(fill=tk.BOTH, expand=True, pady=(3, 0))
        self.metrics_text = tk.StringVar(value="")
        ttk.Label(
            metrics_box,
            textvariable=self.metrics_text,
            font=("Consolas", 8),
            justify=tk.LEFT,
        ).pack(anchor="nw", fill=tk.BOTH, expand=True)

        # Right Matplotlib canvas
        plot_frame = ttk.Frame(main_frame)
        plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.fig = Figure(figsize=(8.6, 6.2), dpi=100, facecolor="#f8fafc")
        self.ax_img = self.fig.add_subplot(211)
        self.ax_prof = self.fig.add_subplot(212)
        self.fig.subplots_adjust(left=0.09, right=0.97, top=0.93, bottom=0.09, hspace=0.34)

        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def _on_mag_changed(self) -> None:
        mag = self.mag_var.get()
        self._updating = True
        self.dist_cm_var.set(WORKING_DISTANCE_CM[mag])
        self.fine_um_var.set(0.0)
        self._updating = False
        self._redraw()

    def _on_coarse_slider(self, _val: str) -> None:
        if self._updating:
            return
        self._updating = True
        self.fine_um_var.set(0.0)
        self._updating = False
        self._schedule_redraw()

    def _on_fine_slider(self, _val: str) -> None:
        if self._updating:
            return
        mag = self.mag_var.get()
        z0 = WORKING_DISTANCE_CM[mag]
        dz_cm = self.fine_um_var.get() * 1e-4
        self._updating = True
        self.dist_cm_var.set(float(np.clip(z0 + dz_cm, DISTANCE_MIN_CM, DISTANCE_MAX_CM)))
        self._updating = False
        self._schedule_redraw()

    def _schedule_redraw(self) -> None:
        if self._pending_redraw is not None:
            self.after_cancel(self._pending_redraw)
        self._pending_redraw = self.after(35, self._redraw)

    def _snap_focus(self) -> None:
        mag = self.mag_var.get()
        self._updating = True
        self.dist_cm_var.set(WORKING_DISTANCE_CM[mag])
        self.fine_um_var.set(0.0)
        self._updating = False
        self._redraw()

    def _set_n(self, value: float) -> None:
        self.n_var.set(value)
        self._redraw()

    def _redraw(self) -> None:
        self._pending_redraw = None
        mag = int(self.mag_var.get())
        na = float(self.na_var.get())
        z_cm = round(float(np.clip(self.dist_cm_var.get(), DISTANCE_MIN_CM, DISTANCE_MAX_CM)), 5)
        n_p = round(float(np.clip(self.n_var.get(), REFRACTIVE_INDEX_MIN, REFRACTIVE_INDEX_MAX)), 3)

        inp = MicroscopeInputs(
            magnification=mag,
            na=na,
            distance_cm=z_cm,
            refractive_index=n_p,
            add_shot_noise=bool(self.noise_var.get()),
        )
        res = simulate_microscope(inp)

        self.dist_label.config(text=f"Coarse z: {z_cm:.4f} cm  (z₀ = {res.working_distance_cm:.2f} cm)")
        self.fine_label.config(text=f"Defocus Δz: {res.defocus_um:+.1f} μm")
        self.n_label.config(text=f"n_p = {n_p:.2f}  (Δn = {n_p - inp.medium_index:+.2f})")

        self.metrics_text.set(
            f"FOV         : {res.fov_um:6.2f} μm ({res.resolution_regime})\n"
            f"Cam / Sim dx: {res.pixel_size_um:.4f} / {res.sim_grid_dx_um:.4f} μm\n"
            f"Condenser   : {res.condenser_points} pts (σ={inp.coherence_ratio:.2f})\n"
            f"d_eff / Abbe: {res.effective_abbe_limit_um:.3f} / {res.abbe_limit_um:.3f} μm\n"
            f"DOF (parax.): {res.dof_um:6.3f} μm (np: {res.nonparaxial_dof_um:.2f})\n"
            f"Half-angle  : {res.half_angle_deg:6.2f} deg\n"
            f"Contrast C_M: {res.michelson_contrast:6.4f}\n"
            f"Extinction  : {res.extinction_cross_section_um2:5.2f} μm² (Q={res.extinction_efficiency_q:.2f})\n"
            f"Sharpness   : {res.focus_sharpness:6.4f}"
        )

        half = 0.5 * res.fov_um
        self.ax_img.clear()
        self.ax_img.imshow(
            res.rgb_image,
            extent=[-half, half, -half, half],
            origin="lower",
            interpolation="nearest",
        )
        add_scale_bar(self.ax_img, res.fov_um)
        self.ax_img.set_xlabel("x (μm)", fontsize=9)
        self.ax_img.set_ylabel("y (μm)", fontsize=9)
        self.ax_img.set_title(
            f"Microscope Camera Output — {mag}x | NA {na:.2f} | "
            f"n_p = {n_p:.2f} | Δz = {res.defocus_um:+.1f} μm",
            fontsize=10.5,
            fontweight="bold",
        )

        self.ax_prof.clear()
        self.ax_prof.plot(res.x_um, res.center_profile, color="#1d4ed8", lw=1.8, label="I(x, y=0)")
        self.ax_prof.axhline(1.0, color="#64748b", ls="--", lw=1.0, label="Halogen bright-field")
        self.ax_prof.axvline(-2.5, color="#dc2626", ls=":", lw=1.1, label="5 μm sphere edges")
        self.ax_prof.axvline(2.5, color="#dc2626", ls=":", lw=1.1)
        self.ax_prof.set_xlim(-half, half)
        self.ax_prof.set_ylim(0.0, max(1.45, float(np.max(res.center_profile)) * 1.12))
        self.ax_prof.set_xlabel("Object-plane x (μm)", fontsize=9)
        self.ax_prof.set_ylabel("Relative Intensity", fontsize=9)
        self.ax_prof.set_title("Horizontal Center Cross-Section", fontsize=10)
        self.ax_prof.grid(alpha=0.3)
        self.ax_prof.legend(loc="lower right", fontsize=8)

        self.canvas.draw_idle()


def launch_gui() -> None:
    """Start the Tkinter event loop."""
    app = MicroscopeGUI()
    app.mainloop()
