import numpy as np
import pytest
import soundfile as sf

from pureplay import models, separator
from pureplay.errors import Cancelled, ModelError
from pureplay.library import Library


@pytest.fixture
def song_file(tmp_path, song_wav):
    path = tmp_path / "Canción ñandú.wav"
    sf.write(path, song_wav.T, 44100, subtype="FLOAT")
    return path


def test_separation_is_repeatable_and_reports_progress(tiny_model, song_wav):
    seen = []
    first = separator.separate(tiny_model, song_wav, seen.append)
    second = separator.separate(tiny_model, song_wav)
    assert set(first) == set(tiny_model.sources)
    for name in first:
        assert first[name].shape == song_wav.shape
        np.testing.assert_array_equal(first[name], second[name])
    assert seen == sorted(seen) and len(seen) > 1 and seen[-1] == 1.0


def test_silence_does_not_break(tiny_model):
    out = separator.separate(tiny_model, np.zeros((2, 44100), np.float32))
    assert all(np.isfinite(s).all() for s in out.values())


def test_song_is_separated_only_once(tiny_model, tmp_path, song_file, song_wav, monkeypatch):
    library = Library(tmp_path / "biblioteca")
    expected = separator.separate(tiny_model, song_wav)
    song = library.get(song_file, "htdemucs")
    assert song.title == "Canción ñandú"
    for name, stem in song.load_stems().items():
        np.testing.assert_allclose(stem, expected[name], atol=1e-6 * song.scale)

    monkeypatch.setattr(separator, "separate", None)  # si se volviera a llamar, falla
    renamed = song_file.rename(tmp_path / "otro nombre.wav")
    assert library.get(renamed, "htdemucs") == song
    assert library.find(renamed, "htdemucs_6s") is None


def test_cancel_leaves_no_partial_song(tiny_model, tmp_path, song_file):
    library = Library(tmp_path / "biblioteca")
    calls = iter([False, False, False] + [True] * 99)
    with pytest.raises(Cancelled):
        library.get(song_file, "htdemucs", should_cancel=lambda: next(calls))
    assert library.find(song_file, "htdemucs") is None


def test_damaged_song_is_separated_again(tiny_model, tmp_path, song_file):
    library = Library(tmp_path / "biblioteca")
    song = library.get(song_file, "htdemucs")
    (song.folder / "bass.flac").write_bytes(b"roto")
    assert library.find(song_file, "htdemucs") is None
    assert library.get(song_file, "htdemucs").load_stems()["bass"].shape[1] == song.frames
    assert [p.name for p in library.root.iterdir()] == [song.folder.name]


def test_missing_or_modified_model_is_reported(tmp_path, monkeypatch):
    monkeypatch.setenv("PUREPLAY_DATA", str(tmp_path))
    (tmp_path / "models").mkdir()
    with pytest.raises(ModelError, match="Falta"):
        models.load("htdemucs")
    (tmp_path / "models" / models.MODELS["htdemucs"].filename).write_bytes(b"otra cosa")
    with pytest.raises(ModelError, match="dañado"):
        models.load("htdemucs")
