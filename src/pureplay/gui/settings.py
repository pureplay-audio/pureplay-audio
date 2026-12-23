"""Preferencias que se recuerdan entre una vez y otra."""

import json

from PySide6.QtCore import QLocale

from .. import paths


def _file():
    return paths.data_dir() / "preferencias.json"


def load_language() -> str:
    """El idioma elegido, o el del sistema si nunca se eligió."""
    try:
        return json.loads(_file().read_text("utf-8"))["language"]
    except (OSError, ValueError, KeyError, TypeError):
        spanish = QLocale.system().language() == QLocale.Language.Spanish
        return "es" if spanish else "en"


def save_language(language: str) -> None:
    _file().parent.mkdir(parents=True, exist_ok=True)
    _file().write_text(json.dumps({"language": language}), "utf-8")
