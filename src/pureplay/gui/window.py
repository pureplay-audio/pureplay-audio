"""Ventana principal: abrir una canción, elegir un perfil, mezclar, practicar y exportar."""

import math
import threading
import time
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QButtonGroup, QCheckBox, QFileDialog, QFrame, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
    QProgressBar, QPushButton, QSlider, QStackedWidget, QVBoxLayout, QWidget,
)

from .. import __version__, audio, downloads, i18n, mixer, models, paths, profiles, stretch, system, updates
from ..cli import safe_name
from ..errors import PurePlayError
from ..i18n import Text, tr
from ..library import Library
from . import settings
from .player import Player
from .task import Task
from .widgets import STEMS, StemRow, peaks

APP = "PurePlay Audio"
DEFAULT_MODEL = "htdemucs"
EVERYTHING = "todo"
VIEW_TITLES = {
    profiles.ONLY: Text("Escuchar solo", "Listen alone"),
    profiles.PLAYALONG: Text("Tocar encima", "Play along"),
}
WELCOME, PROGRESS, SONG = range(3)
MIN_LOOP = audio.SAMPLE_RATE // 2


def clock(frames: float) -> str:
    seconds = int(frames / audio.SAMPLE_RATE)
    return f"{seconds // 60}:{seconds % 60:02d}"


def label(text: str = "", name: str = "") -> QLabel:
    widget = QLabel(text)
    widget.setObjectName(name)
    widget.setWordWrap(True)
    return widget


def button(text: str, action, name: str = "", checkable: bool = False) -> QPushButton:
    widget = QPushButton(text, objectName=name, checkable=checkable)
    # Sin foco al hacer clic: así la barra espaciadora sigue siendo reproducir.
    widget.setFocusPolicy(Qt.TabFocus)
    widget.clicked.connect(lambda _: action())
    return widget


class Window(QMainWindow):
    version_found = Signal(object)

    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP)
        self.resize(1040, 760)
        self.setMinimumSize(860, 650)
        self.setAcceptDrops(True)
        self.library = Library(paths.library_dir())
        self.path: Path | None = None
        self.song = None
        self.heights = {}
        self.player: Player | None = None
        self.rows: dict[str, StemRow] = {}
        self.task: Task | None = None
        self.profile: str | None = EVERYTHING
        self.view = profiles.ONLY
        self.new_version: str | None = None
        self.version_found.connect(self.show_version)
        self._build()
        self.timer = QTimer(self, interval=33)
        self.timer.timeout.connect(self._tick)
        self.timer.start()

    # --- Armado -----------------------------------------------------------

    def _build(self):
        self.message = label()
        self.message.hide()
        self.pages = QStackedWidget()
        for page in (self._build_welcome(), self._build_progress(), self._build_song()):
            self.pages.addWidget(page)
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(12)
        layout.addLayout(self._build_header())
        layout.addWidget(self._build_version())
        layout.addWidget(self.message)
        layout.addWidget(self.pages, 1)
        self.setCentralWidget(root)
        self.show_version(self.new_version)
        root.setFocusPolicy(Qt.StrongFocus)
        root.setFocus()

    def _build_header(self):
        self.model_buttons = {}
        group = QButtonGroup(self.pages)
        for info in models.MODELS.values():
            choice = button(str(info.title), self._model_chosen, checkable=True)
            choice.setToolTip(str(info.note))
            group.addButton(choice)
            self.model_buttons[info.id] = choice
        self.select_model(DEFAULT_MODEL)
        self.open_button = button(tr("Abrir canción", "Open song"), self._choose_file)
        self.language_button = button(tr("English", "Español"), self._switch_language)
        row = QHBoxLayout()
        row.addWidget(label(APP, "brand"))
        row.addStretch(1)
        row.addWidget(label(tr("Separar en", "Split into"), "muted"))
        for choice in self.model_buttons.values():
            row.addWidget(choice)
        row.addSpacing(12)
        row.addWidget(self.open_button)
        row.addWidget(self.language_button)
        row.addWidget(button(tr("Acerca de", "About"), self._about))
        return row

    def _build_version(self):
        """Línea discreta que aparece solo si hay una versión nueva."""
        self.version_bar = QFrame(objectName="panel")
        row = QHBoxLayout(self.version_bar)
        row.setContentsMargins(16, 6, 8, 6)
        row.setSpacing(8)
        self.version_text = label()
        row.addWidget(self.version_text, 1)
        row.addWidget(button(tr("Ver", "View"),
                             lambda: QDesktopServices.openUrl(QUrl(updates.PAGE))))
        row.addWidget(button(tr("Ahora no", "Not now"), lambda: self.show_version(None)))
        return self.version_bar

    def _build_welcome(self):
        self.drop = QFrame(objectName="drop")
        layout = QVBoxLayout(self.drop)
        layout.setSpacing(12)
        layout.addStretch(1)
        for text, name in (
            (tr("Arrastrá una canción acá", "Drop a song here"), "big"),
            (tr(f"{APP} separa los instrumentos para que escuches y practiques cada parte.\n"
                "Todo pasa en tu computadora: la canción no se sube a ningún lado.",
                f"{APP} separates the instruments so you can listen to and practise each part.\n"
                "Everything happens on your computer: the song is never uploaded."), "muted"),
        ):
            line = label(text, name)
            line.setAlignment(Qt.AlignCenter)
            line.setMinimumWidth(640)
            layout.addWidget(line, alignment=Qt.AlignHCenter)
        layout.addSpacing(8)
        layout.addWidget(button(tr("Elegir un archivo", "Choose a file"), self._choose_file,
                                "primary"), alignment=Qt.AlignHCenter)
        layout.addSpacing(16)
        choices = label("\n".join(f"{m.title}: {m.note}" for m in models.MODELS.values()), "muted")
        choices.setAlignment(Qt.AlignCenter)
        choices.setMinimumWidth(640)
        layout.addWidget(choices, alignment=Qt.AlignHCenter)
        layout.addStretch(1)
        return self.drop

    def _build_progress(self):
        page = QWidget()
        self.progress_title = label("", "big")
        self.progress_note = label("", "muted")
        self.progress_bar = QProgressBar(textVisible=False)
        self.progress_bar.setFixedWidth(460)
        cancel = button(tr("Cancelar", "Cancel"), self._cancel)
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
        layout.setSpacing(12)
        self.title = label("", "title")
        layout.addWidget(self.title)
        layout.addWidget(self._build_profiles())
        panel = QFrame(objectName="panel")
        self.rows_box = QVBoxLayout(panel)
        self.rows_box.setContentsMargins(16, 8, 16, 8)
        self.rows_box.setSpacing(4)
        layout.addWidget(panel, 1)
        layout.addWidget(self._build_practice())
        layout.addLayout(self._build_transport())
        return page

    def _build_profiles(self):
        panel = QFrame(objectName="panel")
        box = QVBoxLayout(panel)
        box.setContentsMargins(16, 12, 16, 12)
        box.setSpacing(10)
        self.profile_row = QHBoxLayout()
        self.profile_row.setSpacing(6)
        box.addLayout(self.profile_row)
        line = QHBoxLayout()
        line.setSpacing(6)
        self.guide = label()
        self.guide.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.guide.setMinimumHeight(52)  # tres renglones: el panel no salta al cambiar de perfil
        line.addWidget(self.guide, 1)
        line.addSpacing(12)
        self.view_buttons = {}
        group = QButtonGroup(self.pages)
        for view, text in VIEW_TITLES.items():
            choice = button(str(text), lambda v=view: self.apply_profile(self.profile, v),
                            checkable=True)
            group.addButton(choice)
            self.view_buttons[view] = choice
            line.addWidget(choice, alignment=Qt.AlignTop)
        box.addLayout(line)
        return panel

    def _build_practice(self):
        panel = QFrame(objectName="panel")
        row = QHBoxLayout(panel)
        row.setContentsMargins(16, 8, 16, 8)
        row.setSpacing(8)
        row.addWidget(label(tr("Velocidad", "Speed")))
        self.speed = QSlider(Qt.Horizontal)
        self.speed.setRange(round(stretch.MIN_SPEED * 20), 20)  # de 5 en 5 %
        self.speed.setPageStep(1)
        self.speed.setValue(20)
        self.speed.setFixedWidth(130)
        self.speed.setAccessibleName(tr("Velocidad", "Speed"))
        self.speed.setToolTip(tr("Más lento, con el mismo tono", "Slower, at the same pitch"))
        self.speed.valueChanged.connect(self._speed_changed)
        self.speed_text = label("100 %")
        self.speed_text.setFixedWidth(48)
        row.addWidget(self.speed)
        row.addWidget(self.speed_text)
        row.addSpacing(16)
        self.loop_text = label("", "muted")
        row.addWidget(self.loop_text, 1)
        for text, tip, action in (
            (tr("Desde acá", "Start here"),
             tr("El fragmento empieza donde está la canción ahora",
                "The passage starts at the current position"),
             lambda: self._loop_edge(0)),
            (tr("Hasta acá", "End here"),
             tr("El fragmento termina donde está la canción ahora",
                "The passage ends at the current position"),
             lambda: self._loop_edge(1)),
        ):
            edge = button(text, action)
            edge.setToolTip(tip)
            row.addWidget(edge)
        self.unloop = button(tr("No repetir", "Stop looping"), lambda: self.set_loop(None))
        row.addWidget(self.unloop)
        return panel

    def _build_transport(self):
        self.play_button = button("", self.toggle_play, "primary")
        self.play_button.setMinimumWidth(110)
        self.play_button.setToolTip(tr("También con la barra espaciadora", "Or press the space bar"))
        self.time = label("", "muted")
        self.time.setMinimumWidth(110)
        self.export_button = button(tr("Exportar lo que escucho", "Export what I hear"),
                                    self._choose_export)
        bar = QHBoxLayout()
        bar.setSpacing(12)
        bar.addWidget(self.play_button)
        bar.addWidget(button(tr("Volver al inicio", "Back to start"), self._restart))
        bar.addWidget(self.time)
        bar.addStretch(1)
        bar.addWidget(self.export_button)
        return bar

    def _about(self):
        box = QMessageBox(self)
        box.setWindowTitle(tr(f"Acerca de {APP}", f"About {APP}"))
        check = QCheckBox(tr("Avisarme cuando haya una versión nueva",
                             "Tell me when there is a new version"))
        check.setChecked(settings.load_check_updates())
        box.setCheckBox(check)
        box.setText(tr(
            f"<b>{APP} {__version__}</b><p>Hecho por Nico Ludueña. Código abierto, con licencia "
            "MIT.</p><p>La separación la hace Demucs, de Alexandre Défossez y Meta. La ventana "
            "usa Qt y PySide6, con licencia LGPL-3.0.</p><p>Las licencias de todos los "
            "componentes están en la carpeta <i>licenses</i> y en <i>THIRD_PARTY_NOTICES.md</i>. "
            "No cubren los modelos, que se bajan del servidor de sus autores.</p>",
            f"<b>{APP} {__version__}</b><p>Made by Nico Ludueña. Open source, MIT license.</p>"
            "<p>Separation is done by Demucs, by Alexandre Défossez and Meta. The window uses Qt "
            "and PySide6, under the LGPL-3.0 license.</p><p>The licenses of all components are in "
            "the <i>licenses</i> folder and in <i>THIRD_PARTY_NOTICES.md</i>. They do not cover "
            "the models, which are downloaded from their authors' server.</p>") + self.measure())
        box.exec()
        if check.isChecked() != settings.load_check_updates():
            settings.save_check_updates(check.isChecked())
            self.show_version(None)
            self.check_version()

    def check_version(self):
        """Pregunta en segundo plano si hay una versión nueva, salvo que el usuario no quiera."""
        def work():
            found = updates.newer_version()
            try:
                self.version_found.emit(found)
            except RuntimeError:
                pass  # la ventana se cerró antes de que llegara la respuesta

        if settings.load_check_updates():
            threading.Thread(target=work, daemon=True).start()

    def show_version(self, version: str | None):
        self.new_version = version
        self.version_text.setText(tr(f"Hay una versión nueva de {APP}: {version}.",
                                     f"There is a new version of {APP}: {version}."))
        self.version_bar.setVisible(bool(version))

    def measure(self) -> str:
        """Cuánto costó separar la canción abierta: sirve para saber en qué equipos anda bien."""
        if not self.song or not self.song.seconds:
            return ""
        length, took = clock(self.song.frames), clock(self.song.seconds * audio.SAMPLE_RATE)
        used, total = (f"{b / 2**30:.1f} GB" for b in (self.song.memory, system.total_memory()))
        return "<p>" + tr(
            f"<b>Medición de esta canción</b><br>Dura {length} y se separó en {took} (min:s), con "
            f"{self.song.model_id}.<br>Memoria: {used} como máximo, de {total} que tiene el equipo.",
            f"<b>This song's measurements</b><br>It lasts {length} and was split in {took} "
            f"(min:s), with {self.song.model_id}.<br>Memory: {used} at most, out of the "
            f"computer's {total}.") + "</p>"

    def _switch_language(self):
        """Rearma la ventana en el otro idioma, sin perder la canción ni la mezcla."""
        i18n.set_language("en" if i18n.language() == "es" else "es")
        settings.save_language(i18n.language())
        model_id = self.model_id
        mix = self.mix() if self.song else None
        self._build()
        self.select_model(model_id)
        if self.song:
            self._show_song()
            self.apply_profile(self.profile, self.view, mix)
            self.speed.setValue(round(self.player.speed * 20))
            self._back()

    # --- Abrir y separar --------------------------------------------------

    def dragEnterEvent(self, event):
        urls = event.mimeData().urls()
        if not self.task and len(urls) == 1 and urls[0].isLocalFile():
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
        name, _ = QFileDialog.getOpenFileName(
            self, tr("Elegir canción", "Choose a song"), "",
            tr("Audio (*.mp3 *.wav *.flac *.ogg);;Todos los archivos (*)",
               "Audio (*.mp3 *.wav *.flac *.ogg);;All files (*)"))
        if name:
            self.open(Path(name))

    @property
    def model_id(self) -> str:
        """El modelo elegido arriba a la derecha."""
        return next(m for m, choice in self.model_buttons.items() if choice.isChecked())

    def select_model(self, model_id: str):
        self.model_buttons[model_id].setChecked(True)

    def _model_chosen(self):
        if self.song and self.model_id != self.song.model_id:
            self.open(self.path)

    def open(self, path: Path):
        """Abre una canción: la separa, o la recupera si ya estaba separada."""
        if self.task:
            return
        model_id = self.model_id
        info = models.get_info(model_id)
        self._show_message("")
        if models.is_installed(model_id):
            self._separate(path, model_id)
        elif self.confirm_download(info):
            self._start(tr(f"Bajando el modelo de {info.title}",
                           f"Downloading the {info.title} model"),
                        tr("Se hace una sola vez.", "This happens only once."),
                        lambda progress, cancel: downloads.download(model_id, progress, cancel),
                        lambda _: self._separate(path, model_id))
        else:
            self._back()

    def confirm_download(self, info) -> bool:
        size = f"{info.size / 1e6:.0f} MB"
        box = QMessageBox(self)
        box.setWindowTitle(APP)
        box.setText(tr(
            f"Para separar en {info.title} hace falta bajar un modelo de inteligencia "
            f"artificial de {size}.",
            f"Splitting into {info.title} requires downloading a {size} AI model."))
        box.setInformativeText(tr(
            "Es Demucs y se baja una sola vez desde el servidor de sus autores. Tus canciones se "
            "procesan en tu computadora: internet se usa solo para bajar los modelos y avisarte "
            "si hay una versión nueva.",
            "It is Demucs, downloaded once from its authors' server. Your songs are processed on "
            "your computer: the internet is used only to download the models and to tell you about "
            "new versions.") + f"\n\n{models.TERMS}")
        accept = box.addButton(tr("Bajar", "Download"), QMessageBox.AcceptRole)
        box.addButton(tr("Ahora no", "Not now"), QMessageBox.RejectRole)
        box.exec()
        return box.clickedButton() is accept

    def _separate(self, path: Path, model_id: str):
        def work(progress, cancel):
            song = self.library.get(path, model_id, progress, cancel)
            stems = song.load_stems()
            return song, {name: peaks(wav) for name, wav in stems.items()}, Player(stems)

        self._start(tr(f"Separando {path.stem}", f"Splitting {path.stem}"),
                    tr("Afinando el oído...", "Tuning our ears..."),
                    work, lambda result: self._loaded(path, *result))

    def _loaded(self, path, song, heights, player):
        self._close_player()
        self.path, self.song, self.heights, self.player = path, song, heights, player
        self._show_song()
        self.apply_profile(EVERYTHING)
        self.speed.setValue(20)
        self._back()

    def _show_song(self):
        """Arma las pistas y los perfiles de la canción abierta."""
        self.title.setText(self.path.stem)
        while item := self.rows_box.takeAt(0):
            item.widget().deleteLater()
        self.rows = {}
        top = max(float(h.max()) for h in self.heights.values()) or 1.0
        for name in STEMS:
            if name in self.heights:
                row = StemRow(name, self.heights[name] / top)
                row.changed.connect(self._mixed_by_hand)
                row.wave.seeked.connect(self._seek)
                row.wave.selected.connect(self._select)
                row.wave.setToolTip(tr("Clic: ir a ese punto. Arrastrar: repetir ese fragmento.",
                                       "Click: go there. Drag: loop that passage."))
                self.rows[name] = row
                self.rows_box.addWidget(row, 1)
        self._fill_profiles()
        self._show_loop()

    # --- Tareas largas ----------------------------------------------------

    def _start(self, title, note, work, on_success):
        if self.player:
            self.player.pause()
        self._set_busy(True)
        self.progress_title.setText(title)
        self.progress_note.setText(note)
        self.progress_bar.setRange(0, 0)  # animada hasta el primer avance
        self.pages.setCurrentIndex(PROGRESS)
        started = time.monotonic()

        def progress(done):
            self.progress_bar.setRange(0, 1000)
            self.progress_bar.setValue(int(done * 1000))
            elapsed = time.monotonic() - started
            if 0 < done < 1 and elapsed > 5:
                minutes = elapsed / done * (1 - done) / 60
                count = math.ceil(minutes)
                left = (tr("falta menos de un minuto.", "less than a minute left.")
                        if minutes < 1 else
                        tr(f"faltan unos {count} minutos.", f"about {count} minutes left."))
                self.progress_note.setText(f"{note} {left}" if note.endswith("...")
                                           else f"{note}\n{left.capitalize()}")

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
        for widget in (self.open_button, self.language_button, *self.model_buttons.values()):
            widget.setEnabled(not busy)

    def _cancel(self):
        if self.task:
            self.progress_note.setText(tr("Cancelando...", "Cancelling..."))
            self.task.requestInterruption()

    def _back(self):
        """Vuelve a la canción abierta, o al inicio si no hay ninguna."""
        if self.song:
            self.select_model(self.song.model_id)
        self.pages.setCurrentIndex(SONG if self.song else WELCOME)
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
        choices = [(EVERYTHING, tr("Todo", "Full song"))]
        choices += [(p.id, str(p.title)) for p in profiles.available(self.heights)]
        for profile_id, title in choices:
            choice = button(title, lambda p=profile_id: self.apply_profile(p), checkable=True)
            self.profile_buttons[profile_id] = choice
            self.profile_row.addWidget(choice)
        self.profile_row.addStretch(1)

    def apply_profile(self, profile_id: str | None, view: str | None = None,
                      mix: mixer.Mix | None = None):
        """Acomoda las pistas según un perfil, sin volver a separar.

        Con `mix` se muestra esa mezcla en vez de la del perfil; `None` es una mezcla propia.
        """
        views, guide, own = (), profiles.FULL_SONG, mixer.Mix()
        if profile_id is None:
            guide = Text("Mezcla propia. Bajá de a poco la pista que estás aprendiendo, hasta "
                         "poder tocarla sin guía.",
                         "Your own mix. Gradually lower the track you are learning until you "
                         "can play it without a guide.")
        elif profile_id != EVERYTHING:
            profile = profiles.get(profile_id)
            views = profile.views
            view = view or self.view
            self.view = view if view in views else views[0]
            guide, own = profile.guide[self.view], profile.mix(self.view)
        self.profile = profile_id
        self._show_mix(mix or own)
        for key, choice in self.profile_buttons.items():
            choice.setChecked(key == profile_id)
        for key, choice in self.view_buttons.items():
            choice.setVisible(len(views) > 1)
            choice.setChecked(key == self.view)
        self.guide.setText(str(guide))
        self._update_gains()

    def _show_mix(self, mix: mixer.Mix):
        for name, row in self.rows.items():
            volume = round(mix.volume.get(name, 1.0) * 100)
            for widget in (row.mute, row.solo, row.volume):
                widget.blockSignals(True)
            row.mute.setChecked(name in mix.muted)
            row.solo.setChecked(name in mix.solo)
            row.volume.setValue(volume)
            for widget in (row.mute, row.solo, row.volume):
                widget.blockSignals(False)
            row.percent.setText(f"{volume} %")

    def _mixed_by_hand(self):
        self.apply_profile(None, mix=self.mix())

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

    # --- Reproducción y práctica ------------------------------------------

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Space and self.pages.currentIndex() == SONG:
            self.toggle_play()
        else:
            super().keyPressEvent(event)

    def toggle_play(self):
        try:
            self.player.pause() if self.player.playing else self.player.play()
        except PurePlayError as error:
            self._show_message(str(error), error=True)

    def _seek(self, fraction: float):
        frame = fraction * self.player.frames
        loop = self.player.loop
        if loop and not loop[0] <= frame < loop[1]:
            self.set_loop(None)  # ir a otra parte es dejar de practicar el fragmento
        self.player.seek(frame)

    def _restart(self):
        self.player.seek(self.player.loop[0] if self.player.loop else 0)

    def _speed_changed(self, value: int):
        self.speed_text.setText(f"{value * 5} %")
        self.player.set_speed(value / 20)

    def set_loop(self, loop: tuple[int, int] | None):
        """Repite un tramo de la canción, en muestras, o deja de repetir."""
        if loop:
            start = min(max(int(loop[0]), 0), max(self.player.frames - MIN_LOOP, 0))
            loop = (start, min(max(int(loop[1]), start + MIN_LOOP), self.player.frames))
        self.player.set_loop(loop)
        self._show_loop()

    def _select(self, start: float, end: float):
        self.set_loop((start * self.player.frames, end * self.player.frames))
        self.player.seek(self.player.loop[0])

    def _loop_edge(self, edge: int):
        here = self.player.position
        start, end = self.player.loop or (0, self.player.frames)
        if edge == 0:
            self.set_loop((here, end if end > here else self.player.frames))
        else:
            self.set_loop((start if start < here else 0, here))

    def _show_loop(self):
        loop = self.player.loop
        for row in self.rows.values():
            row.wave.set_loop(tuple(f / self.player.frames for f in loop) if loop else None)
        self.unloop.setVisible(bool(loop))
        self.loop_text.setText(
            tr(f"Repitiendo de {clock(loop[0])} a {clock(loop[1])}",
               f"Looping {clock(loop[0])} to {clock(loop[1])}") if loop else
            tr("Para repetir un fragmento, arrastrá sobre el dibujo",
               "To loop a passage, drag across the waveform"))

    def _tick(self):
        if not self.player or self.pages.currentIndex() != SONG:
            return
        position = self.player.position
        self.play_button.setText(tr("Pausar", "Pause") if self.player.playing
                                 else tr("Reproducir", "Play"))
        self.time.setText(f"{clock(position)} / {clock(self.player.frames)}")
        for row in self.rows.values():
            row.wave.set_progress(position / self.player.frames)

    def _close_player(self):
        if self.player:
            self.player.close()
            self.player = None

    # --- Exportar ---------------------------------------------------------

    def export_name(self) -> str:
        if self.profile is None:
            suffix = tr("mezcla", "mix")
        elif self.profile == EVERYTHING:
            suffix = tr("completa", "full")
        else:
            profile = profiles.get(self.profile)
            suffix = str(profile.title).lower()
            if len(profile.views) > 1:
                suffix = (tr("solo ", "only ") if self.view == profiles.ONLY
                          else tr("sin ", "no ")) + suffix
        if self.player.loop:
            suffix += tr(" - fragmento", " - passage")
        if self.player.speed < 1:
            suffix += f" - {self.player.speed:.0%}"
        return f"{safe_name(self.path.stem)} - {suffix}.wav"

    def _choose_export(self):
        name, _ = QFileDialog.getSaveFileName(
            self, self.export_button.text(), str(self.path.with_name(self.export_name())),
            "WAV (*.wav);;FLAC (*.flac)")
        if name:
            self.export(Path(name))

    def export(self, target: Path):
        """Guarda la mezcla tal como suena: con su volumen, velocidad y fragmento."""
        player, gains = self.player, self.player.gains
        start, end = player.loop or (0, player.frames)

        def work(progress, cancel):
            return audio.save(target, stretch.render(player.data, player.onsets, gains,
                                                     player.speed, start, end, progress, cancel))

        def done(gain):
            note = "" if gain == 1.0 else tr(
                f" Se bajó el volumen al {gain:.0%} para que no sature.",
                f" Volume was lowered to {gain:.0%} to avoid clipping.")
            self._show_message(tr(f"Listo: {target}.{note}", f"Saved: {target}.{note}"))
            self._back()

        self._show_message("")
        self._start(tr("Exportando", "Exporting"), target.name, work, done)

    def closeEvent(self, event):
        if self.task:
            task = self.task
            task.disconnect(self)
            task.requestInterruption()
            self.hide()
            task.wait()
        self._close_player()
        super().closeEvent(event)
