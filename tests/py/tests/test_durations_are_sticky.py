"""In the notation of piano.py a duration holds for the notes after it,
until another one is given.

Every distinct piano.py of the arrangements is tested on its own.

Run: python3 -m unittest discover tests/py -p test_durations_are_sticky.py
"""
import unittest
from fractions import Fraction

from pianos import PIANOS


class DurationsAreStickyTest(unittest.TestCase):

    def test_durations_are_sticky(self):
        for project, piano in PIANOS:
            with self.subTest(piano=project):
                voice = piano.Voice("c4:1/2 d4 e4:1 f4 r:2 g4")
                beats = [(n[0], n[1]) for n in voice.notes]
                half, one = Fraction(1, 2), Fraction(1)
                self.assertEqual(beats, [(0, half), (half, half), (1, one), (2, one), (5, 2)])
                self.assertEqual(voice.length, 7)
