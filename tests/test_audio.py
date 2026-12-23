"""A universal test, for every project."""

import numpy as np


def test_audio(audio, project_dir):
    """Stereo float32 samples that the exporters can write: finite, not
    silent and never past full scale."""
    assert audio.dtype == np.float32, audio.dtype
    assert audio.ndim == 2 and audio.shape[1] == 2, audio.shape
    assert len(audio) > 0, "no samples"
    assert np.isfinite(audio).all(), "samples that are not numbers"
    peak = float(np.abs(audio).max())
    assert 0 < peak <= 1, peak
