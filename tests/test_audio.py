import shutil
import subprocess

import numpy as np
import pytest
import soundfile as sf

from pureplay import audio
from pureplay.errors import AudioError


def test_mono_at_other_rate_becomes_stereo_44100(tmp_path):
    t = np.arange(48000) / 48000
    sf.write(tmp_path / "a.wav", 0.5 * np.sin(2 * np.pi * 440 * t), 48000)
    wav = audio.load(tmp_path / "a.wav")
    assert wav.shape == (2, 44100) and wav.dtype == np.float32
    np.testing.assert_array_equal(wav[0], wav[1])
    assert np.argmax(np.abs(np.fft.rfft(wav[0]))) == 440
    assert np.abs(wav[0, 1000:-1000]).max() == pytest.approx(0.5, abs=0.01)


@pytest.mark.parametrize("ext", ["flac", "mp3", "ogg"])
def test_common_formats_do_not_need_ffmpeg(tmp_path, song_wav, ext, monkeypatch):
    monkeypatch.setenv("PATH", "")
    sf.write(tmp_path / f"a.{ext}", song_wav.T, 44100)
    wav = audio.load(tmp_path / f"a.{ext}")
    assert abs(wav.shape[1] - song_wav.shape[1]) < 2500


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="sin ffmpeg")
def test_m4a_uses_ffmpeg(tmp_path, song_wav):
    sf.write(tmp_path / "a.wav", song_wav.T, 44100)
    subprocess.run(["ffmpeg", "-v", "error", "-i", tmp_path / "a.wav", tmp_path / "a.m4a"],
                   check=True)
    assert audio.load(tmp_path / "a.m4a").shape[0] == 2


def test_unreadable_files_give_a_clear_error(tmp_path):
    (tmp_path / "nota.txt").write_text("hola")
    sf.write(tmp_path / "vacio.wav", np.zeros((0, 2)), 44100)
    sf.write(tmp_path / "surround.wav", np.zeros((100, 6)), 44100)
    for name in ("nota.txt", "vacio.wav", "surround.wav", "no_existe.wav"):
        with pytest.raises(AudioError):
            audio.load(tmp_path / name)


def test_save_only_lowers_volume_when_it_would_clip(tmp_path):
    quiet = np.full((2, 100), 0.5, np.float32)
    assert audio.save(tmp_path / "a.wav", quiet) == 1.0
    np.testing.assert_allclose(audio.load(tmp_path / "a.wav"), quiet, atol=1e-6)
    assert audio.save(tmp_path / "b.wav", quiet * 3) < 1.0
    assert np.abs(audio.load(tmp_path / "b.wav")).max() == pytest.approx(0.98, abs=1e-4)


def test_failed_save_leaves_nothing_behind(tmp_path, monkeypatch):
    def fail(path, *args, **kwargs):
        path.write_bytes(b"a medias")
        raise OSError("disco lleno")

    monkeypatch.setattr(sf, "write", fail)
    with pytest.raises(OSError):
        audio.save(tmp_path / "a.wav", np.zeros((2, 10), np.float32))
    assert list(tmp_path.iterdir()) == []
