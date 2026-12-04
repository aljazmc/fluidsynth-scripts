"""trill() alternates two pitches for the beats given, in eighths unless asked
otherwise; tremolo() does the same with chords, in quarters.

Run: python3 -m unittest discover tests/py -p a_trill_alternates_two_pitches.py
"""
import unittest

from pianos import PIANOS

# the copies of piano.py with trill()
WITH = [(project, piano) for project, piano in PIANOS if hasattr(piano, "trill")]


class ATrillAlternatesTwoPitchesTest(unittest.TestCase):

    def test_a_trill_alternates_two_pitches(self):
        self.assertTrue(WITH, "no piano.py has trill")
        for project, piano in WITH:
            with self.subTest(piano=project):
                self.assertEqual(piano.trill("c4", "d4", 1), "c4:1/8 d4:1/8 c4:1/8 d4:1/8 c4:1/8 d4:1/8 c4:1/8 d4:1/8")
                self.assertEqual(piano.trill("c4", "d4", 1, "1/2"), "c4:1/2 d4:1/2")
                self.assertEqual(piano.tremolo("c4+e4", "d4+f4", 1), "c4+e4:1/4 d4+f4:1/4 c4+e4:1/4 d4+f4:1/4")
