"""master() of scripts/common.py limits quiet audio full of clicks, and
still brings it near the target loudness.

Run: python3 -m unittest discover tests/py -p test_master_limits_peaky_audio.py
"""
import unittest

import numpy as np

from load_common import common, db, tone


class MasterLimitsPeakyAudioTest(unittest.TestCase):

    def test_master_limits_peaky_audio(self):
        audio = tone(1000, -40)
        audio[::common.RATE // 4] = 1.0  # clicks four times a second
        mastered = common.master(audio)
        self.assertLessEqual(db(np.max(common.true_peaks(mastered))), common.LIMIT + 0.01)
        self.assertGreater(common.loudness(mastered), common.LOUDNESS - 2)
