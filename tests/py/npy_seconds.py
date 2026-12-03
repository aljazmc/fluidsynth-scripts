"""Print how many seconds the audio of an .npy file that savenpy.py wrote
lasts, at 48 kHz; fail unless it is a float32 array of shape (frames, 2).

For tests/sh/exports.sh: python3 tests/py/npy_seconds.py npy/<name>.npy
"""
import sys

import numpy

audio = numpy.load(sys.argv[1])
if audio.ndim != 2 or audio.shape[1] != 2 or audio.dtype != "float32":
    sys.exit(f"{sys.argv[1]}: {audio.shape} {audio.dtype}, expected (frames, 2) float32")
print(len(audio) / 48000)
