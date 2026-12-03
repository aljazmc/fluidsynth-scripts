"""Score.note() of scripts/common.py adds a note on and, after its
duration, a note off, on its channel.

Run: python3 -m unittest discover tests/py -p test_score_note_adds_a_note_on_and_off.py
"""
import unittest

from load_common import common


class ScoreNoteAddsANoteOnAndOffTest(unittest.TestCase):

    def test_score_note_adds_a_note_on_and_off(self):
        score = common.Score()
        score.note(1.5, 0.5, 3, 64, 90)
        self.assertEqual(sorted(score.events), [(1.5, 0x93, 64, 90), (2.0, 0x83, 64, 0)])
