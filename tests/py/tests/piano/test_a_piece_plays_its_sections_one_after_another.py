"""Piece.play() starts each section where the previous one ended, at its own
tempo, after the gap asked for; without humanizing, every note starts on its
beat.

Run: python3 -m unittest discover tests/py -p a_piece_plays_its_sections_one_after_another.py
"""
import unittest

from pianos import PIANOS

# the copies of piano.py with Piece
WITH = [(project, piano) for project, piano in PIANOS if hasattr(piano, "Piece")]


def notes_on(piece):
    """(seconds, pitch) of every note on, in order."""
    return sorted((e[0], e[2]) for e in piece.score.events if 0x90 <= e[1] <= 0x9F)


class APiecePlaysItsSectionsOneAfterAnotherTest(unittest.TestCase):

    def test_a_piece_plays_its_sections_one_after_another(self):
        self.assertTrue(WITH, "no piano.py has Piece")
        for project, piano in WITH:
            with self.subTest(piano=project):
                piece = piano.Piece(seed=1, humanize=0)
                piece.play("c4:1 d4:1", bpm=60)
                self.assertEqual(piece.seconds, 2.0)
                piece.play("e4:2", bpm=120, gap=0.5)
                self.assertEqual(piece.seconds, 3.5)
                self.assertEqual(notes_on(piece), [(0.0, 60), (1.0, 62), (2.0, 64)])
