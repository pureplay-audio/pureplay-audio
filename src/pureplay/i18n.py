"""Textos en español e inglés. Los dos van juntos en el código para que no se desfasen."""

from typing import NamedTuple

LANGUAGES = ("es", "en")
_language = "es"


def set_language(language: str) -> None:
    global _language
    _language = language if language in LANGUAGES else "en"


def language() -> str:
    return _language


class Text(NamedTuple):
    """Un texto fijo que se traduce recién al mostrarlo con str()."""

    es: str
    en: str

    def __str__(self) -> str:
        return getattr(self, _language)


def tr(es: str, en: str) -> str:
    return str(Text(es, en))
