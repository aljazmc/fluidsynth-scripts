"""In the notation of piano.py dynamics set the velocity, hairpins move it
gradually to the next dynamic, and mf is the default.

Every distinct piano.py of the arrangements is tested on its own.

Run: python3 -m unittest discover tests/py -p test_dynamics_and_hairpins.py
"""
import unittest
from fractions import Fraction

from pianos import PIANOS


class DynamicsAndHairpinsTest(unittest.TestCase):

    def test_dynamics_and_hairpins(self):
        for project, piano in PIANOS:
            with self.subTest(piano=project):
                voice = piano.Voice("!p c4:1 d4 e4 !<f f4")
                p, f = piano.DYNAMICS["p"], piano.DYNAMICS["f"]
                self.assertEqual(voice.velocity(0), p)
                self.assertAlmostEqual(voice.velocity(Fraction(3, 2)), p + (f - p) / 2)
                self.assertEqual(voice.velocity(3), f)
                self.assertEqual(piano.Voice("c4").velocity(0), piano.DYNAMICS["mf"])
