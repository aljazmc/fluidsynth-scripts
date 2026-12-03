#!/bin/bash

# Fail unless FluidSynth, FFmpeg and NumPy are of a supported series. Any patch
# release of a series matches. CI pins its tools in an image, so this is what
# notices when a raised image, or a local install, brings versions that were
# never tested:
#
#                  FluidSynth  FFmpeg  NumPy
#   Ubuntu 26.04   2.4         8.0     2.3
#   Debian 13      2.4         7.1     2.2    aljazmc/fluidsynth-debian, CI on GitHub
#   Alpine 3.24    2.5         8.1     2.4    aljazmc/fluidsynth-alpine
#
# After trying the new versions, add them here.

FLUIDSYNTH=(2.4 2.5)
FFMPEG=(7.1 8.0 8.1)
NUMPY=(2.2 2.3 2.4)

status=0

# supported <tool> <version> <series...>
supported() {

    local tool=$1 version=$2 series
    shift 2
    for series in "$@"; do
        if [[ "$version" == "$series" || "$version" == "$series".* ]]; then
            echo "$tool $version (supported: $*)" |
                tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"
            return
        fi
    done
    echo "::error::$tool ${version:-not found} is not of a supported series: $*"
    status=1

}

# "FluidSynth executable version 2.4.8", "ffmpeg version 8.0.1-3ubuntu2 ..."
supported FluidSynth "$(fluidsynth --version 2> /dev/null |
    sed -nE 's/^FluidSynth executable version ([0-9.]+).*/\1/p')" "${FLUIDSYNTH[@]}"
supported FFmpeg "$(ffmpeg -version 2> /dev/null |
    sed -nE 's/^ffmpeg version n?([0-9.]+).*/\1/p')" "${FFMPEG[@]}"
supported NumPy "$(python3 -c 'import numpy; print(numpy.__version__)' 2> /dev/null)" \
    "${NUMPY[@]}"

exit "$status"
