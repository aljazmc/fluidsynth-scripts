"""A 19 kHz tone, above what a laptop plays, fails on the treble.

Needs FFmpeg; skipped without it.

Run: python3 -m unittest discover tests/py -p test_a_high_tone_fails_on_the_treble.py
"""
import shutil
import unittest

from meter import TREBLE_LOSS_MAX, measure, tone


@unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
class AHighToneFailsOnTheTrebleTest(unittest.TestCase):

    def test_a_high_tone_fails_on_the_treble(self):
        m = measure(tone(19000, -15))
        self.assertGreater(m["treble_loss"], TREBLE_LOSS_MAX)
