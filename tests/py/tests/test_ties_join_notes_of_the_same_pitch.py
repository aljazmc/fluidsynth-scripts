"""In the notation of piano.py a tie joins a note to the next one of the
same pitch.

Every distinct piano.py of the arrangements is tested on its own.

Run: python3 -m unittest discover tests/py -p test_ties_join_notes_of_the_same_pitch.py
"""
import unittest
from fractions import Fraction

from pianos import PIANOS


class TiesJoinNotesOfTheSamePitchTest(unittest.TestCase):

    def test_ties_join_notes_of_the_same_pitch(self):
        for project, piano in PIANOS:
            with self.subTest(piano=project):
                voice = piano.Voice("c4:1~ c4:1/2 d4:1~ e4:1")
                self.assertEqual([(n[2], n[1]) for n in voice.notes],
                                 [(60, Fraction(3, 2)), (62, 1), (64, 1)])
