#!/bin/bash
#
# project.sh runs the right exporter for each request: one project, a group,
# every project, from any directory; it skips outputs that exist, reports a failed export with
# exit code 1, and stops when a program it needs is missing.
#
# Runs in a sandbox (see lib.sh) with a stand-in python3, so nothing renders.
# Run from anywhere: bash tests/sh/test_run.sh

# shellcheck source=tests/sh/lib.sh
. "$(dirname "$0")/lib.sh"
sandbox

# expect_calls <description> <expected calls.log> -- <project.sh arguments>
expect_calls() {

    local description=$1 expected=$2
    shift 3
    : > calls.log
    ./project.sh "$@" > output.log 2>&1
    if [ "$(cat calls.log)" = "$expected" ]; then
        pass "$description"
    else
        fail "$description: ./project.sh $* ran"$'\n'"$(cat calls.log)"$'\n'"expected"$'\n'"$expected"
    fi

}

expect_calls "one project, one format" \
    "python3 scripts/exportmp3.py simplified/bach-prelude" \
    -- simplified/bach-prelude mp3

: > calls.log
(cd / && "$SANDBOX/project.sh" simplified/bach-prelude mp3 > /dev/null 2>&1)
check "it runs from any directory" \
    grep -qx "python3 scripts/exportmp3.py simplified/bach-prelude" calls.log

expect_calls "npy runs savenpy.py" \
    "python3 scripts/savenpy.py transcribed/satie-gymnopedie00" \
    -- transcribed/satie-gymnopedie00 npy

expect_calls "a group runs each of its projects, sorted, and nothing else" \
    "python3 scripts/exportflac.py transcribed/chopin-prelude00
python3 scripts/exportflac.py transcribed/satie-gymnopedie00
python3 scripts/exportflac.py transcribed/satie-gymnopedie01" \
    -- transcribed all flac

expect_calls "all runs every project, and skips folders without <name>.py" \
    "python3 scripts/exportwav.py simplified/bach-prelude
python3 scripts/exportwav.py simplified/holst-the-planets-01-mars
python3 scripts/exportwav.py solo-piece
python3 scripts/exportwav.py transcribed/chopin-prelude00
python3 scripts/exportwav.py transcribed/satie-gymnopedie00
python3 scripts/exportwav.py transcribed/satie-gymnopedie01" \
    -- all wav

: > calls.log
./project.sh solo-piece all > /dev/null 2>&1
formats=$(formats | wc -l)
check "<project> all runs every format and npy ($((formats + 1)) exports)" \
    [ "$(wc -l < calls.log)" -eq $((formats + 1)) ]

mkdir -p build
touch build/bach-prelude.ogg
expect_calls "an existing output is skipped" "" -- simplified/bach-prelude ogg
check "and says so" grep -q "Skipping build/bach-prelude.ogg" output.log
rm -rf build

PYTHON_EXIT=1 ./project.sh transcribed all mp3 > output.log 2>&1
code=$?
check "a failed export exits with 1" [ "$code" -eq 1 ]
check "and names the project" grep -q "FAILED: exportmp3 for transcribed/satie-gymnopedie01" output.log
check "and goes on with the other projects" [ "$(grep -c FAILED output.log)" -eq 3 ]

# no ffmpeg on the PATH: the stand-ins and every other program of the PATH,
# whatever the system, linked into tools/
mkdir tools
IFS=: read -ra dirs <<< "$PATH"
for dir in "${dirs[@]}"; do
    [ "$dir" = "$SANDBOX/bin" ] && continue
    for tool in "$dir"/*; do
        name=${tool##*/}
        [ -x "$tool" ] && [ "$name" != ffmpeg ] && [ ! -e "tools/$name" ] && ln -s "$tool" "tools/$name"
    done
done
rm bin/ffmpeg
PATH="$SANDBOX/bin:$SANDBOX/tools" ./project.sh simplified/bach-prelude mp3 > output.log 2>&1
code=$?
check "a missing program exits with 1" [ "$code" -eq 1 ]
check "and names it" grep -q "ffmpeg is required" output.log
# what it said instead, for a failure on another system
grep -q "ffmpeg is required" output.log || sed 's/^/    | /' output.log >&2

finish
