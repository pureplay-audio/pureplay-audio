"""Piezas de la ventana."""

import numpy as np
from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QSlider, QWidget

STEMS = {  # nombre visible y color
    "vocals": ("Voz", "#f28b82"),
    "drums": ("Batería", "#fbc15e"),
    "bass": ("Bajo", "#7cc7a2"),
    "guitar": ("Guitarra", "#e79a5c"),
    "piano": ("Piano", "#8ab4f8"),
    "other": ("Otros", "#b9a3e3"),
}
BARS = 1200


def peaks(wav: np.ndarray) -> np.ndarray:
    """Resume una pista en BARS alturas para poder dibujarla."""
    mono = np.abs(wav).max(axis=0)
    edges = np.linspace(0, mono.size, BARS + 1).astype(int)[:-1]
    return np.maximum.reduceat(mono, np.minimum(edges, mono.size - 1))


class Waveform(QWidget):
    """Dibujo de una pista. Un clic lleva la canción a ese punto."""

    seeked = Signal(float)

    def __init__(self, heights: np.ndarray, color: str):
        super().__init__()
        self._heights = heights
        self._color = QColor(color)
        self._progress = 0.0
        self._level = 1.0
        self.setMinimumSize(160, 40)
        self.setCursor(Qt.PointingHandCursor)

    def set_progress(self, progress: float) -> None:
        if int(progress * self.width()) != int(self._progress * self.width()):
            self.update()
        self._progress = progress

    def set_level(self, level: float) -> None:
        self._level = level
        self.update()

    def mousePressEvent(self, event):
        self._seek(event)

    def mouseMoveEvent(self, event):
        self._seek(event)

    def _seek(self, event):
        self.seeked.emit(min(max(event.position().x() / self.width(), 0.0), 1.0))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setPen(Qt.NoPen)
        step, count = 3, self.width() // 3
        if not count:
            return
        groups = np.linspace(0, BARS, count + 1).astype(int)[:-1]
        heights = np.maximum.reduceat(self._heights, groups)
        middle, played = self.height() / 2, self._progress * self.width()
        ahead = QColor(self._color)
        ahead.setAlphaF(0.4)
        off = QColor("#3a3f4a")
        for i, height in enumerate(heights):
            x = i * step
            half = max(1.0, float(height) * max(self._level, 0.15) * (middle - 2))
            color = off if not self._level else self._color if x < played else ahead
            painter.setBrush(color)
            painter.drawRect(QRectF(x, middle - half, 2, half * 2))
        painter.setBrush(QColor("#ffffff"))
        painter.drawRect(QRectF(played, 0, 1.5, self.height()))


class StemRow(QWidget):
    """Una pista: nombre, dibujo, silenciar, solo y volumen."""

    changed = Signal()

    def __init__(self, stem: str, heights: np.ndarray):
        super().__init__()
        self.stem = stem
        title, color = STEMS[stem]
        self.name = QLabel(title)
        self.name.setFixedWidth(72)
        self.name.setStyleSheet(f"color: {color}; font-weight: 600;")
        self.wave = Waveform(heights, color)
        self.mute = QPushButton("Silenciar")
        self.solo = QPushButton("Solo")
        self.volume = QSlider(Qt.Horizontal)
        self.volume.setRange(0, 100)
        self.volume.setValue(100)
        self.volume.setFixedWidth(110)
        self.percent = QLabel("100 %")
        self.percent.setFixedWidth(44)
        self.percent.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 2)
        layout.setSpacing(10)
        layout.addWidget(self.name)
        layout.addWidget(self.wave, 1)
        for button, action in ((self.mute, "Silenciar"), (self.solo, "Escuchar solo")):
            button.setCheckable(True)
            button.setFocusPolicy(Qt.TabFocus)
            button.setAccessibleName(f"{action}: {title}")
            button.toggled.connect(self.changed)
            layout.addWidget(button)
        self.mute.setObjectName("mute")
        self.solo.setObjectName("solo")
        self.volume.setAccessibleName(f"Volumen: {title}")
        self.volume.valueChanged.connect(lambda v: self.percent.setText(f"{v} %"))
        self.volume.valueChanged.connect(self.changed)
        layout.addWidget(self.volume)
        layout.addWidget(self.percent)
