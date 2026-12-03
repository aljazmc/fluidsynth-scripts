"""The README links to every file of gallery/, and to nothing there that
is missing.

Run: python3 -m unittest discover tests/py -p test_readme_links_to_every_file_of_the_gallery.py
"""
import re
import unittest

from project_sources import ROOT


class ReadmeLinksToEveryFileOfTheGalleryTest(unittest.TestCase):

    def test_readme_links_to_every_file_of_the_gallery(self):
        readme = (ROOT / "README.md").read_text()
        linked = set(re.findall(r"\((gallery/[^)]+)\)", readme))
        there = {p.relative_to(ROOT).as_posix() for p in (ROOT / "gallery").iterdir()}
        self.assertEqual(linked, there)
