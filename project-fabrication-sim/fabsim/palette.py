"""Colour palettes, theme preference storage and WCAG contrast helpers.

This module uses only the standard library so contrast checks run headless.
The GUI maps these tokens onto ttk.Style and the few plain Tk widgets.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any


@dataclass(frozen=True)
class Palette:
    """Named colour tokens for one theme."""

    name: str
    window_bg: str
    panel_bg: str
    text_bg: str
    text_fg: str
    muted_fg: str
    border: str
    focus_ring: str
    accent: str
    on_accent: str
    error_fg: str
    selection_bg: str
    selection_fg: str
    disabled_fg: str
    button_bg: str
    button_fg: str
    active_bg: str
    active_fg: str
    menu_bg: str
    menu_fg: str
    menu_active_bg: str
    menu_active_fg: str
    tooltip_bg: str
    tooltip_fg: str


LIGHT = Palette(
    name="light",
    window_bg="#f2f4f7",
    panel_bg="#ffffff",
    text_bg="#ffffff",
    text_fg="#111827",
    muted_fg="#374151",
    border="#6b7280",
    focus_ring="#0b5cad",
    accent="#0b4f8a",
    on_accent="#ffffff",
    error_fg="#b42318",
    selection_bg="#0b4f8a",
    selection_fg="#ffffff",
    disabled_fg="#595959",
    button_bg="#e5e7eb",
    button_fg="#111827",
    active_bg="#cfd6df",
    active_fg="#111827",
    menu_bg="#ffffff",
    menu_fg="#111827",
    menu_active_bg="#0b4f8a",
    menu_active_fg="#ffffff",
    tooltip_bg="#1f2937",
    tooltip_fg="#ffffff",
)

DARK = Palette(
    name="dark",
    window_bg="#101214",
    panel_bg="#181b1f",
    text_bg="#181b1f",
    text_fg="#f3f4f6",
    muted_fg="#c7cdd6",
    border="#8b949e",
    focus_ring="#7cc0ff",
    accent="#6cb6ff",
    on_accent="#07111c",
    error_fg="#ff8b80",
    selection_bg="#6cb6ff",
    selection_fg="#07111c",
    disabled_fg="#a0a7b0",
    button_bg="#2a3038",
    button_fg="#f3f4f6",
    active_bg="#3a424d",
    active_fg="#ffffff",
    menu_bg="#181b1f",
    menu_fg="#f3f4f6",
    menu_active_bg="#6cb6ff",
    menu_active_fg="#07111c",
    tooltip_bg="#f3f4f6",
    tooltip_fg="#101214",
)

PALETTES: dict[str, Palette] = {"light": LIGHT, "dark": DARK}
THEME_CHOICES = ("light", "dark", "system")
DEFAULT_THEME = "system"

# (label, foreground token, background token, large text)
TEXT_CONTRAST_PAIRS: tuple[tuple[str, str, str, bool], ...] = (
    ("body on window", "text_fg", "window_bg", False),
    ("body on panel", "text_fg", "panel_bg", False),
    ("body on text field", "text_fg", "text_bg", False),
    ("muted on window", "muted_fg", "window_bg", False),
    ("muted on panel", "muted_fg", "panel_bg", False),
    ("error on window", "error_fg", "window_bg", False),
    ("error on panel", "error_fg", "panel_bg", False),
    ("button label", "button_fg", "button_bg", False),
    ("button active label", "active_fg", "active_bg", False),
    ("accent text on panel", "accent", "panel_bg", False),
    ("on accent", "on_accent", "accent", False),
    ("selection", "selection_fg", "selection_bg", False),
    ("menu label", "menu_fg", "menu_bg", False),
    ("menu active label", "menu_active_fg", "menu_active_bg", False),
    ("tooltip label", "tooltip_fg", "tooltip_bg", False),
    ("disabled label", "disabled_fg", "window_bg", False),
    ("headline on panel", "text_fg", "panel_bg", True),
)

# Non-text indicators need 3:1 under WCAG 2.1 SC 1.4.11.
NON_TEXT_CONTRAST_PAIRS: tuple[tuple[str, str, str], ...] = (
    ("focus ring on window", "focus_ring", "window_bg"),
    ("focus ring on panel", "focus_ring", "panel_bg"),
    ("border on window", "border", "window_bg"),
    ("border on panel", "border", "panel_bg"),
)


def _parse_hex(color: str) -> tuple[int, int, int]:
    value = color.strip().lstrip("#")
    if len(value) != 6:
        raise ValueError(f"expected #rrggbb colour, got {color!r}")
    return tuple(int(value[index : index + 2], 16) for index in (0, 2, 4))


def _linear_channel(channel: int) -> float:
    value = channel / 255.0
    if value <= 0.03928:
        return value / 12.92
    return ((value + 0.055) / 1.055) ** 2.4


def relative_luminance(color: str) -> float:
    """Return WCAG relative luminance for a #rrggbb colour."""
    red, green, blue = (_linear_channel(c) for c in _parse_hex(color))
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(foreground: str, background: str) -> float:
    """Return the WCAG contrast ratio between two #rrggbb colours."""
    first = relative_luminance(foreground)
    second = relative_luminance(background)
    lighter, darker = max(first, second), min(first, second)
    return (lighter + 0.05) / (darker + 0.05)


def meets_wcag_aa(foreground: str, background: str, *, large: bool = False) -> bool:
    """Check WCAG 2.1 AA contrast: 4.5:1 normal text, 3:1 large text."""
    minimum = 3.0 if large else 4.5
    return contrast_ratio(foreground, background) >= minimum


def config_path() -> Path:
    """Return the per-user fabsim config file path for this platform."""
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))
    return base / "fabsim" / "config.json"


def load_config(path: str | Path | None = None) -> dict[str, Any]:
    """Read the config JSON, returning an empty dict on any error."""
    target = Path(path) if path is not None else config_path()
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def save_config(config: dict[str, Any], path: str | Path | None = None) -> bool:
    """Write config JSON; return False instead of raising on I/O errors."""
    target = Path(path) if path is not None else config_path()
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            json.dumps(config, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    except (OSError, TypeError, ValueError):
        return False
    return True


def load_theme_preference(path: str | Path | None = None) -> str:
    """Return the saved theme choice, falling back to system."""
    value = load_config(path).get("theme")
    return value if value in THEME_CHOICES else DEFAULT_THEME


def save_theme_preference(
    theme: str,
    path: str | Path | None = None,
) -> bool:
    """Persist one theme choice while keeping unrelated config keys."""
    if theme not in THEME_CHOICES:
        return False
    config = load_config(path)
    config["theme"] = theme
    return save_config(config, path)


def detect_system_theme() -> str:
    """Detect the desktop light/dark preference, defaulting to light."""
    try:
        if sys.platform == "darwin":
            result = subprocess.run(
                ["defaults", "read", "-g", "AppleInterfaceStyle"],
                capture_output=True,
                text=True,
                timeout=0.5,
                check=False,
            )
            return "dark" if result.stdout.strip().lower() == "dark" else "light"
        if sys.platform == "win32":
            import winreg

            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
            ) as key:
                value, _kind = winreg.QueryValueEx(key, "AppsUseLightTheme")
            return "light" if value else "dark"
        gtk_theme = os.environ.get("GTK_THEME", "").lower()
        if "dark" in gtk_theme:
            return "dark"
        result = subprocess.run(
            [
                "gsettings",
                "get",
                "org.gnome.desktop.interface",
                "color-scheme",
            ],
            capture_output=True,
            text=True,
            timeout=0.5,
            check=False,
        )
        if "prefer-dark" in result.stdout:
            return "dark"
    except Exception:
        pass
    return "light"


def resolve_theme(preference: str) -> str:
    """Resolve a light/dark/system choice to light or dark."""
    if preference == "dark":
        return "dark"
    if preference == "light":
        return "light"
    if preference == "system":
        return detect_system_theme()
    return "light"
