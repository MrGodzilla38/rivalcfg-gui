"""Dpi UI."""

import gi

gi.require_version('Gtk', '3.0')
import os

from gi.repository import GdkPixbuf, Gtk

from ...core.profiles import save_active_profile
from ...core.rivalcfg import run_rivalcfg
from ...desktop.hyprland import _hyprctl_sync_mouse_to_rivalcfg
from ...env import HYPRLAND_AVAILABLE
from ...i18n import _
from ...paths import SCRIPT_DIR
from ...state import app_state


def create_dpi_page():
    """Create DPI settings page."""
    page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
    page.set_margin_top(24)
    page.set_margin_bottom(24)
    page.set_margin_start(24)
    page.set_margin_end(24)

    title = Gtk.Label(label=_("DPI Settings"))
    title.get_style_context().add_class("page-title")
    title.set_halign(Gtk.Align.START)
    page.pack_start(title, False, False, 0)

    card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    card.get_style_context().add_class("card")
    page.pack_start(card, True, True, 0)

    presets_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    card.pack_start(presets_box, False, False, 0)

    app_state["dpi_scales"] = []
    app_state["dpi_labels"] = []
    app_state["dpi_values"] = [800, 1600]

    assets_dir = os.path.join(SCRIPT_DIR, "assets")
    trash_pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(
        os.path.join(assets_dir, "trash.svg"), 16, 16, True
    )

    add_btn = Gtk.Button(label="+ " + _("Add DPI"))
    add_btn.set_halign(Gtk.Align.START)

    def on_add_dpi(btn):
        if len(app_state["dpi_values"]) >= 5:
            return
        app_state["dpi_values"].append(800)
        rebuild_dpi_ui()
        if not app_state.get("_loading_profile") and app_state["settings"].get("auto_apply"):
            vals = app_state["dpi_values"]
            run_rivalcfg(["--sensitivity", ",".join(str(v) for v in vals)])

    add_btn.connect("clicked", on_add_dpi)
    card.pack_start(add_btn, False, False, 0)

    def rebuild_dpi_ui():
        for child in presets_box.get_children():
            presets_box.remove(child)
        app_state["dpi_scales"] = []
        app_state["dpi_labels"] = []

        for i, val in enumerate(app_state["dpi_values"]):
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            row.set_margin_bottom(8)

            def on_delete_dpi(btn, idx=i):
                if len(app_state["dpi_values"]) <= 1:
                    return
                del app_state["dpi_values"][idx]
                rebuild_dpi_ui()
                if not app_state.get("_loading_profile") and app_state["settings"].get("auto_apply"):
                    vals = app_state["dpi_values"]
                    run_rivalcfg(["--sensitivity", ",".join(str(v) for v in vals)])

            trash_btn = Gtk.Button()
            trash_btn.set_image(Gtk.Image.new_from_pixbuf(trash_pixbuf))
            trash_btn.set_relief(Gtk.ReliefStyle.NONE)
            trash_btn.get_style_context().add_class("dpi-delete-btn")
            trash_btn.connect("clicked", on_delete_dpi)
            row.pack_start(trash_btn, False, False, 0)

            lbl = Gtk.Label(label=f"DPI {i + 1}")
            lbl.set_size_request(80, -1)
            lbl.set_halign(Gtk.Align.START)
            row.pack_start(lbl, False, False, 0)

            spin_btn = Gtk.SpinButton()
            spin_btn.set_range(200, 8500)
            spin_btn.set_increments(100, 100)
            spin_btn.set_digits(0)
            spin_btn.set_numeric(True)
            spin_btn.set_max_length(4)
            spin_btn.set_value(val)
            spin_btn.set_size_request(80, -1)
            spin_btn.set_halign(Gtk.Align.START)
            spin_btn.get_style_context().add_class("value-display")
            row.pack_start(spin_btn, False, False, 0)
            app_state["dpi_labels"].append(spin_btn)

            scale = Gtk.Scale(orientation=Gtk.Orientation.HORIZONTAL)
            scale.set_range(200, 8500)
            scale.set_increments(100, 100)
            scale.set_draw_value(False)
            scale.set_digits(0)
            scale.set_value(val)
            scale.set_hexpand(True)

            _updating = [False]

            def on_dpi_changed(sc, idx=i, sb=spin_btn, guard=_updating):
                if guard[0]:
                    return
                guard[0] = True
                v = int(sc.get_value())
                sb.set_value(v)
                guard[0] = False
                app_state["dpi_values"][idx] = v
                if not app_state.get("_loading_profile") and app_state["settings"].get("auto_apply"):
                    vals = app_state["dpi_values"]
                    arg = ",".join(str(val) for val in vals)
                    run_rivalcfg(["--sensitivity", arg])

            def on_spin_changed(sb, idx=i, sc=scale, guard=_updating):
                if guard[0]:
                    return
                guard[0] = True
                v = int(sb.get_value())
                sc.set_value(v)
                guard[0] = False
                app_state["dpi_values"][idx] = v
                if not app_state.get("_loading_profile") and app_state["settings"].get("auto_apply"):
                    vals = app_state["dpi_values"]
                    arg = ",".join(str(val) for val in vals)
                    run_rivalcfg(["--sensitivity", arg])

            scale.connect("value-changed", on_dpi_changed)
            spin_btn.connect("value-changed", on_spin_changed)
            row.pack_start(scale, True, True, 0)
            app_state["dpi_scales"].append(scale)

            presets_box.pack_start(row, False, False, 0)

        presets_box.show_all()
        add_btn.set_visible(len(app_state["dpi_values"]) < 5)

    app_state["_rebuild_dpi_ui"] = rebuild_dpi_ui
    rebuild_dpi_ui()

    btn_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
    btn_row.set_halign(Gtk.Align.START)

    apply_btn = Gtk.Button(label=_("APPLY"))
    apply_btn.get_style_context().add_class("apply-btn")

    def on_apply_dpi(btn):
        save_active_profile()
        vals = app_state["dpi_values"]
        arg = ",".join(str(v) for v in vals)
        run_rivalcfg(["--sensitivity", arg])
        if app_state["settings"].get("hyprland_mouse_sync") and HYPRLAND_AVAILABLE:
            _hyprctl_sync_mouse_to_rivalcfg(vals[0])

    apply_btn.connect("clicked", on_apply_dpi)
    btn_row.pack_start(apply_btn, False, False, 0)

    reset_btn = Gtk.Button(label=_("RESET"))
    reset_btn.get_style_context().add_class("reset-btn")

    def on_reset_dpi(btn):
        app_state["dpi_values"] = [800, 1600]
        rebuild_dpi_ui()

    reset_btn.connect("clicked", on_reset_dpi)
    btn_row.pack_start(reset_btn, False, False, 0)

    card.pack_start(btn_row, False, False, 0)

    return page
