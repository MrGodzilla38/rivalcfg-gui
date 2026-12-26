"""Macro UI."""

import gi

gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
from gi.repository import Gdk, Gtk

from ...core.settings import save_settings
from ...env import EVDEV_AVAILABLE, PYNPUT_AVAILABLE
from ...i18n import _
from ...input.keycodes import _x11_to_linux_keycode
from ...state import app_state


def build_macro_section(card):
    """Add the macro / auto clicker settings to the given card."""
    # --- MACRO SETTINGS ---
    macro_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
    macro_card.get_style_context().add_class("card")
    macro_card.set_margin_top(16)

    macro_title = Gtk.Label(label=_("MACRO / AUTO CLICKER"))
    macro_title.get_style_context().add_class("card-title")
    macro_title.set_halign(Gtk.Align.START)
    macro_card.pack_start(macro_title, False, False, 0)

    enable_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
    enable_row.get_style_context().add_class("setting-row")

    enable_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
    enable_text.set_hexpand(True)
    enable_label = Gtk.Label(label=_("Macro / Auto Clicker"))
    enable_label.get_style_context().add_class("setting-label")
    enable_label.set_halign(Gtk.Align.START)
    enable_desc = Gtk.Label(label=_("Enable auto-click macro"))
    enable_desc.get_style_context().add_class("setting-desc")
    enable_desc.set_halign(Gtk.Align.START)
    enable_text.pack_start(enable_label, False, False, 0)
    enable_text.pack_start(enable_desc, False, False, 0)
    enable_row.pack_start(enable_text, True, True, 0)

    current_toggle = app_state["settings"].get("macro_toggle_key", "")
    if current_toggle.startswith("kc:"):
        parts = current_toggle.split(":", 2)
        kc_part = parts[1]
        name_part = parts[2] if len(parts) > 2 else ""
        display_names = {
            "enter": "Enter", "space": "Space", "tab": "Tab",
            "backspace": "Backspace", "delete": "Delete",
            "shift": "Shift", "ctrl": "Ctrl", "alt": "Alt", "cmd": "Super",
            "up": "↑ Up", "down": "↓ Down", "left": "← Left", "right": "→ Right",
            "home": "Home", "end": "End", "page_up": "Pg Up", "page_down": "Pg Dn",
            "caps_lock": "Caps Lock", "num_lock": "Num Lock",
            "insert": "Insert", "menu": "Menu", "pause": "Pause",
            "print_screen": "PrtSc", "scroll_lock": "Scroll Lock",
        }
        if "+" in name_part:
            names = name_part.split("+")
            toggle_init = " + ".join(display_names.get(n, n.upper()) for n in names)
        elif name_part:
            toggle_init = display_names.get(name_part, name_part.upper())
        else:
            toggle_init = f"Key {kc_part}"
    elif current_toggle.startswith("mouse_"):
        toggle_init = current_toggle.replace("mouse_", "Mouse ").title()
    elif current_toggle:
        toggle_init = current_toggle.upper()
    else:
        toggle_init = _("Not set")
    toggle_display = Gtk.Label(label=_("Shortcut: ") + toggle_init)
    toggle_display.get_style_context().add_class("setting-label")
    toggle_display.set_margin_end(4)
    enable_row.pack_start(toggle_display, False, False, 0)

    toggle_set_btn = Gtk.Button(label=_("Set Key..."))
    toggle_set_btn.set_size_request(80, -1)
    enable_row.pack_start(toggle_set_btn, False, False, 0)

    macro_switch = Gtk.Switch()
    macro_switch.set_active(app_state["settings"].get("macro_enabled", False))
    enable_row.pack_start(macro_switch, False, False, 0)
    macro_card.pack_start(enable_row, False, False, 0)

    macro_settings_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    macro_settings_box.set_visible(app_state["settings"].get("macro_enabled", False))

    if not EVDEV_AVAILABLE:
        evdev_warn = Gtk.Label(label=_("evdev module not installed.\nInstall: python-evdev"))
        evdev_warn.get_style_context().add_class("setting-desc")
        evdev_warn.set_halign(Gtk.Align.START)
        evdev_warn.set_margin_bottom(8)
        macro_settings_box.pack_start(evdev_warn, False, False, 0)

    cps_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
    cps_row.get_style_context().add_class("setting-row")
    cps_label = Gtk.Label(label=_("Clicks per second:"))
    cps_label.set_halign(Gtk.Align.START)
    cps_label.set_size_request(150, -1)
    cps_adjustment = Gtk.Adjustment(
        value=app_state["settings"].get("macro_cps", 10), lower=1, upper=50, step_increment=1
    )
    cps_spin = Gtk.SpinButton(adjustment=cps_adjustment, climb_rate=1, digits=0)
    cps_spin.set_size_request(80, -1)
    cps_row.pack_start(cps_label, False, False, 0)
    cps_row.pack_end(cps_spin, False, False, 0)
    macro_settings_box.pack_start(cps_row, False, False, 0)

    current_trigger = app_state["settings"].get("macro_trigger_key", "f6")
    if current_trigger.startswith("kc:"):
        parts = current_trigger.split(":", 2)
        key_name = parts[2] if len(parts) > 2 else ""
        display_init = key_name.upper() if key_name else f"Key {parts[1]}"
    else:
        display_init = current_trigger.upper()
    key_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
    key_row.get_style_context().add_class("setting-row")
    key_label = Gtk.Label(label=_("Trigger key:"))
    key_label.set_halign(Gtk.Align.START)
    key_label.set_size_request(150, -1)
    key_display = Gtk.Label(label=display_init)
    key_display.set_halign(Gtk.Align.START)
    key_display.set_size_request(80, -1)
    key_display.get_style_context().add_class("setting-label")
    key_set_btn = Gtk.Button(label=_("Set Key..."))
    key_set_btn.set_size_request(90, -1)
    key_row.pack_start(key_label, False, False, 0)
    key_row.pack_end(key_set_btn, False, False, 0)
    key_row.pack_end(key_display, False, False, 0)
    macro_settings_box.pack_start(key_row, False, False, 0)

    mode_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
    mode_row.get_style_context().add_class("setting-row")
    mode_label = Gtk.Label(label=_("Mode:"))
    mode_label.set_halign(Gtk.Align.START)
    mode_label.set_size_request(150, -1)
    mode_combo = Gtk.ComboBoxText()
    mode_combo.append_text(_("Toggle (press once to start/stop)"))
    mode_combo.append_text(_("Hold (click while held)"))
    current_mode = app_state["settings"].get("macro_mode", "toggle")
    mode_combo.set_active(0 if current_mode == "toggle" else 1)
    mode_row.pack_start(mode_label, False, False, 0)
    mode_row.pack_end(mode_combo, False, False, 0)
    macro_settings_box.pack_start(mode_row, False, False, 0)

    btn_macro_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
    btn_macro_row.get_style_context().add_class("setting-row")
    btn_macro_label = Gtk.Label(label=_("Mouse button:"))
    btn_macro_label.set_halign(Gtk.Align.START)
    btn_macro_label.set_size_request(150, -1)
    btn_macro_combo = Gtk.ComboBoxText()
    btn_macro_combo.append_text(_("Left Click"))
    btn_macro_combo.append_text(_("Right Click"))
    btn_macro_combo.append_text(_("Middle Click"))
    current_btn = app_state["settings"].get("macro_button", "left")
    btn_values = ["left", "right", "middle"]
    btn_macro_combo.set_active(btn_values.index(current_btn) if current_btn in btn_values else 0)
    btn_macro_row.pack_start(btn_macro_label, False, False, 0)
    btn_macro_row.pack_end(btn_macro_combo, False, False, 0)
    macro_settings_box.pack_start(btn_macro_row, False, False, 0)

    status_macro_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
    status_macro_row.set_margin_top(8)
    macro_status_dot = Gtk.Label(label="●")
    macro_status_dot.get_style_context().add_class("status-running")
    macro_status_label = Gtk.Label(label=_("Macro stopped"))
    macro_status_label.get_style_context().add_class("setting-desc")
    status_macro_row.pack_start(macro_status_dot, False, False, 0)
    status_macro_row.pack_start(macro_status_label, False, False, 0)
    macro_settings_box.pack_start(status_macro_row, False, False, 0)

    app_state["macro_switch"] = macro_switch
    app_state["macro_toggle_display"] = toggle_display
    app_state["macro_toggle_set_btn"] = toggle_set_btn
    app_state["macro_cps_spin"] = cps_spin
    app_state["macro_key_display"] = key_display
    app_state["macro_mode_combo"] = mode_combo
    app_state["macro_btn_combo"] = btn_macro_combo
    app_state["macro_settings_box"] = macro_settings_box
    app_state["macro_status_dot"] = macro_status_dot
    app_state["macro_status_label"] = macro_status_label
    app_state["macro_card"] = macro_card

    macro_card.pack_start(macro_settings_box, False, False, 0)
    card.pack_start(macro_card, False, False, 0)

    def restart_macro():
        if app_state.get("_loading_profile"):
            return
        if not PYNPUT_AVAILABLE:
            macro_status_label.set_text(_("pynput not installed"))
            return
        engine = app_state.get("macro_engine")
        if engine:
            engine.stop()
        enabled = macro_switch.get_active()
        if enabled:
            cps = int(cps_spin.get_value())
            mode_idx = mode_combo.get_active()
            mode = "toggle" if mode_idx == 0 else "hold"
            btn_idx = btn_macro_combo.get_active()
            btn_val = btn_values[btn_idx] if 0 <= btn_idx < len(btn_values) else "left"
            key_val = app_state["settings"].get("macro_trigger_key", "f6")
            engine = app_state.get("macro_engine")
            if engine:
                engine.start(cps, key_val, mode, btn_val)

    app_state["restart_macro"] = restart_macro

    def on_macro_switch(s, *a):
        val = macro_switch.get_active()
        app_state["settings"]["macro_enabled"] = val
        macro_settings_box.set_visible(val)
        save_settings()
        restart_macro()

    macro_switch.connect("notify::active", on_macro_switch)

    def on_cps_changed(s):
        app_state["settings"]["macro_cps"] = int(s.get_value())
        save_settings()
        restart_macro()

    cps_spin.connect("value-changed", on_cps_changed)

    def on_mode_changed(combo):
        idx = combo.get_active()
        app_state["settings"]["macro_mode"] = "toggle" if idx == 0 else "hold"
        save_settings()
        restart_macro()

    mode_combo.connect("changed", on_mode_changed)

    def on_btn_macro_changed(combo):
        idx = combo.get_active()
        if 0 <= idx < len(btn_values):
            app_state["settings"]["macro_button"] = btn_values[idx]
            save_settings()
            restart_macro()

    btn_macro_combo.connect("changed", on_btn_macro_changed)

    def on_set_key(btn):
        if not PYNPUT_AVAILABLE:
            return
        dialog = Gtk.Dialog(
            title=_("Set Trigger Key"),
            parent=app_state["window"],
            flags=Gtk.DialogFlags.MODAL,
        )
        dialog.set_default_size(350, 150)
        box = dialog.get_content_area()
        box.set_margin_start(16)
        box.set_margin_end(16)
        box.set_margin_top(16)
        box.set_margin_bottom(16)
        lbl = Gtk.Label(label=_("Press any key or click a mouse button...\nESC to cancel"))
        lbl.set_halign(Gtk.Align.CENTER)
        box.pack_start(lbl, True, True, 0)
        dialog.show_all()

        captured = [None]
        key_normalize = {
            "return": "enter", "kp_enter": "enter",
            "shift_l": "shift", "shift_r": "shift",
            "control_l": "ctrl", "control_r": "ctrl",
            "alt_l": "alt", "alt_r": "alt",
            "super_l": "cmd", "super_r": "cmd",
        }

        def on_key(widget, event):
            keyval = event.keyval
            keyname = Gdk.keyval_name(keyval)
            hw_kc = event.hardware_keycode
            linux_kc = _x11_to_linux_keycode(hw_kc)
            if keyname:
                kn = keyname.lower()
                if kn == 'escape':
                    captured[0] = '__cancel__'
                else:
                    normalized = key_normalize.get(kn, kn)
                    captured[0] = f"kc:{linux_kc}:{normalized}"
            else:
                captured[0] = f"kc:{linux_kc}:key_{keyval}"
            dialog.response(1)
            return True

        dialog.connect("key-press-event", on_key)

        def on_mouse_btn(widget, event):
            btn = event.button
            btn_map = {1: "mouse_left", 2: "mouse_middle", 3: "mouse_right",
                       8: "mouse_x1", 9: "mouse_x2"}
            if btn in btn_map:
                captured[0] = btn_map[btn]
                dialog.response(1)
            return True

        dialog.connect("button-press-event", on_mouse_btn)

        dialog.run()
        dialog.destroy()

        if captured[0] and captured[0] != '__cancel__':
            key_val = captured[0]
            app_state["settings"]["macro_trigger_key"] = key_val
            display_names = {
                "enter": "Enter", "space": "Space", "tab": "Tab",
                "backspace": "Backspace", "delete": "Delete",
                "shift": "Shift", "ctrl": "Ctrl", "alt": "Alt", "cmd": "Super",
                "up": "↑ Up", "down": "↓ Down", "left": "← Left", "right": "→ Right",
                "home": "Home", "end": "End", "page_up": "Pg Up", "page_down": "Pg Dn",
                "caps_lock": "Caps Lock", "num_lock": "Num Lock",
                "insert": "Insert", "menu": "Menu", "pause": "Pause",
                "print_screen": "PrtSc", "scroll_lock": "Scroll Lock",
            }
            if key_val.startswith("kc:"):
                parts = key_val.split(":", 2)
                key_name = parts[2] if len(parts) > 2 else ""
                if key_name in display_names:
                    display = display_names[key_name]
                elif key_name:
                    display = key_name.upper()
                else:
                    display = f"Key {parts[1]}"
            elif key_val.startswith("mouse_"):
                btn_name = key_val.replace("mouse_", "").title()
                display = f"Mouse {btn_name}"
            elif key_val in display_names:
                display = display_names[key_val]
            else:
                display = key_val.upper()
            key_display.set_text(display)
            save_settings()
            restart_macro()

    key_set_btn.connect("clicked", on_set_key)

    def _toggle_display_text(key_val):
        display_names = {
            "enter": "Enter", "space": "Space", "tab": "Tab",
            "backspace": "Backspace", "delete": "Delete",
            "shift": "Shift", "ctrl": "Ctrl", "alt": "Alt", "cmd": "Super",
            "up": "↑ Up", "down": "↓ Down", "left": "← Left", "right": "→ Right",
            "home": "Home", "end": "End", "page_up": "Pg Up", "page_down": "Pg Dn",
            "caps_lock": "Caps Lock", "num_lock": "Num Lock",
            "insert": "Insert", "menu": "Menu", "pause": "Pause",
            "print_screen": "PrtSc", "scroll_lock": "Scroll Lock",
        }
        if key_val.startswith("kc:"):
            parts = key_val.split(":", 2)
            kc_part = parts[1]
            name_part = parts[2] if len(parts) > 2 else ""
            if "+" in name_part:
                names = name_part.split("+")
                display = []
                for n in names:
                    display.append(display_names.get(n, n.upper()))
                return " + ".join(display)
            elif "+" in kc_part:
                return _("Chord")
            if name_part in display_names:
                return display_names[name_part]
            elif name_part:
                return name_part.upper()
            else:
                return f"Key {parts[1]}"
        elif key_val.startswith("mouse_"):
            btn_name = key_val.replace("mouse_", "").title()
            return f"Mouse {btn_name}"
        elif key_val in display_names:
            return display_names[key_val]
        else:
            return key_val.upper()

    def on_set_toggle_key(btn):
        if not PYNPUT_AVAILABLE:
            return
        dialog = Gtk.Dialog(
            title=_("Set Macro Toggle Key"),
            parent=app_state["window"],
            flags=Gtk.DialogFlags.MODAL,
        )
        dialog.set_default_size(350, 180)
        box = dialog.get_content_area()
        box.set_margin_start(16)
        box.set_margin_end(16)
        box.set_margin_top(16)
        box.set_margin_bottom(16)
        lbl = Gtk.Label(
            label=_("Press key combination... (ENTER to confirm, ESC to cancel)")
        )
        lbl.set_halign(Gtk.Align.CENTER)
        box.pack_start(lbl, True, True, 0)

        combo_lbl = Gtk.Label(label=_("(press keys)"))
        combo_lbl.get_style_context().add_class("setting-label")
        combo_lbl.set_halign(Gtk.Align.CENTER)
        box.pack_start(combo_lbl, False, False, 0)
        dialog.show_all()

        captured = [None]
        pressed = {}
        display_names = {
            "enter": "Enter", "space": "Space", "tab": "Tab",
            "backspace": "Backspace", "delete": "Delete",
            "shift": "Shift", "ctrl": "Ctrl", "alt": "Alt", "cmd": "Super",
            "up": "↑ Up", "down": "↓ Down", "left": "← Left", "right": "→ Right",
            "home": "Home", "end": "End", "page_up": "Pg Up", "page_down": "Pg Dn",
            "caps_lock": "Caps Lock", "num_lock": "Num Lock",
            "insert": "Insert", "menu": "Menu", "pause": "Pause",
            "print_screen": "PrtSc", "scroll_lock": "Scroll Lock",
        }
        key_normalize = {
            "return": "enter", "kp_enter": "enter",
            "shift_l": "shift", "shift_r": "shift",
            "control_l": "ctrl", "control_r": "ctrl",
            "alt_l": "alt", "alt_r": "alt",
            "super_l": "cmd", "super_r": "cmd",
        }

        def update_combo_label():
            if pressed:
                names = [display_names.get(n, n.upper())
                         for kc, n in sorted(pressed.items())]
                combo_lbl.set_text(" + ".join(names))
            else:
                combo_lbl.set_text(_("(press keys)"))

        def on_key_press(widget, event):
            keyval = event.keyval
            keyname = Gdk.keyval_name(keyval)
            hw_kc = event.hardware_keycode
            linux_kc = _x11_to_linux_keycode(hw_kc)
            kn = keyname.lower() if keyname else ""
            if kn == 'escape':
                captured[0] = '__cancel__'
                dialog.response(1)
                return True
            if kn == 'return' or kn == 'kp_enter':
                if not pressed:
                    return True
                kcs = ",".join(str(k) for k in sorted(pressed.keys()))
                names = "+".join(pressed[k] for k in sorted(pressed.keys()))
                captured[0] = f"kc:{kcs}:{names}"
                dialog.response(1)
                return True
            if linux_kc is not None and linux_kc not in pressed:
                normalized = key_normalize.get(kn, kn)
                pressed[linux_kc] = normalized
                update_combo_label()
            return True

        def on_key_release(widget, event):
            return True

        dialog.connect("key-press-event", on_key_press)
        dialog.connect("key-release-event", on_key_release)

        def on_mouse_btn(widget, event):
            btn = event.button
            btn_map = {1: "mouse_left", 2: "mouse_middle", 3: "mouse_right",
                       8: "mouse_x1", 9: "mouse_x2"}
            if btn in btn_map:
                captured[0] = btn_map[btn]
                dialog.response(1)
            return True

        dialog.connect("button-press-event", on_mouse_btn)

        dialog.run()
        dialog.destroy()

        if captured[0] and captured[0] != '__cancel__':
            key_val = captured[0]
            app_state["settings"]["macro_toggle_key"] = key_val
            toggle_display.set_text(_("Shortcut: ") + _toggle_display_text(key_val))
            save_settings()

            engine = app_state.get("macro_engine")
            if engine:
                engine.stop_toggle_listener()
                engine.start_toggle_listener(key_val, on_toggle_macro)

    toggle_set_btn.connect("clicked", on_set_toggle_key)

    def on_toggle_macro():
        macro_switch.set_active(not macro_switch.get_active())
    app_state["on_toggle_macro"] = on_toggle_macro

    current_toggle = app_state["settings"].get("macro_toggle_key", "")
    if current_toggle:
        engine = app_state.get("macro_engine")
        if engine:
            engine.start_toggle_listener(current_toggle, on_toggle_macro)
