"""run() walks by semitones from one pitch to another, up or down, as MIDI
numbers, in octaves if asked and with the marks given on every note.

Run: python3 -m unittest discover tests/py -p a_run_moves_by_semitones.py
"""
import unittest

from pianos import PIANOS

# the copies of piano.py with run()
WITH = [(project, piano) for project, piano in PIANOS if hasattr(piano, "run")]


class ARunMovesBySemitonesTest(unittest.TestCase):

    def test_a_run_moves_by_semitones(self):
        self.assertTrue(WITH, "no piano.py has run")
        for project, piano in WITH:
            with self.subTest(piano=project):
                self.assertEqual(piano.run("c4", "e4"), "60:1/4 61:1/4 62:1/4 63:1/4 64:1/4")
                self.assertEqual(piano.run("d4", "c4", "1/8"), "62:1/8 61:1/8 60:1/8")
                self.assertEqual(piano.run("c4", "c#4", octave=True, marks="'"), "60+48:1/4' 61+49:1/4'")
