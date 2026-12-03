"""piano.py rejects a token it can't read, naming its bar.

Every distinct piano.py of the arrangements is tested on its own.

Run: python3 -m unittest discover tests/py -p test_bad_tokens_fail_with_the_bar.py
"""
import unittest

from pianos import PIANOS


class BadTokensFailWithTheBarTest(unittest.TestCase):

    def test_bad_tokens_fail_with_the_bar(self):
        for project, piano in PIANOS:
            with self.subTest(piano=project), self.assertRaisesRegex(ValueError, "bar 2"):
                piano.Voice("c4:1 | c4:1:2 |")
