"""A 1 kHz tone at -30 dBFS fails on the loudness.

Needs FFmpeg; skipped without it.

Run: python3 -m unittest discover tests/py -p test_a_quiet_tone_fails_on_the_loudness.py
"""
import shutil
import unittest

from meter import measure, problems, tone


@unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
class AQuietToneFailsOnTheLoudnessTest(unittest.TestCase):

    def test_a_quiet_tone_fails_on_the_loudness(self):
        m = measure(tone(1000, -30))
        self.assertTrue(any("loudness" in line for line in problems(m)))
