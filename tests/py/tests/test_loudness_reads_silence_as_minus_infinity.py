"""loudness() of scripts/common.py reads silence as minus infinity.

Run: python3 -m unittest discover tests/py -p test_loudness_reads_silence_as_minus_infinity.py
"""
import unittest

import numpy as np

from load_common import common


class LoudnessReadsSilenceAsMinusInfinityTest(unittest.TestCase):

    def test_loudness_reads_silence_as_minus_infinity(self):
        self.assertEqual(common.loudness(np.zeros((common.RATE * 2, 2))), -np.inf)
