"""Polling UI."""

import gi

gi.require_version('Gtk', '3.0')
from gi.repository import Gtk

from ...core.profiles import save_active_profile
from ...core.rivalcfg import run_rivalcfg
from ...i18n import _
from ...state import app_state


def create_polling_page():
    """Create Polling Rate page."""
    page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
    page.set_margin_top(24)
    page.set_margin_bottom(24)
    page.set_margin_start(24)
    page.set_margin_end(24)

    title = Gtk.Label(label=_("Polling Rate"))
    title.get_style_context().add_class("page-title")
    title.set_halign(Gtk.Align.START)
    page.pack_start(title, False, False, 0)

    card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
    card.get_style_context().add_class("card")
    page.pack_start(card, True, True, 0)

    rates = [125, 250, 500, 1000]
    app_state["polling_hz"] = 1000
    app_state["polling_radios"] = {}
    group = None

    radio_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)

    for hz in rates:
        if group is None:
            rb = Gtk.RadioButton(label=_("{} Hz").format(hz))
            group = rb
            rb.set_active(hz == 1000)
        else:
            rb = Gtk.RadioButton(label=_("{} Hz").format(hz), group=group)
            rb.set_active(hz == 1000)

        app_state["polling_radios"][hz] = rb

        def on_polling_toggled(button, val=hz):
            if button.get_active():
                app_state["polling_hz"] = val
                ms = 1000.0 / val
                app_state["polling_display"].set_text(_("{} Hz → {} ms").format(val, f"{ms:.1f}"))
                if not app_state.get("_loading_profile") and app_state["settings"].get("auto_apply"):
                    run_rivalcfg(["--polling-rate", str(val)])

        rb.connect("toggled", on_polling_toggled)
        radio_box.pack_start(rb, False, False, 0)

    card.pack_start(radio_box, False, False, 0)

    display = Gtk.Label(label=_("{} Hz → {} ms").format("1000", "1.0"))
    display.get_style_context().add_class("value-display")
    display.set_halign(Gtk.Align.START)
    card.pack_start(display, False, False, 0)
    app_state["polling_display"] = display

    apply_btn = Gtk.Button(label=_("APPLY"))
    apply_btn.get_style_context().add_class("apply-btn")
    apply_btn.set_halign(Gtk.Align.START)

    def on_apply_polling(btn):
        save_active_profile()
        run_rivalcfg(["--polling-rate", str(app_state["polling_hz"])])

    apply_btn.connect("clicked", on_apply_polling)
    card.pack_start(apply_btn, False, False, 0)

    return page
