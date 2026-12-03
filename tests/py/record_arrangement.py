"""Play one arrangement with Score.render recording the MIDI events instead
of calling FluidSynth, and print them as JSON: [{"seconds", "events"}], one
per render. It runs in a process of its own, as the arrangements share
module names (piano, score, ...).

For test_arrangements_play_valid_midi.py:
    python3 tests/py/record_arrangement.py scripts/simplified/<project>
"""
import json
import sys
from pathlib import Path

import numpy as np

folder = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(folder))

import common

recorded = []


def render(self, seconds, gain=0.5):
    recorded.append({"seconds": seconds, "events": self.events})
    return np.zeros((common.RATE, common.CHANNELS), dtype=np.float32)


common.Score.render = render
name = folder.name.rsplit("-", 1)[-1]
getattr(__import__(name), name)()
json.dump(recorded, sys.stdout)
