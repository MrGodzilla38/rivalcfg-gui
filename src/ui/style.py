"""Stylesheet and accent color."""

import gi

gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
from gi.repository import Gdk, Gtk

CSS = """
window {
    background: #0a0a0f;
}

label {
    color: #ffffff;
}

button {
    background: #0f0f1a;
    color: #ffffff;
    border: 1px solid #2a2a40;
    border-radius: 6px;
    padding: 6px 16px;
}

entry {
    background: #0f0f1a;
    color: #ffffff;
    border: 1px solid #2a2a40;
    border-radius: 4px;
}

combobox {
    background: #0f0f1a;
    color: #ffffff;
    border: 1px solid #2a2a40;
    border-radius: 4px;
}

combobox window {
    background: #0f0f1a;
    color: #ffffff;
}

spinbutton {
    background: #0f0f1a;
    color: #ffffff;
    border: 1px solid #2a2a40;
    border-radius: 4px;
}

checkbutton {
    color: #ffffff;
}

.sidebar {
    background: #0d0d14;
    border-right: 1px solid #1e1e2e;
}

.sidebar combobox {
    min-width: 0;
}

.profile-selector {
    background: #0f0f1a;
    border: 1px solid #2a2a40;
    border-radius: 4px;
    padding: 6px 10px;
    min-height: 28px;
}

.profile-selector:hover {
    border-color: #3a3a55;
}

.profile-selector label {
    color: #ffffff;
    font-size: 13px;
}

.profile-popover {
    background: #0f0f1a;
    border: 1px solid #2a2a40;
    padding: 4px 0;
}

.profile-popover-row {
    padding: 2px 4px;
}

.profile-popover-row:hover {
    background-color: #1a1a2e;
}

.profile-menu-select {
    background: transparent;
    border: none;
    color: #ccccdd;
    font-size: 13px;
    padding: 6px 8px;
}

.profile-menu-select:hover {
    color: #ffffff;
}

.profile-menu-action {
    background: transparent;
    border: none;
    color: #888899;
    font-size: 14px;
    padding: 4px 6px;
    min-width: 28px;
    min-height: 28px;
}

.profile-menu-action:hover {
    background: #1a1a2e;
    color: #ccccdd;
}

.profile-menu-delete:hover {
    color: #ff7800;
}

.nav-btn {
    background: transparent;
    border: none;
    color: #888899;
    padding: 10px 14px;
    border-radius: 6px;
    font-size: 13px;
}

.nav-active {
    background: #1a0a14;
    color: #ff7800;
}

.page-title {
    font-size: 20px;
    font-weight: bold;
    color: #ffffff;
}

.card {
    background: #0f0f1a;
    border: 1px solid #1e1e2e;
    border-radius: 8px;
    padding: 20px;
}

.card-title {
    font-size: 11px;
    color: #ff7800;
    font-weight: bold;
}

.value-display {
    font-size: 26px;
    color: #ffffff;
    font-family: monospace;
    border: none;
    background: transparent;
    box-shadow: none;
}

spinbutton.value-display button {
    -gtk-icon-source: none;
    min-width: 0;
    min-height: 0;
    padding: 0;
    border: none;
    background: transparent;
}

.apply-btn {
    background: #ff7800;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 20px;
    font-weight: bold;
}

.apply-btn:hover {
    background: #ff5555;
}

.reset-btn {
    background: transparent;
    border: 1px solid #2a2a40;
    color: #666688;
    border-radius: 6px;
    padding: 8px 20px;
}

.status-bar {
    background: #080810;
    border-top: 1px solid #1a1a28;
    padding: 6px 20px;
}

.status-running {
    color: #ffaa33;
}

.status-ok {
    color: #33cc77;
}

.status-error {
    color: #ff7800;
}

.status-bar-btn {
    background: transparent;
    border: none;
    color: #888899;
    padding: 2px 6px;
    min-width: 24px;
    min-height: 24px;
}

.status-bar-btn:hover {
    background: #1a1a2e;
    color: #ccccdd;
}

scale trough {
    background: #1a1a2e;
    min-height: 6px;
}

scale trough highlight {
    background: #ff7800;
}

scale slider {
    background: #ffffff;
    min-width: 16px;
    min-height: 16px;
}

.danger-btn {
    background: #2a0a0a;
    border: 1px solid #ff7800;
    color: #ff7800;
    border-radius: 6px;
    padding: 8px 20px;
    font-weight: bold;
}

.danger-btn:hover {
    background: #ff7800;
    color: white;
}

combobox {
    background: #0f0f1a;
    color: #ffffff;
    border: 1px solid #2a2a40;
    border-radius: 4px;
}

checkbutton label {
    color: #666688;
    font-size: 12px;
}

checkbutton:checked label {
    color: #ffaa33;
}

.setting-row {
    padding: 4px 0;
}

.setting-label {
    font-size: 13px;
    color: #ccccdd;
}

.setting-desc {
    font-size: 11px;
    color: #555566;
}

.color-preview {
    border: 1px solid #2a2a40;
    border-radius: 6px;
}

scrolledwindow scrollbar {
    background: transparent;
}
scrolledwindow scrollbar slider {
    background: #2a2a40;
    border-radius: 4px;
    min-width: 6px;
}
scrolledwindow scrollbar slider:hover {
    background: #3a3a55;
}
"""


def update_accent_color(accent):
    """Update the CSS accent color dynamically."""
    r = int(accent[1:3], 16) / 255.0
    g = int(accent[3:5], 16) / 255.0
    b = int(accent[5:7], 16) / 255.0
    rgb = f"{r:.2f}, {g:.2f}, {b:.2f}"
    css_accent = f"""
    .nav-active {{
        background: rgba({rgb}, 0.13);
        color: {accent};
    }}
    .apply-btn {{
        background: {accent};
    }}
    .apply-btn:hover {{
        background: rgba({rgb}, 0.8);
    }}
    .card-title {{
        color: {accent};
    }}
    scale trough highlight {{
        background: {accent};
    }}
    .danger-btn {{
        border: 1px solid {accent};
        color: {accent};
    }}
    .danger-btn:hover {{
        background: {accent};
    }}
    """
    provider = Gtk.CssProvider()
    provider.load_from_data(css_accent.encode('utf-8'))
    context = Gtk.StyleContext()
    screen = Gdk.Screen.get_default()
    context.add_provider_for_screen(screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
