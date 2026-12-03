"""write_midi() of scripts/common.py keeps the channel of every event, and
writes program changes with one data byte.

Run: python3 -m unittest discover tests/py -p test_write_midi_keeps_channels_and_two_byte_messages.py
"""
import unittest

from midi_reader import write_and_read


class WriteMidiKeepsChannelsAndTwoByteMessagesTest(unittest.TestCase):

    def test_write_midi_keeps_channels_and_two_byte_messages(self):
        _, _, _, events = write_and_read([(0.0, 0xC5, 40), (0.1, 0xB5, 7, 100), (0.2, 0x95, 70, 80)])
        self.assertEqual([data for _, data in events[1:-1]],
                         [b"\xc5\x28", b"\xb5\x07\x64", b"\x95\x46\x50"])
