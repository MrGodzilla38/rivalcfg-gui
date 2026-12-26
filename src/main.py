"""Application entry point."""

import logging  # noqa: I001  (env must be imported before gi.repository for the GTK check)

from . import env  # noqa: F401  (checks GTK first)

from gi.repository import Gtk, GLib
from .logs import setup_logging
from .ui.window import create_window


logger = logging.getLogger(__name__)


def main():
    GLib.set_prgname("rivalcfg-gui")
    setup_logging()
    logger.info("Application started")
    create_window()
    Gtk.main()
