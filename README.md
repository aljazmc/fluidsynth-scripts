# fluidsynth-scripts

[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python: 3 + NumPy](https://img.shields.io/badge/Python-3%20%2B%20NumPy-3776ab?logo=python&logoColor=white)](#requirements)
[![FluidSynth: General MIDI synth](https://img.shields.io/badge/FluidSynth-General%20MIDI%20synth-2d6db5)](https://www.fluidsynth.org/)
[![FFmpeg: encoder](https://img.shields.io/badge/FFmpeg-encoder-007808?logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![soundfont: FluidR3_GM, or any via SOUNDFONT](https://img.shields.io/badge/soundfont-FluidR3__GM%2C%20or%20any%20via%20SOUNDFONT-6b4fbb)](#requirements)
[![audio: 48 kHz stereo](https://img.shields.io/badge/audio-48%20kHz%20stereo-0a7bbb)](#how-it-works)
[![mastering: −16 LUFS · −1 dBTP (EBU R128)](https://img.shields.io/badge/mastering-%E2%88%9216%20LUFS%20%C2%B7%20%E2%88%921%20dBTP%20%28EBU%20R128%29-0a7bbb)](#how-it-works)
[![formats: MP3 · FLAC · Opus · AAC · WAV · MP4 video](https://img.shields.io/badge/formats-MP3%20%C2%B7%20FLAC%20%C2%B7%20Opus%20%C2%B7%20AAC%20%C2%B7%20WAV%20%C2%B7%20MP4%20video-0a7bbb)](#formats)
[![music: Beethoven, Für Elise, as code](https://img.shields.io/badge/music-Beethoven%2C%20F%C3%BCr%20Elise%2C%20as%20code-8a5a00)](#the-music)
[![run: ./project.sh <piece> <format>](https://img.shields.io/badge/run-.%2Fproject.sh%20%3Cpiece%3E%20%3Cformat%3E-333333?logo=gnubash&logoColor=white)](#usage)
[![platform: GNU/Linux](https://img.shields.io/badge/platform-GNU%2FLinux-fcc624?logo=linux&logoColor=white)](#requirements)
[![listen: GitHub Pages](https://img.shields.io/badge/listen-GitHub%20Pages-222222?logo=github&logoColor=white)](https://aljazmc.github.io/fluidsynth-scripts/)
[![lint: Ruff · ShellCheck](https://img.shields.io/badge/lint-Ruff%20%C2%B7%20ShellCheck-4b5563)](CONTRIBUTING.md)
[![Conventional Commits: 1.0.0](https://img.shields.io/badge/Conventional%20Commits-1.0.0-fe5196?logo=conventionalcommits&logoColor=white)](CONTRIBUTING.md#commits)
[![Last commit](https://img.shields.io/github/last-commit/aljazmc/fluidsynth-scripts?logo=github&logoColor=white)](https://github.com/aljazmc/fluidsynth-scripts/commits/main)

**Classical music, written as code.** Each piece is plain text, one line of
notes per bar. FluidSynth plays it, NumPy masters it, and a single command saves
it as MP3, FLAC, Opus, video or any of 22 formats.

[![Waveform of Für Elise; click to watch and listen](gallery/beethoven-fur-elise.png)](gallery/beethoven-fur-elise.mp4)

▶ **Listen:** [Für Elise](gallery/beethoven-fur-elise.mp4) as a video, or every
piece in full on the
[listening page](https://aljazmc.github.io/fluidsynth-scripts/).

## Quick start

```sh
git clone --depth 1 https://github.com/aljazmc/fluidsynth-scripts.git
cd fluidsynth-scripts
./project.sh beethoven-fur-elise mp3
```

After about 20 seconds, the music is written to `build/beethoven-fur-elise.mp3`.
`--depth 1` omits the history, which contains about 80 MB of older videos.

## Requirements

| Requirement | Debian and Ubuntu package |
| --- | --- |
| Python 3 with NumPy | `python3-numpy` |
| FluidSynth | `fluidsynth` |
| FFmpeg, with encoders for the desired formats | `ffmpeg` |
| A General MIDI soundfont | `fluid-soundfont-gm`, the default |

To use another soundfont, set `SOUNDFONT`; the result will sound different:

```sh
SOUNDFONT=/usr/share/sounds/sf2/TimGM6mb.sf2 ./project.sh beethoven-fur-elise wav
```

## Usage

| Command | Description |
| --- | --- |
| `./project.sh <project> <format>` | Builds one format of a project. |
| `./project.sh <project> all` | Builds every format of a project. |
| `./project.sh all <format>` | Builds one format of every project. |
| `./project.sh <project> [<format>] clean` | Removes all outputs of a project, or only the given format. |
| `./project.sh <project> test` | Tests a project: the universal tests and its own tests. `all` tests every project. |
| `./project.sh clean [-n]` | Removes `build/`, `npy/`, the caches and Python's bytecode; `-n` only lists them. |

Without a project, `clean` removes only files that git ignores and does not
track, so it never touches a committed file or a secret. It works from any
directory and prints nothing unless something fails. Your own scripts in
`scripts/` that git ignores are kept.

A project is identified by its folder in `scripts/`, such as
`beethoven-fur-elise`, and its outputs are named accordingly:
`build/beethoven-fur-elise.<format>`.

> [!IMPORTANT]
> Existing outputs are skipped. After changing a script or the soundfont, clean
> the output before building it again.

### Formats

| Kind | Formats |
| --- | --- |
| Lossy | `mp3` `ogg` `opus` `aac` `m4a` `ac3` `eac3` `dts` `mp2` `wma` |
| Lossless | `flac` `alac` `mka` `tta` `wv` |
| Uncompressed | `wav` `au` (16-bit), `aiff` `caf` `w64` (24-bit) |
| Video | `mp4`, with a scrolling spectrogram above the waveform |
| NumPy array | `npy`, saved in `npy/` for further processing |

`alac` is saved as `build/<name>-alac.m4a`, next to `m4a`.

## The music

Simplified arrangements of public-domain music, transcribed bar by bar from
braille scores. *Für Elise* is arranged for piano.

| Project | Length | Listen |
| --- | --- | --- |
| `beethoven-fur-elise` | 2:56 | [▶ complete](gallery/beethoven-fur-elise.mp4) |

## Tests

`scripts/test.py` builds a project, its audio rendered and mastered, and runs
two levels of tests on it: the universal tests of `tests/`, which every project
passes, and the project's own tests of `scripts/<project>/tests/`. A test is a
function `test_<what>(audio, project_dir)` in a file `test_<what>.py`. `tests/`
is not a project.

```sh
./project.sh beethoven-fur-elise test
./project.sh all test
```

## How it works

```
project.sh ──> scripts/export<format>.py ──> scripts/<project>/<name>.py
               encodes with FFmpeg           load_project() plays and masters
```

1. The project's script converts its notation, such as
   `!mf c4 eb4:1/2 f#3+a3+d4:1.5 |`, into MIDI events, which FluidSynth renders
   through the soundfont.
2. It masters the result to -16 LUFS, with peaks below -1 dBTP, so that every
   piece plays at the same loudness.
3. The exporter pipes the audio, 48 kHz stereo, into FFmpeg. Where the format
   supports a comment, it records the project, the seed and the soundfont.

Every project sets its random seed, so it renders identically each time, and
every script is self-contained and imports nothing from another script. To
arrange a piece of your own, see
[Adding a project](CONTRIBUTING.md#adding-a-project).

## Troubleshooting

| Symptom | Solution |
| --- | --- |
| `soundfont not found: … (set SOUNDFONT)` | Install `fluid-soundfont-gm`, or point `SOUNDFONT` at a General MIDI soundfont. |
| `not a SoundFont or MIDI file`, and a silent output | `SOUNDFONT` names a file that FluidSynth cannot read. Correct it, clean the output and build again. |
| `Skipping build/… (already exists)` | Clean the output first with `./project.sh <project> <format> clean`. |
| The usage message instead of a build | Name the project by its folder in `scripts/`, such as `beethoven-fur-elise`. |
| `numpy is required but was not found` | Install `python3-numpy`, or `pip install numpy` in your virtual environment. |
| `Unknown encoder 'libopus'`, or another encoder | Your FFmpeg build lacks it. `ffmpeg -encoders` lists the available encoders. |
| Builds take a long time | Every format renders the piece again. Build a single format first. |

## License

The scripts and the files in `gallery/` are released under the [MIT License](LICENSE),
and the music is in the public domain.
[FluidSynth](https://github.com/FluidSynth/fluidsynth/blob/master/LICENSE) (GNU
LGPL), [NumPy](https://numpy.org/doc/stable/license.html) (BSD) and
[FFmpeg](https://ffmpeg.org/legal.html) (GNU LGPL or GPL) are not part of this
repository.

Soundfonts have their own licenses, so check yours before publishing rendered
audio: FluidR3_GM is under the MIT License, and TimGM6mb under the GNU GPL.
