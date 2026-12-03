"""Score.program() and Score.control() of scripts/common.py add their
events on their channel, at their time.

Run: python3 -m unittest discover tests/py -p test_score_program_and_control_go_to_their_channel.py
"""
import unittest

from load_common import common


class ScoreProgramAndControlGoToTheirChannelTest(unittest.TestCase):

    def test_score_program_and_control_go_to_their_channel(self):
        score = common.Score()
        score.program(9, 0)
        score.control(2, 64, 127, seconds=3.0)
        self.assertEqual(score.events, [(0.0, 0xC9, 0), (3.0, 0xB2, 64, 127)])
