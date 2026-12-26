"""Software auto-clicker."""

import fcntl
import json
import logging
import os
import subprocess
import threading

from gi.repository import GLib

logger = logging.getLogger(__name__)


try:
    import evdev
except ImportError:
    evdev = None

try:
    from pynput import mouse as pynput_mouse
except ImportError:
    pynput_mouse = None

from ..env import _IS_WAYLAND, EVDEV_AVAILABLE
from ..i18n import _
from ..paths import IN_FLATPAK, SCRIPT_DIR
from ..state import app_state
from .devices import _find_keyboard_device, _find_mouse_device


class MacroEngine:
    """Software auto-clicker engine using evdev event-based key detection."""

    def __init__(self):
        self.click_thread = None
        self.monitor_thread = None
        self.running = False
        self.active = False
        self._stop_event = threading.Event()
        self.mouse_ctrl = pynput_mouse.Controller()
        self._device_path = None
        self._device = None
        self._helper_proc = None
        self._toggle_listener_thread = None
        self._toggle_mouse_listener = None
        self._toggle_stop_event = threading.Event()

    def _helper_path(self):
        helper = os.path.join(SCRIPT_DIR, "evdev_helper")
        if os.path.exists(helper):
            return helper
        if IN_FLATPAK:
            candidate = "/app/lib/rivalcfg-gui/evdev_helper"
            if os.path.exists(candidate):
                return candidate
        return helper

    def _resolve_keycode(self, trigger_key):
        if _IS_WAYLAND:
            return self._resolve_keycode_wayland(trigger_key)
        from Xlib import XK
        from Xlib import display as xd
        name_map = {
            "enter": "Return", "tab": "Tab",
            "backspace": "BackSpace", "delete": "Delete",
            "insert": "Insert", "menu": "Menu", "pause": "Pause",
            "print_screen": "Print", "scroll_lock": "Scroll_Lock",
            "caps_lock": "Caps_Lock", "num_lock": "Num_Lock",
            "shift": "Shift_L", "ctrl": "Control_L", "alt": "Alt_L",
            "cmd": "Super_L", "super": "Super_L",
            "up": "Up", "down": "Down", "left": "Left", "right": "Right",
            "home": "Home", "end": "End",
            "page_up": "Page_Up", "page_down": "Page_Down",
            "escape": "Escape",
        }
        name = name_map.get(trigger_key)
        if not name:
            name = trigger_key.upper()
        ks = XK.string_to_keysym(name)
        if not ks:
            ks = XK.string_to_keysym(trigger_key)
        if not ks:
            return None
        disp = xd.Display()
        try:
            return disp.keysym_to_keycode(ks)
        finally:
            disp.close()

    def _resolve_keycode_wayland(self, trigger_key):
        """Resolve key name to Linux keycode on Wayland using evdev device lookup."""
        import struct
        from glob import glob
        _IOC_NRBITS = 8
        _IOC_TYPEBITS = 8
        _IOC_SIZEBITS = 14
        _IOC_DIRBITS = 2
        _IOC_NRSHIFT = 0
        _IOC_TYPESHIFT = _IOC_NRSHIFT + _IOC_NRBITS
        _IOC_SIZESHIFT = _IOC_TYPESHIFT + _IOC_TYPEBITS
        _IOC_DIRSHIFT = _IOC_SIZESHIFT + _IOC_SIZEBITS
        EVIOCGKEYCODE = (ord('E') << _IOC_DIRSHIFT) | (2 << _IOC_SIZESHIFT) | (0x18 << _IOC_TYPESHIFT) | (4 << _IOC_NRSHIFT)
        keyname_to_evdev = {
            "esc": 1, "1": 2, "2": 3, "3": 4, "4": 5, "5": 6,
            "6": 7, "7": 8, "8": 9, "9": 10, "0": 11, "minus": 12,
            "equal": 13, "backspace": 14, "tab": 15, "q": 16, "w": 17,
            "e": 18, "r": 19, "t": 20, "y": 21, "u": 22, "i": 23,
            "o": 24, "p": 25, "bracketleft": 26, "bracketright": 27,
            "return": 28, "enter": 28, "ctrl_l": 29, "ctrl": 29,
            "a": 30, "s": 31, "d": 32, "f": 33, "g": 34, "h": 35,
            "j": 36, "k": 37, "l": 38, "semicolon": 39, "apostrophe": 40,
            "grave": 41, "shift_l": 42, "shift": 42, "backslash": 43,
            "z": 44, "x": 45, "c": 46, "v": 47, "b": 48, "n": 49,
            "m": 50, "comma": 51, "period": 52, "slash": 53,
            "shift_r": 54, "kp_multiply": 55, "alt_l": 56, "alt": 56,
            "space": 57, "caps_lock": 58, "f1": 59, "f2": 60, "f3": 61,
            "f4": 62, "f5": 63, "f6": 64, "f7": 65, "f8": 66, "f9": 67,
            "f10": 68, "num_lock": 69, "scroll_lock": 70,
            "kp_7": 71, "kp_8": 72, "kp_9": 73, "kp_subtract": 74,
            "kp_4": 75, "kp_5": 76, "kp_6": 77, "kp_add": 78,
            "kp_1": 79, "kp_2": 80, "kp_3": 81, "kp_0": 82,
            "kp_decimal": 83, "f11": 87, "f12": 88, "kp_enter": 96,
            "ctrl_r": 97, "kp_divide": 98, "print": 99, "alt_r": 100,
            "home": 102, "up": 103, "page_up": 104, "left": 105,
            "right": 106, "end": 107, "down": 108, "page_down": 109,
            "insert": 110, "delete": 111, "pause": 119,
            "super_l": 125, "super_r": 126, "menu": 139,
        }
        name = trigger_key.lower()
        if name in keyname_to_evdev:
            return keyname_to_evdev[name]
        try:
            paths = sorted(glob("/dev/input/by-path/*-event-kbd"))
            if paths:
                dev_path = paths[0]
            else:
                dev_path = _find_keyboard_device()
            if not dev_path:
                return None
            with open(dev_path, "rb") as fd:
                buf = bytearray(8)
                for kc in range(256):
                    try:
                        fcntl.ioctl(fd, EVIOCGKEYCODE, buf)
                        scancode = struct.unpack("=I", bytes(buf[:4]))[0]
                        if scancode == kc:
                            return kc
                    except (OSError, struct.error):
                        continue
        except OSError as e:
            logger.debug("Keycode device lookup failed: %s", e)
        return keyname_to_evdev.get(name)

    def _ensure_device(self):
        if self._device is not None:
            return self._device
        if self._device_path is None:
            self._device_path = _find_keyboard_device()
        if self._device_path is None:
            return None
        try:
            self._device = evdev.InputDevice(self._device_path)
            return self._device
        except PermissionError:
            return None
        except OSError:
            self._device_path = None
            return None

    def _close_device(self):
        if self._helper_proc is not None:
            try:
                self._helper_proc.terminate()
            except OSError:
                pass
            self._helper_proc = None
        if self._device is not None:
            try:
                self._device.close()
            except OSError:
                pass
            self._device = None

    def _ensure_helper_setup(self):
        """Ensure evdev_helper exists and is setuid root. Shows pkexec dialog if needed."""
        helper_path = self._helper_path()
        if not os.path.exists(helper_path):
            logger.error("evdev_helper binary not found")
            return False
        if IN_FLATPAK:
            return True
        st = os.stat(helper_path)
        if (st.st_mode & 0o4000) and (st.st_uid == 0):
            return True
        logger.info("Helper not setuid, trying pkexec setup...")
        GLib.idle_add(self._set_status_text, _("Setting up helper (enter password)..."))
        try:
            pkexec_cmd = ["flatpak-spawn", "--host", "pkexec"] if IN_FLATPAK else ["pkexec"]
            proc = subprocess.Popen(
                pkexec_cmd + ["sh", "-c",
                 f"chown root:root '{helper_path}' && chmod u+s '{helper_path}'"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            ret = proc.wait(timeout=60)
            if ret == 0:
                st = os.stat(helper_path)
                if (st.st_mode & 0o4000) and (st.st_uid == 0):
                    logger.info("Helper set up successfully via pkexec")
                    return True
            else:
                err = proc.stderr.read().decode().strip()
                logger.error(f"pkexec setup failed (exit={ret}): {err}")
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            logger.error("pkexec setup timed out")
        except (OSError, ValueError, subprocess.SubprocessError) as e:
            logger.error(f"pkexec setup error: {e}")
        return False

    def _start_helper_monitor(self, dev_path, linux_kc, mode):
        if not self._ensure_helper_setup():
            GLib.idle_add(self._set_status_text, _("Helper setup failed"))
            return
        helper_path = self._helper_path()
        proc = None
        try:
            logger.info("Launching helper: %s --device %s --keycode %s",
                         helper_path, dev_path, linux_kc)
            proc = subprocess.Popen(
                [helper_path, "--device", dev_path,
                 "--keycode", str(linux_kc)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            self._helper_proc = proc
            def read_stderr():
                for line in proc.stderr:
                    line = line.decode().strip()
                    if line:
                        logger.error(f"helper stderr: {line}")
            threading.Thread(target=read_stderr, daemon=True).start()
            for line in proc.stdout:
                if self._stop_event.is_set():
                    break
                try:
                    data = json.loads(line.decode().strip())
                    if data.get("key") == linux_kc:
                        if data.get("state") == "down":
                            if mode == "toggle":
                                self.active = not self.active
                            elif mode == "hold":
                                self.active = True
                            GLib.idle_add(self._update_status)
                        elif data.get("state") == "up" and mode == "hold":
                            self.active = False
                            GLib.idle_add(self._update_status)
                except (json.JSONDecodeError, KeyError):
                    continue
        except (OSError, ValueError) as e:
            logger.error(f"evdev helper error: {e}")
            GLib.idle_add(self._set_status_text, _("Helper error"))
        finally:
            if proc is not None:
                try:
                    proc.terminate()
                except OSError:
                    pass
                try:
                    proc.wait(timeout=2)
                except (OSError, subprocess.TimeoutExpired):
                    pass
            self._helper_proc = None
            self._close_device()

    def start(self, cps, trigger_key, mode, button):
        self.stop()
        self.running = True
        self._stop_event.clear()

        btn_map = {"left": pynput_mouse.Button.left,
                   "right": pynput_mouse.Button.right,
                   "middle": pynput_mouse.Button.middle}
        btn = btn_map.get(button, pynput_mouse.Button.left)
        interval = 1.0 / cps
        is_mouse_trigger = trigger_key.startswith("mouse_")

        if is_mouse_trigger:
            if not EVDEV_AVAILABLE:
                logger.error("evdev not available for mouse trigger monitoring")
                return
            mouse_kc_map = {
                "mouse_left": evdev.ecodes.BTN_LEFT,
                "mouse_right": evdev.ecodes.BTN_RIGHT,
                "mouse_middle": evdev.ecodes.BTN_MIDDLE,
                "mouse_x1": evdev.ecodes.BTN_SIDE,
                "mouse_x2": evdev.ecodes.BTN_EXTRA,
            }
            linux_kc = mouse_kc_map.get(trigger_key)
            if linux_kc is None:
                logger.error(f"Unknown mouse trigger key: {trigger_key}")
                return

            mouse_dev_path = _find_mouse_device()
            if mouse_dev_path is None:
                logger.error("No mouse evdev device found")
                GLib.idle_add(self._set_status_text, _("No mouse device"))
                return

            # On Wayland the compositor grabs evdev devices; use setuid helper.
            # On X11 try direct evdev first, fall back to helper on PermissionError.
            use_helper = bool(os.environ.get('WAYLAND_DISPLAY'))
            if not use_helper:
                try:
                    mouse_dev = evdev.InputDevice(mouse_dev_path)
                except PermissionError:
                    use_helper = True
                except OSError as e:
                    logger.error(f"Error opening mouse device: {e}")
                    GLib.idle_add(self._set_status_text, _("Mouse device error"))
                    return

            if use_helper:
                self.monitor_thread = threading.Thread(
                    target=self._start_helper_monitor,
                    args=(mouse_dev_path, linux_kc, mode), daemon=True
                )
                self.monitor_thread.start()
            else:
                def monitor_mouse(dev):
                    try:
                        import select
                        poll = select.poll()
                        poll.register(dev, select.POLLIN)
                        while not self._stop_event.is_set():
                            if not poll.poll(100):
                                continue
                            for event in dev.read():
                                if event.type == evdev.ecodes.EV_KEY:
                                    e = evdev.categorize(event)
                                    if e.scancode == linux_kc:
                                        if e.keystate == e.key_down:
                                            if mode == "toggle":
                                                self.active = not self.active
                                            elif mode == "hold":
                                                self.active = True
                                            GLib.idle_add(self._update_status)
                                        elif e.keystate == e.key_up and mode == "hold":
                                            self.active = False
                                            GLib.idle_add(self._update_status)
                    except OSError as e:
                        logger.error(f"evdev mouse error: {e}")
                    finally:
                        try:
                            dev.close()
                        except OSError:
                            pass

                self.monitor_thread = threading.Thread(target=monitor_mouse, args=(mouse_dev,), daemon=True)
                self.monitor_thread.start()
        else:
            if not EVDEV_AVAILABLE:
                logger.error("evdev not available for keyboard monitoring")
                return
            if trigger_key.startswith("kc:"):
                parts = trigger_key.split(":", 2)
                linux_kc = int(parts[1])
            else:
                x11_kc = self._resolve_keycode(trigger_key)
                if x11_kc is None:
                    logger.error(f"Could not resolve keycode for '{trigger_key}'")
                    return
                if _IS_WAYLAND:
                    linux_kc = x11_kc
                else:
                    from Xlib import display as xd
                    d = xd.Display()
                    try:
                        min_kc = d.display.info.min_keycode
                    finally:
                        d.close()
                    linux_kc = x11_kc - min_kc

            use_helper = bool(_IS_WAYLAND)
            if not use_helper:
                def monitor_direct(dev):
                    try:
                        import select
                        poll = select.poll()
                        poll.register(dev, select.POLLIN)
                        while not self._stop_event.is_set():
                            if not poll.poll(100):
                                continue
                            for event in dev.read():
                                if event.type == evdev.ecodes.EV_KEY:
                                    e = evdev.categorize(event)
                                    if e.scancode == linux_kc:
                                        if e.keystate == e.key_down:
                                            if mode == "toggle":
                                                self.active = not self.active
                                            elif mode == "hold":
                                                self.active = True
                                            GLib.idle_add(self._update_status)
                                        elif e.keystate == e.key_up and mode == "hold":
                                            self.active = False
                                            GLib.idle_add(self._update_status)
                    except OSError as e:
                        logger.error(f"evdev direct error: {e}")
                    finally:
                        self._close_device()

                dev = self._ensure_device()
                if dev is not None:
                    self.monitor_thread = threading.Thread(
                        target=monitor_direct, args=(dev,), daemon=True
                    )
                    self.monitor_thread.start()
                elif self._device_path is not None:
                    use_helper = True
                else:
                    logger.error("No keyboard device found")
                    GLib.idle_add(self._set_status_text, _("No keyboard device"))
                    return

            if use_helper:
                kb_path = _find_keyboard_device()
                if kb_path is None:
                    logger.error("No keyboard device for helper")
                    GLib.idle_add(self._set_status_text, _("No keyboard device"))
                    return
                self.monitor_thread = threading.Thread(
                    target=self._start_helper_monitor,
                    args=(kb_path, linux_kc, mode), daemon=True
                )
                self.monitor_thread.start()

        def click_loop():
            while not self._stop_event.is_set():
                if self.active:
                    self.mouse_ctrl.click(btn)
                self._stop_event.wait(interval)

        self.click_thread = threading.Thread(target=click_loop, daemon=True)
        self.click_thread.start()

    def stop(self):
        self.running = False
        self.active = False
        self._stop_event.set()
        if self._helper_proc is not None:
            try:
                self._helper_proc.terminate()
            except OSError:
                pass
            self._helper_proc = None
        if self.monitor_thread is not None:
            self.monitor_thread.join(timeout=2)
            self.monitor_thread = None
        if self.click_thread is not None:
            self.click_thread.join(timeout=2)
            self.click_thread = None
        self._close_device()
        GLib.idle_add(self._update_status)

    def _set_status_text(self, text):
        dot = app_state.get("macro_status_dot")
        label = app_state.get("macro_status_label")
        if dot and label:
            dot.get_style_context().remove_class("status-ok")
            dot.get_style_context().add_class("status-running")
            label.set_text(text)

    def _update_status(self):
        active = self.active
        dot = app_state.get("macro_status_dot")
        label = app_state.get("macro_status_label")
        if dot and label:
            if active:
                dot.get_style_context().remove_class("status-running")
                dot.get_style_context().add_class("status-ok")
                label.set_text(_("Macro running"))
            else:
                dot.get_style_context().remove_class("status-ok")
                dot.get_style_context().add_class("status-running")
                label.set_text(_("Macro stopped"))

    def start_toggle_listener(self, toggle_key, callback):
        self.stop_toggle_listener()
        if not toggle_key:
            return
        self._toggle_stop_event.clear()

        if toggle_key.startswith("kc:"):
            parts = toggle_key.split(":", 2)
            kc_part = parts[1]
            keycodes = [int(kc) for kc in kc_part.split(",")]

            def listen():
                if not EVDEV_AVAILABLE:
                    logger.error("evdev not available for toggle listener")
                    return
                dev_path = _find_keyboard_device()
                if dev_path is not None:
                    try:
                        dev = evdev.InputDevice(dev_path)
                    except PermissionError:
                        dev = None
                    except OSError:
                        dev = None
                    if dev is not None:
                        import select
                        poll = select.poll()
                        poll.register(dev, select.POLLIN)
                        if len(keycodes) == 1:
                            kc = keycodes[0]
                            while not self._toggle_stop_event.is_set():
                                if not poll.poll(100):
                                    continue
                                for event in dev.read():
                                    if event.type == evdev.ecodes.EV_KEY:
                                        e = evdev.categorize(event)
                                        if e.scancode == kc and e.keystate == e.key_down:
                                            GLib.idle_add(callback)
                        else:
                            pressed_set = set()
                            triggered = False
                            target = set(keycodes)
                            while not self._toggle_stop_event.is_set():
                                if not poll.poll(50):
                                    continue
                                for event in dev.read():
                                    if event.type == evdev.ecodes.EV_KEY:
                                        e = evdev.categorize(event)
                                        if e.scancode in keycodes:
                                            if e.keystate == e.key_down:
                                                pressed_set.add(e.scancode)
                                            elif e.keystate == e.key_up:
                                                pressed_set.discard(e.scancode)
                                                triggered = False
                                if pressed_set == target and not triggered:
                                    triggered = True
                                    GLib.idle_add(callback)
                        try:
                            dev.close()
                        except OSError:
                            pass
                else:
                    logger.error("No keyboard device for toggle listener")

            self._toggle_listener_thread = threading.Thread(target=listen, daemon=True)
            self._toggle_listener_thread.start()

        elif toggle_key.startswith("mouse_"):
            import pynput.mouse as pynput_mouse_global
            btn_map = {
                "mouse_left": pynput_mouse_global.Button.left,
                "mouse_right": pynput_mouse_global.Button.right,
                "mouse_middle": pynput_mouse_global.Button.middle,
                "mouse_x1": pynput_mouse_global.Button.button8,
                "mouse_x2": pynput_mouse_global.Button.button9,
            }
            mbtn = btn_map.get(toggle_key)
            if mbtn:
                def on_click(x, y, btn_pressed, pressed):
                    if btn_pressed == mbtn and pressed:
                        GLib.idle_add(callback)
                listener = pynput_mouse_global.Listener(on_click=on_click)
                listener.daemon = True
                listener.start()
                self._toggle_mouse_listener = listener

    def stop_toggle_listener(self):
        self._toggle_stop_event.set()
        if self._toggle_listener_thread is not None:
            self._toggle_listener_thread.join(timeout=2)
            self._toggle_listener_thread = None
        if hasattr(self, '_toggle_mouse_listener') and self._toggle_mouse_listener is not None:
            try:
                self._toggle_mouse_listener.stop()
            except Exception:  # noqa: BLE001, S110 - pynput may raise unpredictable X11 errors
                pass
            self._toggle_mouse_listener = None
