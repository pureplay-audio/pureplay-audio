"""Descarga única de los modelos. Junto con updates.py, lo único que usa internet."""

import hashlib
import os
import urllib.request
from collections.abc import Callable

from . import models, paths
from .errors import Cancelled, ModelError
from .i18n import tr


def download(
    model_id: str,
    on_progress: Callable[[float], None] | None = None,
    should_cancel: Callable[[], bool] | None = None,
) -> None:
    """Baja un modelo del servidor oficial y lo guarda solo si es el original."""
    info = models.get_info(model_id)
    folder = paths.models_dir()
    folder.mkdir(parents=True, exist_ok=True)
    tmp = folder / f"{info.filename}.parcial"
    digest = hashlib.sha256()
    done = 0
    try:
        with urllib.request.urlopen(info.url, timeout=30) as response, open(tmp, "wb") as f:
            while chunk := response.read(1 << 18):
                if should_cancel and should_cancel():
                    raise Cancelled("")
                f.write(chunk)
                digest.update(chunk)
                done += len(chunk)
                if on_progress:
                    on_progress(min(done / info.size, 1.0))
        if digest.hexdigest() != info.sha256:
            raise ModelError(tr("La descarga llegó incompleta o no es el modelo original. "
                                "Probá de nuevo.",
                                "The download is incomplete or not the original model. "
                                "Please try again."))
        os.replace(tmp, folder / info.filename)
    except OSError as error:
        raise ModelError(tr("No se pudo bajar el modelo. Revisá la conexión a internet y el "
                            f"espacio en disco. ({error})",
                            "Could not download the model. Check your internet connection and "
                            f"disk space. ({error})")) from error
    finally:
        tmp.unlink(missing_ok=True)
