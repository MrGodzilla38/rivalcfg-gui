"""Buttons UI."""

import gi

gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
import os

from gi.repository import Gdk, GdkPixbuf, Gtk

from ...core.profiles import save_active_profile
from ...core.rivalcfg import run_rivalcfg
from ...i18n import _
from ...paths import SCRIPT_DIR
from ...state import app_state
from .macro import build_macro_section


def create_buttons_page():
    """Create Button Mapping page."""
    page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
    page.set_margin_top(24)
    page.set_margin_bottom(24)
    page.set_margin_start(24)
    page.set_margin_end(24)

    title = Gtk.Label(label=_("Button Mapping"))
    title.get_style_context().add_class("page-title")
    title.set_halign(Gtk.Align.START)
    page.pack_start(title, False, False, 0)

    button_options = [
        ("button1", _("Button 1")),
        ("button2", _("Button 2")),
        ("button3", _("Button 3")),
        ("button4", _("Button 4")),
        ("button5", _("Button 5")),
        ("button6", _("Button 6")),
        ("dpi", _("DPI Cycle")),
        ("scrollup", _("Scroll Up")),
        ("scrolldown", _("Scroll Down")),
        ("disable", _("Disable")),
    ]

    defaults = {
        "button1": "button1",
        "button2": "button2",
        "button3": "button3",
        "button4": "button4",
        "button5": "button5",
        "button6": "dpi",
        "scrollup": "scrollup",
        "scrolldown": "scrolldown",
    }

    app_state["button_mapping"] = dict(defaults)

    card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    card.get_style_context().add_class("card")
    page.pack_start(card, True, True, 0)

    img_path = os.path.join(SCRIPT_DIR, "assets", "rival3.png")

    overlay = Gtk.Overlay()
    overlay.set_hexpand(True)
    overlay.set_vexpand(True)

    if os.path.exists(img_path):
        pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(img_path, 400, 400, True)
        image_widget = Gtk.Image.new_from_pixbuf(pixbuf)
        image_widget.set_halign(Gtk.Align.CENTER)
        image_widget.set_valign(Gtk.Align.CENTER)
        overlay.add(image_widget)
    else:
        fallback = Gtk.Label(label=_("rival3.png not found."))
        overlay.add(fallback)

    lines_area = Gtk.DrawingArea()
    lines_area.set_hexpand(True)
    lines_area.set_vexpand(True)
    lines_area.set_halign(Gtk.Align.FILL)
    lines_area.set_valign(Gtk.Align.FILL)
    lines_area.set_app_paintable(True)

    box_hit_areas = {}

    def draw_lines(widget, cr):
        w = widget.get_allocated_width()
        h = widget.get_allocated_height()

        cr.set_source_rgba(0, 0, 0, 0)
        cr.paint()

        img_w = 400
        img_h = 400
        img_x = (w - img_w) / 2
        img_y = (h - img_h) / 2

        btn_positions = {
            "button1": (img_x + 156, img_y + 125),
            "button2": (img_x + 244, img_y + 125),
            "button3": (img_x + 200, img_y + 123),
            "button4": (img_x + 144, img_y + 231),
            "button5": (img_x + 144, img_y + 194),
            "button6": (img_x + 200, img_y + 175),
            "scrollup": (img_x + 200, img_y + 113),
            "scrolldown": (img_x + 200, img_y + 138),
        }

        btn_display_names = {
            "button1": _("Left Click"),
            "button2": _("Right Click"),
            "button3": _("Middle"),
            "button4": _("Back"),
            "button5": _("Forward"),
            "button6": _("DPI"),
            "scrollup": _("Scroll Up"),
            "scrolldown": _("Scroll Down"),
        }

        lw = 130
        lh = 24

        # Middle - mouse'un tam üst ortasında
        lx_middle = img_x + 200 - lw // 2
        ly_middle = img_y - 10

        # Scroll Up - Middle'nin solunda, hafif aşağıda
        lx_scrollup = lx_middle - 150
        ly_scrollup = ly_middle + 38

        # Scroll Down - Middle'nin sağında, hafif aşağıda
        lx_scrolldown = lx_middle + 150
        ly_scrolldown = ly_middle + 70

        # Her kutunun x pozisyonu
        label_xs = {
            "button3": lx_middle,
            "scrollup": lx_scrollup,
            "scrolldown": lx_scrolldown,
            "button1": img_x - lw,
            "button5": img_x - lw,
            "button4": img_x - lw,
            "button2": img_x + img_w,
            "button6": img_x + img_w,
        }

        label_ys = {
            "button3": ly_middle,
            "scrollup": ly_scrollup,
            "scrolldown": ly_scrolldown,
            "button1": img_y + 100,
            "button5": img_y + 165,
            "button4": img_y + 225,
            "button6": img_y + 165,
            "button2": img_y + 100,
        }

        box_hit_areas.clear()

        # Çizgi hedef kenarları
        line_targets = {
            "button3": "bottom",
            "scrollup": "bottom",
            "scrolldown": "bottom",
            "button1": "right",
            "button5": "right",
            "button4": "right",
            "button2": "left",
            "button6": "left",
        }

        for btn_name, (bx, by) in btn_positions.items():
            assigned = app_state["button_mapping"].get(btn_name, btn_name)
            display_name = btn_display_names[btn_name]
            label_text = f"{display_name}: {assigned}"
            ly = label_ys[btn_name]
            cx = label_xs[btn_name]

            box_hit_areas[btn_name] = (cx, ly, lw, lh)

            # Çizgi hedef noktasını hesapla
            target = line_targets.get(btn_name, "left")
            if target == "bottom":
                tx, ty = cx + lw / 2, ly + lh
            elif target == "right":
                tx, ty = cx + lw, ly + lh / 2
            else:  # left
                tx, ty = cx, ly + lh / 2

            cr.set_source_rgba(0.4, 0.6, 1.0, 0.7)
            cr.set_line_width(1.2)
            cr.move_to(bx, by)
            cr.line_to(tx, ty)
            cr.stroke()

            #cr.set_source_rgb(0.4, 0.6, 1.0)
            #cr.arc(bx, by, 4, 0, 2 * math.pi)
            #cr.fill()

            cr.set_source_rgba(0.08, 0.14, 0.26, 0.95)
            cr.rectangle(cx, ly, lw, lh)
            cr.fill()
            cr.set_source_rgb(0.25, 0.40, 0.70)
            cr.set_line_width(1)
            cr.rectangle(cx, ly, lw, lh)
            cr.stroke()

            cr.set_source_rgb(1, 1, 1)
            cr.select_font_face("monospace", 0, 0)
            cr.set_font_size(9)
            te = cr.text_extents(label_text)
            cr.move_to(cx + (lw - te[2]) / 2, ly + lh / 2 + te[3] / 2)
            cr.show_text(label_text)

        return False

    lines_area.connect("draw", draw_lines)

    popover = Gtk.Popover.new(lines_area)
    popover.set_modal(True)

    popover_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
    popover_box.set_margin_start(6)
    popover_box.set_margin_end(6)
    popover_box.set_margin_top(6)
    popover_box.set_margin_bottom(6)

    current_popover_btn = [None]

    def apply_assignment(btn_name, value):
        app_state["button_mapping"][btn_name] = value
        app_state["redraw_buttons"]()
        popover.popdown()
        if app_state["settings"].get("auto_apply"):
            m = app_state["button_mapping"]
            arg = (
                f"buttons(button1={m['button1']}; button2={m['button2']}; "
                f"button3={m['button3']}; button4={m['button4']}; "
                f"button5={m['button5']}; button6={m['button6']}; "
                f"scrollup={m['scrollup']}; scrolldown={m['scrolldown']}; "
                f"layout=qwerty)"
            )
            run_rivalcfg(["--buttons", arg])

    for opt_val, opt_label in button_options:
        btn = Gtk.Button(label=opt_label)
        btn.set_halign(Gtk.Align.FILL)
        btn.connect("clicked", lambda w, o=opt_val: apply_assignment(current_popover_btn[0], o) if current_popover_btn[0] else None)
        popover_box.pack_start(btn, False, False, 0)

    popover.add(popover_box)
    popover_box.show_all()
    popover.hide()

    def on_button_press(widget, event):
        x, y = event.x, event.y
        for btn_name, (bx, by, bw, bh) in box_hit_areas.items():
            if bx <= x <= bx + bw and by <= y <= by + bh:
                current_popover_btn[0] = btn_name
                rect = Gdk.Rectangle()
                rect.x = int(bx)
                rect.y = int(by)
                rect.width = int(bw)
                rect.height = int(bh)
                popover.set_pointing_to(rect)
                popover.set_position(Gtk.PositionType.LEFT)
                popover.popup()
                return True
        return False

    lines_area.connect("button-press-event", on_button_press)
    lines_area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)

    overlay.connect("button-press-event", lambda w, e: popover.popdown() if popover.is_visible() else False)
    overlay.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)

    win = app_state["window"]
    win.connect("button-press-event", lambda w, e: popover.popdown() if popover.is_visible() else False)

    overlay.add_overlay(lines_area)
    app_state["redraw_buttons"] = lambda: lines_area.queue_draw()

    card.pack_start(overlay, True, True, 0)

    build_macro_section(card)

    btn_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
    btn_row.set_halign(Gtk.Align.START)
    btn_row.set_margin_top(12)
    btn_row.set_margin_start(12)
    btn_row.set_margin_bottom(12)

    apply_btn = Gtk.Button(label=_("APPLY"))
    apply_btn.get_style_context().add_class("apply-btn")

    def on_apply_buttons(btn):
        save_active_profile()
        m = app_state["button_mapping"]
        arg = (
            f"buttons(button1={m['button1']}; button2={m['button2']}; "
            f"button3={m['button3']}; button4={m['button4']}; "
            f"button5={m['button5']}; button6={m['button6']}; "
            f"scrollup={m['scrollup']}; scrolldown={m['scrolldown']}; "
            f"layout=qwerty)"
        )
        run_rivalcfg(["--buttons", arg])

    apply_btn.connect("clicked", on_apply_buttons)
    btn_row.pack_start(apply_btn, False, False, 0)

    reset_btn = Gtk.Button(label=_("RESET"))
    reset_btn.get_style_context().add_class("reset-btn")

    def on_reset_buttons(btn):
        defaults = {
            "button1": "button1",
            "button2": "button2",
            "button3": "button3",
            "button4": "button4",
            "button5": "button5",
            "button6": "dpi",
            "scrollup": "scrollup",
            "scrolldown": "scrolldown",
        }
        app_state["button_mapping"].update(defaults)
        app_state["redraw_buttons"]()

    reset_btn.connect("clicked", on_reset_buttons)
    btn_row.pack_start(reset_btn, False, False, 0)

    card.pack_start(btn_row, False, False, 0)

    return page
