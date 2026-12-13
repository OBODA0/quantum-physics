"""Capture live Windows screenshots of the Tkinter GUI and PowerShell CLI.

Uses Win32 PrintWindow (PW_RENDERFULLCONTENT) directly via ctypes so both
captures are authentic rendered application windows with zero synthetic mockups.
"""

from __future__ import annotations

import ctypes
import ctypes.wintypes as wintypes
import pathlib
import subprocess
import sys
import time

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
ASSIGNMENT_DIR = HERE.parent
FIG_DIR = HERE / "figures"
GUI_OUT = FIG_DIR / "gui_screenshot.png"
CLI_OUT = FIG_DIR / "cli_screenshot.png"

PW_RENDERFULLCONTENT = 0x00000002
DIB_RGB_COLORS = 0
BI_RGB = 0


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


class BITMAPINFO(ctypes.Structure):
    _fields_ = [
        ("bmiHeader", BITMAPINFOHEADER),
        ("bmiColors", wintypes.DWORD * 3),
    ]


def _set_dpi_aware() -> None:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def capture_hwnd_printwindow(hwnd: int, out_path: pathlib.Path) -> tuple[int, int]:
    """Capture a live Win32 window handle via PrintWindow to a PNG file."""
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32

    rect = wintypes.RECT()
    if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
        raise RuntimeError(f"GetWindowRect failed for hwnd={hwnd}")
    width = rect.right - rect.left
    height = rect.bottom - rect.top
    if width <= 0 or height <= 0:
        raise RuntimeError(f"Invalid window dimensions: {width}x{height}")

    hdc_window = user32.GetWindowDC(hwnd)
    hdc_mem = gdi32.CreateCompatibleDC(hdc_window)
    hbmp = gdi32.CreateCompatibleBitmap(hdc_window, width, height)
    old_obj = gdi32.SelectObject(hdc_mem, hbmp)

    ok = user32.PrintWindow(hwnd, hdc_mem, PW_RENDERFULLCONTENT)
    if not ok:
        ok = user32.PrintWindow(hwnd, hdc_mem, 0)
    if not ok:
        raise RuntimeError(f"PrintWindow failed for hwnd={hwnd}")

    bmi = BITMAPINFO()
    bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.bmiHeader.biWidth = width
    bmi.bmiHeader.biHeight = -height  # top-down DIB
    bmi.bmiHeader.biPlanes = 1
    bmi.bmiHeader.biBitCount = 32
    bmi.bmiHeader.biCompression = BI_RGB

    buf = ctypes.create_string_buffer(width * height * 4)
    lines = gdi32.GetDIBits(
        hdc_mem, hbmp, 0, height, buf, ctypes.byref(bmi), DIB_RGB_COLORS
    )
    gdi32.SelectObject(hdc_mem, old_obj)
    gdi32.DeleteObject(hbmp)
    gdi32.DeleteDC(hdc_mem)
    user32.ReleaseDC(hwnd, hdc_window)

    if lines != height:
        raise RuntimeError(f"GetDIBits returned {lines} lines (expected {height})")

    img = Image.frombuffer("RGBA", (width, height), buf, "raw", "BGRA", 0, 1).convert("RGB")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG")
    return width, height


def capture_live_gui() -> None:
    """Launch the real Tkinter RamanApp, render it, and capture via PrintWindow."""
    _set_dpi_aware()
    sys.path.insert(0, str(ASSIGNMENT_DIR))
    from ramansim.gui import RamanApp

    app = RamanApp(layers=1, vacancy_pct=0.2, impurity_pct=0.0, laser_nm=532.0, temperature_k=300.0)
    app.geometry("1420x860+30+30")
    app.update_idletasks()
    app.update()
    time.sleep(0.9)
    app.update()

    # Get top-level Win32 HWND (GetParent of Tk frame returns the outer window)
    user32 = ctypes.windll.user32
    inner_hwnd = app.winfo_id()
    hwnd = user32.GetParent(inner_hwnd) or inner_hwnd
    w, h = capture_hwnd_printwindow(hwnd, GUI_OUT)
    app.destroy()
    print(f"Captured live Tkinter GUI ({w}x{h}): {GUI_OUT}")


def _find_window_by_title_substring(substr: str, timeout_s: float = 12.0) -> int:
    """Wait until a visible top-level window containing ``substr`` appears."""
    user32 = ctypes.windll.user32
    enum_proc_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        found: list[int] = []

        def callback(hwnd: int, _lparam: int) -> bool:
            if not user32.IsWindowVisible(hwnd):
                return True
            length = user32.GetWindowTextLengthW(hwnd)
            if length <= 0:
                return True
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
            if substr in buf.value:
                found.append(hwnd)
                return False
            return True

        user32.EnumWindows(enum_proc_type(callback), 0)
        if found:
            return found[0]
        time.sleep(0.25)
    raise RuntimeError(f"Timed out waiting for window with title containing {substr!r}")


def capture_live_cli() -> None:
    """Open a real PowerShell window, run ramansim CLI, and capture via PrintWindow."""
    _set_dpi_aware()
    title_tag = "Assignment 5 - Graphene Raman CLI (PowerShell)"
    ps_cmd = (
        f"$Host.UI.RawUI.WindowTitle = '{title_tag}'; "
        f"Set-Location '{ASSIGNMENT_DIR}'; "
        f"Clear-Host; "
        f"Write-Host 'PS> py -m ramansim --layers 1 --vacancy-pct 0.2 "
        f"--impurity-pct 0.0 --laser-nm 500 --whiteboard-check' -ForegroundColor Cyan; "
        f"py -m ramansim --layers 1 --vacancy-pct 0.2 "
        f"--impurity-pct 0.0 --laser-nm 500 --whiteboard-check"
    )
    proc = subprocess.Popen(
        ["powershell.exe", "-NoLogo", "-NoProfile", "-NoExit", "-Command", ps_cmd],
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )
    try:
        hwnd = _find_window_by_title_substring(title_tag, timeout_s=15.0)
        # Allow command to finish printing inside the PowerShell console
        time.sleep(2.8)
        user32 = ctypes.windll.user32
        user32.MoveWindow(hwnd, 30, 30, 1180, 740, True)
        time.sleep(0.5)
        w, h = capture_hwnd_printwindow(hwnd, CLI_OUT)
        print(f"Captured live PowerShell CLI ({w}x{h}): {CLI_OUT}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3.0)
        except subprocess.TimeoutExpired:
            proc.kill()


def main() -> None:
    capture_live_gui()
    capture_live_cli()


if __name__ == "__main__":
    main()
