import hashlib
import io
import time
from types import SimpleNamespace

import numpy as np
import pytest
import soundfile as sf
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QFontDatabase
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QMessageBox, QPushButton

from pureplay import audio, downloads, mixer, models, profiles, separator, updates
from pureplay.errors import Cancelled
from pureplay.gui import settings, style
from pureplay.gui.window import Window


@pytest.fixture(scope="session")
def app():
    return QApplication.instance() or QApplication([])


def wait(app, condition, seconds=30):
    limit = time.monotonic() + seconds
    while not condition():
        app.processEvents()
        time.sleep(0.005)
        assert time.monotonic() < limit, "la ventana no respondió"


@pytest.fixture
def window(app, tmp_path, monkeypatch, tiny_model):
    monkeypatch.setenv("PUREPLAY_DATA", str(tmp_path / "datos"))
    monkeypatch.setattr(models, "is_installed", lambda model_id: True)
    w = Window()
    w.show()
    yield w
    w.close()


@pytest.fixture
def song_file(tmp_path, song_wav):
    path = tmp_path / "Tema ñ.wav"
    sf.write(path, song_wav.T, 44100)
    return path


@pytest.fixture
def loaded(app, window, song_file):
    window.open(song_file)
    wait(app, lambda: not window.task)
    assert window.song, window.message.text()
    return window


def heard(window):
    return {n for n, g in window.mix().gains(window.rows).items() if g}


def test_opens_a_song_with_everything_sounding(loaded):
    assert loaded.pages.currentIndex() == 2
    assert heard(loaded) == set(loaded.rows) == {"vocals", "drums", "bass", "other"}


def test_every_profile_button_changes_what_is_heard(loaded, monkeypatch):
    monkeypatch.setattr(separator, "separate", None)  # cambiar de perfil no vuelve a separar
    everything = set(loaded.rows)
    for profile in profiles.available(loaded.rows):
        loaded.profile_buttons[profile.id].click()
        for view in profile.views:
            if len(profile.views) > 1:
                loaded.view_buttons[view].click()
            expected = set(profile.stems)
            assert heard(loaded) == (expected if view == profiles.ONLY else everything - expected)
    loaded.profile_buttons["todo"].click()
    assert heard(loaded) == everything


def test_mixing_by_hand_and_exporting_what_is_heard(app, loaded, tmp_path):
    loaded.rows["vocals"].mute.click()
    loaded.rows["other"].volume.setValue(40)
    assert loaded.export_name() == "Tema ñ - mezcla.wav"
    assert not any(b.isChecked() for b in loaded.profile_buttons.values())
    loaded.export(tmp_path / "salida.wav")
    wait(app, lambda: not loaded.task)
    expected = mixer.render(loaded.song.load_stems(), mixer.Mix({"other": 0.4}, {"vocals"}))
    expected *= min(1.0, 0.98 / np.abs(expected).max())
    np.testing.assert_allclose(audio.load(tmp_path / "salida.wav")[:, 800:], expected[:, 800:], atol=1e-5)


def drag(wave, start, end):
    y = wave.height() // 2
    points = [QPoint(round(x * wave.width()), y) for x in (start, (start + end) / 2, end)]
    QTest.mousePress(wave, Qt.LeftButton, pos=points[0])
    QTest.mouseMove(wave, points[1])
    QTest.mouseRelease(wave, Qt.LeftButton, pos=points[2])


def test_drag_loops_a_passage_and_a_click_outside_leaves_it(loaded):
    wave = loaded.rows["bass"].wave
    drag(wave, 0.75, 0.25)  # también de derecha a izquierda
    start, end = loaded.player.loop
    assert start / loaded.player.frames == pytest.approx(0.25, abs=0.01)
    assert end / loaded.player.frames == pytest.approx(0.75, abs=0.01)
    assert loaded.player.position == pytest.approx(start, abs=1)
    drag(wave, 0.5, 0.5)
    assert loaded.player.loop == (start, end)
    drag(wave, 0.9, 0.9)
    assert loaded.player.loop is None
    assert loaded.player.position / loaded.player.frames == pytest.approx(0.9, abs=0.01)


def test_loop_edges_from_the_current_position(loaded):
    frames = loaded.player.frames
    loaded.player.seek(frames // 4)
    loaded._loop_edge(0)
    assert loaded.player.loop == (frames // 4, frames)
    loaded.player.seek(frames // 2)
    loaded._loop_edge(1)
    assert loaded.player.loop == (frames // 4, frames // 2)
    loaded._loop_edge(0)  # el fragmento nunca queda vacío
    start, end = loaded.player.loop
    assert end - start >= audio.SAMPLE_RATE // 2


def test_exports_the_passage_at_the_chosen_speed(app, loaded, tmp_path):
    loaded.set_loop((44100, 2 * 44100))
    loaded.speed.setValue(10)
    assert loaded.export_name() == "Tema ñ - completa - fragmento - 50%.wav"
    loaded.export(tmp_path / "lento.wav")
    wait(app, lambda: not loaded.task)
    assert audio.load(tmp_path / "lento.wav").shape[1] == pytest.approx(2 * 44100, abs=2)


def test_changing_language_keeps_song_mix_and_practice(loaded):
    loaded.rows["other"].volume.setValue(40)
    loaded.rows["vocals"].mute.click()
    loaded.set_loop((44100, 2 * 44100))
    loaded.speed.setValue(14)
    before = loaded.mix(), loaded.player.loop, loaded.player.speed
    loaded.language_button.click()
    assert (loaded.mix(), loaded.player.loop, loaded.player.speed) == before
    assert loaded.export_button.text() == "Export what I hear"
    assert loaded.speed.value() == 14 and loaded.pages.currentIndex() == 2
    assert settings.load_language() == "en"
    loaded.profile_buttons["bass"].click()
    assert "bar" in loaded.guide.text()


def test_silence_cannot_be_exported(loaded):
    for row in loaded.rows.values():
        row.mute.click()
    assert not loaded.export_button.isEnabled()


def test_bad_file_keeps_the_open_song(app, loaded, tmp_path):
    bad = tmp_path / "roto.mp3"
    bad.write_text("no es audio")
    song = loaded.song
    loaded.open(bad)
    wait(app, lambda: not loaded.task)
    assert loaded.message.isVisible() and loaded.song == song and loaded.pages.currentIndex() == 2


def test_cancelling_a_model_change_keeps_the_song(app, loaded, monkeypatch):
    def slow(model, wav, on_progress, should_cancel):
        while not should_cancel():
            time.sleep(0.005)
        raise Cancelled("")

    monkeypatch.setattr(separator, "separate", slow)
    loaded.model_buttons["htdemucs_6s"].click()
    assert loaded.task
    loaded._cancel()
    wait(app, lambda: not loaded.task)
    assert loaded.model_id == loaded.song.model_id == "htdemucs"
    assert loaded.pages.currentIndex() == 2


def test_cancel_and_close_while_separating(app, window, song_file, monkeypatch):
    def slow(model, wav, on_progress, should_cancel):
        while not should_cancel():
            time.sleep(0.005)
        raise Cancelled("")

    monkeypatch.setattr(separator, "separate", slow)
    window.open(song_file)
    window._cancel()
    wait(app, lambda: not window.task)
    assert window.pages.currentIndex() == 0 and not window.message.isVisible()
    window.open(song_file)
    window.close()  # no debe trabarse ni dejar el hilo corriendo
    assert window.task.isFinished()


def test_asks_before_downloading_and_accepts_no(window, song_file, monkeypatch):
    monkeypatch.setattr(models, "is_installed", lambda model_id: False)
    monkeypatch.setattr(window, "confirm_download", lambda info: False)
    window.open(song_file)
    assert not window.task and window.pages.currentIndex() == 0


def test_download_only_keeps_the_original_model(tmp_path, monkeypatch):
    monkeypatch.setenv("PUREPLAY_DATA", str(tmp_path))
    info = models.MODELS["htdemucs"]
    monkeypatch.setattr(downloads.urllib.request, "urlopen", lambda *a, **k: io.BytesIO(b"modelo"))
    with pytest.raises(models.ModelError, match="incompleta"):
        downloads.download("htdemucs")
    assert list((tmp_path / "models").iterdir()) == []
    monkeypatch.setitem(models.MODELS, "htdemucs", models.ModelInfo(
        info.id, info.title, info.filename, info.stems, info.note,
        hashlib.sha256(b"modelo").hexdigest(), 6))
    downloads.download("htdemucs")
    assert models.is_installed("htdemucs")


def test_about_shows_what_the_split_took(loaded):
    text = loaded.measure()
    assert "se separó en" in text and "GB" in text
    assert loaded.song.seconds > 0 and loaded.song.memory > 1e7


def test_uses_the_website_font(app):
    style.apply(app)
    assert "Inter" in QFontDatabase.families()
    assert not app.windowIcon().isNull()


def test_waiting_message_says_how_much_is_left(app, window, monkeypatch):
    clock = iter((0, 60))  # un minuto para el primer cuarto
    monkeypatch.setattr("pureplay.gui.window.time", SimpleNamespace(monotonic=lambda: next(clock)))
    release = []

    def work(progress, cancel):
        progress(0.25)
        while not release:
            time.sleep(0.01)

    window._start("", "Afinando el oído...", work, lambda _: None)
    wait(app, lambda: "faltan" in window.progress_note.text())
    assert window.progress_note.text() == "Afinando el oído... faltan unos 3 minutos."
    release.append(True)
    wait(app, lambda: not window.task)


def test_new_version_line_can_be_dismissed_and_survives_the_language(app, window, monkeypatch):
    monkeypatch.setattr(updates, "newer_version", lambda: "9.1")
    window.check_version()
    wait(app, lambda: window.new_version)
    window.language_button.click()
    app.processEvents()
    assert window.version_bar.isVisible() and "9.1" in window.version_text.text()
    window.version_bar.findChildren(QPushButton)[1].click()
    assert not window.version_bar.isVisible()


def test_unchecking_the_box_stops_asking(window, monkeypatch):
    asked = []
    monkeypatch.setattr(updates, "newer_version", lambda: asked.append(1))
    monkeypatch.setattr(QMessageBox, "exec", lambda box: box.checkBox().click())
    assert settings.load_check_updates()
    window._about()
    window.check_version()
    window.language_button.click()  # guardar otra preferencia no pisa esta
    time.sleep(0.1)
    assert not settings.load_check_updates() and not asked
