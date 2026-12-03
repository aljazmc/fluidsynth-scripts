"""A 60 Hz tone, below what a laptop plays, fails on the bass.

Needs FFmpeg; skipped without it.

Run: python3 -m unittest discover tests/py -p test_a_bass_tone_fails_on_the_bass.py
"""
import shutil
import unittest

from meter import BASS_LOSS_MAX, measure, problems, tone


@unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
class ABassToneFailsOnTheBassTest(unittest.TestCase):

    def test_a_bass_tone_fails_on_the_bass(self):
        m = measure(tone(60, -15))
        self.assertGreater(m["bass_loss"], BASS_LOSS_MAX)
        self.assertTrue(any("bass" in line for line in problems(m)))
