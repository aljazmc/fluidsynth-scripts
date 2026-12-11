# fluidsynth-scripts

[![CI](https://github.com/aljazmc/fluidsynth-scripts/actions/workflows/ci.yml/badge.svg)](https://github.com/aljazmc/fluidsynth-scripts/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![FluidSynth](https://img.shields.io/badge/FluidSynth-MIDI-2d6db5)](https://www.fluidsynth.org/)
[![NumPy](https://img.shields.io/badge/NumPy-mastering-013243?logo=numpy&logoColor=white)](https://numpy.org/)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-21%20formats-007808?logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Python 3](https://img.shields.io/badge/Python-3-3776ab?logo=python&logoColor=white)](https://www.python.org/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![ShellCheck](https://img.shields.io/badge/ShellCheck-checked-4eaa25?logo=gnubash&logoColor=white)](https://www.shellcheck.net/)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-fe5196?logo=conventionalcommits&logoColor=white)](https://www.conventionalcommits.org/)

Music written as code. Python scripts turn a text notation into MIDI, FluidSynth
plays it with General MIDI instruments, NumPy masters the sound, and a shell
script encodes it with FFmpeg into WAV, FLAC, MP3, Opus, MP4 video and 17 other
formats. Eight arrangements of classical music: Beethoven's *Für Elise* and the
seven movements of Holst's *The Planets*.

[![Waveform of Für Elise; click to watch and listen](gallery/beethoven-fur-elise.png)](gallery/beethoven-fur-elise.mp4)

▶ [beethoven-fur-elise.mp4](gallery/beethoven-fur-elise.mp4) (2:56), exported
with `./project.sh simplified/beethoven-fur-elise mp4` and the FluidR3_GM
soundfont.

## Gallery

The loudest 45 seconds of each movement of *The Planets*, as videos with a
scrolling spectrogram above the waveform of each channel. Click a picture to
watch and listen. They were rendered with the FluidR3_GM soundfont and the
settings of the `mp4` format, at a lower video bitrate;
`./project.sh <project> mp4` makes the whole movement. Every piece, complete,
plays on the [listening page](https://aljazmc.github.io/fluidsynth-scripts/)
from the latest release.

| | |
| --- | --- |
| [![Mars, the Bringer of War](gallery/holst-the-planets-01-mars-the-bringer-of-war.jpg)](gallery/holst-the-planets-01-mars-the-bringer-of-war.mp4)<br>[Mars, the Bringer of War](gallery/holst-the-planets-01-mars-the-bringer-of-war.mp4), from 1:12 of 6:21 | [![Venus, the Bringer of Peace](gallery/holst-the-planets-02-venus-the-bringer-of-peace.jpg)](gallery/holst-the-planets-02-venus-the-bringer-of-peace.mp4)<br>[Venus, the Bringer of Peace](gallery/holst-the-planets-02-venus-the-bringer-of-peace.mp4), from 2:37 of 8:14 |
| [![Mercury, the Winged Messenger](gallery/holst-the-planets-03-mercury-the-winged-messenger.jpg)](gallery/holst-the-planets-03-mercury-the-winged-messenger.mp4)<br>[Mercury, the Winged Messenger](gallery/holst-the-planets-03-mercury-the-winged-messenger.mp4), from 1:14 of 4:01 | [![Jupiter, the Bringer of Jollity](gallery/holst-the-planets-04-jupiter-the-bringer-of-jollity.jpg)](gallery/holst-the-planets-04-jupiter-the-bringer-of-jollity.mp4)<br>[Jupiter, the Bringer of Jollity](gallery/holst-the-planets-04-jupiter-the-bringer-of-jollity.mp4), from 2:06 of 8:28 |
| [![Saturn, the Bringer of Old Age](gallery/holst-the-planets-05-saturn-the-bringer-of-old-age.jpg)](gallery/holst-the-planets-05-saturn-the-bringer-of-old-age.mp4)<br>[Saturn, the Bringer of Old Age](gallery/holst-the-planets-05-saturn-the-bringer-of-old-age.mp4), from 4:45 of 10:23 | [![Uranus, the Magician](gallery/holst-the-planets-06-uranus-the-magician.jpg)](gallery/holst-the-planets-06-uranus-the-magician.mp4)<br>[Uranus, the Magician](gallery/holst-the-planets-06-uranus-the-magician.mp4), from 4:32 of 7:20 |
| [![Neptune, the Mystic](gallery/holst-the-planets-07-neptune-the-mystic.jpg)](gallery/holst-the-planets-07-neptune-the-mystic.mp4)<br>[Neptune, the Mystic](gallery/holst-the-planets-07-neptune-the-mystic.mp4), from 0:59 of 7:16 | [Für Elise](gallery/beethoven-fur-elise.mp4), complete, above |

## Features

- **8 projects.** Für Elise and Holst's *The Planets* in simplified
  arrangements, for piano and for orchestra.
- **A text notation for music.** Notes, chords, ties, staccato, accents,
  dynamics with hairpins, meters and pedal changes, written bar by bar as
  text and played through FluidSynth.
- **Expressive orchestration.** Each part has its own instrument, channel and
  pan. Sustained instruments follow the dynamics through MIDI expression,
  struck and plucked ones through velocity.
- **Mastered to one loudness.** Every project plays at -16 LUFS and stays below
  -1 dBTP, so it sounds right on small speakers.
- **22 outputs.** PCM, lossless and lossy formats encoded by FFmpeg from 48
  kHz stereo floats, an MP4 video of the spectrogram and waveform, and the
  raw NumPy array for further processing.
- **Reproducible.** Each project starts with its random seed, so it renders
  the same notes every time.

## Quick start

```sh
git clone --depth 1 https://github.com/aljazmc/fluidsynth-scripts.git
cd fluidsynth-scripts
./project.sh simplified/beethoven-fur-elise mp3
```

The audio is written to `build/beethoven-fur-elise.mp3`. `--depth 1` fetches
about 18 MB instead of the 100 MB of the whole history, with its earlier videos
and soundscapes; clone without it to have every commit.

## Requirements

| Requirement | Notes |
| --- | --- |
| Python 3 | with [NumPy](https://numpy.org/) |
| FluidSynth | `fluidsynth` on the `PATH` |
| A General MIDI soundfont | by default `/usr/share/sounds/sf2/FluidR3_GM.sf2` (on Debian and Ubuntu, the `fluid-soundfont-gm` package); set `SOUNDFONT` to use another one |
| FFmpeg | `ffmpeg` on the `PATH`, built with the encoders of the formats you want (`libmp3lame`, `libvorbis`, `libopus`, `libx264`, …) |

## Usage

```sh
./project.sh <project> <format>          # build one format
./project.sh <project> all               # build every format
./project.sh all <format>                # build every project
./project.sh <group> all <format>        # build every project of a group
./project.sh <project> <format> clean    # remove one output
./project.sh <project> clean             # remove all outputs of a project
./project.sh clean                       # remove build/ and npy/
```

For example:

<!-- readme: sample -->
```sh
./project.sh simplified/beethoven-fur-elise mp3
./project.sh simplified all flac
SOUNDFONT=/usr/share/sounds/sf2/TimGM6mb.sf2 ./project.sh simplified/beethoven-fur-elise wav
```

A project is named by its path inside `scripts/`, and a group is a folder of
projects, such as `simplified`. Outputs stay flat: `simplified/<name>` goes to
`build/<name>.<format>`, and other groups keep their name as a prefix, e.g.
`transcribed/<name>` would go to `build/transcribed-<name>.<format>`. Existing
outputs are skipped, so clean them to rebuild. `project.sh` runs from any
directory, and always writes into the repository. Without arguments, it prints
the usage with every format, group and project.

### Formats

All audio is rendered as 48 kHz stereo floats and encoded by FFmpeg:

| Kind | Formats |
| --- | --- |
| PCM | `wav` and `au` (16-bit), `aiff`, `caf` and `w64` (24-bit) |
| Lossless compressed | `flac` (24-bit), `mka` (FLAC in Matroska), `alac`, `tta`, `wv` |
| Lossy | `aac` and `m4a` (AAC), `ac3`, `dts`, `eac3`, `mp2`, `mp3`, `ogg` (Vorbis), `opus`, `wma` |
| Video | `mp4` (H.264 spectrogram and waveform, AAC audio) |
| Raw | `npy` |

- `mp4` is a 640x360 video at 15 fps: a scrolling spectrogram above the
  waveform of each channel, with the audio as 96 kbit/s AAC. The video
  bitrate is capped by the length, so a file of up to three minutes stays under
  about 5 MB; longer ones grow by about 1.5 MB a minute, up to 15 MB for
  Saturn.
- `alac` is written as `build/<name>-alac.m4a`, so it doesn't clash with
  `m4a`.
- `npy` saves the raw float32 array of shape `(frames, 2)` to
  `npy/<name>.npy`, to load it with `numpy.load()` and process it further.

## How it works

```
project.sh ──> python3 scripts/export<format>.py <project>
                                    │ runs the project's script
                                    ▼
    scripts/<project>/<name>.py: load_project() -> float array (frames, 2)
       │ Score: MIDI events ──> fluidsynth -F raw ──> NumPy
       │ and NumPy for timing, velocities and fades
                                    │ master(): -16 LUFS, -1 dBTP
                                    │ ffmpeg_export()
                                    ▼
                  ffmpeg -f f32le -i pipe:0 -c:a <codec> ...
```

- `project.sh` checks the arguments and runs `scripts/export<format>.py` (or
  `scripts/savenpy.py`) with the project as its argument.
- Each `scripts/export<format>.py` runs the project's script and calls its
  `load_project()`, which renders the piece, checks the shape of the audio
  and masters it with `master()`: it brings the audio to an integrated
  loudness of -16 LUFS (ITU-R BS.1770, gated as in EBU R128) and limits its
  true peak, 4 times oversampled, with a look-ahead limiter, so every
  project plays at the same loudness and stays below -1 dBTP. The exporter
  then pipes the audio into FFmpeg with the codec and quality settings of
  one format, and writes what made it into the file's comment.
- Every script stands on its own: the exporters share no module, and a
  project's script holds everything it plays with: `Score`, which collects
  notes and controller changes in seconds, writes them as a MIDI file and
  renders it offline with FluidSynth through the soundfont, `fit()` and
  `normalize()` for NumPy audio, the mastering, the piano notation and the
  orchestra it needs, and the music itself.

## Projects

A project is a folder holding `<name>.py` with a function `<name>()`, where
`<name>` is the part of the folder name after its last hyphen. It returns a
float array of shape `(frames, 2)` at 48 kHz. The script stands on its own:
a project needs nothing outside its folder.

Add a new project to a table and to the counts in this README.

### Simplified

Simplified arrangements of classical music in the public domain, played by
FluidSynth's General MIDI instruments:

```
scripts/simplified/beethoven-fur-elise/
└── elise.py   # rendering and mastering, a small text notation for piano
               # music, the music, one notation string per bar, and elise():
               # tempi, dynamics and the order of the passages
```

The Planets' scripts hold an orchestra too.

| Project | Played by |
| --- | --- |
| beethoven-fur-elise | piano |
| holst-the-planets-01-mars-the-bringer-of-war | orchestra |
| holst-the-planets-02-venus-the-bringer-of-peace | orchestra |
| holst-the-planets-03-mercury-the-winged-messenger | orchestra |
| holst-the-planets-04-jupiter-the-bringer-of-jollity | orchestra |
| holst-the-planets-05-saturn-the-bringer-of-old-age | orchestra |
| holst-the-planets-06-uranus-the-magician | orchestra |
| holst-the-planets-07-neptune-the-mystic | orchestra |

The notation (see the piano section of a script) writes notes, chords, rests,
ties, staccato, accents, dynamics with hairpins, meters and pedal changes as
text, e.g. `!mf c4 eb4:1/2 f#3+a3+d4:1.5 |`. The scores were transcribed
bar by bar from braille music. The orchestra gives each part its own
General MIDI instrument, channel and pan; sustained instruments follow the
dynamics through MIDI expression (CC11), struck and plucked ones through
note velocity.

## Troubleshooting

**`soundfont not found: /usr/share/sounds/sf2/FluidR3_GM.sf2 (set SOUNDFONT)`.**
The default is where Debian and Ubuntu put it: install `fluid-soundfont-gm`
there. Elsewhere, point `SOUNDFONT` at any General MIDI soundfont, as under
Usage. Another soundfont sounds different, so every output says which one
made it, with the project and its seed, in its comment, e.g. `fluidsynth-scripts
simplified/beethoven-fur-elise, seed 1810, soundfont FluidR3_GM.sf2` (see
`ffprobe -show_entries format_tags=comment:stream_tags=comment`). The raw
streams `aac`, `ac3`, `dts`, `eac3` and `mp2`, and `au` and `w64`, have no
place for one.

**`not a SoundFont or MIDI file`, then `Created`, and the output is silent.**
`SOUNDFONT` names a file that FluidSynth can't read. FluidSynth only warns, so
`project.sh` still reports success. Fix the path, clean the output and build it
again.

**`Skipping build/beethoven-fur-elise.mp3 (already exists)`, and nothing is
built.** Existing outputs are kept, with exit code 0, even after their scripts
or the soundfont change. Clean the output first:

```sh
./project.sh simplified/beethoven-fur-elise mp3 clean
./project.sh simplified/beethoven-fur-elise mp3
```

**`numpy is required but was not found`.** The `python3` on the `PATH` has no
NumPy, as in a virtual environment without it. On Debian and Ubuntu install
`python3-numpy`, or run `pip install numpy` inside the environment. Likewise,
`fluidsynth is required` or `ffmpeg is required` means that the program is not
on the `PATH`.

**The usage is printed instead of building.** Name a project with its group,
`simplified/beethoven-fur-elise` rather than `beethoven-fur-elise`; the
usage lists every project by that name.

**`AttributeError: module 'simplified' has no attribute 'simplified'`.** A
group is not a project: build it with `./project.sh simplified all mp3`.

**`Unknown encoder 'libopus'`, or another encoder.** FFmpeg was built without
it. `ffmpeg -encoders` lists what yours has; install a full build or choose
another format.

**It takes long.** A project is rendered again for every format. Für Elise
takes about 20 seconds and a movement of *The Planets* a minute or more per
format, so `./project.sh all all` takes hours; build one format first.

## Lint

Lint the code with [ShellCheck](https://www.shellcheck.net/) and
[Ruff](https://docs.astral.sh/ruff/):

```sh
shellcheck project.sh .github/*.sh
ruff check .
```

GitHub Actions runs the linters on every push and pull request, see
[.github/workflows/ci.yml](.github/workflows/ci.yml), and builds every
project once a week, see
[.github/workflows/build.yml](.github/workflows/build.yml). The jobs that need
FluidSynth run in a container of `aljazmc/fluidsynth-debian`, pinned by tag and
digest, with FluidSynth 2.4, FFmpeg 7.1 and NumPy 2.2, and check that they are
of a supported series (see `.github/check_tools.sh`). Dependabot proposes
updates of the actions every month; the runner is pinned to `ubuntu-26.04`, and
the images by hand.

### Releases

The commits follow [Conventional Commits](https://www.conventionalcommits.org/).
After CI passes on `main`,
[.github/workflows/tag.yml](.github/workflows/tag.yml) tags the version they
ask for (`feat` raises the minor version, `fix` and the others the patch, a
breaking change the major; see `.github/next_version.sh`), and
[.github/workflows/release.yml](.github/workflows/release.yml) builds the Opus
file of every arrangement from the tag in the same container and publishes
them as a release, with notes written from the commits since the version
before (see `.github/release_notes.sh`). Then
[.github/workflows/pages.yml](.github/workflows/pages.yml) publishes them on
the [listening page](https://aljazmc.github.io/fluidsynth-scripts/), a player
for each piece (see `.github/listening_page.py`).

### CI on localhost

[act](https://github.com/nektos/act) runs the same jobs on localhost, e.g. as the
`gh act` extension of the GitHub CLI:

```sh
gh act                    # every job
gh act -j lint-ruff       # one job
```

The jobs that need FluidSynth run in `aljazmc/fluidsynth-debian`, the others in
`aljazmc/actions-debian`, pinned by tag and digest in `.actrc`
(`aljazmc/fluidsynth-debian:2.4.4-20261130` and `aljazmc/actions-debian:13.8-20261130`): raise them there by hand,
to a tag and digest on Docker Hub. On GitHub every job runs on `ubuntu-26.04`,
and the actions are pinned by commit.

## License

The scripts are licensed under the [MIT License](LICENSE). The files in
`gallery/` were made with them and are under the same license. The music
they arrange (Beethoven, Holst) is in the public domain.

The scripts drive software and use sounds that are not part of this
repository and have licenses of their own:

- [FluidSynth](https://github.com/FluidSynth/fluidsynth/blob/master/LICENSE)
  is licensed under the GNU Lesser General Public License, version 2.1 or
  later. The scripts only run it as a separate program.
- Soundfonts: the default
  [FluidR3_GM](https://packages.debian.org/stable/fluid-soundfont-gm)
  soundfont by Frank Wen is licensed under the MIT license. Other
  soundfonts have their own licenses, e.g. TimGM6mb is under the GNU GPL,
  version 2; check the license of the soundfont you use before you publish
  what you render with it.
- [NumPy](https://numpy.org/doc/stable/license.html) is licensed under the
  BSD 3-Clause license.
