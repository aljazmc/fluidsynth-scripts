"""master() of scripts/common.py brings quiet and loud audio to the target
loudness, below the ceiling.

Run: python3 -m unittest discover tests/py -p test_master_brings_quiet_and_loud_audio_to_the_target.py
"""
import unittest

import numpy as np

from load_common import common, db, tone


class MasterBringsQuietAndLoudAudioToTheTargetTest(unittest.TestCase):

    def test_master_brings_quiet_and_loud_audio_to_the_target(self):
        for dbfs in (-40, -6):
            with self.subTest(dbfs=dbfs):
                mastered = common.master(tone(1000, dbfs))
                self.assertAlmostEqual(common.loudness(mastered), common.LOUDNESS, delta=0.2)
                self.assertLessEqual(db(np.max(common.true_peaks(mastered))), common.LIMIT + 0.01)
