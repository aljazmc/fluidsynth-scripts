"""A 1 kHz tone at -0.5 dBFS fails on the true peak.

Needs FFmpeg; skipped without it.

Run: python3 -m unittest discover tests/py -p test_a_loud_tone_fails_on_the_peak.py
"""
import shutil
import unittest

from meter import measure, problems, tone


@unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
class ALoudToneFailsOnThePeakTest(unittest.TestCase):

    def test_a_loud_tone_fails_on_the_peak(self):
        m = measure(tone(1000, -0.5))
        self.assertTrue(any("true peak" in line for line in problems(m)))
