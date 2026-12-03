"""write_midi() of scripts/common.py places each event at the tick of its
time in seconds.

Run: python3 -m unittest discover tests/py -p test_write_midi_places_events_at_their_seconds.py
"""
import unittest

from load_common import common
from midi_reader import write_and_read


class WriteMidiPlacesEventsAtTheirSecondsTest(unittest.TestCase):

    def test_write_midi_places_events_at_their_seconds(self):
        seconds = [0.0, 0.5, 1.25, 2.0, 61.0]
        _, _, _, events = write_and_read([(s, 0x90, 60 + i, 100) for i, s in enumerate(seconds)])
        notes = [(tick, data) for tick, data in events if data[0] == 0x90]
        self.assertEqual([tick for tick, _ in notes],
                         [round(s * common.TICKS_PER_SECOND) for s in seconds])
        self.assertEqual([data[1] for _, data in notes], [60, 61, 62, 63, 64])
