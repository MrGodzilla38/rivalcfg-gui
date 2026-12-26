"""Logging setup."""

import logging
import os
from logging.handlers import TimedRotatingFileHandler

from .paths import LOGS_DIR


def setup_logging():
    """Configure logging: daily rotating logs kept for 7 days."""
    os.makedirs(LOGS_DIR, exist_ok=True)

    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    def log_namer(default_name):
        basedir = os.path.dirname(default_name)
        fname = os.path.basename(default_name)
        parts = fname.split(".")
        if len(parts) >= 3 and len(parts[-1]) == 10 and parts[-1][4] == "-":
            return os.path.join(basedir, f"{parts[-1]}.log")
        return default_name

    rotating = TimedRotatingFileHandler(
        os.path.join(LOGS_DIR, "app.log"),
        when="midnight", interval=1, backupCount=7, encoding="utf-8"
    )
    rotating.namer = log_namer
    rotating.setFormatter(formatter)
    rotating.setLevel(logging.DEBUG)

    root = logging.getLogger()
    root.setLevel(logging.DEBUG)
    root.addHandler(rotating)
