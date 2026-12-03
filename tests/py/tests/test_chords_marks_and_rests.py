"""In the notation of piano.py chords start together, rests take their
time, and accents and staccato mark their note.

Every distinct piano.py of the arrangements is tested on its own.

Run: python3 -m unittest discover tests/py -p test_chords_marks_and_rests.py
"""
import unittest

from pianos import PIANOS


class ChordsMarksAndRestsTest(unittest.TestCase):

    def test_chords_marks_and_rests(self):
        for project, piano in PIANOS:
            with self.subTest(piano=project):
                voice = piano.Voice("c4+e4+g4:2 r:1 a4:1^ b4'")
                self.assertEqual([n[2] for n in voice.notes], [60, 64, 67, 69, 71])
                self.assertEqual([n[0] for n in voice.notes], [0, 0, 0, 3, 4])
                self.assertEqual([(n[3], n[4]) for n in voice.notes][-2:], [(True, False), (False, True)])
