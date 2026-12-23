import hashlib
import io
import time

import numpy as np
import pytest
import soundfile as sf
from PySide6.QtWidgets import QApplication

from pureplay import audio, downloads, mixer, models, profiles, separator
from pureplay.errors import Cancelled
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
    assert heard(loaded) == set(loaded.stems) == {"vocals", "drums", "bass", "other"}


def test_every_profile_button_changes_what_is_heard(loaded, monkeypatch):
    monkeypatch.setattr(separator, "separate", None)  # cambiar de perfil no vuelve a separar
    everything = set(loaded.stems)
    for profile in profiles.available(loaded.stems):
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
    expected = mixer.render(loaded.stems, mixer.Mix({"other": 0.4}, {"vocals"}))
    expected *= min(1.0, 0.98 / np.abs(expected).max())
    np.testing.assert_allclose(audio.load(tmp_path / "salida.wav"), expected, atol=1e-5)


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
