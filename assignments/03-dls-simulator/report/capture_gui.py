"""Capture the Tk GUI's window as the screenshots the report shows.

A screen capture is a photograph of a running program, not a build product: it is checked in
and re-generated only when the interface changes. It is taken on a virtual X display, so the
capture never touches the desktop session of the machine it runs on.

    uv run python -m report.capture_gui

The window is rendered at twice its interactive size (``DLSSIM_GUI_SCALE=2`` on a virtual X
server that reports twice the dpi), because the report prints it at roughly 3 cm of page per
10 cm of window. One window, three files:

``figures/gui_screenshot.png``   the whole trimmed window, the record the crops come from
``figures/gui_inputs.png``       the input column, cut in two and set side by side
``figures/gui_outputs.png``      the results panel out of the same window

The cut is measured rather than chosen by eye: the plots start at the first column that is
white for 90 % of its height, the content runs from the window title to the last text block
above the frame's bottom rule (rules that span the frame are ignored), and the cut falls on the
blank run nearest the middle of that content. The results panel is the bounding box of its own
fill colour, #dcfce7, in dlssim/plot.py.

**The interpreter that runs the GUI needs a Tk with Xft.** A Tk built without it — the one the
project's Tk 9 venv has on this host — reports a single font family, ``fixed``, and draws every
widget with the 6x13 core bitmap font whatever size is asked for, so the 2x rendering silently
becomes a 1x one. The script refuses to run in that case rather than shipping an illegible
capture; set ``DLSSIM_GUI_PYTHON`` to an interpreter whose Tk has fontconfig (here
``/usr/bin/python3``, Tk 8.6 with 697 families).

Needs Xvfb, Tk and ImageMagick on the host, plus numpy and Pillow (both matplotlib
dependencies) for the crops.
"""

from __future__ import annotations

import os
import pathlib
import shutil
import signal
import subprocess
import sys
import time

import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
FIGURES = HERE / "figures"
OUT = FIGURES / "gui_screenshot.png"
INPUTS = FIGURES / "gui_inputs.png"
OUTPUTS = FIGURES / "gui_outputs.png"
DISPLAY = ":97"
#: The GUI's own window at scale 1, plus the 20 px of virtual screen under it the first capture kept.
BASE_WIDTH, BASE_HEIGHT = 1500, 960
#: Report pixels per interface pixel. The whole window, fonts included, is drawn this many times
#: over, and each crop is printed back at a size that keeps its text at 8-9 pt.
SCALE = 2
#: Interpreter that runs the GUI: it needs a Tk that knows more than the core ``fixed`` font.
GUI_PYTHON = os.environ.get("DLSSIM_GUI_PYTHON", sys.executable)
#: A column this white belongs to the matplotlib canvas, so the input column ends before it.
WHITE_FRACTION = 0.90
#: Text is ink darker than this grey; the widget borders (200, 200, 200) are not.
INK = 450
#: The results panel's fill colour in dlssim/plot.py, and how far off a pixel may be.
PANEL_RGB = (220, 252, 231)
PANEL_TOLERANCE = 6


def _runs(mask: np.ndarray, wanted: bool) -> list[tuple[int, int]]:
    """Runs of rows where a per-row boolean mask equals ``wanted``, as (first, last)."""
    runs, start = [], None
    for row, hit in enumerate(mask):
        if bool(hit) is wanted and start is None:
            start = row
        elif bool(hit) is not wanted and start is not None:
            runs.append((start, row - 1))
            start = None
    if start is not None:
        runs.append((start, len(mask) - 1))
    return runs


def _text_runs(rows: np.ndarray) -> list[tuple[int, int]]:
    """Inked row runs: one per line of text or per widget."""
    return _runs(rows, True)


def _blank_runs(rows: np.ndarray) -> list[tuple[int, int]]:
    """Blank row runs: the gaps between lines and between the input groups."""
    return _runs(rows, False)


def _ink_rows(pixels: np.ndarray, x0: int, x1: int) -> np.ndarray:
    """Per-row ink inside a column band, ignoring rules that span the frame."""
    mask = pixels[:, x0:x1].astype(int).sum(axis=2) < INK
    mask[:, mask.mean(axis=0) > 0.9] = False      # a vertical rule runs the full window height
    mask[mask.mean(axis=1) > 0.9, :] = False      # a horizontal rule runs the full band
    return mask.any(axis=1)


def _plot_edge(pixels: np.ndarray) -> int:
    """First column of the matplotlib canvas: white, and still white a hundred columns on."""
    white = (pixels == 255).all(axis=2).mean(axis=0)
    reach = 100 * SCALE
    for x in range(1, len(white) - reach):
        if white[x] >= WHITE_FRACTION and white[x:x + reach].mean() >= 0.85:
            return x
    return pixels.shape[1] // 3


def _input_box(pixels: np.ndarray) -> tuple[int, int, int, int]:
    """The input column: left edge of the window to the start of the plots, its own height."""
    edge = _plot_edge(pixels)
    rows = _ink_rows(pixels, 0, edge - 10 * SCALE)
    # The input frame is packed to the full window height, so its bottom border is the last row
    # of the trimmed window: no text block reaches there.
    blocks = [run for run in _text_runs(rows) if run[1] < len(rows) - 2]
    if not blocks:
        raise SystemExit("FAIL: the input column carries no text")
    top = max(0, blocks[0][0] - 4 * SCALE)
    bottom = min(len(rows) - 1, blocks[-1][1] + 8 * SCALE)
    return 0, top, edge - 1, bottom


def _cut_row(pixels: np.ndarray, box: tuple[int, int, int, int]) -> int:
    """The blank run nearest the middle of the input column's content: where it is cut."""
    x0, y0, x1, y1 = box
    rows = _ink_rows(pixels[y0:y1 + 1], x0 + 10 * SCALE, x1 - 10 * SCALE)
    middle = len(rows) // 2
    runs = [run for run in _blank_runs(rows) if run[1] - run[0] + 1 >= 6 * SCALE]
    if not runs:
        raise SystemExit("FAIL: the input column has no blank run to cut at")
    chosen = min(runs, key=lambda run: abs((run[0] + run[1]) // 2 - middle))
    return y0 + (chosen[0] + chosen[1]) // 2


def _panel_box(pixels: np.ndarray) -> tuple[int, int, int, int]:
    """Bounding box of the results panel's fill colour, padded clear of its border."""
    near = np.abs(pixels.astype(int) - np.array(PANEL_RGB)).max(axis=2) <= PANEL_TOLERANCE
    ys, xs = np.where(near)
    if len(xs) == 0:
        raise SystemExit(f"FAIL: no {PANEL_RGB} pixel in the capture, the panel moved")
    pad = 6 * SCALE
    return (max(0, xs.min() - pad), max(0, ys.min() - pad),
            min(pixels.shape[1] - 1, xs.max() + pad), min(pixels.shape[0] - 1, ys.max() + pad))


def _crop(pixels: np.ndarray, box: tuple[int, int, int, int]) -> Image.Image:
    x0, y0, x1, y1 = box
    return Image.fromarray(pixels[y0:y1 + 1, x0:x1 + 1].copy())


def _write_panels(window: pathlib.Path) -> None:
    pixels = np.asarray(Image.open(window).convert("RGB"))
    x0, top, x1, bottom = _input_box(pixels)
    cut = _cut_row(pixels, (x0, top, x1, bottom))
    upper = _crop(pixels, (x0, top, x1, cut))
    lower = _crop(pixels, (x0, cut + 1, x1, bottom))
    gutter = 12 * SCALE
    composed = Image.new("RGB", (upper.width * 2 + gutter, max(upper.height, lower.height)),
                         (255, 255, 255))
    composed.paste(upper, (0, 0))
    composed.paste(lower, (upper.width + gutter, 0))
    composed.save(INPUTS)
    panel = _panel_box(pixels)
    _crop(pixels, panel).save(OUTPUTS)
    print(f"input column x 0-{x1}, rows {top}-{bottom}, cut at row {cut} "
          f"-> {INPUTS.name} {composed.width}x{composed.height}")
    print(f"results panel x {panel[0]}-{panel[2]}, rows {panel[1]}-{panel[3]} "
          f"-> {OUTPUTS.name} {panel[2] - panel[0] + 1}x{panel[3] - panel[1] + 1}")


def _font_families(env: dict[str, str]) -> int:
    """How many font families the GUI interpreter's Tk can see, once a display exists."""
    probe = ("import tkinter; root = tkinter.Tk(); "
             "print(len(root.tk.call('font', 'families'))); root.destroy()")
    try:
        result = subprocess.run([GUI_PYTHON, "-c", probe], env=env, capture_output=True,
                                text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"FAIL: {GUI_PYTHON} could not open a Tk window: {error}")
        return 0
    try:
        return int(result.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        print(f"FAIL: {GUI_PYTHON} could not report its fonts:\n{result.stderr[-2000:]}")
        return 0


def main() -> int:
    for tool in ("Xvfb", "import", "magick"):
        if shutil.which(tool) is None:
            print(f"FAIL: {tool} is not on PATH")
            return 1
    project = HERE.parent
    raw = FIGURES / "gui_raw.png"
    xvfb = subprocess.Popen(
        ["Xvfb", DISPLAY, "-screen", "0", f"{BASE_WIDTH * SCALE}x{BASE_HEIGHT * SCALE}x24",
         "-dpi", str(96 * SCALE)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    environment = {**os.environ, "DISPLAY": DISPLAY, "MPLBACKEND": "TkAgg",
                   "DLSSIM_GUI_SCALE": str(SCALE)}
    gui = None
    try:
        time.sleep(2.0)
        families = _font_families(environment)
        if families < 2:
            print(f"FAIL: {GUI_PYTHON} has a Tk with {families} font family, so every widget is "
                  "drawn with the 6x13 core bitmap font and cannot be scaled; set "
                  "DLSSIM_GUI_PYTHON to an interpreter whose Tk has fontconfig")
            return 1
        gui = subprocess.Popen([GUI_PYTHON, "-m", "dlssim", "--gui"], cwd=str(project),
                               env=environment, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE)
        time.sleep(10.0 * SCALE)          # the dashboard draws twice over at twice the pixels
        if gui.poll() is not None:
            print("FAIL: the GUI exited before the capture")
            print((gui.stdout.read() + gui.stderr.read()).decode(errors="replace")[-2000:])
            return 1
        subprocess.run(["import", "-display", DISPLAY, "-window", "root", str(raw)],
                       check=True)
        subprocess.run(["magick", str(raw), "-trim", "+repage", str(OUT)], check=True)
        raw.unlink(missing_ok=True)
        print(f"captured at scale {SCALE} with {GUI_PYTHON} ({families} font families)")
        _write_panels(OUT)
    finally:
        for process in (gui, xvfb):
            if process is not None and process.poll() is None:
                process.send_signal(signal.SIGTERM)
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
    for path in (OUT, INPUTS, OUTPUTS):
        print(f"wrote {path} ({path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
