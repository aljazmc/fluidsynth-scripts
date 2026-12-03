"""loudness() of scripts/common.py reads a 1 kHz tone at its level, as
ITU-R BS.1770 says.

Run: python3 -m unittest discover tests/py -p test_loudness_reads_a_tone_at_its_level.py
"""
import unittest

from load_common import common, tone


class LoudnessReadsAToneAtItsLevelTest(unittest.TestCase):

    def test_loudness_reads_a_tone_at_its_level(self):
        # ITU-R BS.1770: a 1 kHz sine at 0 dBFS in one channel reads -3.01
        # LUFS, so in both channels it reads 0, and at -20 dBFS it reads -20
        self.assertAlmostEqual(common.loudness(tone(1000, -20)), -20.0, delta=0.1)
