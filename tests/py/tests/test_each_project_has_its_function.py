"""Every project's <name>.py has a <name>() function that takes no
arguments, read from its source without running it.

Run: python3 -m unittest discover tests/py -p test_each_project_has_its_function.py
"""
import ast
import unittest

from project_sources import PROJECTS, parse


class EachProjectHasItsFunctionTest(unittest.TestCase):

    def test_each_project_has_its_function(self):
        for project, folder in PROJECTS.items():
            with self.subTest(project=project):
                name = folder.name.rsplit("-", 1)[-1]
                tree = parse(folder / f"{name}.py")
                functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
                self.assertIn(name, functions, f"{name}.py has no def {name}()")
                arguments = functions[name].args
                required = len(arguments.args) - len(arguments.defaults)
                self.assertEqual(required, 0, f"{name}() must take no arguments")
