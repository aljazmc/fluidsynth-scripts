"""write_midi() of scripts/common.py writes a format 0 file with one track,
which starts with the tempo and ends with end of track.

Run: python3 -m unittest discover tests/py -p test_write_midi_writes_a_valid_format_0_file.py
"""
import unittest

from load_common import common
from midi_reader import write_and_read


class WriteMidiWritesAValidFormat0FileTest(unittest.TestCase):

    def test_write_midi_writes_a_valid_format_0_file(self):
        fmt, tracks, division, events = write_and_read([(0.0, 0x90, 60, 100), (1.0, 0x80, 60, 0)])
        self.assertEqual((fmt, tracks, division), (0, 1, common.TICKS_PER_BEAT))
        # starts with the tempo, ends with end of track
        self.assertEqual(events[0], (0, b"\xff\x51\x03" + common.TEMPO.to_bytes(3, "big")))
        self.assertEqual(events[-1][1], b"\xff\x2f\x00")
