"""Profile selector UI."""

import gi

gi.require_version('Gtk', '3.0')
import logging
import os

from gi.repository import GdkPixbuf, Gtk

logger = logging.getLogger(__name__)


from ..core.profiles import (
    delete_profile_file,
    list_profiles,
    load_profile_data,
    rename_profile_file,
    save_profile,
)
from ..core.settings import save_settings
from ..i18n import _
from ..paths import SCRIPT_DIR
from ..state import app_state
from .profile_apply import apply_all_to_device, apply_profile_to_ui


def build_profile_selector(sidebar):
    """Add the profile dropdown to the sidebar."""
    def update_profile_selector_label(name):
        label = app_state.get("profile_label")
        if label:
            label.set_text(name)

    def close_profile_popover():
        popover = app_state.get("profile_popover")
        if popover:
            popover.popdown()

    def select_profile(name, close_popover=False):
        if app_state.get("_loading_profile"):
            return
        profile_data = load_profile_data(name)
        if profile_data:
            apply_profile_to_ui(profile_data)
        app_state["settings"]["active_profile"] = name
        save_settings()
        update_profile_selector_label(name)
        apply_all_to_device()
        logger.info("Profile activated: %s", name)
        if close_popover:
            close_profile_popover()

    def on_delete_profile_named(name):
        if not name:
            return
        close_profile_popover()
        profiles = list_profiles()
        if len(profiles) <= 1:
            dialog = Gtk.MessageDialog(
                parent=app_state["window"],
                flags=Gtk.DialogFlags.MODAL,
                type=Gtk.MessageType.INFO,
                buttons=Gtk.ButtonsType.OK,
                message_format=_("Cannot delete the last profile."),
            )
            dialog.run()
            dialog.destroy()
            return
        dialog = Gtk.MessageDialog(
            parent=app_state["window"],
            flags=Gtk.DialogFlags.MODAL,
            type=Gtk.MessageType.WARNING,
            buttons=Gtk.ButtonsType.OK_CANCEL,
            message_format=_('Delete profile "%s"?') % name,
        )
        dialog.set_title(_("Delete Profile"))
        response = dialog.run()
        dialog.destroy()
        if response != Gtk.ResponseType.OK:
            return
        was_active = app_state["settings"].get("active_profile") == name
        delete_profile_file(name)
        logger.info("Profile deleted: %s", name)
        refresh_profile_selector()
        if was_active:
            remaining = list_profiles()
            if remaining:
                select_profile(remaining[0])

    def on_rename_profile_named(name):
        if not name:
            return
        close_profile_popover()
        dialog = Gtk.Dialog(
            title=_("Rename Profile"),
            parent=app_state["window"],
            flags=Gtk.DialogFlags.MODAL,
        )
        dialog.add_buttons(
            _("Cancel"), Gtk.ResponseType.CANCEL,
            _("OK"), Gtk.ResponseType.OK,
        )
        dialog.set_default_size(300, 130)
        box = dialog.get_content_area()
        box.set_margin_start(12)
        box.set_margin_end(12)
        box.set_margin_top(12)
        box.set_margin_bottom(12)
        lbl = Gtk.Label(label=_("Profile name:"))
        lbl.set_halign(Gtk.Align.START)
        box.pack_start(lbl, False, False, 4)
        entry = Gtk.Entry()
        entry.set_text(name)
        box.pack_start(entry, False, False, 4)
        dialog.show_all()
        response = dialog.run()
        new_name = entry.get_text().strip()
        dialog.destroy()
        if response != Gtk.ResponseType.OK or not new_name or new_name == name:
            return
        if not rename_profile_file(name, new_name):
            err = Gtk.MessageDialog(
                parent=app_state["window"],
                flags=Gtk.DialogFlags.MODAL,
                type=Gtk.MessageType.ERROR,
                buttons=Gtk.ButtonsType.OK,
                message_format=_('Could not rename to "%s". Name may already exist.') % new_name,
            )
            err.run()
            err.destroy()
            return
        logger.info("Profile renamed: %s → %s", name, new_name)
        if app_state["settings"].get("active_profile") == name:
            app_state["settings"]["active_profile"] = new_name
            save_settings()
            update_profile_selector_label(new_name)
        refresh_profile_selector()

    def refresh_profile_selector():
        profile_list = app_state.get("profile_list")
        if not profile_list:
            return
        active = app_state["settings"].get("active_profile", "Default")
        profiles = list_profiles()
        for child in profile_list.get_children():
            profile_list.remove(child)
        for p in profiles:
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=2)
            row.set_margin_start(4)
            row.set_margin_end(4)
            row.get_style_context().add_class("profile-popover-row")
            name_btn = Gtk.Button(label=p)
            name_btn.set_relief(Gtk.ReliefStyle.NONE)
            name_btn.set_halign(Gtk.Align.START)
            name_btn.set_hexpand(True)
            name_btn.get_style_context().add_class("profile-menu-select")
            name_btn.connect("clicked", lambda _w, profile_name=p: select_profile(profile_name, close_popover=True))
            edit_btn_pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(
                os.path.join(SCRIPT_DIR, "assets", "pencil.svg"),
                16, 16, True)
            edit_btn = Gtk.Button()
            edit_btn.set_image(Gtk.Image.new_from_pixbuf(edit_btn_pixbuf))
            edit_btn.set_relief(Gtk.ReliefStyle.NONE)
            edit_btn.get_style_context().add_class("profile-menu-action")
            edit_btn.connect("clicked", lambda _w, profile_name=p: on_rename_profile_named(profile_name))
            delete_btn_pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(
                os.path.join(SCRIPT_DIR, "assets", "trash.svg"),
                16, 16, True)
            delete_btn = Gtk.Button()
            delete_btn.set_image(Gtk.Image.new_from_pixbuf(delete_btn_pixbuf))
            delete_btn.set_relief(Gtk.ReliefStyle.NONE)
            delete_btn.get_style_context().add_class("profile-menu-action")
            delete_btn.get_style_context().add_class("profile-menu-delete")
            delete_btn.connect("clicked", lambda _w, profile_name=p: on_delete_profile_named(profile_name))
            row.pack_start(name_btn, True, True, 0)
            row.pack_start(edit_btn, False, False, 0)
            row.pack_start(delete_btn, False, False, 0)
            profile_list.pack_start(row, False, False, 0)
        profile_list.show_all()
        if active in profiles:
            update_profile_selector_label(active)
        elif profiles:
            select_profile(profiles[0])
        else:
            update_profile_selector_label("Default")

    def on_new_profile(btn):
        dialog = Gtk.Dialog(
            title=_("New Profile"),
            parent=app_state["window"],
            flags=Gtk.DialogFlags.MODAL,
        )
        dialog.add_buttons(
            _("Cancel"), Gtk.ResponseType.CANCEL,
            _("OK"), Gtk.ResponseType.OK,
        )
        dialog.set_default_size(300, 130)
        box = dialog.get_content_area()
        box.set_margin_start(12)
        box.set_margin_end(12)
        box.set_margin_top(12)
        box.set_margin_bottom(12)
        lbl = Gtk.Label(label=_("Profile name:"))
        lbl.set_halign(Gtk.Align.START)
        box.pack_start(lbl, False, False, 4)
        entry = Gtk.Entry()
        box.pack_start(entry, False, False, 4)
        dialog.show_all()
        response = dialog.run()
        name = entry.get_text().strip()
        dialog.destroy()
        if response == Gtk.ResponseType.OK and name:
            save_profile(name)
            logger.info("Profile created: %s", name)
            app_state["settings"]["active_profile"] = name
            save_settings()
            refresh_profile_selector()
            select_profile(name)

    profile_section = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    profile_section.set_margin_bottom(16)
    profile_section.set_hexpand(True)
    profile_section.set_halign(Gtk.Align.FILL)

    profile_title = Gtk.Label(label=_("PROFILES"))
    profile_title.get_style_context().add_class("card-title")
    profile_title.set_halign(Gtk.Align.START)
    profile_section.pack_start(profile_title, False, False, 0)

    combo_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
    profile_selector_btn = Gtk.Button()
    profile_selector_btn.set_hexpand(True)
    profile_selector_btn.set_halign(Gtk.Align.FILL)
    profile_selector_btn.set_relief(Gtk.ReliefStyle.NONE)
    profile_selector_btn.get_style_context().add_class("profile-selector")
    profile_selector_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
    profile_label = Gtk.Label(label=app_state["settings"].get("active_profile", "Default"))
    profile_label.set_halign(Gtk.Align.START)
    profile_label.set_hexpand(True)
    profile_arrow = Gtk.Label(label="▾")
    profile_arrow.get_style_context().add_class("profile-arrow")
    profile_selector_box.pack_start(profile_label, True, True, 0)
    profile_selector_box.pack_start(profile_arrow, False, False, 0)
    profile_selector_btn.add(profile_selector_box)
    profile_popover = Gtk.Popover.new(profile_selector_btn)
    profile_popover.set_position(Gtk.PositionType.BOTTOM)
    profile_popover.get_style_context().add_class("profile-popover")
    profile_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
    profile_list.set_size_request(200, -1)
    profile_popover.add(profile_list)
    def toggle_profile_popover(_btn):
        if profile_popover.get_visible():
            profile_popover.popdown()
        else:
            profile_popover.popup()

    profile_selector_btn.connect("clicked", toggle_profile_popover)
    combo_row.pack_start(profile_selector_btn, True, True, 0)
    new_btn = Gtk.Button(label="+")
    new_btn.set_size_request(32, -1)
    new_btn.get_style_context().add_class("reset-btn")
    new_btn.connect("clicked", on_new_profile)
    combo_row.pack_start(new_btn, False, False, 0)
    profile_section.pack_start(combo_row, True, True, 0)

    sidebar.pack_start(profile_section, False, False, 0)
    app_state["profile_popover"] = profile_popover
    app_state["profile_list"] = profile_list
    app_state["profile_selector_btn"] = profile_selector_btn
    app_state["profile_label"] = profile_label
    refresh_profile_selector()
