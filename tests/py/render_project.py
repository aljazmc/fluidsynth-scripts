"""Render a project and write its audio to stdout as raw float32 stereo, at
48 kHz. It runs in a process of its own, as projects in different folders
share module names (piano, score, ...).

For test_projects_suit_laptop_speakers.py:
    python3 tests/py/render_project.py simplified/<project>
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from common import load_project

audio, _ = load_project("build")
sys.stdout.buffer.write(audio.astype("<f4").tobytes())
