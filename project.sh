#!/bin/bash

FORMATS=(
    aac ac3 aiff alac au caf dts eac3 flac m4a mka mp2 mp3 mp4 ogg opus tta
    w64 wav wma wv
)

status=0

require() {

    local bin
    if bin=$(command -v "$1"); then
        echo "$1 found at: $bin"
    else
        echo "$1 is required but was not found" >&2
        exit 1
    fi

}

projects() {

    # a project is a folder holding <name>.py, where <name> is the part of the
    # folder name after its last hyphen; it may sit in a subfolder such as
    # simplified/
    local dir name
    while IFS= read -r dir; do
        name=${dir##*/}
        name=${name##*-}
        [ -f "scripts/$dir/$name.py" ] && echo "$dir"
    done < <(find scripts -mindepth 1 -maxdepth 2 -type d ! -name __pycache__ ! -name '.*' -printf '%P\n') | sort

}

output() {

    # exports stay flat: simplified/foo is written as build/foo.<format>, any
    # other subfolder becomes a prefix: transcribed/foo -> build/transcribed-foo.<format>
    local name=${1##*/} folder=${1%/*}
    [ "$folder" != "$1" ] && [ "$folder" != "simplified" ] && name="${folder//\//-}-$name"
    case "$2" in
        npy) echo "npy/$name.npy" ;;
        alac) echo "build/$name-alac.m4a" ;;
        *) echo "build/$name.$2" ;;
    esac

}

run() {

    local script file
    script="export$2"
    [ "$2" = "npy" ] && script="savenpy"
    file=$(output "$1" "$2")

    if [ -e "$file" ]; then
        echo "Skipping $file (already exists)"
        return
    fi

    if python3 "scripts/$script.py" "$1"; then
        echo "Created $file"
    else
        echo "FAILED: $script for $1" >&2
        status=1
    fi

}

remove() {

    local file
    file=$(output "$1" "$2")

    if [ -e "$file" ]; then
        rm -f "$file"
        echo "Removed $file"
    fi

}

process() {

    local format formats=("$2")
    [ "$2" = "all" ] && formats=("${FORMATS[@]}" npy)

    for format in "${formats[@]}"; do
        case "$3" in
            run) run "$1" "$format" ;;
            remove) remove "$1" "$format" ;;
        esac
    done

}

clean() {

    find . -type d -name __pycache__ -prune -exec rm -rf {} +
    rm -rf build npy .cache .config .ruff_cache

}

taken() {

    # needs python3; without it every name passes
    command -v python3 > /dev/null || return 1
    python3 -I -c '
import importlib.util, keyword, sys
name = sys.argv[1]
sys.path.append("scripts")
spec = importlib.util.find_spec(name)
# a folder without __init__.py has no origin and takes no name
sys.exit(0 if keyword.iskeyword(name) or spec and spec.origin else 1)
' "$1"

}

new() {

    # the part of the folder name after its last hyphen is the module and the
    # function, so it must be a Python name that no other module has
    local LC_ALL=C dir="scripts/$1" folder=${1##*/} name
    name=${folder##*-}

    if ! [[ "$1" =~ ^([A-Za-z0-9][A-Za-z0-9_-]*/)?[A-Za-z0-9][A-Za-z0-9_-]*$ && "$name" =~ ^[A-Za-z][A-Za-z0-9_]*$ ]]; then
        echo "Bad project name: $1 (use letters, digits, _ and -, and a Python name after the last -)" >&2
        exit 1
    fi

    case "$1" in
        all|clean|new)
            echo "Bad project name: $1 is a command" >&2
            exit 1
            ;;
    esac

    # the names the template uses itself
    case "$name" in
        BEAT|NOTES|PIANO|SEED|Score|TAIL|np)
            echo "Bad project name: the template uses $name" >&2
            exit 1
            ;;
    esac

    if taken "$name"; then
        echo "Bad project name: $name is a Python keyword or another module" >&2
        exit 1
    fi

    if [ -e "$dir" ]; then
        echo "$dir already exists" >&2
        exit 1
    fi

    mkdir -p "$dir" || exit 1

    cat << EOF > "$dir/$name.py"
import numpy as np

from common import Score

SEED = 0
PIANO = 0  # General MIDI program, zero-based
BEAT = 0.5  # seconds
NOTES = (60, 64, 67, 72, 67, 64, 60)  # MIDI note numbers, one per beat
TAIL = 2  # seconds for the last note to ring


def $name():
    rng = np.random.default_rng(SEED)
    score = Score()
    score.program(0, PIANO)
    for i, pitch in enumerate(NOTES):
        velocity = int(rng.integers(80, 100))
        score.note(i * BEAT, BEAT, 0, pitch, velocity)
    return score.render(len(NOTES) * BEAT + TAIL)
EOF

    echo "Created $dir/$name.py"
    echo "Build it with: $0 $1 mp3"

}

usage() {

    local IFS="|"
    echo "You should use: $0 clean" >&2
    echo "            or: $0 new <project>" >&2
    echo "            or: $0 {all|<project>} {all|npy|${FORMATS[*]}}" >&2
    echo "            or: $0 {all|<project>} clean" >&2
    echo "            or: $0 {all|<project>} {npy|${FORMATS[*]}} clean" >&2
    echo "  <group> all may stand in for all, e.g. $0 transcribed all mp3" >&2
    echo "Groups: $(groups | head | paste -sd'\n')" >&2
    echo "Projects: $(projects | head | paste -sd'\n')" >&2
    exit 1

}

groups() {

    # folders that hold projects, such as simplified/ and transcribed/
    projects | grep / | cut -d/ -f1 | sort -u

}

valid_format() {

    local format
    [ "$1" = "all" ] || [ "$1" = "npy" ] && return 0
    for format in "${FORMATS[@]}"; do
        [ "$1" = "$format" ] && return 0
    done
    return 1

}

[ "$1" = "clean" ] && [ $# -eq 1 ] && { clean; exit; }
[ "$1" = "new" ] && [ $# -eq 2 ] && { new "$2"; exit; }

# "<group> all ..." works like "all ...", limited to the projects in that group
group=""
if [ $# -ge 3 ] && [ "$2" = "all" ] && groups | grep -qx -- "$1"; then
    group="$1"
    shift
fi

if [ $# -eq 2 ] && [ "$2" = "clean" ]; then
    format="all"
    action="remove"
elif [ $# -eq 3 ] && [ "$3" = "clean" ]; then
    format="$2"
    action="remove"
elif [ $# -eq 2 ]; then
    format="$2"
    action="run"
else
    usage
fi

valid_format "$format" || usage

if [ -n "$group" ]; then
    mapfile -t targets < <(projects | grep "^$group/")
elif [ "$1" = "all" ]; then
    mapfile -t targets < <(projects)
elif [ -d "scripts/$1" ]; then
    targets=("$1")
else
    usage
fi

if [ "$action" = "run" ]; then
    require python3
    require fluidsynth
    require ffmpeg
    python3 -c "import numpy" 2>/dev/null || { echo "numpy is required but was not found" >&2; exit 1; }
fi

for project in "${targets[@]}"; do
    process "$project" "$format" "$action"
done

exit "$status"
