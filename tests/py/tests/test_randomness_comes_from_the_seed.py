"""Every project takes its randomness from numpy.random.default_rng(seed)
alone: anything else would give another sound on every run.

Run: python3 -m unittest discover tests/py -p test_randomness_comes_from_the_seed.py
"""
import ast
import unittest

from project_sources import PROJECTS, parse


class RandomnessComesFromTheSeedTest(unittest.TestCase):

    def test_randomness_comes_from_the_seed(self):
        # anything else would give another sound on every run
        for project, folder in PROJECTS.items():
            for path in folder.glob("*.py"):
                with self.subTest(project=project, file=path.name):
                    for node in ast.walk(parse(path)):
                        if isinstance(node, ast.Import):
                            self.assertNotIn("random", [alias.name for alias in node.names])
                        if isinstance(node, ast.ImportFrom):
                            self.assertNotIn(node.module, ("random", "numpy.random"))
                        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Attribute) \
                                and node.value.attr == "random":
                            self.assertEqual(node.attr, "default_rng",
                                             f"line {node.lineno}: np.random.{node.attr}")
                        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "default_rng":
                            self.assertIn(ast.unparse(node.args[0]) if node.args else "",
                                          ("SEED", "seed"), f"line {node.lineno}: no seed")
