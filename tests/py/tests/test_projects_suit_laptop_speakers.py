"""Every project that RENDER selects suits typical laptop speakers: rendered
(see rendering.py) and measured with FFmpeg's EBU R128 meter, first as it
is and then through filters that drop what small drivers can't play, it
keeps to the limits of meter.py.

It renders, which takes a while, so it only runs with RENDER set: RENDER=all
for every project, or a pattern such as RENDER='simplified/holst-*'. JOBS
sets how many render at once (default: the number of CPUs). It needs
FluidSynth, a soundfont, NumPy and FFmpeg, like project.sh.

Run: python3 -m unittest discover tests/py -p test_projects_suit_laptop_speakers.py
"""
import os
import subprocess
import unittest
from concurrent.futures import ThreadPoolExecutor

from meter import measure, problems
from rendering import render, selected


@unittest.skipUnless(os.environ.get("RENDER"), "set RENDER to render the projects")
class ProjectsSuitLaptopSpeakersTest(unittest.TestCase):

    def test_projects_suit_laptop_speakers(self):
        chosen = selected()
        self.assertTrue(chosen, f"no project matches RENDER={os.environ['RENDER']}")

        def check(project):
            try:
                return project, problems(measure(render(project)))
            except subprocess.CalledProcessError as error:
                return project, [f"failed: {error.stderr.decode().strip()[-500:]}"]

        jobs = int(os.environ.get("JOBS", os.cpu_count() or 1))
        with ThreadPoolExecutor(jobs) as pool:
            for project, found in pool.map(check, chosen):
                with self.subTest(project=project):
                    self.assertEqual(found, [], "\n" + "\n".join(found))
