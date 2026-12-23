"""Piezas de la ventana."""

import numpy as np
from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QSlider, QWidget

from ..i18n import Text, tr

STEMS = {  # nombre visible y color
    "vocals": (Text("Voz", "Vocals"), "#f28b82"),
    "drums": (Text("Batería", "Drums"), "#fbc15e"),
    "bass": (Text("Bajo", "Bass"), "#7cc7a2"),
    "guitar": (Text("Guitarra", "Guitar"), "#e79a5c"),
    "piano": (Text("Piano", "Piano"), "#8ab4f8"),
    "other": (Text("Otros", "Other"), "#b9a3e3"),
}
BARS = 1200
DRAG = 6  # píxeles a partir de los que un clic pasa a ser una selección


def peaks(wav: np.ndarray) -> np.ndarray:
    """Resume una pista en BARS alturas para poder dibujarla."""
    mono = np.abs(wav).max(axis=0)
    edges = np.linspace(0, mono.size, BARS + 1).astype(int)[:-1]
    return np.maximum.reduceat(mono, np.minimum(edges, mono.size - 1))


class Waveform(QWidget):
    """Dibujo de una pista. Un clic lleva a ese punto; arrastrar marca un fragmento."""

    seeked = Signal(float)
    selected = Signal(float, float)

    def __init__(self, heights: np.ndarray, color: str):
        super().__init__()
        self._heights = heights
        self._color = QColor(color)
        self._progress = 0.0
        self._level = 1.0
        self._loop = None
        self._pressed = None  # dónde empezó el clic, en píxeles
        self.setMinimumSize(160, 40)
        self.setCursor(Qt.PointingHandCursor)

    def set_progress(self, progress: float) -> None:
        if int(progress * self.width()) != int(self._progress * self.width()):
            self.update()
        self._progress = progress

    def set_level(self, level: float) -> None:
        self._level = level
        self.update()

    def set_loop(self, loop: tuple[float, float] | None) -> None:
        self._loop = loop
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._pressed = event.position().x()

    def mouseReleaseEvent(self, event):
        if self._pressed is None:
            return
        start, end = sorted((self._pressed, event.position().x()))
        self._pressed = None
        if end - start < DRAG:
            self.seeked.emit(self._fraction(end))
        else:
            self.selected.emit(self._fraction(start), self._fraction(end))

    def mouseMoveEvent(self, event):
        if self._pressed is not None and abs(event.position().x() - self._pressed) >= DRAG:
            start, end = sorted((self._pressed, event.position().x()))
            self.set_loop((self._fraction(start), self._fraction(end)))

    def _fraction(self, x: float) -> float:
        return min(max(x / self.width(), 0.0), 1.0)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setPen(Qt.NoPen)
        step, count = 3, self.width() // 3
        if not count:
            return
        if self._loop:
            left, right = (x * self.width() for x in self._loop)
            painter.setBrush(QColor(255, 255, 255, 28))
            painter.drawRect(QRectF(left, 0, right - left, self.height()))
            painter.setBrush(QColor("#8ab4f8"))
            for x in (left, right - 2):
                painter.drawRect(QRectF(x, 0, 2, self.height()))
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
        self.name = QLabel(str(title))
        self.name.setFixedWidth(72)
        self.name.setStyleSheet(f"color: {color}; font-weight: 600;")
        self.wave = Waveform(heights, color)
        self.mute = QPushButton(tr("Silenciar", "Mute"))
        self.solo = QPushButton(tr("Solo", "Solo"))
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
        for button, action in ((self.mute, tr("Silenciar", "Mute")),
                               (self.solo, tr("Escuchar solo", "Solo"))):
            button.setCheckable(True)
            button.setFocusPolicy(Qt.TabFocus)
            button.setAccessibleName(f"{action}: {title}")
            button.toggled.connect(self.changed)
            layout.addWidget(button)
        self.mute.setObjectName("mute")
        self.solo.setObjectName("solo")
        self.volume.setAccessibleName(f"{tr('Volumen', 'Volume')}: {title}")
        self.volume.valueChanged.connect(lambda v: self.percent.setText(f"{v} %"))
        self.volume.valueChanged.connect(self.changed)
        layout.addWidget(self.volume)
        layout.addWidget(self.percent)
