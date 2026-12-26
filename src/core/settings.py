"""Application settings."""

import json
import logging
import os

from ..i18n import _
from ..paths import SETTINGS_DIR, SETTINGS_FILE
from ..state import app_state

logger = logging.getLogger(__name__)


DEFAULT_SETTINGS = {
    "startup_minimize": False,
    "auto_apply": False,
    "accent_color": "#ff7800",
    "language": "en",
    "active_profile": "Default",
    "macro_enabled": False,
    "macro_cps": 10,
    "macro_trigger_key": "f6",
    "macro_toggle_key": "",
    "macro_mode": "toggle",
    "macro_button": "left",
    "hyprland_mouse_sync": False,
    "hyprland_follow_mouse": 1,
    "hyprland_macro_bind": False,
}


def load_settings():
    """Load settings from JSON file."""
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r") as f:
                saved = json.load(f)
            settings = dict(DEFAULT_SETTINGS)
            settings.update(saved)
            return settings
    except (OSError, ValueError, TypeError) as e:
        logger.warning("Failed to load settings: %s", e)
    return dict(DEFAULT_SETTINGS)


def save_settings():
    """Save current settings to JSON file."""
    if app_state.get("_loading_profile"):
        return
    try:
        os.makedirs(SETTINGS_DIR, exist_ok=True)
        to_save = {k: v for k, v in app_state["settings"].items() if k != "macro_enabled"}
        with open(SETTINGS_FILE, "w") as f:
            json.dump(to_save, f, indent=4)
    except (OSError, TypeError) as e:
        logger.error("Failed to save settings: %s", e)
        print(_("Failed to save settings: {}").format(e))
