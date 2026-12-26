"""Translations."""

import gettext
import locale
import os

from .paths import SCRIPT_DIR


def _get_locale_dir():
    locale_env = os.environ.get("RIVALCFG_GUI_LOCALE_DIR")
    if locale_env:
        return locale_env
    return os.path.join(SCRIPT_DIR, "locales")

LOCALE_DIR = _get_locale_dir()

def setup_gettext(lang=None):
    """Setup gettext translation for the given language."""
    if not lang:
        lang = locale.getlocale()[0][:2] if locale.getlocale()[0] else "en"
    try:
        translation = gettext.translation("rivalcfg_gui", localedir=LOCALE_DIR, languages=[lang], fallback=True)
    except FileNotFoundError:
        translation = gettext.NullTranslations()
    return translation.gettext

_translate = setup_gettext()


def _(message):
    """Translate with the currently selected language."""
    return _translate(message)


def _set_language(lang=None):
    """Switch the language used by _()."""
    global _translate
    _translate = setup_gettext(lang)
