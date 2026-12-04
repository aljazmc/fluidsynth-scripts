"""scripts/template.py, the piece a new project starts from, plays a C major
arpeggio up and down again on the grand piano, a note every half second at a
velocity from its seed, and leaves two seconds for the last one to ring.
Score.render() is stood in for, so nothing is rendered.

Run: python3 -m unittest discover tests/py -p test_the_template_plays_a_rising_and_falling_arpeggio.py
"""
import importlib
import unittest
from unittest import mock

from load_common import common


class TheTemplatePlaysARisingAndFallingArpeggioTest(unittest.TestCase):

    def test_the_template_plays_a_rising_and_falling_arpeggio(self):
        template = importlib.import_module("template")
        with mock.patch.object(common.Score, "render", lambda self, seconds, gain=0.5: (self.events, seconds)):
            events, seconds = template.template()
        self.assertEqual(seconds, 5.5)
        self.assertIn((0.0, 0xC0, 0), events)
        notes = sorted(e for e in events if e[1] == 0x90)
        self.assertEqual([(e[0], e[2]) for e in notes],
                         [(0.0, 60), (0.5, 64), (1.0, 67), (1.5, 72), (2.0, 67), (2.5, 64), (3.0, 60)])
        self.assertTrue(all(80 <= e[3] < 100 for e in notes), notes)
