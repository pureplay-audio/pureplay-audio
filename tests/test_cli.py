import pytest
import soundfile as sf

from pureplay import cli


@pytest.fixture
def run(tmp_path, song_wav, tiny_model):
    song = tmp_path / "Canción ñ.wav"
    sf.write(song, song_wav.T, 44100)

    def run(*args):
        return cli.main(["exportar", str(song), "--biblioteca", str(tmp_path / "bib"),
                         "--salida", str(tmp_path / "out"), *args])

    run.names = lambda: {p.name for p in (tmp_path / "out").glob("*")}
    return run


def test_all_profiles_in_one_go(run):
    assert run("--perfil", "todos") == 0
    assert run.names() == {f"Canción ñ_{x}.wav" for x in (
        "vocals_solo", "vocals_acompañar", "bass_solo", "bass_acompañar", "drums_solo",
        "drums_acompañar", "other_solo", "other_acompañar", "groove", "karaoke")}


def test_custom_mix(run):
    assert run("--silenciar", "vocals", "bass", "--volumen", "other=0.4") == 0
    assert run.names() == {"Canción ñ_mezcla.wav"}


@pytest.mark.parametrize("args", [
    [], ["--perfil", "nada"], ["--perfil", "guitar"], ["--silenciar", "guitar"],
    ["--perfil", "bass", "--solo", "bass"],
])
def test_bad_requests_fail_before_separating(run, args, monkeypatch, capsys):
    monkeypatch.setattr(cli, "_get_song", None)
    assert run(*args) == 1
    assert "Error:" in capsys.readouterr().err


def test_downloading_shows_the_terms(monkeypatch, capsys):
    monkeypatch.setattr(cli.models, "is_installed", lambda _: True)
    assert cli.main(["bajar-modelos"]) == 0
    assert "no con fines comerciales" in capsys.readouterr().out
