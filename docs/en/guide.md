# User guide

[Español](../es/guia.md) · [Back to start](../../README.en.md)

- [Install](#install)
- [Split your first song](#split-your-first-song)
- [Listen and practise](#listen-and-practise)
- [Export](#export)
- [Your files and your privacy](#your-files-and-your-privacy)
- [Troubleshooting](#troubleshooting)
- [Update and uninstall](#update-and-uninstall)

## Install

1. Download [`PurePlay-Audio-Setup.exe`](https://github.com/pureplay-audio/pureplay-audio/releases/latest/download/PurePlay-Audio-Setup.exe) and open it.
2. Windows may show a security warning, because the installer is not digitally signed yet. Check
   that you got it from `github.com/pureplay-audio`, choose **More info** and then **Run anyway**.
3. Follow the steps. Administrator rights are not needed.

## Split your first song

1. At the top, choose **4 tracks** or **6 tracks**. Start with 4, the most accurate mode. The
   other one adds guitar and piano, but is experimental.
2. Drag a song onto the window, or choose **Open song**. Open one song at a time.
3. The first time you use each mode, the app asks permission to download its model: 84 MB for
   4 tracks and 55 MB for 6. It is downloaded only once.
4. Wait for it to finish. The app estimates the time left, and you can cancel at any point.

Splitting takes a few minutes, depending on your computer. For reference, a song lasting 4:16
took about 2 minutes on a 4-core machine without a graphics card.

If you open the same file again it appears right away, even if you renamed it. The 4-track and
6-track versions are saved separately.

**Formats:** WAV, FLAC, MP3 and OGG, in mono or stereo. Others, such as M4A, need
[ffmpeg](https://ffmpeg.org/) installed and available in the Windows `PATH`.

## Listen and practise

### Profiles

A profile sets up the mix in one click and shows a short guide.

| Profile | What plays | Mode |
| --- | --- | --- |
| Full song | the whole song | 4 and 6 tracks |
| Vocals, Bass, Drums, Other | that track alone, or the song without it | 4 and 6 tracks |
| Guitar, Piano | that track alone, or the song without it | 6 tracks |
| Groove | drums and bass | 4 and 6 tracks |
| Karaoke | everything except the vocals | 4 and 6 tracks |
| Trio | guitar, bass and drums | 6 tracks |

In the single-instrument profiles, **Listen alone** leaves only that track and **Play along**
removes it so you can play it yourself.

### Your own mix

Every track has **Mute**, **Solo** and a volume control. You can combine them across several
tracks. A track that is both muted and soloed stays silent.

### Loop a passage

Drag across the waveform of any track to mark the passage. You can also use **Start here** and
**End here** while it plays. The minimum is half a second. To leave the loop, choose **Stop
looping** or click outside the passage.

### Slow it down

The **Speed** control goes from 100 % to 50 % in steps of 5 %, without changing the pitch.

### Quick controls

| Action | How |
| --- | --- |
| Play or pause | space bar |
| Go to a point | click the waveform |
| Mark a passage | drag across the waveform |
| Change language | the **Español** or **English** button at the top |

### A routine to start with

1. Listen to the whole song and pick a short passage.
2. Mark it so it loops, and choose your instrument's profile in **Listen alone**.
3. Lower the speed until you can follow every note.
4. Switch to **Play along** and bring the speed up gradually.

## Export

**Export what I hear** saves the mix exactly as it sounds, with its volumes, speed and marked
passage. You can save it as WAV or FLAC, at 24 bits and 44.1 kHz.

If the mix would clip, the app lowers the overall volume and tells you by how much.

The app does not change the rights to the original song. Keep that in mind before publishing or
selling a mix.

## Your files and your privacy

The song is processed on your computer and never uploaded. The app uses the internet for only two
things:

- **Downloading the models**, once each and with your permission.
- **Checking for a new version.** When it opens, it asks GitHub for the latest version number. It
  does not download or install anything. To turn this off, clear **Tell me when there is a new
  version** in **About**.

It never sends data about you or your songs. As with any connection, the server being contacted
sees your IP address.

Everything is kept in `%LOCALAPPDATA%\PurePlay`. To open that folder, paste the text into the
File Explorer address bar.

| Inside the folder | What it is |
| --- | --- |
| `biblioteca` | the split songs, about 200 MB each |
| `models` | the downloaded models |
| `preferencias.json` | the language and whether you want the new version notice |
| `pureplay.log` | unexpected errors, to help diagnose problems |

The app does not have a button to delete songs yet. To free up space, close it and delete
folders inside `biblioteca`. The `cancion.json` file in each one says which song it is. Your
original file is never touched.

## Troubleshooting

| What happens | What to do |
| --- | --- |
| Windows will not open the installer | Follow step 2 of [Install](#install). |
| "Could not download the model" | Check your connection and disk space. A work or school network may block `dl.fbaipublicfiles.com`. |
| "Could not read..." | Convert the song to WAV, FLAC or MP3. If it already is, the file may be damaged. |
| "Use mono or stereo" | The file is multichannel. Export it as stereo from another program. |
| "Not enough memory" | Close other programs or try a shorter song. The longer the song, the more memory it needs. |
| "No audio output was found" | Connect speakers or headphones and play again. |
| "The... model is damaged or was modified" | Delete the `models` folder and open the song again to download it once more. |
| You hear traces of another instrument | That is a limit of the separation. Try the other track mode. |

If that does not solve it, [tell us what happened](https://github.com/pureplay-audio/pureplay-audio/issues/new/choose).
With the song open, **About** shows the version, how long the split took and how much memory it
used. Those details help a lot.

## Update and uninstall

**Update:** when there is a new version, the app shows a notice; **View** opens the download page
and **Not now** hides it until next time. Download the installer, close the app and open it. It
installs over the old version and keeps your songs. Updating is optional.

**Uninstall:** do it from the list of apps in Windows settings. At the end it asks whether you
also want to delete the split songs and the models.
