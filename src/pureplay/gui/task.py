"""Trabajo largo en otro hilo, para que la ventana nunca se congele."""

import logging
from collections.abc import Callable

from PySide6.QtCore import QThread, Signal

from ..errors import Cancelled, PurePlayError
from ..i18n import tr


class Task(QThread):
    """Ejecuta work(on_progress, should_cancel) y avisa cómo terminó."""

    progress = Signal(float)
    succeeded = Signal(object)
    failed = Signal(str)
    cancelled = Signal()

    def __init__(self, parent, work: Callable):
        super().__init__(parent)
        self._work = work

    def run(self):
        try:
            result = self._work(self.progress.emit, self.isInterruptionRequested)
        except Cancelled:
            self.cancelled.emit()
        except PurePlayError as error:
            self.failed.emit(str(error))
        except MemoryError:
            self.failed.emit(tr(
                "No alcanza la memoria para esta canción. Cerrá otros programas y probá de nuevo.",
                "Not enough memory for this song. Close other programs and try again."))
        except OSError as error:
            self.failed.emit(tr(f"No se pudo leer o guardar un archivo: {error}",
                                f"Could not read or save a file: {error}"))
        except Exception as error:
            logging.exception("Error inesperado")
            self.failed.emit(tr(f"Error inesperado: {error}", f"Unexpected error: {error}"))
        else:
            self.succeeded.emit(result)
