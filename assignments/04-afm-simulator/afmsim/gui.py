"""Interactive Tkinter + Matplotlib desktop GUI for the AFM Simulator."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from .plot import plot_afm_dashboard
from .simulator import AFMInputs, simulate_afm
from .tip import sharpness_label


class AFMSimulatorGUI:
    """Interactive desktop GUI exposing all AFM whiteboard inputs & outputs."""

    def __init__(self, root: tk.Tk, initial: AFMInputs | None = None) -> None:
        self.root = root
        self.root.title("Atomic Force Microscopy (AFM) Simulator — Assignment 4")
        self.root.geometry("1460x860")
        self.root.minsize(1180, 720)

        cfg = initial or AFMInputs()

        ctrl = ttk.Frame(root, padding=10)
        ctrl.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(
            ctrl,
            text="AFM Whiteboard Inputs",
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor=tk.W, pady=(0, 8))

        # 1. Surface type (hard / soft)
        ttk.Label(ctrl, text="1. Surface Type:", font=("Segoe UI", 9, "bold")).pack(
            anchor=tk.W
        )
        self.surface_var = tk.StringVar(value=cfg.surface)
        sf_frame = ttk.Frame(ctrl)
        sf_frame.pack(fill=tk.X, pady=(2, 8))
        ttk.Radiobutton(
            sf_frame,
            text="Hard (72 GPa)",
            value="hard",
            variable=self.surface_var,
            command=self.run_simulation,
        ).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Radiobutton(
            sf_frame,
            text="Soft (120 MPa)",
            value="soft",
            variable=self.surface_var,
            command=self.run_simulation,
        ).pack(side=tk.LEFT)

        # 2. Average surface roughness Ra
        self.ra_var = tk.DoubleVar(value=cfg.roughness_ra_nm)
        self._add_slider(
            ctrl,
            "2. Avg. Surface Roughness Ra (nm):",
            self.ra_var,
            2.0,
            35.0,
            0.5,
        )

        # Random surface seed + button
        self.seed_var = tk.IntVar(value=cfg.seed)
        seed_row = ttk.Frame(ctrl)
        seed_row.pack(fill=tk.X, pady=(0, 8))
        self.seed_label = ttk.Label(seed_row, text=f"Random Seed: {cfg.seed}")
        self.seed_label.pack(side=tk.LEFT)
        ttk.Button(
            seed_row, text="New Random Surface", command=self.randomize_surface
        ).pack(side=tk.RIGHT)

        ttk.Separator(ctrl, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)

        # 3. Imaging Mode (contact / noncontact)
        ttk.Label(ctrl, text="3. AFM Operating Mode:", font=("Segoe UI", 9, "bold")).pack(
            anchor=tk.W
        )
        self.mode_var = tk.StringVar(value=cfg.mode)
        mode_frame = ttk.Frame(ctrl)
        mode_frame.pack(fill=tk.X, pady=(2, 6))
        ttk.Radiobutton(
            mode_frame,
            text="Contact",
            value="contact",
            variable=self.mode_var,
            command=self._on_mode_change,
        ).pack(side=tk.LEFT, padx=(0, 14))
        ttk.Radiobutton(
            mode_frame,
            text="Non-Contact",
            value="noncontact",
            variable=self.mode_var,
            command=self._on_mode_change,
        ).pack(side=tk.LEFT)

        ttk.Separator(ctrl, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)

        # 4. Tip Distance (non-contact mode)
        self.dist_var = tk.DoubleVar(value=cfg.distance_nm)
        self.dist_scale = self._add_slider(
            ctrl,
            "4. Tip-Surface Distance d (nm, Non-Contact):",
            self.dist_var,
            1.5,
            30.0,
            0.5,
        )

        # 5. Force on Tip (contact mode)
        self.force_var = tk.DoubleVar(value=cfg.force_nn)
        self.force_scale = self._add_slider(
            ctrl,
            "5. Normal Force F (nN, Contact):",
            self.force_var,
            0.5,
            50.0,
            0.5,
        )

        # 6. Tip Sharpness (radius R_tip)
        self.tip_var = tk.DoubleVar(value=cfg.tip_radius_nm)
        self._add_slider(
            ctrl,
            "6. Tip Sharpness — Radius R_tip (nm):",
            self.tip_var,
            2.0,
            60.0,
            1.0,
        )

        ttk.Button(ctrl, text="Re-run Simulation", command=self.run_simulation).pack(
            fill=tk.X, pady=(8, 6)
        )

        self.status_var = tk.StringVar(value="")
        ttk.Label(
            ctrl,
            textvariable=self.status_var,
            font=("Consolas", 9),
            justify=tk.LEFT,
            wraplength=260,
        ).pack(anchor=tk.W, pady=(4, 0))

        self.regime_var = tk.StringVar(value="")
        self.regime_label = ttk.Label(
            ctrl,
            textvariable=self.regime_var,
            font=("Segoe UI", 9, "bold"),
            justify=tk.LEFT,
            wraplength=260,
        )
        self.regime_label.pack(anchor=tk.W, pady=(5, 0))

        self.yield_var = tk.StringVar(value="")
        self.yield_label = ttk.Label(
            ctrl,
            textvariable=self.yield_var,
            font=("Segoe UI", 8, "bold"),
            justify=tk.LEFT,
            wraplength=260,
        )
        self.yield_label.pack(anchor=tk.W, pady=(2, 0))

        plot_frame = ttk.Frame(root)
        plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.fig = Figure(figsize=(11.4, 7.6), dpi=96)
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        self._sync_mode_controls()
        self.run_simulation()

    def _add_slider(
        self,
        parent: ttk.Frame,
        label_text: str,
        var: tk.DoubleVar,
        from_: float,
        to: float,
        resolution: float,
    ) -> tk.Scale:
        ttk.Label(parent, text=label_text, font=("Segoe UI", 9)).pack(anchor=tk.W)
        scale = tk.Scale(
            parent,
            variable=var,
            from_=from_,
            to=to,
            resolution=resolution,
            orient=tk.HORIZONTAL,
            length=245,
            command=lambda _v: self.run_simulation(),
        )
        scale.pack(fill=tk.X, pady=(0, 6))
        return scale

    def _sync_mode_controls(self) -> None:
        is_contact = self.mode_var.get() == "contact"
        self.force_scale.configure(state=tk.NORMAL if is_contact else tk.DISABLED)
        self.dist_scale.configure(state=tk.DISABLED if is_contact else tk.NORMAL)

    def _on_mode_change(self) -> None:
        self._sync_mode_controls()
        self.run_simulation()

    def randomize_surface(self) -> None:
        new_seed = self.seed_var.get() + 1
        self.seed_var.set(new_seed)
        self.seed_label.configure(text=f"Random Seed: {new_seed}")
        self.run_simulation()

    def run_simulation(self) -> None:
        inputs = AFMInputs(
            surface=self.surface_var.get(),
            roughness_ra_nm=float(self.ra_var.get()),
            mode=self.mode_var.get(),
            distance_nm=float(self.dist_var.get()),
            force_nn=float(self.force_var.get()),
            tip_radius_nm=float(self.tip_var.get()),
            seed=int(self.seed_var.get()),
        )
        outputs = simulate_afm(inputs)
        plot_afm_dashboard(outputs, fig=self.fig)
        self.canvas.draw_idle()

        err = outputs.errors
        self.status_var.set(
            f"Tip: {sharpness_label(inputs.tip_radius_nm)}\n"
            f"Real Ra      : {outputs.real_surface.ra_nm:.2f} nm\n"
            f"Meas Ra      : {outputs.measured_ra_nm:.2f} nm\n"
            f"Mean Bias    : {err.mean_bias_nm:+.2f} nm\n"
            f"Raw RMSE     : {err.rmse_nm:.2f} nm\n"
            f"Leveled RMSE : {err.leveled_rmse_nm:.2f} nm\n"
            f"Pearson r    : {err.pearson_r:.4f}"
        )
        if outputs.contact_diag is not None:
            cd = outputs.contact_diag
            is_sneddon = "Sneddon" in cd.regime_label
            is_small = "small-strain" in cd.regime_label
            self.regime_var.set(
                f"{cd.regime_label}\n"
                f"a0/R = {cd.a_over_r_ratio:.3f}, F_t = {cd.transition_force_nn:.1f} nN"
            )
            col = "#b91c1c" if is_sneddon else ("#166534" if is_small else "#b45309")
            self.regime_label.configure(foreground=col)
            y_thr = 1.6 * cd.yield_strength_mpa
            if cd.peak_pressure_mpa != cd.peak_pressure_mpa:
                self.yield_var.set("Conical apex: Hertz p0 N/A (plasticity likely)")
                self.yield_label.configure(foreground="#b91c1c")
            elif cd.exceeds_yield:
                self.yield_var.set(
                    f"Coarse yield flag: p0={cd.peak_pressure_mpa:.1f} > "
                    f"1.6*sigma_y={y_thr:.1f} MPa"
                )
                self.yield_label.configure(foreground="#b91c1c")
            else:
                self.yield_var.set(
                    f"Elastic: p0={cd.peak_pressure_mpa:.1f} < "
                    f"1.6*sigma_y={y_thr:.0f} MPa"
                )
                self.yield_label.configure(foreground="#166534")
        else:
            nc = outputs.noncontact_diag
            assert nc is not None
            self.regime_var.set(
                f"Non-contact const dF/dz\n"
                f"d_eq = {nc.equilibrium_distance_nm:.2f} nm, "
                f"d_eff = {nc.lateral_scale_nm:.1f} nm"
            )
            self.regime_label.configure(foreground="#1d4ed8")
            self.yield_var.set("Zero contact indentation (non-destructive)")
            self.yield_label.configure(foreground="#166534")


def launch_gui(initial: AFMInputs | None = None) -> None:
    """Launch the interactive AFM simulator window."""
    root = tk.Tk()
    AFMSimulatorGUI(root, initial=initial)
    root.mainloop()
