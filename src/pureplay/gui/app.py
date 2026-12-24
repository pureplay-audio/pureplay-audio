"""Arranque de la ventana."""

import logging
import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from .. import i18n, paths
from . import settings, style
from .window import APP, Window


def main() -> int:
    folder = paths.data_dir()
    folder.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=folder / "pureplay.log", level=logging.WARNING,
                        format="%(asctime)s %(levelname)s %(message)s", encoding="utf-8")
    app = QApplication(sys.argv[:1])
    app.setApplicationName(APP)
    i18n.set_language(settings.load_language())
    style.apply(app)
    window = Window()
    args = sys.argv[1:]
    if args[:1] == ["--autoprueba"]:
        from .selftest import run

        return run(app, window, Path(args[1]), Path(args[2]))
    window.show()
    window.check_version()
    if args:
        window.open(Path(args[0]))
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
