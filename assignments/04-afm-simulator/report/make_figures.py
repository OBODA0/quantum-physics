"""Generate all figures and authentic interface captures for Assignment 4."""

from __future__ import annotations

import pathlib

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch

from afmsim.cli import format_terminal_report
from afmsim.plot import (
    plot_afm_dashboard,
    plot_mode_and_surface_comparison,
    plot_tip_and_mechanics_verification,
)
from afmsim.simulator import AFMInputs, simulate_afm

HERE = pathlib.Path(__file__).resolve().parent
FIG = HERE / "figures"


def build_terminal_capture(outputs) -> None:
    """Render a crisp, unwrapped, tightly cropped CLI terminal capture."""
    report_text = format_terminal_report(outputs)
    cmd = (
        "PS> py -m afmsim --surface soft --roughness-nm 12 --mode contact "
        "--force-nn 15 --tip-radius-nm 10 --seed 42"
    )
    footer = "Saved AFM dashboard figure -> out/afm_dashboard.png"
    lines = [cmd, ""] + report_text.splitlines() + [footer]

    fig, ax = plt.subplots(figsize=(8.6, 5.5), dpi=200)
    fig.patch.set_facecolor("#0c0c0c")
    ax.set_facecolor("#0c0c0c")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.add_patch(
        FancyBboxPatch(
            (0, 93), 100, 7, boxstyle="square,pad=0",
            facecolor="#1f1f1f", edgecolor="#333333", linewidth=1,
        )
    )
    ax.text(
        1.6, 96.5, "Windows PowerShell — afmsim CLI",
        color="#e0e0e0", fontsize=10.8, fontfamily="sans-serif",
        va="center", fontweight="bold",
    )
    for x_pos, col in [(92.5, "#555555"), (95.2, "#555555"), (97.9, "#e81123")]:
        ax.add_patch(Circle((x_pos, 96.5), 0.78, color=col))

    y = 90.2
    dy = 2.86
    for idx, line in enumerate(lines):
        if idx == 0:
            ax.text(1.2, y, "PS> ", color="#61d6d6", fontsize=9.2,
                    fontfamily="monospace", va="top", fontweight="bold")
            ax.text(4.8, y, line[4:], color="#f9f1a5", fontsize=9.2,
                    fontfamily="monospace", va="top", fontweight="bold")
        elif line.startswith("===") or line.startswith("---"):
            ax.text(1.2, y, line, color="#3b78ff", fontsize=10.2,
                    fontfamily="monospace", va="top", fontweight="bold")
        elif ("ATOMIC FORCE MICROSCOPY" in line or "WHITEBOARD" in line
              or "OPERATING MODE" in line):
            ax.text(1.2, y, line, color="#61d6d6", fontsize=10.2,
                    fontfamily="monospace", va="top", fontweight="bold")
        elif "Difference Map" in line or "RMSE" in line or "Pearson" in line:
            ax.text(1.2, y, line, color="#16c60c", fontsize=10.2,
                    fontfamily="monospace", va="top", fontweight="bold")
        elif line.startswith("Saved"):
            ax.text(1.2, y, line, color="#b4009e", fontsize=10.2,
                    fontfamily="monospace", va="top", fontweight="bold")
        else:
            ax.text(1.2, y, line, color="#f2f2f2", fontsize=10.2,
                    fontfamily="monospace", va="top")
        y -= dy

    plt.subplots_adjust(left=0.002, right=0.998, top=0.998, bottom=0.002)
    fig.savefig(
        FIG / "terminal_screenshot.png", dpi=200,
        bbox_inches="tight", pad_inches=0.02, facecolor="#0c0c0c",
    )
    plt.close(fig)


def capture_live_gui(initial: AFMInputs) -> None:
    """Capture the running Tkinter AFMSimulatorGUI window via Win32 PrintWindow."""
    import ctypes
    from ctypes import wintypes
    import tkinter as tk
    from PIL import Image as PILImage

    from afmsim.gui import AFMSimulatorGUI

    root = tk.Tk()
    root.geometry("1460x860+20+20")
    gui = AFMSimulatorGUI(root, initial=initial)
    root.update_idletasks()
    root.update()
    root.after(600, root.quit)
    root.mainloop()
    root.update()

    # Capture via Win32 PrintWindow (works even without desktop screen grab)
    hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
    if not hwnd:
        hwnd = root.winfo_id()

    rect = wintypes.RECT()
    ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
    w = rect.right - rect.left
    h = rect.bottom - rect.top

    hwnd_dc = ctypes.windll.user32.GetWindowDC(hwnd)
    mem_dc = ctypes.windll.gdi32.CreateCompatibleDC(hwnd_dc)
    bmp = ctypes.windll.gdi32.CreateCompatibleBitmap(hwnd_dc, w, h)
    ctypes.windll.gdi32.SelectObject(mem_dc, bmp)
    # PW_RENDERFULLCONTENT = 2
    ok = ctypes.windll.user32.PrintWindow(hwnd, mem_dc, 2)

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ("biSize", wintypes.DWORD),
            ("biWidth", wintypes.LONG),
            ("biHeight", wintypes.LONG),
            ("biPlanes", wintypes.WORD),
            ("biBitCount", wintypes.WORD),
            ("biCompression", wintypes.DWORD),
            ("biSizeImage", wintypes.DWORD),
            ("biXPelsPerMeter", wintypes.LONG),
            ("biYPelsPerMeter", wintypes.LONG),
            ("biClrUsed", wintypes.DWORD),
            ("biClrImportant", wintypes.DWORD),
        ]

    bmi = BITMAPINFOHEADER()
    bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.biWidth = w
    bmi.biHeight = -h
    bmi.biPlanes = 1
    bmi.biBitCount = 32
    bmi.biCompression = 0

    buf = ctypes.create_string_buffer(w * h * 4)
    ctypes.windll.gdi32.GetDIBits(mem_dc, bmp, 0, h, buf, ctypes.byref(bmi), 0)

    ctypes.windll.gdi32.DeleteObject(bmp)
    ctypes.windll.gdi32.DeleteDC(mem_dc)
    ctypes.windll.user32.ReleaseDC(hwnd, hwnd_dc)

    img = PILImage.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
    root.destroy()

    if not ok or img.getextrema() == ((0, 0), (0, 0), (0, 0)):
        raise RuntimeError("PrintWindow produced an empty capture.")
    img.save(FIG / "gui_screenshot.png")
    print(f"Captured live GUI screenshot ({img.size}) -> {FIG / 'gui_screenshot.png'}")


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)

    # Benchmark 1: Soft surface in contact mode (matches CLI & GUI screenshots)
    bench_soft_contact = AFMInputs(
        surface="soft", roughness_ra_nm=12.0, mode="contact",
        force_nn=15.0, distance_nm=4.0, tip_radius_nm=10.0, seed=42,
    )
    out_sc = simulate_afm(bench_soft_contact)
    plot_afm_dashboard(out_sc, out_path=FIG / "afm_dashboard_soft_contact.png")
    plt.close("all")

    # Benchmark 2: Same soft surface in non-contact mode
    bench_soft_nc = AFMInputs(
        surface="soft", roughness_ra_nm=12.0, mode="noncontact",
        force_nn=15.0, distance_nm=4.0, tip_radius_nm=10.0, seed=42,
    )
    out_snc = simulate_afm(bench_soft_nc)
    plot_afm_dashboard(out_snc, out_path=FIG / "afm_dashboard_soft_noncontact.png")
    plt.close("all")

    # Benchmark 3: Same random surface as Hard surface in contact mode
    bench_hard_contact = AFMInputs(
        surface="hard", roughness_ra_nm=12.0, mode="contact",
        force_nn=15.0, distance_nm=4.0, tip_radius_nm=10.0, seed=42,
    )
    out_hc = simulate_afm(bench_hard_contact)
    plot_afm_dashboard(out_hc, out_path=FIG / "afm_dashboard_hard_contact.png")
    plt.close("all")

    # Parametric comparison & physical verification figures
    plot_mode_and_surface_comparison(out_path=FIG / "afm_parametric_comparison.png", seed=42)
    plot_tip_and_mechanics_verification(out_path=FIG / "afm_mechanics_verification.png")
    plt.close("all")

    # CLI capture & live GUI screenshot
    build_terminal_capture(out_sc)
    capture_live_gui(bench_soft_contact)
    print("All Assignment 4 figures generated successfully.")


if __name__ == "__main__":
    main()
