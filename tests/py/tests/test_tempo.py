"""tempo_map() of piano.py times beats at a steady tempo, and a ritardando
between its tempi, always forwards.

Every distinct piano.py of the arrangements is tested on its own.

Run: python3 -m unittest discover tests/py -p test_tempo.py
"""
import unittest

from pianos import PIANOS


class TempoTest(unittest.TestCase):

    def test_tempo(self):
        for project, piano in PIANOS:
            with self.subTest(piano=project):
                steady = piano.tempo_map(120, None, 8)
                self.assertAlmostEqual(steady(4), 2.0)
                # a ritardando from 120 to 60 takes longer than 120 and less than 60
                rit = piano.tempo_map(120, 60, 8)
                self.assertTrue(4.0 < rit(8) < 8.0)
                times = [rit(beat) for beat in range(9)]
                self.assertEqual(times, sorted(times))
