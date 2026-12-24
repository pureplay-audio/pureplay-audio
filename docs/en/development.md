# Development

[Español](../es/desarrollo.md) · [Back to start](../../README.en.md)

## Set up the environment

You need 64-bit Python, version 3.12 or later. The automated tests use 3.12.

```
git clone https://github.com/pureplay-audio/pureplay-audio
cd pureplay-audio
python -m venv .venv
```

Activate the environment with `.venv\Scripts\activate` on Windows or `source .venv/bin/activate`
on Linux and macOS. Then:

```
pip install -e .[dev]
pureplay-ventana
```

Linux also needs PortAudio and Qt's graphics libraries. On Ubuntu 24.04:

```
sudo apt install libportaudio2 libegl1 libgl1 libxkbcommon0 libdbus-1-3 libfontconfig1 libxcb-cursor0
```

Dependencies are pinned to exact versions in `pyproject.toml`: they are the ones used to
validate the engine. Changing one means repeating the tests, including those with the real
models.

## Command line

It uses the same engine and the same library as the window. Its commands and messages are in
Spanish.

| Command | What it does |
| --- | --- |
| `pureplay perfiles` | lists the models and the profiles of each one |
| `pureplay bajar-modelos` | shows the terms of use and downloads both models, **without asking for confirmation** |
| `pureplay separar song.mp3` | splits the song and saves it to the library |
| `pureplay exportar song.mp3 --perfil bass` | exports a profile to WAV |

Unlike the window, `separar` and `exportar` do not download the models: run `bajar-modelos`
first. By using them you accept the same conditions, which are in the
[README](../../README.en.md#license).

`exportar` takes either a profile or a custom mix, not both:

```
pureplay exportar song.mp3 --perfil todos
pureplay exportar song.mp3 --perfil trio --modelo htdemucs_6s
pureplay exportar song.mp3 --silenciar vocals bass --volumen other=0.5
```

| Option | Values |
| --- | --- |
| `--modelo` (model) | `htdemucs` (4 tracks, the default) or `htdemucs_6s` (6 tracks) |
| `--perfil` (profile) | `vocals`, `bass`, `drums`, `other`, `guitar`, `piano`, `groove`, `karaoke`, `trio` or `todos` (all) |
| `--silenciar` (mute), `--solo` | one or more tracks |
| `--volumen` (volume) | `track=value`, from 0 to 2; 1 is the original volume |
| `--salida` (output) | destination folder; `output` by default |
| `--biblioteca` (library) | another folder for the split songs |

`guitar`, `piano` and `trio` need `--modelo htdemucs_6s`. Single-instrument profiles produce two
files: the track alone and the song without it.

The program returns 0 on success, 1 on an expected error, 2 if the arguments are invalid and 130
if it was cancelled.

### Environment variables

| Variable | Purpose |
| --- | --- |
| `PUREPLAY_DATA` | use another data folder, for example to keep tests apart from your songs |
| `PUREPLAY_FFMPEG` | path to ffmpeg, if it is not in the `PATH` |

Without `PUREPLAY_DATA`, data goes to `%LOCALAPPDATA%\PurePlay` on Windows,
`~/Library/Application Support/PurePlay` on macOS and `~/.local/share/PurePlay` on Linux.

## Tests

```
pytest
```

- Most of them use a small untrained model. They check the full path, not the sound quality.
- The network is blocked: if the code tries to connect, the test fails.
- Tests marked `model` use the real models and are skipped if those are not downloaded. To
  include them, run `pureplay bajar-modelos` first.
- The M4A test is skipped if ffmpeg is missing.

There is no automated test for separation quality or for how playback sounds. Those have to be
listened to.

## Build the installer

You need Windows and [Inno Setup 6](https://jrsoftware.org/isinfo.php), with `ISCC` in the
`PATH`.

```
pip install -e .[dev,package]
pyinstaller --noconfirm packaging/pureplay.spec
ISCC /DVersion=2.0.0.dev4 packaging\instalador.iss
```

PyInstaller builds the `dist\PurePlay Audio` folder and Inno Setup turns it into
`dist\PurePlay-Audio-Setup.exe`. Replace the version with the one in `pyproject.toml`.

It ships as a folder rather than a single `.exe` so that the LGPL libraries remain replaceable
files. See [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md) (in Spanish).

### What GitHub Actions checks

`.github/workflows/windows.yml` runs on every pull request and on every push to `main` or an
`etapa-*` branch. It first runs the tests and builds the installer. Then, on another machine, it:

1. installs without administrator rights;
2. splits a synthetic song, downloading the models;
3. repeats the split with the network blocked for the program;
4. installs over the top, uninstalls, and checks that the songs are still there.

To run the package check by hand:

```
"PurePlay Audio.exe" --autoprueba song.wav results-folder
```

It leaves screenshots and a `resultado.txt`. It downloads the models without asking.

## Publish a version

1. Update the version in `pyproject.toml` and in `src/pureplay/__init__.py`. They must match.
2. Fill in [CHANGELOG.md](../../CHANGELOG.md), in both languages.
3. Check that GitHub Actions finished successfully.
4. Install the result on a real computer and listen to a song from start to finish.
5. Create the release on GitHub with the installer attached, keeping its name because the website
   links to it, and its SHA-256
   (`certutil -hashfile PurePlay-Audio-Setup.exe SHA256`). The tag must be `v` and the number,
   as in `v2.0.0`, and it cannot be a draft or a pre-release: otherwise the app will not announce
   it.

Version 2.0 has further conditions: a 4-minute song is split in under 10 minutes on an 8 GB
computer, the app works offline once the models are downloaded, three musicians manage to
practise without help, and no test fails.

## v1.0 code

`legacy/` keeps the v1.0 script and PyInstaller configuration for reference. They are neither
used nor maintained.
