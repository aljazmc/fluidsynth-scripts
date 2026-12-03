"""Every project's <name>.py sets SEED to an int, so it is reproducible.

Run: python3 -m unittest discover tests/py -p test_each_project_has_its_seed.py
"""
import unittest

from project_sources import PROJECTS, parse, settings


class EachProjectHasItsSeedTest(unittest.TestCase):

    def test_each_project_has_its_seed(self):
        for project, folder in PROJECTS.items():
            with self.subTest(project=project):
                name = folder.name.rsplit("-", 1)[-1]
                self.assertIsInstance(settings(parse(folder / f"{name}.py")).get("SEED"), int,
                                      "SEED must be an int")
