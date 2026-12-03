"""In the notation of piano.py every bar but a pickup must fill its meter.

Every distinct piano.py of the arrangements is tested on its own.

Run: python3 -m unittest discover tests/py -p test_bars_must_fill_the_meter.py
"""
import unittest

from pianos import PIANOS


class BarsMustFillTheMeterTest(unittest.TestCase):

    def test_bars_must_fill_the_meter(self):
        for project, piano in PIANOS:
            with self.subTest(piano=project):
                piano.Voice("m3/4 c4:1 d4 e4 | f4 g4 a4 |")
                piano.Voice("m3/4 c4:1 | d4 e4 f4 |")  # a pickup
                with self.assertRaises(ValueError):
                    piano.Voice("m3/4 c4:1 d4 e4 | f4 g4 |")
                with self.assertRaises(ValueError):
                    piano.Voice("m4/4 c4:1 d4 e4 f4 | g4 a4 b4 c5 d5 |")
