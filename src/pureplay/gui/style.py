"""Aspecto de la ventana: la misma tipografía y los mismos colores que pureplayaudio.app."""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QFontDatabase, QIcon

HERE = Path(__file__).parent

TEXT = "#000000"
MUTED = "#666666"
LIGHT = "#999999"  # no alcanza el contraste para leer: solo para dibujos y cosas apagadas
LINE = "#eaeaea"
OFF = "#d0d0d0"
PANEL = "#f7f7f7"

QSS = f"""
* {{ font-family: "Inter", "Segoe UI", sans-serif; font-size: 13px; color: {TEXT}; }}
QMainWindow, QDialog, QMessageBox {{ background: #ffffff; }}
QLabel#brand {{ font-size: 22px; font-weight: 800; letter-spacing: -0.8px; }}
QLabel#title {{ font-size: 24px; font-weight: 800; letter-spacing: -0.8px; }}
QLabel#big {{ font-size: 36px; font-weight: 800; letter-spacing: -1.2px; }}
QLabel#muted {{ color: {MUTED}; }}
QLabel#stem {{ font-weight: 600; }}
QLabel#error {{ background: {TEXT}; color: #ffffff; font-weight: 600; border-radius: 6px;
    padding: 10px 14px; }}
QLabel#info {{ background: {PANEL}; border: 1px solid {LINE}; border-radius: 6px;
    padding: 10px 14px; }}
QFrame#panel {{ background: #ffffff; border: 1px solid {LINE}; border-radius: 6px; }}
QFrame#drop {{ background: #ffffff; border: 2px dashed #cccccc; border-radius: 6px; }}
QFrame#drop[over="true"] {{ border-color: {TEXT}; background: {PANEL}; }}
QPushButton {{ background: #ffffff; border: 1px solid #d0d0d0; border-radius: 6px;
    padding: 6px 12px; font-weight: 600; }}
QPushButton:hover {{ background: {PANEL}; border-color: {LIGHT}; }}
QPushButton:focus {{ border-color: {TEXT}; }}
QPushButton:disabled {{ color: {LIGHT}; border-color: {LINE}; }}
QPushButton:checked, QPushButton#primary {{ background: {TEXT}; border-color: {TEXT};
    color: #ffffff; }}
QPushButton:checked:hover, QPushButton#primary:hover {{ background: #333333; }}
QPushButton:checked:focus, QPushButton#primary:focus {{ border: 2px solid {LIGHT};
    padding: 5px 11px; }}
QPushButton:checked:disabled, QPushButton#primary:disabled {{ background: {LIGHT};
    border-color: {LIGHT}; color: #ffffff; }}
QToolTip {{ background: #ffffff; color: {TEXT}; border: 1px solid #d0d0d0; padding: 4px; }}
QProgressBar {{ background: {LINE}; border: none; border-radius: 3px; height: 6px; }}
QProgressBar::chunk {{ background: {TEXT}; border-radius: 3px; }}
QSlider::groove:horizontal {{ background: #d0d0d0; height: 4px; border-radius: 2px; }}
QSlider::sub-page:horizontal {{ background: {TEXT}; border-radius: 2px; }}
QSlider::handle:horizontal {{ background: {TEXT}; width: 14px; margin: -5px 0;
    border-radius: 7px; }}
QSlider::handle:horizontal:focus {{ background: {MUTED}; }}
"""


def apply(app) -> None:
    for file in sorted((HERE / "fonts").glob("*.ttf")):
        QFontDatabase.addApplicationFont(str(file))
    app.setStyle("Fusion")
    # La web es clara: que un Windows en modo oscuro no mezcle los dos.
    app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    app.setStyleSheet(QSS)
    app.setWindowIcon(QIcon(str(HERE / "icon.ico")))
