"""Window UI."""

import gi

gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
import logging
import os

from gi.repository import Gdk, GdkPixbuf, GLib, Gtk

logger = logging.getLogger(__name__)


from ..core.profiles import list_profiles, load_profile_data
from ..core.rivalcfg import run_rivalcfg
from ..core.settings import load_settings, save_settings
from ..env import PYNPUT_AVAILABLE
from ..i18n import _, _set_language
from ..input.macro_engine import MacroEngine
from ..paths import SCRIPT_DIR
from ..state import app_state
from .pages.about import create_about_page
from .pages.buttons import create_buttons_page
from .pages.devices import create_devices_page
from .pages.dpi import create_dpi_page
from .pages.polling import create_polling_page
from .pages.rgb import create_rgb_page
from .pages.settings import create_settings_page
from .profile_apply import apply_profile_to_ui
from .profile_selector import build_profile_selector
from .status import set_status
from .style import CSS, update_accent_color


def rebuild_ui():
    """Rebuild the entire UI with the new language."""
    logger.info("UI rebuilt (language changed)")
    window = app_state["window"]
    current_page = app_state["stack"].get_visible_child_name()
    current_status_text = app_state["status_label"].get_text()
    current_status_classes = app_state["status_dot"].get_style_context().list_classes()

    for child in window.get_children():
        window.remove(child)

    window.set_wmclass("rivalcfg-gui", "RivalCFG GUI")
    icon_path = os.path.join(SCRIPT_DIR, "assets", "logo.png")
    if os.path.exists(icon_path):
        icon_pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(icon_path, 128, 128, True)
        window.set_icon(icon_pixbuf)
        Gtk.Window.set_default_icon_from_file(icon_path)

    engine = app_state.get("macro_engine")
    if engine:
        engine.stop_toggle_listener()
    app_state["nav_buttons"] = []
    app_state["is_rebuild"] = True
    create_window_content(window)

    window.show_all()

    macro_box = app_state.get("macro_settings_box")
    if macro_box:
        macro_box.set_visible(app_state["settings"].get("macro_enabled", False))

    active = app_state["settings"].get("active_profile", "Default")
    profile_data = load_profile_data(active)
    if profile_data:
        apply_profile_to_ui(profile_data)

    if app_state["settings"]["startup_minimize"]:
        window.iconify()

    def restore_page():
        app_state["stack"].set_visible_child_name(current_page)
        nav_labels = {
            "dpi": _("DPI"),
            "polling": _("POLLING"),
            "rgb": _("RGB"),
            "buttons": _("BUTTONS"),
            "devices": _("DEVICES"),
            "settings": _("SETTINGS"),
            "about": _("ABOUT"),
        }
        target_label = nav_labels.get(current_page, current_page)
        for btn in app_state["nav_buttons"]:
            btn.get_style_context().remove_class("nav-active")
            if btn.get_label() == target_label:
                btn.get_style_context().add_class("nav-active")

        app_state["status_label"].set_text(current_status_text)
        for cls in current_status_classes:
            app_state["status_dot"].get_style_context().add_class(cls)

        return False

    GLib.idle_add(restore_page)


def create_window():
    """Create the main window and its contents."""
    app_state["settings"] = load_settings()
    app_state["is_rebuild"] = False
    lang = app_state["settings"].get("language", None)
    _set_language(lang)

    if PYNPUT_AVAILABLE:
        app_state["macro_engine"] = MacroEngine()

    window = Gtk.Window(title="RivalCFG GUI")
    window.set_default_size(1280, 720)
    window.set_resizable(True)

    def on_destroy(*a):
        if app_state.get("macro_engine"):
            app_state["macro_engine"].stop()
            app_state["macro_engine"].stop_toggle_listener()
        Gtk.main_quit()

    window.connect("destroy", on_destroy)
    window.set_wmclass("rivalcfg-gui", "RivalCFG GUI")

    icon_path = os.path.join(SCRIPT_DIR, "assets", "logo.png")
    if os.path.exists(icon_path):
        icon_pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(icon_path, 128, 128, True)
        window.set_icon(icon_pixbuf)
        Gtk.Window.set_default_icon_from_file(icon_path)

    app_state["window"] = window

    css_provider = Gtk.CssProvider()
    css_provider.load_from_data(CSS.encode('utf-8'))
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(),
        css_provider,
        Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
    )

    update_accent_color(app_state["settings"]["accent_color"])

    create_window_content(window)

    window.show_all()

    macro_box = app_state.get("macro_settings_box")
    if macro_box:
        macro_box.set_visible(app_state["settings"].get("macro_enabled", False))

    active = app_state["settings"].get("active_profile", "Default")
    profiles = list_profiles()
    if active not in profiles:
        active = "Default"
        app_state["settings"]["active_profile"] = "Default"
        save_settings()
    profile_data = load_profile_data(active)
    if profile_data:
        apply_profile_to_ui(profile_data)

    # Always start with auto-clicker disabled
    app_state["settings"]["macro_enabled"] = False
    sw = app_state.get("macro_switch")
    if sw:
        sw.set_active(False)
    engine = app_state.get("macro_engine")
    if engine:
        engine.stop()

    if app_state["settings"]["startup_minimize"]:
        window.iconify()


def create_window_content(window):
    """Create the main window content. Separated for rebuild_ui."""
    vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    window.add(vbox)

    content_grid = Gtk.Grid()
    content_grid.set_column_spacing(0)
    content_grid.set_row_spacing(0)
    content_grid.set_column_homogeneous(False)
    content_grid.set_vexpand(True)
    content_grid.set_hexpand(True)
    vbox.pack_start(content_grid, True, True, 0)

    sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    sidebar.set_size_request(180, -1)
    sidebar.get_style_context().add_class("sidebar")
    sidebar.set_margin_top(16)
    sidebar.set_margin_bottom(16)
    sidebar.set_margin_start(16)
    sidebar.set_margin_end(16)
    sidebar.set_vexpand(True)
    sidebar.set_hexpand(False)
    sidebar.set_halign(Gtk.Align.START)

    content_grid.attach(sidebar, 0, 0, 1, 1)

    icon_path = os.path.join(SCRIPT_DIR, "assets", "logo.png")
    if os.path.exists(icon_path):
        logo_pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(icon_path, 100, 100, True)
        logo_img = Gtk.Image.new_from_pixbuf(logo_pixbuf)
        logo_img.set_margin_bottom(8)
        sidebar.pack_start(logo_img, False, False, 0)

    brand = Gtk.Label(label="RivalCFG GUI")
    brand.get_style_context().add_class("page-title")
    brand.set_margin_bottom(20)
    brand.set_halign(Gtk.Align.CENTER)
    brand.set_hexpand(True)
    sidebar.pack_start(brand, False, False, 0)

    build_profile_selector(sidebar)

    stack = Gtk.Stack()
    stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
    stack.set_hexpand(True)
    stack.set_vexpand(True)

    stack_scroll = Gtk.ScrolledWindow()
    stack_scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    stack_scroll.set_vexpand(True)
    stack_scroll.set_hexpand(True)
    stack_scroll.add(stack)
    content_grid.attach(stack_scroll, 1, 0, 1, 1)
    app_state["stack"] = stack

    pages = [
        ("dpi", _("DPI"), create_dpi_page()),
        ("polling", _("POLLING"), create_polling_page()),
        ("rgb", _("RGB"), create_rgb_page()),
        ("buttons", _("BUTTONS"), create_buttons_page()),
        ("devices", _("DEVICES"), create_devices_page()),
        ("settings", _("SETTINGS"), create_settings_page()),
        ("about", _("ABOUT"), create_about_page()),
    ]

    for name, title, page in pages:
        stack.add_named(page, name)

    app_state["nav_buttons"] = []

    def on_nav_clicked(button, page_name):
        for btn in app_state["nav_buttons"]:
            btn.get_style_context().remove_class("nav-active")
        button.get_style_context().add_class("nav-active")
        stack.set_visible_child_name(page_name)

    nav_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)

    for i, (name, title, __page) in enumerate(pages):
        btn = Gtk.Button(label=title)
        btn.get_style_context().add_class("nav-btn")
        if i == 0:
            btn.get_style_context().add_class("nav-active")
        btn.set_hexpand(True)
        btn.set_halign(Gtk.Align.FILL)
        btn.connect("clicked", on_nav_clicked, name)
        nav_box.pack_start(btn, False, False, 0)
        app_state["nav_buttons"].append(btn)

    nav_scroll = Gtk.ScrolledWindow()
    nav_scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    nav_scroll.set_vexpand(True)
    nav_scroll.add(nav_box)
    sidebar.pack_start(nav_scroll, True, True, 0)

    status_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
    status_bar.set_size_request(-1, 32)
    status_bar.get_style_context().add_class("status-bar")
    vbox.pack_end(status_bar, False, False, 0)

    dot = Gtk.Label(label="●")
    dot.get_style_context().add_class("status-running")
    status_bar.pack_start(dot, False, False, 0)
    app_state["status_dot"] = dot

    status_label = Gtk.Label(label=_("Starting..."))
    status_label.set_halign(Gtk.Align.START)
    status_bar.pack_start(status_label, False, False, 0)
    app_state["status_label"] = status_label

    bug_report_pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(
        os.path.join(SCRIPT_DIR, "assets", "bug-report.svg"),
        16, 16, True
    )
    bug_report_btn = Gtk.Button()
    bug_report_btn.set_image(Gtk.Image.new_from_pixbuf(bug_report_pixbuf))
    bug_report_btn.set_relief(Gtk.ReliefStyle.NONE)
    bug_report_btn.set_tooltip_text(_("Bug Report"))
    bug_report_btn.get_style_context().add_class("status-bar-btn")
    bug_report_btn.connect("clicked", lambda _: Gtk.show_uri(
        None, "https://github.com/MrGodzilla38/rivalcfg-gui/issues",
        Gtk.get_current_event_time()
    ))
    status_bar.pack_end(bug_report_btn, False, False, 0)

    app_state["no_save"] = False
    no_save_check = Gtk.CheckButton(label=_("Don't save (--no-save)"))
    status_bar.pack_end(no_save_check, False, False, 0)

    def on_no_save_toggled(button):
        val = button.get_active()
        app_state["no_save"] = val
        logger.info("Settings: no_save = %s", val)

    no_save_check.connect("toggled", on_no_save_toggled)

    if not app_state.get("is_rebuild"):
        def startup_check():
            def cb(success, msg):
                if success and "184c" in msg:
                    logger.info("Startup: mouse connected")
                    set_status("ok", "✓ " + _("Mouse connected"))
                else:
                    logger.warning("Startup: mouse not found")
                    set_status("error", "✗ " + _("Mouse not found"))
            run_rivalcfg(["--print-debug"], cb)

        GLib.idle_add(startup_check)
