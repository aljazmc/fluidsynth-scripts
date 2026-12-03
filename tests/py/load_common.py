"""scripts/common.py, imported for the test_* files about it, and test tones
to measure with it."""
import importlib
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
common = importlib.import_module("common")


def tone(frequency, dbfs, seconds=5.0):
    """A sine in both channels, at RATE."""
    t = np.arange(round(seconds * common.RATE)) / common.RATE
    mono = 10 ** (dbfs / 20) * np.sin(2 * np.pi * frequency * t)
    return np.column_stack((mono, mono))


def db(value):
    return 20 * np.log10(value)
