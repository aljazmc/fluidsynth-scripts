"""With pedal="bar", Piece.play() lifts the sustain pedal (controller 64) at the
start and at every bar line and presses it again 40 ms later, and lifts it
at the end of the section.

Run: python3 -m unittest discover tests/py -p a_piece_changes_the_pedal_at_every_bar.py
"""
import unittest

from pianos import PIANOS

# the copies of piano.py with Piece
WITH = [(project, piano) for project, piano in PIANOS if hasattr(piano, "Piece")]


class APieceChangesThePedalAtEveryBarTest(unittest.TestCase):

    def test_a_piece_changes_the_pedal_at_every_bar(self):
        self.assertTrue(WITH, "no piano.py has Piece")
        for project, piano in WITH:
            with self.subTest(piano=project):
                piece = piano.Piece(humanize=0)
                piece.play("c4:4 | d4:4", bpm=60, pedal="bar")
                # the pedal of the first channel; the others follow it
                pedal = sorted((round(e[0], 3), e[3]) for e in piece.score.events
                               if e[1] == 0xB0 and e[2] == 64)
                self.assertEqual(pedal, [(0.0, 0), (0.04, 127), (4.0, 0), (4.04, 127), (8.0, 0)])
