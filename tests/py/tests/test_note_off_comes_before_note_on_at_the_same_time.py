"""write_midi() of scripts/common.py writes a note off before a note on at
the same time, so a repeated note sounds again.

Run: python3 -m unittest discover tests/py -p test_note_off_comes_before_note_on_at_the_same_time.py
"""
import unittest

from load_common import common
from midi_reader import write_and_read


class NoteOffComesBeforeNoteOnAtTheSameTimeTest(unittest.TestCase):

    def test_note_off_comes_before_note_on_at_the_same_time(self):
        # a repeated note must stop before it starts again, or it doesn't sound
        _, _, _, events = write_and_read([(1.0, 0x90, 60, 100), (1.0, 0x80, 60, 0), (0.0, 0x90, 60, 100)])
        at_one_second = [data[0] for tick, data in events
                         if tick == common.TICKS_PER_SECOND and data[0] != 0xFF]
        self.assertEqual(at_one_second, [0x80, 0x90])
