"""Settings UI."""

import gi

gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
import logging

from gi.repository import Gdk, GLib, Gtk

logger = logging.getLogger(__name__)


from ...core.profiles import save_active_profile
from ...core.rivalcfg import run_rivalcfg
from ...core.settings import DEFAULT_SETTINGS, save_settings
from ...desktop.hyprland import (
    _hyprctl_bind_keybind,
    _hyprctl_set_follow_mouse,
    _hyprctl_sync_mouse_to_rivalcfg,
    _hyprctl_unbind_keybind,
)
from ...env import HYPRLAND_AVAILABLE
from ...i18n import _, _set_language
from ...state import app_state
from ..status import set_status
from ..style import update_accent_color


def create_settings_page():
    """Create Settings page."""
    page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
    page.set_margin_top(24)
    page.set_margin_bottom(24)
    page.set_margin_start(24)
    page.set_margin_end(24)

    title = Gtk.Label(label=_("Settings"))
    title.get_style_context().add_class("page-title")
    title.set_halign(Gtk.Align.START)
    page.pack_start(title, False, False, 0)

    # --- BEHAVIOR CARD ---
    behavior_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
    behavior_card.get_style_context().add_class("card")
    page.pack_start(behavior_card, False, False, 0)

    behavior_title = Gtk.Label(label=_("BEHAVIOR"))
    behavior_title.get_style_context().add_class("card-title")
    behavior_title.set_halign(Gtk.Align.START)
    behavior_card.pack_start(behavior_title, False, False, 0)

    # Startup Minimize
    sm_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
    sm_row.get_style_context().add_class("setting-row")

    sm_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
    sm_text.set_hexpand(True)
    sm_label = Gtk.Label(label=_("Startup Minimize"))
    sm_label.get_style_context().add_class("setting-label")
    sm_label.set_halign(Gtk.Align.START)
    sm_desc = Gtk.Label(label=_("Launch minimized to system tray"))
    sm_desc.get_style_context().add_class("setting-desc")
    sm_desc.set_halign(Gtk.Align.START)
    sm_text.pack_start(sm_label, False, False, 0)
    sm_text.pack_start(sm_desc, False, False, 0)
    sm_row.pack_start(sm_text, True, True, 0)

    sm_switch = Gtk.Switch()
    sm_switch.set_active(app_state["settings"]["startup_minimize"])
    sm_row.pack_start(sm_switch, False, False, 0)

    def on_startup_minimize(s, *a):
        val = sm_switch.get_active()
        app_state["settings"]["startup_minimize"] = val
        logger.info("Settings: startup_minimize = %s", val)
        save_settings()
    sm_switch.connect("notify::active", on_startup_minimize)
    behavior_card.pack_start(sm_row, False, False, 0)

    # Auto-Apply on Change
    aa_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
    aa_row.get_style_context().add_class("setting-row")

    aa_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
    aa_text.set_hexpand(True)
    aa_label = Gtk.Label(label=_("Auto-Apply on Change"))
    aa_label.get_style_context().add_class("setting-label")
    aa_label.set_halign(Gtk.Align.START)
    aa_desc = Gtk.Label(label=_("Apply settings immediately when changed"))
    aa_desc.get_style_context().add_class("setting-desc")
    aa_desc.set_halign(Gtk.Align.START)
    aa_text.pack_start(aa_label, False, False, 0)
    aa_text.pack_start(aa_desc, False, False, 0)
    aa_row.pack_start(aa_text, True, True, 0)

    aa_switch = Gtk.Switch()
    aa_switch.set_active(app_state["settings"]["auto_apply"])
    aa_row.pack_start(aa_switch, False, False, 0)

    def on_auto_apply(s, *a):
        val = aa_switch.get_active()
        app_state["settings"]["auto_apply"] = val
        logger.info("Settings: auto_apply = %s", val)
        save_settings()
    aa_switch.connect("notify::active", on_auto_apply)
    behavior_card.pack_start(aa_row, False, False, 0)

    # --- LANGUAGE CARD ---
    language_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
    language_card.get_style_context().add_class("card")
    page.pack_start(language_card, False, False, 0)

    language_title = Gtk.Label(label=_("LANGUAGE"))
    language_title.get_style_context().add_class("card-title")
    language_title.set_halign(Gtk.Align.START)
    language_card.pack_start(language_title, False, False, 0)

    lang_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
    lang_row.get_style_context().add_class("setting-row")

    lang_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
    lang_text.set_hexpand(True)
    lang_label = Gtk.Label(label=_("Language"))
    lang_label.get_style_context().add_class("setting-label")
    lang_label.set_halign(Gtk.Align.START)
    lang_desc = Gtk.Label(label=_("Select application display language"))
    lang_desc.get_style_context().add_class("setting-desc")
    lang_desc.set_halign(Gtk.Align.START)
    lang_text.pack_start(lang_label, False, False, 0)
    lang_text.pack_start(lang_desc, False, False, 0)
    lang_row.pack_start(lang_text, True, True, 0)

    lang_combo = Gtk.ComboBoxText()
    languages = [
        ("en", "🇺🇲 English"),
        ("de", "🇩🇪 Deutsch"),
        ("es", "🇪🇸 Español"),
        ("fr", "🇫🇷 Français"),
        ("it", "🇮🇹 Italiano"),
        ("pl", "🇵🇱 Polski"),
        ("pt_BR", "🇧🇷 Português (Brasil)"),
        ("ru", "🇷🇺 Русский"),
        ("tr", "🇹🇷 Türkçe"),
        ("zh_CN", "🇨🇳 简体中文"),
    ]
    current_lang = app_state["settings"].get("language", "en")
    for code, name in languages:
        lang_combo.append_text(name)
        if code == current_lang:
            lang_combo.set_active(languages.index((code, name)))
    if lang_combo.get_active() == -1:
        lang_combo.set_active(0)
    lang_row.pack_start(lang_combo, False, False, 0)

    def on_lang_changed(combo):
        selected_idx = combo.get_active()
        lang_code = languages[selected_idx][0]
        app_state["settings"]["language"] = lang_code
        logger.info("Settings: language = %s", lang_code)
        save_settings()
        _set_language(lang_code)
        from ..window import rebuild_ui  # local import: avoids a cycle
        rebuild_ui()

    lang_combo.connect("changed", on_lang_changed)
    language_card.pack_start(lang_row, False, False, 0)

    # --- APPEARANCE CARD ---
    appearance_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
    appearance_card.get_style_context().add_class("card")
    page.pack_start(appearance_card, False, False, 0)

    appearance_title = Gtk.Label(label=_("APPEARANCE"))
    appearance_title.get_style_context().add_class("card-title")
    appearance_title.set_halign(Gtk.Align.START)
    appearance_card.pack_start(appearance_title, False, False, 0)

    # Accent Color
    ac_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
    ac_row.get_style_context().add_class("setting-row")

    ac_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
    ac_text.set_hexpand(True)
    ac_label = Gtk.Label(label=_("Accent Color"))
    ac_label.get_style_context().add_class("setting-label")
    ac_label.set_halign(Gtk.Align.START)
    ac_desc = Gtk.Label(label=_("UI highlight and button color"))
    ac_desc.get_style_context().add_class("setting-desc")
    ac_desc.set_halign(Gtk.Align.START)
    ac_text.pack_start(ac_label, False, False, 0)
    ac_text.pack_start(ac_desc, False, False, 0)
    ac_row.pack_start(ac_text, True, True, 0)

    current_accent = app_state["settings"]["accent_color"]
    rgba = Gdk.RGBA()
    rgba.parse(current_accent)

    ac_color_btn = Gtk.ColorButton()
    ac_color_btn.set_rgba(rgba)
    ac_color_btn.set_size_request(50, 30)
    ac_row.pack_start(ac_color_btn, False, False, 0)

    ac_preview = Gtk.DrawingArea()
    ac_preview.set_size_request(60, 24)
    ac_preview.get_style_context().add_class("color-preview")
    ac_row.pack_start(ac_preview, False, False, 0)

    def on_accent_draw(widget, cr):
        w = widget.get_allocated_width()
        h = widget.get_allocated_height()
        r = int(current_accent[1:3], 16) / 255.0
        g = int(current_accent[3:5], 16) / 255.0
        b = int(current_accent[5:7], 16) / 255.0
        cr.set_source_rgb(r, g, b)
        cr.rectangle(0, 0, w, h)
        cr.fill()
        return False

    ac_preview.connect("draw", on_accent_draw)

    def on_accent_color_set(button):
        nonlocal current_accent
        col = button.get_rgba()
        current_accent = f"#{int(col.red * 255):02x}{int(col.green * 255):02x}{int(col.blue * 255):02x}"
        app_state["settings"]["accent_color"] = current_accent
        logger.info("Settings: accent_color = %s", current_accent)
        ac_preview.queue_draw()
        update_accent_color(current_accent)
        save_settings()

    ac_color_btn.connect("color-set", on_accent_color_set)
    appearance_card.pack_start(ac_row, False, False, 0)

    # Reset to Default button
    reset_accent_btn = Gtk.Button(label=_("Reset to Default"))
    reset_accent_btn.get_style_context().add_class("reset-btn")
    reset_accent_btn.set_halign(Gtk.Align.START)
    reset_accent_btn.set_margin_top(8)

    def on_reset_accent(btn):
        nonlocal current_accent
        current_accent = DEFAULT_SETTINGS["accent_color"]
        app_state["settings"]["accent_color"] = current_accent
        logger.info("Settings: accent_color reset to default")
        rgba = Gdk.RGBA()
        rgba.parse(current_accent)
        ac_color_btn.set_rgba(rgba)
        ac_preview.queue_draw()
        update_accent_color(current_accent)
        save_settings()

    reset_accent_btn.connect("clicked", on_reset_accent)
    appearance_card.pack_start(reset_accent_btn, False, False, 0)

    # --- HYPRLAND CARD (only visible on Hyprland) ---
    if HYPRLAND_AVAILABLE:
        hyprland_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        hyprland_card.get_style_context().add_class("card")
        page.pack_start(hyprland_card, False, False, 0)

        hyprland_title = Gtk.Label(label=_("HYPRLAND"))
        hyprland_title.get_style_context().add_class("card-title")
        hyprland_title.set_halign(Gtk.Align.START)
        hyprland_card.pack_start(hyprland_title, False, False, 0)

        # Mouse Sync
        sync_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        sync_row.get_style_context().add_class("setting-row")

        sync_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        sync_text.set_hexpand(True)
        sync_label = Gtk.Label(label=_("Sync Mouse DPI"))
        sync_label.get_style_context().add_class("setting-label")
        sync_label.set_halign(Gtk.Align.START)
        sync_desc = Gtk.Label(label=_("Sync rivalcfg DPI with Hyprland mouse settings"))
        sync_desc.get_style_context().add_class("setting-desc")
        sync_desc.set_halign(Gtk.Align.START)
        sync_text.pack_start(sync_label, False, False, 0)
        sync_text.pack_start(sync_desc, False, False, 0)
        sync_row.pack_start(sync_text, True, True, 0)

        sync_switch = Gtk.Switch()
        sync_switch.set_active(app_state["settings"].get("hyprland_mouse_sync", False))
        sync_row.pack_start(sync_switch, False, False, 0)
        hyprland_card.pack_start(sync_row, False, False, 0)

        def on_hyprland_sync_toggled(s, *a):
            val = sync_switch.get_active()
            app_state["settings"]["hyprland_mouse_sync"] = val
            logger.info("Settings: hyprland_mouse_sync = %s", val)
            save_settings()
            if val:
                dpi = app_state.get("dpi_values", [800])[0]
                _hyprctl_sync_mouse_to_rivalcfg(dpi)
        sync_switch.connect("notify::active", on_hyprland_sync_toggled)

        # Follow Mouse
        follow_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        follow_row.get_style_context().add_class("setting-row")

        follow_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        follow_text.set_hexpand(True)
        follow_label = Gtk.Label(label=_("Follow Mouse"))
        follow_label.get_style_context().add_class("setting-label")
        follow_label.set_halign(Gtk.Align.START)
        follow_desc = Gtk.Label(label=_("Enable Hyprland follow_mouse (cursor warping)"))
        follow_desc.get_style_context().add_class("setting-desc")
        follow_desc.set_halign(Gtk.Align.START)
        follow_text.pack_start(follow_label, False, False, 0)
        follow_text.pack_start(follow_desc, False, False, 0)
        follow_row.pack_start(follow_text, True, True, 0)

        follow_combo = Gtk.ComboBoxText()
        follow_options = [("0", _("Disabled")), ("1", _("Enabled")), ("2", _("On Release"))]
        for val, label in follow_options:
            follow_combo.append_text(label)
        current_follow = str(app_state["settings"].get("hyprland_follow_mouse", 1))
        for i, (v, _label) in enumerate(follow_options):
            if v == current_follow:
                follow_combo.set_active(i)
                break
        follow_row.pack_start(follow_combo, False, False, 0)
        hyprland_card.pack_start(follow_row, False, False, 0)

        def on_follow_mouse_changed(combo):
            idx = combo.get_active()
            if 0 <= idx < len(follow_options):
                val = int(follow_options[idx][0])
                app_state["settings"]["hyprland_follow_mouse"] = val
                logger.info("Settings: hyprland_follow_mouse = %s", val)
                save_settings()
                _hyprctl_set_follow_mouse(val)
        follow_combo.connect("changed", on_follow_mouse_changed)

        # Keybind for macro toggle
        bind_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        bind_row.get_style_context().add_class("setting-row")

        bind_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        bind_text.set_hexpand(True)
        bind_label = Gtk.Label(label=_("Macro Toggle Keybind"))
        bind_label.get_style_context().add_class("setting-label")
        bind_label.set_halign(Gtk.Align.START)
        bind_desc = Gtk.Label(label=_("Register macro toggle as Hyprland keybind"))
        bind_desc.get_style_context().add_class("setting-desc")
        bind_desc.set_halign(Gtk.Align.START)
        bind_text.pack_start(bind_label, False, False, 0)
        bind_text.pack_start(bind_desc, False, False, 0)
        bind_row.pack_start(bind_text, True, True, 0)

        bind_switch = Gtk.Switch()
        bind_switch.set_active(app_state["settings"].get("hyprland_macro_bind", False))
        bind_row.pack_start(bind_switch, False, False, 0)
        hyprland_card.pack_start(bind_row, False, False, 0)

        def on_hyprland_macro_bind_toggled(s, *a):
            val = bind_switch.get_active()
            app_state["settings"]["hyprland_macro_bind"] = val
            logger.info("Settings: hyprland_macro_bind = %s", val)
            save_settings()
            toggle_key = app_state["settings"].get("macro_toggle_key", "")
            if val and toggle_key:
                _hyprctl_bind_keybind(toggle_key, "pkill -SIGUSR1 rivalcfg-gui", "rivalcfg-gui macro toggle")
            elif not val and toggle_key:
                _hyprctl_unbind_keybind(toggle_key)
        bind_switch.connect("notify::active", on_hyprland_macro_bind_toggled)

        # Hyprland status
        status_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        status_row.set_margin_top(8)
        hypr_status_dot = Gtk.Label(label="●")
        hypr_status_dot.get_style_context().add_class("status-ok")
        hypr_status_label = Gtk.Label(label=_("Hyprland detected"))
        hypr_status_label.get_style_context().add_class("setting-desc")
        status_row.pack_start(hypr_status_dot, False, False, 0)
        status_row.pack_start(hypr_status_label, False, False, 0)
        hyprland_card.pack_start(status_row, False, False, 0)

    # --- DIAGNOSTICS CARD ---
    diagnostics_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
    diagnostics_card.get_style_context().add_class("card")
    page.pack_start(diagnostics_card, False, False, 0)

    diagnostics_title = Gtk.Label(label=_("Mouse Settings"))
    diagnostics_title.get_style_context().add_class("card-title")
    diagnostics_title.set_halign(Gtk.Align.START)
    diagnostics_card.pack_start(diagnostics_title, False, False, 0)

    diag_btn_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    diag_btn_box.set_halign(Gtk.Align.START)

    check_btn = Gtk.Button(label=_("CHECK MOUSE"))
    check_btn.get_style_context().add_class("apply-btn")

    def on_check_mouse(btn):
        def on_detect(success, msg):
            if success and "184c" in msg:
                GLib.idle_add(set_status, "ok", "✓ " + _("Mouse connected"))
            else:
                GLib.idle_add(set_status, "error", "✗ " + _("Mouse not found"))

        def on_list(success, msg):
            GLib.idle_add(app_state["devices_buffer"].set_text, msg if msg else _("No device found."))

        run_rivalcfg(["--print-debug"], on_detect)
        run_rivalcfg(["--list"], on_list)

    check_btn.connect("clicked", on_check_mouse)
    diag_btn_box.pack_start(check_btn, False, False, 0)

    fw_btn = Gtk.Button(label=_("FIRMWARE VERSION"))
    fw_btn.get_style_context().add_class("apply-btn")

    def on_firmware(btn):
        def cb(success, msg):
            if success:
                GLib.idle_add(set_status, "ok", "✓ " + _("Firmware: %s") % msg)
            else:
                GLib.idle_add(set_status, "error", "✗ " + _("Mouse not connected"))
        run_rivalcfg(["--firmware-version"], cb)

    fw_btn.connect("clicked", on_firmware)
    diag_btn_box.pack_start(fw_btn, False, False, 0)

    reset_btn = Gtk.Button(label=_("FACTORY RESET"))
    reset_btn.get_style_context().add_class("danger-btn")

    def on_factory_reset(btn):
        dialog = Gtk.MessageDialog(
            parent=app_state.get("window"),
            flags=Gtk.DialogFlags.MODAL,
            type=Gtk.MessageType.WARNING,
            buttons=Gtk.ButtonsType.OK_CANCEL,
            message_format=_("All settings will be restored to factory defaults. Are you sure?")
        )
        dialog.set_title(_("Factory Reset"))
        response = dialog.run()
        dialog.destroy()
        if response == Gtk.ResponseType.OK:
            logger.info("Factory reset executed")
            def cb(success, msg):
                if not success:
                    GLib.idle_add(set_status, "error", "✗ " + _("Mouse not connected"))
                    return
                orange = "ff6600"
                for key in ["z1_hex", "z2_hex", "z3_hex", "z4_hex"]:
                    app_state[key] = orange
                    if key in app_state.get("color_buttons", {}):
                        rgba = Gdk.RGBA()
                        rgba.parse(f"#{orange}")
                        app_state["color_buttons"][key].set_rgba(rgba)
                    if key in app_state.get("color_previews", {}):
                        app_state["color_previews"][key].queue_draw()
                z1 = app_state["z1_hex"]
                z2 = app_state["z2_hex"]
                z3 = app_state["z3_hex"]
                z4 = app_state["z4_hex"]
                def after_z1(success, msg):
                    if not success:
                        return
                    run_rivalcfg(["--strip-middle-color", z2], after_z2)
                def after_z2(success, msg):
                    if not success:
                        return
                    run_rivalcfg(["--strip-bottom-color", z3], after_z3)
                def after_z3(success, msg):
                    if not success:
                        return
                    run_rivalcfg(["--logo-color", z4], after_z4)
                def after_z4(success, msg):
                    if not success:
                        return
                    run_rivalcfg(["--light-effect", "steady"])
                run_rivalcfg(["--strip-top-color", z1], after_z1)
                save_active_profile()
            run_rivalcfg(["--reset"], cb)

    reset_btn.connect("clicked", on_factory_reset)
    diag_btn_box.pack_start(reset_btn, False, False, 0)

    diagnostics_card.pack_start(diag_btn_box, False, False, 0)

    return page
