"""Hyprland integration (hyprctl)."""

import logging
import subprocess

from ..env import HYPRLAND_AVAILABLE

logger = logging.getLogger(__name__)


def _hyprctl_get_mouse_settings():
    """Get current Hyprland mouse settings via hyprctl."""
    if not HYPRLAND_AVAILABLE:
        return {}
    try:
        result = subprocess.run(
            ["hyprctl", "getoption", "input:follow_mouse"],
            check=False, capture_output=True, text=True, timeout=5
        )
        settings = {"follow_mouse": 1}
        for line in result.stdout.splitlines():
            if "follow_mouse" in line:
                try:
                    settings["follow_mouse"] = int(line.split(":")[1].strip())
                except (ValueError, IndexError):
                    pass
        result = subprocess.run(
            ["hyprctl", "getoption", "input:sensitivity"],
            check=False, capture_output=True, text=True, timeout=5
        )
        for line in result.stdout.splitlines():
            if "sensitivity" in line:
                try:
                    settings["sensitivity"] = float(line.split(":")[1].strip())
                except (ValueError, IndexError):
                    pass
        return settings
    except (OSError, subprocess.SubprocessError) as e:
        logger.error("Failed to get Hyprland mouse settings: %s", e)
        return {}


def _hyprctl_set_mouse_sensitivity(sensitivity):
    """Set Hyprland mouse sensitivity."""
    if not HYPRLAND_AVAILABLE:
        return False
    try:
        result = subprocess.run(
            ["hyprctl", "keyword", "input:sensitivity", str(sensitivity)],
            check=False, capture_output=True, text=True, timeout=5
        )
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError) as e:
        logger.error("Failed to set Hyprland sensitivity: %s", e)
        return False


def _hyprctl_set_follow_mouse(follow):
    """Set Hyprland follow_mouse setting."""
    if not HYPRLAND_AVAILABLE:
        return False
    try:
        result = subprocess.run(
            ["hyprctl", "keyword", "input:follow_mouse", str(follow)],
            check=False, capture_output=True, text=True, timeout=5
        )
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError) as e:
        logger.error("Failed to set Hyprland follow_mouse: %s", e)
        return False


def _hyprctl_bind_keybind(key, command, description=""):
    """Add a Hyprland keybind. Returns True on success."""
    if not HYPRLAND_AVAILABLE:
        return False
    try:
        bind_str = f"{key}, {command}"
        if description:
            bind_str += f", {description}"
        result = subprocess.run(
            ["hyprctl", "keyword", "bind", bind_str],
            check=False, capture_output=True, text=True, timeout=5
        )
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError) as e:
        logger.error("Failed to bind Hyprland keybind: %s", e)
        return False


def _hyprctl_unbind_keybind(key):
    """Remove a Hyprland keybind."""
    if not HYPRLAND_AVAILABLE:
        return False
    try:
        result = subprocess.run(
            ["hyprctl", "keyword", "unbind", key],
            check=False, capture_output=True, text=True, timeout=5
        )
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError) as e:
        logger.error("Failed to unbind Hyprland keybind: %s", e)
        return False


def _hyprctl_sync_mouse_to_rivalcfg(dpi_value):
    """Sync Hyprland mouse DPI/sensitivity with rivalcfg settings."""
    if not HYPRLAND_AVAILABLE:
        return False
    sensitivity = max(-1.0, min(1.0, (dpi_value - 800) / 3700.0))
    return _hyprctl_set_mouse_sensitivity(sensitivity)
