"""scripts/ holds projects: folders with <name>.py.

Run: python3 -m unittest discover tests/py -p test_there_are_projects.py
"""
import unittest

from project_sources import PROJECTS


class ThereAreProjectsTest(unittest.TestCase):

    def test_there_are_projects(self):
        self.assertGreater(len(PROJECTS), 0)
