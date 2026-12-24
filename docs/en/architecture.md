# Architecture

[Español](../es/arquitectura.md) · [Back to start](../../README.en.md)

The central decision is to **split once and mix many times**. Splitting is the expensive part:
it takes minutes and a lot of memory. So the result is saved, and everything else (profiles,
volumes, speed, looping and exporting) works on the tracks that were already split.

## The path of a song

```mermaid
flowchart LR
    A[Audio file] --> B[audio<br>stereo, 44.1 kHz]
    B --> C[separator<br>Demucs on CPU]
    M[(models<br>verified)] --> C
    C --> L[(library<br>FLAC tracks)]
    L --> X[mixer and stretch]
    P[profiles] --> X
    X --> R[Live playback]
    X --> E[Export]
```

## Modules

Everything is in `src/pureplay/`. Comments and docstrings are in Spanish.

| Module | Responsibility |
| --- | --- |
| `audio.py` | read any input as 44.1 kHz stereo and save at 24 bits |
| `models.py` | model catalogue, verification and loading from disk; never uses the network |
| `downloads.py` | download the models |
| `updates.py` | ask GitHub for the latest version number; downloads nothing |
| `separator.py` | run Demucs, with progress and cancellation |
| `library.py` | save and retrieve split songs |
| `mixer.py` | work out each track's gain: volume, mute and solo |
| `profiles.py` | profiles and practice guides; they are data, not processing |
| `stretch.py` | slow down without changing the pitch |
| `gui/player.py` | mix live inside the audio thread |
| `gui/window.py`, `gui/widgets.py` | the window and its parts |
| `gui/task.py` | long jobs on another thread, so the window never freezes |
| `cli.py` | command line on top of the same engine |
| `i18n.py` | Spanish and English texts, side by side in the code |

The engine does not depend on the window. PySide6, the only interface library, is used only
inside `gui/`.

## Decisions

### Models kept out of the installer

The authors of Demucs have not defined a license for the trained models, so PurePlay Audio does
not distribute them. They are downloaded once from the original server, and the window asks
first.

Loading a PyTorch `.th` file can execute code. That is why each model is checked against a
SHA-256 fixed in the code, both when downloaded and every time it is loaded. If it does not
match, it is not used.

### Same file, same result

Demucs can shift the input at random to gain a little quality. PurePlay Audio turns that off
(`shifts=0`), so repeating a split on the same computer gives the same result. It is not
guaranteed to be bit-for-bit identical across different processors.

### A library keyed by content

Each library folder is named after the file's SHA-256, the model and a format version. Renaming
a song therefore does not force a new split, and raising `library.FORMAT` discards old results
when the splitting changes.

Tracks are stored as 24-bit FLAC. A single track can exceed full scale even if the song does
not; in that case all of them are scaled equally and the factor is kept in `cancion.json`.

### Nothing half-written

Downloads, songs and exports are written to a temporary file and renamed at the end. If
something fails or is cancelled, no incomplete file is left looking valid. Opening a saved song
also checks that every track is there and has the right length.

### Slower without repeated hits

The speed change uses WSOLA, which builds the output from short windows that are joined
together. When slowing down, that method tends to double the hits. To avoid it, `stretch.py`
detects each attack, plays it at normal speed and stretches only what lies in between.

If two hits are too close together to protect both, the stronger one wins.

### Exporting matches listening

Playback and export in the window share the same code (`Stretcher`), with the same gains and the
same passage. The difference is how clipping is handled: live playback clips the signal, while
exporting lowers the volume of the whole mix.

### Errors people can understand

Expected errors inherit from `PurePlayError` and carry a message ready to show. Unexpected ones
are logged to `pureplay.log`. In both cases, a song that was open stays open.

### Two uses of the network, and no more

Only `downloads.py` and `updates.py` connect to the internet. The window checks the version when
it opens, in the background, and this can be turned off. It sends no data about the person or
their songs. If it fails, it shows nothing: it never gets in the way of using the app. The command
line does not check.

## Known limits

- **Memory:** every track of the open song is loaded into memory. There is no length limit, so a
  very long recording can exhaust it. In a simulated
  8 GB Windows machine, a 4-minute song used up to 2 GB; this is still to be confirmed on a real
  computer.
- **CPU only:** the graphics card is not used.
- **6 tracks:** adding up the tracks does not exactly rebuild the original song.
- **Percussion:** none of the models in the catalogue separates its instruments.
- **Library:** it grows without limit and cannot be managed from the window yet.
- **Platforms:** the installer is for Windows. The automated tests have been run on Linux, but
  the window has not been used on a real desktop there. Nothing has been tested on macOS.
