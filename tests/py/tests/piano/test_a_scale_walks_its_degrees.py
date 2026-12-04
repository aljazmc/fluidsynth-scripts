"""scale() walks the steps given along a scale from a degree of it, up or down
and across octaves.

Run: python3 -m unittest discover tests/py -p a_scale_walks_its_degrees.py
"""
import unittest

from pianos import PIANOS

# the copies of piano.py with scale()
WITH = [(project, piano) for project, piano in PIANOS if hasattr(piano, "scale")]


class AScaleWalksItsDegreesTest(unittest.TestCase):

    def test_a_scale_walks_its_degrees(self):
        self.assertTrue(WITH, "no piano.py has scale")
        for project, piano in WITH:
            with self.subTest(piano=project):
                self.assertEqual(piano.scale("c4", 7, piano.MAJOR),
                                 "60:1/2 62:1/2 64:1/2 65:1/2 67:1/2 69:1/2 71:1/2 72:1/2")
                self.assertEqual(piano.scale("a3", -2, piano.MINOR), "57:1/2 55:1/2 53:1/2")
                self.assertEqual(piano.scale("e4", 2, piano.MAJOR, first=2, step="1"), "64:1 65:1 67:1")
