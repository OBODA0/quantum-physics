"""Generate all figures and live Windows CLI/GUI captures for Assignment 4."""

from __future__ import annotations

import ctypes
import pathlib
import subprocess
import time
from ctypes import wintypes

import matplotlib.pyplot as plt
from PIL import Image as PILImage

from afmsim.plot import (
    plot_afm_dashboard,
    plot_mode_and_surface_comparison,
    plot_tip_and_mechanics_verification,
)
from afmsim.simulator import AFMInputs, simulate_afm

HERE = pathlib.Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
FIG = HERE / "figures"


class _BITMAPINFOHEADER(ctypes.Structure):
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


def _print_window_rgb(hwnd: int) -> PILImage.Image | None:
    """Capture any top-level Win32 window via PrintWindow(PW_RENDERFULLCONTENT)."""
    rect = wintypes.RECT()
    if not ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect)):
        return None
    w = rect.right - rect.left
    h = rect.bottom - rect.top
    if w <= 20 or h <= 20:
        return None

    hwnd_dc = ctypes.windll.user32.GetWindowDC(hwnd)
    mem_dc = ctypes.windll.gdi32.CreateCompatibleDC(hwnd_dc)
    bmp = ctypes.windll.gdi32.CreateCompatibleBitmap(hwnd_dc, w, h)
    ctypes.windll.gdi32.SelectObject(mem_dc, bmp)
    ok = ctypes.windll.user32.PrintWindow(hwnd, mem_dc, 2)

    bmi = _BITMAPINFOHEADER(
        ctypes.sizeof(_BITMAPINFOHEADER), w, -h, 1, 32, 0, 0, 0, 0, 0, 0
    )
    buf = ctypes.create_string_buffer(w * h * 4)
    ctypes.windll.gdi32.GetDIBits(mem_dc, bmp, 0, h, buf, ctypes.byref(bmi), 0)

    ctypes.windll.gdi32.DeleteObject(bmp)
    ctypes.windll.gdi32.DeleteDC(mem_dc)
    ctypes.windll.user32.ReleaseDC(hwnd, hwnd_dc)

    if not ok:
        return None
    img = PILImage.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
    if img.getextrema() == ((0, 0), (0, 0), (0, 0)):
        return None
    return img


def capture_real_powershell_cli() -> None:
    """Launch a real Windows PowerShell console running afmsim and capture it."""
    title = "Windows PowerShell - afmsim CLI"
    ps_script = (
        f"$Host.UI.RawUI.WindowTitle = '{title}'; "
        "$Host.UI.RawUI.BufferSize = New-Object Management.Automation.Host.Size(118, 38); "
        "$Host.UI.RawUI.WindowSize = New-Object Management.Automation.Host.Size(118, 38); "
        "Clear-Host; "
        "Write-Host 'PS> py -m afmsim --surface soft --roughness-nm 10 "
        "--mode contact --force-nn 2.5 --tip-radius-nm 15 --seed 42' -ForegroundColor Yellow; "
        "py -m afmsim --surface soft --roughness-nm 10 --mode contact "
        "--force-nn 2.5 --tip-radius-nm 15 --seed 42 --out out/afm_dashboard.png"
    )
    proc = subprocess.Popen(
        ["powershell.exe", "-NoLogo", "-NoExit", "-Command", ps_script],
        cwd=str(REPO_ROOT),
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )
    img = None
    try:
        hwnd = 0
        for _ in range(30):
            time.sleep(0.25)
            hwnd = ctypes.windll.user32.FindWindowW(None, title)
            if hwnd:
                break
        if hwnd:
            time.sleep(3.5)
            img = _print_window_rgb(hwnd)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()

    if img is None:
        raise RuntimeError("Real PowerShell PrintWindow capture failed.")

    w, h = img.size
    cropped = img.crop((0, 0, w, min(h, 660)))
    cropped.save(FIG / "terminal_screenshot.png")
    print(f"Captured REAL Windows PowerShell CLI ({cropped.size}) -> terminal_screenshot.png")


def capture_live_gui(initial: AFMInputs) -> None:
    """Capture the running Tkinter AFMSimulatorGUI window via Win32 PrintWindow."""
    import tkinter as tk

    from afmsim.gui import AFMSimulatorGUI

    root = tk.Tk()
    root.geometry("1460x860+20+20")
    AFMSimulatorGUI(root, initial=initial)
    root.update_idletasks()
    root.update()
    root.after(700, root.quit)
    root.mainloop()
    root.update()

    hwnd = ctypes.windll.user32.GetParent(root.winfo_id()) or root.winfo_id()
    img = _print_window_rgb(hwnd)
    root.destroy()

    if img is None:
        raise RuntimeError("PrintWindow produced an empty GUI capture.")
    img.save(FIG / "gui_screenshot.png")
    print(f"Captured live GUI screenshot ({img.size}) -> gui_screenshot.png")


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)

    # Benchmark 1: Soft surface in small-strain Hertz contact mode (F = 2.5 nN, a0/R = 0.386 < 0.4)
    bench_soft_contact = AFMInputs(
        surface="soft", roughness_ra_nm=10.0, mode="contact",
        force_nn=2.5, distance_nm=4.0, tip_radius_nm=15.0, grid_n=256, seed=42,
    )
    out_sc = simulate_afm(bench_soft_contact)
    plot_afm_dashboard(out_sc, out_path=FIG / "afm_dashboard_soft_contact.png")
    plt.close("all")

    # Benchmark 2: Same soft surface in constant force-gradient non-contact mode
    bench_soft_nc = AFMInputs(
        surface="soft", roughness_ra_nm=10.0, mode="noncontact",
        force_nn=2.5, distance_nm=4.0, tip_radius_nm=15.0, grid_n=256, seed=42,
    )
    out_snc = simulate_afm(bench_soft_nc)
    plot_afm_dashboard(out_snc, out_path=FIG / "afm_dashboard_soft_noncontact.png")
    plt.close("all")

    # Benchmark 3: Same topography as hard surface in contact mode
    bench_hard_contact = AFMInputs(
        surface="hard", roughness_ra_nm=10.0, mode="contact",
        force_nn=2.5, distance_nm=4.0, tip_radius_nm=15.0, grid_n=256, seed=42,
    )
    out_hc = simulate_afm(bench_hard_contact)
    plot_afm_dashboard(out_hc, out_path=FIG / "afm_dashboard_hard_contact.png")
    plt.close("all")

    plot_mode_and_surface_comparison(
        out_path=FIG / "afm_parametric_comparison.png", seed=42
    )
    plot_tip_and_mechanics_verification(
        out_path=FIG / "afm_mechanics_verification.png"
    )
    plt.close("all")

    capture_real_powershell_cli()
    capture_live_gui(bench_soft_contact)
    print("All Assignment 4 figures & live captures generated successfully.")


if __name__ == "__main__":
    main()
