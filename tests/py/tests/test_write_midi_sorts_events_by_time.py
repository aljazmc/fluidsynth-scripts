"""write_midi() of scripts/common.py writes the events in order of time,
whatever order they come in.

Run: python3 -m unittest discover tests/py -p test_write_midi_sorts_events_by_time.py
"""
import unittest

from midi_reader import write_and_read


class WriteMidiSortsEventsByTimeTest(unittest.TestCase):

    def test_write_midi_sorts_events_by_time(self):
        _, _, _, events = write_and_read([(2.0, 0x90, 62, 90), (1.0, 0x90, 61, 90), (0.0, 0x90, 60, 90)])
        self.assertEqual([data[1] for _, data in events if data[0] == 0x90], [60, 61, 62])
