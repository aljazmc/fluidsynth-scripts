"""limit() of scripts/common.py keeps the true peak of a click below the
ceiling, and leaves the audio away from it alone.

Run: python3 -m unittest discover tests/py -p test_limit_keeps_peaks_below_the_ceiling.py
"""
import unittest

import numpy as np

from load_common import common, db, tone


class LimitKeepsPeaksBelowTheCeilingTest(unittest.TestCase):

    def test_limit_keeps_peaks_below_the_ceiling(self):
        audio = tone(1000, -20)
        audio[common.RATE:common.RATE + 50] = 1.0  # a click
        limited = common.limit(audio)
        self.assertLessEqual(db(np.max(common.true_peaks(limited))), common.LIMIT + 0.01)
        # away from the click the tone is untouched
        self.assertTrue(np.allclose(limited[3 * common.RATE:], audio[3 * common.RATE:]))
