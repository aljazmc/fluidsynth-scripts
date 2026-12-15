# fluidsynth-scripts

[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python: 3 + NumPy](https://img.shields.io/badge/Python-3%20%2B%20NumPy-3776ab?logo=python&logoColor=white)](#requirements)
[![FluidSynth: General MIDI synth](https://img.shields.io/badge/FluidSynth-General%20MIDI%20synth-2d6db5)](https://www.fluidsynth.org/)
[![FFmpeg: encoder](https://img.shields.io/badge/FFmpeg-encoder-007808?logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![soundfont: FluidR3_GM, or any via SOUNDFONT](https://img.shields.io/badge/soundfont-FluidR3__GM%2C%20or%20any%20via%20SOUNDFONT-6b4fbb)](#requirements)
[![audio: 48 kHz stereo](https://img.shields.io/badge/audio-48%20kHz%20stereo-0a7bbb)](#how-it-works)
[![mastering: −16 LUFS · −1 dBTP (EBU R128)](https://img.shields.io/badge/mastering-%E2%88%9216%20LUFS%20%C2%B7%20%E2%88%921%20dBTP%20%28EBU%20R128%29-0a7bbb)](#how-it-works)
[![formats: MP3 · FLAC · Opus · AAC · WAV · MP4 video](https://img.shields.io/badge/formats-MP3%20%C2%B7%20FLAC%20%C2%B7%20Opus%20%C2%B7%20AAC%20%C2%B7%20WAV%20%C2%B7%20MP4%20video-0a7bbb)](#formats)
[![music: Beethoven · Holst, as code](https://img.shields.io/badge/music-Beethoven%20%C2%B7%20Holst%2C%20as%20code-8a5a00)](#the-music)
[![run: ./project.sh <group/piece> <format>](https://img.shields.io/badge/run-.%2Fproject.sh%20%3Cgroup%2Fpiece%3E%20%3Cformat%3E-333333?logo=gnubash&logoColor=white)](#usage)
[![platform: GNU/Linux](https://img.shields.io/badge/platform-GNU%2FLinux-fcc624?logo=linux&logoColor=white)](#requirements)
[![listen: GitHub Pages](https://img.shields.io/badge/listen-GitHub%20Pages-222222?logo=github&logoColor=white)](https://aljazmc.github.io/fluidsynth-scripts/)
[![lint: Ruff · ShellCheck](https://img.shields.io/badge/lint-Ruff%20%C2%B7%20ShellCheck-4b5563)](CONTRIBUTING.md)
[![Conventional Commits: 1.0.0](https://img.shields.io/badge/Conventional%20Commits-1.0.0-fe5196?logo=conventionalcommits&logoColor=white)](CONTRIBUTING.md#commits)
[![Last commit](https://img.shields.io/github/last-commit/aljazmc/fluidsynth-scripts?logo=github&logoColor=white)](https://github.com/aljazmc/fluidsynth-scripts/commits/main)

**Classical music, written as code.** A piece is text, one line of notes per
bar. FluidSynth plays it, NumPy masters it, and one command saves it as MP3,
FLAC, Opus, video or any of 22 formats.

[![Waveform of Für Elise; click to watch and listen](gallery/beethoven-fur-elise.png)](gallery/beethoven-fur-elise.mp4)

▶ **Listen:** [Für Elise](gallery/beethoven-fur-elise.mp4) as a video, or every
piece, complete, on the
[listening page](https://aljazmc.github.io/fluidsynth-scripts/).

## Quick start

```sh
git clone --depth 1 https://github.com/aljazmc/fluidsynth-scripts.git
cd fluidsynth-scripts
./project.sh simplified/beethoven-fur-elise mp3
```

About 20 seconds later the music is in `build/beethoven-fur-elise.mp3`.
`--depth 1` leaves out the history, which holds about 80 MB of older videos.

## Requirements

| You need | On Debian and Ubuntu |
| --- | --- |
| Python 3 with NumPy | `python3-numpy` |
| FluidSynth | `fluidsynth` |
| FFmpeg, with the encoders of the formats you want | `ffmpeg` |
| A General MIDI soundfont | `fluid-soundfont-gm`, the default |

To play with another soundfont, name it in `SOUNDFONT`. It will sound different:

```sh
SOUNDFONT=/usr/share/sounds/sf2/TimGM6mb.sf2 ./project.sh simplified/beethoven-fur-elise wav
```

## Usage

| Command | What it does |
| --- | --- |
| `./project.sh <project> <format>` | builds one format |
| `./project.sh <project> all` | builds every format |
| `./project.sh all <format>` | builds every project |
| `./project.sh simplified all <format>` | builds every project of the group `simplified` |
| `./project.sh <project> [<format>] clean` | removes the outputs of a project, or one of them |
| `./project.sh clean` | removes `build/` and `npy/` |

A project is named by its path in `scripts/`, so with its group:
`simplified/beethoven-fur-elise`. Its outputs leave the group out:
`build/beethoven-fur-elise.<format>`.

> [!IMPORTANT]
> Existing outputs are skipped. After you change a script or the soundfont,
> clean the output before you build it again.

### Formats

| Kind | Formats |
| --- | --- |
| Lossy | `mp3` `ogg` `opus` `aac` `m4a` `ac3` `eac3` `dts` `mp2` `wma` |
| Lossless | `flac` `alac` `mka` `tta` `wv` |
| Uncompressed | `wav` `au` (16-bit), `aiff` `caf` `w64` (24-bit) |
| Video | `mp4`, with a scrolling spectrogram above the waveform |
| NumPy array | `npy`, in `npy/`, to process further |

`alac` is saved as `build/<name>-alac.m4a`, next to `m4a`.

## The music

Simplified arrangements of music in the public domain, transcribed bar by bar
from braille scores. *Für Elise* is for piano, *The Planets* for orchestra.

| Project in `simplified/` | Length | Loudest 45 seconds |
| --- | --- | --- |
| `beethoven-fur-elise` | 2:56 | [▶ complete](gallery/beethoven-fur-elise.mp4) |
| `holst-the-planets-01-mars-the-bringer-of-war` | 6:21 | [▶ Mars](gallery/holst-the-planets-01-mars-the-bringer-of-war.mp4) |
| `holst-the-planets-02-venus-the-bringer-of-peace` | 8:14 | [▶ Venus](gallery/holst-the-planets-02-venus-the-bringer-of-peace.mp4) |
| `holst-the-planets-03-mercury-the-winged-messenger` | 4:01 | [▶ Mercury](gallery/holst-the-planets-03-mercury-the-winged-messenger.mp4) |
| `holst-the-planets-04-jupiter-the-bringer-of-jollity` | 8:28 | [▶ Jupiter](gallery/holst-the-planets-04-jupiter-the-bringer-of-jollity.mp4) |
| `holst-the-planets-05-saturn-the-bringer-of-old-age` | 10:23 | [▶ Saturn](gallery/holst-the-planets-05-saturn-the-bringer-of-old-age.mp4) |
| `holst-the-planets-06-uranus-the-magician` | 7:20 | [▶ Uranus](gallery/holst-the-planets-06-uranus-the-magician.mp4) |
| `holst-the-planets-07-neptune-the-mystic` | 7:16 | [▶ Neptune](gallery/holst-the-planets-07-neptune-the-mystic.mp4) |

[![Spectrogram of Jupiter; click to watch and listen](gallery/holst-the-planets-04-jupiter-the-bringer-of-jollity.jpg)](gallery/holst-the-planets-04-jupiter-the-bringer-of-jollity.mp4)

## How it works

```
project.sh ──> scripts/export<format>.py ──> scripts/<project>/<name>.py
               encodes with FFmpeg           load_project() plays and masters
```

1. The project's script turns its notation, such as
   `!mf c4 eb4:1/2 f#3+a3+d4:1.5 |`, into MIDI events and has FluidSynth play
   them through the soundfont.
2. It masters the result to -16 LUFS, with peaks below -1 dBTP, so every piece
   plays equally loud.
3. The exporter pipes the audio, 48 kHz stereo, into FFmpeg. Where the format
   has room for a comment, it notes the project, the seed and the soundfont.

Every project sets its random seed, so it plays the same notes each time, and
every script stands on its own and imports nothing from another one. To arrange
a piece of your own, see [Adding a project](CONTRIBUTING.md#adding-a-project).

## Troubleshooting

| What you see | What to do |
| --- | --- |
| `soundfont not found: … (set SOUNDFONT)` | Install `fluid-soundfont-gm`, or point `SOUNDFONT` at a General MIDI soundfont. |
| `not a SoundFont or MIDI file`, and a silent output | `SOUNDFONT` names a file that FluidSynth can't read. Fix it, clean the output and build again. |
| `Skipping build/… (already exists)` | Clean the output first: `./project.sh <project> <format> clean`. |
| The usage, instead of a build | Name the project with its group: `simplified/beethoven-fur-elise`. |
| `project not found: …/scripts/simplified` | That is a group. Build it with `./project.sh simplified all mp3`. |
| `numpy is required but was not found` | Install `python3-numpy`, or `pip install numpy` in your virtual environment. |
| `Unknown encoder 'libopus'`, or another one | Your FFmpeg was built without it. `ffmpeg -encoders` lists what it has. |
| It takes long | Every format renders the piece anew, a movement of *The Planets* in a minute or more. Build one format first. |

## License

The scripts and the files in `gallery/` are under the [MIT License](LICENSE),
and the music is in the public domain.
[FluidSynth](https://github.com/FluidSynth/fluidsynth/blob/master/LICENSE) (GNU
LGPL), [NumPy](https://numpy.org/doc/stable/license.html) (BSD) and
[FFmpeg](https://ffmpeg.org/legal.html) (GNU LGPL or GPL) are not part of this
repository.

Soundfonts have licenses of their own, so check yours before you publish what
you render: FluidR3_GM is under the MIT License, TimGM6mb under the GNU GPL.
