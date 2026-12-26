"""Rgb UI."""

import gi

gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
from gi.repository import Gdk, Gtk

from ...core.profiles import save_active_profile
from ...core.rivalcfg import run_rivalcfg
from ...i18n import _
from ...state import app_state
from ..color import rgba_to_hex


def create_rgb_page():
    """Create RGB Lighting page."""
    page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
    page.set_margin_top(24)
    page.set_margin_bottom(24)
    page.set_margin_start(24)
    page.set_margin_end(24)

    title = Gtk.Label(label=_("RGB Lighting"))
    title.get_style_context().add_class("page-title")
    title.set_halign(Gtk.Align.START)
    page.pack_start(title, False, False, 0)

    card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
    card.get_style_context().add_class("card")
    page.pack_start(card, True, True, 0)

    colors_title = Gtk.Label(label=_("COLORS"))
    colors_title.get_style_context().add_class("card-title")
    colors_title.set_halign(Gtk.Align.START)
    card.pack_start(colors_title, False, False, 0)

    app_state["z1_hex"] = "ff6600"
    app_state["z2_hex"] = "ff6600"
    app_state["z3_hex"] = "ff6600"
    app_state["z4_hex"] = "ff6600"
    app_state["color_buttons"] = {}
    app_state["color_previews"] = {}

    def make_color_row(label_text, default_hex, key):
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        row.set_margin_top(4)

        lbl = Gtk.Label(label=label_text)
        lbl.set_size_request(100, -1)
        lbl.set_halign(Gtk.Align.START)
        row.pack_start(lbl, False, False, 0)

        rgba = Gdk.RGBA()
        rgba.parse(f"#{default_hex}")

        color_btn = Gtk.ColorButton()
        color_btn.set_rgba(rgba)
        color_btn.set_size_request(60, -1)
        row.pack_start(color_btn, False, False, 0)
        app_state["color_buttons"][key] = color_btn

        preview = Gtk.DrawingArea()
        preview.set_size_request(40, 24)
        preview.get_style_context().add_class("card")
        row.pack_start(preview, False, False, 0)
        app_state["color_previews"][key] = preview

        def on_draw(widget, cr):
            h = app_state[key]
            r = int(h[0:2], 16) / 255.0
            g = int(h[2:4], 16) / 255.0
            b = int(h[4:6], 16) / 255.0
            cr.set_source_rgb(r, g, b)
            cr.paint()
            return False

        preview.connect("draw", on_draw)

        def on_color_set(button):
            col = button.get_rgba()
            app_state[key] = rgba_to_hex(col)
            preview.queue_draw()
            if not app_state.get("_loading_profile") and app_state["settings"].get("auto_apply"):
                color_map = {
                    "z1_hex": "--strip-top-color",
                    "z2_hex": "--strip-middle-color",
                    "z3_hex": "--strip-bottom-color",
                    "z4_hex": "--logo-color",
                }
                if key in color_map:
                    run_rivalcfg([color_map[key], app_state[key]])

        color_btn.connect("color-set", on_color_set)
        return row

    card.pack_start(make_color_row(_("Z1 - Top Strip"), "ff6600", "z1_hex"), False, False, 0)
    card.pack_start(make_color_row(_("Z2 - Middle Strip"), "ff6600", "z2_hex"), False, False, 0)
    card.pack_start(make_color_row(_("Z3 - Bottom Strip"), "ff6600", "z3_hex"), False, False, 0)
    card.pack_start(make_color_row(_("Z4 - Logo"), "ff6600", "z4_hex"), False, False, 0)

    effect_title = Gtk.Label(label=_("EFFECT"))
    effect_title.get_style_context().add_class("card-title")
    effect_title.set_halign(Gtk.Align.START)
    effect_title.set_margin_top(12)
    card.pack_start(effect_title, False, False, 0)

    effects = [
        (_("Steady"), "steady"),
        (_("Breath"), "breath"),
        (_("Breath (Slow)"), "breath-slow"),
        (_("Breath (Fast)"), "breath-fast"),
        (_("Rainbow Shift"), "rainbow-shift"),
        (_("Rainbow Breath"), "rainbow-breath"),
        (_("Disco"), "disco"),
    ]
    app_state["selected_effect"] = "steady"
    app_state["effect_radios"] = {}
    eff_group = None

    eff_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)

    for name, value in effects:
        if eff_group is None:
            rb = Gtk.RadioButton(label=name)
            eff_group = rb
            rb.set_active(value == "steady")
        else:
            rb = Gtk.RadioButton(label=name, group=eff_group)
            rb.set_active(value == "steady")

        app_state["effect_radios"][value] = rb

        def on_effect_toggled(button, val=value):
            if button.get_active():
                app_state["selected_effect"] = val
                if not app_state.get("_loading_profile") and app_state["settings"].get("auto_apply"):
                    run_rivalcfg(["--light-effect", val])

        rb.connect("toggled", on_effect_toggled)
        eff_box.pack_start(rb, False, False, 0)

    card.pack_start(eff_box, False, False, 0)

    apply_btn = Gtk.Button(label=_("APPLY"))
    apply_btn.get_style_context().add_class("apply-btn")
    apply_btn.set_halign(Gtk.Align.START)
    apply_btn.set_margin_top(8)

    def on_apply_rgb(btn):
        save_active_profile()
        z1 = app_state["z1_hex"]
        z2 = app_state["z2_hex"]
        z3 = app_state["z3_hex"]
        z4 = app_state["z4_hex"]
        effect = app_state["selected_effect"]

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
            run_rivalcfg(["--light-effect", effect])

        run_rivalcfg(["--strip-top-color", z1], after_z1)

    apply_btn.connect("clicked", on_apply_rgb)
    card.pack_start(apply_btn, False, False, 0)

    return page
