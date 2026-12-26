"""Filesystem locations."""

import os

# Project root: holds assets/, locales/, evdev_helper and a bundled rivalcfg
SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
FLATPAK_ID = os.environ.get("FLATPAK_ID")
IN_FLATPAK = FLATPAK_ID is not None

SETTINGS_DIR = os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config"))
SETTINGS_DIR = os.path.join(SETTINGS_DIR, "rivalcfg-gui")
SETTINGS_FILE = os.path.join(SETTINGS_DIR, "settings.json")
LOGS_DIR = os.path.join(SETTINGS_DIR, "logs")
PROFILES_DIR = os.path.join(SETTINGS_DIR, "profiles")
