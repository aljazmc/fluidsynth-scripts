"""The README lists every project in a table.

Run: python3 -m unittest discover tests/py -p test_readme_lists_every_project.py
"""
import re
import unittest

from project_sources import PROJECTS, ROOT


class ReadmeListsEveryProjectTest(unittest.TestCase):

    def test_readme_lists_every_project(self):
        readme = (ROOT / "README.md").read_text()
        for project, folder in PROJECTS.items():
            with self.subTest(project=project):
                self.assertRegex(readme, rf"(?m)^\| {re.escape(folder.name)} \|")
