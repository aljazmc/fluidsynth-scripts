"""loudness() of scripts/common.py K-weights: a 60 Hz tone reads about
3.6 dB below its level.

Run: python3 -m unittest discover tests/py -p test_loudness_weights_bass_less.py
"""
import unittest

from load_common import common, tone


class LoudnessWeightsBassLessTest(unittest.TestCase):

    def test_loudness_weights_bass_less(self):
        # K-weighting takes about 3.6 dB off at 60 Hz
        self.assertAlmostEqual(common.loudness(tone(60, -20)), -23.6, delta=0.2)
