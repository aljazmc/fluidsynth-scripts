"""provenance() of scripts/common.py, the comment of every export, names the
project and seed of load_project() and the soundfont, as results differ by
soundfont.

Run: python3 -m unittest discover tests/py -p test_provenance_names_the_project_seed_and_soundfont.py
"""
import unittest
from unittest import mock

from load_common import common


class ProvenanceNamesTheProjectSeedAndSoundfontTest(unittest.TestCase):

    def test_provenance_names_the_project_seed_and_soundfont(self):
        made_by = {"project": "simplified/beethoven-fur-elise", "seed": 0}
        with mock.patch.dict(common.MADE_BY, made_by, clear=True), \
                mock.patch.object(common, "SOUNDFONT", "/usr/share/sounds/sf2/TimGM6mb.sf2"):
            self.assertEqual(common.provenance(),
                             "fluidsynth-scripts simplified/beethoven-fur-elise, seed 0, "
                             "soundfont TimGM6mb.sf2")

    def test_without_a_project_it_names_the_soundfont(self):
        with mock.patch.dict(common.MADE_BY, {}, clear=True):
            self.assertEqual(common.provenance(), "fluidsynth-scripts, soundfont "
                             + common.SOUNDFONT.rsplit("/", 1)[-1])
