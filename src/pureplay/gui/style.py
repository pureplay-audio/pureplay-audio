"""Aspecto de la ventana."""

QSS = """
* { font-size: 13px; color: #e8eaed; }
QMainWindow, QDialog, QMessageBox { background: #16181d; }
QLabel#brand { font-size: 17px; font-weight: 700; }
QLabel#title { font-size: 20px; font-weight: 600; }
QLabel#big { font-size: 22px; font-weight: 600; }
QLabel#muted { color: #a3a9b5; }
QLabel#error { background: #4a2326; border-radius: 6px; padding: 8px 12px; }
QLabel#info { background: #1f3a2d; border-radius: 6px; padding: 8px 12px; }
QFrame#panel { background: #1e2128; border-radius: 10px; }
QFrame#drop { background: #1e2128; border: 2px dashed #4a505d; border-radius: 14px; }
QFrame#drop[over="true"] { border-color: #8ab4f8; background: #222a38; }
QPushButton { background: #2b2f38; border: 1px solid #2b2f38; border-radius: 6px; padding: 6px 12px; }
QPushButton:hover { background: #363b46; }
QPushButton:focus, QComboBox:focus { border-color: #8ab4f8; }
QPushButton:disabled { color: #6b7280; }
QPushButton:checked { background: #8ab4f8; border-color: #8ab4f8; color: #10131a; font-weight: 600; }
QPushButton#mute:checked { background: #f28b82; border-color: #f28b82; }
QPushButton#solo:checked { background: #fbc15e; border-color: #fbc15e; }
QPushButton#primary { background: #8ab4f8; color: #10131a; font-weight: 600; }
QPushButton#primary:hover { background: #a6c6fa; }
QPushButton#primary:disabled { background: #2b2f38; color: #6b7280; }
QComboBox { background: #2b2f38; border: 1px solid #2b2f38; border-radius: 6px; padding: 6px 10px; }
QComboBox::drop-down { border: none; width: 22px; }
QComboBox QAbstractItemView { background: #2b2f38; selection-background-color: #46506a; }
QToolTip { background: #2b2f38; color: #e8eaed; border: 1px solid #4a505d; }
QProgressBar { background: #2b2f38; border: none; border-radius: 5px; height: 10px; }
QProgressBar::chunk { background: #8ab4f8; border-radius: 5px; }
QSlider::groove:horizontal { background: #363b46; height: 4px; border-radius: 2px; }
QSlider::sub-page:horizontal { background: #8ab4f8; border-radius: 2px; }
QSlider::handle:horizontal { background: #e8eaed; width: 14px; margin: -5px 0; border-radius: 7px; }
QSlider::handle:horizontal:focus { background: #8ab4f8; }
"""
