# PurePlay Audio

[Español](README.md) · **English**

PurePlay Audio splits a song into vocals, drums, bass and other tracks so that musicians can
listen to and practise each part. It is free, open source and does all the processing on your
computer: the song is never uploaded.

![PurePlay Audio window with a song split into 4 tracks, the bass muted and a passage on loop](docs/img/ventana-en.png)

> **Status: 2.0 in development.** There is no public download yet. It still has to be tested on
> a computer with 8 GB of memory and with musicians who have never seen it.

## What you can do

- **Listen to one part alone**, or play along with the song without it.
- **Make your own mix:** mute tracks, solo them or turn them down while they play.
- **Loop a passage** and slow it down to 50 % without changing the pitch.
- **Follow a guide** in each profile, with what to listen for or how to practise it.
- **Export what you hear** to WAV or FLAC.

Each song is split only once and then saved. Switching profiles is immediate.

## What you need

| | |
| --- | --- |
| System | 64-bit Windows 10 (version 1809) or later |
| Disk | about 700 MB for the program and models, plus about 200 MB per song |
| Memory | tested with 16 GB; 8 GB not tested yet |
| Graphics card | not needed |
| Internet | only to download each model, the first time you use it |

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
