"""Every arrangement parses and plays valid MIDI: it is played with
FluidSynth swapped for a recorder of the MIDI events (see
record_arrangement.py), so it runs in seconds and needs neither FluidSynth
nor a soundfont. Every bar must fill its meter, every event must be valid
MIDI, and every note that starts must stop.

Run: python3 -m unittest discover tests/py -p test_arrangements_play_valid_midi.py
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

from pianos import ARRANGEMENTS, ROOT

RECORD = Path(__file__).resolve().parents[1] / "record_arrangement.py"


class ArrangementsPlayValidMidiTest(unittest.TestCase):

    def test_arrangements_play_valid_midi(self):
        self.assertTrue(ARRANGEMENTS)
        for folder in ARRANGEMENTS:
            with self.subTest(project=folder.name):
                result = subprocess.run(
                    [sys.executable, str(RECORD), str(folder)],
                    capture_output=True, text=True, cwd=ROOT, check=False
                )
                # a bar that doesn't fill its meter fails here, with its number
                self.assertEqual(result.returncode, 0, result.stderr[-2000:])
                for render in json.loads(result.stdout):
                    self.check(render["seconds"], render["events"])

    def check(self, seconds, events):
        sounding = {}
        notes = 0
        for event in events:
            at, status, *data = event
            kind, channel = status & 0xF0, status & 0x0F
            where = f"{event} at {at:.2f} s"
            self.assertTrue(0 <= at <= seconds, f"outside 0..{seconds:.1f} s: {where}")
            self.assertIn(kind, (0x80, 0x90, 0xB0, 0xC0), where)
            self.assertEqual(len(data), 1 if kind == 0xC0 else 2, where)
            for value in data:
                self.assertIsInstance(value, int, where)
                self.assertTrue(0 <= value <= 127, where)
            if kind == 0x90:
                # velocity 0 would be a note off
                self.assertGreater(data[1], 0, where)
                key = (channel, data[0])
                sounding[key] = sounding.get(key, 0) + 1
                notes += 1
            elif kind == 0x80:
                key = (channel, data[0])
                sounding[key] = sounding.get(key, 0) - 1
        self.assertGreater(notes, 100, "hardly any notes")
        unbalanced = {key: count for key, count in sounding.items() if count}
        self.assertEqual(unbalanced, {}, "(channel, pitch): note ons minus note offs")
