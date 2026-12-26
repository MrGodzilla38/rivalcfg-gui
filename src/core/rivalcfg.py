"""Calls to the rivalcfg command line tool."""

import logging
import os
import subprocess
import sys
import threading

from gi.repository import GLib

from ..i18n import _
from ..paths import SCRIPT_DIR
from ..state import app_state
from ..ui.status import set_status

# Prefer bundled rivalcfg binary, fall back to pip-installed or system PATH
logger = logging.getLogger(__name__)


def _find_rivalcfg():
    bundled = os.path.join(SCRIPT_DIR, "rivalcfg")
    if os.path.isfile(bundled) and os.access(bundled, os.X_OK):
        return bundled
    return "rivalcfg"

RIVALCFG_BIN = _find_rivalcfg()

# Check rivalcfg CLI availability
try:
    subprocess.run([RIVALCFG_BIN], check=False, capture_output=True, timeout=5)
except FileNotFoundError:
    logger.critical("rivalcfg is not installed. Install: pip install rivalcfg")
    print(_("rivalcfg is not installed. Install: pip install rivalcfg"))
    sys.exit(1)


def run_rivalcfg(args, on_done=None):
    """Run rivalcfg command in a background thread."""
    def target():
        GLib.idle_add(set_status, "running", _("Processing..."))
        try:
            cmd = [RIVALCFG_BIN]
            if app_state.get("no_save"):
                cmd.append("--no-save")
            cmd.extend(args)
            logger.info("rivalcfg %s", " ".join(cmd))
            result = subprocess.run(
                cmd,
                check=False,
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode != 0:
                err = result.stderr.strip() if result.stderr.strip() else _("Unknown error")
                logger.error("rivalcfg failed (exit %d): %s", result.returncode, err)
                GLib.idle_add(set_status, "error", f"✗ {_('Error')}: {err}")
                if on_done:
                    GLib.idle_add(on_done, False, err)
            else:
                out = result.stdout.strip()
                GLib.idle_add(set_status, "ok", "✓ " + _("Done"))
                if on_done:
                    GLib.idle_add(on_done, True, out)
        except FileNotFoundError:
            msg = _("rivalcfg is not installed. Install: pip install rivalcfg")
            logger.error("rivalcfg binary not found")
            GLib.idle_add(set_status, "error", f"✗ {_('Error')}: {msg}")
            if on_done:
                GLib.idle_add(on_done, False, msg)
        except subprocess.TimeoutExpired:
            msg = _("Timeout (10s)")
            logger.error("rivalcfg command timed out: %s", args)
            GLib.idle_add(set_status, "error", f"✗ {_('Error')}: {msg}")
            if on_done:
                GLib.idle_add(on_done, False, msg)
        except Exception as e:
            msg = f"{_('Unexpected error')}: {e}"
            logger.exception("Unexpected error in rivalcfg")
            GLib.idle_add(set_status, "error", f"✗ {_('Error')}: {msg}")
            if on_done:
                GLib.idle_add(on_done, False, msg)

    threading.Thread(target=target, daemon=True).start()
