"""write_midi() of scripts/common.py writes delta times beyond one byte of
variable-length number, as long pieces need.

Run: python3 -m unittest discover tests/py -p test_write_midi_writes_long_pieces.py
"""
import unittest

from load_common import common
from midi_reader import write_and_read


class WriteMidiWritesLongPiecesTest(unittest.TestCase):

    def test_write_midi_writes_long_pieces(self):
        # delta times beyond one byte of variable-length number
        _, _, _, events = write_and_read([(0.0, 0x90, 60, 100), (600.0, 0x80, 60, 0)])
        self.assertEqual(events[-2][0], 600 * common.TICKS_PER_SECOND)
