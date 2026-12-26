"""Dependency checks and desktop session detection."""

import logging
import os
import subprocess
import sys

from .i18n import _

logger = logging.getLogger(__name__)


try:
    import gi
    gi.require_version('Gtk', '3.0')
    gi.require_version('Gdk', '3.0')
    import cairo  # noqa: F401  (availability check below)
    from gi.repository import Gdk, GdkPixbuf, GLib, Gtk  # noqa: F401
except ImportError:
    logger.critical("python-gobject is not installed. Install: pacman -S python-gobject")
    print(_("python-gobject is not installed. Install: pacman -S python-gobject"))
    sys.exit(1)

try:
    from pynput import mouse as pynput_mouse  # noqa: F401  (availability check)
    PYNPUT_AVAILABLE = True
except ImportError:
    PYNPUT_AVAILABLE = False

try:
    import evdev  # noqa: F401  (availability check)
    EVDEV_AVAILABLE = True
except ImportError:
    EVDEV_AVAILABLE = False

try:
    import Xlib  # noqa: F401  (availability check)
    X11_AVAILABLE = True
except ImportError:
    X11_AVAILABLE = False

_IS_WAYLAND = bool(os.environ.get("WAYLAND_DISPLAY"))
IS_HYPRLAND = bool(os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"))
HYPRLAND_AVAILABLE = False
if IS_HYPRLAND:
    try:
        subprocess.run(["hyprctl", "version"], check=False, capture_output=True, timeout=5)
        HYPRLAND_AVAILABLE = True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        HYPRLAND_AVAILABLE = False
