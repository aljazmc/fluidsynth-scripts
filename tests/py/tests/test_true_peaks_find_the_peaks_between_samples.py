"""true_peaks() of scripts/common.py finds the peaks that fall between
samples.

Run: python3 -m unittest discover tests/py -p test_true_peaks_find_the_peaks_between_samples.py
"""
import unittest

import numpy as np

from load_common import common


class TruePeaksFindThePeaksBetweenSamplesTest(unittest.TestCase):

    def test_true_peaks_find_the_peaks_between_samples(self):
        # a sine at a quarter of the rate, sampled 45 degrees off its peaks
        n = np.arange(common.RATE)
        mono = np.sin(np.pi / 2 * n + np.pi / 4)
        audio = np.column_stack((mono, mono))
        self.assertAlmostEqual(np.max(np.abs(audio)), 0.707, delta=0.001)
        self.assertGreater(np.max(common.true_peaks(audio)), 0.97)
