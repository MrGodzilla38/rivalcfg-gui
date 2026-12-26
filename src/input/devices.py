"""Keyboard and mouse device discovery."""

import logging

logger = logging.getLogger(__name__)

try:
    import evdev
except ImportError:
    evdev = None


def _find_keyboard_device():
    """Find the first physical keyboard input device path.
    Prefers 1.0 (main keyboard) over 1.1 (media keys) interface.
    """
    from glob import glob
    paths = sorted(glob("/dev/input/by-path/*-event-kbd"))
    if paths:
        one_point_zero = [p for p in paths if ":1.0-event-kbd" in p]
        if one_point_zero:
            return one_point_zero[0]
        return paths[0]
    paths = sorted(glob("/dev/input/event*"))
    for p in paths:
        try:
            dev = evdev.InputDevice(p)
            caps = dev.capabilities()
            dev.close()
            if caps.get(evdev.ecodes.EV_KEY):
                return p
        except OSError:
            logger.debug("Skipping unreadable input device: %s", p)
            continue
    return None


def _find_mouse_device():
    """Find a physical mouse input device path.
    Prefers standalone mice over keyboard sub-interfaces.
    """
    import os
    from glob import glob
    paths = sorted(glob("/dev/input/by-path/*-event-mouse"))
    if paths:
        seen = set()
        uniq = []
        for p in paths:
            rp = os.path.realpath(p)
            if rp not in seen:
                seen.add(rp)
                uniq.append(p)
        if uniq:
            def iface_num(pa):
                base = pa.replace("-event-mouse", "")
                parts = base.rsplit(":", 1)
                if len(parts) > 1:
                    try:
                        return int(parts[-1].split(".")[-1])
                    except (ValueError, IndexError):
                        return 0
                return 0
            uniq.sort(key=iface_num)
            return uniq[0]
    paths = sorted(glob("/dev/input/event*"))
    for p in paths:
        try:
            dev = evdev.InputDevice(p)
            caps = dev.capabilities()
            dev.close()
            if evdev.ecodes.EV_KEY in caps:
                keys = set(caps[evdev.ecodes.EV_KEY])
                if evdev.ecodes.BTN_LEFT in keys and evdev.ecodes.KEY_A not in keys:
                    return p
        except OSError:
            logger.debug("Skipping unreadable input device: %s", p)
            continue
    return None
