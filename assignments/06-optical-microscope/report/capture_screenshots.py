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
    bmi.bmiHeader.biHeight = -height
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
        raise RuntimeError(f"GetDIBits returned {lines} lines, expected {height}")

    img = Image.frombuffer("RGBA", (width, height), buf, "raw", "BGRA", 0, 1).convert("RGB")
    # Trim any pure-black DPI-scaling padding returned by PrintWindow
    bbox = img.getbbox()
    if bbox is not None:
        img = img.crop(bbox)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return img.size


def find_hwnd_by_title_substring(substring: str, timeout_s: float = 12.0) -> int:
    """Poll EnumWindows until a visible top-level window matches substring."""
    user32 = ctypes.windll.user32
    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    deadline = time.time() + timeout_s
    while time.time() < deadline:
        found: list[int] = []

        def _cb(hwnd: int, _lparam: int) -> bool:
            if user32.IsWindowVisible(hwnd):
                length = user32.GetWindowTextLengthW(hwnd)
                if length > 0:
                    buf = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(hwnd, buf, length + 1)
                    if substring.lower() in buf.value.lower():
                        found.append(hwnd)
                        return False
            return True

        user32.EnumWindows(WNDENUMPROC(_cb), 0)
        if found:
            return found[0]
        time.sleep(0.25)

    raise TimeoutError(f"Window matching {substring!r} did not appear within {timeout_s}s")


def capture_gui() -> None:
    """Launch the real Tkinter GUI, let it render, and capture via PrintWindow."""
    proc = subprocess.Popen(
        [sys.executable, "-m", "microscopesim", "--gui"],
        cwd=str(ASSIGNMENT_DIR),
    )
    try:
        hwnd = find_hwnd_by_title_substring("Basic Optical Microscope Simulator", timeout_s=15.0)
        time.sleep(1.5)
        w, h = capture_hwnd_printwindow(hwnd, GUI_OUT)
        print(f"Captured live GUI screenshot ({w}x{h}): {GUI_OUT}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def capture_cli() -> None:
    """Launch a live PowerShell console running the CLI and capture via PrintWindow."""
    title = "EE4005_A6_CLI_CAPTURE"
    flag_path = HERE / "_cli_done.flag"
    if flag_path.exists():
        flag_path.unlink()
    ps_cmd = (
        f"$Host.UI.RawUI.WindowTitle = '{title}'; "
        f"Set-Location '{ASSIGNMENT_DIR}'; "
        f"Clear-Host; "
        f"Write-Host 'PS> py -m microscopesim --mag 40 --na 1.00 --distance-cm 0.50 --refractive-index 1.59' -ForegroundColor Cyan; "
        f"& '{sys.executable}' -m microscopesim --mag 40 --na 1.00 --distance-cm 0.50 --refractive-index 1.59; "
        f"Write-Host ''; "
        f"Write-Host 'PS> py -m microscopesim --mag 20 --na 0.25 --distance-cm 1.00 --refractive-index 1.33' -ForegroundColor Cyan; "
        f"& '{sys.executable}' -m microscopesim --mag 20 --na 0.25 --distance-cm 1.00 --refractive-index 1.33; "
        f"Set-Content -Path '{flag_path}' -Value 'done'; "
        f"Start-Sleep -Seconds 8"
    )
    proc = subprocess.Popen(
        ["powershell.exe", "-NoLogo", "-NoProfile", "-Command", ps_cmd],
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )
    try:
        hwnd = find_hwnd_by_title_substring(title, timeout_s=12.0)
        deadline = time.time() + 45.0
        while not flag_path.exists() and time.time() < deadline:
            time.sleep(0.25)
        ctypes.windll.user32.ShowWindow(hwnd, 9)  # SW_RESTORE if minimized
        time.sleep(0.8)
        w, h = capture_hwnd_printwindow(hwnd, CLI_OUT)
        print(f"Captured live CLI screenshot ({w}x{h}): {CLI_OUT}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        if flag_path.exists():
            flag_path.unlink()


def main() -> None:
    _set_dpi_aware()
    capture_gui()
    capture_cli()


if __name__ == "__main__":
    main()
