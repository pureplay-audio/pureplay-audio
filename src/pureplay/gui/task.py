"""Trabajo largo en otro hilo, para que la ventana nunca se congele."""

import logging
from collections.abc import Callable

from PySide6.QtCore import QThread, Signal

from ..errors import Cancelled, PurePlayError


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
            self.failed.emit("No alcanza la memoria para esta canción. Cerrá otros programas "
                             "y probá de nuevo.")
        except OSError as error:
            self.failed.emit(f"No se pudo leer o guardar un archivo: {error}")
        except Exception as error:
            logging.exception("Error inesperado")
            self.failed.emit(f"Error inesperado: {error}")
        else:
            self.succeeded.emit(result)
