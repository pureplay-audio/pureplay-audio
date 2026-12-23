"""Ventana principal: abrir una canción, elegir un perfil, mezclar y exportar."""

import math
import time
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QButtonGroup, QFileDialog, QFrame, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
    QProgressBar, QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)

from .. import __version__, audio, downloads, mixer, models, paths, profiles
from ..cli import safe_name
from ..errors import PurePlayError
from ..library import Library
from .player import Player
from .task import Task
from .widgets import STEMS, StemRow, peaks

DEFAULT_MODEL = "htdemucs"
EVERYTHING = "todo"
VIEW_TITLES = {profiles.ONLY: "Escuchar solo", profiles.PLAYALONG: "Tocar encima"}
FILE_FILTER = "Audio (*.mp3 *.wav *.flac *.ogg *.m4a);;Todos los archivos (*)"


def clock(frames: float) -> str:
    seconds = int(frames / audio.SAMPLE_RATE)
    return f"{seconds // 60}:{seconds % 60:02d}"


def label(text: str = "", name: str = "") -> QLabel:
    widget = QLabel(text)
    widget.setObjectName(name)
    widget.setWordWrap(True)
    return widget


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PurePlay")
        self.resize(1040, 720)
        self.setMinimumSize(820, 560)
        self.setAcceptDrops(True)
        self.library = Library(paths.library_dir())
        self.path: Path | None = None
        self.song = None
        self.stems = {}
        self.player: Player | None = None
        self.rows: dict[str, StemRow] = {}
        self.task: Task | None = None
        self.profile = EVERYTHING
        self.view = profiles.ONLY

        self.message = label()
        self.message.hide()
        self.pages = QStackedWidget()
        self.pages.addWidget(self._build_welcome())
        self.pages.addWidget(self._build_progress())
        self.pages.addWidget(self._build_song())

        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(24, 18, 24, 20)
        layout.setSpacing(14)
        layout.addLayout(self._build_header())
        layout.addWidget(self.message)
        layout.addWidget(self.pages, 1)
        self.setCentralWidget(root)
        root.setFocusPolicy(Qt.StrongFocus)
        root.setFocus()

        self.timer = QTimer(self, interval=33)
        self.timer.timeout.connect(self._tick)
        self.timer.start()

    # --- Armado -----------------------------------------------------------

    def _build_header(self):
        self.model_buttons = {}
        group = QButtonGroup(self)
        for info in models.MODELS.values():
            button = QPushButton(info.title, checkable=True, focusPolicy=Qt.TabFocus)
            button.setToolTip(info.note)
            button.clicked.connect(self._model_chosen)
            group.addButton(button)
            self.model_buttons[info.id] = button
        self.select_model(DEFAULT_MODEL)
        self.open_button = QPushButton("Abrir canción")
        self.open_button.clicked.connect(self._choose_file)
        about = QPushButton("Acerca de", focusPolicy=Qt.TabFocus)
        about.clicked.connect(self._about)
        row = QHBoxLayout()
        row.addWidget(label("PurePlay", "brand"))
        row.addStretch(1)
        row.addWidget(label("Separar en", "muted"))
        for button in self.model_buttons.values():
            row.addWidget(button)
        row.addSpacing(12)
        row.addWidget(self.open_button)
        row.addWidget(about)
        return row

    def _about(self):
        QMessageBox.about(
            self, "Acerca de PurePlay",
            f"<b>PurePlay {__version__}</b><p>Hecho por Nico Ludueña. Código abierto, con "
            "licencia MIT.</p><p>La separación la hace Demucs, de Alexandre Défossez y Meta. "
            "La ventana usa Qt y PySide6, con licencia LGPL-3.0.</p><p>Las licencias de todos "
            "los componentes están en la carpeta <i>licenses</i> y en "
            "<i>THIRD_PARTY_NOTICES.md</i>. No cubren los modelos, que se bajan del servidor "
            "de sus autores.</p>")

    def _build_welcome(self):
        self.drop = QFrame(objectName="drop")
        layout = QVBoxLayout(self.drop)
        layout.setSpacing(12)
        layout.addStretch(1)
        for text, name in (
            ("Arrastrá una canción acá", "big"),
            ("PurePlay la separa en instrumentos para que escuches y practiques cada parte.\n"
             "Todo pasa en tu computadora: la canción no se sube a ningún lado.", "muted"),
        ):
            line = label(text, name)
            line.setAlignment(Qt.AlignCenter)
            line.setMinimumWidth(640)
            layout.addWidget(line, alignment=Qt.AlignHCenter)
        button = QPushButton("Elegir un archivo", objectName="primary")
        button.clicked.connect(self._choose_file)
        layout.addWidget(button, alignment=Qt.AlignHCenter)
        layout.addStretch(1)
        return self.drop

    def _build_progress(self):
        page = QWidget()
        self.progress_title = label("", "big")
        self.progress_note = label("", "muted")
        self.progress_bar = QProgressBar(textVisible=False)
        self.progress_bar.setFixedWidth(460)
        cancel = QPushButton("Cancelar")
        cancel.clicked.connect(self._cancel)
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.addStretch(1)
        for widget in (self.progress_title, self.progress_bar, self.progress_note, cancel):
            layout.addWidget(widget, alignment=Qt.AlignHCenter)
        for text in (self.progress_title, self.progress_note):
            text.setAlignment(Qt.AlignCenter)
            text.setMinimumWidth(640)
        layout.addStretch(1)
        return page

    def _build_song(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)
        self.title = label("", "title")
        layout.addWidget(self.title)

        panel = QFrame(objectName="panel")
        box = QVBoxLayout(panel)
        box.setContentsMargins(16, 14, 16, 14)
        box.setSpacing(12)
        self.profile_row = QHBoxLayout()
        self.profile_row.setSpacing(6)
        box.addLayout(self.profile_row)
        line = QHBoxLayout()
        line.setSpacing(6)
        self.description = label("", "muted")
        line.addWidget(self.description, 1)
        self.view_buttons = {}
        group = QButtonGroup(self)
        for view, text in VIEW_TITLES.items():
            button = QPushButton(text, checkable=True, focusPolicy=Qt.TabFocus)
            button.clicked.connect(lambda _, v=view: self.apply_profile(self.profile, v))
            group.addButton(button)
            self.view_buttons[view] = button
            line.addWidget(button)
        box.addLayout(line)
        layout.addWidget(panel)

        panel = QFrame(objectName="panel")
        self.rows_box = QVBoxLayout(panel)
        self.rows_box.setContentsMargins(16, 10, 16, 10)
        layout.addWidget(panel, 1)

        bar = QHBoxLayout()
        bar.setSpacing(12)
        self.play_button = QPushButton("Reproducir", objectName="primary")
        self.play_button.setMinimumWidth(110)
        self.play_button.setToolTip("También con la barra espaciadora")
        self.play_button.clicked.connect(self.toggle_play)
        restart = QPushButton("Volver al inicio")
        restart.clicked.connect(lambda: self._seek(0.0))
        self.time = label("", "muted")
        self.time.setMinimumWidth(110)
        self.export_button = QPushButton("Exportar lo que escucho")
        self.export_button.clicked.connect(self._choose_export)
        for widget in (self.play_button, restart, self.time):
            bar.addWidget(widget)
            widget.setFocusPolicy(Qt.TabFocus if widget is not self.time else Qt.NoFocus)
        bar.addStretch(1)
        bar.addWidget(self.export_button)
        layout.addLayout(bar)
        return page

    # --- Abrir y separar --------------------------------------------------

    def dragEnterEvent(self, event):
        urls = event.mimeData().urls()
        if not self._busy() and len(urls) == 1 and urls[0].isLocalFile():
            event.acceptProposedAction()
            self._highlight(True)

    def dragLeaveEvent(self, event):
        self._highlight(False)

    def dropEvent(self, event):
        self._highlight(False)
        path = Path(event.mimeData().urls()[0].toLocalFile())
        event.acceptProposedAction()
        # Fuera del evento: si hay que preguntar algo, el explorador quedaría trabado.
        QTimer.singleShot(0, lambda: self.open(path))

    def _highlight(self, over: bool):
        self.drop.setProperty("over", over)
        self.drop.style().polish(self.drop)

    def _choose_file(self):
        name, _ = QFileDialog.getOpenFileName(self, "Elegir canción", "", FILE_FILTER)
        if name:
            self.open(Path(name))

    @property
    def model_id(self) -> str:
        """El modelo elegido arriba a la derecha."""
        return next(m for m, button in self.model_buttons.items() if button.isChecked())

    def select_model(self, model_id: str):
        self.model_buttons[model_id].setChecked(True)

    def _model_chosen(self):
        if self.song and self.model_id != self.song.model_id:
            self.open(self.path)

    def open(self, path: Path):
        """Abre una canción: la separa, o la recupera si ya estaba separada."""
        if self._busy():
            return
        model_id = self.model_id
        self._show_message("")
        if models.is_installed(model_id):
            self._separate(path, model_id)
        elif self.confirm_download(models.get_info(model_id)):
            self._start(f"Bajando el modelo de {models.get_info(model_id).title}",
                        "Se hace una sola vez. Después PurePlay funciona sin internet.",
                        lambda progress, cancel: downloads.download(model_id, progress, cancel),
                        lambda _: self._separate(path, model_id))
        else:
            self._back()

    def confirm_download(self, info) -> bool:
        box = QMessageBox(self)
        box.setWindowTitle("Falta bajar el modelo")
        box.setText(f"Para separar en {info.title} hace falta un modelo de inteligencia "
                    f"artificial de {info.size / 1e6:.0f} MB.")
        box.setInformativeText(
            "Es Demucs y se baja una sola vez desde el servidor de sus autores. Después, "
            "PurePlay funciona sin internet.\n\nSus autores no definieron la licencia del "
            "modelo: usalo para estudiar y practicar, no con fines comerciales.")
        accept = box.addButton("Bajar", QMessageBox.AcceptRole)
        box.addButton("Ahora no", QMessageBox.RejectRole)
        box.exec()
        return box.clickedButton() is accept

    def _separate(self, path: Path, model_id: str):
        def work(progress, cancel):
            song = self.library.get(path, model_id, progress, cancel)
            stems = song.load_stems()
            return song, stems, {name: peaks(wav) for name, wav in stems.items()}

        self._start(f"Separando {path.stem}",
                    "Puede tardar varios minutos. La próxima vez se abre enseguida.",
                    work, lambda result: self._loaded(path, *result))

    def _loaded(self, path, song, stems, heights):
        self._close_player()
        self.path, self.song, self.stems = path, song, stems
        self.player = Player(stems)
        self.title.setText(path.stem)
        while item := self.rows_box.takeAt(0):
            item.widget().deleteLater()
        self.rows = {}
        top = max(float(h.max()) for h in heights.values()) or 1.0
        for name in STEMS:
            if name in stems:
                row = StemRow(name, heights[name] / top)
                row.changed.connect(self._mixed_by_hand)
                row.wave.seeked.connect(self._seek)
                self.rows[name] = row
                self.rows_box.addWidget(row, 1)
        self._fill_profiles()
        self.apply_profile(EVERYTHING)
        self._back()

    # --- Tareas largas ----------------------------------------------------

    def _busy(self) -> bool:
        return self.task is not None

    def _start(self, title, note, work, on_success):
        if self.player:
            self.player.pause()
        self._set_busy(True)
        self.progress_title.setText(title)
        self.progress_note.setText(note)
        self.progress_bar.setRange(0, 0)  # animada hasta el primer avance
        self.pages.setCurrentIndex(1)
        started = time.monotonic()

        def progress(done):
            self.progress_bar.setRange(0, 1000)
            self.progress_bar.setValue(int(done * 1000))
            elapsed = time.monotonic() - started
            if 0 < done < 1 and elapsed > 5:
                minutes = elapsed / done * (1 - done) / 60
                left = ("Falta menos de un minuto." if minutes < 1
                        else f"Faltan unos {math.ceil(minutes)} minutos.")
                self.progress_note.setText(f"{note}\n{left}")

        def finish(then):
            def slot(*args):
                self.task = None
                self._set_busy(False)
                then(*args)
            return slot

        self.task = task = Task(self, work)
        task.progress.connect(progress)
        task.succeeded.connect(finish(on_success))
        task.failed.connect(finish(lambda text: (self._show_message(text, error=True),
                                                 self._back())))
        task.cancelled.connect(finish(self._back))
        task.finished.connect(task.deleteLater)
        task.start()

    def _set_busy(self, busy: bool):
        self.open_button.setEnabled(not busy)
        for button in self.model_buttons.values():
            button.setEnabled(not busy)

    def _cancel(self):
        if self.task:
            self.progress_note.setText("Cancelando...")
            self.task.requestInterruption()

    def _back(self):
        """Vuelve a la canción abierta, o al inicio si no hay ninguna."""
        if self.song:
            self.select_model(self.song.model_id)
        self.pages.setCurrentIndex(2 if self.song else 0)
        self.centralWidget().setFocus()

    def _show_message(self, text: str, error: bool = False):
        self.message.setObjectName("error" if error else "info")
        self.message.style().polish(self.message)
        self.message.setText(text)
        self.message.setVisible(bool(text))

    # --- Perfiles y mezcla ------------------------------------------------

    def _fill_profiles(self):
        while item := self.profile_row.takeAt(0):
            if item.widget():
                item.widget().deleteLater()
        self.profile_buttons = {}
        choices = [(EVERYTHING, "Todo")]
        choices += [(p.id, p.title) for p in profiles.available(self.stems)]
        for profile_id, title in choices:
            button = QPushButton(title, checkable=True, focusPolicy=Qt.TabFocus)
            button.clicked.connect(lambda _, p=profile_id: self.apply_profile(p))
            self.profile_buttons[profile_id] = button
            self.profile_row.addWidget(button)
        self.profile_row.addStretch(1)

    def apply_profile(self, profile_id: str, view: str | None = None):
        """Acomoda las pistas según un perfil, sin volver a separar."""
        if profile_id == EVERYTHING:
            views, mix, text = (), mixer.Mix(), "La canción completa."
        else:
            profile = profiles.get(profile_id)
            views, text = profile.views, profile.description
            self.view = view or (self.view if self.view in views else views[0])
            mix = profile.mix(self.view)
        self.profile = profile_id
        for name, row in self.rows.items():
            for widget, value in ((row.mute, name in mix.muted), (row.solo, name in mix.solo)):
                widget.blockSignals(True)
                widget.setChecked(value)
                widget.blockSignals(False)
            row.volume.blockSignals(True)
            row.volume.setValue(100)
            row.volume.blockSignals(False)
            row.percent.setText("100 %")
        for key, button in self.profile_buttons.items():
            button.setChecked(key == profile_id)
        self.description.setText(text)
        for key, button in self.view_buttons.items():
            button.setVisible(len(views) > 1)
            button.setChecked(key == self.view)
        self._update_gains()

    def _mixed_by_hand(self):
        self.profile = None
        for button in self.profile_buttons.values():
            button.setChecked(False)
        for button in self.view_buttons.values():
            button.hide()
        self.description.setText("Mezcla propia.")
        self._update_gains()

    def mix(self) -> mixer.Mix:
        return mixer.Mix(
            volume={n: r.volume.value() / 100 for n, r in self.rows.items()},
            muted={n for n, r in self.rows.items() if r.mute.isChecked()},
            solo={n for n, r in self.rows.items() if r.solo.isChecked()},
        )

    def _update_gains(self):
        gains = self.mix().gains(self.rows)
        self.player.set_gains(gains)
        for name, row in self.rows.items():
            row.wave.set_level(gains[name])
        self.export_button.setEnabled(any(gains.values()))

    # --- Reproducción -----------------------------------------------------

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Space and self.pages.currentIndex() == 2:
            self.toggle_play()
        else:
            super().keyPressEvent(event)

    def toggle_play(self):
        try:
            self.player.pause() if self.player.playing else self.player.play()
        except PurePlayError as error:
            self._show_message(str(error), error=True)

    def _seek(self, progress: float):
        self.player.seek(progress * self.player.frames)

    def _tick(self):
        if not self.player or self.pages.currentIndex() != 2:
            return
        self.play_button.setText("Pausar" if self.player.playing else "Reproducir")
        self.time.setText(f"{clock(self.player.position)} / {clock(self.player.frames)}")
        for row in self.rows.values():
            row.wave.set_progress(self.player.position / self.player.frames)

    def _close_player(self):
        if self.player:
            self.player.close()
            self.player = None

    # --- Exportar ---------------------------------------------------------

    def export_name(self) -> str:
        if self.profile is None:
            suffix = "mezcla"
        elif self.profile == EVERYTHING:
            suffix = "completa"
        else:
            profile = profiles.get(self.profile)
            suffix = profile.title.lower()
            if len(profile.views) > 1:
                suffix = ("solo " if self.view == profiles.ONLY else "sin ") + suffix
        return f"{safe_name(self.path.stem)} - {suffix}.wav"

    def _choose_export(self):
        name, _ = QFileDialog.getSaveFileName(
            self, "Exportar lo que escucho", str(self.path.with_name(self.export_name())),
            "WAV (*.wav);;FLAC (*.flac)")
        if name:
            self.export(Path(name))

    def export(self, target: Path):
        stems, mix = self.stems, self.mix()

        def done(gain):
            note = "" if gain == 1.0 else f" Se bajó el volumen al {gain:.0%} para que no sature."
            self._show_message(f"Listo: {target}.{note}")
            self._back()

        self._show_message("")
        self._start("Exportando", target.name,
                    lambda *_: audio.save(target, mixer.render(stems, mix)), done)

    def closeEvent(self, event):
        if self.task:
            task = self.task
            task.disconnect(self)
            task.requestInterruption()
            self.hide()
            task.wait()
        self._close_player()
        super().closeEvent(event)
