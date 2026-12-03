#!/bin/bash
#
# Every format of project.sh really exports: runs ./project.sh <project> <format>
# in a temporary copy of the scripts, and checks each output with ffprobe: its
# codec, 48 kHz stereo, its length, that it decodes without errors, and that
# its comment says what made it, where its container has one. Every
# format needs a codec here, so a new format can't go untested.
#
# Needs FluidSynth, a soundfont, NumPy, FFmpeg and ffprobe. It renders, so it is
# not one of the test_*.sh tests. Run from anywhere:
#   bash tests/sh/exports.sh [project...]
#
# The default project is the shortest one.

# shellcheck source=tests/sh/lib.sh
. "$(dirname "$0")/lib.sh"

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
cp -r "$ROOT/project.sh" "$ROOT/scripts" "$WORK/"
cd "$WORK" || exit 1
for tool in fluidsynth ffmpeg ffprobe; do
    command -v "$tool" > /dev/null || { echo "$tool is required but was not found" >&2; exit 1; }
done

mapfile -t formats < <(formats)
[ "${#formats[@]}" -ge 20 ] || { echo "cannot read the FORMATS of project.sh" >&2; exit 1; }

projects=("$@")
[ "${#projects[@]}" -gt 0 ] || projects=(simplified/beethoven-fur-elise)

# codec_of <format>: how the audio should be stored, as ffprobe names it
codec_of() {

    case "$1" in
        aac | m4a | mp4) echo aac ;;
        ac3 | alac | dts | eac3 | flac | mp2 | mp3 | opus | tta) echo "$1" ;;
        aiff) echo pcm_s24be ;;
        au) echo pcm_s16be ;;
        caf | w64) echo pcm_s24le ;;
        wav) echo pcm_s16le ;;
        mka) echo flac ;;
        ogg) echo vorbis ;;
        wma) echo wmav2 ;;
        wv) echo wavpack ;;
        *) echo "no codec for $1 in tests/sh/exports.sh" >&2; return 1 ;;
    esac

}

# probe <stream> <entries> <file>
probe() {

    ffprobe -v error -select_streams "$1" -show_entries "$2" \
        -of default=noprint_wrappers=1:nokey=1 "$3" | paste -sd' '

}

# lasts <file> <seconds>: decoded, as raw streams (aac, dts) only estimate it
lasts() {

    local bytes
    bytes=$(ffmpeg -v error -nostdin -i "$1" -map a:0 -f s16le - | wc -c)
    awk -v got="$bytes" -v want="$2" \
        'BEGIN { got /= 48000 * 4; exit !(got > want - 0.2 && got < want + 0.2) }'

}

# decodes <file>: to the end, without a single error
decodes() {

    [ -z "$(ffmpeg -v error -nostdin -i "$1" -f null - 2>&1)" ]

}

# says_what_made_it <format> <file>: the project, the seed and the soundfont,
# in the comment of every container that has one (see provenance() of
# scripts/common.py); raw streams, AU and W64 have none
says_what_made_it() {

    case "$1" in
        aac | ac3 | au | dts | eac3 | mp2 | w64) return 0 ;;
    esac
    ffprobe -v error -show_entries format_tags=comment:stream_tags=comment \
        -of default=noprint_wrappers=1:nokey=1 "$2" | grep -q "seed .*, soundfont "

}

# valid <format> <file> <seconds>
valid() {

    local codec
    codec=$(codec_of "$1") || return 1
    [ "$(probe a:0 stream=codec_name,sample_rate,channels "$2")" = "$codec 48000 2" ] || return 1
    if [ "$1" = mp4 ]; then
        [ "$(probe v:0 stream=codec_name,width,height "$2")" = "h264 640 360" ] || return 1
    fi
    lasts "$2" "$3" && decodes "$2" && says_what_made_it "$1" "$2"

}

for project in "${projects[@]}"; do
    name=${project##*/}
    case "$project" in
        simplified/* | "$name") ;;
        *) name="${project%/*}-$name" ;;
    esac

    # the raw array first: it has the true length
    if ! ./project.sh "$project" npy > export.log 2>&1; then
        fail "$project npy: project.sh failed"
        tail -n 20 export.log >&2
        continue
    fi
    seconds=$(python3 "$ROOT/tests/py/npy_seconds.py" "npy/$name.npy") ||
        { fail "$project npy: not a float32 array of shape (frames, 2)"; continue; }
    pass "$project npy -> npy/$name.npy ($seconds s)"

    for format in "${formats[@]}"; do
        file="build/$name.$format"
        [ "$format" = alac ] && file="build/$name-alac.m4a"
        if ! ./project.sh "$project" "$format" > export.log 2>&1; then
            fail "$project $format: project.sh failed"
            tail -n 20 export.log >&2
        elif [ ! -s "$file" ]; then
            fail "$project $format: $file is missing or empty"
        else
            check "$project $format -> $file ($(stat -c %s "$file") bytes)" valid "$format" "$file" "$seconds"
        fi
    done
done

finish
