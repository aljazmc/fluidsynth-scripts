#!/bin/bash
#
# Run CI on localhost with act. The jobs that need FluidSynth run in
# aljazmc/fluidsynth-alpine, the others in aljazmc/actions-alpine (see .actrc). If a
# job fails, all jobs run again in the -debian images, as act itself can't fall
# back. A run that only passes there says so. GitHub runs the same workflow on
# ubuntu-26.04, and the jobs that need FluidSynth in a pinned fluidsynth-debian.
#
# Arguments go to act, e.g. .github/act.sh -j test-python

cd "$(dirname "$0")/.." || exit 1

# the images, pinned by tag and digest: raise them by hand, to the tags and
# digests on Docker Hub (.actrc pins the Alpine ones too)
ACTIONS_ALPINE=aljazmc/actions-alpine:3.24.4-20261130@sha256:dd7cbd2653f18a0cadc32138218ab3c6c84b1cb152ef6892e4f690d28bbba24b
FLUIDSYNTH_ALPINE=aljazmc/fluidsynth-alpine:2.5.4-20261130@sha256:2c1f6d81ac0bee1acc8cb931c69a13198bb4c38bd865fa6631c51d787644760d
ACTIONS_DEBIAN=aljazmc/actions-debian:13.8-20261130@sha256:36baeabb09810cd38130966c32c70a68b5c9de875d93a24db38bbf57cd44f650
FLUIDSYNTH_DEBIAN=aljazmc/fluidsynth-debian:2.4.4-20261130@sha256:b9763e4caa8770502f11057ec1f69dcbe075ebb44dc194f9e7d499a4dbc3a048

# run <alpine|debian> [argument...]
run() {

    local system=$1
    shift
    if [ "$system" = alpine ]; then
        gh act -P "ubuntu-26.04=$ACTIONS_ALPINE" -P "fluidsynth=$FLUIDSYNTH_ALPINE" "$@"
    else
        gh act -P "ubuntu-26.04=$ACTIONS_DEBIAN" -P "fluidsynth=$FLUIDSYNTH_DEBIAN" "$@"
    fi

}

run alpine "$@"
code=$?
# done, or stopped with Ctrl+C
if [ "$code" -eq 0 ] || [ "$code" -gt 128 ]; then
    exit "$code"
fi

echo "FAILED in the Alpine images (exit code $code), trying the Debian ones" >&2
run debian "$@"
code=$?
if [ "$code" -eq 0 ]; then
    echo "PASSED in the Debian images, but FAILED in the Alpine ones" >&2
else
    echo "FAILED in the Alpine and the Debian images" >&2
fi
exit "$code"
