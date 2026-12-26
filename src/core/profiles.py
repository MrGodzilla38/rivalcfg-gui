"""Profile files."""

import json
import logging
import os

from ..paths import PROFILES_DIR
from ..state import app_state

logger = logging.getLogger(__name__)


def ensure_profiles_dir():
    os.makedirs(PROFILES_DIR, exist_ok=True)


def list_profiles():
    ensure_profiles_dir()
    profiles = []
    for f in os.listdir(PROFILES_DIR):
        if f.endswith(".json"):
            profiles.append(f[:-5])
    return sorted(profiles) if profiles else ["Default"]


def save_profile(name):
    ensure_profiles_dir()
    s = app_state.get("settings", {})
    profile = {
        "dpi_values": app_state.get("dpi_values", [800, 1600]),
        "polling_hz": app_state.get("polling_hz", 1000),
        "z1_hex": app_state.get("z1_hex", "ff6600"),
        "z2_hex": app_state.get("z2_hex", "ff6600"),
        "z3_hex": app_state.get("z3_hex", "ff6600"),
        "z4_hex": app_state.get("z4_hex", "ff6600"),
        "selected_effect": app_state.get("selected_effect", "steady"),
        "button_mapping": app_state.get("button_mapping", {}),
        "macro_cps": s.get("macro_cps", 10),
        "macro_trigger_key": s.get("macro_trigger_key", "f6"),
        "macro_toggle_key": s.get("macro_toggle_key", ""),
        "macro_mode": s.get("macro_mode", "toggle"),
        "macro_button": s.get("macro_button", "left"),
    }
    path = os.path.join(PROFILES_DIR, f"{name}.json")
    with open(path, "w") as f:
        json.dump(profile, f, indent=4)
    logger.info("Profile saved: %s (dpi=%s, polling=%s)", name,
                 profile["dpi_values"], profile["polling_hz"])


def load_profile_data(name):
    ensure_profiles_dir()
    path = os.path.join(PROFILES_DIR, f"{name}.json")
    if not os.path.exists(path):
        return None
    with open(path, "r") as f:
        return json.load(f)


def delete_profile_file(name):
    path = os.path.join(PROFILES_DIR, f"{name}.json")
    if os.path.exists(path):
        os.remove(path)


def rename_profile_file(old_name, new_name):
    if not new_name or old_name == new_name:
        return False
    ensure_profiles_dir()
    old_path = os.path.join(PROFILES_DIR, f"{old_name}.json")
    new_path = os.path.join(PROFILES_DIR, f"{new_name}.json")
    if not os.path.exists(old_path) or os.path.exists(new_path):
        return False
    os.rename(old_path, new_path)
    return True


def save_active_profile():
    if app_state.get("_loading_profile"):
        return
    name = app_state.get("settings", {}).get("active_profile", "Default")
    if name:
        save_profile(name)
