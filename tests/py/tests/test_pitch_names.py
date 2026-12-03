"""piano.py reads pitch names and MIDI numbers, names every MIDI number so it
reads back, and rejects names it doesn't know.

Every distinct piano.py of the arrangements is tested on its own.

Run: python3 -m unittest discover tests/py -p test_pitch_names.py
"""
import unittest

from pianos import PIANOS


class PitchNamesTest(unittest.TestCase):

    def test_pitch_names(self):
        for project, piano in PIANOS:
            with self.subTest(piano=project):
                names = {"c4": 60, "a4": 69, "eb4": 63, "f#3": 54, "b#3": 60,
                         "cbb4": 58, "c-1": 0, "g9": 127, "60": 60}
                for text, midi in names.items():
                    self.assertEqual(piano.pitch(text), midi, text)
                for midi in range(128):
                    self.assertEqual(piano.pitch(piano.name(midi)), midi)
                with self.assertRaises(ValueError):
                    piano.pitch("h4")
