"""Averigua si hay una versión nueva. Solo pregunta el número: no manda datos ni descarga nada."""

import json
import re
import urllib.request

from . import __version__

LATEST = "https://api.github.com/repos/pureplay-audio/pureplay-audio/releases/latest"
PAGE = "https://github.com/pureplay-audio/pureplay-audio/releases/latest"


def newer_version(current: str = __version__) -> str | None:
    """El número de la última versión si es posterior a `current`.

    Sin conexión, o ante cualquier respuesta rara, None: nunca es motivo para molestar.
    """
    request = urllib.request.Request(LATEST, headers={"User-Agent": "PurePlay-Audio"})
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            tag = json.loads(response.read(1 << 20))["tag_name"]
        latest = tag.removeprefix("v")
        return latest if _key(latest) > _key(current) else None
    except Exception:
        return None


def _key(version: str) -> tuple:
    """Para comparar: 2.0 es igual a 2.0.0, y 2.0.0.dev3 es anterior a las dos."""
    numbers, development = re.fullmatch(r"(\d+(?:\.\d+)*)(\.dev\d+)?", version).groups()
    parts = [int(n) for n in numbers.split(".")]
    while parts and not parts[-1]:
        parts.pop()
    return parts, not development
