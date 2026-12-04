"""Piece.rest() moves the start of the next section on by the seconds given.

Run: python3 -m unittest discover tests/py -p a_piece_rests_for_the_seconds_given.py
"""
import unittest

from pianos import PIANOS

# the copies of piano.py with Piece
WITH = [(project, piano) for project, piano in PIANOS if hasattr(piano, "Piece")]


def notes_on(piece):
    """(seconds, pitch) of every note on, in order."""
    return sorted((e[0], e[2]) for e in piece.score.events if 0x90 <= e[1] <= 0x9F)


class APieceRestsForTheSecondsGivenTest(unittest.TestCase):

    def test_a_piece_rests_for_the_seconds_given(self):
        self.assertTrue(WITH, "no piano.py has Piece")
        for project, piano in WITH:
            with self.subTest(piano=project):
                piece = piano.Piece(humanize=0)
                piece.rest(1.5)
                piece.play("c4:1", bpm=60)
                self.assertEqual(notes_on(piece), [(1.5, 60)])
                self.assertEqual(piece.seconds, 2.5)
