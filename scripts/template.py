import numpy as np

from common import Score

SEED = 0
PIANO = 0  # General MIDI program, zero-based
BEAT = 0.5  # seconds
NOTES = (60, 64, 67, 72, 67, 64, 60)  # MIDI note numbers, one per beat
TAIL = 2  # seconds for the last note to ring


def template():
    rng = np.random.default_rng(SEED)
    score = Score()
    score.program(0, PIANO)
    for i, pitch in enumerate(NOTES):
        velocity = int(rng.integers(80, 100))
        score.note(i * BEAT, BEAT, 0, pitch, velocity)
    return score.render(len(NOTES) * BEAT + TAIL)
