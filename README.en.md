# PurePlay Audio

[Español](README.md) · **English**

**Split a song into instruments to listen and practise.**

It is free, open source and does all the processing on your computer: the song is never
uploaded.

![PurePlay Audio window with a song split into 4 tracks, the bass muted and a passage on loop](docs/img/ventana-en.png)

**[Download for Windows](https://github.com/pureplay-audio/pureplay-audio/releases/latest/download/PurePlay-Audio-Setup.exe)** ·
[Try the demo on the website](https://pureplay-audio.github.io/en/) · [User guide](docs/en/guide.md)

## What you can do

- **Listen to one part alone**, or play along with the song without it.
- **Make your own mix:** mute tracks, solo them or turn them down while they play.
- **Loop a passage** and slow it down to 50 % without changing the pitch.
- **Follow a guide** in each profile, with what to listen for or how to practise it.
- **Export what you hear** to WAV or FLAC.

Each song is split only once and then saved. Switching profiles is immediate.

## Requirements

| | Minimum | Recommended |
| --- | --- | --- |
| System | Windows 10 (version 1809), 64-bit | Windows 10 or later, 64-bit |
| Memory | 8 GB | 16 GB |
| Graphics card | not needed | not needed |

- **Disk space:** about 600 MB for the app, up to 140 MB for the models and about 200 MB per split
  song.
- **Internet:** to download each model, only once, and to tell you when there is a new version. You
  can turn that notice off.
- **Permissions:** installs without administrator rights.

## What to expect from the separation

An AI model, [Demucs](https://github.com/adefossez/demucs), does the splitting. It is not
perfect: traces of one track can leak into another.

| Mode | Tracks | When to use it |
| --- | --- | --- |
| 4 tracks | vocals, drums, bass, other | it is the most accurate |
| 6 tracks | the same, plus guitar and piano | experimental; the piano often comes out noisy |

It does not split individual percussion instruments. Congas, bongos and other percussion
usually end up together in the drums track.

## Documentation

| If you want to | Read |
| --- | --- |
| install and use the app, or solve a problem | [User guide](docs/en/guide.md) |
| run it from source, use the command line or build the installer | [Development](docs/en/development.md) |
| understand how it is built and why | [Architecture](docs/en/architecture.md) |
| report a bug or suggest a change | [Contributing](CONTRIBUTING.md#english) |
| see what changed between versions | [Changelog](CHANGELOG.md#english) |

## License

The code is [MIT](LICENSE), by Nico Ludueña. Third-party components keep their own licenses,
listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) (in Spanish).

**The Demucs models are neither included nor covered by that license.** Their authors have not
defined one for them, so the app downloads them from the authors' server and asks you to use
them to study and practise, not commercially.
