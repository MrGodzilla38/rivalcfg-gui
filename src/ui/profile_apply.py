"""Profile apply UI."""

import gi

gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
from gi.repository import Gdk

from ..core.profiles import save_active_profile
from ..core.rivalcfg import run_rivalcfg
from ..desktop.hyprland import _hyprctl_sync_mouse_to_rivalcfg
from ..env import HYPRLAND_AVAILABLE
from ..i18n import _
from ..state import app_state


def apply_profile_to_ui(profile):
    app_state["_loading_profile"] = True

    if "dpi_values" in profile:
        app_state["dpi_values"] = list(profile["dpi_values"])
        if "_rebuild_dpi_ui" in app_state:
            app_state["_rebuild_dpi_ui"]()

    if "polling_hz" in profile and "polling_radios" in app_state:
        for hz, rb in app_state["polling_radios"].items():
            rb.set_active(hz == profile["polling_hz"])

    for key in ["z1_hex", "z2_hex", "z3_hex", "z4_hex"]:
        if key in profile:
            app_state[key] = profile[key]
            if key in app_state.get("color_buttons", {}):
                rgba = Gdk.RGBA()
                rgba.parse(f"#{profile[key]}")
                app_state["color_buttons"][key].set_rgba(rgba)
            if key in app_state.get("color_previews", {}):
                app_state["color_previews"][key].queue_draw()

    if "selected_effect" in profile and "effect_radios" in app_state:
        for effect, rb in app_state["effect_radios"].items():
            rb.set_active(effect == profile["selected_effect"])

    if "button_mapping" in profile:
        app_state["button_mapping"].update(profile["button_mapping"])
        if "redraw_buttons" in app_state:
            app_state["redraw_buttons"]()

    if "macro_enabled" in profile:
        app_state["settings"]["macro_cps"] = profile.get("macro_cps", 10)
        app_state["settings"]["macro_trigger_key"] = profile.get("macro_trigger_key", "f6")
        app_state["settings"]["macro_toggle_key"] = profile.get("macro_toggle_key", "")
        app_state["settings"]["macro_mode"] = profile.get("macro_mode", "toggle")
        app_state["settings"]["macro_button"] = profile.get("macro_button", "left")
        sp = app_state.get("macro_cps_spin")
        if sp:
            sp.set_value(profile.get("macro_cps", 10))
        kd = app_state.get("macro_key_display")
        if kd:
            val = profile.get("macro_trigger_key", "f6")
            if val.startswith("kc:"):
                parts = val.split(":", 2)
                key_name = parts[2] if len(parts) > 2 else ""
                kd.set_text(key_name.upper() if key_name else f"Key {parts[1]}")
            else:
                kd.set_text(val.upper())
        td = app_state.get("macro_toggle_display")
        if td:
            toggle_val = profile.get("macro_toggle_key", "")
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
            if toggle_val.startswith("kc:"):
                parts = toggle_val.split(":", 2)
                name_part = parts[2] if len(parts) > 2 else ""
                if "+" in name_part:
                    names = name_part.split("+")
                    display = " + ".join(display_names.get(n, n.upper()) for n in names)
                elif name_part:
                    display = display_names.get(name_part, name_part.upper())
                else:
                    display = f"Key {parts[1]}"
                td.set_text(_("Shortcut: ") + display)
            elif toggle_val.startswith("mouse_"):
                td.set_text(_("Shortcut: Mouse ") + toggle_val.replace("mouse_", "").title())
            elif toggle_val:
                td.set_text(_("Shortcut: ") + toggle_val.upper())
            else:
                td.set_text(_("Shortcut: Not set"))
        engine = app_state.get("macro_engine")
        toggle_cb = app_state.get("on_toggle_macro")
        if engine and toggle_cb:
            engine.stop_toggle_listener()
            toggle_key = app_state["settings"].get("macro_toggle_key", "")
            if toggle_key:
                engine.start_toggle_listener(toggle_key, toggle_cb)
        mc = app_state.get("macro_mode_combo")
        if mc:
            mc.set_active(0 if profile.get("macro_mode", "toggle") == "toggle" else 1)
        bc = app_state.get("macro_btn_combo")
        if bc:
            bvals = ["left", "right", "middle"]
            bv = profile.get("macro_button", "left")
            bc.set_active(bvals.index(bv) if bv in bvals else 0)

    app_state["_loading_profile"] = False


def apply_all_to_device():
    """Apply all current profile settings to the device with a single rivalcfg call."""
    save_active_profile()

    args = []

    dpi_vals = app_state.get("dpi_values")
    if dpi_vals:
        args.extend(["--sensitivity", ",".join(str(v) for v in dpi_vals)])

    polling_hz = app_state.get("polling_hz")
    if polling_hz:
        args.extend(["--polling-rate", str(polling_hz)])

    z1 = app_state.get("z1_hex")
    z2 = app_state.get("z2_hex")
    z3 = app_state.get("z3_hex")
    z4 = app_state.get("z4_hex")
    effect = app_state.get("selected_effect")
    if z1:
        args.extend(["--strip-top-color", z1])
    if z2:
        args.extend(["--strip-middle-color", z2])
    if z3:
        args.extend(["--strip-bottom-color", z3])
    if z4:
        args.extend(["--logo-color", z4])
    if effect:
        args.extend(["--light-effect", effect])

    mapping = app_state.get("button_mapping")
    if mapping:
        btn_arg = (
            f"buttons(button1={mapping['button1']}; button2={mapping['button2']}; "
            f"button3={mapping['button3']}; button4={mapping['button4']}; "
            f"button5={mapping['button5']}; button6={mapping['button6']}; "
            f"scrollup={mapping['scrollup']}; scrolldown={mapping['scrolldown']}; "
            f"layout=qwerty)"
        )
        args.extend(["--buttons", btn_arg])

    if args:
        run_rivalcfg(args)
        if app_state["settings"].get("hyprland_mouse_sync") and HYPRLAND_AVAILABLE:
            dpi_vals = app_state.get("dpi_values")
            if dpi_vals:
                _hyprctl_sync_mouse_to_rivalcfg(dpi_vals[0])
