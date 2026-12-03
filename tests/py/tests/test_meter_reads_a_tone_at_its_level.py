"""FFmpeg's EBU R128 meter (see meter.py) reads a 1 kHz tone at its level,
as ITU-R BS.1770 says.

Needs FFmpeg; skipped without it.

Run: python3 -m unittest discover tests/py -p test_meter_reads_a_tone_at_its_level.py
"""
import shutil
import unittest

from meter import ebur128, tone


@unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
class MeterReadsAToneAtItsLevelTest(unittest.TestCase):

    def test_meter_reads_a_tone_at_its_level(self):
        # ITU-R BS.1770: a 1 kHz sine at 0 dBFS in one channel reads -3.01
        # LUFS, so in both channels it reads 0, and at -20 dBFS it reads -20
        loudness, loudness_range, peak = ebur128(tone(1000, -20))
        self.assertAlmostEqual(loudness, -20.0, delta=0.2)
        self.assertAlmostEqual(peak, -20.0, delta=0.2)
        self.assertLess(loudness_range, 1.0)
