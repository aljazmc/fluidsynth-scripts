"""The tests of beethoven-fur-elise."""

import math
import os
import runpy

import numpy as np


def test_master(audio, project_dir):
    """Für Elise in about three minutes, mastered to the loudness of
    streaming, -16 LUFS, with true peaks under -1 dBTP."""
    elise = runpy.run_path(os.path.join(project_dir, "elise.py"))
    seconds = len(audio) / elise["RATE"]
    assert 170 < seconds < 182, seconds
    assert math.isclose(elise["loudness"](audio), elise["LOUDNESS"],
                        abs_tol=0.5)
    peak = 20 * math.log10(float(np.max(elise["true_peaks"](audio))))
    assert peak <= elise["TRUE_PEAK"], peak
