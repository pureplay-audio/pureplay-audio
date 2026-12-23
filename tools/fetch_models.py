"""Descarga los modelos a models/. Se usa una vez, al preparar el paquete.

El programa nunca descarga nada: si falta un modelo, avisa y se detiene.
"""

import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pureplay import models  # noqa: E402


def main() -> None:
    folder = models.models_dir()
    folder.mkdir(parents=True, exist_ok=True)
    for info in models.MODELS.values():
        path = folder / info.filename
        if path.is_file() and models.file_matches(path, info):
            print(f"{info.id}: ya estaba")
            continue
        tmp = path.with_suffix(".parcial")
        try:
            print(f"{info.id}: descargando...")
            urllib.request.urlretrieve(info.url, tmp)
            if not models.file_matches(tmp, info):
                sys.exit(f"{info.id}: la descarga no coincide con el modelo original")
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)
        print(f"{info.id}: listo ({path.stat().st_size / 1e6:.0f} MB)")


if __name__ == "__main__":
    main()
