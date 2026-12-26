"""Preferencias que se recuerdan entre una vez y otra."""

import json

from PySide6.QtCore import QLocale

from .. import paths


def _file():
    return paths.data_dir() / "preferencias.json"


def _load() -> dict:
    try:
        saved = json.loads(_file().read_text("utf-8"))
    except (OSError, ValueError):
        return {}
    return saved if isinstance(saved, dict) else {}


def _save(key: str, value) -> None:
    _file().parent.mkdir(parents=True, exist_ok=True)
    _file().write_text(json.dumps(_load() | {key: value}), "utf-8")


def load_language() -> str:
    """El idioma elegido, o el del sistema si nunca se eligió."""
    spanish = QLocale.system().language() == QLocale.Language.Spanish
    return _load().get("language", "es" if spanish else "en")


def save_language(language: str) -> None:
    _save("language", language)


def load_check_updates() -> bool:
    return _load().get("check_updates", True)


def save_check_updates(check: bool) -> None:
    _save("check_updates", check)
