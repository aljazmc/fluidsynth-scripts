"""A 1 kHz tone at -15 dBFS passes every check of meter.py.

Needs FFmpeg; skipped without it.

Run: python3 -m unittest discover tests/py -p test_a_tone_a_laptop_plays_passes.py
"""
import shutil
import unittest

from meter import measure, problems, tone


@unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
class AToneALaptopPlaysPassesTest(unittest.TestCase):

    def test_a_tone_a_laptop_plays_passes(self):
        m = measure(tone(1000, -15))
        self.assertEqual(problems(m), [])
