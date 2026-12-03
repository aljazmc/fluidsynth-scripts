"""limit() of scripts/common.py returns audio below the ceiling as it is.

Run: python3 -m unittest discover tests/py -p test_limit_leaves_quiet_audio_alone.py
"""
import unittest

from load_common import common, tone


class LimitLeavesQuietAudioAloneTest(unittest.TestCase):

    def test_limit_leaves_quiet_audio_alone(self):
        audio = tone(1000, -20)
        self.assertIs(common.limit(audio), audio)
